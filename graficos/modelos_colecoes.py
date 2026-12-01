"""Silhuetas por coleção. O código das regras continua usando os mesmos tipos."""
from math import cos, sin

from . import pecas, pecas_damas
from .malhas import Malha, caixa, chanfrada, escala, esfera, revolucao, rotacao, translacao


def modelos(colecao, segmentos, damas):
    if colecao=="madeira":
        conjuntos = (pecas_damas if damas else pecas).criar_modelos(segmentos)
        for tipo,(_,detalhe,_) in conjuntos.items():
            raio, altura = (.358,.106) if damas else (.296,.173)
            detalhe.juntar(revolucao(((raio-.012,altura),(raio+.003,altura+.009),
                                      (raio-.008,altura+.023)),segmentos))
            if damas and tipo=="D":
                detalhe.juntar(revolucao(((.231,.402),(.251,.418),(.231,.432)),segmentos))
        return conjuntos
    pedra = colecao == "marfim"
    lados = (12 if segmentos >= 24 else 8) if pedra else 8
    if damas:
        altura = .17 if pedra else .22
        perfil = ((0,0),(.28,0),(.358,.040),(.35,altura-.039),(.26,altura),(0,altura))
        corpo = revolucao(perfil,lados)
        aro = revolucao(((.354,.044),(.364,.06),(.351,.074)),lados)
        emblema = Malha()
        if pedra:
            for a in range(0,360,90):
                emblema.juntar(chanfrada(.08,.023,.24),
                                translacao(0,2*altura+.013,0)@rotacao(a)@translacao(0,0,.14))
        else:
            emblema.juntar(revolucao(((.11,.44),(.18,.465),(.13,.49),(0,.50)),8))
        duplo = Malha().juntar(corpo).juntar(corpo,translacao(0,altura,0))
        aneis = Malha().juntar(aro).juntar(aro,translacao(0,altura,0)).juntar(emblema)
        return {"P":(corpo,aro,Malha()),"D":(duplo,aneis,Malha())}

    base = ((0,0),(.344,0),(.344,.08),(.30,.106),(.287,.20),(.23,.24))
    perfis = {
        "P": ((.15,.35),(.13,.58),(.22,.63),(.20,.70)),
        "T": ((.21,.36),(.19,.85),(.23,.92),(.30,1.06),(.30,1.15),(.19,1.15)),
        "C": ((.21,.36),(.17,.54),(.18,.68)),
        "B": ((.15,.44),(.12,.88),(.24,.93),(.17,1.03)),
        "D": ((.17,.43),(.13,.96),(.16,1.10),(.29,1.24),(.20,1.29)),
        "R": ((.19,.45),(.15,1.01),(.17,1.16),(.27,1.25),(.19,1.33)),
    }
    if not pedra:
        base = ((0,0),(.349,0),(.35,.065),(.32,.09),(.32,.17),(.27,.21),(.25,.24))
        perfis = {
            "P": ((.213,.285),(.168,.44),(.173,.56),(.24,.62),(.12,.69)),
            "T": ((.24,.36),(.24,.77),(.19,.87),(.27,1.01),(.33,1.08),(.33,1.15),(.19,1.15)),
            "C": ((.25,.33),(.18,.44),(.23,.60),(.19,.68)),
            "B": ((.23,.35),(.13,.53),(.18,.74),(.16,.85),(.27,.94),(.20,1.03)),
            "D": ((.212,.40),(.156,.65),(.223,.91),(.179,1.01),(.30,1.15),(.22,1.29)),
            "R": ((.245,.41),(.17,.61),(.23,.88),(.201,1.08),(.30,1.20),(.19,1.33)),
        }
    resposta = {}
    for tipo,perfil in perfis.items():
        corpo = revolucao(base+perfil,lados)
        ornamento = revolucao(((.30,.105),(.31,.143),(.288,.16)),lados)
        escuro = Malha()
        if tipo=="P":
            if pedra:
                corpo.juntar(esfera(.18,12),translacao(0,.77,0)@escala(.86,1.32,.86))
            else:
                corpo.juntar(revolucao(((.12,.69),(.22,.80),(.13,.90),(0,.96)),8))
        elif tipo=="T":
            for a in range(0,360,90 if pedra else 60):
                corpo.juntar(chanfrada(.16,.18,.15),rotacao(a)@translacao(0,1.20,.239))
            if not pedra:
                escuro.juntar(revolucao(((0,1.105),(.186,1.105)),8))
        elif tipo=="C":
            corpo.juntar(pecas.cavalo(max(12,segmentos//2)),
                         translacao(0,.03,0)@escala(.87,1.,1.02))
            for i in range(3):
                ornamento.juntar(chanfrada(.21,.11,.085),
                                 translacao(0,.81+i*.112,-.13-i*.035)@rotacao(-23,"x"))
        elif tipo=="B":
            corpo.juntar(revolucao(((.12,1.),(.223,1.09),(.16,1.27),(0,1.47)),lados))
            escuro.juntar(chanfrada(.055,.35,.085),translacao(0,1.235,.147)@rotacao(33,"z"))
        elif tipo=="D":
            for a in range(0,360,60):
                ornamento.juntar(revolucao(((.047,0),(.052,.098),(0,.26)),6),
                                 rotacao(a)@translacao(0,1.24,.22)@rotacao(19,"x"))
            corpo.juntar(esfera(.10,10),translacao(0,1.37,0))
        else:
            ornamento.juntar(chanfrada(.094,.32,.085),translacao(0,1.48,0))
            ornamento.juntar(chanfrada(.29,.084,.075),translacao(0,1.53,0))
        if pedra:
            for i,v in enumerate(corpo.vertices):
                x,y,z = v[:3]
                intensidade = .92+.08*cos(21*x+16*z+13*y+sin(y*15))
                corpo.vertices[i] = (*v[:8],intensidade,intensidade,intensidade)
        resposta[tipo] = corpo, ornamento, escuro
    return resposta
