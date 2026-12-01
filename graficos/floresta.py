"""Sub-bosque, animais e curso de água da Floresta · Jungle."""
from math import cos, sin, tau
from random import Random

import numpy as np
from PIL import Image, ImageDraw
from OpenGL.GL import (GL_BLEND, GL_FALSE, GL_ONE, GL_PROGRAM_POINT_SIZE, GL_POINTS,
                       GL_VERTEX_SHADER, GL_FRAGMENT_SHADER, GL_TRUE, glBindVertexArray,
                       glBlendFunc, glDeleteProgram, glDepthMask, glDisable, glDrawArraysInstanced,
                       glEnable, glGetUniformLocation, glUniform1f, glUniformMatrix4fv, glUseProgram)
from OpenGL.GL.shaders import compileProgram, compileShader

from .bosque import plantio, cobre_tabuleiro
from .distribuicao import ARVORES_CLAREIRA, eixo_rio
from .efeitos_ambientais import POR_TIPO, haste
from .efeitos_ambientais.render import GPUEfeitos
from .escala_mundo import metros
from .fauna import construir
from .malhas import Malha, escala, esfera, rotacao, translacao
from .rig_fauna import GPUFauna
from .vegetacao import criar_modelo


def largura_rio(z):
    return 4.1 + .5*cos(z*.13)


def serapilheira():
    rng = np.random.default_rng(353)
    tom = rng.normal(0,3.5,(256,256))
    for freq,peso in ((8,14),(32,8)):
        grade = Image.fromarray(rng.integers(0,255,(freq,freq),dtype=np.uint8))
        tom += (np.asarray(grade.resize((256,256),Image.Resampling.BICUBIC))/128-1)*peso
    imagem = Image.fromarray(np.clip(np.array([93,94,53])+tom[:,:,None],0,255).astype(np.uint8))
    desenho = ImageDraw.Draw(imagem)
    for _ in range(500):
        x,y = rng.integers(0,256,2)
        dx,dy = rng.integers(-5,6,2)
        desenho.polygon(((x,y),(x+dx,y+dy),(x+dx//2+1,y+dy//2-1)),fill=(114,93,54))
    return imagem


VERT_BRILHO = """#version 330 core
layout(location=4) in mat4 instancia;
uniform mat4 vp;
uniform float tempo;
out float pulso;
void main(){
    pulso=pow(.5+.5*sin(tempo*2.6+float(gl_InstanceID)*2.4),2.);
    gl_Position=vp*instancia*vec4(-.21,0,0,1);
    gl_PointSize=clamp(125./max(1.,gl_Position.w),2.,13.);
}"""
FRAG_BRILHO = """#version 330 core
in float pulso;
out vec4 frag;
void main(){
    float r=length(2.*gl_PointCoord-1.);
    float luz=(1.-smoothstep(0.,1.,r))*(.14+.86*pulso);
    frag=vec4(vec3(.89,1.,.31)*luz*luz,1.);
}"""


def superficie_rio():
    # Coordenadas locais em oitavos mantêm a frequência das ondas ao longo do vale.
    zs = np.arange(-720., 721., 1.5)
    u = np.linspace(0, 1, 9)
    dados = np.zeros((len(zs), len(u), 11), dtype=np.float32)
    for i,z in enumerate(zs):
        dados[i,:,0] = (eixo_rio(z) + (2*u-1)*largura_rio(z))/8
    dados[:,:,2] = zs[:,None]/8
    dados[:,:,4] = 1
    dados[:,:,6] = u
    dados[:,:,7] = (zs[:,None]+720)/1440
    dados[:,:,8:] = 1
    malha = Malha()
    malha.vertices = np.stack((dados[:-1,:-1],dados[1:,:-1],dados[1:,1:],
                               dados[:-1,:-1],dados[1:,1:],dados[:-1,1:]),axis=2).reshape(-1,11)
    return malha


class Floresta:
    def __init__(self, gpu):
        self.gpu = gpu
        solo = Malha()
        solo.quad(((-720,-.105,-720),(-720,-.105,720),(720,-.105,720),(720,-.105,-720)),
                  (0,1,0),uvs=((0,0),(0,240),(240,240),(240,0)))
        self.solo = gpu.malha(solo)
        self.textura_solo = gpu.textura(serapilheira())
        encostas = Malha()
        for i in range(96):
            pontos = []
            for raio,j in ((103,i),(103,i+1),(139,i+1),(139,i)):
                a = j*tau/96
                x,z = raio*cos(a),raio*sin(a)
                vale = min(1.,max(0.,(abs(x-eixo_rio(z))-5)/24))
                h = (11+4*sin(3*a)+2.3*cos(7*a)+1.4*sin(15*a))*vale if raio==139 else 0
                pontos.append((x,h-.15,z))
            encostas.quad(pontos,(0,1,0),(.19,.32,.24))
        self.encostas = gpu.malha(encostas)
        rng = Random(379)
        self.plantas = []
        ocupadas = [(x,z,1.35) for x,z in ARVORES_CLAREIRA]
        for nome,tamanho,total in (("Samambaia",2.7,52),("Arbusto",3.4,40),("Cogumelos",1.45,29),
                                   ("Campânulas",1.8,24),("Margaridas",1.6,20)):
            matrizes = []
            for i in range(total):
                for _ in range(30):
                    a = rng.uniform(0,tau)
                    r = rng.uniform(10.8,39)
                    x,z = r*cos(a),r*sin(a)
                    raio = tamanho*.45
                    if abs(x-eixo_rio(z)) < largura_rio(z)+raio:
                        continue
                    if any((x-p)**2+(z-q)**2 < (raio+h)**2 for p,q,h in ocupadas):
                        continue
                    ocupadas.append((x,z,raio))
                    matrizes.append(translacao(x,-.1,z)@rotacao(rng.uniform(0,360))
                                    @escala(tamanho*rng.uniform(.73,1.17)))
                    break
            matrizes = np.asarray(matrizes)
            recurso,_ = gpu.lote(criar_modelo(nome,9,True),matrizes,dinamico=True)
            self.plantas.append((recurso,matrizes,tamanho))
        self.visiveis = {}

        self.galhos = []
        self.cipos = []
        cipo = gpu.malha(criar_modelo("Cipó",7,True))
        plantadas = list(plantio("floresta"))
        self.centros = []
        self.alturas = []
        poleiros = []
        for i,indice in enumerate((0,3,4)):
            x,z = ARVORES_CLAREIRA[indice]
            madeira = Malha()
            h = plantadas[indice][3][1,1]
            self.centros.append((x,h*.5,z))
            self.alturas.append(h)
            lado = 1 if x<0 else -1
            y = 4.0+.45*i
            cotovelo = (x+lado*1.45,y+.9,z+.33)
            ponta = (x+lado*4.4,y+1.15,z+.55)
            haste(madeira,(x,y,z),cotovelo,.40,(.37,.25,.15))
            haste(madeira,cotovelo,ponta,.31,(.42,.30,.18))
            haste(madeira,ponta,(ponta[0]+lado*.6,y+1.9,z+.8),.14,(.41,.29,.18))
            self.galhos.append(gpu.malha(madeira))
            self.cipos.append(gpu.lote(None,[translacao(ponta[0],ponta[1]-2.6,ponta[2])@escala(1.8,2.6,1.8)],recurso=cipo))
            poleiros.append(translacao(x+lado*3.68,y+1.28,z+.50)@rotacao(30+i*106)
                            @escala(metros(.42+i*.025)*2/3))
        self.centros = np.asarray(self.centros)
        self.alturas = np.asarray(self.alturas)
        seixo = Malha()
        for x,y,z,s in ((0,.23,0,1.),(.68,.16,.27,.54),(-.26,.16,.68,.45)):
            volume = esfera(1,9)
            for j,vertice in enumerate(volume.vertices):
                px,py,pz = vertice[:3]
                veio = sin(5*px+3*pz+2*x)*cos(3*py-pz)
                contorno = 1+.17*veio
                musgo = np.clip(py+.45*veio-.23,0,1)
                cor = (.43-.13*musgo,.43+.06*musgo,.38-.17*musgo)
                volume.vertices[j] = (px*contorno+.18*py,py*contorno,pz*contorno,*vertice[3:8],*cor)
            seixo.juntar(volume,translacao(x,y,z)@rotacao(x*50)@escala(s,.64*s,.82*s))
        pedras = []
        for i in range(68):
            z = i*2.5-84+rng.uniform(-.8,.8)
            x = eixo_rio(z)+(-1)**i*(largura_rio(z)+rng.uniform(-.4,1.2))
            pedras.append(translacao(x,-.12,z)@rotacao(rng.randrange(360))@escala(rng.uniform(.65,1.85)))
        self.pedras = gpu.lote(seixo,pedras)

        self.fauna = GPUFauna()
        macaco = construir("Macaco",8,False)
        self.poleiros = np.asarray(poleiros)
        self.macacos = self.fauna.lote(macaco.malha,poleiros,dinamico=True)
        self.selecao = (0,1,2)
        self.modo_macaco = macaco.modo
        inseto = construir("Vaga-lume",4,True)
        self.modo_inseto = inseto.modo
        enxame = [translacao(rng.uniform(-4,4),rng.uniform(.65,2.8),rng.uniform(-4,4))
                  @rotacao(rng.randrange(360))@escala(.15) for _ in range(20)]
        self.insetos = self.fauna.lote(inseto.malha,enxame)
        self.brilho = compileProgram(compileShader(VERT_BRILHO,GL_VERTEX_SHADER),
                                     compileShader(FRAG_BRILHO,GL_FRAGMENT_SHADER))
        self.vp_brilho = glGetUniformLocation(self.brilho,"vp")
        self.tempo_brilho = glGetUniformLocation(self.brilho,"tempo")
        self.efeitos = GPUEfeitos()
        self.rio = self.efeitos.malha(superficie_rio())

    def desenhar(self,p,v,t,baixa,chuva,proteger_tabuleiro):
        olho = -v[:3,:3].T@v[:3,3]
        self.gpu.desenhar(self.solo,textura=self.textura_solo)
        self.gpu.desenhar(self.encostas)
        selecao = tuple(np.flatnonzero(~cobre_tabuleiro(self.centros,self.alturas,olho))) if proteger_tabuleiro else (0,1,2)
        for i in selecao:
            self.gpu.desenhar(self.galhos[i])
            self.gpu.desenhar(self.cipos[i][0],quantidade=1,brisa=(t,.75))
        recurso,n = self.pedras
        self.gpu.desenhar(recurso,quantidade=n)
        vp = p@v
        planos = np.array([vp[3]+s*linha for linha in vp[:3] for s in (-1,1)])
        planos /= np.linalg.norm(planos[:,:3],axis=1)[:,None]
        for recurso,matrizes,raio in self.plantas:
            margens = matrizes[:,:3,3]@planos[:,:3].T + planos[:,3]
            indices = np.flatnonzero(np.all(margens >= -raio*1.25,axis=1))
            if len(indices):
                visiveis = tuple(indices)
                if self.visiveis.get(recurso[0]) != visiveis:
                    self.gpu.atualizar_lote(recurso,matrizes[indices])
                    self.visiveis[recurso[0]] = visiveis
                self.gpu.desenhar(recurso,quantidade=len(indices),brisa=(t,1.5 if chuva else .8))
        recurso,n = self.macacos
        if selecao:
            if selecao != self.selecao:
                self.fauna.atualizar_lote(recurso,self.poleiros[list(selecao)])
                self.selecao = selecao
            self.fauna.exibir(recurso,len(selecao),vp,self.modo_macaco,t,.24,False)
        recurso,n = self.insetos
        for i,(x,z) in enumerate(((-9,4),(10,-11),(-8,-13))):
            centro = translacao(x+.54*sin(t*.52+i),.24*sin(t+i),z+.51*cos(t*.61+i))
            if np.linalg.norm(olho-centro[:3,3])<16:
                self.fauna.exibir(recurso,n//2 if baixa else n,vp@centro,self.modo_inseto,t+i,1.,True)
            glUseProgram(self.brilho)
            glUniformMatrix4fv(self.vp_brilho,1,GL_TRUE,np.asarray(vp@centro,dtype=np.float32))
            glUniform1f(self.tempo_brilho,t+i)
            glEnable(GL_PROGRAM_POINT_SIZE)
            glEnable(GL_BLEND)
            glBlendFunc(GL_ONE,GL_ONE)
            glDepthMask(GL_FALSE)
            glBindVertexArray(recurso[0])
            glDrawArraysInstanced(GL_POINTS,0,1,n//2 if baixa else n)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
            glDisable(GL_PROGRAM_POINT_SIZE)

        fx = self.efeitos
        fx.modelo,fx.recurso = POR_TIPO["rio"],self.rio
        fx.seed,fx.lod,fx.quantidade = 12,baixa,1
        fx.exibir(p,v,t,translacao(0,.12,0)@escala(8,1,8),distancia_nevoa=82 if chuva else 145)
        volumes = [("nevoa",(22,1.45,-23),(11,2.2,10)),("nevoa",(20,1.2,22),(9,2.1,9))]
        for tipo,centro,dim in sorted(volumes,key=lambda item: np.linalg.norm(olho-item[1]),reverse=True):
            if np.any(planos[:,:3]@centro+planos[:,3] < -(np.abs(planos[:,:3])@dim)):
                continue
            fx.modelo,fx.recurso = POR_TIPO[tipo],fx.cubo
            fx.exibir(p,v,t,translacao(*centro)@escala(*dim))

    def liberar(self):
        glDeleteProgram(self.brilho)
        self.fauna.liberar()
        self.efeitos.liberar()
