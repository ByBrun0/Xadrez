"""Pranchas da galeria, validação de seed/LOD e FPS reais dos oito mapas."""
import argparse
import json
from pathlib import Path
from time import perf_counter

import glfw
import numpy as np
from OpenGL.GL import glFinish, glGetString, GL_RENDERER
from PIL import Image, ImageDraw

from galerias.galeria_ceu import GaleriaCeu
from graficos.celeste import MODELOS
from graficos.estilo_ui import fonte
from graficos.mapas import MAPAS
from verificadores.verificar_vegetacao import quadro
from main import criar_janela

PASTA = Path(__file__).resolve().parents[1]/"validacao"/"ceu"


def medir(desenhar,quadros):
    for i in range(6):
        desenhar(i)
    glFinish()
    inicio = perf_counter()
    for i in range(quadros):
        desenhar(i)
    glFinish()
    return round(quadros/(perf_counter()-inicio),1)


def galeria(w):
    g = GaleriaCeu(w)
    registros = []
    resumo = Image.new("RGB",(5*210,5*180),"#101725")
    try:
        for i,m in enumerate(MODELOS):
            g.indice,g.seed,g.lod = i,1,False
            g.selecionar()
            tris = g.gpu.triangulos
            prancha = Image.new("RGB",(3*480,508),"#101725")
            for j,(a,b) in enumerate(((.25,.32),(2.36,.81),(4.51,-.24))):
                if m.tipo=="galaxia" and j==0: b=.85
                g.camera.angulo,g.camera.inclinacao = a,b
                g.tempo = .64+.51*j
                g.desenhar(480,480)
                im = quadro(480,480)
                fundo = np.round(np.array(m.fundo)*255)
                assert np.any(np.abs(np.asarray(im)-fundo)>12), (m.nome,j)
                prancha.paste(im,(480*j,0))
                if j==0:
                    x,y = i%5*210,i//5*180
                    resumo.paste(im.resize((157,157),Image.Resampling.LANCZOS),(x+26,y))
                    ImageDraw.Draw(resumo).text((x+105,y+157),m.nome,anchor="mt",font=fonte(13),fill="white")
            ImageDraw.Draw(prancha).text((12,486),f"{m.nome}    ·    seed 1    ·    azimutes 14°, 135° e 258°",font=fonte(14),fill="white")
            prancha.save(PASTA/f"{m.tipo}.jpg",quality=93)
            g.camera.angulo,g.camera.inclinacao = .25,.32
            def frame(k):
                g.tempo = .55+k/60
                g.desenhar(1100,800)
            fps = medir(frame,60)
            g.tempo = .74
            g.desenhar(480,480)
            original = np.asarray(quadro(480,480))
            g.seed = 8
            g.selecionar()
            g.desenhar(480,480)
            assert np.any(np.asarray(quadro(480,480))!=original), m.tipo
            g.lod = True
            g.selecionar()
            g.desenhar(480,480)
            quadro(480,480)
            g.seed = 1
            g.selecionar()
            fps_lod = medir(frame,60)
            registros.append(dict(tipo=m.tipo,triangulos=tris,lod=g.gpu.triangulos,fps=fps,fps_lod=fps_lod))
        resumo.save(PASTA/"previa.jpg",quality=93)
        (PASTA/"catalogo.json").write_text(json.dumps(registros,indent=2),encoding="utf8")
    finally:
        g.gpu.liberar()


def mapas(w,pasta=PASTA):
    from graficos.camera import Camera
    from graficos.cena import Cena
    from jogo.interface import Interface
    cena = Cena()
    try:
        ui = Interface(w,Camera())
        ui.cursor = (10,100)
        ui.qualidade = "normal"
        for _ in range(80): ui.atualizar(.02)
        fps = {}
        for tema in MAPAS:
            ui.mapa = tema
            def frame(i):
                ui.atualizar(.016)
                cena.desenhar(1100,800,ui,i*.016)
            fps[tema] = medir(frame,100)
        dados = dict(gpu=glGetString(GL_RENDERER).decode(),resolucao=[1100,800],perfil="normal",fps=fps)
        (pasta/"desempenho.json").write_text(json.dumps(dados,indent=2),encoding="utf8")
    finally:
        cena.liberar()


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--somente",choices=("galeria","mapas"))
    args = parser.parse_args()
    PASTA.mkdir(parents=True,exist_ok=True)
    w = criar_janela(False)
    try:
        glfw.swap_interval(0)
        if args.somente!="mapas": galeria(w)
        if args.somente!="galeria": mapas(w)
    finally:
        glfw.terminate()
