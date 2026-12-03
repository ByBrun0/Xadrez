"""Reúne recursos de desenho sem conhecer as regras dos jogos."""
import math

import numpy as np
from PIL import Image
from OpenGL.GL import *

from jogo.configuracao import PLANO, CENTRO_TABULEIRO, BRONZE, perfil_qualidade, nome_qualidade
from . import cenario, tabuleiro
from .modelos_colecoes import modelos as modelos_colecao
from .malhas import Malha, revolucao, esfera, translacao, rotacao, escala
from .mapas import MAPAS, TOM_CHUVA, estrelas
from .materiais import FOSCO, PEDRA, MADEIRA, BRONZE_POLIDO
from .renderizador import Renderizador
from .painel import dimensoes
from .efeitos import folha, folhas_em_movimento
from .bosque import Bosque
from .particulas import ParticulasPraca
from .sombras import Sombras
from .agua import Agua
from .cenarios_fantasticos import CenariosFantasticos
from .colecoes import COLECOES
from .horizontes import Horizontes
from .figuras_tour import FigurasTour
from .fase_quatro import Ambiente
from .mapas_aridos import MapaArido
from .floresta import Floresta
from .praca import Praca,ciclo
from .efeitos_cinema import EfeitosCinema
from .escala_mundo import metros
from .pos_processamento import PosProcessamento
from collections import defaultdict

MATERIAIS_CENARIO = {"pedra": PEDRA, "piso": PEDRA, "bacias": PEDRA,
                     "madeira": MADEIRA, "bronze": BRONZE_POLIDO}

class Cena:
    def __init__(self):
        self.gpu=Renderizador()
        self.figuras_tour=FigurasTour(self.gpu)
        self.agua=Agua(self.gpu)
        self.fantasticos = CenariosFantasticos(self.gpu)
        self.horizontes = Horizontes(self.gpu)
        self.efeitos_cinema = EfeitosCinema(self.gpu)
        self.pos = PosProcessamento()
        self.colecao = "madeira"
        self.tom_pecas = (1.,1.,1.)
        self.particulas = ParticulasPraca()
        self.qualidade=None
        self.grupos={}
        self.modelos={}
        self.lotes_pecas={}
        self.imagens_originais=cenario.carregar_imagens()
        self.imagens={}
        self.astros={}
        self.estrelas={}
        self.faces={}
        corpo,detalhes,face,alca=tabuleiro.criar()
        self.corpo,self.detalhes,self.face,self.alca=[self.gpu.malha(m) for m in (corpo,detalhes,face,alca)]
        self.disco=self.gpu.malha(revolucao(((0,0),(1,0)),32))
        anel=revolucao(((0.40,0),(0.43,0.01),(0.46,0)),32)
        self.anel=self.gpu.malha(anel)
        self.cantos = self.gpu.malha(tabuleiro.cantos_casa())
        self.sombras=Sombras(self.gpu)
        self.quad=Malha()
        self.quad.quad(((0,0,0),(1,0,0),(1,1,0),(0,1,0)),(0,0,1))
        self.quad=self.gpu.malha(self.quad)
        self.ceus={nome:self.gpu.textura(cenario.ceu(nome),False) for nome in MAPAS}
        y,x = np.mgrid[-1:1:96j,-1:1:96j]
        halo = np.full((96,96,4),255,dtype=np.uint8)
        halo[:,:,3] = (80*np.maximum(0.,1-np.hypot(x,y))**2.8).astype(np.uint8)
        self.halo = self.gpu.textura(Image.fromarray(halo),False)
        self.praca = None
        self.ambientes_quatro = {}
        self.aridos = {}
        self.floresta = None
        self.bosque = Bosque(self.gpu)
        self.folha=self.gpu.malha(folha())
        self.tela=self.gpu.textura(Image.new("RGB",(720,540)),False)
        self.imagem_tela = None
        self.imagem_painel = None
        self.painel=self.gpu.textura(Image.new("RGB",(276,800)),False)
        self.faixa=self.gpu.textura(Image.new("RGB",(740,78)),False)
        self.aviso_turno=self.gpu.textura(Image.new("RGB",(440,38)),False)
        self.aviso_chave=None
        for qualidade in ("alta","baixa","normal"):
            self.definir_qualidade(qualidade)
        for imagem in self.imagens_originais.values():
            imagem.close()
        self.imagens_originais.clear()

    def definir_qualidade(self,qualidade):
        qualidade=nome_qualidade(qualidade)
        perfil=perfil_qualidade(qualidade)
        if qualidade not in self.grupos:
            self.grupos[qualidade]={nome:self.gpu.malha(m) for nome,m in cenario.criar(qualidade=="baixa").items()}
            self.astros[qualidade]=self.gpu.malha(esfera(1,perfil.segmentos_astro))
            self.estrelas[qualidade]=self.gpu.malha(estrelas(perfil.estrelas))
            self.imagens[qualidade]={}
            for nome,imagem in self.imagens_originais.items():
                reduzida=imagem.copy()
                reduzida.thumbnail((perfil.limite_textura,perfil.limite_textura),Image.Resampling.LANCZOS)
                self.imagens[qualidade][nome]=self.gpu.textura(reduzida)
            segmentos=perfil.segmentos_pecas
            self.preparar_colecao(qualidade, "madeira", segmentos)
        self.qualidade=qualidade

    def preparar_colecao(self, qualidade, colecao, segmentos):
        _, paleta, ornamento, _ = COLECOES[colecao]
        jogos = []
        for damas in (False,True):
            modelos = {}
            for tipo, malhas in modelos_colecao(colecao,segmentos,damas).items():
                for lado in (0,1):
                    unida = Malha()
                    for malha, cor in zip(malhas,(paleta[lado],ornamento,(.045,.035,.02))):
                        unida.juntar(malha,cor=cor)
                    modelos[tipo.lower() if lado else tipo] = self.gpu.malha(unida)
            jogos.append(modelos)
        self.modelos[qualidade, colecao] = jogos

    @staticmethod
    def matriz_peca(p,x,y,z,tamanho,tombo,damas):
        base=translacao(x,PLANO+y,z) @ escala(tamanho) @ rotacao(tombo,"z")
        if p.islower():
            base=base@rotacao(180)
        if not damas and p.upper() in "CB":
            base=base@rotacao(90)
        return base

    def desenhar_peca(self,p,x,y,z,tamanho=1,tombo=0,damas=False,emissao=0.):
        if tamanho<0.005:
            return
        base = self.matriz_peca(p,x,y,z,tamanho,tombo,damas)
        modelo=self.modelos[self.qualidade,self.colecao][int(damas)][p]
        self.gpu.desenhar(modelo,base,cor=self.tom_pecas,material=COLECOES[self.colecao][3],emissao=emissao)

    def desenhar_posicao(self,instancias,damas,animada):
        grupos = defaultdict(list)
        for p,x,y,z,tamanho,tombo in instancias:
            if tamanho >= .005:
                grupos[p].append((x,y,z,tamanho,tombo))
        configuracao = self.qualidade,self.colecao
        material = COLECOES[self.colecao][3]
        for p,grupo in grupos.items():
            paradas = []
            for x,y,z,tamanho,tombo in grupo:
                if y or tombo or tamanho!=1:
                    self.desenhar_peca(p,x,y,z,tamanho,tombo,damas,
                                       .11 if self.colecao=="jade" and .03<y<.13 and not animada else 0.)
                else:
                    paradas.append((x,z))
            if len(paradas)==1:
                x,z = paradas[0]
                self.desenhar_peca(p,x,0,z,damas=damas)
            elif paradas:
                chave = (*configuracao,damas,p)
                posicoes = tuple(paradas)
                lote,anteriores = self.lotes_pecas.get(chave,(None,None))
                if anteriores!=posicoes:
                    matrizes = [self.matriz_peca(p,x,0,z,1,0,damas) for x,z in posicoes]
                    if lote is None:
                        modelo = self.modelos[configuracao][int(damas)][p]
                        lote,_ = self.gpu.lote(None,matrizes,recurso=modelo,dinamico=True)
                    else:
                        self.gpu.atualizar_lote(lote,matrizes)
                    self.lotes_pecas[chave] = lote,posicoes
                self.gpu.desenhar(lote,cor=self.tom_pecas,material=material,quantidade=len(posicoes))

    def desenhar(self,largura,altura,interface,tempo,somente_cena=False):
        janela_x,janela_y=glfw_window_size(interface.janela)
        cena_logica,_=dimensoes(janela_x)
        cena_x=round(largura*cena_logica/janela_x)
        tour=interface.tour
        if tour:
            cena_x=round(largura*.66)
            tempo=tour.tempo
        s=interface.sessao
        cinema = interface.cinema
        if cinema:
            tempo=cinema.tempo-5*cinema.ato
        fotografia = interface.vista_foto is not None
        camera=interface.camera
        self.definir_qualidade(interface.qualidade)
        perfil=perfil_qualidade(interface.qualidade)
        self.colecao = interface.colecao
        self.tom_pecas = interface.editor_cor.tons.get(self.colecao,(1.,1.,1.))
        if (self.qualidade,self.colecao) not in self.modelos:
            self.preparar_colecao(self.qualidade,self.colecao,perfil.segmentos_pecas)
        pulsacao=1+0.035*math.sin(tempo*0.8) if perfil.pulsacao_luzes else 1
        processamento = False
        if (fotografia or cinema) and perfil.brilho:
            processamento = self.pos.iniciar(cena_x,altura)
            self.gpu.textura_ativa = None
        glViewport(0,0,cena_x,altura)
        glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
        glDisable(GL_DEPTH_TEST)
        self.gpu.iniciar(np.eye(4),np.eye(4))
        tema = interface.mapa_visual
        chuva_real=interface.chuva and tema in ("dia","floresta")
        mapa = MAPAS[tema]
        fantasia = tema != "dia"
        baixa = self.qualidade == "baixa"
        efeito = not interface.comparacao
        limite = metros(perfil.distancia_m)
        projecao,vista = camera.matrizes(cena_x/altura,PLANO,limite)
        if tour and tour.indice==5 and tour.etapa:
            # Mesmo campo vertical no plano focal, sem divisão pela profundidade.
            orto=np.eye(4)
            orto[0,0]=projecao[0,0]/camera.distancia
            orto[1,1]=projecao[1,1]/camera.distancia
            orto[2,2]=-2/(limite-.1)
            orto[2,3]=-(limite+.1)/(limite-.1)
            projecao=orto
        if tema=="dia":
            if self.praca is None:
                self.praca=Praca()
            mapa,sol,postes=ciclo(mapa,tempo if efeito else 0.)
            self.praca.fundo(projecao,vista,mapa,sol,postes,tempo if efeito else 0.,interface.chuva)
            self.gpu.textura_ativa=None
        else:
            ceu_chuva = TOM_CHUVA if chuva_real else (1,1,1)
            self.gpu.desenhar(self.quad,translacao(-1,-1,0)@escala(2,2,1),
                              cor=ceu_chuva,textura=self.ceus[tema],luz=False)
        glEnable(GL_DEPTH_TEST)
        self.gpu.iniciar(projecao,vista,mundo=True)
        self.gpu.configurar_mapa(mapa,perfil,altura,pulsacao*(postes if tema=="dia" else 1.),chuva=chuva_real,
                                 efeito=efeito or tema!="lanternas")
        if fantasia and not chuva_real:
            astro = np.asarray(mapa.astro)
            if tema != "orbitas":
                # Um astro distante acompanha a translação do observador.
                astro = astro - vista[:3,:3].T @ vista[:3,3]
            tamanho = mapa.raio_astro*5.8
            quadro = np.eye(4)
            quadro[:3,:3] = vista[:3,:3].T
            quadro[:3,3] = astro
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE)
            glDepthMask(GL_FALSE)
            self.gpu.desenhar(self.quad,quadro@escala(tamanho)@translacao(-.5,-.5,0),
                             cor=mapa.cor_astro,textura=self.halo,luz=False)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
            self.gpu.desenhar(self.astros[self.qualidade], translacao(*astro)@escala(mapa.raio_astro),
                             mapa.cor_astro, luz=False)
            if mapa.noite:
                self.gpu.desenhar(self.estrelas[self.qualidade], cor=(0.80,0.87,1.0), luz=False)
            if tema != "orbitas":
                glClear(GL_DEPTH_BUFFER_BIT)
        self.horizontes.desenhar(tema,self.qualidade,vista,tempo)
        if efeito and fantasia and tema not in ("faroeste","deserto"):
            tempo_moveis = (9+cinema.tempo*1.1 if cinema and tema=="mares" else tempo)
            self.horizontes.desenhar_moveis(tema,tempo_moveis,baixa,0.)
        chave = (self.qualidade, tema) if fantasia else self.qualidade
        if chave not in self.grupos:
            self.grupos[chave] = {nome:self.gpu.malha(m) for nome,m in cenario.criar(baixa,tema).items()}
        for nome,malha in self.grupos[chave].items():
            cor = (1,1,1)
            if nome=="lampadas" and tema=="dia":
                cor=(.53+.78*postes,.59+.59*postes,.65+.22*postes)
            elif nome=="lampadas" and not mapa.noite:
                cor = (0.54,0.61,0.70)
            elif nome=="lampadas":
                cor=(pulsacao,pulsacao,pulsacao)
            self.gpu.desenhar(malha,cor=cor,textura=self.imagens[self.qualidade].get(nome,0),
                             luz=nome!="lampadas",
                             material=MATERIAIS_CENARIO.get(nome,FOSCO))
        proteger_tabuleiro = tema in ("floresta","deserto","ventos") and camera.livre is None and np.linalg.norm(camera.foco)<1.
        self.bosque.desenhar(tema,projecao,vista,tempo,(1.65 if chuva_real else 1.) if efeito else 0.,proteger_tabuleiro)
        quantidade = (8 if baixa else 14) if tema=="ventos" else (0 if fantasia else perfil.folhas)
        for matriz in folhas_em_movimento(tempo, quantidade if efeito else 0, tema=="ventos"):
            self.gpu.desenhar(self.folha,matriz,(.87,.62,.19) if tema=="ventos" else (.63,.38,.13))
        if fantasia:
            if tema in ("deserto","faroeste"):
                if tema not in self.aridos:
                    self.aridos[tema] = MapaArido(self.gpu,tema)
                self.aridos[tema].desenhar(projecao,vista,tempo if efeito else 0.,self.qualidade,interface.chuva,proteger_tabuleiro)
                self.gpu.iniciar(projecao,vista,mundo=True)
                self.gpu.textura_ativa=None
            else:
                self.fantasticos.desenhar(tema, baixa, tempo, efeito)
            if tema == "floresta":
                if self.floresta is None:
                    self.floresta = Floresta(self.gpu)
                self.floresta.desenhar(projecao, vista, tempo if efeito else 0., baixa, interface.chuva, proteger_tabuleiro)
                self.gpu.iniciar(projecao,vista,mundo=True)
                self.gpu.textura_ativa = None
            if tema in ("mares","lanternas","ventos","orbitas"):
                if tema not in self.ambientes_quatro:
                    self.ambientes_quatro[tema]=Ambiente(self.gpu,tema)
                ambiente=self.ambientes_quatro[tema]
                instante=tempo if efeito else 0.
                ambiente.desenhar(projecao,vista,instante,baixa,interface.chuva)
                self.gpu.iniciar(projecao,vista,mundo=True)
                self.gpu.textura_ativa=None
            if tema=="mares":
                self.agua.desenhar_lago(tempo,baixa,efeito,interface.chuva)
            elif tema=="lanternas":
                self.agua.desenhar_festival(tempo,baixa,efeito)
            if tema in ("mares","lanternas","ventos"):
                ambiente.atmosfera(projecao,vista,instante,baixa,interface.chuva)
                self.gpu.iniciar(projecao,vista,mundo=True)
                self.gpu.textura_ativa=None
        else:
            self.agua.desenhar(tempo, mapa.noite, baixa)
            if efeito:
                self.praca.vida(projecao,vista,tempo,baixa,0.,postes)
            self.praca.fontes(projecao,vista,tempo if efeito else 0.,baixa,bool(tour and tour.indice==9))
            self.gpu.iniciar(projecao,vista,mundo=True)
            self.gpu.textura_ativa=None
        virada=s.virada
        angulo=s.lado*180
        altura_tab=0
        if virada:
            angulo=virada.lado*180+virada.angulo
            altura_tab=virada.altura
        modelo=translacao(0,CENTRO_TABULEIRO+altura_tab,0)@rotacao(angulo,"x")
        self.gpu.desenhar(self.corpo,modelo,(0.26,0.13,0.065),self.imagens[self.qualidade]["madeira"],
                         material=MADEIRA)
        self.gpu.desenhar(self.detalhes,modelo,BRONZE,material=BRONZE_POLIDO)
        self.gpu.desenhar(self.alca,modelo,(0.76,0.51,0.21),material=BRONZE_POLIDO)
        acabamento = interface.acabamento
        for lado in (0,1):
            chave_face = lado, interface.alto_contraste, acabamento
            if chave_face not in self.faces:
                self.faces[chave_face] = self.gpu.textura(tabuleiro.textura_face(*chave_face))
            self.gpu.desenhar(self.face,modelo@rotacao(lado*180,"x"),
                             textura=self.faces[chave_face],
                             material=(.19,42,(.70,.89,1.)) if acabamento=="esmaltado" else MADEIRA)

        if virada:
            lado=virada.lado_pecas
            instancias=virada.instancias(s.partidas[lado].posicao.tabuleiro)
        else:
            lado=s.lado
            tabuleiro_visivel = s.tabuleiro_visual() if cinema else interface.tabuleiro_exibido
            arraste=None if cinema else interface.arraste
            visual=None if cinema else (arraste if arraste and arraste.visivel else interface.promocao_visual)
            if s.animacao:
                instancias=s.animacao.instancias()
            else:
                instancias=[]
                for casa,p in enumerate(tabuleiro_visivel):
                    if p!="." and (visual is None or casa!=visual.casa):
                        x,z=tabuleiro.centro(casa)
                        selecionada=not fotografia and casa==(s.passos[-1] if s.passos else s.selecao)
                        y=0
                        if selecionada:
                            y=0.07+(0.025*math.sin(tempo*4) if perfil.levitacao else 0)
                        instancias.append((p,x,y,z,1,0))
                if visual:
                    instancias.append((visual.peca,visual.x,visual.altura,visual.z,1,0))
                    casa=tabuleiro.casa_em(visual.x,visual.z)
                    if casa is not None and not visual.retornando:
                        x,z=tabuleiro.centro(casa)
                        cor=(0.37,0.81,0.48) if casa in s.destinos else (0.88,0.32,0.23)
                        self.gpu.desenhar(self.anel,translacao(x,PLANO+0.016,z),cor,luz=False)
            for casa in (s.destinos if not (fotografia or cinema) else ()):
                x,z=tabuleiro.centro(casa)
                if interface.destino_captura(casa):
                    contraste = interface.alto_contraste
                    self.gpu.desenhar(self.cantos if contraste else self.anel,
                                     translacao(x,PLANO+0.009,z)@escala(1 if contraste else .57),
                                     (1,.27,.12) if contraste else (.91,.43,.25),luz=False)
                else:
                    contraste = interface.alto_contraste
                    self.gpu.desenhar(self.disco,translacao(x,PLANO+0.009,z)@escala(.17 if contraste else .115),
                                     (.20,.90,1) if contraste else (.82,.65,.28),luz=False)
            if interface.casa_sobre is not None and not visual and not fotografia:
                x,z=tabuleiro.centro(interface.casa_sobre)
                self.gpu.desenhar(self.anel,translacao(x,PLANO+0.011,z),
                                 (0.65,0.72,0.64),luz=False)
            if (interface.casa_teclado is not None and interface.apresentacao.permite_jogar
                    and not interface.revisao and interface.vista_foto is None):
                x,z = tabuleiro.centro(interface.casa_teclado)
                self.gpu.desenhar(self.cantos,translacao(x,PLANO+.024,z),
                                 (.30,.91,1),luz=False)
            if s.selecao is not None and not (fotografia or cinema):
                x,z=tabuleiro.centro(s.passos[-1] if s.passos else s.selecao)
                alfa=interface.editor_cor.alfa
                if alfa>0:
                    glEnable(GL_BLEND)
                    glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
                    self.gpu.desenhar(self.anel,translacao(x,PLANO+0.012,z),(0.94,0.73,0.29),luz=False,opacidade=alfa)
                    glDisable(GL_BLEND)
            lance = interface.ultimo_lance
            if lance and not s.animacao and not (fotografia or cinema):
                x,z = tabuleiro.centro(lance.origem)
                self.gpu.desenhar(self.cantos,translacao(x,PLANO+0.007,z),(0.63,0.49,0.28),luz=False)
                x,z = tabuleiro.centro(lance.destino)
                self.gpu.desenhar(self.cantos,translacao(x,PLANO+0.008,z),(0.98,0.73,0.32),luz=False)
            if not (fotografia or cinema) and interface.em_xeque:
                posicao = interface.posicao_exibida
                rei=posicao.tabuleiro.index("R" if posicao.turno==1 else "r")
                x,z=tabuleiro.centro(rei)
                self.gpu.desenhar(self.anel,translacao(x,PLANO+0.015,z),(0.92,0.30,0.16),luz=False)
            apresentacao=interface.apresentacao
            foco = apresentacao.casa_resultado if apresentacao.lado_resultado==s.lado else None
            if not fotografia and s.partida.resultado and not interface.revisao and foco is not None:
                x,z=tabuleiro.centro(foco)
                tamanho=1+0.08*math.sin(tempo*3) if perfil.levitacao else 1
                self.gpu.desenhar(self.anel,translacao(x,PLANO+0.022,z)@escala(tamanho),
                                 (0.96,0.66,0.24),luz=False)
        if not virada:
            if tour and tour.indice in (2,3,4,5,6,7,8):
                instancias = [("P",0,0,0,1.5,0)] if tour.indice==7 else []
            instancias = tuple(instancias)
            if efeito or tema!="lanternas":
                olho = -vista[:3,:3].T@vista[:3,3]
                distancia_mesa = np.linalg.norm(olho-(0,PLANO,0))
                amostras = perfil.amostras_sombra if distancia_mesa<=metros(perfil.alcance_sombra_m) else 0
                mapa_sombra = mapa
                if tema == "dia" and efeito and amostras:
                    # A direção solar muda devagar. Reutiliza a projeção entre atualizações.
                    mapa_sombra = ciclo(MAPAS[tema], 2 * int(tempo / 2))[0]
                self.sombras.desenhar(instancias,bool(lado),mapa_sombra,amostras,chuva_real)
        if not tour or tour.indice!=7:
            self.desenhar_posicao(instancias,bool(lado),s.animacao is not None)
        if tour:
            self.figuras_tour.desenhar(self,tour,interface)

        if cinema:
            self.efeitos_cinema.desenhar(cinema,baixa)
        self.particulas.desenhar(projecao,vista,tempo,noite=mapa.noite,
                                  baixa=baixa,chuva=chuva_real, fontes=False)
        if processamento:
            foco = camera.distancia if camera.livre is None else metros(6)
            self.pos.compor(perfil.brilho,perfil.profundidade_campo,foco,limite)
            self.gpu.textura_ativa = None
        if somente_cena or fotografia:
            return
        if cinema and cinema.transicao > 0:
            glDisable(GL_DEPTH_TEST)
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
            self.gpu.iniciar(np.eye(4),np.eye(4))
            self.gpu.desenhar(self.quad,translacao(-1,-1,0)@escala(2,2,1),cor=(.02,.025,.04),
                             luz=False,opacidade=cinema.transicao)
            glDisable(GL_BLEND)
            glEnable(GL_DEPTH_TEST)
        if interface.apresentacao.modal or interface.apresentacao.modo == "abertura" or interface.sobreposicao:
            self.desenhar_tela(largura,altura,janela_x,janela_y,interface)
            return
        self.desenhar_informacoes(largura,altura,janela_x,janela_y,interface)
        if interface.apresentacao.modo in ("introducao","resultado"):
            return
        interface.painel.gerar(interface, janela_y, altura/janela_y)
        imagem = interface.painel.imagem
        if imagem is not self.imagem_painel:
            self.gpu.atualizar_textura(self.painel,imagem)
            self.imagem_painel = imagem
        esquerda, painel = interface.painel.limites(janela_x)
        glViewport(round(esquerda*largura/janela_x),0,round(painel*largura/janela_x),altura)
        glDisable(GL_DEPTH_TEST)
        self.gpu.iniciar(np.eye(4),np.eye(4))
        self.gpu.desenhar(self.quad,translacao(-1,-1,0)@escala(2,2,1),textura=self.painel,luz=False)
        glEnable(GL_DEPTH_TEST)

    def desenhar_tela(self,largura,altura,janela_x,janela_y,interface):
        interface.telas.gerar(interface)
        imagem = interface.telas.imagem
        if imagem is not self.imagem_tela:
            self.gpu.atualizar_textura(self.tela,imagem)
            self.imagem_tela = imagem
        x,y,w,h=interface.telas.retangulo(janela_x,janela_y)
        glViewport(round(x*largura/janela_x),round((janela_y-y-h)*altura/janela_y),
                   round(w*largura/janela_x),round(h*altura/janela_y))
        glDisable(GL_DEPTH_TEST)
        self.gpu.iniciar(np.eye(4),np.eye(4))
        self.gpu.desenhar(self.quad,translacao(-1,-1,0)@escala(2,2,1),textura=self.tela,luz=False)
        glEnable(GL_DEPTH_TEST)

    def desenhar_informacoes(self,largura,altura,janela_x,janela_y,interface):
        info=interface.informacoes
        imagem=info.gerar(interface,janela_x)
        if imagem is not None:
            self.gpu.atualizar_textura(self.faixa,imagem)
        x,y,comprimento,altura_faixa=info.retangulo(janela_x)
        fator_x,fator_y=largura/janela_x,altura/janela_y
        glDisable(GL_DEPTH_TEST)
        self.gpu.iniciar(np.eye(4),np.eye(4))
        glViewport(round(x*fator_x),round((janela_y-y-altura_faixa)*fator_y),
                   round(comprimento*fator_x),round(altura_faixa*fator_y))
        modelo=translacao(-1,-1,0)@escala(2,2,1)
        self.gpu.desenhar(self.quad,modelo,textura=self.faixa,luz=False)
        if info.tempo_aviso>0 and not interface.revisao:
            if self.aviso_chave!=info.aviso:
                self.aviso_chave=info.aviso
                self.gpu.atualizar_textura(self.aviso_turno,info.imagem_aviso())
            topo=100+info.deslocamento_aviso
            glViewport(round(x*fator_x),round((janela_y-topo-38)*fator_y),
                       round(min(comprimento,440)*fator_x),round(38*fator_y))
            abertura=info.abertura_aviso
            modelo_aviso=translacao(-1,1-2*abertura,0)@escala(2,2*abertura,1)
            self.gpu.desenhar(self.quad,modelo_aviso,textura=self.aviso_turno,luz=False)
        glEnable(GL_DEPTH_TEST)

    def liberar(self):
        if self.praca is not None:
            self.praca.liberar()
        if self.floresta is not None:
            self.floresta.liberar()
        for ambiente in self.ambientes_quatro.values():
            ambiente.liberar()
        for ambiente in self.aridos.values():
            ambiente.liberar()
        self.pos.liberar()
        self.particulas.liberar()
        self.gpu.liberar()

    def preparar_previas(self, interface):
        import glfw

        largura, altura = glfw.get_framebuffer_size(interface.janela)
        largura, altura = min(624, largura), min(288, altura)
        if not largura or not altura:
            return
        camera = interface.camera
        mapa_original = interface.mapa
        vista_original = camera.guardar()
        inclinacao_original, distancia_original = camera.inclinacao, camera.distancia
        previas = {}
        try:
            camera.angulo = math.pi + 0.45
            camera.inclinacao, camera.distancia = 0.57, 25
            for mapa in MAPAS:
                interface.mapa = mapa
                if mapa != "dia":
                    camera.recuperar(MAPAS[mapa].vista)
                    camera.inclinacao = camera.alvo_inclinacao
                    camera.distancia = camera.alvo_distancia
                self.desenhar(largura,altura,interface,2.8,somente_cena=True)
                pixels = glReadPixels(0,0,largura,altura,GL_RGBA,GL_UNSIGNED_BYTE)
                previas[mapa] = Image.frombytes("RGBA",(largura,altura),pixels).transpose(
                    Image.Transpose.FLIP_TOP_BOTTOM)
        finally:
            interface.mapa = mapa_original
            camera.recuperar(vista_original)
            camera.inclinacao, camera.distancia = inclinacao_original, distancia_original
        interface.telas.definir_previas(previas)
        self.preparar_previas_pecas(interface)
        self.preparar_previas_tabuleiros(interface)

    def preparar_previas_pecas(self,interface):
        largura, altura = 390, 100
        glViewport(0,0,largura,altura)
        # A câmera de catálogo não altera a câmera do jogador.
        from .camera import Camera
        cam = Camera()
        cam.angulo = math.pi
        cam.inclinacao = .28
        cam.distancia = 3.7
        cam.foco = np.array((0.,.50,0.))
        projecao,vista = cam.matrizes(largura/altura,PLANO)
        anterior = self.colecao
        tom_anterior = self.tom_pecas
        self.tom_pecas = (1.,1.,1.)
        perfil = perfil_qualidade(self.qualidade)
        try:
            for colecao in COLECOES:
                self.colecao = colecao
                if (self.qualidade,colecao) not in self.modelos:
                    self.preparar_colecao(self.qualidade,colecao,perfil.segmentos_pecas)
                glViewport(0,0,largura,altura)
                glClearColor(.072,.123,.108,1.)
                glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
                self.gpu.iniciar(projecao,vista,mundo=True)
                self.gpu.configurar_mapa(MAPAS["dia"],perfil,altura)
                for peca,x,damas in (("R",1.8,False),("c",.66,False),("D",-.66,True),("p",-1.8,True)):
                    self.desenhar_peca(peca,x,0,0,damas=damas)
                pixels = glReadPixels(0,0,largura,altura,GL_RGBA,GL_UNSIGNED_BYTE)
                mini = Image.frombytes("RGBA",(largura,altura),pixels).transpose(
                    Image.Transpose.FLIP_TOP_BOTTOM).convert("RGB")
                interface.telas.previas_pecas[colecao] = mini.resize((196,50),Image.Resampling.LANCZOS)
                glViewport(0,0,260,260)
                glClearColor(0,0,0,0)
                glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
                cam.foco[1]=.72
                cam.distancia=2.55
                self.gpu.iniciar(*cam.matrizes(1,PLANO),mundo=True)
                self.desenhar_peca("R",0,0,0)
                pixels=glReadPixels(0,0,260,260,GL_RGBA,GL_UNSIGNED_BYTE)
                interface.telas.retratos[colecao]=Image.frombytes("RGBA",(260,260),pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        finally:
            self.colecao = anterior
            self.tom_pecas = tom_anterior
            glClearColor(0,0,0,1)
        interface.telas.chave = None

    def preparar_previas_tabuleiros(self,interface):
        from .camera import Camera
        largura,altura = 180,144
        camera = Camera()
        camera.inclinacao,camera.distancia = .81,17.
        p,v = camera.matrizes(largura/altura,PLANO)
        glViewport(0,0,largura,altura)
        glClearColor(.072,.123,.108,1.)
        self.gpu.iniciar(p,v,mundo=True)
        try:
            for acabamento in tabuleiro.ACABAMENTOS:
                for lado in (0,1):
                    chave = lado,False,acabamento
                    if chave not in self.faces:
                        self.faces[chave] = self.gpu.textura(tabuleiro.textura_face(*chave))
                    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
                    self.gpu.desenhar(self.face,translacao(0,CENTRO_TABULEIRO,0),
                                     textura=self.faces[chave],luz=False)
                    pixels = glReadPixels(0,0,largura,altura,GL_RGB,GL_UNSIGNED_BYTE)
                    mini = Image.frombytes("RGB",(largura,altura),pixels).transpose(
                        Image.Transpose.FLIP_TOP_BOTTOM)
                    interface.telas.previas_tabuleiros[acabamento,lado] = mini.resize(
                        (37,26),Image.Resampling.LANCZOS)
        finally:
            glClearColor(0,0,0,1)


def glfw_window_size(janela):
    import glfw
    return glfw.get_window_size(janela)
