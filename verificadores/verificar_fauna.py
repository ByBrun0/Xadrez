"""Pranchas de três ângulos e orçamento de triângulos para o catálogo 2D."""
from pathlib import Path
import json
import glfw
from PIL import Image,ImageDraw
from galerias.galeria_fauna import Fauna,MODELOS
from graficos.estilo_ui import fonte
from main import criar_janela
from verificadores.verificar_vegetacao import quadro
from verificadores.verificar_ceu import medir,mapas
import numpy as np

PASTA=Path(__file__).resolve().parents[1]/"validacao"/"fauna"


def verificar(w):
    g=Fauna(w)
    resumo=Image.new("RGB",(900,((len(MODELOS)+4)//5)*152),"#253239")
    registros=[]
    try:
        for i,nome in enumerate(MODELOS):
            g.indice,g.lod=i,False
            g.selecionar()
            tris=g.recurso[2]//3
            prancha=Image.new("RGB",(1200,426),"#253239")
            for j,(a,b) in enumerate(((.53,.70),(2.54,-.17),(4.44,.39))):
                g.camera.angulo,g.camera.inclinacao=a,b
                g.tempo=.6+j
                g.desenhar(400,400)
                foto=quadro(400,400)
                prancha.paste(foto,(j*400,0))
                if j==0:
                    x,y=i%5*180,i//5*152
                    resumo.paste(foto.resize((132,132),Image.Resampling.LANCZOS),(x+24,y))
                    ImageDraw.Draw(resumo).text((x+90,y+132),nome,font=fonte(13),anchor="mt",fill="white")
            arq=f"modelo-{i+1:02}.jpg"
            ImageDraw.Draw(prancha).text((12,405),f"{nome} · seed 1 · 30°, 146°, 254°",font=fonte(14),fill="white")
            prancha.save(PASTA/arq,quality=92)
            def frame(k):
                g.tempo=k/60
                g.desenhar(1100,800)
            fps=medir(frame,60)
            g.desenhar(400,400)
            antes=np.asarray(quadro(400,400))
            g.desenhar(400,400)
            assert np.array_equal(antes,np.asarray(quadro(400,400))),nome
            g.tempo+=.41
            g.desenhar(400,400)
            assert not np.array_equal(antes,np.asarray(quadro(400,400))),nome
            g.lod=True
            g.selecionar()
            g.desenhar(400,400)
            quadro(400,400)
            registros.append(dict(nome=nome,captura=arq,tri=tris,lod=g.recurso[2]//3,fps=fps,instancias=len(g.animal.matrizes)))
        resumo.save(PASTA/"previa.jpg",quality=92)
        (PASTA/"catalogo.json").write_text(json.dumps(registros,ensure_ascii=False,indent=2),encoding="utf8")
    finally:g.gpu.liberar()


if __name__=="__main__":
    PASTA.mkdir(parents=True,exist_ok=True)
    w=criar_janela(False)
    try:
        glfw.swap_interval(0)
        verificar(w)
        mapas(w,PASTA)
    finally:glfw.terminate()

