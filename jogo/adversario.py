"""Oponente local que busca lances usando os motores de regras do projeto."""
from time import perf_counter

from damas import regras as regras_damas
from xadrez import regras as regras_xadrez
from xadrez.partida import material_morto


_VALOR_XADREZ = {"P": 100, "C": 320, "B": 335, "T": 500, "D": 930, "R": 0, ".": 0}
_VALOR_DAMAS = {"P": 100, "D": 280}
_BONUS_XADREZ = {"P": (7, 2), "C": (0, 5), "B": (1, 3),
                 "T": (2, 1), "D": (0, 1), "R": (-4, -2)}
_VITORIA = 100_000
_INFINITO = 2 * _VITORIA

# Prazo em segundos, profundidade em xadrez, profundidade em damas
# e extensão para capturas forçadas nas damas.
_NIVEIS = {"casual": (0.25, 2, 3, 0), "estrategica": (1.1, 4, 6, 2)}


def _centro(casa):
    coluna, linha = casa % 8, casa // 8
    return 14 - abs(2 * coluna - 7) - abs(2 * linha - 7)


def _avaliar(posicao, damas):
    pontos = 0
    for casa, peca in enumerate(posicao.tabuleiro):
        if peca == ".":
            continue
        cor = regras_xadrez.cor(peca)
        tipo = peca.upper()
        linha = casa // 8
        avancou = linha if cor == 1 else 7 - linha
        if damas:
            peso_avanco = 6 if tipo == "P" else 0
            peso_centro = 2
            material = _VALOR_DAMAS[tipo]
        else:
            peso_avanco, peso_centro = _BONUS_XADREZ[tipo]
            material = _VALOR_XADREZ[tipo]
        pontos += cor * (material + peso_avanco * avancou + peso_centro * _centro(casa))
    return posicao.turno * pontos


class _PrazoEncerrado(Exception):
    pass


class _Busca:
    def __init__(self, regras, damas, prazo, cancelado):
        self.regras = regras
        self.damas = damas
        self.prazo = prazo
        self.cancelado = cancelado

    def interrompida(self):
        return self.cancelado is not None and self.cancelado()

    def verificar_prazo(self):
        if self.interrompida() or perf_counter() >= self.prazo:
            raise _PrazoEncerrado

    def ordenar(self, posicao, lances):
        tabuleiro = posicao.tabuleiro

        def prioridade(lance):
            centro = _centro(lance.destino)
            if self.damas:
                captura = sum(_VALOR_DAMAS[tabuleiro[casa].upper()] for casa in lance.capturadas)
                linha_promocao = 7 if posicao.turno == 1 else 0
                promove = tabuleiro[lance.origem].upper() == "P" and lance.destino // 8 == linha_promocao
                return captura * 10 + 180 * promove + centro
            atacante = tabuleiro[lance.origem].upper()
            vitima = tabuleiro[lance.destino].upper()
            if atacante == "P" and lance.destino == posicao.passagem:
                vitima = "P"
            captura = 10 * _VALOR_XADREZ[vitima] - _VALOR_XADREZ[atacante] if vitima != "." else 0
            return captura + _VALOR_XADREZ.get(lance.promocao, 0) + centro

        return sorted(lances, key=prioridade, reverse=True)

    def terminal(self, posicao, lances_existem, distancia):
        if not lances_existem:
            if self.damas or regras_xadrez.em_xeque(posicao):
                return -_VITORIA + distancia
            return 0
        if self.damas:
            return 0 if posicao.meios_lances >= 40 else None
        if posicao.meios_lances >= 150 or material_morto(posicao):
            return 0
        return None

    def pontuar(self, posicao, profundidade, alfa, beta, distancia, extensoes):
        self.verificar_prazo()
        lances = self.regras.legais(posicao)
        if profundidade == 0 and (not self.damas or not extensoes):
            # Para identificar mate ou bloqueio basta saber se há algum lance.
            terminal = self.terminal(posicao, next(iter(lances), None) is not None, distancia)
            return _avaliar(posicao, self.damas) if terminal is None else terminal

        lances = list(lances)
        terminal = self.terminal(posicao, bool(lances), distancia)
        if terminal is not None:
            return terminal
        if profundidade == 0:
            # A captura é obrigatória nas damas. Avalia a resposta antes de
            # encerrar a busca para evitar premiar uma troca desfavorável.
            if not lances[0].capturadas:
                return _avaliar(posicao, self.damas)
            profundidade = 1
            extensoes -= 1

        melhor = -_INFINITO
        for lance in self.ordenar(posicao, lances):
            seguinte = self.regras.aplicar(posicao, lance)
            valor = -self.pontuar(seguinte, profundidade - 1, -beta, -alfa,
                                  distancia + 1, extensoes)
            melhor = max(melhor, valor)
            alfa = max(alfa, valor)
            if alfa >= beta:
                break
        return melhor


def escolher_lance(posicao, lado_jogo, dificuldade="casual", *, tempo_maximo=None, cancelado=None):
    """Escolhe um lance legal da posição atual, sem alterar a partida.

    lado_jogo vale 0 no xadrez e 1 nas damas. O prazo é verificado entre
    operações do motor de regras. Uma iteração incompleta mantém a melhor
    escolha já concluída. Sem lance legal ou com cancelamento, retorna None.
    O histórico e os empates que dependem dele são tratados pela partida.
    """
    if lado_jogo not in (0, 1):
        raise ValueError("Jogo desconhecido")
    if dificuldade not in _NIVEIS:
        raise ValueError("Dificuldade desconhecida")
    tempo, profundidade_xadrez, profundidade_damas, extensoes = _NIVEIS[dificuldade]
    damas = lado_jogo == 1
    regras = regras_damas if damas else regras_xadrez
    profundidade_maxima = profundidade_damas if damas else profundidade_xadrez
    orcamento = tempo if tempo_maximo is None else max(0, tempo_maximo)
    busca = _Busca(regras, damas, perf_counter() + orcamento, cancelado)
    if busca.interrompida():
        return None
    lances = busca.ordenar(posicao, regras.legais(posicao))
    if not lances or busca.interrompida():
        return None
    melhor = lances[0]
    if len(lances) == 1:
        return melhor

    try:
        for profundidade in range(1, profundidade_maxima + 1):
            alfa = -_INFINITO
            escolha = melhor
            # Começa pelo melhor lance da última profundidade concluída.
            ordem = [melhor] + [lance for lance in lances if lance != melhor]
            for lance in ordem:
                busca.verificar_prazo()
                seguinte = regras.aplicar(posicao, lance)
                valor = -busca.pontuar(seguinte, profundidade - 1, -_INFINITO, -alfa, 1, extensoes)
                if valor > alfa:
                    alfa, escolha = valor, lance
                if valor == _VITORIA - 1:
                    break
            melhor = escolha
            if alfa >= _VITORIA - profundidade:
                break
    except _PrazoEncerrado:
        pass
    return None if busca.interrompida() else melhor
