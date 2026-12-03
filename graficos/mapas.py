"""Ambientes da praça. Coordenadas celestes e luzes pertencem ao mundo 3D."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Mapa:
    nome: str
    ceu_superior: tuple
    ceu_inferior: tuple
    astro: tuple
    raio_astro: float
    cor_astro: tuple
    ambiente: tuple
    luz: tuple
    noite: bool = False
    aula: str = "Praça clássica"
    ornamento: tuple = (226, 186, 115)
    vista: tuple = (3.69, .48, 28, (0, 0, 0))


CLIMA = {"dia":"Chuva","floresta":"Chuva","deserto":"Areia","faroeste":"Poeira",
         "mares":"Ressaca","ventos":"Folhas","lanternas":"Festival","orbitas":"Meteoros"}

MAPAS = {
    "dia": Mapa(
        "Praça diurna", (92, 157, 207), (211, 229, 233),
        (-18, 12, 36), 2.1, (1.0, 0.89, 0.58),
        (0.54, 0.55, 0.54), (0.53, 0.48, 0.37),
    ),
    "mares": Mapa(
        "Templo das Marés", (30, 72, 118), (218, 152, 137),
        (-14, 11, 31), 2.35, (1., .88, .77), (.59, .62, .67), (.70, .57, .52),
        aula="Aula 27 · Ondas e Fresnel", ornamento=(144, 213, 222),
        vista=(3.44, .27, 30, (0, -1.4, 1.1)),
    ),
    "lanternas": Mapa(
        "Salão das Lanternas Suspensas", (19, 14, 35), (86, 52, 74),
        (-8, 13, 39), 2., (1., .82, .59), (.30, .28, .43), (.33, .22, .24), True,
        "Aula 26 · Luz e sombras", (255, 176, 89), (3.65, .37, 30, (0, 1.4, 0)),
    ),
    "ventos": Mapa(
        "Jardim dos Ventos", (40, 101, 124), (218, 241, 194),
        (-18, 19, 32), 2., (1., .95, .68), (.57, .61, .48), (.55, .49, .28),
        aula="Aulas 24 e 25 · BEND e partículas", ornamento=(184, 225, 141),
        vista=(3.03, .41, 31, (-1.6, .2, .4)),
    ),
    "orbitas": Mapa(
        "Observatório das Órbitas", (11, 18, 54), (82, 105, 156),
        (14, 15, 42), 1.25, (.83, .90, 1.), (.43, .48, .68), (.39, .35, .52), True,
        "Aulas 18 a 23 · Órbitas e superfícies", (157, 195, 255), (3.24, .41, 32, (-4, 1.4, -1)),
    ),
    "floresta": Mapa(
        "Floresta · Jungle", (24,71,66), (174,205,136),
        (-20,25,27), 1.6, (1.,.94,.68), (.49,.55,.47), (.59,.57,.37),
        aula="Copas, cipós e ruínas", ornamento=(152,211,134), vista=(3.56,.42,30,(0,0,0)),
    ),
    "deserto": Mapa(
        "Deserto", (83,155,192), (251,195,130),
        (-28,25,28), 2.45, (1.,.93,.72), (.61,.54,.44), (.61,.48,.33),
        aula="Dunas e pilares de arenito", ornamento=(250,196,118), vista=(3.46,.39,31,(0,4.1,0)),
    ),
    "faroeste": Mapa(
        "Faroeste", (94,63,112), (249,157,97),
        (-16,10,32), 2.2, (1.,.78,.49), (.58,.46,.41), (.64,.42,.25),
        aula="Rua de terra ao entardecer", ornamento=(237,170,108), vista=(3.50,.37,31,(0,0,0)),
    ),
}

TERRENOS = {
    "floresta": ((.23,.34,.20), (.54,.58,.43)),
    "deserto": ((.78,.52,.26), (.87,.70,.46)),
    "faroeste": ((.57,.34,.20), (.73,.52,.33)),
}
MAPAS_COM_DEMO = ("mares","lanternas","ventos","orbitas","floresta")
MAPAS_POR_PAGINA = 5
ILHAS_JARDIM = ((-11,-7,.3),(11,-7,.86),(-11,7,.98),(11,7,.37))

LANTERNAS_MESA = tuple((x, z) for x in (-5.8, 5.8) for z in (-3.2, 3.2))
LUZES_POSTES = tuple((x, 3.65, z) for x, z in LANTERNAS_MESA) + (
    (-10, 5.52, 3), (10, 5.52, -3),
)
TOM_CHUVA = (0.66, 0.73, 0.81)


def estrelas(quantidade=220):
    """Pontos pequenos sobre uma semiesfera fixa em torno da praça."""
    import math
    from random import Random
    from .malhas import Malha, translacao, escala

    gerador = Random(24)
    malha = Malha()
    estrela = Malha()
    for sinal_x in (-1, 1):
        for sinal_y in (-1, 1):
            for sinal_z in (-1, 1):
                estrela.triangulo(((sinal_x, 0, 0), (0, sinal_y, 0), (0, 0, sinal_z)))
    for _ in range(quantidade):
        angulo = gerador.uniform(0, math.tau)
        elevacao = gerador.uniform(0.02, 1.4)
        raio = 66 * math.cos(elevacao)
        posicao = (raio * math.sin(angulo), 66 * math.sin(elevacao),
                   raio * math.cos(angulo))
        malha.juntar(estrela, translacao(*posicao) @ escala(gerador.uniform(0.12, 0.20)))
    return malha
