"""Capturas e medição da integração do Faroeste e do Deserto."""
import json
import sys
from math import pi
from pathlib import Path
from statistics import median

import glfw
from OpenGL.GL import GL_NO_ERROR, GL_RENDERER, glGetError, glGetString
from PIL import Image

from graficos.camera import Camera
from graficos.cena import Cena
from graficos.escala_mundo import METROS_POR_UNIDADE
from jogo.interface import Interface
from main import criar_janela
from verificadores.verificar_ceu import medir
from verificadores.verificar_vegetacao import quadro

PASTA = Path(__file__).resolve().parents[1]/"validacao"


def verificar(janela,tema):
    pasta=PASTA/(tema+"_fase3")
    pasta.mkdir(exist_ok=True,parents=True)
    cena = Cena()
    try:
        ui = Interface(janela,Camera())
        ui.mapa = tema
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
            painel.save(pasta/f"orbita-{metade+1}.jpg",quality=93)
        detalhes = {
            "faroeste": (("rua",(-31,3,-15),1.85,.17,26,1),("trem",(-20,.9,0),.92,.26,22,0),
                         ("curral",(13,0,17),-.75,.15,13,3),("tumbleweed",(0,-2,-14),2.8,.16,6,0),
                         ("cidade",(8,1,49),3.35,.28,44,4)),
            "deserto": (("oasis",(-16,-2,-5.4),-.72,.42,20,4),("caravana",(0,0,34),.36,.16,28,8),
                        ("ruinas",(11,1,-8),.7,.23,18,4),("inscricoes",(10,1,10),-2.4,.22,12,3),
                        ("miragem",(-42,-1.95,9),1.3,.10,26,4),("piramides",(48,13,81),-2.7,.17,94,6))
        }
        for nome,foco,a,b,d,t in detalhes[tema]:
            foto(foco,a,b,d,t).save(pasta/f"{nome}.jpg",quality=94)
        if tema=="deserto":
            painel = Image.new("RGB",(1320,320))
            for i,q in enumerate(("baixa","normal","alta")):
                ui.qualidade=q
                im=foto((-13,-1,-3),-1.12,.55,31,7)
                painel.paste(im.resize((440,320)),(440*i,0))
            painel.save(pasta/"perfis.jpg",quality=93)
            foto((0,0,0),2.55,.43,27,12,True).save(pasta/"tempestade.jpg",quality=93)
        ui.qualidade="normal"
        ui.chuva = False
        ui.virar()
        for _ in range(220):
            ui.atualizar(.02)
        assert ui.sessao.lado == 1
        foto((0,0,0),3.52,.62,20,14).save(pasta/"damas.jpg",quality=93)
        ui.virar()
        for _ in range(220):
            ui.atualizar(.02)
        ui.camera.restaurar()
        ui.camera.atualizar(2)
        fps = {}
        amostras = {}
        for qualidade in ("baixa","normal","alta"):
            ui.qualidade = qualidade
            def frame(i):
                ui.atualizar(.016)
                cena.desenhar(1100,800,ui,8+i*.016)
            amostras[qualidade] = [medir(frame,100) for _ in range(3)]
            fps[qualidade] = median(amostras[qualidade])
        dados = dict(gpu=glGetString(GL_RENDERER).decode(),resolucao=[1100,800],fps=fps,amostras=amostras)
        if tema=="faroeste":
            dados["folga_minima_trem_m"]=min(cena.aridos[tema].folgas_trilho)*METROS_POR_UNIDADE
        (pasta/"desempenho.json").write_text(json.dumps(dados,indent=2),encoding="utf8")
    finally:
        cena.liberar()


if __name__ == "__main__":
    PASTA.mkdir(parents=True,exist_ok=True)
    janela = criar_janela(False)
    try:
        glfw.swap_interval(0)
        for tema in (sys.argv[1:] or ("faroeste","deserto")):
            verificar(janela,tema)
    finally:
        glfw.terminate()
