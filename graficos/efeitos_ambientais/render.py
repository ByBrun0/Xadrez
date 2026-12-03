"""Passagens da água, superfícies emissivas e volumes da biblioteca 2E."""
from pathlib import Path
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram,compileShader
from ..malhas import Malha,caixa
from ..renderizador import Renderizador
from ..celeste.volumes import ruido_periodico
from . import MODELOS,POR_TIPO,construir,superficie

IDS={m.tipo:i for i,m in enumerate(MODELOS)}
CAMADA={"agua":0,"particula":1,"volume":2,"malha":3}


class GPUEfeitos(Renderizador):
    def __init__(self):
        super().__init__()
        pasta=Path(__file__).parent
        cab="#version 330 core\n"+"".join(f"#define {k.upper()} {i}\n" for k,i in IDS.items())
        self.fx=compileProgram(compileShader(cab+(pasta/"efeito.vert").read_text(),GL_VERTEX_SHADER),
                               compileShader(cab+(pasta/"efeito.frag").read_text(),GL_FRAGMENT_SHADER))
        self.u={k:glGetUniformLocation(self.fx,k) for k in ("vp","modelo","direita","cima","olho","tipo","tempo","seed","camada","passos","ruido","distanciaNevoa","destacar")}
        self.ruido=glGenTextures(1)
        self.texturas.append(self.ruido)
        glBindTexture(GL_TEXTURE_3D,self.ruido)
        dados=(ruido_periodico(64,np.random.default_rng(753))*255).astype(np.uint8)
        glTexImage3D(GL_TEXTURE_3D,0,GL_R8,64,64,64,0,GL_RED,GL_UNSIGNED_BYTE,dados)
        for chave in (GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER):glTexParameteri(GL_TEXTURE_3D,chave,GL_LINEAR)
        self.cubo=self.malha(caixa(2,2,2))
        quad=Malha()
        quad.quad(((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)))
        self.sprite=self.malha(quad)
        self.impactos=[self.malha(superficie("oceano",n)) for n in (64,32)]
        self.recurso=None

    def selecionar(self,tipo,seed=1,lod=False):
        self.modelo=POR_TIPO[tipo]
        self.seed,self.lod=seed,lod
        malha,self.quantidade=construir(tipo,seed,lod)
        self.recurso=self.substituir_malha(self.recurso,malha) if self.recurso else self.malha(malha)

    @property
    def triangulos(self):
        tipo=self.modelo.tipo
        total=self.quantidade*self.recurso[2]//3
        if tipo in ("rio","lago","relampago"):
            total*=2
        elif tipo=="splash":
            total+=self.impactos[self.lod][2]//3
        elif tipo=="cachoeira":
            total+=self.cubo[2]//3
        elif tipo=="foguete":
            total+=2*(65 if self.lod else 130)
        return total

    def passagem(self,camada,recurso,n=1):
        glUniform1i(self.u["camada"],camada)
        glBindVertexArray(recurso[0])
        if camada==2:
            glEnable(GL_CULL_FACE)
            glCullFace(GL_FRONT)
        glDrawArraysInstanced(GL_TRIANGLES,0,recurso[2],n)
        if camada==2:
            glCullFace(GL_BACK)
            glDisable(GL_CULL_FACE)

    def exibir(self,projecao,vista,tempo,matriz=None,distancia_nevoa=0.,destacar=False):
        matriz=self.identidade if matriz is None else matriz
        olho=-vista[:3,:3].T@vista[:3,3]
        glUseProgram(self.fx)
        glUniformMatrix4fv(self.u["vp"],1,GL_TRUE,np.asarray(projecao@vista,dtype=np.float32))
        glUniformMatrix4fv(self.u["modelo"],1,GL_TRUE,np.asarray(matriz,dtype=np.float32))
        glUniform3f(self.u["olho"],*np.linalg.solve(matriz,np.append(olho,1))[:3])
        glUniform3f(self.u["direita"],*vista[0,:3])
        glUniform3f(self.u["cima"],*vista[1,:3])
        glUniform1i(self.u["destacar"],destacar)
        glUniform1i(self.u["tipo"],IDS[self.modelo.tipo])
        glUniform1i(self.u["passos"],22 if self.lod else 46)
        glUniform1f(self.u["tempo"],tempo)
        glUniform1f(self.u["distanciaNevoa"],distancia_nevoa)
        glUniform1f(self.u["seed"],(self.seed*.618033989%1)*6.283)
        glActiveTexture(GL_TEXTURE0)
        glBindTexture(GL_TEXTURE_3D,self.ruido)
        glUniform1i(self.u["ruido"],0)
        tipo=self.modelo.tipo
        if tipo in ("rio","lago") and not distancia_nevoa:
            self.passagem(4,self.recurso)
        glEnable(GL_BLEND)
        glBlendFunc(GL_ONE,GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(self.modelo.familia=="malha")
        try:
            if tipo=="splash":self.passagem(5,self.impactos[self.lod])
            if tipo=="relampago":
                glDepthMask(False)
                self.passagem(6,self.recurso)
                glDepthMask(True)
            self.passagem(CAMADA[self.modelo.familia],self.recurso,self.quantidade)
            if tipo=="cachoeira":self.passagem(2,self.cubo)
            if tipo=="foguete":
                glDepthMask(False)
                self.passagem(1,self.sprite,65 if self.lod else 130)
        finally:
            glDepthMask(True)
            glDisable(GL_BLEND)

    def liberar(self):
        glDeleteProgram(self.fx)
        super().liberar()
