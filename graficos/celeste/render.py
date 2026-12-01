"""Renderização instanciada em espaço local. Recursos pertencem ao contexto OpenGL."""
import ctypes
from pathlib import Path

import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader, compileProgram

from ..malhas import caixa
from . import MODELOS, criar_modelo
from .volumes import ruido_periodico

PASTA = Path(__file__).parent
IDS = {m.tipo:i for i,m in enumerate(MODELOS)}

ESTRELAS_VERT = """#version 330 core
layout(location=0) in vec2 canto;
layout(location=1) in vec4 sitio;
layout(location=2) in vec4 espectro;
uniform mat4 vp, matriz;
uniform vec3 direita, cima;
uniform float tempo;
uniform int galaxia;
out vec2 uv;
out vec4 tom;
void main(){
    vec3 p=sitio.xyz;
    if(galaxia==1){
        float a=tempo*.026/(.5+length(p.xz));
        p.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*p.xz;
    }
    vec3 centro=(matriz*vec4(p,1)).xyz;
    float r=sitio.w*length(matriz[0].xyz);
    gl_Position=vp*vec4(centro+r*(canto.x*direita+canto.y*cima),1);
    uv=canto;
    tom=vec4(espectro.rgb,.74+.26*sin(tempo*(1.4+espectro.w*.19)+espectro.w));
}"""
ESTRELAS_FRAG = """#version 330 core
in vec2 uv;
in vec4 tom;
out vec4 saida;
void main(){
    float r=dot(uv,uv);
    float halo=.20*exp(-4.*r)+.85*exp(-29.*r);
    float cruz=.2*(exp(-42.*abs(uv.x))+exp(-42.*abs(uv.y)))*max(0.,1.-sqrt(r));
    saida=vec4(tom.rgb*(halo+cruz)*tom.a,0.);
}"""


def crateras(seed):
    """Perfil radial com bacia, borda elevada e manto de material ejetado."""
    rng = np.random.default_rng(seed)
    lat = (np.arange(256)+.5)*np.pi/256
    lon = ((np.arange(512)+.5)/512-.5)*2*np.pi
    x = np.sin(lat[:,None])*np.cos(lon)
    y = np.cos(lat[:,None])
    z = np.sin(lat[:,None])*np.sin(lon)
    relevo = np.full_like(x,.53)
    mares = np.full_like(x,.68)
    for i in range(235):
        n = rng.normal(size=3)
        n /= np.linalg.norm(n)
        raio = rng.uniform(.18,.36) if i<9 else .013+.135*rng.random()**1.6
        dist2 = np.maximum(0,2*(1-(x*n[0]+y*n[1]+z*n[2])))/raio**2
        mascara = dist2<2.8
        d = np.sqrt(dist2[mascara])
        borda = np.exp(-((d-.98)/.18)**2)
        bacia = np.maximum(0,1-d*d)
        relevo[mascara] += .13*borda-.17*bacia
        mares[mascara] += .15*borda-(.32 if i<9 else .13)*bacia
    dados = np.stack((relevo,mares,np.zeros_like(x)),axis=-1)
    return np.ascontiguousarray(np.clip(dados*255,0,255),dtype=np.uint8)


def estrelas(tipo,seed,lod):
    rng = np.random.default_rng(seed)
    n = {"galaxia":1800,"nebulosa":240,"aurora":100,"estrelas":640}[tipo]
    p = rng.uniform(-.96,.96,(n,3))
    if tipo=="galaxia":
        # As estrelas jovens acompanham a fase dos braços gasosos.
        from .volumes import fase_volume
        fase = fase_volume(seed)
        r = rng.beta(1.8,2.,n)*.97
        a = 3.8*np.log(r+.12)+(rng.integers(0,3,n)*2*np.pi-fase)/3+rng.normal(0,.19,n)
        p = np.column_stack((r*np.cos(a),rng.normal(0,.037,n),r*np.sin(a)))
    if tipo=="aurora":
        p[:,2] -= .85
    tamanho = (.009+.045*rng.power(.6,n)**3)*(.49 if tipo=="galaxia" else 1.)
    calor = rng.random(n)
    cores = np.column_stack((.62+.38*calor,.77+.21*np.sin(np.pi*calor),1.-.36*calor))
    dados = np.column_stack((p,tamanho,cores,rng.uniform(0,10,n)))
    return np.ascontiguousarray(dados[::2] if lod else dados,dtype=np.float32)


class Ceu:
    def __init__(self):
        self.programas = []
        self.vaos = []
        self.buffers = []
        self.texturas = []
        self.grao_seed = None
        self.cratera_seed = None
        try:
            macros = "".join(f"#define {nome.upper()} {i}\n" for nome,i in IDS.items())
            vert = (PASTA/"volume.vert").read_text(encoding="utf-8-sig")
            frag = (PASTA/"materiais.frag").read_text(encoding="utf-8-sig")
            self.corpo,self.u = self.programa(vert,"#version 330 core\n"+macros+frag,
                "vistaProjecao camera densidade ruido relevo material passos tempo fase")
            self.estelar,self.s = self.programa(ESTRELAS_VERT,ESTRELAS_FRAG,
                "vp matriz direita cima tempo galaxia")
            self.cubo = self.vao()
            self.buffer(np.array(caixa(2,2,2).vertices,dtype=np.float32)[:,:3].copy())
            self.atributo(0,3,12)
            self.matrizes = self.buffer()
            for i in range(4):
                self.atributo(4+i,4,64,16*i,1)
            self.quad = self.vao()
            self.buffer(np.array([(-1,-1),(1,-1),(1,1),(-1,-1),(1,1),(-1,1)],dtype=np.float32))
            self.atributo(0,2,8)
            self.luzes = self.buffer()
            self.atributo(1,4,32,0,1)
            self.atributo(2,4,32,16,1)
            self.texturas = list(glGenTextures(3))
            self.identidade = np.eye(4,dtype=np.float32)[None,:,:]
            self.instancias(self.identidade)
        except Exception:
            self.liberar()
            raise

    def programa(self,vert,frag,nomes):
        prog = compileProgram(compileShader(vert,GL_VERTEX_SHADER),compileShader(frag,GL_FRAGMENT_SHADER),validate=False)
        self.programas.append(prog)
        return prog,{nome:glGetUniformLocation(prog,nome) for nome in nomes.split()}

    def vao(self):
        vao = glGenVertexArrays(1)
        self.vaos.append(vao)
        glBindVertexArray(vao)
        return vao

    def buffer(self,dados=None):
        buf = glGenBuffers(1)
        self.buffers.append(buf)
        glBindBuffer(GL_ARRAY_BUFFER,buf)
        if dados is not None:
            glBufferData(GL_ARRAY_BUFFER,dados.nbytes,dados,GL_STATIC_DRAW)
        return buf

    @staticmethod
    def atributo(i,n,passo,offset=0,divisor=0):
        glEnableVertexAttribArray(i)
        glVertexAttribPointer(i,n,GL_FLOAT,GL_FALSE,passo,ctypes.c_void_p(offset))
        glVertexAttribDivisor(i,divisor)

    def instancias(self,matrizes):
        self.transforms = np.asarray(matrizes,dtype=np.float32).reshape(-1,4,4)
        self.ordem = None

    def ordenar(self,vista):
        # Alfa pré-multiplicado exige desenhar primeiro as instâncias distantes.
        profundidade = self.transforms[:,:3,3]@vista[2,:3]
        ordem = np.argsort(profundidade,kind="stable")
        if np.array_equal(ordem,self.ordem):
            return
        self.ordem = ordem
        dados = np.ascontiguousarray(self.transforms[ordem].transpose(0,2,1))
        glBindBuffer(GL_ARRAY_BUFFER,self.matrizes)
        glBufferData(GL_ARRAY_BUFFER,dados.nbytes,dados,GL_DYNAMIC_DRAW)

    def textura(self,unidade,dados,formato,interno,repetir):
        alvo = GL_TEXTURE_2D if unidade==2 else GL_TEXTURE_3D
        glActiveTexture(GL_TEXTURE0+unidade)
        glBindTexture(alvo,self.texturas[unidade])
        if alvo==GL_TEXTURE_3D:
            glTexImage3D(alvo,0,interno,*dados.shape[:3][::-1],0,formato,GL_UNSIGNED_BYTE,dados)
        else:
            glTexImage2D(alvo,0,interno,*dados.shape[:2][::-1],0,formato,GL_UNSIGNED_BYTE,dados)
        for eixo in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T,GL_TEXTURE_WRAP_R):
            wrap = repetir or (alvo==GL_TEXTURE_2D and eixo==GL_TEXTURE_WRAP_S)
            glTexParameteri(alvo,eixo,GL_REPEAT if wrap else GL_CLAMP_TO_EDGE)
        for filtro in (GL_TEXTURE_MAG_FILTER,GL_TEXTURE_MIN_FILTER):
            glTexParameteri(alvo,filtro,GL_LINEAR)

    def selecionar(self,tipo,seed=1,lod=False):
        m,self.seed,self.lod,volume = criar_modelo(tipo,seed,lod)
        self.tipo = m.tipo
        if volume is not None:
            self.textura(0,volume,GL_RGBA,GL_RGBA8,False)
        elif self.grao_seed is None:
            self.textura(0,np.zeros((1,1,1,4),np.uint8),GL_RGBA,GL_RGBA8,False)
        if self.grao_seed!=seed:
            ruido = ruido_periodico(64,np.random.default_rng(seed+983))
            self.textura(1,(255*ruido).astype(np.uint8),GL_RED,GL_R8,True)
            self.grao_seed = seed
        if self.cratera_seed!=seed:
            self.textura(2,crateras(seed),GL_RGB,GL_RGB8,False)
            self.cratera_seed = seed
        self.n_estrelas = 0
        if tipo in ("galaxia","nebulosa","aurora","estrelas"):
            dados = estrelas(tipo,seed,lod)
            self.n_estrelas = len(dados)
            glBindBuffer(GL_ARRAY_BUFFER,self.luzes)
            glBufferData(GL_ARRAY_BUFFER,dados.nbytes,dados,GL_STATIC_DRAW)

    @property
    def triangulos(self):
        return (12 if self.tipo!="estrelas" else 0)+2*self.n_estrelas

    def desenhar(self,projecao,vista,tempo):
        vp = (projecao@vista).astype(np.float32)
        olho = -vista[:3,:3].T@vista[:3,3]
        self.ordenar(vista)
        glEnable(GL_BLEND)
        glDepthMask(GL_FALSE)
        if self.tipo!="estrelas":
            glUseProgram(self.corpo)
            for i,nome in enumerate(("densidade","ruido","relevo")):
                glActiveTexture(GL_TEXTURE0+i)
                glBindTexture(GL_TEXTURE_2D if i==2 else GL_TEXTURE_3D,self.texturas[i])
                glUniform1i(self.u[nome],i)
            glUniformMatrix4fv(self.u["vistaProjecao"],1,GL_TRUE,vp)
            glUniform3f(self.u["camera"],*olho)
            glUniform1i(self.u["material"],IDS[self.tipo])
            glUniform1i(self.u["passos"],24 if self.lod else 48)
            glUniform1f(self.u["tempo"],tempo)
            glUniform1f(self.u["fase"],(self.seed*.75487767%1)*6.283185)
            glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA)
            glEnable(GL_CULL_FACE)
            glCullFace(GL_FRONT)
            glBindVertexArray(self.cubo)
            glDrawArraysInstanced(GL_TRIANGLES,0,36,len(self.transforms))
            glCullFace(GL_BACK)
            glDisable(GL_CULL_FACE)
        if self.n_estrelas:
            glUseProgram(self.estelar)
            glUniformMatrix4fv(self.s["vp"],1,GL_TRUE,vp)
            glUniform3f(self.s["direita"],*vista[0,:3])
            glUniform3f(self.s["cima"],*vista[1,:3])
            glUniform1f(self.s["tempo"],tempo)
            glUniform1i(self.s["galaxia"],self.tipo=="galaxia")
            glBlendFunc(GL_ONE,GL_ONE)
            glBindVertexArray(self.quad)
            for m in self.transforms:
                glUniformMatrix4fv(self.s["matriz"],1,GL_TRUE,m)
                glDrawArraysInstanced(GL_TRIANGLES,0,6,self.n_estrelas)
        glDepthMask(GL_TRUE)
        glDisable(GL_BLEND)
        glActiveTexture(GL_TEXTURE0)

    def liberar(self):
        if self.vaos: glDeleteVertexArrays(len(self.vaos),self.vaos)
        if self.buffers: glDeleteBuffers(len(self.buffers),self.buffers)
        if self.texturas: glDeleteTextures(len(self.texturas),self.texturas)
        for p in self.programas: glDeleteProgram(p)
