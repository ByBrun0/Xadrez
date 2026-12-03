from math import floor

from PIL import Image, ImageDraw, ImageFont

from jogo.configuracao import PLANO, CENTRO_TABULEIRO, BRONZE
from .malhas import Malha, caixa, chanfrada, translacao, rotacao


def centro(casa):
    return 3.5-casa%8, casa//8-3.5


def casa_em(x,z):
    coluna, linha = floor(4-x), floor(z+4)
    if 0 <= linha < 8 and 0 <= coluna < 8:
        return linha*8+coluna
    return None


def fonte(tamanho):
    for nome in ("C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(nome,tamanho)
        except OSError:
            pass
    return ImageFont.load_default(size=tamanho)


ACABAMENTOS = {"classico":"Clássico","marchetaria":"Marchetaria","esmaltado":"Esmaltado"}


def textura_face(damas=False, contraste=False, acabamento="classico"):
    fundo = {"classico":(53,32,21),"marchetaria":(63,37,29),"esmaltado":(19,43,61)}[acabamento]
    imagem = Image.new("RGB",(1024,1024),fundo)
    desenho = ImageDraw.Draw(imagem)
    desenho.rounded_rectangle((8,8,1016,1016),radius=32,outline=(174,125,65),width=4)
    desenho.rounded_rectangle((18,18,1006,1006),radius=24,outline=(97,65,39),width=2)
    desenho.rectangle((61,61,963,963),outline=(198,151,83),width=3)
    cores = ((31,76,61),(221,220,187)) if damas else ((88,50,34),(230,211,176))
    if acabamento=="marchetaria":
        cores = ((52,66,47),(229,200,140)) if damas else ((93,44,30),(245,212,168))
        for i in range(38,990,30):
            for linha in (22,1002):
                desenho.polygon(((i-5,linha),(i,linha-5),(i+5,linha),(i,linha+5)),
                                fill=(189,131,74))
    elif acabamento=="esmaltado":
        cores = ((26,74,84),(214,232,223)) if damas else ((37,56,77),(221,229,237))
    if contraste:
        cores = ((13,51,38) if damas else (57,28,17), (255,244,215))
    # UV da face corresponde ao eixo x/z do mundo.
    for linha in range(8):
        for coluna in range(8):
            x, y = 64+coluna*112,64+linha*112
            cor = cores[(linha+coluna)%2]
            desenho.rectangle((x,y,x+112,y+112), fill=cor)
            # Traços sutis de madeira, sem substituir a leitura das casas.
            for faixa in range(0 if contraste else (3 if acabamento=="esmaltado" else 12)):
                yy = y + faixa*9
                tom = tuple(max(0,c-(3+faixa%3)) for c in cor)
                if acabamento=="marchetaria":
                    desenho.line((x+faixa*9,y,x,y+faixa*9),fill=tom)
                    desenho.line((x+111,y+faixa*9,x+faixa*9,y+111),fill=tom)
                else:
                    desenho.line((x,yy,x+111,yy+2),fill=tom,width=1)
            desenho.line((x,y,x+111,y),fill=tuple(min(255,c+7) for c in cor))
    for x in (35,989):
        for y in (35,989):
            desenho.polygon(((x,y-13),(x+13,y),(x,y+13),(x-13,y)),
                            outline=(205,161,87),fill=(104,69,44))
            desenho.ellipse((x-4,y-4,x+4,y+4),fill=(224,185,112))
    letra = fonte(32 if contraste else 23)
    tinta = (255,244,215) if contraste else (219,180,118)
    for i in range(8):
        # x do mundo cresce para a esquerda do jogador branco.
        desenho.text((120+i*112,32),"hgfedcba"[i],font=letra,fill=tinta,anchor="mm")
        desenho.text((32,120+i*112),str(8-i),font=letra,fill=tinta,anchor="mm")
        desenho.text((120+i*112,992),"hgfedcba"[i],font=letra,fill=tinta,anchor="mm")
        desenho.text((992,120+i*112),str(8-i),font=letra,fill=tinta,anchor="mm")
    return imagem


def cantos_casa():
    malha = Malha()
    for x in (-1, 1):
        for z in (-1, 1):
            malha.quad(((x*.46,0,z*.46),(x*.32,0,z*.46),
                        (x*.32,0,z*.425),(x*.46,0,z*.425)), (0,1,0))
            malha.quad(((x*.46,0,z*.425),(x*.425,0,z*.425),
                        (x*.425,0,z*.32),(x*.46,0,z*.32)), (0,1,0))
    return malha


def criar():
    corpo = chanfrada(9.15,0.32,9.15,0.20)
    detalhes = Malha()
    for x in (-4.50,4.50):
        detalhes.juntar(caixa(0.035,0.22,8.6),translacao(x,0,0))
    for z in (-4.50,4.50):
        detalhes.juntar(caixa(8.6,0.22,0.035),translacao(0,0,z))
    face = Malha()
    # A área interna de 8x8 ocupa 896/1024 da textura.
    tamanho = 4*1024/896
    face.quad(((-tamanho,0.18,-tamanho),(-tamanho,0.18,tamanho),
               (tamanho,0.18,tamanho),(tamanho,0.18,-tamanho)),
              (0,1,0),uvs=((0,0),(0,1),(1,1),(1,0)))
    alca = Malha()
    for centro_z in (-3,3):
        for z in (-0.62,0.62):
            alca.juntar(caixa(0.48,0.13,0.12),translacao(4.76,0,z+centro_z))
        alca.juntar(caixa(0.13,0.13,1.35),translacao(4.99,0,centro_z))
    return corpo, detalhes, face, alca
