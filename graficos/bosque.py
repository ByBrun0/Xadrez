"""Instâncias das árvores existentes. Matrizes e malhas ficam residentes na GPU."""
from collections import defaultdict
import numpy as np
from random import Random

from .distribuicao import distribuir, ARVORES_CLAREIRA
from .escala_mundo import ARVORES_PRACA, TREE_SCALE, metros
from .malhas import escala, rotacao, translacao
from .mapas import ILHAS_JARDIM
from .vegetacao import ARVORES, criar_modelo


def plantio(tema):
    if tema not in TREE_SCALE:
        return
    rng = Random(32)
    if tema in ("dia","ventos"):
        pontos = ILHAS_JARDIM if tema=="ventos" else ARVORES_PRACA
        locais = [(x,y+.22 if tema=="ventos" else .6,z) for x,z,y in pontos]
    elif tema=="floresta":
        locais = [(x,0,z) for x,z in ARVORES_CLAREIRA]
    else:
        locais = [(x,.01,z) for x,z in ((-10.5,-11.8),(-17.8,-14.2),(-23.1,-6.5),(-21.,1.7),(-12.7,2.6))]
    especies = {"dia":(0,), "ventos":(4,), "deserto":(3,), "floresta":(1,2,1,5)}
    for i,(x,y,z) in enumerate(locais):
        h = metros(TREE_SCALE[tema])*rng.uniform(.88,1.)
        yield -1,ARVORES[especies[tema][i%len(especies[tema])]],i%3,translacao(x,y,z)@rotacao(rng.randrange(360))@escala(h)
    for m in distribuir(tema,metros):
        if m.tipo=="ilha":
            h = metros(TREE_SCALE[tema])*rng.uniform(.88,1.)
            y = m.y+.12*m.dimensoes[1]
        elif m.tipo.startswith("arvore"):
            h,y = m.dimensoes[1],m.y
        else:
            continue
        nome = ARVORES[rng.choice(especies[tema])]
        yield m.setor//2,nome,m.cor%2,translacao(m.x,y,m.z)@rotacao(m.angulo)@escala(h)


def cobre_tabuleiro(centros, alturas, olho):
    # Testa a linha entre o olho e o centro do tabuleiro no espaço do mundo.
    from jogo.configuracao import PLANO
    alvo = np.array((0.,PLANO,0.))
    linha = olho-alvo
    t = (centros-alvo)@linha/max(linha@linha,1e-6)
    proximos = alvo + np.clip(t,0,1)[:,None]*linha
    delta = centros-proximos
    return ((t>0) & (np.linalg.norm(delta[:,(0,2)],axis=1)<alturas*.46+2.3)
            & (np.abs(delta[:,1])<alturas*.61))


class Bosque:
    def __init__(self,gpu):
        self.gpu = gpu
        self.lotes = {}
        self.modelos = {}

    def preparar(self,tema):
        grupos = defaultdict(list)
        for setor,nome,seed,matriz in plantio(tema):
            grupos[nome,seed].append(matriz)
        lotes = []
        for (nome,seed),matrizes in grupos.items():
            matrizes = np.asarray(matrizes,dtype=np.float32)
            alturas = np.linalg.norm(matrizes[:,:3,1],axis=1)
            centros = matrizes[:,:3,3].copy()
            centros[:,1] += alturas*.5
            lotes.append((nome,seed,matrizes,centros,alturas,{}))
        self.lotes[tema] = lotes

    def desenhar(self,tema,projecao,vista,tempo,forca,proteger_tabuleiro=False):
        if tema not in self.lotes:
            self.preparar(tema)
        if not self.lotes[tema]:
            return
        clip = projecao@vista
        planos = np.array([clip[3]+sinal*linha for linha in clip[:3] for sinal in (-1,1)])
        planos /= np.linalg.norm(planos[:,:3],axis=1)[:,None]
        olho = -vista[:3,:3].T@vista[:3,3]
        for nome,seed,matrizes,centros,alturas,cache in self.lotes[tema]:
            margens = centros@planos[:,:3].T+planos[:,3]
            visivel = np.all(margens >= -alturas[:,None]*1.1,axis=1)
            if proteger_tabuleiro:
                visivel &= ~cobre_tabuleiro(centros,alturas,olho)
            distancia = np.linalg.norm(centros-olho,axis=1)
            distante = distancia > alturas*2.8
            for lod in (False,True):
                indices = np.flatnonzero(visivel & (distante==lod))
                if not indices.size:
                    continue
                chave = nome,seed,lod
                selecao = tuple(indices)
                if lod not in cache:
                    if chave not in self.modelos:
                        self.modelos[chave] = self.gpu.malha(criar_modelo(*chave))
                    recurso,_ = self.gpu.lote(None,matrizes[indices],recurso=self.modelos[chave],dinamico=True)
                else:
                    recurso,anterior = cache[lod]
                    if anterior!=selecao:
                        self.gpu.atualizar_lote(recurso,matrizes[indices])
                cache[lod] = recurso,selecao
                self.gpu.desenhar(recurso,quantidade=len(indices),brisa=(tempo,forca))
