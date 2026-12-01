"""Arredores em setores e motivos animados, separados da mesa."""
from collections import defaultdict
from math import cos, pi, sin, tau

from .distribuicao import distribuir
from .escala_mundo import metros
from .malhas import Malha, caixa, escala, esfera, revolucao, rotacao, translacao


PALETAS = {
    "dia": ((.42,.51,.47),(.58,.51,.46),(.34,.45,.31)),
    "floresta": ((.20,.38,.25),(.33,.44,.25),(.13,.30,.22)),
    "faroeste": ((.60,.31,.21),(.70,.39,.24),(.46,.27,.25)),
    "deserto": ((.81,.54,.29),(.91,.68,.37),(.64,.38,.29)),
    "mares": ((.27,.38,.40),(.40,.48,.42),(.24,.35,.41)),
    "orbitas": ((.36,.38,.50),(.38,.48,.65),(.36,.29,.53)),
    "lanternas": ((.31,.22,.36),(.42,.27,.38),(.74,.43,.25)),
    "ventos": ((.37,.53,.48),(.43,.60,.49),(.63,.69,.54)),
}


def telhado(tipo="casa"):
    altura = .94 if tipo=="torre" else .83
    largura = .71 if tipo=="torre" else 1.
    malha = Malha().juntar(caixa(largura,altura,1),translacao(0,altura/2,0))
    for lado in (-1,1):
        teto = translacao(lado*.28*largura,altura+.12,0)@rotacao(
            0 if tipo=="armazem" else lado*-31,"z")
        malha.juntar(caixa(.68*largura,.08,1.12),teto,(.72,.62,.57))
    for x in (-.28,.28):
        for z in (-.506,.506):
            malha.juntar(caixa(.14,.19,.016),translacao(x,.56,z),(.97,.75,.45))
    return malha


def crista_de_areia():
    """Crista deslocada a sotavento, com a base submersa no terreno."""
    malha=Malha()
    for i in range(24):
        for k in range(5):
            pontos=[]
            for j,l in ((i,k),(i,k+1),(i+1,k+1),(i+1,k)):
                a,r=tau*j/24,l/5
                pontos.append((r*cos(a)+.38*(1-r),1.12*(1-r*r)-.14,
                               .68*r*sin(a)+.09*cos(2*a)*r))
            malha.quad(pontos,(0,1,0),(.98-.08*k/5,.94-.05*k/5,.86))
    return malha


class Horizontes:
    def __init__(self,gpu):
        self.gpu = gpu
        self.recursos = {}
        self.moveis = {}
        self.geometrias = {}

    def preparar(self,tema,qualidade):
        setores = 7 if qualidade=="baixa" else 9
        if setores not in self.geometrias:
            relevo = esfera(1,setores)
            tipos = {
                "duna": relevo, "rocha":relevo,
                "casa":telhado(), "armazem":telhado("armazem"), "torre":telhado("torre"),
                "ilha":revolucao(((.14,-.9),(.60,-.48),(.93,-.16),(1.,.05),(0,.12)),setores*2),
                "ilhota":revolucao(((1.,-.28),(.84,.12),(.36,.58),(0,.62)),setores*2),
                "mesa":revolucao(((1.1,-.3),(.93,.12),(.63,.78),(.48,.84),(0,.84)),setores*2),
                "nuvem":esfera(1,9),
            }
            self.geometrias[setores] = {nome:self.gpu.malha(malha) for nome,malha in tipos.items()}
        geometrias = self.geometrias[setores]
        if tema=="deserto" and "crista" not in geometrias:
            geometrias["crista"]=self.gpu.malha(crista_de_areia())
        if tema=="dia" and "bairro_casa" not in geometrias:
            from .praca import fachada
            for tipo in ("casa","armazem","torre","relogio"):
                geometrias["bairro_"+tipo]=self.gpu.malha(fachada(tipo))
        relogio=False
        agrupados = defaultdict(list)
        paleta = PALETAS[tema]
        for marco in distribuir(tema,metros):
            if tema=="orbitas":
                continue
            if (tema=="faroeste" and marco.tipo in ("casa","armazem","torre")) or marco.tipo.startswith("arvore"):
                continue
            modelo = (translacao(marco.x,marco.y,marco.z)@rotacao(marco.angulo)
                      @escala(*marco.dimensoes))
            setor = marco.setor//2
            tipo=marco.tipo
            cor=paleta[marco.cor]
            if tema=="deserto":
                tipo="crista"
                cor=((.85,.61,.37),(.88,.67,.43),(.79,.55,.33))[marco.cor]
            if tema=="dia":
                if tipo=="torre" and not relogio:
                    tipo="relogio"
                    relogio=True
                tipo="bairro_"+tipo
                cor=((.95,.86,.72),(.80,.85,.82),(.88,.71,.62))[marco.cor]
            agrupados[setor,tipo].append((modelo,cor))
        recursos = []
        for (setor,tipo),itens in agrupados.items():
            matrizes,cores = zip(*itens)
            recursos.append((setor,tipo,self.gpu.lote(None,matrizes,recurso=geometrias[tipo],cores=cores)))
        self.recursos[tema,qualidade] = tuple(recursos)

    def desenhar(self,tema,qualidade,vista,tempo):
        chave = tema, qualidade
        if chave not in self.recursos:
            self.preparar(*chave)
        # A câmera enxerga metade do mundo. Setores laterais extras evitam saltos visuais.
        frente = -vista[2,:3]
        visiveis = [frente[0]*cos((i+.5)*tau/4)+frente[2]*sin((i+.5)*tau/4) > -.92
                    or abs(frente[1]) > .78 for i in range(4)]
        for setor,tipo,(malha,n) in self.recursos[chave]:
            if visiveis[setor]:
                modelo = translacao(3*sin(tempo*.068),0,2*cos(tempo*.061)) if tipo=="nuvem" else None
                self.gpu.desenhar(malha,modelo,luz=1 if tema=="dia" else 2,quantidade=n)

    def preparar_moveis(self,tema):
        m = Malha()
        if tema=="mares":
            m.juntar(esfera(1.,15),escala(4.6,.85,1.25),(.17,.28,.33))
            m.juntar(esfera(.38,9),translacao(3,.45,0)@escala(1,.8,1.9),(.23,.36,.39))
        elif tema=="ventos":
            m.juntar(esfera(1,12),escala(.78,1.13,.78),(.92,.63,.39))
            m.juntar(caixa(.38,.34,.38),translacao(0,-1.22,0),(.52,.38,.26))
        else:
            m.triangulo(((0,.13,0),(-.70,0,-.16),(-.24,.02,.48)),cor=(.79,.81,.73))
            m.triangulo(((0,.13,0),(.70,0,-.16),(.24,.02,.48)),cor=(.79,.81,.73))
        self.moveis[tema] = self.gpu.malha(m)

    def desenhar_moveis(self,tema,tempo,baixa,celebracao=0.):
        if tema not in ("dia","ventos"):
            return
        if tema not in self.moveis:
            self.preparar_moveis(tema)
        malha = self.moveis[tema]
        if tema=="mares":
            fase = (tempo/32)%1
            self.gpu.desenhar(malha,translacao(-26+52*fase,-1.45+1.03*sin(pi*fase)**16,27))
        elif tema=="ventos":
            for i in range(2 if baixa else 4):
                a = tempo*.08+i*1.63
                self.gpu.desenhar(malha,translacao(27*cos(a),9+.9*sin(a+i),27*sin(a)))
        else:
            for i in range(3 if baixa else 6):
                a = tempo*.34+i*.87
                subida = 3.6*celebracao
                self.gpu.desenhar(malha,translacao(18*cos(a),4+.32*sin(tempo*4+i)+subida,18*sin(a))
                                 @rotacao(-a*180/pi)@escala(.58))
