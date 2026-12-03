"""Capturas e medição da integração da Floresta · Jungle."""
import json
from math import pi
from pathlib import Path

import glfw
from OpenGL.GL import GL_NO_ERROR, GL_RENDERER, glGetError, glGetString
from PIL import Image

from graficos.camera import Camera
from graficos.cena import Cena
from jogo.interface import Interface
from main import criar_janela
from verificadores.verificar_ceu import medir
from verificadores.verificar_vegetacao import quadro

PASTA = Path(__file__).resolve().parents[1]/"validacao"/"floresta_fase3"


def verificar(janela):
    cena = Cena()
    try:
        ui = Interface(janela,Camera())
        ui.mapa = "floresta"
        ui.qualidade = "normal"
        for _ in range(80):
            ui.atualizar(.02)

        def foto(foco,angulo,inclinacao,distancia,t,chuva=False):
            camera = ui.camera
            camera.foco = foco
            camera.angulo = angulo
            camera.inclinacao = camera.alvo_inclinacao = inclinacao
            camera.distancia = camera.alvo_distancia = distancia
            ui.chuva = chuva
            cena.desenhar(1100,800,ui,t,somente_cena=True)
            assert glGetError() == GL_NO_ERROR
            return quadro(1100,800)

        for metade in range(2):
            painel = Image.new("RGB",(1100,800))
            for i in range(4):
                imagem = foto((0,0,0),(4*metade+i)*pi/4,.34,26,7.)
                painel.paste(imagem.resize((550,400),Image.Resampling.LANCZOS),(i%2*550,i//2*400))
            painel.save(PASTA/f"orbita-{metade+1}.jpg",quality=93)
        for nome,foco,a,b,d in (("rio",(20,-2,0),.07,.22,24),
                                ("macaco",(-7.32,3.2,-7.5),2.0,.09,6.2),
                                ("sub-bosque",(-12,-1.5,-8),-2.75,.24,13),
                                ("luz",(-13,1.3,-10),3.1,.08,14),
                                ("vaga-lumes",(-9,-1.75,4),-1.75,.15,8)):
            foto(foco,a,b,d,8).save(PASTA/f"{nome}.jpg",quality=94)
        foto((0,0,0),2.55,.41,23,12,True).save(PASTA/"chuva.jpg",quality=93)
        ui.chuva = False
        ui.virar()
        for _ in range(220):
            ui.atualizar(.02)
        assert ui.sessao.lado == 1
        foto((0,0,0),3.52,.62,20,14).save(PASTA/"damas.jpg",quality=93)
        ui.virar()
        for _ in range(220):
            ui.atualizar(.02)
        ui.camera.restaurar()
        ui.camera.atualizar(2)
        fps = {}
        for qualidade in ("baixa","normal","alta"):
            ui.qualidade = qualidade
            def frame(i):
                ui.atualizar(.016)
                cena.desenhar(1100,800,ui,8+i*.016)
            fps[qualidade] = medir(frame,100)
        dados = dict(gpu=glGetString(GL_RENDERER).decode(),resolucao=[1100,800],fps=fps)
        (PASTA/"desempenho.json").write_text(json.dumps(dados,indent=2),encoding="utf8")
    finally:
        cena.liberar()


if __name__ == "__main__":
    PASTA.mkdir(parents=True,exist_ok=True)
    janela = criar_janela(False)
    try:
        glfw.swap_interval(0)
        verificar(janela)
    finally:
        glfw.terminate()
