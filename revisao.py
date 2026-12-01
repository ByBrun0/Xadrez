"""Reconstitui o histórico com as mesmas regras da partida ativa."""
from damas import regras as regras_damas
from xadrez import regras as regras_xadrez


def coordenada(casa):
    return f"{'abcdefgh'[casa % 8]}{1 + casa // 8}"


def descrever(lance, damas):
    if damas:
        separador = " × " if lance.capturadas else " → "
        return separador.join(coordenada(casa) for casa in (lance.origem, *lance.pousos))
    promocao = f" = {lance.promocao}" if lance.promocao else ""
    return f"{coordenada(lance.origem)} → {coordenada(lance.destino)}{promocao}"


class Revisao:
    def __init__(self, partida, lado):
        self.lado = lado
        self.lances = tuple(partida.historico)
        regras = regras_damas if lado else regras_xadrez
        self.posicoes = [partida.posicao_inicial]
        for lance in self.lances:
            self.posicoes.append(regras.aplicar(self.posicoes[-1], lance))
        self.indice = len(self.lances)

    @property
    def total(self):
        return len(self.lances)

    @property
    def posicao(self):
        return self.posicoes[self.indice]

    @property
    def lance(self):
        return self.lances[self.indice - 1] if self.indice else None

    @property
    def legenda(self):
        return descrever(self.lance, self.lado) if self.lance else "Posição inicial"

    def ir(self, indice):
        self.indice = max(0, min(self.total, indice))
