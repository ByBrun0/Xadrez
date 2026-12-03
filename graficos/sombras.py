"""Projeção planar da aula 26 com silhuetas de baixa resolução."""
import numpy as np
from OpenGL.GL import (
    GL_BLEND, GL_EQUAL, GL_FALSE, GL_INCR, GL_KEEP, GL_ONE_MINUS_SRC_ALPHA,
    GL_SRC_ALPHA, GL_STENCIL_BUFFER_BIT, GL_STENCIL_TEST, GL_TRUE,
    glBlendFunc, glClear, glDepthMask, glDisable, glEnable, glStencilFunc,
    glStencilMask, glStencilOp,
)

from jogo.configuracao import PLANO
from .malhas import Malha, revolucao, rotacao
from .mapas import LANTERNAS_MESA

ALTURA_SOMBRA = PLANO + 0.003
AMOSTRAS = ((0,0),(-.10,.14),(.10,-.14),(.11,.10),(-.11,-.10))
PERFIS = {
    "P": ((0.33,0), (0.18,0.23), (0.11,0.52), (0.22,0.78), (0,1.02)),
    "T": ((0.34,0), (0.22,0.28), (0.22,0.83), (0.31,0.92), (0.30,1.18), (0,1.18)),
    "C": ((0.34,0), (0.24,0.26), (0.16,0.75), (0.27,1.12), (0,1.48)),
    "B": ((0.34,0), (0.19,0.28), (0.13,0.83), (0.22,1.12), (0,1.5)),
    "D": ((0.34,0), (0.20,0.28), (0.14,0.93), (0.28,1.37), (0.08,1.47), (0,1.47)),
    "R": ((0.34,0), (0.21,0.28), (0.16,0.94), (0.25,1.21), (0.10,1.52), (0,1.65)),
}


class Sombras:
    def __init__(self, gpu):
        self.gpu = gpu
        self.lotes = [gpu.malha(Malha()) for _ in AMOSTRAS]
        self.contato = gpu.malha(Malha())
        self.disco = np.asarray(revolucao(((0, 0), (0.36, 0)), 12).vertices, dtype=np.float32)
        self.chave_contato = None
        self.chave = None
        self.perfis = {}
        for damas in (False, True):
            perfis = ({"P": ((0.35,0), (0.35,0.2), (0,0.2)),
                       "D": ((0.35,0), (0.35,0.4), (0,0.4))} if damas else PERFIS)
            for nome, perfil in perfis.items():
                for setores in (8,14):
                    malha = revolucao(perfil,setores)
                    self.perfis[damas,nome,setores] = np.asarray(malha.vertices,dtype=np.float32)

    def projetar(self, instancias, damas, mapa, amostras):
        # Cada lote conta uma vez por pixel. A sobreposição dos três lotes
        # escurece o centro e deixa as bordas mais leves.
        chave = (instancias,damas,mapa,amostras)
        if self.chave != chave:
            grupos = [[] for _ in range(amostras)]
            for peca, x, y, z, tamanho, tombo in instancias:
                if tamanho < 0.005 or abs(x) > 5 or abs(z) > 5:
                    continue
                dados = self.perfis[damas,peca.upper(),14 if amostras>3 else 8]
                pontos = dados[:, :3]
                if tombo:
                    pontos = pontos @ rotacao(tombo, "z")[:3, :3].T
                pontos = pontos * tamanho + (x, y, z)
                altura = np.maximum(pontos[:, 1:2], 0)
                horizontal = pontos[:, (0, 2)]
                if mapa.noite:
                    luz_x, luz_z = min(LANTERNAS_MESA, key=lambda pos: (pos[0]-x)**2+(pos[1]-z)**2)
                    # Reflete o ângulo da lanterna numa elevação útil para a mesa inteira.
                    direcao = (np.array((luz_x, luz_z)) - (x, z)) / 9
                else:
                    luz_x, luz_y, luz_z = mapa.astro
                    direcao = np.array((luz_x, luz_z)) / (2.5 * luz_y)
                for grupo, desvio in zip(grupos, AMOSTRAS):
                    projetados = horizontal - altura * (direcao + desvio)
                    vertices = dados.copy()
                    vertices[:, (0, 2)] = projetados
                    vertices[:, 1] = ALTURA_SOMBRA
                    grupo.append(vertices)
            for indice, grupo in enumerate(grupos):
                malha = Malha()
                if grupo:
                    malha.vertices = np.concatenate(grupo)
                self.lotes[indice] = self.gpu.substituir_malha(self.lotes[indice], malha)
            self.chave = chave

    def preparar_contato(self, instancias):
        chave = tuple((x, z, tamanho) for _, x, _, z, tamanho, _ in instancias
                      if abs(x) < 4.4 and abs(z) < 4.4 and tamanho >= 0.005)
        if chave == self.chave_contato:
            return
        malha = Malha()
        if chave:
            dados = np.array(chave, dtype=np.float32)
            vertices = np.tile(self.disco, (len(chave), 1, 1))
            vertices[:, :, :3] *= dados[:, None, 2:3]
            vertices[:, :, 0] += dados[:, None, 0]
            vertices[:, :, 1] = ALTURA_SOMBRA
            vertices[:, :, 2] += dados[:, None, 1]
            malha.vertices = vertices.reshape(-1, vertices.shape[-1])
        self.contato = self.gpu.substituir_malha(self.contato, malha)
        self.chave_contato = chave

    def desenhar(self, instancias, damas, mapa, amostras, chuva=False):
        if amostras:
            self.projetar(instancias,damas,mapa,amostras)
            lotes = self.lotes[:amostras]
            opacidade = (0.085 if mapa.noite or chuva else 0.14)*3/amostras
        else:
            self.preparar_contato(instancias)
            lotes = (self.contato,)
            opacidade = 0.26

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glDepthMask(GL_FALSE)
        glEnable(GL_STENCIL_TEST)
        glStencilMask(0xFF)
        glStencilFunc(GL_EQUAL, 0, 0xFF)
        glStencilOp(GL_KEEP, GL_KEEP, GL_INCR)
        try:
            for lote in lotes:
                glClear(GL_STENCIL_BUFFER_BIT)
                self.gpu.desenhar(lote, luz=False, sombra=opacidade)
        finally:
            glDisable(GL_STENCIL_TEST)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
