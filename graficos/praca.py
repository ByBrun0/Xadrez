"""Relógio solar, céu e vida da Praça. Recursos criados só ao visitar o mapa."""
from dataclasses import replace
from math import sin,cos,tau,pi,atan2,degrees
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram,compileShader

from .escala_mundo import metros
from .fauna import construir
from .malhas import escala,rotacao,translacao
from .rig_fauna import GPUFauna
from .efeitos_ambientais.render import GPUEfeitos
from .particulas import CENTROS_FONTES

DURACAO_DIA=240.


def mistura(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))


def ciclo(mapa,tempo):
    a=tau*tempo/DURACAO_DIA+.35
    elev=cos(a)
    dia=float(np.clip((elev+.19)/.64,0,1))
    poente=max(0.,1-abs(elev)/.40)
    postes=float(np.clip((.18-elev)/.36,0,1))
    topo=mistura(mistura((13,23,49),mapa.ceu_superior,dia),(115,87,140),poente*.74)
    base=mistura(mistura((42,55,81),mapa.ceu_inferior,dia),(250,153,100),poente*.89)
    sol=np.array((-cos(a)*.42+sin(a),elev*.73,.71*cos(a)+.42*sin(a)))
    sol/=np.linalg.norm(sol)
    fonte=sol if elev>=0 else -sol
    return replace(mapa,ceu_superior=topo,ceu_inferior=base,astro=tuple(fonte*72),
                   ambiente=mistura((.32,.36,.47),mapa.ambiente,dia),
                   luz=mistura(mistura((.28,.32,.43),mapa.luz,dia),(.63,.42,.27),poente*.70),
                   noite=postes>.001),sol,postes


VERT="""#version 330 core
out vec2 tela;
void main(){
    tela=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;
    gl_Position=vec4(tela,0,1);
}"""
FRAG="""#version 330 core
in vec2 tela;
out vec4 frag;
uniform mat3 eixos;
uniform vec2 abertura;
uniform vec3 alto,baixo,sol;
uniform float tempo,noite,chuva;
uniform sampler2D cobertura;
void main(){
    vec3 d=normalize(eixos*vec3(tela*abertura,-1));
    float h=max(0.,d.y);
    vec3 ceu=mix(baixo,alto,smoothstep(-.055,.67,d.y));
    float s=clamp(dot(d,sol),0.,1.),l=clamp(dot(d,-sol),0.,1.);
    ceu+=vec3(1.,.73,.39)*(smoothstep(.9991,.99965,s)+.43*pow(s,65.))*(1.-chuva);
    ceu+=vec3(.80,.85,1.)*(smoothstep(.99945,.99978,l)+.12*pow(l,110.))*noite*(1.-chuva);
    vec2 uv=vec2(atan(d.z,d.x)/6.283185+.5,asin(clamp(d.y,-1.,1.))/3.14159+.5);
    vec2 estrela=uv*vec2(660,320);
    float brilho=fract(sin(dot(floor(estrela),vec2(27.1,91.7)))*3471.);
    ceu+=vec3(.81,.85,1.)*step(.993,brilho)*(1.-smoothstep(.04,.30,length(fract(estrela)-.5)))*noite*smoothstep(0.,.25,h);
    vec2 q=d.xz/(max(.035,h)+.13)*.64+vec2(.32+tempo*.0016,.17+tempo*.0006);
    float massa=texture(cobertura,q).r;
    float sombra=texture(cobertura,q+.012).r;
    float nuvem=smoothstep(.48-.06*chuva,.67,massa)*smoothstep(.012,.14,h);
    vec3 claro=mix(vec3(.96,.95,.90),vec3(.23,.27,.37),noite);
    vec3 c=mix(claro*.66,claro,smoothstep(-.07,.08,massa-sombra));
    frag=vec4(mix(ceu,c,nuvem*.90)*(1.-chuva*.25),1.);
}"""


class Praca:
    def __init__(self):
        from .celeste.volumes import ruido_periodico
        self.ceu=compileProgram(compileShader(VERT,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.u={k:glGetUniformLocation(self.ceu,k) for k in ("eixos","abertura","alto","baixo","sol","tempo","noite","chuva","cobertura")}
        self.vao=glGenVertexArrays(1)
        self.textura=glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D,self.textura)
        dados=np.ascontiguousarray(255*ruido_periodico(128,np.random.default_rng(79))[59],dtype=np.uint8)
        glTexImage2D(GL_TEXTURE_2D,0,GL_R8,128,128,0,GL_RED,GL_UNSIGNED_BYTE,dados)
        glGenerateMipmap(GL_TEXTURE_2D)
        glTexParameteri(GL_TEXTURE_2D,GL_TEXTURE_MIN_FILTER,GL_LINEAR_MIPMAP_LINEAR)
        self.fauna=GPUFauna()
        self.animais={}
        for nome in ("Pombo",):
            animal=construir(nome,12,True)
            recurso,_=self.fauna.lote(animal.malha,[np.eye(4)],dinamico=True)
            self.animais[nome]=(animal,recurso)
        self.agua=GPUEfeitos()
        self.detalhe=None

    def fundo(self,p,v,mapa,sol,postes,t,chuva):
        glDisable(GL_DEPTH_TEST)
        glUseProgram(self.ceu)
        glUniformMatrix3fv(self.u["eixos"],1,GL_TRUE,np.asarray(v[:3,:3].T,dtype=np.float32))
        glUniform2f(self.u["abertura"],1/p[0,0],1/p[1,1])
        for k,valor in (("alto",np.array(mapa.ceu_superior)/255),("baixo",np.array(mapa.ceu_inferior)/255),("sol",sol)):
            glUniform3f(self.u[k],*valor)
        for k,valor in (("tempo",t),("noite",postes),("chuva",float(chuva))):glUniform1f(self.u[k],valor)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_2D,self.textura)
        glUniform1i(self.u["cobertura"],0)
        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES,0,3)
        glEnable(GL_DEPTH_TEST)

    def vida(self,p,v,t,baixa,subida=0.,postes=0.):
        for nome,(animal,recurso) in self.animais.items():
            matrizes=[]
            for i in range(4 if baixa else 7):
                a=t*.165+i*1.76
                x,z=15.7*cos(a),14.9*sin(a)
                y=5.4+.55*sin(a*2+i)+i*.26+subida
                rumo=degrees(atan2(-14.9*cos(a),-15.7*sin(a)))
                h=metros(animal.metros)*(.86+.055*(i%5))
                matrizes.append(translacao(x,y,z)@rotacao(rumo)@escala(h))
            self.fauna.atualizar_lote(recurso,matrizes)
            self.fauna.exibir(recurso,len(matrizes),p@v,animal.modo,t,1.,False,1.-.45*postes)

    def fontes(self,p,v,t,baixa,destacar=False):
        if baixa!=self.detalhe:
            self.agua.selecionar("jato_baixo",17,baixa)
            self.detalhe=baixa
        for i,(x,z) in enumerate(CENTROS_FONTES):
            self.agua.exibir(p,v,t+i*.71,translacao(x,.69+1.80,z)@escala(1.8,2.5,1.8),destacar=destacar and i==0)

    def liberar(self):
        self.agua.liberar()
        self.fauna.liberar()
        glDeleteTextures([self.textura])
        glDeleteVertexArrays(1,[self.vao])
        glDeleteProgram(self.ceu)
def fachada(tipo):
    """Casario com cornijas, venezianas e térreo de comércio, em escala local."""
    from .malhas import Malha,caixa,revolucao
    m=Malha()
    def bloco(x,y,z,w,h,d,cor):
        m.juntar(caixa(w,h,d),translacao(x,y,z),cor)
    torre=tipo=="relogio"
    h=.84 if not torre else .65
    bloco(0,h/2,0,.96,h,.82,(.86,.73,.59))
    for y in (.045,.38,h):
        bloco(0,y,0,1.04,.034,.89,(.90,.83,.69))
    for lado in (-1,1):
        for x in (-.30,0,.30):
            bloco(x,.58,lado*.42,.16,.21,.03,(.20,.31,.35))
            bloco(x,.47,lado*.44,.22,.025,.06,(.91,.84,.67))
            bloco(x,.19,lado*.42,.20,.31,.035,(.29,.34,.30))
        if tipo=="armazem":
            bloco(0,.37,lado*.54,.93,.034,.28,(.59,.32,.22))
    if torre:
        bloco(0,.79,0,.53,.39,.50,(.89,.80,.62))
        for lado in (-1,1):
            m.juntar(revolucao(((0,0),(.166,0)),24),translacao(0,.81,lado*.26)@rotacao(lado*90,"x"),(.98,.88,.63))
            bloco(0,.85,lado*.267,.017,.091,.018,(.17,.20,.20))
            bloco(.032,.81,lado*.269,.074,.016,.018,(.17,.20,.20))
        m.juntar(revolucao(((.44,0),(.09,.17),(0,.21)),4),translacao(0,.98,0)@rotacao(45),(.32,.45,.42))
    else:
        for lado in (-1,1):
            m.juntar(caixa(.62,.055,.99),translacao(lado*.25,h+.099,0)@rotacao(-lado*17,"z"),(.64,.37,.27))
    return m
