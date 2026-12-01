"""Volumes de navegação dos elementos estruturais, em coordenadas legadas."""
from functools import lru_cache
from math import hypot

from .distribuicao import distribuir
from .escala_mundo import FAROIS,PIRAMIDES,metros,CASAS_FAROESTE
from .mapas import ILHAS_JARDIM
from .bosque import plantio


@lru_cache(maxsize=8)
def volumes(tema):
    # x, z, raio, base, topo. A mesa inclui as alças e a espessura do tabuleiro.
    blocos = [(0,0,7.3,0,5.1)]
    if tema in ("orbitas","ventos"):
        blocos.append((0,0,11.3,-3.05,.04))
    if tema=="dia":
        blocos.extend((x,z,1.90,0,.70) for x,z in ((-9.4,0),(9.4,0)))
    elif tema=="faroeste":
        blocos.extend((x,z,11.8,0,17.) for x,z,_ in CASAS_FAROESTE)
    elif tema=="mares":
        blocos.extend((x,z,5.,0,metros(13.)) for x,z in FAROIS)
        blocos.extend((x,z,1.65,0,7.4) for x in (-7.4,7.4) for z in (-7.6,7.6))
    elif tema=="lanternas":
        blocos.extend((x,z,2.90,0,10.8) for x,z in ((-10,3),(10,-3),(-10,-8.6),(10,8.6)))
    elif tema=="ventos":
        blocos.extend((x,z,2.50,y-2.7,y+.22) for x,z,y in ILHAS_JARDIM)
        blocos.append((25,32,12.,-8.85,8))
    elif tema=="deserto":
        blocos.extend((x,z,tamanho*2.9,0,metros(12)*tamanho/10)
                      for x,z,tamanho in PIRAMIDES)
    for _,_,_,matriz in plantio(tema):
        x,y,z = matriz[:3,3]
        h = matriz[1,1]
        blocos.append((x,z,h*.085,y,y+h))
    for marco in distribuir(tema,metros):
        if tema=="orbitas" and marco.tipo=="rocha":
            continue
        sy = marco.dimensoes[1]
        if marco.tipo.startswith("arvore"):
            continue
        elif marco.tipo in ("ilha","mesa","duna","ilhota","rocha"):
            raio,base,topo = marco.raio*.86,marco.y-sy*.9,marco.y+sy
        else:
            raio,base,topo = marco.raio*.85,marco.y,marco.y+sy*1.15
        blocos.append((marco.x,marco.z,raio,base,topo))
    return tuple(blocos)


def bloqueado(ponto,tema):
    x,y,z = ponto
    piso = -metros(8) if tema in ("orbitas","ventos") else metros(.17)
    raio_camera = metros(.16)
    if not piso <= y <= metros(65) or hypot(x,z)>metros(75):
        return True
    return any(base-raio_camera <= y <= topo+raio_camera
               and hypot(x-ox,z-oz)<raio+raio_camera
               for ox,oz,raio,base,topo in volumes(tema))
