"""Estruturas compostas em coordenadas locais, com peça móvel de pivô explícito."""
from math import sin,cos,pi
from random import Random
import numpy as np
from .malhas import Malha,caixa,revolucao,esfera,translacao,escala,rotacao

MODELOS=("Pirâmide","Obelisco","Esfinge","Colunata em ruínas","Arco do templo","Arco do salão","Farol","Moinho","Pagode","Saloon","Telégrafo","Estação","Armazém","Locomotiva","Vagão de passageiros","Vagão de carga","Trilhos","Bote","Barco à vela","Escuna","Balão","Dirigível","Nave alienígena","Estação espacial","Satélite","Portal","Ilha flutuante","Ponte de corda","Lanterna","Poste","Chafariz","Barril","Cerca","Catavento","Tocha","Hieróglifos","Pavilhão do oásis","Aeroplano","Buraco negro","Poço do oásis","Oficina do Faroeste")
# Altura base em metros, antes da variação suave de proporções.
ALTURAS_M=dict(zip(MODELOS,(
    12,5,4.8,4.2,5.1,4.3,13,8,9,5.8,5.2,5.4,4.6,3.9,3.6,2.8,.23,
    .65,4.8,8.7,12,14,3.8,18,2.1,6,7.2,2.6,.48,3.2,2.1,.94,1.2,
    1.8,1.6,3.4,3.8,2.9,8,2.4,4.7),strict=True))
PEDRA=(.73,.58,.39)
MADEIRA=(.44,.25,.14)
METAL=(.22,.30,.33)
OURO=(.87,.61,.27)
LUZ=(1,.77,.33)
AZUL=(.25,.63,.71)
TECIDO=(.85,.75,.54)


def construir(nome,seed=1,lod=False,*,material_rodante=False,letreiro=None):
    if nome not in ALTURAS_M:
        raise ValueError(nome)
    rng=Random(seed)
    fixo,movel=Malha(),Malha()
    destino=fixo
    eixo="y"
    pivo=(0,0,0)
    lados=12 if lod else 28
    def parte(m,x,y,z,c,mat=None):
        tom=np.array(c)*rng.uniform(.94,1.045)
        destino.juntar(m,translacao(x,y,z)@(np.eye(4) if mat is None else mat),tom)
    def bloco(x,y,z,w,h,d,c=PEDRA,mat=None):
        parte(caixa(w,h,d),x,y,z,c,mat)
    def perfil(x,y,z,p,c,n=None,mat=None):
        parte(revolucao(p,n or lados),x,y,z,c,mat)
    def oval(x,y,z,w,h,d,c):
        parte(esfera(1,lados),x,y,z,c,escala(w,h,d))
    def haste(a,b,r,c=MADEIRA):
        a,b=np.array(a),np.array(b)
        v=b-a
        y=v/np.linalg.norm(v)
        x=np.cross(y,(0,0,1) if abs(y[2])<.9 else (1,0,0))
        x/=np.linalg.norm(x)
        mat=np.eye(4)
        mat[:3,:3]=np.column_stack((x,y,np.cross(x,y)))
        perfil(*a,((r,0),(r,np.linalg.norm(v)),(0,np.linalg.norm(v))),c,8,mat)
    def coluna(x,z,h):
        perfil(x,0,z,((.22,0),(.22,.1),(.17,.14),(.13,h-.18),(.20,h-.12),(.22,h)),PEDRA)
    def cobertura(y,w,c):
        perfil(0,y,0,((w,0),(w,.055),(w*.84,.095),(w*.33,.38),(0,.39)),c,4,rotacao(45))
    def lampada(x,y,z):
        perfil(x,y,z,((.14,0),(.19,.06),(.15,.35),(.19,.39),(0,.55)),OURO,6)
        perfil(x,y+.07,z,((.194,0),(.158,.26)),LUZ,6)
        for i in range(6):
            a=i*pi/3
            haste((x+.195*cos(a),y+.065,z+.195*sin(a)),(x+.16*cos(a),y+.34,z+.16*sin(a)),.011,METAL)
    def placa(texto,y,z,largura):
        from PIL import Image,ImageDraw
        from .estilo_ui import fonte
        imagem=Image.new("L",(110,18))
        ImageDraw.Draw(imagem).text((1,0),texto,font=fonte(12),fill=255)
        pixels=np.asarray(imagem.crop(imagem.getbbox()))
        passo=min(.18/len(pixels),largura/pixels.shape[1])
        for linha,tira in enumerate(pixels):
            limites=np.flatnonzero(np.diff(np.r_[False,tira>120,False]))
            for a,b in limites.reshape(-1,2):
                bloco(((a+b)/2-pixels.shape[1]/2)*passo,y+(len(pixels)/2-linha)*passo,z,
                      (b-a)*passo,passo,.008,(.16,.09,.045))
    def janela(x,y,z):
        bloco(x,y,z,.29,.36,.05,TECIDO)
        bloco(x,y,z+.03,.23,.30,.035,AZUL)
        bloco(x,y,z+.05,.025,.31,.025,MADEIRA)
    if nome=="Aeroplano":
        oval(0,.53,0,.14,.17,.70,MADEIRA)
        for y in (.38,.79):
            oval(0,y,0,.98,.045,.20,TECIDO)
        for x in (-.72,.72):
            for z in (-.10,.10):haste((x,.38,z),(x,.79,z),.015,METAL)
        oval(0,.55,-.61,.35,.035,.14,TECIDO)
        oval(0,.68,-.60,.04,.18,.13,TECIDO)
        for x in (-.18,.18):
            haste((0,.42,0),(x,.14,.13),.024,METAL)
            perfil(x,.15,.13,((.11,0),(.11,.05),(0,.05)),METAL,16,rotacao(-90,"z"))
        pivo=(0,.54,.69);destino=movel;eixo="z"
        oval(0,0,0,.034,.32,.025,OURO)
    elif nome=="Buraco negro":
        oval(0,0,0,.39,.39,.39,(.014,.009,.019))
        pivo=(0,0,0);destino=movel
        for i in range(10):
            r=.47+i*.046
            perfil(0,0,0,((r,0),(r+.035,.008)),(.99,.70-i*.042,.29-i*.019),64)
        for i in range(36):
            a=i*pi/35
            oval(.51*cos(a),.51*sin(a),-.035,.045,.032,.028,LUZ)
    elif nome=="Poço do oásis":
        perfil(0,0,0,((.61,0),(.61,.45),(.66,.48),(.66,.55),(.48,.55),(.48,.15)),PEDRA)
        oval(0,.18,0,.48,.02,.48,AZUL)
        for x in (-.54,.54):haste((x,.51,0),(x,1.45,0),.05)
        haste((-.59,1.4,0),(.59,1.4,0),.055)
        haste((0,1.4,0),(0,.72,0),.014)
        perfil(0,.54,0,((.10,0),(.14,.20),(.11,.20)),METAL)
    elif nome=="Pirâmide":
        for k in range(8):
            n=8-k
            for i in range(n):
                for j in range(n):
                    if i not in (0,n-1) and j not in (0,n-1):continue
                    if k<3 and abs(i-(n-1)/2)<1 and j==n-1:continue
                    bloco((i-(n-1)/2)*.32,.12+k*.24,(j-(n-1)/2)*.32,.316,.235,.316,PEDRA,rotacao(rng.uniform(-2,2)))
        for i in range(4):bloco(0,.035+i*.05,1.47-i*.12,.56,.07+i*.09,.15)
    elif nome in ("Obelisco","Hieróglifos"):
        bloco(0,.11,0,.86,.22,.78)
        perfil(0,.22,0,((.49,0),(.29,1.9),(0,2.22)),PEDRA,4,rotacao(45))
        for i in range(9):
            y=.36+i*.17
            z=.35-.073*(y-.22)
            for s in (-1,1):haste((0,y,z),(s*.087,y+.055*(-1)**i,z),.013,OURO if nome=="Obelisco" else METAL)
            if nome=="Hieróglifos":
                if i%3==0:
                    oval(0,y+.075,z,.078,.028,.012,METAL)
                    oval(0,y+.077,z+.012,.023,.022,.01,OURO)
                elif i%3==1:
                    for j in range(4):
                        haste((-.10+j*.045,y+.08+.018*(-1)**j,z),(-.055+j*.045,y+.08-.018*(-1)**j,z),.009,METAL)
                else:
                    oval(0,y+.08,z,.049,.02,.012,METAL)
                    haste((.026,y+.09,z),(.044,y+.13,z),.011,METAL)
                    haste((.04,y+.13,z),(.076,y+.126,z),.009,METAL)
    elif nome=="Esfinge":
        bloco(0,.09,0,1.15,.18,2.4)
        oval(0,.53,-.16,.44,.37,.87,PEDRA)
        for s in (-1,1):
            oval(s*.31,.29,.64,.16,.13,.52,PEDRA)
            oval(s*.34,.48,-.59,.23,.29,.35,PEDRA)
        oval(0,.91,.41,.34,.45,.30,OURO)
        oval(0,1.08,.58,.24,.30,.20,PEDRA)
        for s in (-1,1):oval(s*.085,1.13,.754,.041,.018,.02,METAL)
        oval(0,1.055,.776,.048,.065,.048,PEDRA)
        for lado in (-1,1):
            for i in range(6):
                bloco(lado*(.21+i*.008),1.22-i*.064,.63,.083,.045,.17,OURO if i%2 else METAL,rotacao(lado*12,"z"))
            for i in range(3):oval(lado*.31+(i-1)*.055,.27,1.11,.032,.038,.09,PEDRA)
        perfil(0,.78,.73,((.05,0),(.07,.17)),OURO)
    elif nome in ("Colunata em ruínas","Arco do templo","Arco do salão"):
        for x in (-.73,.73):
            for z in (-.22,.22):coluna(x,z,1.44 if nome!="Colunata em ruínas" or x<0 else .71)
        if nome=="Colunata em ruínas":
            bloco(-.58,1.52,0,.76,.16,.80)
            for i in range(6):bloco(rng.uniform(-.7,.7),.12,rng.uniform(-.6,.6),.30,.19,.22,PEDRA,rotacao(rng.randrange(90)))
        else:
            for i in range(17):
                a=i*pi/16
                bloco(.73*cos(a),1.44+.73*sin(a),0,.25,.16,.68,OURO if nome.endswith("salão") and i%4==0 else PEDRA,rotacao(a*180/pi,"z"))
            if nome.endswith("salão"):
                for x in (-.96,.96):lampada(x,1.36,0)
    elif nome in ("Farol","Moinho"):
        perfil(0,0,0,((.51,0),(.53,.11),(.43,.17),(.30,1.62),(.38,1.68)),PEDRA)
        bloco(0,.24,.41,.21,.46,.06,MADEIRA)
        if nome=="Farol":
            for y in (.62,1.19):perfil(0,y,0,((.438-y*.07,0),(.43-y*.07,.18)),(.63,.25,.18))
            lampada(0,1.68,0)
            for i in range(12):
                a=i*pi/6
                haste((.36*cos(a),1.66,.36*sin(a)),(.36*cos(a),1.88,.36*sin(a)),.015,METAL)
            pivo=(0,1.91,0);destino=movel
            perfil(0,0,0,((.035,0),(.14,.75),(0,.75)),(.98,.85,.47),16,rotacao(-90,"z"))
        else:
            cobertura(1.62,.61,MADEIRA)
            pivo=(0,1.42,.40);destino=movel;eixo="z"
            for i in range(4):
                mat=rotacao(90*i,"z")
                parte(caixa(.05,.94,.05),0,0,0,MADEIRA,mat@translacao(0,.43,0))
                for j in range(6):parte(caixa(.22,.049,.04),0,0,0,TECIDO,mat@translacao(.085,.35+j*.10,.04))
    elif nome in ("Pagode","Pavilhão do oásis"):
        for k in range(3 if nome=="Pagode" else 1):
            w=1.15-k*.23;y=k*.81
            bloco(0,y+.07,0,w*1.5,.14,w*1.5)
            for x in (-w*.55,w*.55):
                for z in (-w*.55,w*.55):haste((x,y,z),(x,y+.68,z),.07,MADEIRA)
            cobertura(y+.67,w*1.32,(.27,.40,.37) if nome=="Pagode" else TECIDO)
        if nome=="Pagode":perfil(0,2.64,0,((.075,0),(.09,.08),(.02,.31)),OURO)
    elif nome in MODELOS[9:13] or nome=="Oficina do Faroeste":
        k=4 if nome.startswith("Oficina") else MODELOS.index(nome)-9
        w=1.65+.25*k;h=1.12+.30*(k==0)
        bloco(0,h/2,0,w,h,1.12,MADEIRA)
        for i in range(10):bloco(0,.08+i*h/10,.568,w,.025,.03,OURO)
        bloco(0,.34,.60,.31,.68,.04,METAL)
        for x in (-w*.32,w*.32):janela(x,.58,.60)
        bloco(0,h+.08,0,w+.13,.15,1.22,MADEIRA)
        bloco(0,h+.22,.52,w*(.76 if k==0 else .93),.28,.14,OURO)
        placa(letreiro or ("SALOON","TELEGRAPH","DEPOT","SUPPLIES","WORKSHOP")[k],h+.22,.595,w*.64)
        for x in (-w*.34,w*.34):
            bloco(x,.62,-.571,.30,.36,.045,TECIDO)
            bloco(x,.62,-.598,.22,.28,.018,AZUL)
        bloco(0,.81,.86,w+.15,.08,.67,TECIDO)
        for x in (-w*.47,w*.47):haste((x,0,1.13),(x,.80,1.13),.045)
        if k==0:
            bloco(0,1.03,.92,w+.08,.07,.65,MADEIRA)
            for i in range(11):bloco(-w*.48+i*w*.096,1.18,1.20,.034,.29,.04,OURO)
            bloco(0,1.34,1.20,w,.04,.055,OURO)
            for x in (-.38,.38):janela(x,1.24,.60)
        if k in (2,4):
            for lado in (-1,1):
                bloco(0,h+.26,lado*.34,w+.37,.10,.80,(.36,.25,.19),rotacao(lado*19,"x"))
            if k==2:
                oval(0,h+.24,.675,.12,.12,.025,TECIDO)
                haste((0,h+.24,.71),(.055,h+.28,.71),.011,METAL)
            else:
                bloco(0,.42,.63,.82,.79,.045,MADEIRA)
                for lado in (-1,1):haste((0,.10,.67),(lado*.37,.78,.67),.035,OURO)
        if k==1:
            haste((w*.57,0,0),(w*.57,1.91,0),.045)
            bloco(w*.57,1.82,0,.55,.05,.05)
        if k==2:bloco(0,.06,.92,w+.78,.12,.88,MADEIRA)
        if k==3:
            for x in (-.69,.69):bloco(x,.22,.94,.36,.43,.36,MADEIRA)
    elif nome in MODELOS[13:17]:
        if not material_rodante:
            for x in (-.34,.34):bloco(x,.11,0,.055,.07,2.38,METAL)
            for i in range(9):bloco(0,.043,-1.1+i*.27,.92,.08,.12,MADEIRA)
        if nome!="Trilhos":
            bloco(0,.39,0,.77,.14,1.77,METAL)
            for x in (-.34,.34):
                for z in (-.63,0,.63):perfil(x-.045,.29,z,((.16,0),(.16,.09),(0,.09)),METAL,20,rotacao(-90,"z"))
            if nome=="Locomotiva":
                perfil(0,.72,-.18,((.27,0),(.27,.99),(0,.99)),METAL,24,rotacao(90,"x"))
                bloco(0,.82,-.59,.72,.72,.50,MADEIRA)
                bloco(0,1.23,-.59,.85,.09,.62,METAL)
                perfil(0,.89,.48,((.11,0),(.08,.17),(.16,.31),(.14,.36)),METAL)
                oval(0,.81,.84,.082,.084,.033,LUZ)
                for x in (-.367,.367):
                    bloco(x,.96,-.59,.024,.25,.29,AZUL)
                    haste((x,.30,-.63),(x,.30,.63),.024,OURO)
                for i in range(-3,4):
                    haste((i*.094,.23,1.04-abs(i)*.034),(i*.081,.49,.82),.023,METAL)
            else:
                bloco(0,.72,0,.77,.64,1.72,MADEIRA)
                if nome=="Vagão de passageiros":
                    bloco(0,1.09,0,.9,.11,1.82,METAL)
                    for z in (-.58,-.20,.20,.58):
                        for x in (-.39,.39):bloco(x,.85,z,.04,.25,.25,AZUL)
                else:
                    for z in (-.60,0,.60):bloco(0,1.12,z,.63,.22,.42,OURO)
    elif nome in ("Bote","Barco à vela","Escuna"):
        casco=Malha()
        anterior=None
        for i in range(21):
            t=i/10-1
            w=.018+.41*(1-abs(t)**2.4)
            altura=.31+.14*t*t
            secao=[(-w,altura,t),(-w*.83,.13+.12*t*t,t),(0,.035+.17*t*t,t),(w*.83,.13+.12*t*t,t),(w,altura,t)]
            if anterior:
                for j in range(4):
                    casco.quad((anterior[j],anterior[j+1],secao[j+1],secao[j]),cor=np.array(MADEIRA)*rng.uniform(.88,1.08))
                for j in (0,4):haste(anterior[j],secao[j],.017,OURO)
            anterior=secao
        fixo.juntar(casco)
        for z in (-.47,0,.47):bloco(0,.26,z,.66,.045,.10,OURO)
        mastros=() if nome=="Bote" else ((0,) if nome=="Barco à vela" else (-.43,.42))
        for z in mastros:
            haste((0,.21,z),(0,1.48,z),.027)
            vela=Malha()
            for i in range(12):
                t=i/12;u=(i+1)/12
                def bordas(h):
                    return ((0,.46+.97*h,z),(.18*(1-h),.47+.96*h,z+.12*sin(pi*h)-.22*(1-h)),(.26*(1-h),.48+.95*h,z-.54*(1-h)))
                a,b=bordas(t),bordas(u)
                for j in (0,1):vela.quad((a[j],a[j+1],b[j+1],b[j]),cor=TECIDO)
            fixo.juntar(vela)
            haste((0,1.44,z),(0,.38,.95 if z>=0 else -.95),.009,METAL)
    elif nome in ("Balão","Dirigível","Nave alienígena"):
        if nome=="Nave alienígena":
            perfil(0,0,0,((.20,0),(.85,.17),(1,.22),(.62,.34),(.30,.36)),METAL)
            oval(0,.35,0,.35,.21,.35,AZUL)
            for i in range(16):oval(.81*cos(i*pi/8),.25,.81*sin(i*pi/8),.043,.027,.043,LUZ)
        else:
            longo=nome=="Dirigível"
            for i in range(12):
                a=i*pi/6
                oval(.22*cos(a),1.27,.22*sin(a),.40,.46 if longo else .68,1.03 if longo else .40,TECIDO if i%2 else (.65,.28,.19))
            bloco(0,.17,0,.38,.32,.56 if longo else .37,MADEIRA)
            for x in (-.16,.16):
                for z in (-.15,.15):haste((x,.28,z),(x*2,.94,z*2),.012)
            if longo:
                for i in range(3):parte(caixa(.05,.40,.35),0,1.27,-1.,METAL,rotacao(i*120,"z")@translacao(0,.29,0))
    elif nome in ("Estação espacial","Satélite"):
        perfil(0,0,0,((.22,0),(.28,.13),(.28,.7),(.20,.84),(0,.84)),TECIDO)
        for s in (-1,1):
            haste((0,.41,0),(s*.99,.41,0),.033,METAL)
            for i in range(4):
                for j in range(3):bloco(s*(.4+i*.17),.42,(j-1)*.21,.16,.04,.20,(.15,.31,.57))
        if nome=="Estação espacial":
            for z in (-.52,.52):oval(0,.42,z,.22,.23,.45,TECIDO)
        else:perfil(0,.81,0,((.035,0),(.21,.12),(.25,.18),(.04,.08)),METAL)
    elif nome=="Portal":
        for i in range(32):
            a=i*pi/16
            bloco(.76*cos(a),.92+.76*sin(a),0,.15,.165,.19,OURO if i%4==0 else METAL,rotacao(a*180/pi,"z"))
        oval(0,.92,0,.69,.69,.05,(.09,.075,.20))
        pivo=(0,.92,.07);destino=movel;eixo="z"
        for i in range(60):
            a=i*.24;r=.12+i*.009
            oval(r*cos(a),r*sin(a),0,.037,.023,.018,AZUL)
    elif nome=="Ilha flutuante":
        perfil(0,0,0,((.04,0),(.34,.25),(.59,.48),(.91,.68),(.84,.80),(0,.82)),PEDRA,9)
        oval(0,.79,0,.85,.09,.85,(.33,.51,.26))
        for i in range(9):
            a=i*pi*2/9
            perfil(.49*cos(a),rng.uniform(-.16,.20),.49*sin(a),((.018,0),(.19,.32),(.21,.48)),PEDRA,5)
        for i in range(7):
            a=rng.random()*2*pi;r=rng.uniform(.2,.66)
            oval(r*cos(a),.87,r*sin(a),.13,.10,.16,PEDRA)
    elif nome in ("Ponte de corda","Cerca"):
        ponte=nome=="Ponte de corda"
        for x in (-1,1):
            for z in (-.28,.28):haste((x,0,z),(x,.85,z),.048)
        for i in range(16):
            x=-1+i/8
            y=.22*(x*x) if ponte else .12
            if ponte:bloco(x,y+.12,0,.113,.06,.62,MADEIRA)
            for z in (-.28,.28):
                for h in (.14,.61):haste((x,y+h,z),(x+.125,(.22*(x+.125)**2 if ponte else .12)+h,z),.017 if ponte else .04)
                if ponte and i%3==0:haste((x,y+.14,z),(x,y+.61,z),.013)
    elif nome=="Chafariz":
        for y,r in ((0,.89),(.59,.48),(1.03,.25)):
            perfil(0,y,0,((r*.45,0),(r,.18),(r,.24),(r*.88,.24),(r*.59,.13)),PEDRA)
            oval(0,y+.17,0,r*.84,.025,r*.84,AZUL)
        perfil(0,.1,0,((.22,0),(.13,.38),(.19,.54),(.09,.93),(0,1.14)),OURO)
    elif nome=="Barril":
        perfil(0,0,0,((.30,0),(.36,.14),(.39,.47),(.36,.77),(.30,.88),(0,.88)),MADEIRA,18)
        for i in range(18):
            a=i*pi/9
            haste((.35*cos(a),.13,.35*sin(a)),(.39*cos(a),.43,.39*sin(a)),.008,(.28,.17,.11))
        for y,r in ((.10,.36),(.40,.396),(.74,.37)):perfil(0,y,0,((r,0),(r,.046)),METAL)
    else:
        if nome!="Lanterna":perfil(0,0,0,((.20,0),(.18,.11),(.065,.22),(.045,1.3)),MADEIRA if nome=="Tocha" else METAL)
        if nome in ("Lanterna","Poste"):lampada(0,0 if nome=="Lanterna" else 1.26,0)
        elif nome=="Tocha":
            perfil(0,1.2,0,((.07,0),(.16,.22),(.16,.26)),METAL)
            for i in range(5):oval(.07*cos(i),1.54,.07*sin(i),.071,.16+rng.random()*.1,.07,LUZ)
        else:
            pivo=(0,1.32,0);destino=movel
            haste((-.44,0,0),(.46,0,0),.024,METAL)
            for i in range(4):bloco(-.39+i*.052,0,0,.05,.24-i*.04,.04,OURO)
            for s in (-1,1):haste((.46,0,0),(.29,s*.09,0),.028,OURO)
    pontos=np.asarray(fixo.vertices)[:,:3]
    if movel.vertices:
        pontos=np.vstack((pontos,np.asarray(movel.vertices)[:,:3]+pivo))
    fator=ALTURAS_M[nome]/np.ptp(pontos[:,1])
    proporcao=np.array([rng.uniform(.95,1.05),1.,rng.uniform(.96,1.04)])*fator
    if material_rodante:
        proporcao=np.ones(3)  # Referencial comum da bitola, em unidades de autoria.
    for malha in (fixo,movel):
        if malha.vertices:
            dados=np.asarray(malha.vertices,dtype=np.float32)
            dados[:,:3]*=proporcao
            dados[:,3:6]/=proporcao
            dados[:,3:6]/=np.maximum(np.linalg.norm(dados[:,3:6],axis=1)[:,None],1e-9)
            malha.vertices=dados
    return fixo,movel,tuple(np.asarray(pivo)*proporcao),eixo
