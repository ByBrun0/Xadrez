"""Legalidade, tática e cancelamento do oponente local."""
from threading import Event

from jogo.adversario import escolher_lance
from damas import regras as damas
from xadrez import regras as xadrez
from testes.test_damas import posicao as posicao_damas
from testes.test_xadrez import casa, posicao as posicao_xadrez


def testar():
    abertura = xadrez.inicial()
    for dificuldade in ("casual", "estrategica"):
        # Mesmo com prazo zerado, um lance legal está disponível.
        lance = escolher_lance(abertura, 0, dificuldade, tempo_maximo=0)
        assert lance in xadrez.legais(abertura)
        partida = xadrez.aplicar(abertura, lance)
        resposta = escolher_lance(partida, 0, dificuldade, tempo_maximo=.12)
        assert resposta in xadrez.legais(partida)

    # Brancas têm mate em um e material suficiente para outras jogadas.
    mate = posicao_xadrez({"a8": "r", "c6": "R", "b6": "D"})
    lance = escolher_lance(mate, 0, "estrategica", tempo_maximo=1)
    seguinte = xadrez.aplicar(mate, lance)
    assert xadrez.em_xeque(seguinte)
    assert not list(xadrez.legais(seguinte))
    assert escolher_lance(seguinte, 0) is None

    # A máquina deve respeitar toda a sequência de capturas obrigatórias.
    corrente = posicao_damas({"a1": "P", "b2": "p", "d4": "p", "h8": "p"})
    lance = escolher_lance(corrente, 1, "estrategica")
    assert lance.pousos == (casa("c3"), casa("e5"))
    assert lance.capturadas == (casa("b2"), casa("d4"))
    assert lance in damas.legais(corrente)
    assert escolher_lance(posicao_damas({"a1": "p"}), 1) is None

    cancelamento = Event()
    cancelamento.set()
    assert escolher_lance(abertura, 0, cancelado=cancelamento.is_set) is None

    verificacoes = 0

    def cancelado():
        nonlocal verificacoes
        verificacoes += 1
        return verificacoes >= 10

    assert escolher_lance(damas.inicial(), 1, "estrategica", cancelado=cancelado) is None
    print("Lances da máquina, mate, capturas em cadeia e cancelamento passaram.")


if __name__ == "__main__":
    testar()
