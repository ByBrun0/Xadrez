"""Galeria de desenvolvimento de céu e astros da Fase 2B."""
import glfw
import numpy as np
from math import sin, cos, pi
from OpenGL.GL import GL_COLOR_BUFFER_BIT, GL_DEPTH_TEST, glClear, glClearColor, glDisable, glViewport

from graficos.camera import Camera
from graficos.celeste import MODELOS
from graficos.celeste.render import Ceu
from main import criar_janela


class GaleriaCeu:
    def __init__(self,janela):
        self.janela = janela
        self.camera = Camera()
        self.camera.angulo = .25
        self.camera.inclinacao = .25
        self.camera.distancia = 3.2
        self.gpu = Ceu()
        self.indice,self.seed,self.tempo = 0,1,0.
        self.animar,self.lod = True,False
        self.cursor = None
        self.selecionar()
        glfw.set_key_callback(janela,self.tecla)
        glfw.set_cursor_pos_callback(janela,self.arrastar)
        glfw.set_scroll_callback(janela,self.zoom)

    def selecionar(self):
        self.modelo = MODELOS[self.indice]
        self.gpu.selecionar(self.modelo.tipo,self.seed,self.lod)
        self.titulo()

    def titulo(self):
        detalhe = "distante" if self.lod else "próximo"
        estado = "em movimento" if self.animar else "pausado"
        glfw.set_window_title(self.janela,f"{self.modelo.nome} · seed {self.seed} · LOD {detalhe} · {estado}   |   "
                              "← → modelo · S seed · Espaço pausa · L detalhe · arraste e roda")

    def tecla(self,w,key,scan,acao,mods):
        if acao!=glfw.PRESS:
            return
        if key in (glfw.KEY_LEFT,glfw.KEY_RIGHT):
            self.indice = (self.indice+(1 if key==glfw.KEY_RIGHT else -1))%len(MODELOS)
        elif key==glfw.KEY_S:
            self.seed += 1
        elif key==glfw.KEY_L:
            self.lod = not self.lod
        elif key==glfw.KEY_SPACE:
            self.animar = not self.animar
            self.titulo()
            return
        elif key==glfw.KEY_ESCAPE:
            glfw.set_window_should_close(w,True)
            return
        else:
            return
        self.selecionar()

    def arrastar(self,w,x,y):
        if self.cursor and glfw.get_mouse_button(w,glfw.MOUSE_BUTTON_LEFT)==glfw.PRESS:
            self.camera.angulo += (x-self.cursor[0])*.008
            self.camera.inclinacao = np.clip(self.camera.inclinacao+(y-self.cursor[1])*.007,-1.54,1.54)
        self.cursor = x,y

    def zoom(self,w,dx,dy):
        self.camera.distancia = np.clip(self.camera.distancia*.9**dy,1.75,6.)

    def desenhar(self,w,h):
        glViewport(0,0,w,h)
        glDisable(GL_DEPTH_TEST)
        glClearColor(*self.modelo.fundo,1)
        glClear(GL_COLOR_BUFFER_BIT)
        a,b = self.camera.angulo,self.camera.inclinacao
        self.camera.livre = self.camera.distancia*np.array([sin(a)*cos(b),sin(b),cos(a)*cos(b)])
        self.camera.olhar = (pi,-b)
        self.gpu.desenhar(*self.camera.matrizes(w/h,0),self.tempo)


def main():
    janela = criar_janela()
    g = None
    try:
        g = GaleriaCeu(janela)
        anterior = glfw.get_time()
        while not glfw.window_should_close(janela):
            agora = glfw.get_time()
            if g.animar:
                g.tempo += min(.1,agora-anterior)
            anterior = agora
            w,h = glfw.get_framebuffer_size(janela)
            if w and h:
                g.desenhar(w,h)
                glfw.swap_buffers(janela)
            glfw.poll_events()
    finally:
        if g: g.gpu.liberar()
        glfw.terminate()


if __name__=="__main__":
    main()
