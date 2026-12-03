"""Inspeção orbital dos modelos arquitetônicos."""
import glfw
import numpy as np
from math import sin,cos,pi
from OpenGL.GL import GL_COLOR_BUFFER_BIT,GL_DEPTH_BUFFER_BIT,GL_DEPTH_TEST,glEnable,glViewport,glClearColor,glClear
from jogo.configuracao import perfil_qualidade
from galerias.galeria_vegetacao import Galeria,main
from graficos.estruturas import construir,MODELOS
from graficos.malhas import translacao,rotacao
from graficos.mapas import MAPAS


class Estruturas(Galeria):
    modelos = MODELOS

    def __init__(self,w):
        self.movel=None
        self.lod=False
        super().__init__(w)

    def selecionar(self):
        nome=MODELOS[self.indice]
        fixo,movel,self.pivo,self.eixo=construir(nome,self.seed,self.lod)
        dados=np.asarray(fixo.vertices)[:,:3]
        if len(movel.vertices):
            outros=np.asarray(movel.vertices)[:,:3]+self.pivo
            dados=np.vstack((dados,outros))
        self.centro=(dados.max(0)+dados.min(0))/2
        self.camera.foco=self.centro.copy()
        self.camera.distancia=max(np.ptp(dados,axis=0))*1.95
        self.distancia_base=self.camera.distancia
        self.recurso=self.gpu.substituir_malha(self.recurso,fixo) if self.recurso else self.gpu.malha(fixo)
        self.movel=self.gpu.substituir_malha(self.movel,movel) if self.movel else self.gpu.malha(movel)
        glfw.set_window_title(self.janela,f"{nome} · seed {self.seed} · {(self.recurso[2]+self.movel[2])//3} tri · ← → modelo · S seed · L detalhe · Espaço pausa")

    def zoom(self,w,dx,dy):
        self.camera.distancia=np.clip(self.camera.distancia*.9**dy,self.distancia_base*.27,self.distancia_base*2.7)

    def tecla(self,w,key,scan,acao,mods):
        if acao!=glfw.PRESS:return
        if key in (glfw.KEY_LEFT,glfw.KEY_RIGHT):
            self.indice=(self.indice+(1 if key==glfw.KEY_RIGHT else -1))%len(self.modelos)
        elif key==glfw.KEY_S:self.seed+=1
        elif key==glfw.KEY_L:self.lod=not self.lod
        elif key==glfw.KEY_SPACE:
            self.animar=not self.animar
            return
        elif key==glfw.KEY_ESCAPE:
            glfw.set_window_should_close(w,True)
            return
        else:return
        self.selecionar()

    def desenhar(self,w,h):
        glViewport(0,0,w,h)
        glEnable(GL_DEPTH_TEST)
        glClearColor(.18,.23,.25,1)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        a,b=self.camera.angulo,self.camera.inclinacao
        self.camera.livre=self.centro+self.camera.distancia*np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
        self.camera.olhar=(pi,-b)
        self.gpu.iniciar(*self.camera.matrizes(w/h,0))
        self.gpu.configurar_mapa(MAPAS["dia"],perfil_qualidade("normal"),h)
        self.gpu.desenhar(self.recurso)
        if self.movel[2]:
            matriz=translacao(*self.pivo)@rotacao(self.tempo*30,self.eixo)
            if MODELOS[self.indice]=="Farol":
                from OpenGL.GL import glDisable,glBlendFunc,glDepthMask,GL_BLEND,GL_SRC_ALPHA,GL_ONE
                glEnable(GL_BLEND)
                glBlendFunc(GL_SRC_ALPHA,GL_ONE)
                glDepthMask(False)
                self.gpu.desenhar(self.movel,matriz,luz=False,opacidade=.21)
                glDepthMask(True)
                glDisable(GL_BLEND)
            else:
                self.gpu.desenhar(self.movel,matriz)


if __name__=="__main__":
    main(Estruturas)

