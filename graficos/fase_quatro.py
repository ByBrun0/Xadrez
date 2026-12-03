"""Modelos das galerias no oceano, festival, jardim e observatório."""
from math import sin, cos, tau, degrees, atan2
import numpy as np
from PIL import Image
from OpenGL.GL import (GL_BLEND,GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA,GL_FALSE,GL_TRUE,
                       glEnable,glDisable,glBlendFunc,glDepthMask)
from . import estruturas, fauna
from .vegetacao import criar_modelo
from .celeste.render import Ceu
from .efeitos_ambientais import construir, POR_TIPO
from .efeitos_ambientais.render import GPUEfeitos
from .rig_fauna import GPUFauna
from .efeitos_cinema import onda_templo
from .escala_mundo import FAROIS, ESCALA_FAROL
from .malhas import Malha, caixa, revolucao, translacao, rotacao, escala

BARCOS = ((-17,8),(17,-8),(-15,-19),(13,20),(29,12),(-34,-9),
          (-25,27),(27,-28),(-37,-30),(42,-7),(-42,12),(36,32))

def reta_bresenham(inicio, fim):
    x,z = inicio
    dx,dz = abs(fim[0]-x), -abs(fim[1]-z)
    sx,sz = (1 if x<fim[0] else -1), (1 if z<fim[1] else -1)
    erro = dx+dz
    while True:
        yield x,z
        if (x,z)==fim:
            break
        dobro = 2*erro
        if dobro>=dz:
            erro+=dz
            x+=sx
        if dobro<=dx:
            erro+=dx
            z+=sz


IDA_NAVE = tuple(reta_bresenham((-22,-18),(23,-4)))
ROTA_NAVE = IDA_NAVE + IDA_NAVE[-2:0:-1]


def pose_barco(i,t):
    x,z = BARCOS[i]
    if i==0:
        angulo = t*.16
        return x+3*cos(angulo), z+2*sin(angulo), degrees(atan2(-3*sin(angulo),2*cos(angulo)))
    return x,z,i*63


class Ambiente:
    def __init__(self,gpu,tema):
        self.gpu,self.tema=gpu,tema
        self.estruturas={}
        self.vegetais={}
        self.ondas={}
        self.lote_meteoros=None
        self.animais={}
        self.efeitos={}
        self.astros={}
        if tema in ("mares","ventos"):
            rng=np.random.default_rng(25)
            y,x=np.mgrid[-1:1:96j,-1:1:192j]
            dens=np.zeros(x.shape)
            for _ in range(24):
                cx,cy=rng.uniform(-.66,.66),rng.uniform(-.27,.27)
                dens+=np.exp(-((x-cx)/rng.uniform(.14,.34))**2-((y-cy)/rng.uniform(.19,.47))**2)
            img=np.zeros((*x.shape,4),dtype=np.uint8)
            img[:,:,:3]=np.clip(216-20*y[:,:,None]+np.array((0,4,10)),0,255)
            img[:,:,3]=180*np.clip(dens*.40,0,1)*np.clip((1-x*x)*(1-y*y)*3,0,1)
            self.textura_nuvem=gpu.textura(Image.fromarray(img))
            quad=Malha()
            quad.quad(((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)),(0,0,1))
            self.nuvem=gpu.malha(quad)
        if tema=="ventos":
            castelo=Malha()
            castelo.juntar(caixa(7,4,6),translacao(0,2,0),(.56,.51,.49))
            for x in (-3.5,3.5):
                for z in (-3,3):
                    castelo.juntar(revolucao(((1.4,0),(1.25,5),(1.55,5.2),(1.55,5.8),(0,5.8)),12),translacao(x,0,z),(.65,.59,.51))
                    castelo.juntar(revolucao(((1.65,0),(0,2.7)),8),translacao(x,5.8,z),(.31,.40,.47))
            self.castelo=gpu.malha(castelo)
        if tema=="lanternas":
            janelas=Malha()
            for i in range(9):
                for k in range(5):
                    janelas.juntar(caixa(.38,.69,.12),translacao((i-4)*13+(k-2)*.85,1.0,69.4+4*cos(i)),(1.,.72,.34))
            self.janelas=gpu.malha(janelas)
            fita=Malha()
            for j in range(12):
                pts=[(u*.28,.2*sin(u*.52)-dy,.17*cos(u*.44)) for u,dy in ((j,0),(j+1,0),(j+1,.22),(j,.22))]
                fita.quad(pts,cor=(.95,.38,.24))
            self.fita=gpu.malha(fita)
        self.fx=GPUEfeitos() if tema!="orbitas" else None
        self.rig=GPUFauna() if tema in ("mares","ventos") else None

    def objeto(self,nome,m,t):
        if nome not in self.estruturas:
            fixo,movel,pivo,eixo=estruturas.construir(nome,5,True)
            self.estruturas[nome]=(self.gpu.malha(fixo),self.gpu.malha(movel) if len(movel.vertices) else None,pivo,eixo)
        fixo,movel,pivo,eixo=self.estruturas[nome]
        self.gpu.desenhar(fixo,m)
        if movel:
            self.gpu.desenhar(movel,m@translacao(*pivo)@rotacao(t*44,eixo))

    def vida(self,nome,matrizes,p,v,t):
        if nome not in self.animais:
            a=fauna.construir(nome,9,True)
            lote,_=self.rig.lote(a.malha,matrizes,dinamico=True)
            self.animais[nome]=lote,a.modo
        lote,modo=self.animais[nome]
        self.rig.atualizar_lote(lote,matrizes)
        self.rig.exibir(lote,len(matrizes),p@v,modo,t,.75,False)

    def efeito(self,tipo,p,v,t,m,baixa):
        if not self.visivel(m):
            return
        chave=tipo,baixa
        if chave not in self.efeitos:
            malha,n=construir(tipo,1,baixa)
            self.efeitos[chave]=self.fx.malha(malha),n
        self.fx.recurso,self.fx.quantidade=self.efeitos[chave]
        self.fx.modelo,self.fx.seed,self.fx.lod=POR_TIPO[tipo],1,baixa
        self.fx.exibir(p,v,t,m)

    def astro(self,tipo,p,v,t,m,baixa):
        if not self.visivel(m):
            return
        if tipo not in self.astros:
            ceu=Ceu()
            ceu.selecionar(tipo,7,True)
            self.astros[tipo]=ceu
        ceu=self.astros[tipo]
        ceu.lod=baixa
        ceu.instancias([m])
        ceu.desenhar(p,v,t)

    def visivel(self,m):
        centro=self.planos[:,:3]@m[:3,3]+self.planos[:,3]
        raio=np.abs(self.planos[:,:3]@m[:3,:3]).sum(axis=1)
        return np.all(centro>=-1.7*raio)

    def desenhar(self,p,v,t,baixa,clima=False):
        vp=p@v
        self.planos=np.array([vp[3]+s*linha for linha in vp[:3] for s in (-1,1)])
        if self.tema=="mares":
            self.objeto("Colunata em ruínas",translacao(16,-6,-14)@escala(1.8),t)
            for i,nome in enumerate(("Algas","Coral ramificado","Coral em leque")):
                if nome not in self.vegetais:
                    matrizes=[translacao((-1)**j*(12+i*2),-3.5,j*3-12+i)@rotacao(j*53)@escala(3.4) for j in range(9)]
                    self.vegetais[nome]=self.gpu.lote(criar_modelo(nome,3,True),matrizes)
                recurso,n=self.vegetais[nome]
                self.gpu.desenhar(recurso,quantidade=n,brisa=(t,.7))
            for i,(nome,h,y,n) in enumerate((("Peixe-palhaço",.6,-1.6,6),("Peixe-cirurgião",.8,-1.8,5),
                    ("Baleia-jubarte",6.,-.8,1),("Golfinho",2.4,-.8,3),("Arraia",2.,-1.4,2),
                    ("Tartaruga-marinha",1.6,-1.2,2),("Água-viva",1.2,-1.5,5),("Gaivota",1.1,8.,6))):
                grupo=[]
                for j in range(n):
                    a=t*.09+i+j*.18
                    r=32 if i==2 else 14+i*.85+j*.6
                    grupo.append(translacao(r*cos(a),y+.55*sin(2*a+j),r*sin(a))@rotacao(-degrees(a)-90)@escala(h))
                self.vida(nome,grupo,p,v,t)
        elif self.tema=="lanternas":
            for i in range(len(BARCOS)):
                x,z,rumo = pose_barco(i,t)
                self.objeto(("Bote","Barco à vela","Escuna")[i%3],translacao(x,-.56+.17*sin(t+i),z)@rotacao(rumo)@escala(1.5),t)
            self.gpu.desenhar(self.janelas,luz=False)
            for x,z in ((-10,3),(10,-3),(-10,-8.6),(10,8.6)):
                base = translacao(x,7.4,z)@rotacao(12*sin(t*2+x),"z")
                for lado in (-1,1):
                    self.gpu.desenhar(self.fita,base@escala(lado,1,1))
            for i in range(9):
                self.objeto("Pagode",translacao((i-4)*13,-.65,72+4*cos(i))@escala(.8+.18*(i%3)),t)
        elif self.tema=="ventos":
            self.objeto("Aeroplano",translacao(40*cos(t*.045),17,36*sin(t*.045))@rotacao(-degrees(t*.045))@escala(1.4),t)
            self.objeto("Ilha flutuante",translacao(-45,2,-55)@escala(2.4),t)
            self.gpu.desenhar(self.castelo,translacao(-45,16,-55))
            self.vida("Andorinha",[translacao(22*cos(t*.17)-j,11+sin(t+j)*.3,22*sin(t*.17)+(-1)**j*j*.7)@rotacao(-degrees(t*.17)-90)@escala(.9) for j in range(5 if baixa else 11)],p,v,t)
        else:
            passo = (t*2.5) % len(ROTA_NAVE)
            i = int(passo)
            x,z = ROTA_NAVE[i]
            nx,nz = ROTA_NAVE[(i+1)%len(ROTA_NAVE)]
            fracao = passo-i
            self.objeto("Nave alienígena",translacao(x+(nx-x)*fracao,10,z+(nz-z)*fracao)@escala(.64),t)
            self.objeto("Estação espacial",translacao(30*cos(t*.024),15,33*sin(t*.024))@rotacao(t*2)@escala(.1625),t)
            if clima:
                self.meteoros(t)
            for tipo,x,y,z,r in (("galaxia",-36,29,-80,32),("nebulosa",63,27,58,26),("gasoso",-40,17,24,13),("meteoro",15,21,-37,4),("cadente",-18,25,49,6),("aneis",39,13,-42,10),("rochoso",-30,8,62,4),("cometa",-48,19,12,6),("asteroides",20,9,34,6)):
                self.astro(tipo,p,v,t,translacao(x,y,z)@rotacao(14,"x")@escala(r),baixa)

        if clima and self.tema in ("ventos","lanternas"):
            tipo={"ventos":"folhas","lanternas":"lanternas"}[self.tema]
            for i,(x,z) in enumerate(((-12,5),(11,-8),(-8,-15),(14,12))):
                self.efeito(tipo,p,v,t+i,translacao(x,5,z)@escala(5,5,5),baixa)

    def meteoros(self,t):
        # Uma cabeça clara e um rastro afilado compartilham a mesma malha.
        matrizes=[]
        for i in range(6):
            fase=(t*.19+i*.17)%1
            matrizes.append(translacao(-36+58*fase,30-17*fase,-23+i*8))
        if self.lote_meteoros is None:
            malha=Malha()
            perfil=((0,-4.5),(.12,-2.2),(.27,-.25),(.20,.12),(0,.28))
            eixo=rotacao(-106.3,"z")
            for a,b in zip(perfil,perfil[1:]):
                cor=(.46,.58,1.) if b[1]<0 else (1.,.94,.74)
                malha.juntar(revolucao((a,b),8),eixo,cor)
            self.lote_meteoros,_=self.gpu.lote(malha,matrizes,dinamico=True)
        else:
            self.gpu.atualizar_lote(self.lote_meteoros,matrizes)
        self.gpu.desenhar(self.lote_meteoros,quantidade=len(matrizes),luz=False)

    def atmosfera(self,p,v,t,baixa,clima=False):
        if self.tema in ("mares","ventos"):
            camadas=[(68,21)]
            if self.tema=="ventos": camadas.extend(((45,-22),(89,-33)))
            nuvens=[]
            for camada,(raio,y) in enumerate(camadas):
                for i in range(9):
                    a=i*tau/9+camada*.53
                    centro=(raio*cos(a)+3*sin(t*.026),y+3*sin(i*2),raio*sin(a))
                    nuvens.append((v[2,:3]@centro,centro,i,camada))
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            for _,centro,i,camada in sorted(nuvens):
                m=translacao(*centro)
                m[:3,:3]=v[:3,:3].T
                m=m@escala(13+i%4+camada*4,4+camada,1)
                if self.visivel(m):
                    self.gpu.desenhar(self.nuvem,m,textura=self.textura_nuvem,luz=False)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
        if self.tema=="mares":
            periodo=15 if clima else 28
            fase=(t%periodo)/periodo
            altura=sin(fase*tau/2)**4
            if baixa not in self.ondas:
                self.ondas[baixa]=tuple(self.gpu.malha(m) for m in onda_templo(baixa))
            base=translacao(0,-2.1,36)@escala(1+fase,(7.2 if clima else 4.8)*altura+.05,1+fase)
            onda,espuma=self.ondas[baixa]
            self.gpu.desenhar(onda,base,(.15,.43,.59))
            self.gpu.desenhar(espuma,base,(.76,.90,.91))
            a=t*.72+.618033989*6.283
            for x,z in FAROIS:
                self.efeito("farol",p,v,t,translacao(x+18*cos(a),.12+5.2*ESCALA_FAROL-.72,z+18*sin(a))@escala(25,10,25),baixa)
        elif self.tema=="lanternas":
            for i in range(len(BARCOS)):
                x,z,rumo = pose_barco(i,t)
                self.efeito("lanternas",p,v,t+i,translacao(x,6,z)@escala(3,7,3),baixa)
            self.efeito("bioluz",p,v,t,translacao(15,.15,8)@escala(5,.6,4),baixa)
        elif self.tema=="ventos":
            for x,z in ((-11,7),(11,-7),(-17.7,12)):
                self.efeito("cachoeira",p,v,t,translacao(x+2, -9,z+1.8)@escala(1.8,11,2),baixa)
                self.efeito("nevoa",p,v,t,translacao(x,-23,z+2)@escala(8,5,8),baixa)
            self.astro("arco",p,v,t,translacao(18,12,49)@escala(16),baixa)

    def liberar(self):
        for ceu in self.astros.values(): ceu.liberar()
        if self.rig: self.rig.liberar()
        if self.fx: self.fx.liberar()
