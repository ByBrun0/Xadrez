"""Capturas e medição da integração dos quatro mapas da Fase 4."""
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
from jogo.interface import Interface
from main import criar_janela
from verificadores.verificar_ceu import medir
from verificadores.verificar_vegetacao import quadro

PASTA = Path(__file__).resolve().parents[1]/"validacao"


def verificar(janela,tema):
    pasta=PASTA/(tema+"_fase4")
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
        vistas={"mares":((25,23,-48),1.2,.24,73),"lanternas":((-17,2,8),2.5,.23,24),"ventos":((-45,14,-55),2.55,.24,42),"orbitas":((-36,22,-80),.25,.23,55)}
        foco,a,b,d=vistas[tema]
        foto(foco,a,b,d,13,tema=="mares").save(pasta/"detalhe.jpg",quality=93)
        motivos={
            "mares":[("recife",(14,-4,-11),.6,.56,14),("baleia",(-32,-3,-1),-.8,.24,19),("onda",(0,1,35),.5,.27,33)],
            "lanternas":[("barcos",(17,1,-8),1.2,.45,17),("cidade",(0,4,72),3.1,.17,49)],
            "ventos":[("queda",(-10,-11,9),-2.8,.13,25),("arco",(18,12,49),2.6,.12,36)],
            "orbitas":[("estacao",(29,12,8),1.4,.3,27),("aneis",(39,12,-42),1.8,.21,38)]}
        for nome,foco,a,b,d in motivos[tema]:
            foto(foco,a,b,d,13).save(pasta/f"{nome}.jpg",quality=93)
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
        (pasta/"desempenho.json").write_text(json.dumps(dados,indent=2),encoding="utf8")
    finally:
        cena.liberar()


if __name__ == "__main__":
    PASTA.mkdir(parents=True,exist_ok=True)
    janela = criar_janela(False)
    try:
        glfw.swap_interval(0)
        for tema in (sys.argv[1:] or ("mares","lanternas","ventos","orbitas")):
            verificar(janela,tema)
    finally:
        glfw.terminate()
