"""Tonalidade por coleção e conversão dos controles da galeria."""
from colorsys import hsv_to_rgb, rgb_to_hsv


class EditorCor:
    def __init__(self):
        self.modo = "RGB"
        self.valores = (1., 1., 1.)
        self.tons = {}
        self.alfa = 1.
        self.hsv = (0.,0.,1.)

    def escolher(self,colecao,h,s,v):
        self.tons[colecao]=hsv_to_rgb(h,s,v)
        self.abrir(colecao,self.modo)
        self.hsv=(h,s,v)
        if self.modo=="HSV":
            self.valores=self.hsv

    def abrir(self, colecao, modo):
        rgb = self.tons.get(colecao, (1., 1., 1.))
        self.hsv=rgb_to_hsv(*rgb)
        self.modo = modo
        if modo == "RGB":
            self.valores = rgb
        elif modo == "HSV":
            self.valores = rgb_to_hsv(*rgb)
        else:
            maior = max(rgb)
            self.valores = tuple(1-c/maior if maior else 0. for c in rgb) + (1-maior,)

    def ajustar(self, colecao, canal, passo):
        if canal == "A":
            self.alfa = max(0., min(1., round(self.alfa+passo, 2)))
            return
        valores = list(self.valores)
        i = self.modo.index(canal)
        valores[i] = max(0., min(1., round(valores[i]+passo, 2)))
        self.valores = tuple(valores)
        if self.modo == "HSV":
            rgb = hsv_to_rgb(*valores)
        elif self.modo == "CMYK":
            rgb = tuple((1-c)*(1-valores[3]) for c in valores[:3])
        else:
            rgb = self.valores
        self.tons[colecao] = tuple(rgb)
        self.hsv=self.valores if self.modo=="HSV" else rgb_to_hsv(*rgb)
