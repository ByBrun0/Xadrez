"""Reproduz pranchas e medição da vegetação no framebuffer OpenGL."""
from pathlib import Path
from math import tau
import json
from time import perf_counter

import glfw
from PIL import Image, ImageDraw
from OpenGL.GL import (GL_RGB, GL_UNSIGNED_BYTE, GL_RENDERER, GL_NO_ERROR,
                       glFinish,glReadPixels,glGetString,glGetError)

from galerias.galeria_vegetacao import Galeria
from graficos.estilo_ui import fonte
from jogo.configuracao import PLANO
from graficos.camera import Camera
from graficos.bosque import plantio
from graficos.cena import Cena
from graficos.mapas import MAPAS
from graficos.vegetacao import MODELOS, ARVORES, criar_modelo
from jogo.interface import Interface
from main import criar_janela

PASTA = Path(__file__).resolve().parents[1]/"validacao"/"vegetacao"


def quadro(w,h):
    assert glGetError()==GL_NO_ERROR
    dados = glReadPixels(0,0,w,h,GL_RGB,GL_UNSIGNED_BYTE)
    return Image.frombytes("RGB",(w,h),dados).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def prancha(nome,fotos,legenda):
    largura,altura = fotos[0].size
    im = Image.new("RGB",(largura*len(fotos),altura+25),"#263034")
    for i,foto in enumerate(fotos):
        im.paste(foto,(i*largura,0))
    ImageDraw.Draw(im).text((12,altura+5),legenda,fill="white")
    im.save(PASTA/nome,quality=91)


def galeria(w):
    g = Galeria(w)
    try:
        catalogo = []
        for i,nome in enumerate(MODELOS):
            g.indice = i
            g.selecionar()
            fotos = []
            for j,(a,h) in enumerate(((.3,.21),(2.4,.49),(4.6,-.21))):
                g.camera.angulo,g.camera.inclinacao = a,h
                g.tempo,g.forca = .42+j*.73,2.
                g.desenhar(480,480)
                fotos.append(quadro(480,480))
            arquivo = f"modelo-{i+1:02}.jpg"
            prancha(arquivo,fotos,f"{nome}   |   seed 1   |   vento forte   |   17 / 138 / 264 graus")
            lod = len(criar_modelo(nome,1,True).vertices)//3 if nome in ARVORES else None
            catalogo.append(dict(nome=nome,triangulos=g.recurso[2]//3,lod=lod,captura=arquivo))
        resumo = Image.new("RGB",(5*188,((len(catalogo)+4)//5)*172),"#263034")
        caneta = ImageDraw.Draw(resumo)
        for i,item in enumerate(catalogo):
            with Image.open(PASTA/item["captura"]) as im:
                miniatura = im.crop((0,0,480,480)).resize((150,150),Image.Resampling.LANCZOS)
            x,y = i%5*188,i//5*172
            resumo.paste(miniatura,(x+19,y))
            caneta.text((x+94,y+147),item["nome"],anchor="mt",font=fonte(13),fill="white")
        resumo.save(PASTA/"previa.jpg",quality=91)
        (PASTA/"catalogo.json").write_text(json.dumps(catalogo,ensure_ascii=False,indent=2),encoding="utf8")
    finally:
        g.gpu.liberar()


def mapas(w):
    cena = Cena()
    ui = Interface(w,Camera())
    ui.cursor = (10,100)
    ui.qualidade = "normal"
    for _ in range(80):
        ui.atualizar(.02)
    resultado = {"gpu":glGetString(GL_RENDERER).decode(),"resolucao":[1100,800],"fps":{}}
    try:
        for tema in MAPAS:
            ui.mapa,ui.chuva = tema,False
            ui.camera.restaurar()
            ui.camera.atualizar(2.)
            for i in range(5):
                cena.desenhar(1100,800,ui,i*.016)
            glFinish()
            inicio = perf_counter()
            for i in range(100):
                ui.atualizar(.016)
                cena.desenhar(1100,800,ui,i*.016)
            glFinish()
            resultado["fps"][tema] = round(100/(perf_counter()-inicio),1)
            if tema in ("dia","floresta","ventos","deserto"):
                fotos = []
                for i in range(8):
                    ui.camera.angulo = tau*i/8
                    ui.camera.inclinacao = .35
                    ui.camera.distancia = 28
                    ui.chuva = i%2==1
                    cena.desenhar(1100,800,ui,1.2+i*.4)
                    fotos.append(quadro(1100,800).resize((385,280),Image.Resampling.LANCZOS))
                for j in range(2):
                    prancha(f"mapa-{tema}-{j+1}.jpg",fotos[j*4:j*4+4],
                            f"{MAPAS[tema].nome}   |   orbita {180*j} a {180*j+135} graus   |   chuva alternada")
                matriz = next(iter(plantio(tema)))[3]
                ui.camera.foco = matriz[:3,3].copy()
                ui.camera.foco[1] += matriz[1,1]*.48-PLANO
                ui.camera.distancia = matriz[1,1]*2.1
                ui.chuva = True
                fotos = []
                for i in range(3):
                    ui.camera.angulo = 1.2
                    ui.camera.inclinacao = .18
                    cena.desenhar(1100,800,ui,.5+i*1.27, somente_cena=True)
                    fotos.append(quadro(1100,800).resize((495,360),Image.Resampling.LANCZOS))
                prancha(f"vento-{tema}.jpg",fotos,f"{MAPAS[tema].nome}   |   chuva e rajada   |   0,50 / 1,77 / 3,04 s")
        (PASTA/"desempenho.json").write_text(json.dumps(resultado,indent=2),encoding="utf8")
    finally:
        cena.liberar()


if __name__=="__main__":
    import sys
    PASTA.mkdir(parents=True,exist_ok=True)
    janela = criar_janela(False)
    try:
        glfw.swap_interval(0)
        if "--mapas" not in sys.argv:
            galeria(janela)
        if "--galeria" not in sys.argv:
            mapas(janela)
    finally:
        glfw.terminate()
