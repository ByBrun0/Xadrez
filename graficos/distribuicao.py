"""Posicionamento determinístico de volumes estáticos e suas áreas reservadas."""
from dataclasses import dataclass
from math import atan2, cos, hypot, sin, tau
from random import Random
from .escala_mundo import TREE_SCALE,FAROIS,ARVORES_PRACA,PIRAMIDES,TRILHO_X,CASAS_FAROESTE


@dataclass(frozen=True)
class Marco:
    tipo: str
    x: float
    y: float
    z: float
    dimensoes: tuple
    raio: float
    angulo: float
    cor: int
    setor: int


ANEL = {
    "dia": ((34,16,"arvore"),(57,16,"casa"),(89,12,"torre")),
    "floresta": ((39,12,"arvore"),(65,16,"arvore"),(99,16,"arvore")),
    "faroeste": ((38,12,"casa"),(65,10,"mesa"),(104,12,"mesa")),
    "deserto": ((39,12,"duna"),(68,11,"duna"),(106,10,"mesa")),
    "mares": ((58,6,"ilhota"),(105,6,"mesa")),
    "orbitas": ((49,9,"rocha"),(82,10,"rocha"),(122,11,"rocha")),
    "lanternas": ((55,8,"ilhota"),(86,8,"ilhota")),
    "ventos": ((38,9,"ilha"),(64,10,"ilha"),(103,10,"ilha")),
}


# Locais dos troncos da clareira e eixo do rio em coordenadas da cena.
ARVORES_CLAREIRA = ((-11,-8), (10,-12), (-14,6), (11,11), (-22,-15),
                   (29,9), (-8,23), (5,-25), (-26,19), (34,-18))

def eixo_rio(z):
    return 21 + 3.1*sin(z*.078) + 1.3*sin(z*.18)

def esta_livre(x,z,raio,ocupadas):
    return all(hypot(x-ox,z-oz) >= raio+outro for ox,oz,outro in ocupadas)


def distribuir(tema, metro, *, trilho_x=TRILHO_X):
    rng = Random(857+list(ANEL).index(tema))
    ocupadas = [(0.,0.,14.5)]
    if tema=="dia":
        ocupadas += [(x,z,5) for x,z,_ in ARVORES_PRACA]
    elif tema=="ventos":
        ocupadas += [(25,32,14.5),(-45,-55,18),(-17.7,12,5)]+[(x,z,4) for x in (-11,11) for z in (-7,7)]
    elif tema=="mares":
        ocupadas += [(x,z,7) for x,z in FAROIS]+[(-35,-33,6),(36,35,6)]
    elif tema=="deserto":
        ocupadas += [(-15.8,-5.3,10),(-42,9,12)]+[(x,z,tamanho*4.3) for x,z,tamanho in PIRAMIDES]
    elif tema=="floresta":
        ocupadas += [(x,z,5.1) for x,z in ARVORES_CLAREIRA]
    elif tema=="faroeste":
        ocupadas += [(x,z,13.) for x,z,_ in CASAS_FAROESTE]
    marcos = []
    if tema=="faroeste":
        for lado in (-1,1):
            for i,x in enumerate((-56,-36,-5,13,32,53)):
                z=lado*(53.+(i%2)*2)
                raio=7.
                if abs(x-trilho_x)<raio+2.9:
                    continue
                marcos.append(Marco(("casa","armazem","torre")[i%3],x,0,z,(10.,7.+i%3,7.),raio,
                                    180 if lado>0 else 0,i%3,int((atan2(z,x)%tau)*8/tau)))
                ocupadas.append((x,z,raio))
    for camada,(distancia,total,tipo_base) in enumerate(ANEL[tema]):
        if tema=="faroeste" and tipo_base=="casa":
            continue
        for i in range(total):
            for _ in range(24):
                a = (i+rng.uniform(.13,.89))*tau/total
                r = distancia+rng.uniform(-3,5)
                x,z = r*cos(a),r*sin(a)
                tipo = tipo_base
                y = 0.
                sx,sy,sz = (4.,3.,4.)
                if tipo=="arvore":
                    tipo = rng.choice(("arvore","arvore_aberta"))
                elif tipo=="casa":
                    tipo = rng.choice(("casa","armazem","torre"))
                    sx,sy,sz = (4.4,metro(3.4),4.8)
                elif tipo=="mesa":
                    sx,sy,sz = (8.,8.,7.)
                    y = -1.
                elif tipo=="duna":
                    sx,sy,sz = (7.6,2.5,5.1)
                    y = -1.1
                elif tipo=="ilhota":
                    sx,sy,sz = (7.,3.9,6.)
                    y = -1.35
                elif tipo=="rocha":
                    sx,sy,sz = (1.9,.82,1.6)
                    y = rng.uniform(-18,14)
                elif tipo=="ilha":
                    sx,sy,sz = (6.8,5.5,6.3)
                    y = rng.uniform(-11,8)
                variacao = rng.uniform(.76,1.24)
                dim = sx*variacao,sy*rng.uniform(.79,1.15),sz*variacao
                if tipo.startswith("arvore"):
                    altura = metro(TREE_SCALE[tema])*(.88+.12*(variacao-.76)/.48)
                    dim = altura,altura,altura
                raio = hypot(dim[0],dim[2])*.75 if tipo in ("casa","armazem","torre") else max(dim[0],dim[2])*1.08
                if tipo=="ilha":
                    raio=hypot(dim[0],dim[2])
                if tipo.startswith("arvore"):
                    raio = dim[0]*.56
                if tema=="faroeste" and abs(x-trilho_x)<raio+2.9:
                    continue
                if tema=="deserto" and abs(x)<31+raio and abs(z-31)<6+raio:
                    continue
                if tema=="floresta" and abs(x-eixo_rio(z)) < raio+4.6:
                    continue
                if not esta_livre(x,z,raio,ocupadas):
                    continue
                ocupadas.append((x,z,raio))
                marcos.append(Marco(tipo,x,y,z,dim,raio,rng.uniform(-180,180),rng.randrange(3),
                                    int((a%tau)*8/tau)))
                break
    return tuple(marcos)
