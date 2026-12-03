"""Roda HSV e faixas de valor e opacidade em coordenadas locais do painel."""
from colorsys import hsv_to_rgb
from functools import lru_cache
from math import atan2, cos, hypot, sin, tau
from PIL import Image
from .estilo_ui import TEXTO, fonte


@lru_cache(maxsize=4)
def disco(raio):
    img=Image.new("RGBA",(2*raio+1,2*raio+1))
    pixels=img.load()
    for y in range(-raio,raio+1):
        for x in range(-raio,raio+1):
            s=hypot(x,y)/raio
            if s<=1:
                rgb=hsv_to_rgb(atan2(-y,x)/tau%1,s,1)
                pixels[x+raio,y+raio]=tuple(round(255*c) for c in rgb)+(255,)
    return img


def geometria(tour):
    return (96,235,73,199,315,206,277) if tour else (125,206,96,254,390,167,246)


def mostrar(imagem,d,editor,tour):
    x,y,r,a,b,yv,ya=geometria(tour)
    h,s,v=editor.hsv
    roda=disco(r)
    imagem.paste(roda,(x-r,y-r),roda)
    px=x+r*s*cos(tau*h)
    py=y-r*s*sin(tau*h)
    d.ellipse((px-5,py-5,px+5,py+5),outline="black",width=3)
    d.ellipse((px-4,py-4,px+4,py+4),outline="white",width=2)
    for yy,nome,valor in ((yv,"Valor",v),(ya,"Alfa do halo",editor.alfa)):
        d.text((a,yy-27),nome,font=fonte(15),fill=TEXTO)
        for xx in range(a,b+1):
            t=(xx-a)/(b-a)
            rgb=hsv_to_rgb(h,s,t) if yy==yv else (t,t,t)
            d.line((xx,yy,xx,yy+14),fill=tuple(round(c*255) for c in rgb))
        pos=a+valor*(b-a)
        d.rectangle((pos-2,yy-2,pos+2,yy+16),outline="white")
    return


def selecionar(editor,colecao,tour,px,py,controle=None):
    x,y,r,a,b,yv,ya=geometria(tour)
    h,s,v=editor.hsv
    if controle=="roda" or (controle is None and hypot(px-x,py-y)<=r):
        editor.escolher(colecao,atan2(y-py,px-x)/tau%1,min(1,hypot(px-x,py-y)/r),v)
        return "roda"
    for nome,yy in (("valor",yv),("alfa",ya)):
        if controle==nome or (controle is None and a-4<=px<=b+4 and yy-6<=py<=yy+20):
            t=max(0,min(1,(px-a)/(b-a)))
            if nome=="valor":
                editor.escolher(colecao,h,s,t)
            else:
                editor.alfa=t
            return nome
