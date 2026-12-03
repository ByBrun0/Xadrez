"""Galeria interativa da fase 2A. Execute python -m galerias.galeria_vegetacao."""
from math import sin, cos, pi
import numpy as np
import glfw
from OpenGL.GL import (GL_COLOR_BUFFER_BIT, GL_DEPTH_BUFFER_BIT, GL_DEPTH_TEST,
                       glClear, glClearColor, glEnable, glViewport)

from jogo.configuracao import perfil_qualidade
from graficos.camera import Camera
from graficos.mapas import MAPAS
from graficos.malhas import rotacao, translacao
from graficos.renderizador import Renderizador
from graficos.vegetacao import MODELOS, criar_modelo
from main import criar_janela


class Galeria:
    renderizador = Renderizador

    def __init__(self,janela):
        self.janela = janela
        self.gpu = self.renderizador()
        self.camera = Camera()
        self.camera.inclinacao = .24
        self.indice = 0
        self.seed = 1
        self.animar = True
        self.forca = 1.
        self.tempo = 0.
        self.recurso = None
        self.ultimo_cursor = None
        self.selecionar()
        glfw.set_key_callback(janela,self.tecla)
        glfw.set_cursor_pos_callback(janela,self.arrastar)
        glfw.set_scroll_callback(janela,self.zoom)

    def selecionar(self):
        m = criar_modelo(MODELOS[self.indice],self.seed)
        pts = m.vertices[:,:3]
        self.centro = (pts.max(axis=0)+pts.min(axis=0))/2
        self.camera.foco = self.centro.copy()
        self.camera.distancia = max(.8,max(pts.max(axis=0)-pts.min(axis=0))*1.85)
        if self.recurso:
            self.recurso = self.gpu.substituir_malha(self.recurso,m)
        else:
            self.recurso = self.gpu.malha(m)
        self.titulo()

    def titulo(self):
        glfw.set_window_title(self.janela,f"{MODELOS[self.indice]} · seed {self.seed} · {self.recurso[2]//3} tri · vento {self.forca:g} · "
                              "← → modelo | S seed | Espaço animação | V vento | arraste e roda")

    def tecla(self,w,key,scan,acao,mods):
        if acao!=glfw.PRESS:
            return
        if key in (glfw.KEY_LEFT,glfw.KEY_RIGHT):
            self.indice = (self.indice+(1 if key==glfw.KEY_RIGHT else -1))%len(MODELOS)
        elif key==glfw.KEY_S:
            self.seed += 1
        elif key==glfw.KEY_SPACE:
            self.animar = not self.animar
            return
        elif key==glfw.KEY_V:
            self.forca = {0.:1.,1.:2.,2.:0.}[self.forca]
            self.titulo()
            return
        elif key==glfw.KEY_ESCAPE:
            glfw.set_window_should_close(w,True)
            return
        else:
            return
        self.selecionar()

    def arrastar(self,w,x,y):
        if self.ultimo_cursor and glfw.get_mouse_button(w,glfw.MOUSE_BUTTON_LEFT)==glfw.PRESS:
            dx,dy = x-self.ultimo_cursor[0],y-self.ultimo_cursor[1]
            self.camera.angulo += dx*.008
            self.camera.inclinacao = max(-1.48,min(1.48,self.camera.inclinacao+dy*.007))
        self.ultimo_cursor = x,y

    def zoom(self,w,dx,dy):
        self.camera.distancia = max(.4,min(5,self.camera.distancia*.9**dy))

    def desenhar(self,largura,altura):
        glViewport(0,0,largura,altura)
        glEnable(GL_DEPTH_TEST)
        glClearColor(.16,.21,.23,1)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        a,h = self.camera.angulo,self.camera.inclinacao
        self.camera.livre = self.centro+self.camera.distancia*np.array([sin(a)*cos(h),sin(h),cos(a)*cos(h)])
        self.camera.olhar = (pi,-h)
        self.gpu.iniciar(*self.camera.matrizes(largura/altura,0))
        self.gpu.configurar_mapa(MAPAS["dia"],perfil_qualidade("normal"),altura)
        modelo = None
        if MODELOS[self.indice] in ("Folha solta","Pétalas"):
            t = self.tempo%3
            modelo = (translacao(*self.centro)@translacao(.11*sin(3*t),.23-.15*t,0)
                      @rotacao(100*t)@rotacao(65*t,"x")@translacao(*-self.centro))
        self.gpu.desenhar(self.recurso,modelo,brisa=(self.tempo,self.forca))


def main(classe=Galeria):
    w = criar_janela()
    g = classe(w)
    try:
        anterior = glfw.get_time()
        while not glfw.window_should_close(w):
            agora = glfw.get_time()
            if g.animar:
                g.tempo += min(.1,agora-anterior)
            anterior = agora
            largura,altura = glfw.get_framebuffer_size(w)
            if largura and altura:
                g.desenhar(largura,altura)
                glfw.swap_buffers(w)
            glfw.poll_events()
    finally:
        g.gpu.liberar()
        glfw.terminate()


if __name__=="__main__":
    main()


