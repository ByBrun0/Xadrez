"""Malhas decorativas para o festival, o santuário marítimo e os jardins."""
from math import cos, degrees, sin, tau
from random import Random

from .malhas import Malha, caixa, chanfrada, escala, esfera, revolucao, rotacao, translacao
from .mapas import ILHAS_JARDIM
from .escala_mundo import metros,REFERENCIAS,FAROIS,ESCALA_FAROL


def festival(pedra, luz, setores, baixa):
    suporte = revolucao(((.54,0),(.44,.24),(.31,3.05),(.49,3.15),(.48,3.38),(0,3.38)),setores)
    arco = chanfrada(.62,.47,1.05)
    papel = revolucao(((.30,0),(.43,.17),(.48,.58),(.39,.81),(.25,.88),(0,.88)),12)
    bronze = (.64,.37,.18)
    altura_arco = metros(REFERENCIAS["lanternas"][1])/5.64
    estrutura = escala(1,altura_arco,1)
    for x in (-9.6,9.6):
        pedra.juntar(chanfrada(3.6,.52,23.0),translacao(x,-.29,0),(.42,.32,.44))
    for x,z in ((-10,3),(10,-3),(-10,-8.6),(10,8.6)):
        for deslocamento in (-2.35,2.35):
            pedra.juntar(suporte,estrutura@translacao(x,0,z+deslocamento),(.53,.38,.44))
        for i in range(9):
            a = i*tau/16
            ponto = translacao(x,3.15+2.25*sin(a),z+2.35*cos(a))
            pedra.juntar(arco,estrutura@ponto@rotacao(degrees(a)-90,"x"),(.63,.43,.45))
        for dz in (-1.22,0,1.22):
            posicao = estrutura@translacao(x,4.38-.42*abs(dz),z+dz)
            pedra.juntar(caixa(.045,.5,.045),posicao@translacao(0,.98,0),bronze)
            pedra.juntar(revolucao(((.31,0),(.31,.07),(.26,.09)),12),posicao,bronze)
            luz.juntar(papel,posicao,(.95,.64,.29) if dz else (1.,.79,.46))
    for x in (-7.8,7.8):
        for z in range(-10,11,2):
            pedra.juntar(chanfrada(.66,.08,1.28),translacao(x,.055,z),(.70,.49,.36))
    return ()

def santuario(pedra, luz, setores, baixa):
    pilar = revolucao(((.59,0),(.53,.24),(.36,3.20),(.48,3.5),(.48,3.62),(0,3.62)),setores)
    alga = Malha()
    alga.quad(((-.09,0,0),(.1,0,0),(.2,.78,.04),(.06,.85,0)),cor=(.23,.48,.35))
    rocha = esfera(1,10 if baixa else 16)
    contraforte = chanfrada(.60,3.36,.59)
    estrutura = escala(1,1.65,1)
    for x in (-7.4,7.4):
        for z in (-7.6,7.6):
            pedra.juntar(pilar,estrutura@translacao(x,-.13,z),(.61,.70,.71))
            for i in range(7):
                matriz = translacao(x,-.62,z)@rotacao(i*52)@translacao(.47,0,0)
                pedra.juntar(alga,matriz)
            for i in range(3):
                leque = translacao(x+.38,-.12+i*.08,z-.48+i*.13)@rotacao(i*29)
                pedra.juntar(rocha,leque@escala(.17,.07,.24),(.88,.69,.53))
        for z in (-7.6,7.6):
            for lado in (-1,1):
                pedra.juntar(contraforte,estrutura@translacao(x,1.56,z+lado*1.10),(.54,.67,.70))
            for i in range(8):
                a = i*tau/14
                base = translacao(x,3.28+1.08*sin(a),z+1.10*cos(a))
                pedra.juntar(chanfrada(.62,.27,.60),estrutura@base@rotacao(degrees(a)-90,"x"),(.54,.67,.70))
    for lado in (-1,1):
        for i in range(5):
            pedra.juntar(chanfrada(4.25,.28,.60),
                        translacao(0,-.14-i*.155,lado*(8.1+i*.55)),(.55,.63,.64))
    for x,z,tamanho in ((-16,17,2.3),(13,-19,2.7),(-24,-20,2.9),(23,18,2.6),
                        (-35,-33,3.6),(36,35,3.0)):
        pedra.juntar(rocha,translacao(x,-1.12,z)@escala(tamanho,tamanho*.77,tamanho*1.4),
                    (.30,.40,.48))
    farol = revolucao(((.95,0),(.86,.6),(.47,4.6),(.64,4.7),(.64,4.9)),setores)
    lente = revolucao(((.46,4.93),(.46,5.49),(0,5.49)),setores)
    telhado = revolucao(((.66,5.5),(.12,6.13),(0,6.16)),setores)
    for x,z in FAROIS:
        pedra.juntar(rocha,translacao(x,-1.2,z)@escala(5.5,2.15,5.),(.23,.33,.37))
        base = translacao(x,.12,z)@escala(2.2,ESCALA_FAROL,2.2)
        pedra.juntar(farol,base,(.89,.79,.65))
        pedra.juntar(telhado,base,(.55,.30,.25))
        luz.juntar(lente,base,(1.,.75,.35))
    for lado in (-1,1):
        for i in range(9):
            x,z = lado*(10.5+i*.48+.64*sin(i*2.2)), -7.5+i*1.38+.42*cos(i*1.5)
            base = translacao(x,-2.2,z)
            pedra.juntar(rocha,base@escala(1.23,.46,.72),(.31,.58,.54))
            pedra.juntar(alga,base@translacao(.12,.32,0)@rotacao(i*41))
            if i%2==0:
                pedra.juntar(chanfrada(.62,.45,1.18),base@rotacao(i*23),(.65,.65,.48))
    naufragio = translacao(-16,-1.8,12)@rotacao(28)
    for i in range(6):
        pedra.juntar(chanfrada(2.3-abs(i-2.5)*.29,.25,.64),
                     naufragio@translacao(0,.26+i*.04,i*.60),(.39,.32,.25))
    pedra.juntar(caixa(.12,2.04,.12),naufragio@translacao(0,.89,1.8)@rotacao(26,"z"),
                 (.43,.37,.24))


def espuma_mar(baixa):
    espuma = Malha()
    for lado in (-1,1):
        for i in range(0,18,2 if baixa else 1):
            a = -.31+i*.62/17
            for x,z,angulo in ((lado*(8.05+.14*cos(i)),i*.82-6.8,0),
                                (i*.82-6.8,lado*(8.9+.12*sin(i)),90)):
                risco = Malha()
                risco.triangulo(((-.10,0,-.37),(.14+a,0,.02),(-.05,0,.48)),
                                (0,1,0), (.61,.83,.85) if i%3 else (.82,.94,.92))
                espuma.juntar(risco,translacao(x,-.70,z)@rotacao(angulo+i*9))
    return espuma


def cardume(baixa):
    peixes = Malha()
    for i in range(3 if baixa else 7):
        peixe = Malha()
        peixe.triangulo(((-.20,0,0),(.04,0,-.09),(.25,.09,0)), cor=(.38,.76,.81))
        peixe.triangulo(((-.20,0,0),(.25,.09,0),(.05,0,.10)), cor=(.29,.63,.69))
        peixe.triangulo(((-.34,0,-.10),(-.19,0,0),(-.34,0,.10)), cor=(.49,.81,.74))
        peixes.juntar(peixe,translacao(i*.29,0,.60*sin(i*1.8))@escala(.65+.10*(i%4)))
    return peixes


def jardins(pedra, brilho, setores, baixa):
    ilha = revolucao(((.65,-2.65),(1.4,-1.65),(2.35,-.65),(2.42,.02),(0,.10)),setores)
    caixa_viga = caixa(.12,.19,.19)
    flor = esfera(.11,8)
    for x,z,y in ILHAS_JARDIM:
        base = translacao(x,y,z)
        pedra.juntar(ilha,base,(.39,.53,.44))
        for i in range(12):
            a = i*tau/12
            ponto = base@translacao(1.72*cos(a),.18+.05*sin(i),1.72*sin(a))
            brilho.juntar(flor,ponto,(1.,.83,.62) if i%2 else (.83,.69,.91))
        lado = 1 if x>0 else -1
        for i in range(11):
            tx = lado*(7.5+i*.25)
            yy = .09+i*y/11
            pedra.juntar(caixa(.24,.15,1.42),translacao(tx,yy,z),(.71,.58,.42))
            if i in (0,5,10):
                for dz in (-.74,.74):
                    pedra.juntar(caixa(.09,.70,.09),translacao(tx,yy+.37,z+dz),(.61,.47,.31))
        for dz in (-.74,.74):
            pedra.juntar(caixa(2.66,.09,.09),translacao(lado*8.77,.59+y*.47,z+dz)
                         @rotacao(lado*degrees(y/3.5),"z"),(.59,.48,.34))
    pedra.juntar(ilha,translacao(-17.7,-.2,12)@escala(1.6),(.36,.49,.43))
    mae = translacao(25,2.5,32)
    pedra.juntar(ilha,mae@escala(5.4,4.2,3.9),(.42,.57,.49))
    pedra.juntar(chanfrada(6.5,2.4,3.1),mae@translacao(0,1.24,0),(.69,.70,.55))
    for x in (-3.1,0,3.1):
        pedra.juntar(revolucao(((.64,0),(.64,2.6),(.81,2.69),(.81,2.92),(0,4.43)),12),
                     mae@translacao(x,.18,.48),(.73,.69,.54))
    torre = revolucao(((.84,0),(.7,.25),(.37,3.2),(.54,3.6),(0,4.07)),setores)
    pedra.juntar(torre,translacao(-17.7,0,12),(.78,.66,.49))
    pa = Malha()
    lona = caixa(.34,1.24,.07)
    for i in range(4):
        base = rotacao(i*90,"z")
        pa.juntar(caixa_viga,base,(.52,.36,.20))
        pa.juntar(caixa(.10,1.78,.085),base@translacao(0,.97,0),(.55,.36,.19))
        pa.juntar(lona,base@translacao(.19,1.19,0),(.96,.83,.60))
    sinos = Malha()
    sino = revolucao(((.17,0),(.13,.12),(.09,.24),(0,.28)),12)
    for i in range(3):
        base = translacao((i-1)*.34,-i*.10,0)
        sinos.juntar(caixa(.03,.56,.03),base@translacao(0,.43,0),(.54,.48,.35))
        sinos.juntar(sino,base,(.82,.63,.29))
    flâmula = Malha()
    flâmula.triangulo(((0,0,0),(1.06,-.17,0),(0,-.40,0)),cor=(.90,.66,.33))
    for x,z in ((-7,-4.8),(7,4.8),(-7,4.8),(7,-4.8)):
        pedra.juntar(caixa(.09,2.6,.09),translacao(x,1.30,z),(.54,.48,.35))
    return pa, sinos, flâmula
