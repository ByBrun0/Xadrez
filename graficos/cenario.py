"""Praça estática agrupada em malhas por material."""
import math

import numpy as np
from PIL import Image, ImageDraw

from jogo.configuracao import TOPO_MESA, BRONZE
from .malhas import Malha, caixa, chanfrada, escala, esfera, revolucao, rotacao, translacao
from .modificadores import banco_curvo
from .mapas import MAPAS, LANTERNAS_MESA, TERRENOS, ILHAS_JARDIM
from .escala_mundo import ARVORES_PRACA
from .particulas import fontes_praca
from .texturas import criar as criar_texturas


def carregar_imagens():
    return criar_texturas()


def criar(leve=False, tema="dia"):
    lisos, pedra, madeira, lampadas = Malha(), Malha(), Malha(), Malha()
    piso, bacias, bronze = Malha(), Malha(), Malha()

    def bloco(destino,x,y,z,l,a,p,cor,chanfro=False):
        forma = chanfrada(l,a,p) if chanfro else caixa(l,a,p)
        if destino is pedra or destino is piso:
            periodo = 3.2 if destino is pedra else 2.0
            vertices = []
            for vertice in forma.vertices:
                eixo = max(range(3), key=lambda indice: abs(vertice[3 + indice]))
                u, v = ((2, 1), (0, 2), (0, 1))[eixo]
                coordenadas = (vertice[0] + x, vertice[1] + y, vertice[2] + z)
                uv = (coordenadas[u] / periodo, coordenadas[v] / periodo)
                vertices.append((*vertice[:6], *uv, *vertice[8:]))
            forma.vertices = vertices
        destino.juntar(forma,translacao(x,y,z),cor)

    # Terra e praça em degraus.
    fantastico = tema != "dia"
    if not fantastico:
        bloco(lisos,0,-0.28,0,1350,0.2,1350,(0.34,0.40,0.29))
    elif tema not in TERRENOS:
        bloco(lisos,0,-1.6,0,15.8,2.7,17.8,(.32,.28,.43),True)
        bloco(bronze,0,-.39,0,15.6,.12,17.6,BRONZE,True)
    for lado in (() if fantastico else (-1, 1)):
        bloco(lisos,0,-0.14,lado*17,4.7,0.12,10,(0.48,0.47,0.39),True)
        bloco(lisos,0,-0.065,lado*12.2,5.1,0.17,0.8,(0.62,0.57,0.46),True)
        for x in (-2.45, 2.45):
            bloco(lisos,x,-0.11,lado*17,0.18,0.16,10,(0.66,0.61,0.48))
    passo_piso = 2
    limite = 8 if fantastico else 12
    cor_patio = TERRENOS[tema][1] if tema in TERRENOS else (.57,.53,.43)
    bloco(lisos,0,-0.14,0,2*limite,0.26,2*limite,cor_patio,True)
    for x in range(-limite + passo_piso//2,limite,passo_piso):
        for z in range(-limite + passo_piso//2,limite,passo_piso):
            bloco(piso,x,0.015,z,passo_piso-0.06,0.025,passo_piso-0.06,
                  cor_patio if tema in TERRENOS else (.84,.81,.74))
    # Tampo e suportes de pedra clara.
    bloco(pedra,0,2.72,0,12.9,0.56,10.0,(0.93,0.89,0.79),True)
    bloco(lisos,0,2.38,0,11.8,0.13,8.8,(0.47,0.43,0.35),True)
    for x in (-3.9,3.9):
        bloco(pedra,x,1.17,0,0.9,2.34,6.7,(0.88,0.85,0.76),True)
    for z in (-6.5,6.5):
        bloco(pedra,0,1.36,z,8.9,0.35,1.6,(0.93,0.89,0.79),True)
        for x in (-3.1,3.1):
            bloco(pedra,x,0.61,z,0.8,1.22,1.20,(0.86,0.83,0.74),True)
        for deslocamento in (-0.48,0,0.48):
            madeira.juntar(banco_curvo(8.45,0.12,0.42,leve),
                           translacao(0,1.565,z+deslocamento),(0.74,0.53,0.31))
        direcao = 1 if z > 0 else -1
        for x in (-3.1,3.1):
            bloco(lisos,x,1.96,z+direcao*0.86,0.13,1.10,0.13,BRONZE)
        for y in (2.02,2.36):
            madeira.juntar(banco_curvo(8.45,0.27,0.12,leve),
                           translacao(0,y,z+direcao*0.86),(0.74,0.53,0.31))

    # Bacias laterais por onde as peças entram e saem.
    perfil = ((0.69,0),(0.80,0.07),(0.83,0.18),(0.80,0.26),
              (0.72,0.27),(0.67,0.16),(0.56,0.05),(0,0.05))
    for x in (-5.55,5.55):
        bacias.juntar(revolucao(perfil,16 if leve else 32),translacao(x,3,0),BRONZE)
        lisos.juntar(revolucao(((0,0),(0.57,0)),16 if leve else 32),
                     translacao(x,3.08,0),(0.065,0.045,0.03))

    # Jardins mantêm a mesa como foco.
    jardins = ILHAS_JARDIM if tema == "ventos" else (ARVORES_PRACA if not fantastico else ())
    if not fantastico:
        for x in (-9,9):
            for z in (-9,9):
                bloco(pedra,x,.19,z,3.8,.38,3.8,(.81,.77,.65),True)
                bloco(lisos,x,.41,z,3.4,.06,3.4,(.35,.44,.24),True)
                for i in range(8):
                    angulo = i*math.tau/8
                    base = translacao(x+1.23*math.cos(angulo),.52,z+1.23*math.sin(angulo))
                    lisos.juntar(esfera(.15,8),base,
                                 ((.78,.45,.24),(.87,.65,.32),(.69,.39,.38))[i%3])
    for x,z,altura in jardins:
        if tema == "ventos":
            bloco(lisos,x,altura+.09,z,2.0,.16,2.0,(.36,.50,.27),True)
        else:
            bloco(pedra,x,0.27,z,3.8,0.55,3.8,(0.81,0.77,0.65),True)
            bloco(lisos,x,0.57,z,3.45,0.05,3.45,(0.25,0.31,0.15),True)
        if not fantastico:
            for i in range(8):
                angulo = i*math.tau/8
                lisos.juntar(esfera(0.11,12),translacao(x+1.3*math.cos(angulo),0.68,z+1.3*math.sin(angulo)),
                             (0.77,0.40,0.20))
    for x,z in (() if fantastico else ((-10,3),(10,-3))):
        lisos.juntar(revolucao(((0.32,0),(0.32,0.16),(0.12,0.25),(0.095,5.4),(0,5.4)),12 if leve else 20),
                     translacao(x,0,z),(0.19,0.20,0.17))
        bloco(lampadas,x,5.52,z,0.52,0.8,0.52,(1.0,0.79,0.40),True)
        bloco(lisos,x,6.0,z,0.75,0.16,0.75,(0.22,0.24,0.19),True)
    for x,z in LANTERNAS_MESA:
        bloco(bronze,x,3.12,z,0.48,0.24,0.48,BRONZE,True)
        bloco(lampadas,x,3.65,z,0.29,0.76,0.29,(1.0,0.80,0.43),True)
        bloco(bronze,x,4.08,z,0.49,0.12,0.49,BRONZE,True)
    if not fantastico:
        corpo_fontes, detalhes_fontes = fontes_praca(leve)
        bacias.juntar(corpo_fontes)
        lisos.juntar(detalhes_fontes)
        embelezar_praca(lisos,pedra,madeira,leve)
        for lado in (-1,1):
            bloco(lisos,0,-.13,lado*19.5,38,.12,3.4,(.58,.53,.43))
            for z in (-1.71,1.71):
                bloco(lisos,0,-.115,lado*19.5+z,38,.13,.12,(.74,.68,.54))
    return {"liso":lisos,"pedra":pedra,"madeira":madeira,"piso":piso,
            "bacias":bacias,"bronze":bronze,"lampadas":lampadas}


def embelezar_praca(lisos, pedra, madeira, leve):
    """Mosaico de entrada, floreiras e mobiliário da praça clássica."""
    anel = revolucao(((.93,0),(1.27,0)),24 if leve else 40)
    folha = esfera(1,7 if leve else 10)
    jardineira = chanfrada(2.8,.32,.87)
    tabua = caixa(.51,.12,2.30)
    for lado in (-1,1):
        centro = translacao(0,.035,lado*9.7)
        lisos.juntar(anel,centro,(.77,.60,.37))
        lisos.juntar(revolucao(((0,0),(.95,0)),24),centro,(.39,.48,.37))
        rosa = Malha()
        for i in range(8):
            a = i*math.tau/8
            ponta = .79 if i%2==0 else .53
            pontos = ((0,0,0),(.21*math.cos(a-.39),0,.21*math.sin(a-.39)),
                      (ponta*math.cos(a),0,ponta*math.sin(a)),
                      (.21*math.cos(a+.39),0,.21*math.sin(a+.39)))
            rosa.quad(pontos,(0,1,0),(.91,.79,.51) if i%2==0 else (.64,.36,.27))
        lisos.juntar(rosa,centro@translacao(0,.006,0))
        for x in (-3.05,3.05):
            z = lado*13.0
            lisos.juntar(jardineira,translacao(x,.17,z),(.61,.57,.48))
            for i in range(9):
                dx = (i-4)*.27
                base = translacao(x+dx,.43,z+.17*math.sin(i))
                lisos.juntar(folha,base@escala(.18,.27,.19),(.32,.50,.30))
                cor = ((.91,.66,.26),(.83,.44,.45),(.92,.87,.68))[i%3]
                lisos.juntar(folha,base@translacao(0,.27,0)@escala(.12,.083,.12),cor)
        for x in (-5.05,5.05):
            z = lado*10.95
            for dz in (-.79,.79):
                pedra.juntar(caixa(.32,.58,.26),translacao(x,.31,z+dz),(.78,.72,.62))
            madeira.juntar(tabua,translacao(x,.63,z),(.66,.45,.28))
            madeira.juntar(tabua,translacao(x+(.27 if x>0 else -.27),.94,z)
                           @rotacao(81,"z"),(.66,.45,.28))
        poste = caixa(.085,1.18,.085)
        placa = chanfrada(.78,.42,.06)
        for x in (-1.95,1.95):
            z = lado*14.2
            lisos.juntar(poste,translacao(x,.59,z),(.20,.24,.21))
            base = translacao(x,1.18,z)
            lisos.juntar(placa,base,(.28,.34,.30))
            for face in (-1,1):
                lisos.juntar(caixa(.54,.026,.016),base@translacao(0,.04,face*.037),BRONZE)
                lisos.juntar(caixa(.34,.018,.016),base@translacao(0,-.047,face*.037),BRONZE)


def ceu(mapa="dia"):
    ambiente = MAPAS[mapa]
    if mapa == "orbitas":
        y,x = np.mgrid[0:512,0:1024].astype(np.float32)
        eixo = y - (400-.30*x+31*np.sin(x/145))
        nuvem = np.exp(-((eixo+14*np.sin(x/48))/83)**2)
        recorte = .60+.23*np.sin(x/136)+.17*np.cos((x+y)/57)
        cores = np.array((11,18,43))+nuvem[:,:,None]*recorte[:,:,None]*np.array((93,65,131))
        poeira = np.exp(-((eixo-10)/22)**2)*(.73+.27*np.sin(x/25))
        cores += poeira[:,:,None]*np.array((53,83,111))
        rng=np.random.default_rng(246)
        sx=rng.integers(0,1024,1800)
        sy=rng.integers(0,512,1800)
        cores[sy,sx]+=rng.uniform(15,115,(len(sx),1))*np.array((.88,.91,1.))
        return Image.fromarray(np.clip(cores,0,255).astype(np.uint8))
    imagem = Image.new("RGB",(1024,512))
    desenho=ImageDraw.Draw(imagem)
    for y in range(512):
        t=y/511
        cor=tuple(round(a+(b-a)*t) for a,b in zip(ambiente.ceu_superior,ambiente.ceu_inferior))
        desenho.line((0,y,1024,y),fill=cor)
    return imagem
