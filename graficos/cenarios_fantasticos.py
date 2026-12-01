"""Geometria temática da galeria e animações das aulas 18–27."""
from math import cos, sin, tau

from .malhas import Malha, chanfrada, escala, esfera, revolucao, rotacao, translacao
from .materiais import BRONZE_POLIDO, PEDRA
from . import cenarios_ornamentais, cenarios_terrestres


class CenariosFantasticos:
    def __init__(self, gpu):
        self.gpu = gpu
        self.recursos = {}

    def preparar(self, tema, baixa):
        estatico, brilho = Malha(), Malha()
        setores = 16 if baixa else 32
        coluna = revolucao(((.68,0),(.68,.22),(.39,.3),(.31,4.),(.49,4.3),(.65,4.5),
                            (.65,4.65),(0,4.65)), setores)
        ornamentos = ()
        if tema == "mares":
            cenarios_ornamentais.santuario(estatico,brilho,setores,baixa)
            ornamentos = (cenarios_ornamentais.espuma_mar(baixa),)
        elif tema == "lanternas":
            ornamentos = cenarios_ornamentais.festival(estatico,brilho,setores,baixa)
        elif tema == "orbitas":
            for x in (-8.5,8.5):
                for z in (-6.5,6.5):
                    estatico.juntar(coluna, translacao(x,-.55,z)@escala(.7,.77,.7),(.53,.56,.77))
            mapa_celeste = revolucao(((2.86,0),(2.9,.035),(2.95,0)),setores*2)
            estatico.juntar(mapa_celeste,translacao(0,.04,0)@escala(2.15),(.77,.62,.33))
            for i in range(12):
                estatico.juntar(chanfrada(.1,.035,.35),rotacao(i*30)@translacao(0,.06,6.04),
                                (.82,.73,.49))
            tubo = revolucao(((.15,0),(.15,1.35),(.29,1.54),(.29,1.79),(.22,1.79)),setores)
            apoio = revolucao(((.27,0),(.26,.22),(.12,.26),(.12,1.39),(0,1.39)),setores)
            for x,z in ((-6.85,-6.5),(6.85,6.5)):
                estatico.juntar(apoio,translacao(x,0,z),(.48,.46,.58))
                mira = translacao(x,1.35,z)@rotacao(52 if x<0 else -52,"z")@rotacao(32,"x")
                estatico.juntar(tubo,mira,(.63,.49,.28))
        elif tema == "ventos":
            ornamentos = cenarios_ornamentais.jardins(estatico,brilho,setores,baixa)
        elif tema == "floresta":
            cenarios_terrestres.floresta(estatico,baixa)
        recursos = [self.gpu.malha(estatico), self.gpu.malha(brilho)]
        recursos.extend(self.gpu.malha(malha) for malha in ornamentos)
        if tema == "orbitas":
            perfil = tuple((3.2+.064*cos(i*tau/8), .064*sin(i*tau/8)) for i in range(9))
            recursos.extend((self.gpu.malha(revolucao(perfil, 32 if baixa else 64)),
                             self.gpu.malha(esfera(.36,setores))))
        self.recursos[tema, baixa] = recursos

    def desenhar(self, tema, baixa, tempo, efeito=True):
        chave = tema, baixa
        if chave not in self.recursos:
            self.preparar(*chave)
        estatico, brilho, *detalhes = self.recursos[chave]
        self.gpu.desenhar(estatico, material=PEDRA)
        intensidade = .43 if tema == "lanternas" and not efeito else 1.
        self.gpu.desenhar(brilho, cor=(intensidade,)*3, luz=False)
        if tema == "lanternas":
            for i, grupo in enumerate(detalhes):
                fase = ((tempo*.105+i*.33)%1) if efeito else .5
                intensidade = min(1.,fase*8,(1.-fase)*8) if efeito else .31
                cor = tuple(intensidade*fator for fator in (1.,.91,.85))
                self.gpu.desenhar(grupo,translacao(.43*sin(fase*tau),fase*4.2,0),cor,luz=False)
        if tema == "mares" and efeito:
            espuma, = detalhes
            self.gpu.desenhar(espuma,translacao(0,.08*sin(tempo*1.55),0),
                             (.93,.97,1.),luz=False)
        if tema == "ventos":
            moinho, sinos, flamula = detalhes
            giro = (tempo*31 if efeito else 15)%360
            self.gpu.desenhar(moinho,translacao(-17.7,2.78,12.53)@rotacao(giro,"z"),
                             material=PEDRA)
            balanco = 11*sin(tempo*.95) if efeito else 0
            for x,z in ((-7,-4.8),(7,4.8),(-7,4.8),(7,-4.8)):
                ponto = translacao(x,2.58,z)
                self.gpu.desenhar(flamula,ponto@rotacao(balanco,"y"),luz=False)
                if not baixa or x<0:
                    self.gpu.desenhar(sinos,ponto@rotacao(balanco,"z")@translacao(0,-.85,0),
                                     material=BRONZE_POLIDO)
        if tema == "orbitas":
            anel, astro = detalhes
            # A estrutura fica ao lado do tabuleiro nas perspectivas dos dois jogadores.
            base = translacao(-15.8,5.1,-1.2)
            self.gpu.desenhar(astro, base, (.74,.83,1.), luz=False)
            for indice in range(3):
                giro = (tempo*12 if efeito else 0) + indice*62
                matriz = base@rotacao(giro)@rotacao(56+indice*22,"x")@escala(1.15+indice*.125)
                self.gpu.desenhar(anel, matriz, (.74,.51,.22), material=BRONZE_POLIDO)
                if not baixa or indice == 0:
                    self.gpu.desenhar(astro,matriz@translacao(3.2,0,0)@escala(.51),
                                     (.57,.83,1.),luz=False)
