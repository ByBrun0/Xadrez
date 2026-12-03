"""Capturas e medição reproduzível da revisão visual, sem usar a partida salva."""
import argparse
import json
from math import ceil, tau
from pathlib import Path
from statistics import median
from time import perf_counter

import glfw
from OpenGL.GL import GL_RENDERER, GL_RGB, GL_UNSIGNED_BYTE, glFinish, glGetString, glReadPixels
from PIL import Image, ImageDraw

from jogo.cinematica import ROTEIRO, ajustar_camera
from jogo.configuracao import QUALIDADES
from graficos.camera import Camera
from graficos.cena import Cena
from graficos.colecoes import COLECOES
from graficos.mapas import MAPAS
from jogo.interface import Interface
from main import criar_janela


LARGURA, ALTURA = 1100, 800


def captura():
    pixels = glReadPixels(0,0,LARGURA,ALTURA,GL_RGB,GL_UNSIGNED_BYTE)
    return Image.frombytes("RGB",(LARGURA,ALTURA),pixels).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def medir(desenhar, quadros):
    for i in range(4):
        desenhar(i)
    glFinish()
    amostras = []
    for i in range(quadros):
        inicio = perf_counter()
        desenhar(i)
        glFinish()
        amostras.append((perf_counter()-inicio)*1000)
    central = median(amostras)
    return {"mediana_ms":round(central,2),
            "p95_ms":round(sorted(amostras)[ceil(quadros*.95)-1],2),
            "fps_equivalente":round(1000/central,1)}


def prancha_mapa(cena,ui,tema,pasta):
    base = Image.new("RGB",(1100,600))
    posicoes = [(i*tau/8,.56,30,(0,0,0)) for i in range(8)]
    posicoes.extend(((3.37,.78,19.3,(0,0,0)),(.23,.78,19.3,(0,0,0)),
                     MAPAS[tema].vista,(3.2,.46,31,(0,0,0))))
    for i, vista in enumerate(posicoes):
        ui.sessao.lado = int(i==9)
        ajustar_camera(ui.camera,vista)
        if i==11:
            ui.camera.olhar = (0.,.06)
        cena.desenhar(LARGURA,ALTURA,ui,4.6,somente_cena=True)
        largura = 275
        base.paste(captura().resize((largura,200),Image.Resampling.LANCZOS),
                   (i%4*largura,i//4*200))
    ui.camera.olhar = None
    base.save(pasta/f"{tema}-360.png")


def executar(pasta,quadros):
    pasta.mkdir(parents=True,exist_ok=True)
    janela = criar_janela(False)
    cena = None
    try:
        ui = Interface(janela,Camera(),apresentar=True)
        ui.preferencias_cinema["som_cinema"] = False
        cena = Cena()
        dados = {"gpu":glGetString(GL_RENDERER).decode(),"resolucao":[LARGURA,ALTURA],
                 "quadros_por_caso":quadros,"jogo":{},"intro":{}}
        for tema in MAPAS:
            ui.mapa = tema
            ui.apresentacao.modo = "jogo"
            ui.colecao,ui.qualidade = "madeira","normal"
            prancha_mapa(cena,ui,tema,pasta)
            dados["jogo"][tema] = {}
            for qualidade in QUALIDADES:
                ui.qualidade = qualidade
                dados["jogo"][tema][qualidade] = {}
                for colecao in COLECOES:
                    ui.colecao = colecao
                    desempenho = {}
                    for lado,nome in ((0,"xadrez"),(1,"damas")):
                        ui.sessao.lado = lado
                        ui.camera.restaurar()
                        ui.camera.atualizar(2)
                        desempenho[nome] = medir(
                            lambda i:cena.desenhar(LARGURA,ALTURA,ui,4+i/45),quadros)
                    dados["jogo"][tema][qualidade][colecao] = desempenho
            print("Mapa medido:",tema,flush=True)
        ui.apresentacao.modo = "menu"
        ui.colecao,ui.qualidade = "madeira","normal"
        ui.abrir_intro()
        for i,tema in enumerate(ROTEIRO):
            ui.cinema.tempo = 5*i+2.4
            ui.cinema.atualizar(0,ui.camera)
            dados["intro"][tema] = medir(lambda n:cena.desenhar(LARGURA,ALTURA,ui,n/45),quadros)
            captura().save(pasta/f"intro-{tema}.png")
        ui.encerrar_cinema()
        ui.apresentacao.modo = "jogo"
        ui.mapa,ui.qualidade = "dia","normal"
        prancha = Image.new("RGB",(960,480))
        marca = ImageDraw.Draw(prancha)
        for i,colecao in enumerate(COLECOES):
            ui.colecao = colecao
            for lado in (0,1):
                ui.sessao.lado = lado
                ui.camera.restaurar()
                ui.camera.atualizar(2)
                cena.desenhar(LARGURA,ALTURA,ui,1,somente_cena=True)
                prancha.paste(captura().resize((320,232),Image.Resampling.LANCZOS),(i*320,lado*240))
                marca.text((8+i*320,12+lado*240),COLECOES[colecao][0],fill="white")
        prancha.save(pasta/"colecoes.png")
        (pasta/"medicoes.json").write_text(json.dumps(dados,indent=2,ensure_ascii=False),encoding="utf-8")
    finally:
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta",type=Path)
    parser.add_argument("--quadros",type=int,default=16)
    args = parser.parse_args()
    executar(args.pasta,max(4,args.quadros))
