"""Posições de demonstração em sessões que nunca participam do salvamento."""
from damas.partida import Partida as Damas
from damas.regras import Posicao as PosicaoDamas
from jogo.sessao import Sessao
from xadrez.partida import Partida as Xadrez
from xadrez.regras import Posicao as PosicaoXadrez


def criar_demo(damas, tipo):
    sessao = Sessao()
    sessao.lado = int(damas)
    tabuleiro = ["."]*64
    if damas:
        tabuleiro[0], tabuleiro[9] = "P","p"
    else:
        tabuleiro[56],tabuleiro[42],tabuleiro[49] = "r","R","D"
    turno = 1 if damas else -1
    if tipo=="derrota":
        tabuleiro = [p.swapcase() for p in reversed(tabuleiro)]
        turno = -turno
    if damas:
        partida = Damas(PosicaoDamas(tuple(tabuleiro),turno))
        if tipo!="empate":
            partida.jogar(partida.lances()[0])
    else:
        partida = Xadrez(PosicaoXadrez(tuple(tabuleiro),turno,frozenset()))
    if tipo=="empate":
        partida.resultado = "Empate por acordo"
    sessao.partidas[sessao.lado] = partida
    return sessao
