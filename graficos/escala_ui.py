"""Desenho em coordenadas lógicas com rasterização na densidade do framebuffer."""
from functools import lru_cache

from PIL import ImageDraw


@lru_cache(maxsize=96)
def redimensionar_fonte(fonte, tamanho):
    return fonte if fonte.size == tamanho else fonte.font_variant(size=tamanho)


class DesenhoEscalado:
    def __init__(self, imagem, fator):
        self.desenho = ImageDraw.Draw(imagem)
        self.fator = fator

    def caixa(self, coordenadas):
        return tuple(round(valor*self.fator) for valor in coordenadas)

    def text(self, posicao, texto, *, font, **estilo):
        tamanho = max(1, round(font.size*self.fator))
        self.desenho.text(self.caixa(posicao), texto, font=redimensionar_fonte(font,tamanho), **estilo)

    def rectangle(self, caixas, *, width=1, **estilo):
        self.desenho.rectangle(self.caixa(caixas), width=max(1,round(width*self.fator)), **estilo)

    def rounded_rectangle(self, caixas, radius=0, *, width=1, **estilo):
        self.desenho.rounded_rectangle(self.caixa(caixas), round(radius*self.fator),
                                       width=max(1,round(width*self.fator)), **estilo)

    def line(self, caixas, *, width=1, **estilo):
        self.desenho.line(self.caixa(caixas), width=max(1,round(width*self.fator)), **estilo)

    def ellipse(self, caixas, **estilo):
        self.desenho.ellipse(self.caixa(caixas), **estilo)
