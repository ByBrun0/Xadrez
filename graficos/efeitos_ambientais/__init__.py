"""Biblioteca da Fase 2E. Coordenadas locais centradas, +Y para cima."""
from dataclasses import dataclass
from math import sin,cos,pi
import numpy as np

from ..malhas import Malha,caixa,revolucao,escala,translacao,rotacao
from ..vegetacao import criar_modelo


@dataclass(frozen=True)
class Modelo:
    nome: str
    tipo: str
    familia: str
    quantidade: int
    metros: float


MODELOS=tuple(Modelo(*item) for item in (
 ("Oceano","oceano","agua",1,16),("Rio","rio","agua",1,6),("Lago","lago","agua",1,8),
 ("Cachoeira","cachoeira","agua",1,10),("Onda do templo","onda","agua",1,12),
 ("Splash","splash","particula",230,.8),("Gotas","gotas","particula",85,.65),
 ("Jato alto","jato_alto","particula",650,1.8),("Jato baixo","jato_baixo","particula",420,.8),
 ("Chuva","chuva","particula",540,3),("Névoa volumétrica","nevoa","volume",1,8),
 ("Raios de luz","raios","volume",1,6),("Poeira","poeira","particula",520,1.4),
 ("Areia ao vento","areia","particula",790,2),("Tumbleweed","tumbleweed","malha",1,.65),
 ("Fogos de artifício","fogos","particula",1300,9),("Foguete","foguete","malha",1,1),
 ("Fumaça de trem","fumaca","volume",1,2),("Fogo de tocha","fogo","volume",1,.36),
 ("Faíscas","faiscas","particula",180,.45),("Bioluminescência","bioluz","particula",420,1),
 ("Feixe do farol","farol","volume",1,5),("Feixe da nave","nave","volume",1,3),
 ("Supernova","supernova","volume",1,1),("Relâmpago","relampago","malha",1,12),
 ("Lanternas subindo","lanternas","malha",14,.9),("Folhas ao vento","folhas","malha",35,.45)))
POR_TIPO={m.tipo:m for m in MODELOS}


def haste(m,a,b,raio,cor):
    a,b=np.asarray(a),np.asarray(b)
    v=b-a
    h=np.linalg.norm(v)
    y=v/h
    x=np.cross(y,(0,0,1) if abs(y[2])<.95 else (1,0,0))
    x/=np.linalg.norm(x)
    mat=translacao(*a)
    mat[:3,:3]=np.column_stack((x,y,np.cross(x,y)))
    m.juntar(revolucao(((raio,0),(raio*.72,h)),5),mat,cor)


def superficie(tipo,n):
    z,x=np.meshgrid(np.linspace(-1,1,n+1),np.linspace(-1,1,n+1),indexing="ij")
    y=np.zeros_like(x)
    if tipo=="rio":
        x=.38*x+.28*np.sin(z*2.9)
    elif tipo=="lago":
        x,z=x*np.sqrt(1-z*z/2),z*np.sqrt(1-x*x/2)
    elif tipo=="cachoeira":
        y=.79-1.82*np.maximum(z+.15,0)
        z=-.22+.47*np.minimum(z+.15,0)+.20*np.tanh(6*(z+.15))+.12*np.maximum(z,0)**2
        x*=.55
    dados=np.zeros((n+1,n+1,11),np.float32)
    dados[:,:,0],dados[:,:,1],dados[:,:,2]=x,y,z
    dados[:,:,4]=1
    dados[:,:,6],dados[:,:,7]=np.meshgrid(np.linspace(0,1,n+1),np.linspace(0,1,n+1))
    dados[:,:,8:]=1
    m=Malha()
    m.vertices=np.stack((dados[:-1,:-1],dados[1:,:-1],dados[1:,1:],dados[:-1,:-1],dados[1:,1:],dados[:-1,1:]),axis=2).reshape(-1,11)
    return m


def construir(tipo,seed=1,lod=False):
    modelo=POR_TIPO[tipo]
    rng=np.random.default_rng(seed)
    m=Malha()
    if modelo.familia=="agua":m=superficie(tipo,32 if lod else 76)
    elif modelo.familia=="volume":m=caixa(2,2,2)
    elif modelo.familia=="particula":
        m.quad(((-1,-1,0),(1,-1,0),(1,1,0),(-1,1,0)))
    elif tipo=="tumbleweed":
        for i in range(32 if lod else 65):
            a=rng.normal(size=3);a/=np.linalg.norm(a)
            b=np.cross(a,(0,1,0));b/=np.linalg.norm(b)
            c=np.cross(a,b)
            raio=rng.uniform(.29,.51)
            fase=rng.uniform(0,2*pi)
            pts=[raio*(b*cos(t+fase)+c*sin(t+fase))+.048*a*sin(t*3+fase) for t in np.linspace(0,rng.uniform(2,5),10)]
            tom=(rng.uniform(.46,.71),.36,.17)
            for j,(p,q) in enumerate(zip(pts,pts[1:])):
                haste(m,p,q,.009*(1-j/13),tom)
                if j%3==0:haste(m,p,p*.97+(q-p)*.65+a*.09,.006,tom)
    elif tipo=="relampago":
        pts=[np.array((0.,.94,0.))]
        for i in range(18):
            pts.append(pts[-1]+rng.uniform((-.13,-.105,-.075),(.13,-.092,.075)))
        for i,(a,b) in enumerate(zip(pts,pts[1:])):
            haste(m,a,b,.017-i*.00054,(.84,.90,1))
            if i%3==1:
                p=a.copy();lado=(-1)**i
                for k in range(5):
                    q=p+np.array((lado*rng.uniform(.04,.12),-rng.uniform(.04,.10),rng.uniform(-.06,.06)))
                    haste(m,p,q,.008/(1+.28*k),(.51,.65,1));p=q
    elif tipo=="lanternas":
        m=revolucao(((.10,0),(.14,.04),(.17,.17),(.14,.29),(.10,.31)),12,(.99,.54,.19))
        for y,r in ((.01,.115),(.28,.145)):m.juntar(revolucao(((r,0),(r,.016)),12),translacao(0,y,0),(.48,.20,.11))
        m.juntar(revolucao(((.042,0),(.036,.04),(0,.07)),8),translacao(0,.008,0),(1,.90,.49))
        for i in range(6):
            a=i*pi/3
            haste(m,(.13*cos(a),.03,.13*sin(a)),(.15*cos(a),.28,.15*sin(a)),.004,(.92,.70,.34))
    elif tipo=="folhas":
        m=criar_modelo("Folha solta",seed,lod)
        m.vertices=np.ascontiguousarray(m.vertices[:,:11])
    elif tipo=="foguete":
        m=revolucao(((.052,-.23),(.068,-.20),(.068,.16),(.094,.16),(0,.34)),16,(.80,.22,.16))
        for y in (-.15,-.06,.04):m.juntar(revolucao(((.069,0),(.069,.024)),16),translacao(0,y,0),(.96,.81,.54))
        haste(m,(.05,-.53,0),(.05,.06,0),.011,(.63,.46,.24))
    return m,max(1,modelo.quantidade//(2 if lod else 1))
