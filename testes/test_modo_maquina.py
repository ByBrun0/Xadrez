"""Integração do turno da máquina, revisão e renderização da Aula 25."""
from time import perf_counter, sleep

import glfw
from OpenGL.GL import GL_NO_ERROR, glGetError

from graficos.camera import Camera
from graficos.cena import Cena
from jogo.interface import Interface
from main import criar_janela
from testes.test_apresentacao import clicar_tela, concluir_apresentacao
from testes.test_interface import avancar, clicar_casa


def tecla(ui, codigo):
    ui.tecla(ui.janela, codigo, 0, glfw.PRESS, 0)


def resposta(ui):
    limite = perf_counter() + 3
    while len(ui.sessao.partida.historico) < 2 and perf_counter() < limite:
        ui.atualizar(0.02)
        sleep(0.005)
    assert len(ui.sessao.partida.historico) == 2
    assert ui.sessao.partida.posicao.turno == 1
    avancar(ui)


def testar():
    janela = criar_janela(False)
    cena = None
    ui = Interface(janela, Camera(), apresentar=True)
    try:
        cena = Cena()
        cena.preparar_previas(ui)
        assert ui.apresentacao.modo == "menu" and ui.mapa == "dia"
        clicar_tela(ui, "oponente")
        clicar_tela(ui, "dificuldade")
        clicar_tela(ui, "chuva")
        assert (ui.modo_oponente, ui.dificuldade, ui.chuva) == ("maquina", "estrategica", True)
        clicar_tela(ui, "iniciar_xadrez")
        concluir_apresentacao(ui)
        angulo = ui.camera.angulo
        clicar_casa(ui, "e2")
        clicar_casa(ui, "e4")
        avancar(ui)
        clicar_casa(ui, "e7")
        assert ui.sessao.selecao is None
        resposta(ui)
        assert ui.camera.angulo == angulo
        assert ui.ultimo_lance_texto

        partida_xadrez = ui.sessao.partida
        posicao = partida_xadrez.posicao
        tecla(ui, glfw.KEY_L)
        tecla(ui, glfw.KEY_HOME)
        assert ui.revisao.indice == 0 and ui.posicao_exibida == partida_xadrez.posicao_inicial
        tecla(ui, glfw.KEY_RIGHT)
        assert ui.revisao.indice == 1 and ui.posicao_exibida.turno == -1
        tecla(ui, glfw.KEY_END)
        assert ui.posicao_exibida == posicao
        clicar_casa(ui, "e4")
        assert partida_xadrez.posicao == posicao
        tecla(ui, glfw.KEY_ESCAPE)
        assert ui.revisao is None and partida_xadrez.posicao == posicao

        assert ui.virar()
        avancar(ui)
        assert ui.sessao.lado == 1
        lance = ui.sessao.partida.lances()[0]
        clicar_casa(ui, lance.origem)
        clicar_casa(ui, lance.destino)
        avancar(ui)
        resposta(ui)
        assert ui.sessao.partidas[0] is partida_xadrez

        # A troca de nível gráfico preserva a partida e o clima.
        for qualidade in ("normal", "baixa"):
            ui.qualidade = qualidade
            for mapa in ("dia", "lanternas"):
                ui.mapa = mapa
                cena.desenhar(1100, 800, ui, 3.0)
                assert glGetError() == GL_NO_ERROR
        assert ui.chuva and len(ui.sessao.partida.historico) == 2

        # Reiniciar durante o turno da máquina invalida a resposta pendente.
        lance = ui.sessao.partida.lances()[0]
        clicar_casa(ui, lance.origem)
        for casa in lance.pousos:
            clicar_casa(ui, casa)
            avancar(ui)
        assert ui.vez_da_maquina
        tecla(ui, glfw.KEY_N)
        assert ui.confirmacao
        tecla(ui, glfw.KEY_ENTER)
        for _ in range(20):
            ui.atualizar(0.02)
            sleep(0.005)
        assert not ui.sessao.partida.historico and ui.sessao.partida.posicao.turno == 1
        assert ui.sessao.partidas[0] is partida_xadrez
        print("Máquina em xadrez e damas, reinício, revisão e partículas passaram.")
    finally:
        ui.turno_maquina.cancelar()
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__ == "__main__":
    testar()
