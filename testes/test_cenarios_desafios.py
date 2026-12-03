"""Valida as novas posições e as transições da galeria em uma janela GLFW."""
from pathlib import Path
from tempfile import TemporaryDirectory

import glfw

from jogo.desafios import DESAFIOS, Tentativa, catalogo, mate
from graficos.camera import Camera
from graficos.mapas import MAPAS
from jogo.interface import Interface
from main import criar_janela
from jogo.salvamento import carregar
from jogo.sessao import Sessao
from testes.test_arraste import mover_para, pressionar, soltar, terminar
from xadrez import regras


def resultado(codigo, lance):
    desafio = DESAFIOS[codigo]
    sessao = Sessao()
    sessao.lado = int(bool(desafio.capturas))
    sessao.partidas[sessao.lado] = desafio.partida()
    tentativa = Tentativa(desafio)
    sessao.executar(lance)
    sessao.atualizar(10)
    tentativa.atualizar(sessao)
    if sessao.animacao:
        sessao.atualizar(10)
        assert not tentativa.estado
        posicao = sessao.partida.posicao
        final = next(l for l in sessao.partida.lances() if mate(regras.aplicar(posicao,l)))
        sessao.executar(final)
        sessao.atualizar(10)
        tentativa.atualizar(sessao)
    return tentativa.estado == "Desafio resolvido"


def testar_desafios():
    esperados = {"corredor": 1, "defesa": 2, "promocao": 1, "para_tras": 1,
                 "maioria": 1, "longo_alcance": 2, "coroacao": 1}
    for codigo, quantidade in esperados.items():
        lances = DESAFIOS[codigo].partida().lances()
        assert sum(resultado(codigo,lance) for lance in lances) == quantidade, codigo
    dupla = DESAFIOS["defesa_dupla"].partida()
    assert not any(mate(regras.aplicar(dupla.posicao,l)) for l in dupla.lances())
    for lance in dupla.lances():
        seguinte = regras.aplicar(dupla.posicao,lance)
        defesas = [regras.aplicar(seguinte,d) for d in regras.legais(seguinte)]
        esperado = len(defesas) >= 2 and all(
            any(mate(regras.aplicar(p,l)) for l in regras.legais(p)) for p in defesas)
        assert resultado("defesa_dupla", lance) == esperado
    assert resultado("defesa_dupla", regras.Lance(19,20))
    assert len(catalogo(False)) == 6 and len(catalogo(True)) == 5


def testar_interface(arquivo):
    janela = criar_janela(False)
    try:
        ui = Interface(janela, Camera(), apresentar=True, arquivo_salvo=arquivo)
        ui.comando_tela("iniciar_xadrez")
        ui.apresentacao.atualizar(4,ui)
        partidas = tuple(ui.sessao.partidas)
        vista = ui.camera.guardar()
        ui.comando("galeria")
        ui.comando_tela("galeria:mares")
        ui.comando_tela("ver_efeito")
        assert ui.mapa_visual == "mares" and ui.mapa == "dia"
        ui.comando_tela("comparar")
        assert ui.comparacao
        ui.comando_tela("fechar_demo")
        assert ui.camera.guardar() == vista
        ui.comando_tela("colecao:jade")
        ui.telas.gerar(ui)
        for largura, altura in ((800,600),(1920,1080)):
            x,y,w,h = ui.telas.retangulo(largura,altura)
            px = x + 130*w/720
            py = y + 505*h/ui.telas.imagem.height
            assert ui.telas.clicar(px,py,largura,altura) == "aplicar_mapa"
        ui.comando_tela("aplicar_mapa")
        assert ui.mapa == "mares" and tuple(ui.sessao.partidas) == partidas
        ui.comando("galeria")
        ui.comando_tela("pagina_galeria")
        ui.telas.gerar(ui)
        assert all(any(c == f"galeria:{mapa}" for _,c in ui.telas.botoes)
                   for mapa in ("floresta","deserto","faroeste"))
        ui.comando_tela("galeria:faroeste")
        ui.comando_tela("aplicar_mapa")
        assert ui.mapa == "faroeste" and tuple(ui.sessao.partidas) == partidas
        for mapa in MAPAS:
            ui.mapa = mapa
            ui.alto_contraste = True
            ui.sessao.reiniciar()
            ui.camera.restaurar()
            ui.camera.atualizar(2)
            pressionar(ui,"e2")
            mover_para(ui,"e4")
            soltar(ui)
            terminar(ui)
            assert ui.sessao.partida.historico[-1].destino == 28
            assert ui.virar()
            terminar(ui)
            assert ui.sessao.lado == 1
            assert ui.virar()
            terminar(ui)
            assert ui.sessao.lado == 0 and ui.sessao.partida.historico[-1].destino == 28
            vista = ui.camera.guardar()
            ui.tecla(janela,glfw.KEY_F12,0,glfw.PRESS,0)
            assert ui.vista_foto is not None
            ui.tecla(janela,glfw.KEY_ENTER,0,glfw.PRESS,0)
            assert ui.foto_pendente
            ui.tecla(janela,glfw.KEY_ESCAPE,0,glfw.PRESS,0)
            assert ui.vista_foto is None and ui.camera.guardar() == vista
        ui.voltar_menu()
        assert carregar(arquivo)[1]["colecao"] == "jade"
        conteudo = arquivo.read_bytes()
        ui.comando_tela("catalogo")
        ui.comando_tela("corredor")
        ui.sessao.executar(regras.Lance(0,8))
        assert not ui.sobreposicao
        ui.atualizar(5)
        assert ui.sobreposicao == "fim_desafio"
        ui.telas.gerar(ui)
        assert any(c == "dica_desafio" for _,c in ui.telas.botoes)
        ui.comando_tela("dica_desafio")
        assert ui.desafio.dica_visivel
        ui.comando_tela("repetir_desafio")
        ui.sessao.executar(regras.Lance(0,56))
        ui.atualizar(5)
        assert "corredor" in ui.album
        ui.comando_tela("proximo_desafio")
        assert ui.desafio.desafio is DESAFIOS["defesa"]
        assert ui.salvar_partidas() and arquivo.read_bytes() == conteudo
    finally:
        glfw.terminate()


if __name__ == "__main__":
    testar_desafios()
    with TemporaryDirectory() as pasta:
        testar_interface(Path(pasta)/"partidas.json")
    print("Galeria, coleções, soluções e cartões de desafio passaram.")
