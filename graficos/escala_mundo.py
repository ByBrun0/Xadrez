"""Medidas em metros para autoria, convertidas na fronteira com a cena legada."""
from jogo.configuracao import TOPO_MESA


ALTURA_MESA_M = .80
UNIDADES_POR_METRO = TOPO_MESA / ALTURA_MESA_M
METROS_POR_UNIDADE = 1. / UNIDADES_POR_METRO


def metros(valor):
    return valor * UNIDADES_POR_METRO


def matrizes_em_metros(projecao,vista):
    """Converte escala e translação preservando a projeção do tabuleiro."""
    projecao_m = projecao.copy()
    vista_m = vista.copy()
    if projecao[3,3] == 1:
        # Na ortográfica, w é constante. Converta as coordenadas dos vértices.
        projecao_m[:,:3] *= UNIDADES_POR_METRO
    else:
        projecao_m[:3,3] *= METROS_POR_UNIDADE
    vista_m[:3,3] *= METROS_POR_UNIDADE
    return projecao_m,vista_m


TREE_SCALE = {"dia": 4.40, "floresta": 6.40, "deserto": 4.72, "ventos": 4.24}

REFERENCIAS = {
    "dia": ("árvores da praça",TREE_SCALE["dia"]),
    "floresta": ("árvores da clareira",TREE_SCALE["floresta"]),
    "faroeste": ("fachada acima da rua",4.),
    "deserto": ("pirâmide principal",12.),
    "mares": ("farol",13.),
    "lanternas": ("arco do pavilhão",2.7),
    "ventos": ("árvores das ilhas",TREE_SCALE["ventos"]),
    "orbitas": ("instrumento armilar",2.4),
}

FAROIS = ((25.,-48.),(-29.,43.))
PIRAMIDES = ((-48.,-82.,10.),(48.,81.,9.),(76.,-45.,7.),(-73.,47.,6.))
ARVORES_PRACA = ((-23.,-22.,0),(24.,-21.,0),(-24.,22.,0),(23.,23.,0))
ESCALA_FAROL = metros(REFERENCIAS["mares"][1])/6.16
TRILHO_X = -20.
CASAS_FAROESTE = ((-37.,-16.,"Saloon"),(-37.,16.,"Estação"),(37.,-16.,"Telégrafo"),(37.,16.,"Armazém"))
