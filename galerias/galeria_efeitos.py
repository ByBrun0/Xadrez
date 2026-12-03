"""Galeria orbital da água e dos efeitos ambientais."""
from math import sin,cos,pi
import numpy as np
import glfw
from OpenGL.GL import glViewport,glEnable,glClearColor,glClear,GL_DEPTH_TEST,GL_COLOR_BUFFER_BIT,GL_DEPTH_BUFFER_BIT
from galerias.galeria_estruturas import Estruturas,main
from graficos.efeitos_ambientais import MODELOS
from graficos.efeitos_ambientais.render import GPUEfeitos


class Efeitos(Estruturas):
    modelos=MODELOS
    renderizador=GPUEfeitos

    def selecionar(self):
        inicial=self.recurso is None
        self.modelo=MODELOS[self.indice]
        self.gpu.selecionar(self.modelo.tipo,self.seed,self.lod)
        self.centro=np.zeros(3)
        self.distancia_base=3.35
        if inicial:
            self.camera.distancia=self.distancia_base
            self.camera.inclinacao=.44
        self.camera.foco=self.centro.copy()
        self.recurso=self.gpu.recurso
        glfw.set_window_title(self.janela,f"{self.modelo.nome} · seed {self.seed} · ← → efeito · S seed · L detalhe · Espaço pausa · arraste e roda")

    def desenhar(self,w,h):
        glViewport(0,0,w,h)
        glEnable(GL_DEPTH_TEST)
        fundo=(.14,.22,.28) if self.modelo.familia=="agua" else (.045,.065,.09)
        glClearColor(*fundo,1)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        a,b=self.camera.angulo,self.camera.inclinacao
        self.camera.livre=self.camera.distancia*np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
        self.camera.olhar=pi,-b
        self.gpu.exibir(*self.camera.matrizes(w/h,0),self.tempo)


if __name__=="__main__":
    main(Efeitos)
