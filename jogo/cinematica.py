"""Roteiro visual determinístico. A linha do tempo só movimenta a câmera."""
from dataclasses import dataclass
from math import pi

import numpy as np

from jogo.animacao import suave
from graficos.mapas import MAPAS
from graficos.tabuleiro import centro


ROTEIRO = {
    "dia": ("Ao pé da fonte, uma bússola trazia o convite para um torneio em oito mundos.", "Chafariz em festa", (.9,.75,.42), 0),
    "floresta": ("A primeira trilha despertou no coração da floresta.", "Coroa de vaga-lumes", (.57,1.,.47), 1),
    "faroeste": ("Os trilhos levaram o tabuleiro até a última estação.", "Último trem", (1.,.62,.35), 2),
    "deserto": ("Na areia, um obelisco guardava o próximo rumo.", "Inscrições de luz", (1.,.76,.39), 3),
    "mares": ("O farol devolveu ao mar a rota perdida.", "A onda do farol", (.45,.82,.94), 4),
    "ventos": ("O vento elevou as peças acima das nuvens.", "Pétalas ao vento", (.83,.88,.64), 5),
    "orbitas": ("As luas marcaram a hora do encontro.", "Alinhamento das órbitas", (.63,.72,1.), 6),
    "lanternas": ("Do último barco subiu uma lanterna. Na praça, os jogadores já esperavam.", "Céu em celebração", (1.,.65,.43), 7),
}

# Ângulo, inclinação, distância e foco do plano de chegada de cada capítulo.
PLANOS_INTRO = {
    "dia": (.65,.28,16,(8,-1,0)),
    "floresta": (2.0,.19,10,(-7.3,3.2,-7.5)),
    "faroeste": (.98,.23,23,(-20,1,10)),
    "deserto": (.4,.20,24,(0,0,34)),
    "mares": (1.2,.24,62,(25,22,-48)),
    "ventos": (2.55,.24,42,(-45,14,-55)),
    "orbitas": (.25,.23,55,(-36,22,-80)),
    "lanternas": (2.5,.30,22,(-17,2,8)),
}


@dataclass(frozen=True)
class Desfecho:
    nome: str
    tipo: str
    casa: int | None


def desfecho(partida, lado, oponente):
    resultado = partida.resultado
    if resultado.startswith("Empate"):
        return Desfecho("Empate", "empate", None)
    claras = resultado.startswith("Brancas")
    tipo = "derrota" if oponente=="maquina" and not claras else "vitoria"
    if oponente=="maquina":
        nome = "Vitória" if claras else "Vitória da máquina"
    else:
        nome = "Vitória das brancas" if claras else "Vitória das pretas"
    casa = None
    if lado==0 and "xeque-mate" in resultado:
        rei = "R" if claras else "r"
        casa = partida.posicao.tabuleiro.index(rei)
        if oponente!="maquina":
            nome += " por xeque-mate"
    elif partida.historico and "abandono" not in resultado:
        casa = partida.historico[-1].destino
    return Desfecho(nome,tipo,casa)


def ajustar_camera(camera, vista):
    camera.recuperar(vista)
    camera.inclinacao = camera.alvo_inclinacao
    camera.distancia = camera.alvo_distancia


class Cinema:
    def __init__(self, camera):
        self.tempo = 0.
        self.inicio = (camera.angulo,camera.inclinacao,camera.distancia,tuple(camera.foco))
        self.duracao = 44.
        self.ato = 0
        self.mapas = (*ROTEIRO,"dia")

    @property
    def visivel(self):
        return self.mapas[self.ato]

    @property
    def texto(self):
        if self.ato==8:
            return "A Bússola dos Oito Mundos", "A próxima jogada é sua."
        return MAPAS[self.visivel].nome, ROTEIRO[self.visivel][0]

    @property
    def progresso(self):
        return min(1.,self.tempo/self.duracao)

    @property
    def transicao(self):
        t = self.tempo-5*self.ato
        resto = 4 if self.ato==8 else 5
        return max(0.,1-t/.39,1-(resto-t)/.40)

    def atualizar(self, dt, camera):
        self.tempo = min(self.duracao,self.tempo+dt)
        if self.tempo >= self.duracao:
            return True
        self.ato = min(8,int(self.tempo/5))
        a,i,d,foco = MAPAS[self.visivel].vista
        t = suave((self.tempo-5*self.ato)/(4 if self.ato==8 else 5))
        if self.ato==8:
            vista=(a+.22*(1-t),.50+.22*t,26-7*t,(0,0,0))
        else:
            angulo,inclinacao,distancia,destino=PLANOS_INTRO[self.visivel]
            giro=(angulo-a+pi)%(2*pi)-pi
            vista=(a+giro*t,i+(inclinacao-i)*t,d+(distancia-d)*t,
                   tuple(np.asarray(foco)*(1-t)+np.asarray(destino)*t))
        ajustar_camera(camera,vista)
        return False
