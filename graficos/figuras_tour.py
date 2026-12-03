"""Recursos gráficos exclusivos das demonstrações, alocados na primeira visita."""
from math import cos, sin, tau
import numpy as np
from OpenGL.GL import *
from . import pecas, tabuleiro
from .colecoes import COLECOES
from .fase_quatro import IDA_NAVE
from .malhas import revolucao, Malha, caixa, escala, esfera, translacao
from .materiais import BRONZE_POLIDO, PEDRA
from .vegetacao import criar_modelo
from jogo.configuracao import PLANO


class FigurasTour:
    def __init__(self,gpu):
        self.gpu=gpu
        self.recursos={}

    def recurso(self,nome,criar):
        if nome not in self.recursos:
            self.recursos[nome]=self.gpu.malha(criar())
        return self.recursos[nome]

    @staticmethod
    def perfil(aneis):
        malha=Malha()
        ponto=esfera(.014,6)
        for r,y in pecas.suavizar(pecas.BASE+pecas.PERFIS["P"]):
            for a in (np.linspace(0,tau,48,endpoint=False) if aneis else (0,)):
                malha.juntar(ponto,translacao(r*cos(a),y,r*sin(a)))
        return malha

    @staticmethod
    def curva():
        malha=Malha()
        ponto=esfera(.015,8)
        for y,z in pecas.CONTROLES_PESCOCO:
            malha.juntar(ponto,translacao(0,y,z)@escala(3))
        for u in np.linspace(0,1,48):
            y,z=pecas.centro_pescoco(u)
            malha.juntar(ponto,translacao(0,y,z))
        return malha

    @staticmethod
    def face():
        corpo=pecas.cavalo(12)
        faces=np.asarray(corpo.vertices).reshape(-1,3,11)[:,:,:3]
        # Uma face real com área suficiente para leitura à distância.
        normais=np.cross(faces[:,1]-faces[:,0],faces[:,2]-faces[:,0])
        direcao_camera=(-.86,.5,.09)
        pontos=faces[np.argmax(normais@direcao_camera)]
        m=Malha()
        m.triangulo(pontos)
        for p in pontos:
            m.juntar(esfera(.025,8),translacao(*p),(.9,.35,.05))
        return m

    def seta(self,inicio,fim):
        delta=np.asarray(fim)-inicio
        comprimento=np.linalg.norm(delta)
        eixo=delta/comprimento
        auxiliar=(1,0,0) if abs(eixo[0])<.9 else (0,1,0)
        lateral=np.cross(eixo,auxiliar)
        lateral/=np.linalg.norm(lateral)
        matriz=translacao(*inicio)
        matriz[:3,:3]=np.column_stack((lateral,eixo*comprimento,np.cross(lateral,eixo)))
        recurso=self.recurso("seta",lambda:revolucao(((.025,0),(.025,.82),(.085,.82),(0,1)),12))
        self.gpu.desenhar(recurso,matriz,(1,.8,.16),luz=False)

    def grade(self):
        m=Malha()
        for x in range(-23,25):
            m.juntar(caixa(.027,.025,16),translacao(x-.5,8.7,-11))
        for z in range(-19,-2):
            m.juntar(caixa(48,.025,.027),translacao(.5,8.7,z-.5))
        for x,z in IDA_NAVE:
            m.juntar(caixa(.88,.04,.88),translacao(x,8.76,z),(1,.64,.15))
        return m

    def desenhar(self,cena,tour,ui):
        i=tour.indice
        if i==11:
            self.gpu.desenhar(self.recurso("grade",self.grade),luz=False)
            self.seta(np.array((-22,8.85,-18)),np.array((23,8.85,-4)))
        elif i==1:
            if tour.etapa:
                self.seta(np.array((-4.8,PLANO,0)),np.array((4.8,PLANO,0)))
            else:
                self.seta(np.array((-.5,PLANO+.06,-2.5)),np.array((-.5,PLANO+.06,-.5)))
        elif i in (5,8):
            modelo=cena.modelos[cena.qualidade,cena.colecao][0]["P"]
            for lado in (0,1):
                x=(-1 if lado==0 else 1)*(.76 if i==8 else 1.05)
                z=(1.8 if lado==0 else -1.8) if i==5 else 0.
                ks,n,_=BRONZE_POLIDO if i==8 and lado!=tour.etapa else PEDRA
                self.gpu.desenhar(modelo,cena.matriz_peca("P",x,0,z,1.5,0,False),material=(ks,n,(1.,1.,1.)))
        elif i==4:
            arvore=self.recurso("arvore",lambda:criar_modelo("Árvore de ilha",4,True))
            self.gpu.desenhar(arvore,translacao(0,PLANO,0)@escala(5 if tour.etapa==1 else 3))
        elif i in (2,3,6,7):
            x,z=tabuleiro.centro(tour.casa) if i==2 else (0.,0.)
            y=0.
            if i==2:
                for casa in (27,44):
                    a,b=tabuleiro.centro(casa)
                    self.gpu.desenhar(cena.anel,translacao(a,PLANO+.01,b),(.8,.68,.22),luz=False)
                if tour.arraste and tour.arraste.visivel:
                    x,y,z=tour.arraste.posicao
            base=cena.matriz_peca("C" if i==2 else "P",x,y,z,1.5,0,False)
            if i==3 and tour.etapa<3:
                aneis=bool(tour.etapa)
                self.gpu.desenhar(self.recurso(("perfil",aneis),lambda:self.perfil(aneis)),base,(1,.78,.35),luz=False)
                if tour.etapa==2:
                    faixa=self.recurso("faixa",lambda:revolucao(pecas.BASE[2:4],24))
                    glPolygonMode(GL_FRONT_AND_BACK,GL_LINE)
                    try:
                        self.gpu.desenhar(faixa,base,(1,.58,.05),luz=False)
                    finally:
                        glPolygonMode(GL_FRONT_AND_BACK,GL_FILL)
                return
            tipo="C" if i==2 else "P"
            modelo=cena.modelos[cena.qualidade,cena.colecao][0][tipo]
            if i==2 and tour.etapa==2:
                glPolygonMode(GL_FRONT_AND_BACK,GL_LINE)
                try:
                    self.gpu.desenhar(modelo,base,luz=False)
                finally:
                    glPolygonMode(GL_FRONT_AND_BACK,GL_FILL)

            else:
                material=PEDRA if i==7 else COLECOES[cena.colecao][3]
                cor=cena.tom_pecas
                self.gpu.desenhar(modelo,base,cor,material=material)
            if i==2 and tour.etapa in (1,3):
                glDisable(GL_DEPTH_TEST)
                try:
                    if tour.etapa==1:
                        self.gpu.desenhar(self.recurso("face",self.face),base,(1,.69,.12),luz=False)
                    else:
                        vao,vbo,n=self.recurso("curva",self.curva)
                        por_ponto=n//52
                        self.gpu.desenhar((vao,vbo,por_ponto*(4+int(48*tour.tracado))),base,(1,.75,.1),luz=False)
                finally:
                    glEnable(GL_DEPTH_TEST)
            if i==7:
                from .praca import ciclo
                from .mapas import MAPAS
                direcao=ciclo(MAPAS["dia"],tour.tempo)[1]
                fim=np.array((.7,PLANO+.7,0))
                self.seta(fim+direcao*1.3,fim)
            if i==6:
                glEnable(GL_BLEND)
                glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
                self.gpu.desenhar(cena.anel,translacao(0,PLANO+.02,0)@escala(1.55),(1,.8,.2),luz=False,opacidade=ui.editor_cor.alfa)
                glDisable(GL_BLEND)
