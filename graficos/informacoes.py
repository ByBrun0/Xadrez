"""Faixa permanente da partida e aviso animado de mudança de turno."""
from PIL import ImageDraw

from jogo.animacao import suave
from .estilo_ui import BORDA, OURO, SUAVE, TEXTO, fonte, fundo, linhas
from .painel import dimensoes


class Informacoes:
    def __init__(self):
        self.chave = None
        self.chave_turno = None
        self.aviso = ""
        self.tempo_aviso = 0
        self.duracao_aviso = 2.0

    def atualizar(self, dt, interface):
        self.tempo_aviso = max(0, self.tempo_aviso - dt)
        if getattr(interface, "revisao", None) or getattr(interface, "desafio", None):
            self.tempo_aviso = 0
            return
        sessao = interface.sessao
        if sessao.bloqueada or interface.apresentacao.modo in ("menu", "introducao"):
            return
        partida = sessao.partida
        maquina = getattr(interface, "modo_oponente", "dupla") == "maquina"
        chave = (sessao.lado, len(partida.historico), partida.posicao.turno, partida.resultado, maquina)
        if chave == self.chave_turno:
            return
        self.chave_turno = chave
        lado = "brancas" if partida.posicao.turno == 1 else "pretas"
        vez = f"É a vez das {lado}"
        if maquina:
            vez = "Sua vez com as brancas" if partida.posicao.turno == 1 else "Vez da máquina"
        self.aviso = partida.resultado or vez
        self.tempo_aviso = self.duracao_aviso

    def retangulo(self, largura):
        _, painel = dimensoes(largura)
        return 12, 12, max(1, min(740, largura-painel-36)), 78

    def contem(self, x, y, largura):
        a, b, comprimento, altura = self.retangulo(largura)
        faixa = a <= x <= a+comprimento and b <= y <= b+altura
        aviso = (self.tempo_aviso > 0 and a <= x <= a+min(comprimento, 440)
                 and 100 <= y <= 148)
        return faixa or aviso

    def gerar(self, interface, largura):
        sessao = interface.sessao
        partida = sessao.partida
        maquina = getattr(interface, "modo_oponente", "dupla") == "maquina"
        pensando = getattr(interface, "maquina_pensando", False)
        desafio = getattr(interface, "desafio", None)
        revisao = getattr(interface, "revisao", None)
        lado = "brancas" if partida.posicao.turno == 1 else "pretas"
        jogo = "DAMAS" if sessao.lado else "XADREZ"
        turno = partida.resultado or f"Vez das {lado}"
        if sessao.virada:
            turno = "Virando o tabuleiro"
        elif sessao.animacao:
            turno = "Jogada em andamento"
        elif pensando:
            turno = "Máquina pensando…"
        elif maquina and not partida.resultado:
            turno = "Sua vez · Brancas" if partida.posicao.turno == 1 else "Vez da máquina"

        detalhe = "Clique ou arraste uma peça · Menu na borda direita"
        if interface.confirmacao:
            detalhe = interface.confirmacao + "? Enter confirma · Esc cancela"
        elif sessao.promocao:
            detalhe = "Escolha dama, torre, bispo ou cavalo no menu"
        elif sessao.passos:
            total = max(len(lance.capturadas) for lance in sessao.opcoes)
            detalhe = f"Captura múltipla {len(sessao.passos)}/{total} · Continue com a mesma peça"
        elif interface.em_xeque and not partida.resultado:
            detalhe = "XEQUE · Proteja seu rei"
        elif sessao.lado and not partida.resultado:
            total = max((len(lance.capturadas) for lance in partida.lances()), default=0)
            if total:
                unidade = "peça" if total == 1 else "peças"
                detalhe = f"Captura obrigatória · A sequência deve capturar {total} {unidade}"
        if sessao.aviso:
            detalhe = sessao.aviso
        if pensando and not sessao.passos:
            dificuldade = "Estratégica" if interface.dificuldade == "estrategica" else "Casual"
            detalhe = f"Modo {dificuldade.lower()} · Você joga com as brancas"
        if interface.apresentacao.modo == "introducao":
            turno = "Preparando a partida"
            detalhe = "Esc pula a apresentação"
        elif interface.apresentacao.modo == "contemplacao":
            detalhe = ("Câmera livre · WASD move · Espaço sobe · Shift desce"
                       if interface.camera.livre is not None else
                       "Contemplação · F9 câmera livre · C ou Esc volta ao jogo")

        sobre = interface.descricao_sobre if not partida.resultado else ""
        ultimo = getattr(interface, "ultimo_lance_texto", "")
        if revisao:
            turno = f"Revisão {revisao.indice}/{revisao.total}"
            detalhe = "←/→ lances · Home início · End fim · Esc sai"
            sobre = revisao.legenda
            ultimo = ""
        if desafio:
            jogo = "DESAFIO"
            turno = desafio.estado or desafio.desafio.nome
            if not (sessao.passos or sessao.promocao):
                detalhe = (desafio.desafio.dica if desafio.dica_visivel else
                           desafio.desafio.objetivo + " · H dica · N repetir · F2 sair")

        comprimento = self.retangulo(largura)[2]
        chave = (jogo, turno, detalhe, comprimento, sobre, ultimo, pensando, bool(revisao))
        if chave == self.chave:
            return None
        self.chave = chave
        imagem = fundo(comprimento, 78)
        desenho = ImageDraw.Draw(imagem)
        desenho.rectangle((0, 0, comprimento-1, 77), outline=BORDA)
        desenho.rectangle((0, 0, 3, 77), fill=OURO)
        desenho.text((17, 20), jogo, font=fonte(12, "forte"), fill=OURO, anchor="lm")
        desenho.line((91, 12, 91, 35), fill=BORDA)

        fonte_turno = fonte(19, "forte")
        fonte_detalhe = fonte(13)
        fonte_extra = fonte(12, "forte")
        largura_turno = comprimento-122
        resumo = sobre or (f"Último · {ultimo}" if ultimo else "")
        largura_resumo = fonte_extra.getlength(resumo)
        if resumo and fonte_turno.getlength(turno)+largura_resumo+16 <= largura_turno:
            desenho.text((comprimento-17, 24), resumo, font=fonte_extra, fill=OURO, anchor="rm")
            largura_turno -= round(largura_resumo)+16
        elif revisao and resumo:
            detalhe = resumo+" · "+detalhe
        texto_turno = linhas(turno, fonte_turno, largura_turno, limite=2)
        for i, linha in enumerate(texto_turno):
            desenho.text((107, 10+i*20), linha, font=fonte_turno, fill=TEXTO)
        base_detalhe = 54 if len(texto_turno) == 2 else 49
        for i, linha in enumerate(linhas(detalhe, fonte_detalhe, comprimento-34,
                                        limite=1 if base_detalhe == 54 else 2)):
            desenho.text((17, base_detalhe+i*14), linha, font=fonte_detalhe, fill=SUAVE)
        return imagem

    def imagem_aviso(self):
        imagem = fundo(440, 38)
        desenho = ImageDraw.Draw(imagem)
        desenho.rectangle((0, 0, 439, 37), outline=BORDA)
        desenho.rectangle((0, 0, 3, 37), fill=OURO)
        letra = fonte(15, "forte")
        aviso = linhas(self.aviso, letra, 410, limite=1)
        if aviso:
            desenho.text((220, 19), aviso[0], font=letra, fill=OURO, anchor="mm")
        return imagem

    @property
    def abertura_aviso(self):
        entrada = suave((self.duracao_aviso - self.tempo_aviso) / 0.2)
        saida = suave(self.tempo_aviso / 0.25)
        return min(entrada, saida)

    @property
    def deslocamento_aviso(self):
        return 10 * (1 - self.abertura_aviso)
