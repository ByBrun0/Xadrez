"""Galeria orbital da fauna. Execute python -m galerias.galeria_fauna."""
from math import cos,sin,pi
import glfw
import numpy as np
from OpenGL.GL import glViewport,glEnable,glClearColor,glClear,GL_DEPTH_TEST,GL_DEPTH_BUFFER_BIT,GL_COLOR_BUFFER_BIT
from graficos.fauna import construir,MODELOS
from graficos.rig_fauna import GPUFauna
from galerias.galeria_estruturas import Estruturas,main


class Fauna(Estruturas):
    modelos=MODELOS
    renderizador=GPUFauna

    def selecionar(self):
        self.animal=construir(MODELOS[self.indice],self.seed,self.lod)
        m=self.animal.malha
        matrizes=self.animal.matrizes
        if self.recurso is None:
            self.recurso,_=self.gpu.lote(m,matrizes,dinamico=True)
        else:
            self.recurso=self.gpu.substituir_malha(self.recurso,m)
            self.gpu.atualizar_lote(self.recurso,matrizes)
        pontos=m.vertices[:,:3]
        grupo=np.vstack([pontos@mat[:3,:3].T+mat[:3,3] for mat in matrizes])
        self.centro=(grupo.min(0)+grupo.max(0))/2
        self.distancia_base=max(np.ptp(grupo,axis=0))*1.73
        self.camera.distancia=self.distancia_base
        self.camera.foco=self.centro.copy()
        self.titulo()

    def titulo(self):
        estado="movimento" if self.forca else "repouso"
        glfw.set_window_title(self.janela,f"{MODELOS[self.indice]} · seed {self.seed} · {estado} · ← → modelo · S seed · L detalhe · A atividade · Espaço pausa")

    def tecla(self,w,key,scan,acao,mods):
        if key==glfw.KEY_A and acao==glfw.PRESS:
            self.forca=1-self.forca
            self.titulo()
        else:super().tecla(w,key,scan,acao,mods)

    def desenhar(self,w,h):
        glViewport(0,0,w,h)
        glEnable(GL_DEPTH_TEST)
        glClearColor(.16,.22,.25,1)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        a,b=self.camera.angulo,self.camera.inclinacao
        self.camera.livre=self.centro+self.camera.distancia*np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
        self.camera.olhar=pi,-b
        p,v=self.camera.matrizes(w/h,0)
        self.gpu.exibir(self.recurso,len(self.animal.matrizes),p@v,self.animal.modo,self.tempo,self.forca,MODELOS[self.indice]=="Vaga-lume")


if __name__=="__main__":
    main(Fauna)
