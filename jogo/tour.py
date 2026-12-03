"""Apresentação guiada. Cada entrada cria seu próprio estado de demonstração."""
from math import pi

from graficos.camera import Camera
from graficos.tabuleiro import casa_em, centro
from jogo.configuracao import PLANO
from jogo.cores_pecas import EditorCor
from jogo.interacao import ArrastePeca
from jogo.sessao import Sessao

# Título, texto, mapa, vista (ângulo, inclinação, distância, foco) e ações.
MESA = (pi+.23,.78,15,(0,0,0))
DETALHE = (.17,.31,4.8,(0,.65,0))
SLIDES = (
    ("Uma mesa, dois jogos e oito mundos","Bruno Prado dos Santos e Lucas Cerqueira Portela · UFCIMG\nComputação Gráfica · Professor Raulivan Rodrigo da Silva","ventos",(.3,.29,52,(0,6,-12)),("Iniciar percurso",)),
    ("Uma jogada, duas partidas","Arraste o peão de e2 a e4 ou use Espaço. Vire a mesa e volte para conferir a posição.","dia",MESA,("Mover peão","Virar a mesa")),
    ("Como construímos o cavalo","Arraste o cavalo entre as duas casas marcadas. Em dourado, a Bézier e seus quatro controles.","dia",(.1,.52,6.8,(0,.48,0)),("Destacar um triângulo","Abrir malha","Traçar Bézier","Ver peça")),
    ("Do perfil à superfície","Girar o perfil em torno do eixo vertical produz anéis. Os triângulos unem os anéis vizinhos.","dia",DETALHE,("Gerar anéis","Ligar dois anéis","Fechar superfície","Rever perfil")),
    ("Escala ou perspectiva?","Compare a altura da árvore com a mesa. Depois observe o mesmo modelo de outra posição.","ventos",(.3,.32,14,(0,2,0)),("Ampliar árvore","Restaurar escala")),
    ("Como a projeção muda a imagem?","", "dia",(0,.29,8,(0,.64,0)),("Usar ortográfica","Usar perspectiva")),
    ("A cor da peça","Escolha na roda. Ajuste o valor e o alfa do halo.","dia",(.17,.24,3.25,(0,.71,0)),("Alterar matiz",)),
    ("Luz, material e sombra","Compare pedra e bronze sob a mesma luz. Depois desloque o sol e acompanhe a sombra.","dia",(.45,.45,5,(0,.55,0)),("Mover a luz","Restaurar luz")),
    ("Onde aparece o brilho?","","dia",(0,.33,5.4,(0,.62,0)),("Trocar acabamentos","Restaurar acabamentos")),
    ("Uma gota do chafariz","A gota dourada pertence ao mesmo jato. Observe a subida, a queda e o reinício da trajetória.","dia",(.2,.28,5.2,(-9.4,1.7-PLANO,0)),("Câmera lenta","Pausar","Retomar")),
    ("Da gota à onda","","mares",(.55,.48,44,(15,0,-38)),("Ativar ressaca","Acalmar o mar")),
    ("Como a nave escolhe o caminho","As células douradas formam a reta de Bresenham. Avance um passo ou reproduza o voo.","orbitas",(0,.88,50,(0,8-PLANO,-11)),("Próxima célula",)),
    ("Da geometria ao comando","Ao terminar o giro, a mesa ativa a outra partida. As duas posições ficam guardadas.\nUse as setas para rever o percurso ou os números de 1 a 9 para ir aos primeiros slides.","dia",MESA,("Voltar à capa",)),
)


class Tour:
    def __init__(self, ui):
        self.original = {k:getattr(ui,k) for k in
                         ("camera","sessao","editor_cor","colecao","chuva","comparacao","revisao","arraste","promocao_visual")}
        self.abrir(ui,0)

    def abrir(self,ui,indice):
        self.indice=max(0,min(len(SLIDES)-1,indice))
        self.titulo,self.texto,self.mapa,vista,self.acoes=SLIDES[self.indice]
        self.etapa=0
        self.tempo=0.
        self.velocidade=1. if self.indice in (9,10) else 0.
        self.tracado=0.
        self.luz=False
        self.casa=27
        self.arraste=None
        ui.sessao=Sessao()
        ui.camera=Camera()
        ui.camera.recuperar(vista)
        ui.camera.inclinacao=ui.camera.alvo_inclinacao
        ui.camera.distancia=ui.camera.alvo_distancia
        ui.editor_cor=EditorCor()
        ui.colecao="madeira"
        ui.chuva=ui.comparacao=False
        ui.revisao=ui.arraste=ui.promocao_visual=None
        if self.indice==1:
            ui.sessao.selecionar(12)
            ui.sessao.opcoes=[l for l in ui.sessao.opcoes if l.destino==28]
        if self.indice==6:
            ui.editor_cor.abrir("madeira","HSV")
            ui.editor_cor.ajustar("madeira","S",.65)

    @property
    def explicacao(self):
        mensagens={
            1: ("Translação: siga a seta de e2 a e4. Mova o peão.", "Rotação: a linha marca o eixo da mesa. Vire e volte: o lance continua em e4."),
            2: ("Observe a silhueta do cavalo. Arraste-o entre as casas marcadas.", "Primitivas: três vértices dourados delimitam uma face triangular.", "Os triângulos vizinhos formam a malha que sustenta a silhueta.", "Curvas: acompanhe o traçado do centro do pescoço pelos quatro controles de Bézier."),
            3: ("Este contorno associa um raio a cada altura.", "Ao girar o perfil, seus pontos descrevem anéis.", "Observe a faixa dourada de triângulos que conecta dois anéis vizinhos.", "A repetição das faixas fecha o corpo torneado."),
            4: ("Altura de referência: 1×. A câmera está fixa.", "Escala: 1,67×. A árvore cresceu em relação à mesa."),
            5: ("Perspectiva: compare dois peões iguais. O mais distante ocupa menos espaço na tela.", "Ortográfica: as alturas projetadas se igualam. A câmera e os peões continuam no mesmo lugar."),
            7: ("Observe a casa sob o peão e a direção indicada pela seta. Agora mova a luz.", "A sombra mudou de direção sobre as casas. A geometria e o material continuam iguais."),
            8: ("Compare os peões de mesma cor: fosco à esquerda e polido à direita. Procure o ponto de brilho.", "Os acabamentos trocaram de lado. O brilho acompanha a intensidade e o expoente especulares."),
            9: ("Siga a gota dourada desde a saída do jato até a queda.", "Em câmera lenta, observe o ponto mais alto da trajetória.", "A simulação está pausada. Use Passo para avançar a idade da gota."),
            10: ("Mar calmo: observe as cristas da superfície. No chafariz cada gota tinha vida própria.", "Ressaca: ondas mais altas e frequentes alteram as normais e o reflexo do céu."),
            11: ("Compare a reta contínua com as células douradas. Cada passo escolhe a próxima célula da grade.",),
        }
        return mensagens[self.indice][self.etapa] if self.indice in mensagens else self.texto

    def sair(self,ui):
        for k,v in self.original.items():
            setattr(ui,k,v)
        ui.tour=None

    def atualizar(self,ui,dt):
        ui.sessao.atualizar(dt)
        self.tempo+=dt*self.velocidade
        if self.indice==2 and self.etapa==3:
            self.tracado=min(1.,self.tracado+dt*.55)
        if self.indice==0:
            ui.camera.angulo+=dt*.07
            self.tempo+=dt

    def acao(self,ui,codigo):
        if codigo=="sair":
            self.sair(ui)
        elif codigo in ("antes","depois","repetir"):
            self.abrir(ui,self.indice+{"antes":-1,"depois":1,"repetir":0}[codigo])
        elif codigo.startswith("ir:"):
            self.abrir(ui,int(codigo[3:]))
        elif codigo=="extra":
            if self.indice==6:
                ui.editor_cor.ajustar("madeira","A",-0.25 if ui.editor_cor.alfa else 1.)
            elif self.indice==7:
                self.luz=not self.luz
                self.etapa=int(self.luz)
                self.tempo=36. if self.luz else 0.
            elif self.indice==9:
                self.velocidade=0.
                self.etapa=2
                self.tempo+=.12
            elif self.indice==11:
                self.velocidade=0. if self.velocidade else 1.
        elif codigo=="acao":
            if self.indice==12:
                self.abrir(ui,0)
            elif self.indice==0:
                self.abrir(ui,1)
            elif self.indice==1 and self.etapa:
                ui.sessao.virar()
            elif self.indice==1:
                ui.sessao.selecionar(28)
                self.etapa=1
            elif self.indice==11:
                self.velocidade=0.
                self.tempo=(int(self.tempo*2.5+.000001)+1)/2.5
            else:
                self.etapa=(self.etapa+1)%(2 if self.indice==7 else len(self.acoes))
                if self.indice==2:
                    self.tracado=0.
                elif self.indice==7:
                    self.luz=bool(self.etapa)
                    self.tempo=36. if self.luz else 0.
                elif self.indice==10:
                    ui.chuva=bool(self.etapa)
                    self.tempo=7. if ui.chuva else 14.
                elif self.indice==6:
                    h=ui.editor_cor.valores[0]
                    ui.editor_cor.ajustar("madeira","H",.17 if h<.83 else -h)
                elif self.indice==9:
                    self.velocidade=(1.,.2,0.)[self.etapa]

    def mouse(self,ui,pressionado,ponto):
        casa=casa_em(ponto[0],ponto[2]) if ponto is not None else None
        origem,destino=(12,28) if self.indice==1 else (self.casa,44 if self.casa==27 else 27)
        if self.indice not in (1,2) or (self.indice==1 and self.etapa):
            return
        if pressionado and casa==origem:
            self.arraste=ArrastePeca(origem,"P" if self.indice==1 else "C",ui.cursor,ponto)
            ui.arraste=self.arraste
        elif not pressionado and self.arraste:
            if casa==destino:
                if self.indice==1:
                    self.acao(ui,"acao")
                else:
                    self.casa=destino
            self.arraste=ui.arraste=None
