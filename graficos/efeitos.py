"""Movimentos decorativos por funções paramétricas, aulas 20–22 e BEND da 24."""
import math

from jogo.animacao import suave
from .malhas import translacao, rotacao, escala
from .mapas import ILHAS_JARDIM
from .escala_mundo import ARVORES_PRACA, TREE_SCALE, metros
from .vegetacao import criar_modelo


def folha():
    return criar_modelo("Folha solta")


def folhas_em_movimento(tempo, quantidade, vendaval=False):
    arvores = ILHAS_JARDIM if vendaval else ARVORES_PRACA
    for i in range(quantidade):
        x, z, altura = arvores[i % 4]
        fase = (tempo * 0.42 + i * 0.71) % 5.3
        x += 1.0 * math.sin(tempo * 0.65 + i * 1.7)
        z += 0.8 * math.cos(tempo * 0.45 + i)
        topo = metros(TREE_SCALE["ventos" if vendaval else "dia"])*.86
        y = altura+.6+topo*(1-fase/5.3)
        if vendaval:
            x += fase*.66
            z += 1.4*math.sin(fase*1.65+i)
            # Trajetória com aceleração vertical, como na Aula 25.
            y = altura+.22+topo*(1-(fase/5.3)**1.4) + .20*math.sin(fase*2+i)
        tamanho = suave(min(1, fase/0.3, (5.3-fase)/0.3))
        yield translacao(x, y, z) @ rotacao(tempo * 30 + i * 45) @ rotacao(tempo*83+i*27, "x") @ escala(.48*max(0.001,tamanho))
