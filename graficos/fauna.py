"""Fauna em espaço local. +X aponta para a cabeça e +Y para cima."""
from dataclasses import dataclass
from math import pi,sin,cos
import numpy as np
from .malhas import Malha,esfera,translacao,rotacao,escala

PEIXES=("Peixe-palhaço","Peixe-cirurgião","Sardinha")
AVES=("Gaivota","Pombo","Andorinha","Arara")
MODELOS=(*PEIXES,"Cardume","Baleia-jubarte","Golfinho","Arraia","Tartaruga-marinha","Água-viva",*AVES,"Macaco","Cavalo","Camelo","Borboleta","Vaga-lume","Pedestres","Revoada")
# Metros por unidade de autoria.
ESCALA_M=dict(zip(MODELOS,(.085,.14,.10,.10,6.5,1.2,.70,.56,.17,.34,.19,.13,.39,.43,.99,1.18,.060,.014,.91,.13),strict=True))
PRETO=(.08,.083,.09)
CREME=(.91,.85,.70)
BRANCO=(.95,.94,.86)
AZUL=(.18,.36,.48)
OURO=(.96,.63,.18)
MARROM=(.42,.24,.15)


class Escultor:
    def __init__(self,seed,lod):
        self.rng=np.random.default_rng(seed)
        self.n=10 if lod else 20
        self.esfera=esfera(1,self.n)
        self.m=Malha()
        self.grupo=0
        self.ancora_x=0.
        self.tint=self.rng.uniform(.90,1.05,3)

    def oval(self,p,r,cor,angulo=0):
        inicio=len(self.m.vertices)
        self.m.juntar(self.esfera,translacao(*p)@rotacao(angulo,"z")@escala(*r),np.array(cor)*self.tint)
        for v in self.m.vertices[inicio:]:
            v[6:8]=[self.grupo,self.ancora_x]

    def tubo(self,pontos,larguras,alturas,cor,guia=(0,0,1),pintar=None):
        """Seções elípticas orientadas pela tangente, com normais suaves."""
        pts=np.asarray(pontos,dtype=float)
        anterior=None
        for i,(p,r,h) in enumerate(zip(pts,larguras,alturas,strict=True)):
            tang=pts[min(len(pts)-1,i+1)]-pts[max(0,i-1)]
            tang/=np.linalg.norm(tang)
            u=np.asarray(guia)-np.dot(guia,tang)*tang
            if np.linalg.norm(u)<.001:
                u=np.cross(tang,(0,1,0))
            u/=np.linalg.norm(u)
            v=np.cross(u,tang)
            anel=[]
            for j in range(self.n):
                a=2*pi*j/self.n
                pos=p+u*r*cos(a)+v*h*sin(a)
                normal=u*cos(a)/max(r,.002)+v*sin(a)/max(h,.002)
                normal/=np.linalg.norm(normal)
                lo,hi=max(0,i-1),min(len(pts)-1,i+1)
                deriva=(larguras[hi]-larguras[lo])*cos(a)*u+(alturas[hi]-alturas[lo])*sin(a)*v
                normal-=tang*np.dot(normal,deriva)/max(.001,np.linalg.norm(pts[hi]-pts[lo]))
                normal/=np.linalg.norm(normal)
                c=cor if pintar is None else pintar(p,a)
                anel.append((*pos,*normal,self.grupo,self.ancora_x,*(np.array(c)*self.tint)))
            if anterior:
                for j in range(self.n):
                    k=(j+1)%self.n
                    self.m.vertices.extend((anterior[j],anel[j],anel[k],anterior[j],anel[k],anterior[k]))
            anterior=anel

    def ramo(self,pts,raios,cor):
        self.tubo(pts,raios,raios,cor)

    def olho(self,x,y,z,r):
        for s in (-1,1):
            self.oval((x,y,s*z),(r,r,r*.63),CREME)
            self.oval((x+.14*r,y+.06*r,s*(z+.47*r)),(.74*r,.76*r,.32*r),PRETO)

    def lamina(self,pts,larguras,cor,esp=.025):
        self.tubo(pts,larguras,[min(esp,w*.35) for w in larguras],cor,(1,0,0))


def nadador(e,nome):
    baleia=nome=="Baleia-jubarte"
    golfinho=nome=="Golfinho"
    cetaceo=baleia or golfinho
    base={"Peixe-palhaço":(.97,.41,.10),"Peixe-cirurgião":(.09,.36,.78),"Sardinha":(.40,.62,.68)}.get(nome,AZUL)
    xs=np.linspace(-.84,1,39)
    pts=[(x,.034*cos(3*x),0) for x in xs]
    def raio(x):
        return max(.006,(1-((x+.84)/1.84)**3)**.58*(.19+.81*np.sin((x+.84)/1.84*pi*.70)))
    barriga=.32 if nome=="Sardinha" or golfinho else .46
    def cor(p,a):
        x=p[0]
        if nome=="Peixe-palhaço":
            d=min(abs(x-c-.045*cos(2*a)) for c in (-.52,.03,.57))
            if d<.11:return BRANCO if d<.075 else PRETO
        if nome=="Peixe-cirurgião" and abs(sin(a)-.32-.40*sin(4*x))<.25:return PRETO
        return np.array(base)*(.76+.21*sin(a)) if sin(a)>-.28 else np.array(base)*.40+np.array(CREME)*.58
    e.tubo(pts,[raio(x)*(.36 if cetaceo else .19) for x in xs],[raio(x)*barriga for x in xs],base,pintar=cor)
    e.olho(.63,.086,.30 if baleia else (.276 if golfinho else .177),.048 if cetaceo else .055)
    for s in (-1,1):
        e.lamina([(.31,-.14,s*.13),(.18,-.19,s*.35),(-.14,-.31,s*(.95 if baleia else .50)),(-.27,-.30,s*(1.02 if baleia else .54))],[.085,.12,.064,.004],base)
    dorsal=[(-.28,.24,0),(-.38,.37,0),(-.49,.43,0),(-.48,.25,0)] if baleia else [(.12,.22,0),(-.01,.47,0),(-.20,.61,0),(-.19,.36,0)]
    e.tubo(dorsal,[.05,.035,.009,.012],[.19,.15,.007,.06],base,(0,0,1))
    for s in (-1,1):
        p=[(-.77,0,0),(-.91,0,s*.16),(-1.14,.02,s*.42),(-1.22,.02,s*.51)] if cetaceo else [(-.80,0,0),(-.96,s*.11,0),(-1.14,s*.24,0),(-1.19,s*.33,0)]
        e.lamina(p,[.055,.13,.076,.005],OURO if nome=="Peixe-cirurgião" else base)
    if baleia:
        e.oval((.71,.012,0),(.40,.155,.265),base)
        for s in (-1,1):
            for i in range(7):
                x=.62+i*.060
                z=.253*(1-((x-.70)/.42)**2)**.5
                e.oval((x,.068,s*z),(.034,.026,.029),(.39,.51,.56))
        e.oval((.57,-.13,0),(.45,.18,.29),(.51,.62,.65))
        for s in (-1,1):
            for j in range(5):
                a=.32+j*.235
                sulco=[]
                for x in np.linspace(.22,.96,12):
                    r=np.sqrt(1-((x-.57)/.45)**2)
                    sulco.append((x,-.13-.181*r*sin(a),s*.292*r*cos(a)))
                e.ramo(sulco,[.005]*12,AZUL)
    if golfinho:e.tubo([(.76,.0,0),(.99,-.035,0),(1.25,-.028,0)],[.14,.09,.015],[.10,.055,.016],base)


def ave(e,nome):
    arara=nome=="Arara"
    cor={"Arara":(.78,.17,.12),"Gaivota":BRANCO,"Pombo":(.42,.47,.52),"Andorinha":(.14,.23,.35)}[nome]
    asa=(.16,.41,.68) if arara else np.array(cor)*.72
    e.oval((0,0,0),(.47,.20,.19),cor)
    e.oval((.35,.16,0),(.19,.20,.16),cor)
    if nome=="Pombo":
        e.oval((.236,.111,0),(.15,.153,.158),(.23,.41,.37))
    for s in (-1,1):
        if arara:
            e.oval((.378,.165,s*.132),(.115,.088,.046),CREME)
            for j in range(3):
                e.ramo([(.34,.131+j*.025,s*.17),(.42,.124+j*.025,s*.17)],[.006,.003],MARROM)
        for j in range(4):
            e.oval((-.32+j*.09,-.014,s*.17),(.12,.071,.018),np.array(cor)*(.83+.034*j))
    e.olho(.41,.20,.164 if arara else .14,.035)
    e.tubo([(.46,.15,0),(.57,.14,0),(.67,.065 if arara else .13,0)],[.10,.075,.003],[.085,.058,.005],OURO if nome=="Gaivota" else PRETO)
    for s in (-1,1):
        e.lamina([(-.32,0,s*.03),(-.58,.02,s*.08),(-(.95 if arara or nome=="Andorinha" else .70),.05,s*.15)],[.09,.10,.012],asa)
        e.grupo=s
        l=1.23 if nome=="Gaivota" else .97
        e.lamina([(.04,.02,s*.10),(.015,.09,s*.34),(-.04,.15,s*.65),(-.24,.16,s*l)],[.21,.25,.17,.013],asa,.055)
        for j in range(7):
            z=.37+j*.088
            e.lamina([(.02-.018*j,.10,s*z),(-.18-.021*j,.095,s*(z+.10)),(-.32-.018*j,.09,s*(z+.21))],[.073,.084,.013],PRETO if j>4 else asa)
        e.grupo=0
        e.ramo([(-.04,-.14,s*.10),(-.13,-.23,s*.10),(-.19,-.24,s*.11)],[.025,.016,.007],OURO)


def recife(e,nome):
    if nome=="Água-viva":
        e.tubo([(0,y,0) for y in (-.03,.01,.13,.27,.37,.39)],[.38,.46,.43,.31,.15,.004],[.38,.46,.43,.31,.15,.004],(.74,.48,.78),(1,0,0))
        for j in range(12):
            a=2*pi*j/12
            e.ramo([(.42*cos(a),.055,.42*sin(a)),(.40*cos(a),.15,.40*sin(a)),(.28*cos(a),.286,.28*sin(a)),(.10*cos(a),.373,.10*sin(a))],[.012,.011,.008,.003],(.87,.64,.83))
        for j in range(16):
            a=j*pi/8;h=e.rng.uniform(.49,.98)
            e.ramo([(.33*cos(a)+.055*sin(k*.8+a),-h*k/8,.33*sin(a)+.045*cos(k*.9+a)) for k in range(9)],[.017*(1-k/11) for k in range(9)],(.77,.62,.80))
    elif nome=="Arraia":
        for s in (-1,1):
            e.lamina([(.06,0,s*.005),(.04,.025,s*.28),(-.04,.035,s*.61),(-.27,.01,s*.94)],[.47,.41,.27,.006],(.28,.43,.48),.09)
        e.ramo([(-.31,0,0),(-.65,.01,0),(-1.05,.015,.07),(-1.45,.045,.14)],[.077,.034,.015,.003],AZUL)
        e.olho(.28,.089,.095,.043)
    else:
        e.oval((0,.03,0),(.59,.26,.40),(.31,.39,.21))
        for i in range(5):
            x=(i-2)*.19
            for j in (-1,0,1):
                z=j*.19
                y=.03+.26*np.sqrt(max(.01,1-(x/.59)**2-(z/.40)**2))
                e.oval((x,y-.035,z),(.135,.042,.115),(.44,.42+.025*j,.24))
        e.oval((.60,.02,0),(.19,.12,.12),(.47,.52,.28))
        e.olho(.69,.065,.093,.026)
        for s in (-1,1):
            for x,l in ((.25,.68),(-.37,.44)):
                e.lamina([(x,0,s*.21),(x-.05,-.035,s*.39),(x-.24,-.08,s*l)],[.10,.12,.012],(.45,.52,.31))


def terrestre(e,nome):
    humano=nome=="Pedestres";macaco=nome=="Macaco";camelo=nome=="Camelo"
    pele=(.72,.48,.33)
    pelo=(.71,.53,.31) if camelo else MARROM
    if humano or macaco:
        e.oval((0,.99,0),(.21,.34,.21),(.22,.43,.50) if humano else pelo)
        e.oval((.02,1.45,0),(.18,.20,.15),pele if humano else pelo)
        e.oval((.15,1.43,0),(.096,.12,.12),pele)
        e.olho(.166,1.49,.112,.027)
        e.oval((.229,1.444,0),(.036,.032,.049),(.30,.18,.13) if macaco else pele)
        e.ramo([(.228,1.398,-.055),(.242,1.388,0),(.228,1.398,.055)],[.005,.008,.005],MARROM)
        if humano:
            e.oval((0,.78,0),(.177,.090,.19),(.22,.23,.26))
            e.oval((.009,1.28,0),(.14,.071,.15),(.73,.73,.62))
        if humano:e.oval((0,1.61,0),(.17,.075,.15),PRETO)
        for s in (-1,1):
            e.oval((0,1.46,s*.14),(.055,.066,.042),pele)
            for braco in (False,True):
                e.grupo=s*(2 if braco else 1)
                z=s*(.19 if braco else .11)
                pts=[(0,1.21,z),(-.06,.94,z*1.23),(.08,.69 if humano else .48,z*1.26)] if braco else [(0,.79,z),(.10,.44,z),(-.02,.10,z)]
                e.ramo(pts,[.091,.075,.049],pelo if macaco else (pele if braco else (.19,.23,.30)))
                x,y,z=pts[-1]
                e.oval((x+.033,y,z),(.074 if braco else .12,.055,.058),pele if braco or macaco else PRETO)
        e.grupo=0
        if macaco:e.ramo([(-.12,.80,0),(-.41,.70,0),(-.72,.84,.04),(-.84,1.11,.06),(-.73,1.26,.08),(-.61,1.21,.08)],[.065,.055,.044,.033,.026,.015],pelo)
        return
    e.oval((0,.97,0),(.66,.30,.23),pelo)
    if camelo:
        for x in (-.25,.14):e.oval((x,1.19,0),(.24,.34,.19),pelo)
    e.ramo([(.40,1.06,0),(.58,1.26,0),(.72,1.61,0)],[.24,.16,.12],pelo)
    e.oval((.83,1.61,0),(.23,.13,.12),pelo,-14)
    e.oval((1.01,1.54,0),(.106,.093,.104),(.51,.37,.26))
    e.olho(.83,1.66,.105,.032)
    for s in (-1,1):
        e.oval((.72,1.78,s*.073),(.048,.104,.04),pelo)
        e.oval((1.054,1.565,s*.079),(.035,.020,.015),PRETO)
        e.ramo([(.95,1.49,s*.079),(1.02,1.484,s*.088),(1.076,1.506,s*.056)],[.007,.009,.004],MARROM)
        for frente in (-1,1):
            e.grupo=3*s*frente
            e.ancora_x=frente*.43
            x=frente*.43;z=s*.15
            e.ramo([(x,.94,z),(x-frente*.065,.64,z),(x+.05,.40,z),(x,.105,z)],[.145,.081,.060,.042],pelo)
            e.oval((x+.022,.071,z),(.10,.064,.070),PRETO)
    e.grupo=0
    e.ramo([(-.53,1.11,0),(-.72,.98,0),(-.77,.74,.03),(-.76,.49,.05)],[.08,.095,.07,.02],PRETO)
    if not camelo:
        for i in range(9):e.oval((.44+i*.033,1.29+i*.045,0),(.095,.085,.068),PRETO)


def inseto(e,nome):
    borboleta=nome=="Borboleta"
    e.oval((0,0,0),(.26,.058,.058),PRETO)
    e.oval((.24,.02,0),(.075,.065,.072),PRETO)
    if not borboleta:e.oval((-.21,0,0),(.12,.062,.066),(.88,1.,.26))
    for s in (-1,1):
        e.ramo([(.24,.04,s*.033),(.33,.15,s*.078),(.38,.20,s*.13)],[.012,.007,.009],PRETO)
        for j in range(3):
            x=.13-j*.11
            e.ramo([(x,-.025,s*.036),(x+.03,-.09,s*.092),(x-.02,-.12,s*.13)],[.009,.007,.003],PRETO)
        e.grupo=s
        for j in range(2 if borboleta else 1):
            x=.11-j*.28
            l=.58-j*.14 if borboleta else .34
            pts=[(x,0,s*.025),(x+.045,.042,s*l*.50),(x+.11,.074,s*l*.85),(x+.15,.078,s*l)]
            if borboleta:
                # Células alares com nervuras radiais e faixa de pontos no contorno.
                secoes=9 if e.n==10 else 17
                def vertice(t,u):
                    perfil=sin(pi*t)**.68
                    largura=(.225 if j==0 else .175)*perfil
                    pos=(x+.13*t+u*largura,.014+.082*t+.026*perfil*(1-u*u),s*(.023+l*t))
                    n=(0,.99,-s*.13)
                    return pos,n
                for k in range(secoes):
                    t0,t1=k/secoes,(k+1)/secoes
                    for h in range(12):
                        u0,u1=h/6-1,(h+1)/6-1
                        t=(t0+t1)/2;u=(u0+u1)/2
                        nervura=abs(sin((u+.19*t)*9.2))<.22
                        margem=abs(u)>.76 or t>.86
                        c=(.96,.45+.17*t,.09) if not margem and not nervura else PRETO
                        if margem and .61<t<.93 and h in (1,10) and k%3==0:c=CREME
                        for tt,uu in ((t0,u0),(t0,u1),(t1,u1),(t0,u0),(t1,u1),(t1,u0)):
                            pos,n=vertice(tt,uu)
                            e.m.vertices.append((*pos,*n,e.grupo,0.,*(np.array(c)*e.tint)))
            else:
                e.lamina(pts,[.026,.079,.060,.007],(.61,.72,.66),.009)
                for jn in (-1,0,1):
                    e.ramo([(x,.026,s*.03),(x+.04+jn*.04,.058,s*l*.50),(x+.12+jn*.028,.080,s*l*.83)],[.005,.003,.001],MARROM)
        e.grupo=0


@dataclass
class Animal:
    malha: Malha
    modo: int
    metros: float
    matrizes: list
    seed: int


def construir(nome,seed=1,lod=False):
    if nome not in MODELOS:raise ValueError(nome)
    e=Escultor(seed,lod)
    if nome in PEIXES or nome in ("Cardume","Baleia-jubarte","Golfinho"):
        nadador(e,"Sardinha" if nome=="Cardume" else nome)
        modo=2 if nome in ("Baleia-jubarte","Golfinho") else 1
    elif nome in AVES or nome=="Revoada":
        ave(e,"Andorinha" if nome=="Revoada" else nome);modo=3
    elif nome in ("Água-viva","Arraia","Tartaruga-marinha"):
        recife(e,nome);modo=4 if nome=="Água-viva" else 5
    elif nome in ("Borboleta","Vaga-lume"):
        inseto(e,nome);modo=6
    else:
        terrestre(e,nome);modo=7
    dados=np.asarray(e.m.vertices,dtype=np.float32)
    proporcao=e.rng.uniform(.94,1.06,3)
    dados[:,:3]*=proporcao
    dados[:,7]*=proporcao[0]
    dados[:,3:6]/=proporcao
    dados[:,3:6]/=np.maximum(np.linalg.norm(dados[:,3:6],axis=1,keepdims=True),1e-9)
    e.m.vertices=dados
    matrizes=[np.eye(4)]
    if nome=="Cardume":
        matrizes=[]
        for i in range(15):
            x,z=divmod(i,3)
            p=np.array([(x-2)*2.35+.57*(z%2),.31*sin(i*2.4),(z-1)*1.06])+e.rng.uniform(-.10,.10,3)
            matrizes.append(translacao(*p)@rotacao(e.rng.uniform(-12,12))@escala(e.rng.uniform(.80,1.04)))
    if nome=="Revoada":
        matrizes=[]
        for i in range(9):
            fila=(i+1)//2
            lado=(-1)**i
            matrizes.append(translacao(-fila*1.35,e.rng.uniform(-.22,.22),lado*fila*1.6)
                            @rotacao(e.rng.uniform(-9,9))@escala(e.rng.uniform(.88,1.03)))
    if nome=="Pedestres":
        matrizes=[translacao(x,0,z)@rotacao(a)@escala(h) for x,z,a,h in ((-.69,.18,-23,.94),(.09,-.39,18,1.04),(.71,.29,7,.88))]
    return Animal(e.m,modo,ESCALA_M[nome],matrizes,seed)
