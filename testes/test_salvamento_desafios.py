"""Exercita o fluxo de fechar, reabrir e jogar desafios isolados."""
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory

import glfw

from jogo.desafios import DESAFIOS, Tentativa, mate, respostas
from graficos.camera import Camera
from jogo.interface import Interface
from main import criar_janela
from jogo.sessao import Sessao
from xadrez import regras


def testar_solucoes():
    for codigo in ("mate1", "mate2", "cadeia"):
        desafio = DESAFIOS[codigo]
        partida = desafio.partida()
        solucoes = 0
        for lance in partida.lances():
            sessao = Sessao()
            sessao.lado = int(bool(desafio.capturas))
            sessao.partidas[sessao.lado] = desafio.partida()
            tentativa = Tentativa(desafio)
            sessao.executar(lance)
            sessao.atualizar(10)
            tentativa.atualizar(sessao)
            if desafio.mate:
                posicao = regras.aplicar(partida.posicao, lance)
                defesas = respostas(posicao)
                correto = mate(posicao) or (desafio.mate == 2 and bool(defesas)
                    and all(any(map(mate, respostas(defesa))) for defesa in defesas))
            else:
                correto = len(lance.capturadas) == desafio.capturas
            if sessao.animacao:
                assert correto and len(sessao.partida.historico) == 2
                sessao.atualizar(10)
                finalizacoes = [l for l in sessao.partida.lances()
                                if mate(regras.aplicar(sessao.partida.posicao, l))]
                sessao.executar(finalizacoes[0])
                sessao.atualizar(10)
                tentativa.atualizar(sessao)
            assert (tentativa.estado == "Desafio resolvido") == correto
            solucoes += correto
        assert solucoes >= 2, desafio.nome


def testar_reabertura(arquivo):
    janela = criar_janela(False)
    try:
        ui = Interface(janela, Camera(), apresentar=True, arquivo_salvo=arquivo)
        ui.comando_tela("iniciar_xadrez")
        ui.mapa, ui.chuva, ui.qualidade = "noite", True, "baixa"
        ui.giro_automatico = False
        ui.modo_oponente, ui.dificuldade = "maquina", "estrategica"
        xadrez = ui.sessao.partidas[0]
        for _ in range(3):
            assert xadrez.jogar(xadrez.lances()[0])
        ui.sessao.partidas[0].abandonar()
        ui.sessao.lado = 1
        partida = ui.sessao.partida
        aleatorio = Random(26)
        for _ in range(60):
            cadeia = next((lance for lance in partida.lances() if len(lance.pousos) > 1
                           and partida.posicao.turno == 1), None)
            if cadeia:
                break
            assert partida.jogar(aleatorio.choice(partida.lances()))
        assert cadeia
        ui.sessao.selecionar(cadeia.origem)
        ui.sessao.selecionar(cadeia.pousos[0])
        assert ui.sessao.passos == cadeia.pousos[:1]
        passos, destinos = ui.sessao.passos, ui.sessao.destinos
        esperado = [(p.posicao, p.historico, p.resultado, p.repeticoes) for p in ui.sessao.partidas]
        assert ui.salvar_partidas()
    finally:
        glfw.terminate()

    return esperado, passos, destinos


def testar_retomada(arquivo, esperado, passos, destinos):
    janela = criar_janela(False)
    try:
        ui = Interface(janela, Camera(), apresentar=True, arquivo_salvo=arquivo)
        dados = arquivo.read_bytes()
        ui.telas.gerar(ui)
        assert any(codigo == "continuar" for _, codigo in ui.telas.botoes)
        ui.comando_tela("catalogo")
        ui.comando_tela("mate2")
        assert ui.desafio and not ui.virar()
        ui.comando("dica_desafio")
        assert ui.desafio.dica_visivel
        ui.comando("repetir_desafio")
        assert not ui.desafio.dica_visivel
        assert ui.salvar_partidas() and arquivo.read_bytes() == dados
        ui.voltar_menu()
        ui.comando_tela("voltar_inicio")
        ui.comando_tela("continuar")
        assert ui.sessao.lado == 1
        assert ui.sessao.passos == passos and ui.sessao.destinos == destinos
        assert [(p.posicao, p.historico, p.resultado, p.repeticoes)
                for p in ui.sessao.partidas] == esperado
        assert (ui.mapa, ui.chuva, ui.qualidade) == ("dia", True, "baixa")
        assert (ui.modo_oponente, ui.dificuldade, ui.giro_automatico) == (
            "maquina", "estrategica", False)
        arquivo.write_text("{", encoding="utf-8")
        ui = Interface(janela, Camera(), apresentar=True, arquivo_salvo=arquivo)
        assert ui.salvo is None and ui.aviso_salvo
    finally:
        glfw.terminate()


if __name__ == "__main__":
    testar_solucoes()
    with TemporaryDirectory() as pasta:
        arquivo = Path(pasta) / "partidas.json"
        testar_retomada(arquivo, *testar_reabertura(arquivo))
    print("Salvamento, retomada e soluções alternativas passaram.")
