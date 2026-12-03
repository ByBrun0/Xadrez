"""Tela de entrada e resultado com o mesmo desenho de controles do jogo."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageOps

from jogo.desafios import DESAFIOS, catalogo
from . import roda_cor
from .colecoes import COLECOES
from .tabuleiro import ACABAMENTOS
from .estilo_ui import BORDA, FUNDO, INATIVO, OURO, SUPERFICIE, SUAVE, TEXTO
from .estilo_ui import controle, fonte, fundo, linhas, tecla
from .mapas import CLIMA, MAPAS, MAPAS_COM_DEMO, MAPAS_POR_PAGINA


@lru_cache(maxsize=2)
def ilustracao(mapa):
    """Prévia leve da praça disponível antes da primeira renderização 3D."""
    noite = mapa == "noite"
    imagem = Image.new("RGB", (624, 280))
    desenho = ImageDraw.Draw(imagem)

    def ponto(p):
        return tuple(round(v * 2) for v in p)

    def poligono(pontos, cor):
        desenho.polygon([ponto(p) for p in pontos], fill=cor)

    def elipse(retangulo, cor):
        desenho.ellipse(tuple(round(v * 2) for v in retangulo), fill=cor)

    ceu = ((15, 26, 49), (50, 75, 97)) if noite else ((74, 137, 151), (208, 200, 151))
    for y in range(280):
        cor = tuple(round(a + (b - a) * y / 279) for a, b in zip(*ceu))
        desenho.line((0, y, 623, y), fill=cor)
    if noite:
        for x, y in ((23, 17), (92, 24), (165, 19), (193, 34), (229, 13), (293, 29)):
            elipse((x, y, x+1.6, y+1.6), (217, 227, 223))
    elipse((251, 12, 279, 40), (223, 225, 209) if noite else (252, 222, 152))
    montanhas = (30, 55, 58) if noite else (92, 135, 111)
    poligono(((0, 69), (28, 51), (58, 66), (100, 43), (147, 63), (181, 53),
              (221, 67), (273, 47), (312, 60), (312, 140), (0, 140)), montanhas)
    piso = (46, 58, 54) if noite else (114, 131, 94)
    poligono(((0, 77), (312, 77), (312, 140), (0, 140)), piso)
    poligono(((110, 73), (201, 73), (300, 140), (10, 140)),
             (72, 78, 69) if noite else (167, 160, 126))
    for x, y, escala in ((37, 91, 1.12), (77, 70, 0.72), (273, 87, 1.0)):
        poligono(((x-3*escala, y), (x+3*escala, y), (x+3*escala, y-39*escala),
                  (x-2*escala, y-39*escala)), (66, 56, 41))
        for dx, dy, raio, tom in ((-11, -37, 14, 0), (9, -40, 16, 1), (-3, -51, 17, 2)):
            px, py, r = x+dx*escala, y+dy*escala, raio*escala
            folhas = ((28, 54, 47), (36, 65, 52), (45, 77, 59)) if noite else (
                (49, 91, 65), (62, 110, 71), (77, 124, 76))
            elipse((px-r, py-r, px+r, py+r), folhas[tom])
    for x, y in ((82, 99), (230, 90)):
        if noite:
            elipse((x-18, y-31, x+18, y+4), (110, 100, 67))
        poligono(((x-1, y), (x+1, y), (x+1, y-29), (x-1, y-29)), (52, 54, 43))
        elipse((x-4, y-34, x+4, y-26), (250, 215, 142) if noite else (133, 118, 81))

    def tabuleiro(u, v):
        return 106 + 100*u + (u-0.5)*66*v, 80+32*v

    poligono(((73, 112), (239, 112), (239, 120), (73, 120)), (66, 58, 44))
    poligono(((94, 120), (107, 120), (104, 138), (90, 138)), (76, 72, 58))
    poligono(((210, 120), (223, 120), (226, 138), (212, 138)), (76, 72, 58))
    casas = ((92, 111, 93), (187, 179, 136)) if noite else ((74, 109, 85), (218, 204, 157))
    for linha in range(8):
        for coluna in range(8):
            u, v = coluna/8, linha/8
            poligono((tabuleiro(u, v), tabuleiro(u+1/8, v),
                      tabuleiro(u+1/8, v+1/8), tabuleiro(u, v+1/8)),
                     casas[(linha+coluna) % 2])
    for linha in (0, 1, 6, 7):
        for coluna in range(8):
            x, y = tabuleiro((coluna+0.5)/8, (linha+0.5)/8)
            cor = (49, 55, 46) if linha < 2 else (237, 220, 170)
            h = 5 + (2 if linha in (0, 7) and coluna in (3, 4) else 0)
            elipse((x-3, y-1.4, x+3, y+1.4), cor)
            poligono(((x-2, y), (x+2, y), (x+1.1, y-h), (x-1.1, y-h)), cor)
            elipse((x-1.5, y-h-2.2, x+1.5, y-h+1), cor)
    return imagem.resize((312, 140), Image.Resampling.LANCZOS)


class Telas:
    def __init__(self):
        self.chave = None
        self.imagem = None
        self.botoes = []
        self.previas = {}
        self.previas_pecas = {}
        self.retratos={}
        self.previas_tabuleiros = {}
        self.posicao = "centro"

    def definir_previas(self, imagens):
        """Recebe imagens Pillow da praça, recortadas uma vez para os cartões."""
        self.previas = {
            mapa: ImageOps.fit(imagem.convert("RGB"), (312, 140), Image.Resampling.LANCZOS)
            for mapa, imagem in imagens.items()
            if mapa in MAPAS
        }
        self.chave = None

    def gerar(self, interface):
        modo = interface.apresentacao.modo
        partida = interface.sessao.partida
        oponente = getattr(interface, "modo_oponente", "dupla")
        dificuldade = getattr(interface, "dificuldade", "casual")
        chuva = getattr(interface, "chuva", False)
        catalogo = getattr(interface, "catalogo_desafios", False)
        salvo = getattr(interface, "salvo", None)
        aviso_salvo = getattr(interface, "aviso_salvo", "")
        nova_escolha = getattr(interface, "nova_escolha", None)
        album = frozenset(getattr(interface,"album", ()))
        sobre = interface.sobreposicao
        tentativa = interface.desafio
        cinema = interface.cinema
        trecho = (cinema.texto,cinema.ato) if cinema else None
        estado = (tentativa.desafio, tentativa.estado, tentativa.dica_visivel) if tentativa else None
        tour=interface.tour
        estado_tour=(tour.indice,tour.etapa,tour.luz,tour.velocidade) if tour else None
        chave = (estado_tour,modo, interface.mapa, interface.qualidade, oponente, dificuldade, chuva,
                 catalogo, bool(salvo), aviso_salvo, nova_escolha, album,
                 sobre, interface.mapa_galeria, interface.colecao, interface.comparacao,
                 interface.pagina_galeria, interface.acabamento, trecho,
                 tuple(interface.preferencias_cinema.items()),
                 interface.editor_cor.hsv, interface.editor_cor.modo, interface.editor_cor.valores, interface.editor_cor.alfa,
                 interface.catalogo_damas, estado,
                 partida.resultado, len(partida.historico), interface.sessao.lado)
        if chave == self.chave:
            return None
        self.chave = chave
        self.botoes = []
        altura = {"tour":560, "galeria":548, "demo":75, "fim_desafio":170, "cinema":115,
                  "cores":450, "ajustes_cinema":303}.get(
            sobre, {"menu":575, "abertura":152}.get(modo,360))
        if not sobre and modo=="menu" and not catalogo and (aviso_salvo or nova_escolha):
            altura = 595
        self.posicao = {"tour":"lateral","demo":"baixo", "fim_desafio":"alto", "cinema":"baixo"}.get(sobre, "centro")
        self.imagem = fundo(340 if tour else 720, altura)
        desenho = ImageDraw.Draw(self.imagem)
        ambiente = interface.mapa_galeria if sobre == "galeria" else interface.mapa_visual
        ornamento = MAPAS[ambiente].ornamento
        desenho.rectangle((0, 0, self.imagem.width-1, self.imagem.height-1), outline=ornamento)
        desenho.rectangle((32, 0, 139, 3), fill=ornamento)
        if sobre=="tour":
            desenho.text((20,24),f"APRESENTAÇÃO    {tour.indice+1} / 13",font=fonte(15,"forte"),fill=ornamento)
            y=66
            for linha in linhas(tour.titulo,fonte(29,"titulo"),300):
                desenho.text((20,y),linha,font=fonte(29,"titulo"),fill=TEXTO)
                y+=37
            y+=20
            for paragrafo in tour.explicacao.splitlines():
                for linha in linhas(paragrafo,fonte(18),299):
                    desenho.text((20,y),linha,font=fonte(18),fill=TEXTO)
                    y+=25
            if tour.indice==0:
                desenho.text((20,280),"O giro revela a partida da outra face.",font=fonte(16),fill=OURO)
            if tour.indice==6:
                from colorsys import rgb_to_hsv
                rgb=interface.editor_cor.tons["madeira"]
                k=1-max(rgb)
                cmyk=[(1-c-k)/(1-k) if k<1 else 0 for c in rgb]+[k]
                canais=lambda vals: "/".join(str(round(v*100)) for v in vals)
                roda_cor.mostrar(self.imagem,desenho,interface.editor_cor,True)
                desenho.text((20,319),f"RGB {tuple(round(c*255) for c in rgb)}   Alfa {interface.editor_cor.alfa:.0%}",font=fonte(15),fill=OURO)
                desenho.text((20,344),f"CMYK {canais(cmyk)}    HSV {canais(rgb_to_hsv(*rgb))}",font=fonte(14),fill=OURO)
            extra={9:"Passo",11:"Voo / pausa"}.get(tour.indice)
            if tour.indice!=6:
                self._botao(desenho,"acao",tour.acoes[tour.etapa%len(tour.acoes)],(20,334,320,379),principal=True)
            if extra and tour.indice!=6:
                self._botao(desenho,"extra",extra,(20,387,320,426))
            for codigo,texto,box in (("antes","← Anterior",(20,445,165,487)),("depois","Próximo →",(172,445,320,487)),
                                     ("repetir","Reiniciar",(20,496,165,538)),("sair","Sair",(172,496,320,538))):
                self._botao(desenho,codigo,texto,box,tamanho=15)
        elif sobre=="cinema":
            titulo,legenda = cinema.texto
            desenho.text((22,16),titulo,font=fonte(28,"titulo"),fill=ornamento)
            for i,linha in enumerate(linhas(legenda,fonte(14),498)):
                desenho.text((23,59+18*i),linha,font=fonte(14),fill=TEXTO)
            self._botao(desenho,"pular_cinema","Pular · Esc",(548,32,696,79))
        elif sobre=="ajustes_cinema":
            desenho.text((26,20),"Cinemáticas",font=fonte(34,"titulo"),fill=TEXTO)
            for i,(codigo,rotulo) in enumerate((("intro_automatica","Introdução automática"),
                                                ("som_cinema","Som das cinemáticas"))):
                y = 83+i*52
                valor = "Ligado" if interface.preferencias_cinema[codigo] else "Desligado"
                self._botao(desenho,codigo,f"{rotulo} · {valor}",(26,y,693,y+42))
            self._botao(desenho,"fechar_ajustes","Voltar · Esc",(26,243,237,283),principal=True)
        elif sobre == "cores":
            editor=interface.editor_cor
            desenho.text((26,16),"Tonalidade das peças",font=fonte(30,"titulo"),fill=TEXTO)
            rgb=editor.tons.get(interface.colecao,(1.,1.,1.))
            previa=self.retratos.get(interface.colecao)
            if previa is not None:
                canais=previa.convert("RGB").split()
                colorida=Image.merge("RGB",tuple(c.point(lambda v:round(v*ganho)) for c,ganho in zip(canais,rgb)))
                self.imagem.paste(colorida,(432,79),previa.getchannel("A"))
            roda_cor.mostrar(self.imagem,desenho,editor,False)
            for i,modo_cor in enumerate(("RGB","CMYK","HSV")):
                x=26+116*i
                self._botao(desenho,modo_cor,modo_cor,(x,66,x+106,104),principal=modo_cor==editor.modo)
            valores="    ".join(f"{canal} {round(v*255) if editor.modo=='RGB' else format(v,'.0%')}" for canal,v in zip(editor.modo,editor.valores))
            desenho.text((32,333),valores,font=fonte(21,"forte"),fill=TEXTO)
            self._botao(desenho,"cor_original","Restaurar padrão",(28,386,295,431))
            self._botao(desenho,"voltar_cores","Concluir",(420,386,680,431),principal=True)
        elif sobre == "galeria":
            self._galeria(desenho, interface)
        elif sobre == "demo":
            mapa = MAPAS[interface.mapa_galeria]
            desenho.text((20,10), mapa.nome, font=fonte(20,"titulo"), fill=TEXTO)
            desenho.text((20,41), mapa.aula, font=fonte(13), fill=ornamento)
            texto = "Ativar efeito" if interface.comparacao else "Ver versão neutra"
            self._botao(desenho, "comparar", texto, (362,17,546,57), principal=True)
            self._botao(desenho, "fechar_demo", "Voltar · Esc", (557,17,700,57))
        elif sobre == "fim_desafio":
            self._fim_desafio(desenho,tentativa)
        elif modo == "abertura":
            desenho.rounded_rectangle((7,7,712,144), 12, fill=(62,41,27), outline=ornamento, width=2)
            desenho.rounded_rectangle((14,14,705,137), 9, outline=(153,106,60), width=2)
            desenho.text((360,62), "Praça dos Dois Jogos", font=fonte(43,"titulo"),
                         anchor="mm", fill=OURO)
            texto = f"{MAPAS[ambiente].nome}  ·  Esc ou Enter pula"
            desenho.text((360,111), texto, font=fonte(15),
                         anchor="mm", fill=TEXTO)
        elif modo == "menu" and catalogo:
            self._desafios(desenho, album, interface.catalogo_damas)
        elif modo == "menu":
            self._inicio(desenho, interface, oponente, dificuldade, chuva)
        else:
            self._resultado(desenho, interface, partida)
        return self.imagem

    def _botao(self, desenho, codigo, texto, retangulo, **estilo):
        controle(desenho, retangulo, texto, **estilo)
        if estilo.get("ativo", True):
            self.botoes.append((retangulo, codigo))

    def _opcao(self, desenho, codigo, titulo, valor, x, ativo=True):
        retangulo = (x, 321, x+158, 378)
        desenho.rounded_rectangle(retangulo, 7, fill=SUPERFICIE if ativo else FUNDO, outline=BORDA)
        desenho.text((x+12, 330), titulo, font=fonte(12), fill=SUAVE if ativo else INATIVO)
        desenho.text((x+12, 348), valor, font=fonte(15, "forte"), fill=TEXTO if ativo else INATIVO)
        if ativo:
            desenho.line(((x+138, 352), (x+144, 357), (x+138, 362)), fill=OURO, width=2)
            self.botoes.append((retangulo, codigo))

    def _inicio(self, desenho, interface, oponente, dificuldade, chuva):
        desenho.text((31, 22), "Praça dos Dois Jogos", font=fonte(43, "titulo"), fill=TEXTO)
        desenho.text((32, 78), "Escolha o ambiente e o jogo", font=fonte(16), fill=SUAVE)
        self._botao(desenho,"galeria","Galeria de mapas e peças",(430,72,688,105),
                    principal=True, tamanho=15)
        self._botao(desenho,"apresentar_trabalho","Apresentar o trabalho",(430,22,688,63),principal=True,tamanho=16)
        mapa = interface.mapa
        desenho.rounded_rectangle((32,114,688,300), 8, fill=SUPERFICIE, outline=MAPAS[mapa].ornamento)
        previa = self.previas.get(mapa) or ilustracao(mapa)
        self.imagem.paste(ImageOps.fit(previa,(646,140)),(37,119))
        desenho.text((46,270),MAPAS[mapa].nome,font=fonte(16,"forte"),fill=TEXTO)

        maquina = oponente == "maquina"
        dificuldade_texto = "Estratégica" if dificuldade == "estrategica" else "Casual"
        self._opcao(desenho, "oponente", "Oponente", "Máquina" if maquina else "Dupla local", 32)
        self._opcao(desenho, "dificuldade", "Dificuldade",
                    dificuldade_texto if maquina else "Modo máquina", 198, ativo=maquina)
        self._opcao(desenho, "qualidade", "Qualidade", interface.qualidade.capitalize(), 364)
        self._opcao(desenho, "chuva", CLIMA[interface.mapa], "Ligada" if chuva else "Desligada", 530)
        salvo = getattr(interface, "salvo", None)
        novo = getattr(interface, "nova_escolha", None)
        for codigo, nome, x in (("iniciar_xadrez", "xadrez", 32), ("iniciar_damas", "damas", 366)):
            texto = "Confirmar novo jogo" if novo == codigo else f"Jogar {nome}"
            self._botao(desenho, codigo, texto, (x, 397, x+322, 445), tamanho=18)
        if salvo:
            jogo = "damas" if salvo[0].lado else "xadrez"
            self._botao(desenho, "continuar", f"Continuar · {jogo}", (32, 457, 354, 505),
                        principal=True, tamanho=18)
        x = 366 if salvo else 32
        self._botao(desenho, "catalogo", "Desafios", (x, 457, 688, 505),
                    principal=not salvo, tamanho=18)
        aviso = getattr(interface, "aviso_salvo", "")
        if novo:
            aviso = "Confirme para substituir as duas partidas salvas. Esc cancela."
        if aviso:
            desenho.text((32, 568), aviso, font=fonte(14), fill=OURO)
        self._botao(desenho,"rever_intro","Rever introdução",(32,520,354,557))
        self._botao(desenho,"ajustes_cinema","Preferências de cinemática",(366,520,688,557))

    def _desafios(self, desenho, album, damas):
        desenho.text((32, 20), "Desafios", font=fonte(39, "titulo"), fill=TEXTO)
        desenho.text((688, 48), f"{len(album)}/{len(DESAFIOS)} resolvidos",
                     font=fonte(15,"forte"), fill=OURO, anchor="ra")
        self._botao(desenho, "catalogo_xadrez", "Xadrez", (32,70,354,110), principal=not damas)
        self._botao(desenho, "catalogo_damas", "Damas brasileiras", (366,70,688,110), principal=damas)
        for indice, codigo in enumerate(catalogo(damas)):
            desafio = DESAFIOS[codigo]
            y = 126 + indice*63
            retangulo = (32, y, 688, y+57)
            desenho.rounded_rectangle(retangulo, 8, fill=SUPERFICIE, outline=BORDA)
            desenho.text((46, y+7), desafio.nome, font=fonte(18,"forte"), fill=TEXTO)
            desenho.text((46, y+32), desafio.objetivo, font=fonte(13), fill=SUAVE)
            desenho.text((553,y+20), desafio.nivel, anchor="ra", font=fonte(12), fill=OURO)
            if codigo in album:
                desenho.ellipse((560,y+17,582,y+39), fill=(139,84,44), outline=OURO, width=2)
                desenho.text((571,y+28), "✓", font=fonte(13,"simbolo"), fill=OURO, anchor="mm")
            self._botao(desenho,codigo,"Jogar",(592,y+9,675,y+48),principal=True)
        self._botao(desenho, "voltar_inicio", "Voltar ao início", (32,515,255,555))

    def _galeria(self, desenho, interface):
        desenho.text((32,17), "Galeria de ambientes", font=fonte(37,"titulo"), fill=TEXTO)
        pagina = interface.pagina_galeria
        total = (len(MAPAS)+MAPAS_POR_PAGINA-1)//MAPAS_POR_PAGINA
        if total > 1:
            self._botao(desenho,"pagina_galeria",f"Página {pagina+1}/{total}  ↔",(532,25,688,58))
        inicio = pagina*MAPAS_POR_PAGINA
        mapas = tuple(MAPAS.items())[inicio:inicio+MAPAS_POR_PAGINA]
        for i, (codigo, mapa) in enumerate(mapas):
            x,y = 32+(i%3)*223, 72+(i//3)*141
            extra = 38 if len(mapas) <= 3 else 0
            ativo = codigo == interface.mapa_galeria
            desenho.rounded_rectangle((x,y,x+210,y+131+extra), 7, fill=SUPERFICIE,
                                       outline=mapa.ornamento if ativo else BORDA,
                                       width=2 if ativo else 1)
            previa = self.previas.get(codigo)
            if previa:
                self.imagem.paste(ImageOps.fit(previa,(200,77+extra)),(x+5,y+5))
            else:
                desenho.rectangle((x+5,y+5,x+204,y+81+extra), fill=mapa.ceu_superior)
            desenho.text((x+9,y+87+extra),mapa.nome,font=fonte(13,"forte"),fill=TEXTO)
            desenho.text((x+9,y+109+extra),mapa.aula,font=fonte(10),fill=mapa.ornamento)
            self.botoes.append(((x,y,x+210,y+131+extra),f"galeria:{codigo}"))
        desenho.text((32,356), "Coleção de peças", font=fonte(20,"titulo"), fill=TEXTO)
        self._botao(desenho,"acabamento",ACABAMENTOS[interface.acabamento],(354,350,462,380))
        self._botao(desenho,"editar_cor","Personalizar cor",(476,350,687,380))
        for i in (0,1):
            face = self.previas_tabuleiros.get((interface.acabamento,i))
            if face is not None:
                self.imagem.paste(face,(271+38*i,352))
        self.botoes.append(((267,350,351,381),"acabamento"))
        for i, (codigo,(nome,paleta,metal,_)) in enumerate(COLECOES.items()):
            x = 32+i*223
            ativo = codigo==interface.colecao
            desenho.rounded_rectangle((x,386,x+210,465), 6,fill=SUPERFICIE,
                                       outline=OURO if ativo else BORDA,width=2 if ativo else 1)
            previa = self.previas_pecas.get(codigo)
            if previa is not None:
                self.imagem.paste(previa,(x+6,391))
            for j,cor in enumerate(paleta if previa is None else ()):
                tinta = tuple(round(c*255) for c in cor)
                base = tuple(round(c*255) for c in metal)
                desenho.text((x+29+j*39,413),"♟",font=fonte(29,"simbolo"),fill=tinta,anchor="mm")
                desenho.rectangle((x+17+j*39,430,x+40+j*39,432),fill=base)
            desenho.text((x+10,444),nome,font=fonte(13,"forte"),fill=TEXTO)
            self.botoes.append(((x,386,x+210,465),f"colecao:{codigo}"))
        self._botao(desenho,"aplicar_mapa","Aplicar ambiente",(32,485,243,527),principal=True)
        self._botao(desenho,"ver_efeito","Ver efeito",(255,485,465,527),
                    ativo=interface.mapa_galeria in MAPAS_COM_DEMO)
        self._botao(desenho,"fechar_galeria","Voltar",(478,485,688,527))

    def _fim_desafio(self, desenho, tentativa):
        sucesso = tentativa.estado=="Desafio resolvido"
        titulo = "Desafio concluído" if sucesso else "Objetivo não alcançado"
        cor = OURO if sucesso else (255,163,129)
        desenho.text((24,16),titulo,font=fonte(29,"titulo"),fill=cor)
        texto = tentativa.desafio.dica if tentativa.dica_visivel else tentativa.mensagem
        for i, linha in enumerate(linhas(texto,fonte(15),660)):
            desenho.text((24,64+i*19),linha,font=fonte(15),fill=TEXTO)
        codigo, rotulo = ("proximo_desafio","Próximo desafio") if sucesso else ("dica_desafio","Ver dica")
        self._botao(desenho,codigo,rotulo,(24,114,236,153),principal=True)
        self._botao(desenho,"repetir_desafio","Tentar novamente",(249,114,471,153))
        self._botao(desenho,"sair_desafio","Voltar ao catálogo",(484,114,696,153))

    def _resultado(self, desenho, interface, partida):
        jogo = "Damas brasileiras" if interface.sessao.lado else "Xadrez"
        desenho.text((32, 28), f"{jogo} · Fim da partida", font=fonte(15, "forte"), fill=OURO)
        for i, linha in enumerate(linhas(partida.resultado, fonte(34, "titulo"), 648)):
            desenho.text((31, 57+i*40), linha, font=fonte(34, "titulo"), fill=TEXTO)
        total = len(partida.historico)
        descricao = "1 lance jogado" if total == 1 else f"{total} lances jogados"
        desenho.text((32, 146), descricao, font=fonte(15), fill=SUAVE)
        self._botao(desenho, "revanche", "Revanche", (32, 184, 354, 233), principal=True, tamanho=18)
        self._botao(desenho, "outro_jogo", "Trocar de jogo", (366, 184, 688, 233), tamanho=18)
        if total:
            self._botao(desenho, "revisar", "Rever lances", (32, 252, 354, 296))
            self._botao(desenho, "observar", "Continuar observando", (366, 252, 688, 296))
        else:
            self._botao(desenho, "observar", "Continuar observando", (32, 252, 688, 296))

    @staticmethod
    def _atalhos(desenho, y, atalhos):
        x = 32
        for rotulo, acao in atalhos:
            x += tecla(desenho, x, y, rotulo) + 7
            desenho.text((x, y+2), acao, font=fonte(13), fill=SUAVE)
            x += round(fonte(13).getlength(acao)) + 22

    def retangulo(self, largura, altura):
        largura_imagem, altura_imagem = self.imagem.size
        if self.posicao=="lateral":
            inicio=round(largura*.66)
            return inicio,0,largura-inicio,altura
        fator = max(0, min(1, (largura-48)/largura_imagem, (altura-40)/altura_imagem))
        w, h = largura_imagem*fator, altura_imagem*fator
        y = {"alto":16, "baixo":altura-h-16}.get(self.posicao,(altura-h)/2)
        return (largura-w)/2, y, w, h

    def clicar(self, x, y, largura, altura):
        if self.imagem is None:
            return None
        a, b, w, h = self.retangulo(largura, altura)
        if w <= 0 or h <= 0 or not (a <= x <= a+w and b <= y <= b+h):
            return None
        px = (x-a)*self.imagem.width/w
        py = (y-b)*self.imagem.height/h
        for (x1, y1, x2, y2), codigo in self.botoes:
            if x1 <= px <= x2 and y1 <= py <= y2:
                return codigo
        return None
