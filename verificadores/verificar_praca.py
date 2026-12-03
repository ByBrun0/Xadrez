"""Capturas de órbita e iluminação e medição da Praça integrada."""
from math import pi
from pathlib import Path
import json
import glfw
from OpenGL.GL import glGetString,GL_RENDERER
from PIL import Image
from graficos.camera import Camera
from graficos.cena import Cena
from jogo.interface import Interface
from main import criar_janela
from verificadores.verificar_vegetacao import quadro
from verificadores.verificar_ceu import medir

PASTA=Path(__file__).resolve().parents[1]/"validacao"/"praca_fase3"


def verificar(w):
    cena=Cena()
    try:
        ui=Interface(w,Camera())
        ui.mapa="dia"
        ui.qualidade="normal"
        ui.cursor=(10,100)
        for _ in range(80):ui.atualizar(.02)
        def foto(a,b,d,t,chuva=False):
            ui.camera.angulo=a
            ui.camera.inclinacao=ui.camera.alvo_inclinacao=b
            ui.camera.distancia=ui.camera.alvo_distancia=d
            ui.chuva=chuva
            cena.desenhar(1100,800,ui,t)
            return quadro(1100,800)
        for inicio in (0,4):
            im=Image.new("RGB",(1100,800))
            for i in range(4):
                f=foto((inicio+i)*pi/4,.31,28,6.)
                im.paste(f.resize((550,400),Image.Resampling.LANCZOS),((i%2)*550,(i//2)*400))
            im.save(PASTA/f"orbita-{inicio//4+1}.jpg",quality=93)
        for nome,t,chuva in (("dia",4,False),("entardecer",47,False),("noite",106,False),("chuva",53,True)):
            foto(3.69,.35,24,t,chuva).save(PASTA/f"{nome}.jpg",quality=92)
        for nome,t in (("nuvens",4),("luar",119)):
            foto(3.16,-.75,24,t).save(PASTA/f"{nome}.jpg",quality=92)
        for nome,foco,dist in (("fonte",(9.4,-2.,0),10),("passeio",(0,.3,19.5),17)):
            ui.camera.foco=foco
            foto(.45,.29,dist,9).save(PASTA/f"{nome}.jpg",quality=93)
        ui.camera.restaurar()
        ui.camera.atualizar(2)
        dados={}
        for q in ("baixa","normal","alta"):
            ui.qualidade=q
            def frame(i):
                ui.atualizar(.016)
                cena.desenhar(1100,800,ui,8+i*.016)
            dados[q]=medir(frame,100)
        (PASTA/"desempenho.json").write_text(json.dumps(dict(gpu=glGetString(GL_RENDERER).decode(),resolucao=[1100,800],fps=dados),indent=2),encoding="utf8")
    finally:cena.liberar()


if __name__=="__main__":
    PASTA.mkdir(parents=True,exist_ok=True)
    w=criar_janela(False)
    try:
        glfw.swap_interval(0)
        verificar(w)
    finally:glfw.terminate()
