import math

import numpy as np

from jogo.animacao import suave
from .colisao_camera import bloqueado
from .escala_mundo import metros


class Camera:
    def __init__(self):
        self.angulo=math.pi+0.23
        self.inclinacao=0.78
        self.distancia=19.3
        self.alvo_inclinacao=self.inclinacao
        self.alvo_distancia=self.distancia
        self.restante=0
        self.tempo_giro=0
        self.inicio_giro=self.angulo
        self.abertura=0
        self.foco=np.zeros(3)
        self.olhar = None
        self.livre = None
        self.alvo_olhar = None
        self.velocidade = np.zeros(3)

    def girar_turno(self):
        self.restante=math.pi
        self.inicio_giro=self.angulo
        self.tempo_giro=0

    def atualizar(self,segundos):
        fator=1-math.exp(-12*segundos)
        self.inclinacao+=(self.alvo_inclinacao-self.inclinacao)*fator
        self.distancia+=(self.alvo_distancia-self.distancia)*fator
        if self.alvo_olhar is not None:
            yaw,pitch = self.olhar
            a,b = self.alvo_olhar
            self.olhar = yaw+(a-yaw)*fator,pitch+(b-pitch)*fator
        if self.restante:
            self.tempo_giro+=segundos
            t=min(1,self.tempo_giro/0.65)
            self.angulo=(self.inicio_giro+math.pi*suave(t))%math.tau
            self.restante=math.pi*(1-t)

    def orbitar(self,dx,dy,minimo=.18):
        if not self.restante:
            self.angulo+=dx*0.007
            self.alvo_inclinacao=max(minimo,min(1.44,self.alvo_inclinacao+dy*0.007))

    def zoom(self,passos):
        self.alvo_distancia=max(11,min(31,self.alvo_distancia-passos))

    def restaurar(self,turno=1):
        self.sair_livre()
        self.foco=np.zeros(3)
        self.angulo=(math.pi if turno==1 else 0)+0.23
        self.restante=0
        self.alvo_inclinacao=0.78
        self.alvo_distancia=19.3

    def guardar(self):
        return self.angulo,self.alvo_inclinacao,self.alvo_distancia,tuple(self.foco)

    def recuperar(self,estado):
        self.sair_livre()
        self.angulo,self.alvo_inclinacao,self.alvo_distancia=estado[:3]
        self.foco=np.array(estado[3] if len(estado)>3 else (0,0,0),dtype=float)
        self.restante=0

    def mover_olhar(self, dx, dy):
        yaw,pitch = self.alvo_olhar or self.olhar or (0.,0.)
        self.alvo_olhar = yaw+dx*.007,max(-1.55,min(1.55,pitch-dy*.007))

    def olho_orbital(self,altura):
        distancia=self.distancia+6*self.abertura
        alvo=np.array([0,altura+2.5*self.abertura,0])+self.foco
        altura_orbital = max(.10,self.inclinacao)
        raio=distancia*math.cos(altura_orbital)
        return alvo+np.array([raio*math.sin(self.angulo),distancia*math.sin(altura_orbital),
                              raio*math.cos(self.angulo)]),alvo

    def entrar_livre(self, altura, tema):
        self.livre,_ = self.olho_orbital(altura)
        while bloqueado(self.livre,tema) and self.livre[1]<metros(58):
            self.livre[1] += metros(.5)
        if bloqueado(self.livre,tema):
            self.livre = np.array((0.,metros(4),0.))
        self.olhar = self.alvo_olhar = (math.pi,-self.inclinacao)
        self.velocidade.fill(0)

    def sair_livre(self):
        self.livre = self.olhar = self.alvo_olhar = None
        self.velocidade.fill(0)

    def mover_livre(self,frente,direita,vertical,dt,tema):
        if self.livre is None or dt<=0:
            return
        a = self.olhar[0]+self.angulo
        direcao = np.array((math.sin(a)*frente-math.cos(a)*direita,vertical,
                            math.cos(a)*frente+math.sin(a)*direita))
        norma = np.linalg.norm(direcao)
        desejada = direcao*metros(4.2)/max(1.,norma)
        self.velocidade += (desejada-self.velocidade)*(1-math.exp(-10*dt))
        delta = self.velocidade*dt
        partes = max(1,math.ceil(np.linalg.norm(delta)/metros(.12)))
        for _ in range(partes):
            for eixo in range(3):
                ponto = self.livre.copy()
                ponto[eixo] += delta[eixo]/partes
                if not bloqueado(ponto,tema):
                    self.livre = ponto

    def matrizes(self,aspecto,altura,longe=None):
        olho,alvo = self.olho_orbital(altura)
        frente = (alvo-olho)/np.linalg.norm(alvo-olho)
        if self.livre is not None:
            olho = self.livre
        if self.olhar is not None:
            yaw,pitch = self.olhar
            yaw += self.angulo
            frente = np.array([math.sin(yaw)*math.cos(pitch),math.sin(pitch),
                               math.cos(yaw)*math.cos(pitch)])
        elif self.inclinacao < .10:
            # A câmera pode olhar para cima sem baixar o olho abaixo da mesa.
            pitch = -self.inclinacao
            frente = np.array((-math.sin(self.angulo)*math.cos(pitch),math.sin(pitch),
                               -math.cos(self.angulo)*math.cos(pitch)))
        direita=np.cross(frente,[0,1,0])
        direita/=np.linalg.norm(direita)
        cima=np.cross(direita,frente)
        vista=np.eye(4)
        vista[:3,:3]=[direita,cima,-frente]
        vista[:3,3]=-vista[:3,:3]@olho
        f=1/math.tan(math.radians(45)/2)
        perto,longe=.1,longe or metros(89)
        projecao=np.array([[f/aspecto,0,0,0],[0,f,0,0],
                          [0,0,(longe+perto)/(perto-longe),2*longe*perto/(perto-longe)],
                          [0,0,-1,0]])
        return projecao,vista

    def ponto_no_plano(self,x,y,largura,altura,aspecto,plano):
        inversa=np.linalg.inv(np.matmul(*self.matrizes(aspecto,plano)))
        nx,ny=2*x/largura-1,1-2*y/altura
        perto=inversa@[nx,ny,-1,1]
        longe=inversa@[nx,ny,1,1]
        perto=perto[:3]/perto[3]
        direcao=longe[:3]/longe[3]-perto
        if abs(direcao[1])<1e-9:
            return None
        t=(plano-perto[1])/direcao[1]
        return perto+t*direcao if t>=0 else None
