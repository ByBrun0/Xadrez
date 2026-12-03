"""Invariantes da escala, distribuição, navegação e pós-processamento."""
from math import hypot, pi
from unittest.mock import patch

import glfw
import numpy as np
from OpenGL.GL import GL_NO_ERROR, glGetError

from jogo.configuracao import PLANO, QUALIDADES, TOPO_MESA
from graficos.camera import Camera
from graficos.cena import Cena
from graficos.colisao_camera import bloqueado
from graficos.distribuicao import distribuir
from graficos.escala_mundo import METROS_POR_UNIDADE,matrizes_em_metros,metros
from graficos.mapas import MAPAS
from jogo.interface import Interface
from main import criar_janela


def testar_mundo():
    assert TOPO_MESA*METROS_POR_UNIDADE == .8
    camera = Camera()
    p,v = camera.matrizes(1.375,PLANO)
    pm,vm = matrizes_em_metros(p,v)
    posicao = np.array((3.5,PLANO,2.5,1.))
    antes = p@v@posicao
    depois = pm@vm@(posicao*np.array([METROS_POR_UNIDADE]*3+[1.]))
    assert np.allclose(antes/antes[3],depois/depois[3])
    for tema in MAPAS:
        marcos = distribuir(tema,metros)
        assert marcos == distribuir(tema,metros)
        assert len(marcos)>10
        for i,m in enumerate(marcos):
            assert all(hypot(m.x-n.x,m.z-n.z) >= m.raio+n.raio for n in marcos[:i])
            if tema=="faroeste":
                assert abs(m.x+20.)>=m.raio+2.9
        camera.entrar_livre(PLANO,tema)
        assert not bloqueado(camera.livre,tema)
        camera.mover_olhar(1000,-2000)
        camera.atualizar(1)
        assert camera.olhar[1]>1.5 and camera.olhar[0]>2*pi
        for _ in range(25):
            camera.mover_livre(0,0,-1,.12,tema)
            assert not bloqueado(camera.livre,tema)
        camera.restaurar()
        assert camera.livre is None and camera.olhar is None


def testar_render():
    janela = criar_janela(False)
    cena = None
    try:
        ui = Interface(janela,Camera())
        cena = Cena()
        original = ui.camera.guardar()
        ui.tecla(janela,glfw.KEY_F9,0,glfw.PRESS,0)
        assert ui.camera.livre is not None and ui.ocupada
        ui.tecla(janela,glfw.KEY_F9,0,glfw.PRESS,0)
        assert ui.camera.guardar()==original and not ui.ocupada
        ui.cursor = (500,400)
        with patch("jogo.interface.glfw.get_mouse_button",return_value=glfw.PRESS):
            ui.mover(janela,500,180)
        ui.camera.atualizar(1)
        _,vista = ui.camera.matrizes(1100/800,PLANO)
        assert -vista[2,1]>.5 and ui.camera.livre is None and not ui.ocupada
        assert ui.camera.olho_orbital(PLANO)[0][1]>PLANO
        assert ui.ponto_cursor((550,400)) is None
        ui.tecla(janela,glfw.KEY_HOME,0,glfw.PRESS,0)
        ui.camera.atualizar(1)
        assert ui.camera.guardar()==original
        ui.tecla(janela,glfw.KEY_F12,0,glfw.PRESS,0)
        ui.tecla(janela,glfw.KEY_F9,0,glfw.PRESS,0)
        assert ui.camera.livre is not None
        for qualidade in QUALIDADES:
            ui.qualidade = qualidade
            cena.desenhar(1100,800,ui,1.7)
            assert glGetError() == GL_NO_ERROR
        assert cena.pos.disponivel
        ui.tecla(janela,glfw.KEY_ESCAPE,0,glfw.PRESS,0)
        assert ui.camera.guardar() == original and ui.camera.livre is None
    finally:
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__=="__main__":
    testar_mundo()
    testar_render()
    print("Escala metrica, afastamento, camera livre e tres perfis passaram.")
