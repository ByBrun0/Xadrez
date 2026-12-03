"""Percorre o tour pela interface real e verifica que a partida fica isolada."""
from pathlib import Path
from tempfile import TemporaryDirectory

import glfw
from unittest.mock import patch
from graficos.tabuleiro import centro
from jogo.configuracao import PLANO
from OpenGL.GL import GL_NO_ERROR, glGetError
from graficos.camera import Camera
from graficos.cena import Cena
from jogo.interface import Interface
from main import criar_janela


def testar():
    janela=criar_janela(False)
    cena=Cena()
    try:
        with TemporaryDirectory() as pasta:
            arquivo=Path(pasta)/"partida.json"
            ui=Interface(janela,Camera(),apresentar=True,arquivo_salvo=arquivo)
            ui.apresentacao.modo="menu"
            ui.partida_iniciada=True
            ui.sessao.selecionar(12)
            ui.sessao.selecionar(28)
            ui.sessao.atualizar(2)
            original=ui.sessao,ui.camera,ui.editor_cor
            posicao=ui.sessao.partida.posicao
            ui.telas.gerar(ui)
            assert "apresentar_trabalho" in [codigo for _,codigo in ui.telas.botoes]
            ui.comando_tela("apresentar_trabalho")
            for i in range(13):
                assert ui.tour.indice==i
                for passo in range(4):
                    ui.atualizar(.2)
                    cena.desenhar(1100,800,ui,0)
                    assert glGetError()==GL_NO_ERROR
                    if i not in (0,12):
                        ui.tecla(janela,glfw.KEY_SPACE,0,glfw.PRESS,0)
                        if passo==2:
                            ui.tecla(janela,glfw.KEY_ENTER,0,glfw.PRESS,0)
                ui.tecla(janela,glfw.KEY_R,0,glfw.PRESS,0)
                assert ui.tour.etapa==0
                ui.tecla(janela,glfw.KEY_RIGHT,0,glfw.PRESS,0)
            ui.tecla(janela,glfw.KEY_3,0,glfw.PRESS,0)
            assert ui.tour.indice==2
            # Projeta as duas casas reais e passa pelos callbacks do mouse.
            import numpy as np
            largura,altura=glfw.get_window_size(janela)
            largura=round(largura*.66)
            proj,vista=ui.camera.matrizes(largura/altura,PLANO)
            def pixel(casa):
                x,z=centro(casa)
                q=proj@vista@np.array((x,PLANO,z,1))
                return ((q[0]/q[3]+1)*largura/2,(1-q[1]/q[3])*altura/2)
            inicio,fim=pixel(27),pixel(44)
            with patch.object(glfw,"get_cursor_pos",return_value=inicio):
                ui.mouse(janela,glfw.MOUSE_BUTTON_LEFT,glfw.PRESS,0)
            ui.mover(janela,*fim)
            assert ui.arraste and ui.arraste.visivel
            with patch.object(glfw,"get_cursor_pos",return_value=fim):
                ui.mouse(janela,glfw.MOUSE_BUTTON_LEFT,glfw.RELEASE,0)
            assert ui.tour.casa==44 and ui.arraste is None
            assert ui.salvar_partidas() and not arquivo.exists()
            ui.tecla(janela,glfw.KEY_ESCAPE,0,glfw.PRESS,0)
            assert (ui.sessao,ui.camera,ui.editor_cor)==original
            assert ui.sessao.partida.posicao==posicao and ui.apresentacao.modo=="menu"
    finally:
        cena.liberar()
        glfw.terminate()


if __name__=="__main__":
    testar()
    print("Tour: treze slides, ações, atalhos e isolamento da sessão passaram.")
