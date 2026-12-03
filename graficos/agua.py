"""Discos subdivididos para o deslocamento de vértices da Aula 27."""
from .malhas import escala, revolucao, translacao
from .particulas import ALTURA_AGUA, CENTROS_FONTES
from OpenGL.GL import (GL_BLEND, GL_ONE_MINUS_SRC_ALPHA, GL_SRC_ALPHA, glBlendFunc,
                       glDisable, glEnable)


class Agua:
    def __init__(self, gpu):
        self.gpu = gpu
        self.discos = {}
        self.lago = {}
        self.animada = True
        for baixa, aneis, setores in ((False, 14, 32), (True, 6, 16)):
            perfil = tuple((1.43*i/aneis, ALTURA_AGUA) for i in range(aneis+1))
            self.discos[baixa] = gpu.malha(revolucao(perfil, setores))
            anel = 24 if baixa else 44
            perfil = tuple((1.43*i/anel, 0) for i in range(anel+1))
            perfil += ((3.,0),(6.,0),(12.,0))
            self.lago[baixa] = gpu.malha(revolucao(perfil, 52 if baixa else 80))
        self.modelos = tuple(translacao(x, 0, z) for x, z in CENTROS_FONTES)

    def desenhar(self, tempo, noite, baixa):
        cor = (.055, .20, .25) if noite else (.07, .33, .36)
        ondas = (tempo, float(not baixa), 0.) if self.animada else None
        for modelo in self.modelos:
            self.gpu.desenhar(self.discos[baixa], modelo, cor, luz=False, ondas=ondas)

    def desenhar_lago(self, tempo, baixa, efeito, ressaca=False):
        matriz = translacao(0,-1.03,0)@escala(59,27 if ressaca else 16,59)
        ondas = (tempo*(.92 if ressaca else .64), float(not baixa), 2.) if self.animada and efeito else None
        if ondas is not None:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        try:
            self.gpu.desenhar(self.lago[baixa],matriz,(.035,.22,.33),luz=False,ondas=ondas,
                             opacidade=.62)
        finally:
            glDisable(GL_BLEND)

    def desenhar_oasis(self, tempo, baixa):
        matriz = translacao(-15.8,.025,-5.3)@escala(3.9,.65,5.2)
        ondas = (tempo*.74, float(not baixa), 1.) if self.animada else None
        self.gpu.desenhar(self.discos[baixa], matriz, (.075,.35,.32), luz=False, ondas=ondas)

    def desenhar_festival(self, tempo, baixa, efeito):
        matriz = translacao(0,-.70,0)@escala(51,3.5,51)
        ondas = (tempo*.8,0.,3.) if self.animada and efeito else None
        self.gpu.desenhar(self.lago[baixa],matriz,(.045,.054,.12),luz=False,ondas=ondas)
