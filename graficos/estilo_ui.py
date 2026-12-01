"""Paleta, tipografia e desenho 2D compartilhados pelas telas do jogo."""
from functools import lru_cache

from PIL import Image, ImageDraw, ImageFont

FUNDO = (19, 32, 28)
FUNDO_ESCURO = (13, 24, 21)
SUPERFICIE = (29, 49, 41)
BORDA = (56, 82, 69)
TEXTO = (246, 238, 219)
SUAVE = (168, 188, 175)
OURO = (226, 186, 115)
INATIVO = (121, 139, 129)


@lru_cache(maxsize=48)
def fonte(tamanho, estilo="texto"):
    arquivos = {
        "texto": ("C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"),
        "forte": ("C:/Windows/Fonts/segoeuib.ttf", "DejaVuSans-Bold.ttf"),
        "titulo": ("C:/Windows/Fonts/cambria.ttc", "DejaVuSerif.ttf"),
        "simbolo": ("C:/Windows/Fonts/seguisym.ttf", "DejaVuSans.ttf"),
    }
    for caminho in arquivos[estilo]:
        try:
            return ImageFont.truetype(caminho, tamanho)
        except OSError:
            continue
    return ImageFont.load_default(size=tamanho)


@lru_cache(maxsize=16)
def _fundo(largura, altura):
    imagem = Image.new("RGB", (largura, altura))
    desenho = ImageDraw.Draw(imagem)
    for y in range(altura):
        proporcao = y / max(1, altura - 1)
        cor = tuple(round(a + (b - a) * proporcao) for a, b in zip(FUNDO, FUNDO_ESCURO))
        desenho.line((0, y, largura - 1, y), fill=cor)
    return imagem


def fundo(largura, altura):
    return _fundo(largura, altura).copy()


def linhas(texto, tipografia, largura, limite=2):
    """Quebra pelo espaço visual, preservando os acentos e os atalhos."""
    palavras = texto.split()
    resultado = []
    atual = ""
    for palavra in palavras:
        candidata = f"{atual} {palavra}" if atual else palavra
        if atual and tipografia.getlength(candidata) > largura:
            resultado.append(atual)
            atual = palavra
        else:
            atual = candidata
    if atual:
        resultado.append(atual)
    if len(resultado) > limite:
        resultado = resultado[:limite]
        ultima = resultado[-1]
        while ultima and tipografia.getlength(ultima + "…") > largura:
            ultima = ultima[:-1]
        resultado[-1] = ultima.rstrip() + "…"
    return resultado


def controle(desenho, retangulo, texto, *, principal=False, ativo=True, tamanho=15):
    x1, y1, x2, y2 = retangulo
    preenchimento = OURO if principal and ativo else SUPERFICIE if ativo else FUNDO
    borda = OURO if principal and ativo else BORDA
    cor = FUNDO_ESCURO if principal and ativo else TEXTO if ativo else INATIVO
    desenho.rounded_rectangle(retangulo, radius=7, fill=preenchimento, outline=borda)
    desenho.text(((x1 + x2) / 2, (y1 + y2) / 2), texto,
                 font=fonte(tamanho, "forte"), fill=cor, anchor="mm")


def tecla(desenho, x, y, rotulo):
    letra = fonte(11, "forte")
    largura = max(22, round(letra.getlength(rotulo)) + 10)
    desenho.rounded_rectangle((x, y, x + largura, y + 20), radius=4,
                               fill=SUPERFICIE, outline=BORDA)
    desenho.text((x + largura / 2, y + 10), rotulo, font=letra, fill=OURO, anchor="mm")
    return largura
