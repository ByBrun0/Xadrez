"""Os finais prestam contas à sessão; as prévias usam sessões descartáveis."""
from pathlib import Path
from tempfile import TemporaryDirectory
import wave
from unittest.mock import MagicMock, patch

import glfw
from OpenGL.GL import GL_NO_ERROR, glGetError

from jogo.audio_cinema import AudioCinema, gerar
from jogo.cinematica import Cinema, ROTEIRO, desfecho
from jogo.cinematica_demo import criar_demo
from graficos.camera import Camera
from graficos.cena import Cena
from graficos.mapas import MAPAS
from jogo.interface import Interface
from main import criar_janela


def testar():
    janela = criar_janela(False)
    cena = None
    try:
        with TemporaryDirectory() as pasta:
            arquivo = Path(pasta)/"partida.json"
            ui = Interface(janela,Camera(),apresentar=True,arquivo_salvo=arquivo)
            ui.preferencias_cinema["som_cinema"] = False
            cena = Cena()
            original = ui.sessao
            posicoes = tuple(p.posicao for p in original.partidas)
            original_vista = ui.camera.guardar()
            ui.abrir_intro(automatica=True)
            vistos = []
            for _ in range(8):
                vistos.append(ui.mapa_visual)
                cena.desenhar(1100,800,ui,2.1)
                assert glGetError()==GL_NO_ERROR
                ui.atualizar(5.)
            assert tuple(vistos)==tuple(ROTEIRO) and set(vistos)==set(MAPAS)
            ui.atualizar(4.)
            assert ui.cinema is None and ui.camera.guardar()==original_vista
            ui.abrir_intro(automatica=True)
            assert ui.cinema is None
            ui.comando_tela("rever_intro")
            ui.tecla(janela,glfw.KEY_ENTER,0,glfw.PRESS,0)
            assert ui.cinema is None
            ui.apresentacao.modo = "jogo"
            ui.sessao.partidas[0] = criar_demo(False,"vitoria").partida
            ui.atualizar(.016)
            assert ui.cinema is None and ui.apresentacao.modo=="resultado"
            assert desfecho(ui.sessao.partida,0,"maquina").casa is not None
            outra = Interface(janela,Camera(),apresentar=True,arquivo_salvo=arquivo)
            assert outra.preferencias_cinema["intro_vista"]
            faixa = Path(pasta)/"teste.wav"
            gerar(faixa,"faroeste-vitoria",6)
            with wave.open(str(faixa)) as wav:
                assert wav.getnframes() == wav.getframerate()*6
            som = AudioCinema(Path(pasta)/"audio")
            with patch("jogo.audio_cinema.winsound",MagicMock(SND_FILENAME=1,SND_ASYNC=2,SND_NODEFAULT=4)) as win:
                som.tocar(Cinema(ui.camera))
                assert som.ativo
                win.PlaySound.assert_called_once_with(str(som.pasta/"intro.wav"),7)
                som.parar()
                assert not som.ativo
                win.PlaySound.assert_called_with(None,0)
    finally:
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__=="__main__":
    testar()
    print("Abertura, resultado direto, pulo, repetição e preferências passaram.")
