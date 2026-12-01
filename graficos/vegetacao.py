"""Modelos botânicos triangulados. Cada vértice foliar guarda a inserção do pecíolo."""
from math import cos, sin, pi, tau
from random import Random

import numpy as np

from .malhas import Malha

ARVORES = ("Carvalho", "Árvore de floresta", "Figueira de selva", "Palmeira",
           "Árvore de ilha", "Árvore ancestral")
MODELOS = ARVORES + ("Folha solta", "Arbusto", "Margaridas", "Papoulas", "Campânulas",
                     "Cipó", "Samambaia", "Grama", "Cogumelos", "Algas", "Coral ramificado",
                     "Coral em leque", "Mandacaru", "Palma florida", "Pétalas")
CASCA = (.40,.245,.145)
VERDE = (.26,.52,.17)


def vetor(x,y,z):
    return np.array((x,y,z))


def radial(a,r,h):
    return vetor(r*cos(a),h,r*sin(a))


def unitario(v):
    return v / max(np.linalg.norm(v),1e-9)


class Planta(Malha):
    def __init__(self,seed,lod):
        super().__init__()
        self.rng = Random(seed)
        self.lod = lod

    def tubo(self,pontos,raios,cor=CASCA,lados=7,frisos=0,achatamento=1.):
        """Varre anéis ao longo da linha central, com sulcos longitudinais."""
        pontos = np.asarray(pontos)
        aneis = []
        guia = vetor(0,0,1)
        for i,(p,r) in enumerate(zip(pontos,raios)):
            eixo = unitario(pontos[min(i+1,len(pontos)-1)]-pontos[max(0,i-1)])
            if abs(guia@eixo)>.96:
                guia = vetor(1,0,0)
            u = unitario(guia-eixo*(guia@eixo))
            guia = u
            v = np.cross(eixo,u)
            anel = []
            for j in range(lados):
                a = tau*j/lados
                n = cos(a)*u+sin(a)*v
                sulco = cos(3*a+.4*i)
                relevo = r*(1+frisos*sulco)
                pos = p+relevo*(cos(a)*u*achatamento+sin(a)*v)
                if achatamento != 1.:
                    n = unitario(cos(a)*u/achatamento+sin(a)*v)
                tom = tuple(c*(.93+.07*cos(a)+frisos*sulco) for c in cor)
                # UV negativo reserva o material de casca para estrias procedurais.
                uv = (-3.+a/tau, p[1]) if cor==CASCA else (-1.,0.)
                anel.append((*pos,*n,*uv,*tom,*pos))
            if aneis:
                anterior = aneis[-1]
                for j in range(lados):
                    k = (j+1)%lados
                    self.vertices.extend((anterior[j],anterior[k],anel[k],anterior[j],anel[k],anel[j]))
            aneis.append(anel)

    def lamina(self,p,a,l,w,h,cor=VERDE,curva=.18,recorte=0,omitir=False):
        """Lâmina dobrada na nervura; o par UV identifica tecido e fase."""
        d = radial(a,l,h)
        lado = radial(a+pi/2,w,0)
        torcao = self.rng.uniform(-.23,.23)
        if omitir:
            return
        anterior = None
        secoes = 2 if self.lod else 6
        for i in range(secoes+1):
            t = i/secoes
            meio = p+t*d+vetor(0,l*curva*sin(pi*t),0)
            perfil = sin(pi*t)**.80*(1.18-.38*t)*(1+recorte*cos(i*pi))
            asa = lado+vetor(0,torcao*w*t,0)
            linha = [meio-asa*perfil,meio+vetor(0,w*.32*perfil,0),meio+asa*perfil]
            if anterior is not None:
                for j in (0,1):
                    pts = [anterior[j],anterior[j+1],linha[j+1],linha[j]]
                    n = unitario(np.cross(pts[2]-pts[0],pts[3]-pts[1]))
                    for k in (0,1,2,0,2,3):
                        fator = (1.15 if (k in (1,2)) == (j==0) else .86)*(.90+.12*t)
                        longitudinal = t if k>=2 else t-1/secoes
                        lateral = j-1+int(k in (1,2))
                        self.vertices.append((*pts[k],*n,1+longitudinal,lateral,*(c*fator for c in cor),*p))
            anterior = linha

    def fronde(self,p,a,l,queda,n):
        pts = [p+radial(a,l*t,l*(.34*sin(pi*t)-queda*t)) for t in np.linspace(0,1,n+1)]
        self.tubo(pts,np.linspace(l*.013,l*.002,n+1),(.40,.49,.19),4)
        for i,q in enumerate(pts[:-1]):
            t = i/n
            comp = l*(.10+.22*sin(pi*(.12+.88*t)))
            for lado in (-1,1):
                self.lamina(q,a+lado*(1.10-.4*t),comp,comp*.17,-comp*.36)

    def arvore(self,tipo):
        r = self.rng
        palmeira = tipo=="Palmeira"
        antiga = tipo=="Árvore ancestral"
        selva = tipo=="Figueira de selva"
        ilha = tipo=="Árvore de ilha"
        estreita = tipo=="Árvore de floresta"
        raio = .046 if palmeira or estreita else (.098 if antiga else .064)
        topo = .88 if palmeira else .80
        def centro(t):
            return vetor((.13 if ilha or palmeira else .047)*t*t+.025*sin(t*5)*t,topo*t,.03*sin(3*t))
        niveis = np.linspace(0,1,17 if palmeira else 8)
        self.tubo([centro(t) for t in niveis],
                  [raio*(1.55 if t==0 else (1-.77*t if not palmeira else .75+.08*cos(16*pi*t))) for t in niveis],
                  CASCA,9 if self.lod else 15,.19)
        for i in range(6):
            a = i*2.4
            self.tubo([centro(.17),radial(a,raio*1.3,.043),radial(a,raio*2.6,.008)],
                      [raio*.6,raio*.43,.004],CASCA,5)
        if palmeira:
            for i in range(12):
                self.fronde(centro(1),i*2.4,r.uniform(.40,.57),r.uniform(-.36,.54),5 if self.lod else 10)
            return
        if antiga:
            for i in range(5):
                a = i*2.4
                pontos = [centro(t)+radial(a+t*2,raio*(1.15-t),0) for t in np.linspace(.02,.84,8)]
                self.tubo(pontos,np.linspace(.045,.007,8),(.40,.27,.16),7,.18)
        n = 17
        for i in range(n):
            t = .35+.65*(i+.4)/n
            a = i*2.4+r.uniform(-.3,.3)
            l = (.25 if estreita else .42)*(1-.58*((t-.49)/.55)**2)*r.uniform(.85,1.12)
            p = centro(t)
            b = p+radial(a,l*.54,.09)
            q = b+radial(a+.22,l*.46,.12)
            if ilha:
                q += vetor(.22,-.035,0)
            self.tubo([p,b,q],[raio*.46,raio*.24,.008],CASCA,6,.14)
            if selva and i%3==0:
                self.tubo([b,b+radial(a,.022,-.13),b+radial(a+.4,.03,-b[1]+.014)],
                          [.012,.007,.005],(.42,.32,.18),5)
                self.tubo([b,(q+b)/2-vetor(0,.16,0),q],[.005]*3,(.26,.36,.14),4)
            for j in range(5):
                az = a+(j-2)*.85+r.uniform(-.24,.24)
                base = b+(q-b)*r.random()
                ponta = base+radial(az,r.uniform(.08,.17),r.uniform(.045,.13))
                simplificar = self.lod and j%2==1
                if not simplificar:
                    self.tubo([base,ponta],[.012,.0025],CASCA,4)
                verde = np.array((.43,.60,.21) if ilha else ((.19,.46,.24) if selva else VERDE))*r.uniform(.74,1.22)
                for k in range(9):
                    ins = base+(ponta-base)*(k+1)/9
                    self.lamina(ins,az+(-1)**k*r.uniform(.45,1.5),r.uniform(.075,.129),
                                .042 if selva or self.lod else .032,r.uniform(-.046,.04),verde,
                                recorte=.20 if tipo=="Carvalho" else 0,
                                omitir=simplificar or (self.lod and k%2==1))

    def flor(self,p,cor,n,largura=.047):
        fase = self.rng.random()*tau
        for i in range(n):
            self.lamina(p,fase+tau*i/n,largura*2,largura*.52,largura*.55,cor,-.18)
        self.tubo([p,p+vetor(0,.016,0),p+vetor(0,.022,0)],[.019,.022,.002],(.94,.62,.12),8)

    def herbacea(self,tipo):
        r = self.rng
        zero = vetor(0,0,0)
        if tipo in ("Folha solta","Pétalas"):
            for i in range(1 if tipo=="Folha solta" else 4):
                self.lamina(radial(i*2.4,i*.19,i*.045),i*2.4+r.uniform(-.18,.18),.55,r.uniform(.13,.18),.07,
                            (.71,.35,.09) if tipo=="Folha solta" else (.94,.42,.53),.26)
        elif tipo in ("Mandacaru","Palma florida"):
            for i in range(5):
                a = i*2.4
                p = zero if i==0 else radial(a,.035,.24+i*.065)
                b = p+radial(a,.18 if i else .018,.10)
                q = b+vetor(0,.27 if i else .65,0)
                palma = tipo=="Palma florida"
                largo = (.14 if palma else .068) if i else (.17 if palma else .09)
                alturas = np.linspace(0,1,12)
                pts = [b+(q-b)*t for t in alturas]
                raios = [largo*(.12+.88*sin(pi*(.05+t*.94))**(.55 if tipo=="Palma florida" else .18)) for t in alturas]
                self.tubo([p]+pts,[.04]+raios,(.24,.51,.34),14,.16,.34 if palma else 1.)
                for j in range(22):
                    k = 1+j%10
                    ang = j*2.4
                    ins = pts[k]+radial(ang,raios[k]*.98,0)*vetor(1,1,.34 if palma else 1)
                    self.tubo([ins,ins+radial(ang,.027,.018)],[.003,.0004],(.87,.77,.53),3)
                self.flor(q+vetor(0,.01,0),(.96,.28,.42),8,.052)
        elif tipo=="Cogumelos":
            for i in range(7):
                p = radial(i*2.4,.12*(i**.5),0)
                h = r.uniform(.17,.38)
                niveis = (0,.55,.94,1,1.05,1.16,1.31)
                raios = (.105,.073,.095,.50,.54,.39,.012)
                pts = [p+vetor(t*.018,h*t,0) for t in niveis]
                for j,cor in enumerate([(.83,.72,.51)]*2+[(.95,.83,.65)]+[(.72,.29,.14)]*3):
                    self.tubo(pts[j:j+2],[x*h for x in raios[j:j+2]],cor,16,.09)
        elif tipo.startswith("Coral"):
            def ramo(p,a,h,n):
                q = p+radial(a,h*r.uniform(.24,.7),h)
                self.tubo([p,(p+q)/2+radial(a+.7,h*.09,0),q],[h*.21,h*.14,h*.055],
                          (.83,.35+.035*n,.27),7,.12)
                if n:
                    for lado in (-1,1):
                        ang = (.10 if lado==1 else pi-.10) if tipo.endswith("leque") else a+lado*1.27
                        ramo(q,ang+r.uniform(-.34,.34),h*r.uniform(.57,.83),n-1)
            ramo(zero,r.uniform(.3,1.2),.29,6 if tipo.endswith("leque") else 5)
        elif tipo=="Algas":
            for i in range(9):
                a = i*2.4
                h = r.uniform(.46,.94)
                base = radial(a,r.uniform(.02,.17),0)
                pts = [base+radial(a,.075*sin(7*t+i)*t,h*t) for t in np.linspace(0,1,10)]
                self.tubo(pts,np.linspace(.012,.004,10),(.38,.43,.17),5)
                for j in range(2,10):
                    az = a+(-1)**j*1.3
                    self.lamina(pts[j],az,.17,.037,.08,(.35,.51,.23),.38,.17)
                    if j%3==0:
                        ins = pts[j]
                        self.tubo([ins,ins+radial(az,.013,.02),ins+radial(az,.02,.054)],
                                  [.005,.019,.003],(.50,.51,.21),7)
        elif tipo=="Cipó":
            pts = [radial(t*9,.08+.04*t,t) for t in np.linspace(0,1,29)]
            self.tubo(pts,np.linspace(.023,.009,29),(.33,.37,.16),7,.14)
            for i in range(1,28,2):
                self.lamina(pts[i],i*2.4,.16,.057,-.065)
        else:
            n = {"Grama":58,"Samambaia":12,"Arbusto":26,"Algas":22}.get(tipo,9)
            for i in range(n):
                a = i*2.4+r.uniform(-.3,.3)
                p = radial(a,r.uniform(.015,.24),0)
                h = r.uniform(.3,.65)
                if tipo=="Samambaia":
                    self.fronde(p,a,h,-r.uniform(.22,.68),12)
                elif tipo=="Grama":
                    self.lamina(p,a,h*.44,h*r.uniform(.018,.038),h,(.30,.51,.15),.42)
                else:
                    q = p+radial(a,.16,h)
                    self.tubo([p,(p+q)/2,q],[.013,.009,.004],VERDE,5)
                    for j in range(8 if tipo=="Arbusto" else 3):
                        self.lamina(p+(q-p)*(j+1)/(8 if tipo=="Arbusto" else 4),i+j*2.4,.14,.044,.038)
                    if tipo=="Campânulas":
                        for j in range(6):
                            self.lamina(q,j*tau/6,.071,.044,-.095,(.54,.40,.83),-.26)
                    elif tipo in ("Margaridas","Papoulas"):
                        self.flor(q+vetor(0,.01,0),(.96,.91,.73) if tipo=="Margaridas" else (.92,.22,.15),
                                  13 if tipo=="Margaridas" else 5,.047 if tipo=="Margaridas" else .095)


def criar_modelo(nome,seed=1,lod=False):
    if nome not in MODELOS:
        raise ValueError(nome)
    planta = Planta(seed,lod)
    if nome in ARVORES:
        planta.arvore(nome)
    else:
        planta.herbacea(nome)
    dados = np.asarray(planta.vertices,dtype=np.float32)
    minimo = dados[:,:3].min(axis=0)
    maximo = dados[:,:3].max(axis=0)
    altura = maximo[1]-minimo[1]
    escala = altura if nome in ARVORES else max(maximo-minimo)
    origem = np.array([0,minimo[1],0])
    for inicio in (0,11):
        dados[:,inicio:inicio+3] = (dados[:,inicio:inicio+3]-origem)/escala
    planta.vertices = dados
    return planta
