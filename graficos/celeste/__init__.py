"""Biblioteca de céu. O raio local do volume de apresentação é uma unidade."""
from dataclasses import dataclass

from .volumes import campo


@dataclass(frozen=True)
class Modelo:
    nome: str
    tipo: str
    animacao: str
    fundo: tuple = (.011,.019,.042)
    volume: bool = False


def nuvem(nome,tipo,fundo):
    return Modelo(nome,tipo,"Advecção da densidade",fundo,True)


MODELOS = (
    nuvem("Cúmulos","cumulos",(.30,.51,.73)),
    nuvem("Cirros","cirros",(.20,.41,.67)),
    nuvem("Nuvens de fim de tarde","poente",(.42,.23,.34)),
    nuvem("Mar de nuvens","mar",(.32,.50,.67)),
    Modelo("Sol","sol","Granulação, corona e raios"),
    Modelo("Lua","lua","Rotação e relevo das crateras"),
    Modelo("Campo de estrelas","estrelas","Cintilação por estrela"),
    Modelo("Aurora","aurora","Ondulação da cortina",volume=True),
    Modelo("Nebulosa","nebulosa","Deriva dos filamentos",volume=True),
    Modelo("Galáxia espiral","galaxia","Rotação diferencial dos braços",volume=True),
    Modelo("Gigante gasoso","gasoso","Rotação das bandas e vórtices"),
    Modelo("Planeta rochoso","rochoso","Rotação da crosta"),
    Modelo("Planeta com anéis","aneis","Rotação e sombra dos anéis"),
    Modelo("Planeta com luas","luas","Rotação e órbitas inclinadas"),
    Modelo("Planeta com atmosfera","atmosfera","Nuvens em rotação e limbo iluminado"),
    Modelo("Asteroides","asteroides","Rotação irregular dos fragmentos"),
    Modelo("Cometa","cometa","Núcleo, coma e duas caudas"),
    Modelo("Meteoro","meteoro","Entrada, ablação e fragmentação"),
    Modelo("Estrela cadente","cadente","Travessia e extinção do rastro"),
    Modelo("Arco-íris","arco", "Variação da névoa",(.24,.37,.51)),
    nuvem("Raios entre nuvens","raios",(.21,.30,.41)),
)
POR_TIPO = {m.tipo:m for m in MODELOS}


def criar_modelo(tipo,seed=1,lod=False):
    """Prepara o campo RGBA local. A malha de suporte é compartilhada na GPU."""
    m = POR_TIPO[tipo]
    if seed < 0:
        raise ValueError("A seed deve ser não negativa.")
    textura = campo(tipo,seed,48 if lod else 80) if m.volume else None
    return m,seed,lod,textura
