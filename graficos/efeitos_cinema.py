"""Efeitos temáticos com malhas persistentes e duração limitada ao roteiro."""
from math import cos, sin, tau
from random import Random

from OpenGL.GL import (GL_BLEND, GL_FALSE, GL_ONE, GL_SRC_ALPHA, GL_TRUE, glBlendFunc,
                       glDepthMask, glDisable, glEnable)

from jogo.cinematica import ROTEIRO
from .escala_mundo import FAROIS,ESCALA_FAROL
from .malhas import Malha, escala, esfera, revolucao, rotacao, translacao


def onda_templo(baixa):
    onda = revolucao(((7.5,0),(8.4,.15),(9.12,.68),(9.59,.98),(10.32,.36),(11.1,.07)),
             30 if baixa else 56)
    banco = revolucao(((9.44,.87),(9.64,1.02),(9.94,.79)),30 if baixa else 56)
    return onda,banco


class EfeitosCinema:
    def __init__(self,gpu):
        self.gpu = gpu
        self.recursos = {}

    def preparar(self,tema,baixa):
        if tema=="mares":
            onda,banco = onda_templo(baixa)
            feixe = Malha()
            feixe.triangulo(((0,0,0),(-2.,-1.1,-15),(2.,-1.1,-15)))
            feixe.triangulo(((0,0,0),(0,-2.2,-15),(0,.0,-15)))
            return (self.gpu.malha(onda),self.gpu.malha(feixe)),self.gpu.malha(banco),None
        if tema=="deserto":
            aro = revolucao(((.95,0),(1.3,.04),(1.48,.16)),22 if baixa else 36)
            fragmento = Malha()
            fragmento.triangulo(((0,.16,0),(-.035,0,.10),(.05,.01,-.12)))
        elif tema=="orbitas":
            aro = revolucao(((.93,0),(.98,.035),(1.025,0)),30 if baixa else 48)
            fragmento = esfera(.042,6)
        elif tema in ("floresta","lanternas"):
            aro = None
            fragmento = esfera(.067,6) if tema=="floresta" else revolucao(
                ((.09,0),(.16,.04),(.15,.26),(.09,.31),(0,.32)),8)
        else:
            aro = None
            fragmento = Malha()
            fragmento.triangulo(((-.12,0,0),(.03,.08,.18),(.15,0,-.04)))
            fragmento.triangulo(((-.12,0,0),(.15,0,-.04),(.01,-.07,-.18)))
        rng = Random(931+ROTEIRO[tema][3])
        matrizes = []
        for i in range(28 if baixa else 64):
            a = rng.uniform(0,tau)
            r = rng.uniform(8.8,13.4)
            y = rng.uniform(.35,4.)
            if tema == "lanternas":
                r += 4.5
                y += 3.6
            matrizes.append(translacao(r*cos(a),y,r*sin(a))@rotacao(i*57)@escala(rng.uniform(.53,1.5)))
        lote = self.gpu.lote(fragmento,matrizes)
        return lote,self.gpu.malha(aro) if aro else None,len(matrizes)

    def desenhar(self,cinema,baixa):
        tema = cinema.visivel
        chave = tema,baixa
        if chave not in self.recursos:
            self.recursos[chave] = self.preparar(*chave)
        principal,segundo,quantidade = self.recursos[chave]
        t = (cinema.tempo%5)/5
        intensidade = max(0.,sin(t*3.14159))
        cor = ROTEIRO[tema][2]
        if tema=="mares":
            base = translacao(0,-1.42,0)@escala(.93+.36*t,.56+.70*intensidade,.93+.36*t)
            onda,feixe = principal
            self.gpu.desenhar(onda,base,(.15,.43,.59),material=(.31,45,(.7,.87,.91)))
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA,GL_ONE)
        glDepthMask(GL_FALSE)
        try:
            if not quantidade:
                self.gpu.desenhar(segundo,base,cor,luz=False,opacidade=intensidade*.57)
                x,z = FAROIS[0]
                posicao = translacao(x,.12+5.27*ESCALA_FAROL,z)@rotacao(-155+138*t)
                self.gpu.desenhar(feixe,posicao,(1.,.82,.47),luz=False,opacidade=intensidade*.15)
                return
            altura = (4.2 if tema=="lanternas" else 1.4)*t
            balanço = rotacao(t*(45 if tema=="ventos" else 18))
            malha,n = principal
            self.gpu.desenhar(malha,translacao(0,altura,0)@balanço,cor=cor,luz=False,
                             opacidade=intensidade*.65,quantidade=n)
            if segundo:
                for i in range(1 if baixa else 2):
                    if tema=="deserto":
                        posicao = (translacao(10,1.1+3.8*t+i*.52,10)
                                   @rotacao(t*72)@escala(.68+.39*t+i*.15))
                    else:
                        posicao = (translacao(0,.12+i*5.2,0)@rotacao(t*84,"x")
                                   @escala(7.5+4.3*t+i*2.))
                    self.gpu.desenhar(segundo,posicao,cor=cor,luz=False,opacidade=intensidade*.45)
        finally:
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
