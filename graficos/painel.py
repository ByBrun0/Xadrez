"""Menu lateral desenhado com Pillow e enviado como textura só quando muda."""
from PIL import Image, ImageDraw

from configuracao import PAINEL_LARGURA
from revisao import descrever
from .escala_ui import DesenhoEscalado
from .estilo_ui import BORDA, OURO, SUPERFICIE, SUAVE, TEXTO
from .estilo_ui import controle, fonte, linhas

ALTURA_PAINEL = 800
CABECALHO = 260
LINHAS_CADERNO = 6
COURO = (34, 24, 20)
FILETE = (139, 100, 61)


def dimensoes(largura):
    """A cena ocupa toda a janela. O painel se sobrepõe à margem direita."""
    painel = PAINEL_LARGURA
    return largura, painel


class Painel:
    def __init__(self):
        self.chave = None
        self.imagem = None
        self.botoes = []
        self.abertura = 1.0
        self.ausencia = 0.0
        self.fixado = False
        self.aba = "partida"
        self.deslocamento = 0
        self.caderno_inicio = 0
        self.caderno_indice = None

    def rolar(self, passos, altura):
        self.deslocamento = min(max(0, ALTURA_PAINEL-altura),
                                max(0, self.deslocamento-round(passos*52)))

    def rolar_caderno(self, passos, total):
        self.caderno_inicio = min(max(0,total-LINHAS_CADERNO+1),
                                 max(0,self.caderno_inicio-round(passos)))

    def limites(self, largura):
        _, painel = dimensoes(largura)
        aba = painel * 24 / 276
        visivel = aba + (painel - aba) * self.abertura
        return largura - visivel, painel

    def atualizar(self, dt, cursor, largura, altura, manter_aberto=False):
        esquerda, _ = self.limites(largura)
        sobre_menu = esquerda <= cursor[0] <= largura and 0 <= cursor[1] <= altura
        manter_aberto = manter_aberto or self.fixado
        if sobre_menu or manter_aberto:
            self.ausencia = 0
        else:
            self.ausencia += dt
        alvo = 1.0 if sobre_menu or manter_aberto or self.ausencia < 1.0 else 0.0
        passo = min(abs(alvo - self.abertura), dt * 5)
        self.abertura += passo if alvo > self.abertura else -passo

    def gerar(self, interface, altura=800, fator=1):
        sessao = interface.sessao
        partida = sessao.partida
        revisao = getattr(interface, "revisao", None)
        desafio = getattr(interface, "desafio", None)
        maquina = not desafio and getattr(interface, "modo_oponente", "dupla") == "maquina"
        pensando = getattr(interface, "maquina_pensando", False)
        chuva = getattr(interface, "chuva", False)
        ultimo = getattr(interface, "ultimo_lance_texto", "")
        chave_desafio = (desafio.desafio, desafio.estado, desafio.dica_visivel) if desafio else None
        chave_revisao = (revisao.indice, revisao.total, revisao.legenda) if revisao else None
        if revisao and self.caderno_indice != revisao.indice:
            self.caderno_indice = revisao.indice
            self.caderno_inicio = max(0, min(revisao.indice,
                max(self.caderno_inicio, revisao.indice-LINHAS_CADERNO+1)))
        self.rolar(0, altura)
        chave = (sessao.lado, partida.posicao, partida.resultado, partida.oferta, sessao.aviso,
                 bool(sessao.virada), bool(sessao.animacao), bool(interface.arraste),
                 sessao.passos, tuple(sessao.promocao), sessao.reivindicacao,
                 interface.confirmacao, interface.ajuda, interface.giro_automatico,
                 interface.qualidade, interface.metricas, bool(interface.camera.restante),
                 interface.mapa, interface.apresentacao.modo, maquina, pensando,
                 getattr(interface, "dificuldade", "casual"), chuva, ultimo, chave_revisao,
                 self.fixado, self.aba, chave_desafio, altura, fator, self.deslocamento,
                 self.caderno_inicio, getattr(interface, "alto_contraste", False))
        if chave == self.chave:
            return None
        self.chave = chave
        self.botoes = []
        largura_real, altura_real = round(276*fator), round(altura*fator)
        self.imagem = Image.new("RGB", (largura_real, round(ALTURA_PAINEL*fator)), COURO)
        desenho = DesenhoEscalado(self.imagem, fator)
        desenho.rectangle((5, 7, 270, 791), outline=FILETE)
        desenho.rectangle((9, 11, 266, 787), outline=(82, 60, 45))
        self._cabecalho(desenho, interface, partida, maquina, pensando, ultimo, revisao)
        if revisao:
            self._revisao(desenho, revisao)
        elif sessao.promocao:
            self._promocao(desenho)
        elif desafio:
            self._desafio(desenho, desafio, not sessao.bloqueada)
        else:
            self._comandos(desenho, interface, partida, maquina, chuva)
            self._rodape(desenho, interface, partida)
        desenho.text((24, 775), interface.metricas, font=fonte(11), fill=SUAVE)
        tela = Image.new("RGB", (largura_real, altura_real), COURO)
        topo = round(CABECALHO*fator)
        deslocado = round((CABECALHO+self.deslocamento)*fator)
        tela.paste(self.imagem.crop((0, 0, largura_real, topo)), (0, 0))
        fim = min(self.imagem.height, deslocado+max(0,altura_real-topo))
        tela.paste(self.imagem.crop((0, deslocado, largura_real, fim)), (0, topo))
        aba = ImageDraw.Draw(tela)
        y = max(0, altura//2-48)
        aba.rounded_rectangle(desenho.caixa((2,y,21,y+96)), round(6*fator),
                              fill=COURO, outline=FILETE)
        letra = fonte(max(1,round(11*fator)), "forte")
        for i, caractere in enumerate("MENU"):
            aba.text(desenho.caixa((11,y+22+i*16)), caractere, font=letra,
                     fill=OURO, anchor="mm")
        self.imagem = tela
        return self.imagem

    def _desafio(self, desenho, tentativa, livre):
        desafio = tentativa.desafio
        desenho.text((24, 272), desafio.nome, font=fonte(20, "titulo"), fill=OURO)
        for i, linha in enumerate(linhas(desafio.objetivo, fonte(15), 228, limite=3)):
            desenho.text((24, 312+i*21), linha, font=fonte(15), fill=TEXTO)
        self._botao(desenho, "dica_desafio", "Ocultar dica · H" if tentativa.dica_visivel else "Ver dica · H",
                    391, ativo=livre)
        if tentativa.dica_visivel:
            for i, linha in enumerate(linhas(desafio.dica, fonte(14), 228, limite=4)):
                desenho.text((24, 439+i*20), linha, font=fonte(14), fill=SUAVE)
        self._botao(desenho, "repetir_desafio", "Tentar novamente · N", 537,
                    ativo=livre, principal=bool(tentativa.estado))
        self._botao(desenho, "sair_desafio", "Voltar aos desafios · F2", 579, ativo=livre)

    def _cabecalho(self, desenho, interface, partida, maquina, pensando, ultimo, revisao):
        sessao = interface.sessao
        desenho.text((24, 25), "PRAÇA DOS DOIS JOGOS", font=fonte(12, "forte"), fill=OURO)
        jogo = "Damas brasileiras" if sessao.lado else "Xadrez"
        desenho.text((24, 50), jogo, font=fonte(28, "titulo"), fill=TEXTO)
        modo = "Desafio individual" if getattr(interface, "desafio", None) else "Dupla local"
        if maquina:
            dificuldade = "Estratégica" if interface.dificuldade == "estrategica" else "Casual"
            modo = f"Máquina · {dificuldade}"
        desenho.text((24, 96), modo, font=fonte(14), fill=SUAVE)
        self._botao(desenho, "fixar_painel", "Soltar" if self.fixado else "Fixar", 88,
                    x=185, largura=67, tamanho=12, principal=self.fixado)
        desenho.rounded_rectangle((24, 127, 252, 225), 8, fill=SUPERFICIE, outline=BORDA)
        posicao = revisao.posicao if revisao else partida.posicao
        lado = "brancas" if posicao.turno == 1 else "pretas"
        estado = partida.resultado or f"Vez das {lado}"
        if sessao.virada:
            estado = "Virando o tabuleiro"
        elif pensando:
            estado = "Máquina pensando…"
        elif maquina and not partida.resultado:
            estado = "Sua vez · Brancas" if partida.posicao.turno == 1 else "Vez da máquina"
        if revisao:
            estado = f"Posição após {revisao.indice} de {revisao.total} lances"
        for i, linha in enumerate(linhas(estado, fonte(15, "forte"), 204)):
            desenho.text((36, 140+i*20), linha, font=fonte(15, "forte"), fill=TEXTO)
        claras, escuras = sessao.capturadas(posicao)
        desenho.line((36, 189, 240, 189), fill=BORDA)
        for x, cor, contagem in ((36, OURO, f"Claras {claras}"), (142, (108, 151, 128), f"Escuras {escuras}")):
            desenho.ellipse((x, 202, x+7, 209), fill=cor)
            desenho.text((x+13, 197), contagem, font=fonte(12), fill=SUAVE)
        total = revisao.indice if revisao else len(partida.historico)
        lance = f"Lance {total}" if total else "Posição inicial"
        if ultimo:
            lance += " · " + ultimo
        for i, linha in enumerate(linhas(lance, fonte(12), 228)):
            desenho.text((24, 236+i*16), linha, font=fonte(12), fill=SUAVE)

    def _botao(self, desenho, codigo, texto, y, ativo=True, x=24, largura=228,
               principal=False, tamanho=14):
        retangulo = (x, y, x+largura, y+32)
        controle(desenho, retangulo, texto, principal=principal, ativo=ativo, tamanho=tamanho)
        if ativo:
            self.botoes.append((retangulo, codigo))

    def _promocao(self, desenho):
        desenho.text((24, 280), "Escolha a promoção", font=fonte(20, "titulo"), fill=OURO)
        pecas = (("D", "Dama", "♕"), ("T", "Torre", "♖"), ("B", "Bispo", "♗"), ("C", "Cavalo", "♘"))
        for i, (codigo, nome, simbolo) in enumerate(pecas):
            x = 24+(i % 2)*119
            y = 324+(i // 2)*109
            desenho.rounded_rectangle((x, y, x+109, y+95), 7, fill=SUPERFICIE, outline=BORDA)
            desenho.text((x+54, y+28), simbolo, font=fonte(34, "simbolo"), fill=TEXTO, anchor="mm")
            self._botao(desenho, codigo, codigo+" · "+nome, y+63, x=x, largura=109, tamanho=13)
            self.botoes[-1] = ((x, y, x+109, y+95), codigo)

    def _revisao(self, desenho, revisao):
        self._botao(desenho, "revisar", "Voltar à partida", 280, principal=True)
        desenho.text((24, 337), f"Revisão {revisao.indice}/{revisao.total}", font=fonte(21, "titulo"), fill=OURO)
        for i, linha in enumerate(linhas(revisao.legenda, fonte(14), 228, limite=3)):
            desenho.text((24, 373+i*20), linha, font=fonte(14), fill=TEXTO)
        desenho.line((24, 447, 252, 447), fill=BORDA, width=3)
        if revisao.total:
            largura = round(228*revisao.indice/revisao.total)
            desenho.line((24, 447, 24+largura, 447), fill=OURO, width=3)
        self._botao(desenho, "lance_anterior", "← Anterior", 468, revisao.indice > 0,
                    largura=109, tamanho=13)
        self._botao(desenho, "lance_seguinte", "Seguinte →", 468, revisao.indice < revisao.total,
                    x=143, largura=109, tamanho=13)
        desenho.text((24, 515), "Caderno  ·  Role para ver mais", font=fonte(13), fill=OURO)
        for offset in range(LINHAS_CADERNO):
            indice = self.caderno_inicio+offset
            if indice > revisao.total:
                break
            nome = ("Posição inicial" if indice == 0 else
                    f"{indice}. {descrever(revisao.lances[indice-1], revisao.lado)}")
            rotulo = linhas(nome, fonte(13,"forte"), 200, limite=1)[0]
            self._botao(desenho, f"registro:{indice}", rotulo, 540+offset*36,
                        principal=indice == revisao.indice, tamanho=13)

    def _comandos(self, desenho, interface, partida, maquina, chuva):
        sessao = interface.sessao
        ocupado = interface.ocupada or bool(interface.camera.restante)
        disponivel = not ocupado and not interface.confirmacao
        livre = (disponivel and not sessao.passos and not sessao.promocao
                 and interface.apresentacao.permite_jogar)
        turno_local = not getattr(interface, "vez_da_maquina", False)
        lado = "xadrez" if sessao.lado else "damas"
        self._botao(desenho, "virar", f"Virar para {lado}", 280, livre, principal=True)
        self._botao(desenho, "aba_partida", "Partida", 329, largura=109,
                    principal=self.aba == "partida")
        self._botao(desenho, "aba_praca", "Praça", 329, x=143, largura=109,
                    principal=self.aba == "praca")

        if self.aba == "praca":
            self._botao(desenho, "galeria", "Galeria de ambientes", 378, livre)
            tempo = "Chuva ligada" if chuva else "Chuva desligada"
            if interface.mapa=="deserto":
                tempo = "Areia ligada" if chuva else "Areia desligada"
            self._botao(desenho, "chuva", tempo, 419, disponivel, largura=109, tamanho=12)
            self._botao(desenho, "qualidade", "Qual. "+interface.qualidade.capitalize(), 419,
                        disponivel, x=143, largura=109, tamanho=12)
            self._botao(desenho, "camera", "Restaurar vista", 469, disponivel, largura=109, tamanho=12)
            giro = "Giro ligado" if interface.giro_automatico and not maquina else "Giro desligado"
            self._botao(desenho, "giro", giro, 469, disponivel and not maquina,
                        x=143, largura=109, tamanho=12)
            contemplar = "Voltar ao jogo" if interface.apresentacao.modo == "contemplacao" else "Contemplar a praça"
            self._botao(desenho, "contemplar", contemplar, 510, disponivel and not sessao.passos)
            contraste = getattr(interface, "alto_contraste", False)
            self._botao(desenho, "contraste", "Contraste · "+("Sim" if contraste else "Não"),
                        548, disponivel, largura=109, tamanho=12)
        else:
            self._botao(desenho, "revisar", "Rever lances", 378, livre and bool(partida.historico))
            self._botao(desenho, "novo", "Nova partida", 419, livre, largura=109, tamanho=12)
            self._botao(desenho, "abandono", "Abandonar", 419, livre and not partida.resultado and turno_local,
                        x=143, largura=109, tamanho=12)
            empate = "Aceitar empate" if partida.oferta == -partida.posicao.turno else "Oferecer empate"
            self._botao(desenho, "empate", empate, 469, livre and not partida.resultado and not maquina)
            self._botao(desenho, "reivindicar", "Reivindicar empate", 510,
                        livre and not partida.resultado and not sessao.lado and turno_local)
        desenho.line((24, 618, 252, 618), fill=FILETE)
        if getattr(interface, "arquivo_salvo", None) is not None:
            self._botao(desenho, "menu", "Salvar e voltar · F2", 583,
                        ativo=not bool(sessao.virada))
        self._botao(desenho, "ajuda", "Ajuda e controles", 621)

    def _rodape(self, desenho, interface, partida):
        sessao = interface.sessao
        mensagem = sessao.aviso
        if interface.confirmacao:
            mensagem = interface.confirmacao + "? Enter confirma · Esc cancela."
        elif sessao.passos:
            mensagem = "Continue a captura na próxima casa marcada."
        elif sessao.reivindicacao:
            mensagem = "Escolha o lance para reivindicar. Esc cancela."
        elif not mensagem and partida.oferta is not None:
            mensagem = "O adversário pode aceitar o empate após seu lance."
        elif not mensagem and not sessao.lado and interface.em_xeque and not partida.resultado:
            mensagem = "Xeque. Proteja seu rei."
        if interface.ajuda and not interface.confirmacao:
            avisos = ("V vira · C contempla · L revê", "Setas e Enter jogam · F12 fotografa",
                      "B chuva · Q qualidade", "Botão direito gira · roda aproxima")
        else:
            avisos = linhas(mensagem, fonte(13), 228, limite=4)
        for i, linha in enumerate(avisos):
            desenho.text((24, 684+i*18), linha, font=fonte(13), fill=OURO)

    def clicar(self, x, y, largura, altura):
        esquerda, painel = self.limites(largura)
        if altura <= 0 or x < esquerda or x > largura:
            return None
        px = (x-esquerda)*276/painel
        topo_aba = altura//2-48
        if 2 <= px <= 21 and topo_aba <= y <= topo_aba+96:
            return "fixar_painel"
        py = y+self.deslocamento if y >= CABECALHO else y
        for (a, b, c, d), codigo in self.botoes:
            if a <= px <= c and b <= py <= d:
                return codigo
        return "painel"
