"""Verifica as entradas e a persistência da edição de clube clássico."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import glfw
from PIL import Image

from jogo import salvamento
from jogo.desafios import mate
from graficos.camera import Camera
from graficos.cena import Cena
from graficos.fotografia import salvar_foto
from jogo.interface import Interface
from main import criar_janela
from xadrez import regras
from xadrez.partida import Partida as Xadrez


def testar(pasta):
    janela = criar_janela(False)
    cena = None
    try:
        arquivo = pasta / "partidas.json"
        ui = Interface(janela, Camera(), apresentar=True, arquivo_salvo=arquivo)

        def tecla(codigo):
            ui.tecla(janela, codigo, 0, glfw.PRESS, 0)

        ui.apresentacao.abrir_aplicativo(ui.camera, "baixa")
        assert ui.apresentacao.duracao == 1.5
        tecla(glfw.KEY_ENTER)
        assert ui.apresentacao.modo == "menu"
        ui.apresentacao.abrir_aplicativo(ui.camera, "normal")
        ui.atualizar(3)
        assert ui.apresentacao.modo == "menu"
        ui.comando_tela("iniciar_xadrez")
        ui.apresentacao.atualizar(4, ui)
        ui.giro_automatico = False
        ui.casa_teclado = 12
        tecla(glfw.KEY_ENTER)
        tecla(glfw.KEY_UP)
        tecla(glfw.KEY_UP)
        tecla(glfw.KEY_ENTER)
        assert ui.sessao.partida.historico[-1].destino == 28
        ui.atualizar(2)
        ui.camera.restaurar(-1)
        ui.casa_teclado = 52
        tecla(glfw.KEY_UP)
        assert ui.casa_teclado == 44
        ui.alternar_revisao()
        ui.comando("registro:0")
        assert ui.revisao.indice == 0
        ui.alternar_revisao()

        ui.painel.aba = "praca"
        ui.painel.abertura = 1
        for largura, altura in ((800, 600), (1100, 800), (1920, 1080)):
            for fator in (1, 1.5):
                imagem = ui.painel.gerar(ui, altura, fator)
                assert imagem.size == (round(276*fator), round(altura*fator))
                esquerda, _ = ui.painel.limites(largura)
                assert ui.painel.clicar(esquerda+100, 561, largura, altura) == "contraste"
        ui.painel.rolar(-6, 600)
        ui.painel.gerar(ui, 600, 1.5)
        assert ui.painel.clicar(800-176, 361, 800, 600) == "contraste"
        ui.comando("contraste")
        assert ui.salvar_partidas()
        assert salvamento.carregar(arquivo)[1]["alto_contraste"]
        antigo = json.loads(arquivo.read_text(encoding="utf-8"))
        del antigo["preferencias"]["alto_contraste"]
        salvamento.gravar(arquivo, antigo)
        assert not salvamento.carregar(arquivo)[1]["alto_contraste"]

        ui.modo_oponente = "maquina"
        assert ui.maquina_pensando
        enquadramento = ui.camera.guardar()
        tecla(glfw.KEY_F12)
        ui.camera.orbitar(25, 10)
        ui.atualizar(2)
        assert not ui.maquina_pensando and len(ui.sessao.partida.historico) == 1
        tecla(glfw.KEY_ENTER)
        assert ui.foto_pendente
        cena = Cena()
        cena.desenhar(1100, 800, ui, 1)
        with Image.open(salvar_foto(pasta / "Capturas", 1100, 800)) as imagem:
            assert imagem.size == (1100, 800)
        tecla(glfw.KEY_ESCAPE)
        assert ui.camera.guardar() == enquadramento
        ui.voltar_menu()
        ui.comando_tela("catalogo")
        ui.comando_tela("mate1")
        partida = ui.sessao.partida
        lance = next(lance for lance in partida.lances() if mate(regras.aplicar(partida.posicao,lance)))
        ui.sessao.executar(lance)
        ui.atualizar(2)
        assert salvamento.carregar_album(ui.arquivo_album, ("mate1",)) == {"mate1"}
        ui.voltar_menu()
        ui.comando_tela("cadeia")
        ui.casa_teclado = 0
        tecla(glfw.KEY_ENTER)
        tecla(glfw.KEY_RIGHT)
        tecla(glfw.KEY_RIGHT)
        tecla(glfw.KEY_UP)
        tecla(glfw.KEY_UP)
        tecla(glfw.KEY_ENTER)
        assert ui.sessao.passos == (18,)
        ui.atualizar(1)
        for direcao in (glfw.KEY_RIGHT, glfw.KEY_RIGHT, glfw.KEY_UP, glfw.KEY_UP):
            tecla(direcao)
        tecla(glfw.KEY_ENTER)
        ui.atualizar(2)
        assert ui.desafio.estado == "Desafio resolvido"

        ui.voltar_menu()
        ui.comando_tela("voltar_inicio")
        ui.comando_tela("continuar")
        ui.apresentacao.atualizar(4, ui)
        tabuleiro = ["."] * 64
        for casa, peca in ((4, "R"), (63, "r"), (48, "P")):
            tabuleiro[casa] = peca
        ui.sessao.partidas[0] = Xadrez(regras.Posicao(tuple(tabuleiro), roques=frozenset()))
        ui.casa_teclado = 48
        tecla(glfw.KEY_ENTER)
        tecla(glfw.KEY_UP)
        tecla(glfw.KEY_ENTER)
        assert len(ui.sessao.promocao) == 4
        tecla(glfw.KEY_D)
        assert ui.sessao.partida.posicao.tabuleiro[56] == "D"
    finally:
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__ == "__main__":
    with TemporaryDirectory() as pasta:
        testar(Path(pasta))
    print("Abertura, teclado, painel, contraste, foto e álbum passaram.")
