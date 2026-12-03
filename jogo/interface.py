"""Eventos de mouse/teclado e comandos do painel."""
import math
import json

import glfw

from jogo.configuracao import PLANO, NOMES_PECAS, proxima_qualidade
from jogo.tour import Tour
from jogo.cores_pecas import EditorCor
from jogo.cinematica import Cinema, ajustar_camera
from jogo.audio_cinema import AudioCinema
from jogo.desafios import DESAFIOS, Tentativa, catalogo
from jogo import salvamento
from jogo.apresentacao import Apresentacao
from graficos.painel import Painel
from graficos import tabuleiro
from graficos.informacoes import Informacoes
from graficos.telas import Telas
from graficos.mapas import MAPAS, MAPAS_COM_DEMO, MAPAS_POR_PAGINA
from graficos.colecoes import COLECOES
from jogo.interacao import ArrastePeca
from jogo.revisao import Revisao, descrever
from jogo.sessao import Sessao
from jogo.turno_maquina import TurnoMaquina
from xadrez import regras


class Interface:
    def __init__(self,janela,camera,apresentar=False,arquivo_salvo=None):
        self.janela=janela
        self.camera=camera
        self.sessao=Sessao()
        self.painel=Painel()
        self.informacoes=Informacoes()
        self.arraste=None
        self.promocao_visual=None
        self.confirmacao=None
        self.ajuda=False
        self.giro_automatico=True
        self.qualidade="normal"
        self.mapa="dia"
        self.colecao = "madeira"
        self.acabamento = "classico"
        self.editor_cor = EditorCor()
        self.controle_roda=None
        self.editando_cor = False
        self.galeria = False
        self.mapa_galeria = "dia"
        self.pagina_galeria = 0
        self.vista_demo = None
        self.comparacao = False
        self.chuva = False
        self.alto_contraste = False
        self.casa_teclado = None
        self.vista_foto = None
        self.foto_via_f9 = False
        self.foto_pendente = False
        self.modo_oponente = "dupla"
        self.dificuldade = "casual"
        self.turno_maquina = TurnoMaquina()
        self.revisao = None
        self.vista_revisao = None
        self.metricas=""
        self.cursor=glfw.get_cursor_pos(janela)
        self.inicio_arraste=None
        self.vistas=[camera.guardar(),camera.guardar()]
        self.apresentacao=Apresentacao(camera,apresentar)
        self.intro_nesta_execucao=False
        self.cinema = None
        self.tour = None
        self.ajustes_cinema = False
        self.arquivo_cinema = arquivo_salvo.with_name("cinema.json") if arquivo_salvo else None
        self.audio_cinema = AudioCinema(arquivo_salvo.parent/"audio" if arquivo_salvo else None)
        self.preferencias_cinema = {"intro_automatica":True,"intro_vista":False,
                                   "som_cinema":True}
        if self.arquivo_cinema:
            try:
                dados = json.loads(self.arquivo_cinema.read_text(encoding="utf-8"))
                for nome in self.preferencias_cinema:
                    if isinstance(dados.get(nome),bool):
                        self.preferencias_cinema[nome] = dados[nome]
            except (OSError,ValueError,AttributeError):
                pass
        self.arquivo_cores = arquivo_salvo.with_name("cores-pecas.json") if arquivo_salvo else None
        if self.arquivo_cores:
            try:
                dados=json.loads(self.arquivo_cores.read_text(encoding="utf-8"))
                for colecao,rgb in dados.get("tons",{}).items():
                    if colecao in COLECOES and isinstance(rgb,list) and len(rgb)==3 and all(
                            isinstance(c,(int,float)) and 0<=c<=1 for c in rgb):
                        self.editor_cor.tons[colecao]=tuple(rgb)
                alfa=dados.get("alfa",1.)
                if isinstance(alfa,(int,float)) and 0<=alfa<=1:
                    self.editor_cor.alfa=alfa
            except (OSError,ValueError,AttributeError):
                pass
        self.telas=Telas()
        self.casa_sobre=None
        self._xeque_posicao=None
        self._xeque=False
        self.titulo=""
        self.arquivo_salvo = arquivo_salvo
        self.arquivo_album = arquivo_salvo.with_name("album.json") if arquivo_salvo else None
        self.album = (salvamento.carregar_album(self.arquivo_album, DESAFIOS)
                      if self.arquivo_album else set())
        self.salvo = None
        self.aviso_salvo = ""
        self.partida_iniciada = False
        self.catalogo_desafios = False
        self.catalogo_damas = False
        self.desafio = None
        self.nova_escolha = None
        if arquivo_salvo is not None:
            try:
                self.salvo = salvamento.carregar(arquivo_salvo)
            except FileNotFoundError:
                pass
            except (OSError, ValueError, TypeError, KeyError, IndexError):
                self.aviso_salvo = "Não foi possível ler a partida salva."
        glfw.set_mouse_button_callback(janela,self.mouse)
        glfw.set_cursor_pos_callback(janela,self.mover)
        glfw.set_scroll_callback(janela,self.rolar)
        glfw.set_key_callback(janela,self.tecla)
        glfw.set_window_focus_callback(janela,self.foco)

    @property
    def mapa_visual(self):
        if self.tour:
            return self.tour.mapa
        if self.cinema:
            return self.cinema.visivel
        return self.mapa_galeria if self.vista_demo is not None else self.mapa

    @property
    def sobreposicao(self):
        if self.tour:
            return "tour"
        if self.cinema:
            return "cinema"
        if self.ajustes_cinema:
            return "ajustes_cinema"
        if self.vista_demo is not None:
            return "demo"
        if self.editando_cor:
            return "cores"
        if self.galeria:
            return "galeria"
        if self.desafio and self.desafio.estado:
            return "fim_desafio"
        return ""

    @property
    def ocupada(self):
        return (self.sessao.bloqueada or self.arraste is not None
                or self.revisao is not None
                or self.vista_foto is not None
                or bool(self.sobreposicao)
                or self.apresentacao.modo in ("abertura","menu","introducao","resultado"))

    @property
    def vez_da_maquina(self):
        partida = self.sessao.partida
        if self.desafio:
            return partida.posicao.turno == -1 or bool(self.desafio.estado)
        return (self.modo_oponente == "maquina" and partida.posicao.turno == -1
                and not partida.resultado)

    @property
    def maquina_pensando(self):
        return (not self.desafio and self.vez_da_maquina and self.apresentacao.permite_jogar
                and not self.ocupada and not self.camera.restante
                and not self.confirmacao)

    @property
    def posicao_exibida(self):
        return self.revisao.posicao if self.revisao else self.sessao.partida.posicao

    @property
    def tabuleiro_exibido(self):
        return self.revisao.posicao.tabuleiro if self.revisao else self.sessao.tabuleiro_visual()

    @property
    def ultimo_lance(self):
        if self.revisao:
            return self.revisao.lance
        historico = self.sessao.partida.historico
        return historico[-1] if historico else None

    @property
    def ultimo_lance_texto(self):
        lance = self.ultimo_lance
        return descrever(lance, self.sessao.lado) if lance else ""

    @property
    def em_xeque(self):
        if self.sessao.lado:
            return False
        posicao=self.posicao_exibida
        if posicao!=self._xeque_posicao:
            self._xeque_posicao=posicao
            self._xeque=regras.em_xeque(posicao)
        return self._xeque

    @property
    def descricao_sobre(self):
        if self.casa_sobre is None:
            return ""
        peca=self.sessao.tabuleiro_visual()[self.casa_sobre]
        if peca==".":
            return ""
        nome="Pedra" if self.sessao.lado and peca.upper()=="P" else NOMES_PECAS[peca.upper()]
        return nome+" · "+("brancas" if peca.isupper() else "pretas")

    def destino_captura(self,casa):
        s=self.sessao
        if casa not in s.destinos:
            return False
        if s.lado:
            return any(l.capturadas and l.pousos[len(s.passos)]==casa for l in s.opcoes)
        posicao=s.partida.posicao
        return (posicao.tabuleiro[casa]!="." or
                (s.selecao is not None and posicao.tabuleiro[s.selecao].upper()=="P"
                 and posicao.passagem==casa))

    def atualizar(self,dt):
        if self.tour:
            self.tour.atualizar(self,dt)
            return
        if self.cinema:
            if self.cinema.atualizar(dt,self.camera):
                self.encerrar_cinema()
            return
        if self.galeria:
            return
        if self.camera.livre is not None:
            def ativo(tecla):
                return int(glfw.get_key(self.janela,tecla) == glfw.PRESS)
            self.camera.mover_livre(ativo(glfw.KEY_W)-ativo(glfw.KEY_S),
                                    ativo(glfw.KEY_D)-ativo(glfw.KEY_A),
                                    ativo(glfw.KEY_SPACE)-ativo(glfw.KEY_LEFT_SHIFT),dt,self.mapa)
        if self.vista_foto is not None:
            self.camera.atualizar(dt)
            return
        largura, altura = glfw.get_window_size(self.janela)
        if self.arraste:
            self.arraste.mover(self.cursor,self.ponto_cursor())
            if self.arraste.atualizar(dt):
                self.arraste=None
        else:
            self.painel.atualizar(dt, self.cursor, largura, altura,
                                  bool(self.sessao.promocao or self.confirmacao or self.ajuda))
        virando=self.sessao.virada is not None
        if (self.sessao.atualizar(dt) and not self.desafio
                and self.giro_automatico and self.modo_oponente=="dupla"
                and not self.sessao.partida.resultado):
            self.camera.girar_turno()
        if virando and not self.sessao.virada:
            self.camera.recuperar(self.vistas[self.sessao.lado])
        abertura=self.sessao.virada.abertura if self.sessao.virada else 0
        self.camera.abertura+=(abertura-self.camera.abertura)*(1-math.exp(-10*dt))
        self.camera.atualizar(dt)
        modo_anterior=self.apresentacao.modo
        self.apresentacao.atualizar(dt,self)
        if modo_anterior=="introducao" and self.apresentacao.modo=="jogo":
            self.vistas[self.sessao.lado]=self.camera.guardar()
        self.casa_sobre=None
        if (self.apresentacao.permite_jogar and not self.ocupada
                and not self.vez_da_maquina and not self.sobre_interface()):
            ponto=self.ponto_cursor()
            if ponto is not None:
                self.casa_sobre=tabuleiro.casa_em(ponto[0],ponto[2])
        if self.desafio:
            self.desafio.atualizar(self.sessao)
            if self.desafio.estado == "Desafio resolvido":
                codigo = next(c for c,d in DESAFIOS.items() if d is self.desafio.desafio)
                if codigo not in self.album:
                    self.album.add(codigo)
                    if self.arquivo_album:
                        try:
                            salvamento.gravar(self.arquivo_album, sorted(self.album))
                        except OSError:
                            self.sessao.aviso = "Não foi possível gravar o selo do desafio."
        elif not self.sessao.lado and not self.ocupada and self.apresentacao.permite_jogar:
            self.sessao.partida.verificar_posicao_morta()
        lance = self.turno_maquina.atualizar(self.sessao.partida, self.sessao.lado,
                                             self.dificuldade, self.maquina_pensando)
        if lance is not None:
            self.sessao.aviso = ""
            self.sessao.executar(lance)
        if self.apresentacao.modo!="menu":
            self.informacoes.atualizar(dt, self)
        jogo="Damas" if self.sessao.lado else "Xadrez"
        titulo="Praça dos Dois Jogos · "+jogo
        if titulo!=self.titulo:
            glfw.set_window_title(self.janela,titulo)
            self.titulo=titulo

    def virar(self,manual=False):
        if (self.desafio or self.camera.restante or self.confirmacao or self.arraste or self.revisao
                or not self.apresentacao.permite_jogar):
            return False
        self.vistas[self.sessao.lado]=self.camera.guardar()
        if self.sessao.virar(manual):
            self.turno_maquina.cancelar()
            return True
        return False

    def usar_roda(self,x,y,controle=None):
        from graficos.roda_cor import selecionar
        tour=self.tour is not None and self.tour.indice==6
        if not (tour or self.editando_cor):
            return None
        self.telas.gerar(self)
        a,b,w,h=self.telas.retangulo(*glfw.get_window_size(self.janela))
        if min(w,h)<=0:
            return None
        px=(x-a)*self.telas.imagem.width/w
        py=(y-b)*self.telas.imagem.height/h
        return selecionar(self.editor_cor,self.colecao,tour,px,py,controle)

    def mover(self,janela,x,y):
        if self.controle_roda:
            self.usar_roda(x,y,self.controle_roda)
        if self.tour and self.tour.arraste:
            self.tour.arraste.mover((x,y),self.ponto_cursor((x,y)))
        if self.sobreposicao or self.apresentacao.modo not in ("jogo","contemplacao"):
            self.cursor=x,y
            return
        if self.arraste:
            self.arraste.mover((x,y),self.ponto_cursor((x,y)))
        elif self.inicio_arraste is not None and self.sessao.virada:
            self.sessao.virada.arrastar(y-self.inicio_arraste)
        elif not self.sessao.virada and glfw.get_mouse_button(janela,glfw.MOUSE_BUTTON_RIGHT)==glfw.PRESS:
            dx,dy = x-self.cursor[0],y-self.cursor[1]
            if self.camera.olhar is not None:
                self.camera.mover_olhar(dx,dy)
            else:
                em_jogo = self.apresentacao.permite_jogar and self.vista_foto is None
                self.camera.orbitar(dx,dy,-1.45 if em_jogo else .18)
        self.cursor=x,y

    def rolar(self,janela,x,y):
        if self.sobreposicao:
            return
        largura, altura = glfw.get_window_size(janela)
        if (self.vista_foto is None and self.apresentacao.permite_jogar
                and not self.arraste and self.painel.clicar(*self.cursor, largura, altura)):
            if self.revisao and self.cursor[1]+self.painel.deslocamento >= 515:
                self.painel.rolar_caderno(y, self.revisao.total)
            else:
                self.painel.rolar(y, altura)
            return
        if (not self.sessao.virada and not self.arraste
                and self.apresentacao.modo in ("jogo","contemplacao")):
            if self.camera.livre is not None:
                self.camera.mover_livre(max(-1.,min(1.,y)),0,0,.12,self.mapa)
            else:
                self.camera.zoom(y)

    def ponto_cursor(self, cursor=None):
        largura, altura=glfw.get_window_size(self.janela)
        fb_x, fb_y=glfw.get_framebuffer_size(self.janela)
        if self.tour:
            largura=round(largura*.66)
            fb_x=round(fb_x*.66)
        x,y=self.cursor if cursor is None else cursor
        if min(largura,altura,fb_x,fb_y)<=0:
            return None
        if not (0<=x<largura and 0<=y<altura):
            return None
        return self.camera.ponto_no_plano(x,y,largura,altura,fb_x/fb_y,PLANO)

    def sobre_interface(self):
        largura,altura=glfw.get_window_size(self.janela)
        x,y=self.cursor
        if not self.apresentacao.permite_jogar:
            return True
        return (self.informacoes.contem(x,y,largura) or
                self.painel.clicar(x,y,largura,altura) is not None)

    def soltar_peca(self):
        arraste=self.arraste
        if arraste.retornando:
            return
        self.arraste=None
        if not arraste.ativo:
            return
        ponto=self.ponto_cursor()
        arraste.mover(self.cursor,ponto)
        casa=tabuleiro.casa_em(arraste.x,arraste.z)
        if (ponto is not None and not self.sobre_interface()
                and casa in self.sessao.destinos and not self.sessao.partida.resultado):
            reivindicando=self.sessao.reivindicacao
            self.sessao.selecionar(casa)
            if reivindicando:
                if not self.sessao.partida.resultado:
                    self.arraste=arraste
                    arraste.devolver()
                return
            if self.sessao.animacao:
                self.sessao.animacao.inicio_visual=arraste.posicao
                return
            if self.sessao.promocao:
                arraste.x,arraste.z=tabuleiro.centro(casa)
                self.promocao_visual=arraste
                return
            if self.sessao.partida.resultado:
                return
        self.arraste=arraste
        arraste.devolver()
        self.sessao.aviso="Destino inválido. Escolha uma casa marcada."

    def foco(self,janela,focada):
        if not focada:
            self.controle_roda=None
        if self.tour and not focada:
            self.tour.arraste=self.arraste=None
            return
        if not focada and self.arraste:
            if self.arraste.visivel:
                self.arraste.devolver()
            else:
                self.arraste=None

    def mouse(self,janela,botao,acao,mods):
        if botao==glfw.MOUSE_BUTTON_LEFT:
            if acao==glfw.RELEASE and self.controle_roda:
                self.controle_roda=None
                return
            if acao==glfw.PRESS:
                self.controle_roda=self.usar_roda(*glfw.get_cursor_pos(janela))
                if self.controle_roda:
                    return
        if self.tour:
            if botao==glfw.MOUSE_BUTTON_LEFT:
                self.cursor=glfw.get_cursor_pos(janela)
                self.telas.gerar(self)
                codigo=self.telas.clicar(*self.cursor,*glfw.get_window_size(janela))
                if codigo and acao==glfw.PRESS:
                    self.tour.acao(self,codigo)
                else:
                    self.tour.mouse(self,acao==glfw.PRESS,self.ponto_cursor())
            return
        if self.vista_foto is not None or self.apresentacao.modo == "abertura":
            return
        if botao!=glfw.MOUSE_BUTTON_LEFT:
            return
        self.casa_teclado = None
        if acao==glfw.RELEASE and self.arraste:
            self.soltar_peca()
            return
        if acao==glfw.RELEASE and self.inicio_arraste is not None:
            if self.sessao.virada:
                self.sessao.virada.soltar()
            self.inicio_arraste=None
            return
        if acao!=glfw.PRESS:
            return
        largura,altura=glfw.get_window_size(janela)
        if not altura:
            return
        x,y=self.cursor
        if self.apresentacao.modal or self.sobreposicao:
            self.telas.gerar(self)
            codigo=self.telas.clicar(x,y,largura,altura)
            if codigo:
                self.comando_tela(codigo)
            return
        if self.apresentacao.modo in ("introducao","resultado"):
            return
        _, fb_altura = glfw.get_framebuffer_size(janela)
        self.painel.gerar(self, altura, max(1, fb_altura)/altura)
        comando=self.painel.clicar(x,y,largura,altura)
        if comando:
            self.comando(comando)
            return
        if self.informacoes.contem(x,y,largura):
            return
        if not self.apresentacao.permite_jogar:
            return
        if self.ocupada or self.camera.restante or self.confirmacao or self.sessao.promocao:
            return
        ponto=self.ponto_cursor()
        if ponto is None:
            return
        # A margem é maior que a alça para tornar o gesto confortável.
        if 4.50<=ponto[0]<=5.45 and abs(abs(ponto[2])-3)<1.0:
            if self.virar(True):
                self.inicio_arraste=y
            return
        casa=tabuleiro.casa_em(ponto[0],ponto[2])
        if casa is not None and not self.vez_da_maquina:
            self.sessao.selecionar(casa)
            atual=self.sessao.passos[-1] if self.sessao.passos else self.sessao.selecao
            if (not self.sessao.bloqueada and casa==atual and not self.sessao.promocao
                    and not self.sessao.partida.resultado):
                peca=self.sessao.tabuleiro_visual()[casa]
                self.arraste=ArrastePeca(casa,peca,(x,y),ponto)

    def comando(self,codigo):
        s=self.sessao
        if self.sobreposicao:
            self.comando_tela(codigo)
            return
        if codigo=="galeria" and not (self.ocupada or self.confirmacao or s.passos
                                      or s.promocao or self.camera.restante):
            self.abrir_galeria()
            return
        if codigo == "fixar_painel":
            self.painel.fixado = not self.painel.fixado
            self.painel.ausencia = 0
            return
        if codigo in ("aba_partida", "aba_praca"):
            self.painel.aba = codigo.removeprefix("aba_")
            return
        if self.revisao:
            if codigo == "revisar":
                self.alternar_revisao()
            elif codigo == "lance_anterior":
                self.revisao.ir(self.revisao.indice - 1)
            elif codigo == "lance_seguinte":
                self.revisao.ir(self.revisao.indice + 1)
            elif codigo.startswith("registro:"):
                self.revisao.ir(int(codigo.split(":")[1]))
            return
        if self.apresentacao.modo=="menu":
            self.comando_tela(codigo)
            return
        if codigo == "menu" and not s.virada:
            self.voltar_menu()
            return
        if self.apresentacao.modo=="resultado":
            acao={"novo":"revanche","virar":"outro_jogo","contemplar":"observar",
                  "revisar":"revisar"}.get(codigo)
            if acao and self.apresentacao.modal:
                self.comando_tela(acao)
            return
        if self.apresentacao.modo=="contemplacao" and codigo not in (
                "contemplar","camera","qualidade","ajuda","chuva"):
            return
        if self.arraste:
            return
        if codigo=="ajuda":
            self.ajuda=not self.ajuda
            return
        if self.confirmacao or s.bloqueada or self.camera.restante:
            return
        if s.promocao:
            for lance in s.promocao:
                if lance.promocao==codigo:
                    s.executar(lance)
                    if self.promocao_visual and s.animacao:
                        s.animacao.inicio_visual=self.promocao_visual.posicao
                    self.promocao_visual=None
                    return
            return
        if self.desafio:
            if codigo == "dica_desafio":
                self.desafio.dica_visivel = not self.desafio.dica_visivel
                return
            if codigo == "repetir_desafio":
                self.iniciar_desafio(self.desafio.desafio)
                return
            if codigo == "sair_desafio":
                self.voltar_menu()
                return
            if codigo != "camera":
                return
        if codigo=="camera":
            turno = 1 if self.modo_oponente == "maquina" else s.partida.posicao.turno
            self.camera.restaurar(turno)
        elif codigo=="giro":
            if self.modo_oponente == "dupla":
                self.giro_automatico=not self.giro_automatico
        elif codigo=="qualidade":
            self.qualidade=proxima_qualidade(self.qualidade)
        elif codigo=="chuva":
            self.chuva = not self.chuva
        elif codigo=="contraste":
            self.alto_contraste = not self.alto_contraste
        elif codigo=="revisar":
            self.alternar_revisao()
        elif codigo=="contemplar" and not s.passos:
            self.apresentacao.contemplar(self)
        elif not s.passos:
            if codigo=="virar":
                self.virar()
            elif codigo=="novo":
                self.confirmacao="Nova partida"
                self.turno_maquina.cancelar()
            elif not s.partida.resultado:
                if codigo=="abandono":
                    if not self.vez_da_maquina:
                        self.confirmacao="Abandonar partida"
                elif codigo=="empate" and not self.vez_da_maquina:
                    if self.modo_oponente == "maquina":
                        s.aviso = "Empates contra a máquina seguem as regras da partida."
                        return
                    aceitou=s.partida.oferecer_ou_aceitar()
                    if aceitou is False:
                        s.aviso="Nas damas, a oferta exige 20 lances de cada lado e alternância entre ofertas."
                elif codigo=="reivindicar" and not s.lado and not self.vez_da_maquina:
                    s.reivindicacao=not s.partida.reivindicar()

    def alternar_revisao(self):
        if self.revisao:
            self.revisao = None
            self.camera.recuperar(self.vista_revisao)
            return
        s = self.sessao
        if not s.partida.historico or s.bloqueada or s.passos or s.promocao:
            return
        s.limpar()
        self.turno_maquina.cancelar()
        self.revisao = Revisao(s.partida, s.lado)
        self.painel.caderno_inicio = max(0, self.revisao.indice-5)
        self.informacoes.tempo_aviso = 0
        self.vista_revisao = self.camera.guardar()
        self.camera.restaurar()

    def salvar_partidas(self):
        if self.tour or self.arquivo_salvo is None or not self.partida_iniciada or self.desafio:
            return True
        try:
            dados = salvamento.registrar(self)
            salvamento.gravar(self.arquivo_salvo, dados)
            self.salvo = salvamento.carregar(self.arquivo_salvo)
            self.aviso_salvo = ""
        except (OSError, ValueError, TypeError, KeyError):
            self.aviso_salvo = "Não foi possível gravar a partida."
            return False
        return True

    def voltar_menu(self):
        if not self.salvar_partidas():
            self.sessao.aviso = self.aviso_salvo
            return
        self.catalogo_desafios = self.desafio is not None
        self.desafio = None
        self.partida_iniciada = False
        self.nova_escolha = None
        self.turno_maquina.cancelar()
        self.sessao = Sessao()
        self.casa_teclado = None
        self.painel.deslocamento = 0
        self.arraste = self.promocao_visual = self.confirmacao = self.revisao = None
        self.inicio_arraste = None
        self.ajuda = False
        self.apresentacao = Apresentacao(self.camera, True)

    def iniciar_desafio(self, desafio):
        self.desafio = Tentativa(desafio)
        self.sessao = Sessao()
        lado = int(bool(desafio.capturas))
        self.catalogo_damas = bool(lado)
        self.sessao.partidas[lado] = desafio.partida()
        self.apresentacao.iniciar(self, lado)
        self.apresentacao.tempo = self.apresentacao.duracao
        self.apresentacao.atualizar(0, self)

    def comando_tela(self,codigo):
        if self.sobreposicao:
            self.comando_sobreposicao(codigo)
            return
        if self.apresentacao.modo=="menu":
            if codigo=="apresentar_trabalho":
                self.tour=Tour(self)
                return
            if codigo=="rever_intro":
                self.abrir_intro()
                return
            if codigo=="ajustes_cinema":
                self.ajustes_cinema = True
                return
            if codigo == "galeria":
                self.abrir_galeria()
                return
            if codigo == "catalogo":
                self.catalogo_desafios = True
                self.nova_escolha = None
                return
            if self.catalogo_desafios:
                if codigo == "voltar_inicio":
                    self.catalogo_desafios = False
                elif codigo in ("catalogo_xadrez", "catalogo_damas"):
                    self.catalogo_damas = codigo == "catalogo_damas"
                elif codigo in DESAFIOS:
                    self.iniciar_desafio(DESAFIOS[codigo])
                return
            if codigo == "continuar" and self.salvo:
                self.sessao, preferencias = self.salvo
                self.salvo = None
                for nome, valor in preferencias.items():
                    setattr(self, nome, valor)
                selecao, passos, opcoes = self.sessao.selecao, self.sessao.passos, self.sessao.opcoes
                self.apresentacao.iniciar(self, self.sessao.lado)
                self.sessao.selecao, self.sessao.passos, self.sessao.opcoes = selecao, passos, opcoes
                self.partida_iniciada = True
                self.nova_escolha = None
                return
            if codigo=="qualidade":
                self.qualidade=proxima_qualidade(self.qualidade)
            elif codigo=="chuva":
                self.chuva = not self.chuva
            elif codigo=="oponente":
                self.modo_oponente = "maquina" if self.modo_oponente == "dupla" else "dupla"
            elif codigo=="dificuldade":
                self.dificuldade = "estrategica" if self.dificuldade == "casual" else "casual"
            elif codigo in ("iniciar_xadrez","iniciar_damas"):
                if self.salvo and self.nova_escolha != codigo:
                    self.nova_escolha = codigo
                    return
                self.nova_escolha = None
                self.partida_iniciada = True
                self.apresentacao.iniciar(self,int(codigo=="iniciar_damas"))
        elif self.apresentacao.modo=="resultado":
            if codigo=="revanche":
                self.sessao.reiniciar()
                self.apresentacao.iniciar(self,self.sessao.lado)
            elif codigo=="outro_jogo":
                self.apresentacao.dispensar_resultado()
                self.virar()
            elif codigo=="observar":
                self.apresentacao.dispensar_resultado()
            elif codigo=="revisar":
                self.apresentacao.dispensar_resultado()
                self.alternar_revisao()

    def abrir_galeria(self):
        self.galeria = True
        self.mapa_galeria = self.mapa
        self.pagina_galeria = tuple(MAPAS).index(self.mapa)//MAPAS_POR_PAGINA

    def comando_sobreposicao(self, codigo):
        if self.tour:
            self.tour.acao(self,codigo)
            return
        if self.cinema:
            if codigo=="pular_cinema":
                self.encerrar_cinema()
            return
        if self.ajustes_cinema:
            if codigo=="fechar_ajustes":
                self.ajustes_cinema = False
            elif codigo in self.preferencias_cinema and codigo!="intro_vista":
                self.preferencias_cinema[codigo] = not self.preferencias_cinema[codigo]
                self.gravar_preferencias_cinema()
            return
        if self.vista_demo is not None:
            if codigo == "comparar":
                self.comparacao = not self.comparacao
            elif codigo == "fechar_demo":
                vista, inclinacao, distancia = self.vista_demo
                self.camera.recuperar(vista)
                self.camera.inclinacao, self.camera.distancia = inclinacao, distancia
                self.vista_demo = None
                self.comparacao = False
            return
        if self.editando_cor:
            if codigo=="voltar_cores":
                if self.arquivo_cores:
                    try:
                        salvamento.gravar(self.arquivo_cores,{"tons":self.editor_cor.tons,"alfa":self.editor_cor.alfa})
                    except OSError:
                        self.aviso_salvo="Falha ao salvar as cores."
                self.editando_cor=False
            elif codigo in ("RGB","CMYK","HSV"):
                self.editor_cor.abrir(self.colecao,codigo)
            elif codigo=="cor_original":
                self.editor_cor.tons.pop(self.colecao,None)
                self.editor_cor.alfa=1.
                self.editor_cor.abrir(self.colecao,self.editor_cor.modo)
            elif codigo.startswith("canal:"):
                _,canal,delta=codigo.split(":")
                self.editor_cor.ajustar(self.colecao,canal,int(delta)*.05)
            return
        if self.galeria:
            if codigo=="editar_cor":
                self.editor_cor.abrir(self.colecao,"RGB")
                self.editando_cor=True
            elif codigo == "pagina_galeria":
                paginas = (len(MAPAS)+MAPAS_POR_PAGINA-1)//MAPAS_POR_PAGINA
                self.pagina_galeria = (self.pagina_galeria+1)%paginas
            elif codigo.startswith("galeria:"):
                mapa = codigo.split(":",1)[1]
                if mapa in MAPAS:
                    self.mapa_galeria = mapa
            elif codigo == "aplicar_mapa":
                self.mapa = self.mapa_galeria
                if self.salvo and self.apresentacao.modo == "menu":
                    self.salvo[1]["mapa"] = self.mapa
                self.galeria = False
            elif codigo == "fechar_galeria":
                self.galeria = False
            elif codigo.startswith("colecao:"):
                colecao = codigo.split(":",1)[1]
                if colecao in COLECOES:
                    self.colecao = colecao
                    if self.salvo and self.apresentacao.modo == "menu":
                        self.salvo[1]["colecao"] = colecao
            elif codigo=="acabamento":
                chaves = tuple(tabuleiro.ACABAMENTOS)
                self.acabamento = chaves[(chaves.index(self.acabamento)+1)%len(chaves)]
                if self.salvo and self.apresentacao.modo == "menu":
                    self.salvo[1]["acabamento"] = self.acabamento
            elif codigo == "ver_efeito" and self.mapa_galeria in MAPAS_COM_DEMO:
                c = self.camera
                self.vista_demo = (c.guardar(), c.inclinacao, c.distancia)
                c.recuperar(MAPAS[self.mapa_galeria].vista)
                c.inclinacao, c.distancia = c.alvo_inclinacao, c.alvo_distancia
            return
        if not self.desafio or not self.desafio.estado:
            return
        if codigo == "repetir_desafio":
            self.iniciar_desafio(self.desafio.desafio)
        elif codigo == "sair_desafio":
            self.voltar_menu()
        elif codigo == "dica_desafio":
            self.desafio.dica_visivel = not self.desafio.dica_visivel
        elif codigo == "proximo_desafio" and self.desafio.estado == "Desafio resolvido":
            itens = catalogo(self.catalogo_damas)
            atual = next(i for i,k in enumerate(itens) if DESAFIOS[k] is self.desafio.desafio)
            if atual+1 < len(itens):
                self.iniciar_desafio(DESAFIOS[itens[atual+1]])
            else:
                self.voltar_menu()

    def gravar_preferencias_cinema(self):
        if self.arquivo_cinema:
            try:
                salvamento.gravar(self.arquivo_cinema,self.preferencias_cinema)
            except OSError:
                self.aviso_salvo = "Não foi possível salvar as preferências da abertura."

    def iniciar_cinema(self, cinema):
        self.cinema = cinema
        self.turno_maquina.cancelar()
        self.casa_sobre = None
        self.cinema.atualizar(0,self.camera)
        if self.preferencias_cinema["som_cinema"]:
            self.audio_cinema.tocar(cinema)

    def abrir_intro(self, automatica=False):
        preferencias = self.preferencias_cinema
        if automatica and (self.intro_nesta_execucao or not preferencias["intro_automatica"]):
            return
        self.intro_nesta_execucao=True
        preferencias["intro_vista"] = True
        self.gravar_preferencias_cinema()
        self.iniciar_cinema(Cinema(self.camera))

    def encerrar_cinema(self):
        cinema = self.cinema
        if not cinema:
            return
        self.audio_cinema.parar()
        ajustar_camera(self.camera,cinema.inicio)
        self.cinema = None

    def pode_entrar_foto(self):
        s = self.sessao
        return (self.apresentacao.modo in ("jogo","contemplacao")
                and not self.ocupada and not self.camera.restante and not self.confirmacao
                and not s.promocao and not s.passos)

    def abrir_foto(self, via_f9=False):
        c = self.camera
        self.vista_foto = (c.guardar(),c.inclinacao,c.distancia,c.olhar,
                          c.livre.copy() if c.livre is not None else None,c.alvo_olhar)
        self.foto_via_f9 = via_f9

    def fechar_foto(self):
        vista,inclinacao,distancia,olhar,livre,alvo_olhar = self.vista_foto
        self.camera.recuperar(vista)
        self.camera.inclinacao,self.camera.distancia = inclinacao,distancia
        self.camera.olhar,self.camera.livre,self.camera.alvo_olhar = olhar,livre,alvo_olhar
        self.vista_foto = None
        self.foto_via_f9 = self.foto_pendente = False
        self.titulo = ""

    def tecla(self,janela,tecla,scancode,acao,mods):
        if acao!=glfw.PRESS:
            return
        s=self.sessao
        if self.tour:
            comandos={glfw.KEY_ESCAPE:"sair",glfw.KEY_R:"repetir",glfw.KEY_RIGHT:"depois",
                      glfw.KEY_LEFT:"antes",glfw.KEY_SPACE:"acao",glfw.KEY_ENTER:"extra"}
            if self.tour.indice==12 and glfw.KEY_1<=tecla<=glfw.KEY_9:
                self.tour.abrir(self,tecla-glfw.KEY_1)
            elif tecla in comandos:
                self.tour.acao(self,comandos[tecla])
            return
        if tecla==glfw.KEY_F9 and not self.sobreposicao:
            if self.foto_via_f9:
                self.fechar_foto()
            elif self.camera.livre is not None:
                self.camera.sair_livre()
                self.titulo = ""
            elif self.vista_foto is not None or self.pode_entrar_foto():
                if self.vista_foto is None and self.apresentacao.permite_jogar:
                    self.abrir_foto(via_f9=True)
                self.camera.entrar_livre(PLANO,self.mapa)
                glfw.set_window_title(janela,"Câmera livre · WASD · Espaço/Shift · F9 para voltar")
            return
        if self.apresentacao.modo == "abertura":
            if tecla in (glfw.KEY_ESCAPE, glfw.KEY_ENTER):
                self.apresentacao.terminar_abertura(self.camera)
            return
        if self.sobreposicao:
            if self.sobreposicao == "cinema":
                codigos = {glfw.KEY_ESCAPE:"pular_cinema",glfw.KEY_ENTER:"pular_cinema"}
            elif self.sobreposicao == "ajustes_cinema":
                codigos = {glfw.KEY_ESCAPE:"fechar_ajustes"}
            elif self.sobreposicao == "demo":
                codigos = {glfw.KEY_ESCAPE:"fechar_demo", glfw.KEY_SPACE:"comparar"}
            elif self.editando_cor:
                codigos = {glfw.KEY_ESCAPE:"voltar_cores"}
            elif self.galeria:
                codigos = {glfw.KEY_ESCAPE:"fechar_galeria", glfw.KEY_ENTER:"aplicar_mapa",
                           glfw.KEY_RIGHT:"pagina_galeria", glfw.KEY_LEFT:"pagina_galeria"}
            else:
                codigos = {glfw.KEY_ESCAPE:"sair_desafio", glfw.KEY_F2:"sair_desafio",
                           glfw.KEY_N:"repetir_desafio", glfw.KEY_H:"dica_desafio",
                           glfw.KEY_ENTER:"proximo_desafio"}
            if tecla in codigos:
                self.comando_sobreposicao(codigos[tecla])
            return
        if self.vista_foto is not None:
            if tecla in (glfw.KEY_ESCAPE,glfw.KEY_F12,glfw.KEY_HOME):
                self.fechar_foto()
                if tecla==glfw.KEY_HOME:
                    self.comando("camera")
            elif tecla == glfw.KEY_ENTER:
                self.foto_pendente = True
            return
        if tecla == glfw.KEY_F12 and self.pode_entrar_foto():
            self.abrir_foto()
            return
        if tecla == glfw.KEY_F2 and self.apresentacao.modo != "menu":
            if not s.virada:
                self.voltar_menu()
            return
        if self.revisao:
            if tecla in (glfw.KEY_ESCAPE, glfw.KEY_L):
                self.alternar_revisao()
            elif tecla == glfw.KEY_LEFT:
                self.revisao.ir(self.revisao.indice - 1)
            elif tecla == glfw.KEY_RIGHT:
                self.revisao.ir(self.revisao.indice + 1)
            elif tecla == glfw.KEY_HOME:
                self.revisao.ir(0)
            elif tecla == glfw.KEY_END:
                self.revisao.ir(self.revisao.total)
            return
        if self.apresentacao.modo=="menu":
            if self.catalogo_desafios:
                codigos = {glfw.KEY_ESCAPE: "voltar_inicio", glfw.KEY_1: "mate1",
                           glfw.KEY_2: "mate2", glfw.KEY_3: "cadeia"}
                if tecla in codigos:
                    self.comando_tela(codigos[tecla])
                return
            if tecla == glfw.KEY_ESCAPE:
                self.nova_escolha = None
                return
            codigos={glfw.KEY_X:"iniciar_xadrez",glfw.KEY_ENTER:"continuar" if self.salvo else "iniciar_xadrez",
                     glfw.KEY_D:"iniciar_damas",glfw.KEY_Q:"qualidade",
                     glfw.KEY_O:"oponente",glfw.KEY_B:"chuva",glfw.KEY_T:"catalogo"}
            if tecla in codigos:
                self.comando_tela(codigos[tecla])
            return
        if self.apresentacao.modo=="introducao":
            if tecla==glfw.KEY_ESCAPE:
                self.apresentacao.tempo=self.apresentacao.duracao
                self.apresentacao.atualizar(0,self)
            return
        if self.apresentacao.modo=="resultado":
            if self.apresentacao.modal:
                codigos={glfw.KEY_ENTER:"revanche",glfw.KEY_V:"outro_jogo",glfw.KEY_ESCAPE:"observar",
                         glfw.KEY_L:"revisar"}
                if tecla in codigos:
                    self.comando_tela(codigos[tecla])
            return
        if self.apresentacao.modo=="contemplacao" and tecla==glfw.KEY_ESCAPE:
            self.apresentacao.contemplar(self)
            return
        if tecla==glfw.KEY_ESCAPE:
            if self.arraste:
                self.foco(janela,False)
            elif s.virada and s.virada.manual and not s.virada.solta:
                s.virada.progresso_arraste=0
                s.virada.soltar()
                self.inicio_arraste=None
            elif not s.bloqueada:
                if self.promocao_visual:
                    self.arraste=self.promocao_visual
                    self.promocao_visual=None
                    self.arraste.devolver()
                self.confirmacao=None
                self.casa_teclado=None
                self.ajuda=False
                s.aviso=""
                if not s.passos:
                    s.limpar()
            return
        if self.confirmacao:
            if tecla==glfw.KEY_ENTER:
                if self.confirmacao=="Nova partida":
                    s.reiniciar()
                    self.camera.restaurar()
                else:
                    s.partida.abandonar()
                self.confirmacao=None
            return
        if s.promocao and 65<=tecla<=90:
            self.comando(chr(tecla))
            return
        if (self.apresentacao.permite_jogar and not self.ocupada and not self.camera.restante
                and not self.vez_da_maquina and not s.promocao and not s.partida.resultado
                and self.navegar_tabuleiro(tecla)):
            return
        if self.desafio and tecla in (glfw.KEY_H, glfw.KEY_N):
            self.comando("dica_desafio" if tecla == glfw.KEY_H else "repetir_desafio")
            return
        comandos={glfw.KEY_V:"virar",glfw.KEY_N:"novo",glfw.KEY_E:"empate",
                  glfw.KEY_X:"abandono",glfw.KEY_R:"reivindicar",glfw.KEY_H:"ajuda",
                  glfw.KEY_HOME:"camera",glfw.KEY_G:"giro",glfw.KEY_Q:"qualidade",
                  glfw.KEY_C:"contemplar",glfw.KEY_B:"chuva",
                  glfw.KEY_L:"revisar"}
        if tecla in comandos:
            self.comando(comandos[tecla])

    def navegar_tabuleiro(self, tecla):
        direcoes = {glfw.KEY_LEFT: (-1,0), glfw.KEY_RIGHT: (1,0),
                    glfw.KEY_UP: (0,1), glfw.KEY_DOWN: (0,-1)}
        if tecla not in direcoes and tecla != glfw.KEY_ENTER:
            return False
        s = self.sessao
        if self.casa_teclado is None:
            self.casa_teclado = (s.passos[-1] if s.passos else s.selecao)
            if self.casa_teclado is None:
                self.casa_teclado = 11 if s.partida.posicao.turno == 1 else 52
        elif tecla == glfw.KEY_ENTER:
            s.selecionar(self.casa_teclado)
        if tecla in direcoes:
            horizontal, vertical = direcoes[tecla]
            angulo = self.camera.angulo
            dc = round(-math.cos(angulo)*horizontal + math.sin(angulo)*vertical)
            dl = round(-math.sin(angulo)*horizontal - math.cos(angulo)*vertical)
            linha, coluna = divmod(self.casa_teclado, 8)
            self.casa_teclado = 8*max(0,min(7,linha+dl)) + max(0,min(7,coluna+dc))
        return True
