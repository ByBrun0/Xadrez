"""Integração dos modelos da galeria no Faroeste e no Deserto."""
from collections import defaultdict
from math import cos, degrees, pi, sin, tau
from random import Random

import numpy as np
from OpenGL.GL import (GL_BLEND,GL_FALSE,GL_ONE_MINUS_SRC_ALPHA,GL_SRC_ALPHA,GL_TRUE,
                       glBlendFunc,glDepthMask,glDisable,glEnable)
from PIL import Image, ImageDraw, ImageFilter

from . import estruturas
from .bosque import cobre_tabuleiro
from .distribuicao import distribuir
from .efeitos_ambientais import construir as construir_efeito, POR_TIPO
from .efeitos_ambientais.render import GPUEfeitos
from .escala_mundo import CASAS_FAROESTE, PIRAMIDES, TRILHO_X, metros
from .fauna import construir as construir_animal
from .malhas import Malha, caixa, escala, rotacao, translacao
from .rig_fauna import GPUFauna
from .vegetacao import criar_modelo


def trem_z(t):
    return 105*sin(.065*t+.048)


def caravana(t):
    # Dois trechos retos e duas meias-voltas com distância fixa entre os animais.
    raio, reta = 6., 42.
    arco = pi*raio
    for i in range(5):
        s=(t*1.55+27-i*8.6)%(2*(reta+arco))
        if s<reta:
            x,z,angulo=s-reta/2,31+raio,0.
        elif s<reta+arco:
            a=(s-reta)/raio
            x,z,angulo=reta/2+raio*sin(a),31+raio*cos(a),degrees(a)
        elif s<2*reta+arco:
            x,z,angulo=reta/2-(s-reta-arco),31-raio,180.
        else:
            a=(s-2*reta-arco)/raio
            x,z,angulo=-reta/2-raio*sin(a),31-raio*cos(a),180+degrees(a)
        yield translacao(x,-.1,z)@rotacao(angulo)@escala(3.5+.16*(i%3))


def textura_solo(tema):
    rng=np.random.default_rng(87)
    y,x=np.mgrid[:256,:256]
    grao=rng.normal(0,5,x.shape)+2.9*np.sin(x*.49+y*.15+3*np.sin(y*tau/64))
    base=(198,157,98) if tema=="deserto" else (169,126,87)
    return Image.fromarray(np.clip(base+grao[:,:,None],0,255).astype(np.uint8))


class MapaArido:
    def __init__(self,gpu,tema):
        self.gpu,self.tema=gpu,tema
        self.recursos={}
        self.grupos=defaultdict(list)
        self.lotes=[]
        self.folgas_trilho=[]
        self.giros=[]
        self.fauna=GPUFauna()
        self.fx=GPUEfeitos()
        self.efeitos={}
        terreno=Malha()
        terreno.quad(((-750,-.09,-750),(-750,-.09,750),(750,-.09,750),(750,-.09,-750)),
                     (0,1,0),uvs=((0,0),(0,210),(210,210),(210,0)))
        self.solo=gpu.malha(terreno)
        self.textura=gpu.textura(textura_solo(tema))
        sombra=Malha()
        sombra.quad(((-1,.03,-.46),(-1,.03,.46),(1,.03,.46),(1,.03,-.46)),(0,1,0))
        y,x=np.mgrid[-1:1:48j,-1:1:64j]
        tex=np.zeros((48,64,4),dtype=np.uint8)
        tex[:,:,:3]=(52,38,28)
        tex[:,:,3]=120*np.maximum(0,1-x*x-y*y)**1.4
        self.textura_sombra=gpu.textura(Image.fromarray(tex))
        self.relevo=Malha()
        if tema=="faroeste":
            placa=Malha()
            placa.juntar(caixa(.18,2.4,.18),translacao(0,1.2,0),(.34,.18,.08))
            placa.juntar(caixa(2,.78,.15),translacao(0,2,.04),(.78,.52,.24))
            placa.juntar(caixa(1.55,.12,.17),translacao(0,2,.06),(.35,.16,.07))
            self.placa=gpu.malha(placa)
            self.faroeste()
        else:
            self.deserto()
        self.sombras=gpu.lote(sombra,self.posicoes,dinamico=tema=="deserto")
        self.paisagem=gpu.malha(self.relevo)
        for nome,matrizes in self.grupos.items():
            recurso,*_,extremos=self.recursos[nome]
            self.adicionar_lote(nome,recurso,matrizes,extremos)
        self.selecoes={}
        self.vista_anterior=None
        self.lotes_visiveis=[]

    def adicionar_lote(self,nome,recurso,matrizes,extremos,planta=False):
        matrizes=np.asarray(matrizes)
        centro=(extremos[0]+extremos[1])*.5
        meio=(extremos[1]-extremos[0])*.5
        centros=matrizes[:,:3,:3]@centro+matrizes[:,:3,3]
        extensoes=np.abs(matrizes[:,:3,:3])@meio
        lote,_=self.gpu.lote(None,matrizes,recurso=recurso,dinamico=True)
        self.lotes.append((nome,lote,matrizes,centros,extensoes,planta))

    def estrutura(self,nome,x,z,dim,angulo=0,y=-.09):
        if nome not in self.recursos:
            fixo,movel,pivo,eixo=estruturas.construir(nome,7,True,letreiro=nome.replace("Oficina do Faroeste","Oficina").upper())
            vertices=fixo.vertices[:,:3]
            if len(movel.vertices):
                vertices=np.vstack((vertices,movel.vertices[:,:3]+pivo))
            self.recursos[nome]=(self.gpu.malha(fixo),np.ptp(vertices,axis=0),
                                 self.gpu.malha(movel) if len(movel.vertices) else None,pivo,eixo,
                                 (vertices.min(axis=0),vertices.max(axis=0)))
        _,limites,movel,pivo,eixo,extremos=self.recursos[nome]
        matriz=translacao(x,y,z)@rotacao(angulo)@escala(*(np.array(dim)/limites))
        if self.tema=="faroeste":
            inferior,superior=extremos
            xs=[(matriz@np.array((a,0,b,1)))[0] for a in (inferior[0],superior[0])
                for b in (inferior[2],superior[2])]
            folga=max(min(xs)-TRILHO_X,TRILHO_X-max(xs))-2.1
            if folga<=0:
                raise ValueError(f"{nome} invade o corredor ferroviário em ({x}, {z})")
            self.folgas_trilho.append(float(folga))
        self.grupos[nome].append(matriz)
        if movel:
            self.giros.append((movel,matriz@translacao(*pivo),eixo))

    def bloco(self,x,y,z,dims,cor):
        self.relevo.juntar(caixa(*dims),translacao(x,y,z),cor)

    def faroeste(self):
        for x,z,nome in CASAS_FAROESTE:
            self.estrutura(nome,x,z,(19,17 if nome=="Saloon" else 15,12),90 if x<0 else -90)
        for marco in distribuir("faroeste",metros):
            nomes={"casa":"Oficina do Faroeste","armazem":"Armazém","torre":"Telégrafo"}
            if marco.tipo in nomes:
                self.estrutura(nomes[marco.tipo],marco.x,marco.z,marco.dimensoes,marco.angulo)
        for z in (-44,44):
            self.bloco(0,-.088,z,(132,.045,7),(.67,.51,.34))
        for x in (-29,28):
            self.bloco(x,-.08,0,(7,.05,92),(.68,.52,.35))
        # A bitola é a mesma da malha das rodas (±0,34 na escala de autoria).
        for sinal in (-1,1):
            self.bloco(TRILHO_X+sinal*.34*4.2,.12,0,(.17,.19,1400),(.33,.32,.29))
        for z in range(-700,701,2):
            self.bloco(TRILHO_X,-.01,z,(3.95,.17,.35),(.36,.24,.16))
        self.trem=[]
        for nome in ("Locomotiva","Vagão de passageiros","Vagão de carga"):
            m,*_=estruturas.construir(nome,7,True,material_rodante=True)
            self.trem.append(self.gpu.malha(m))
        for x,z in ((-10,14),(15,-16),(20,10),(-31,-4),(33,24)):
            self.estrutura("Barril",x,z,(1.65,2.1,1.65))
        for z in (-21,21):
            for x in (8,14,20):
                self.estrutura("Cerca",x,z,(6,2.4,.65))
        for x,z in ((-11,19),(23,-12)):
            self.estrutura("Catavento",x,z,(3.4,6.8,1.8))
        for x,z in ((-12,-12),(12,12),(25,20)):
            self.estrutura("Poste",x,z,(1.05,6.3,1.05))
        # Paredões estratificados deixam aberto o desfiladeiro da ferrovia.
        for i in range(96):
            a,b=tau*i/96,tau*(i+1)/96
            for k in range(4):
                pontos=[]
                for u,j in ((a,k),(b,k),(b,k+1),(a,k+1)):
                    r=103+4*sin(7*u)+j*1.6
                    x,z=r*cos(u),r*sin(u)
                    h=(16+5*cos(5*u)+3*sin(13*u))*min(1,max(0,(abs(x-TRILHO_X)-6)/18))
                    pontos.append((x,-.25+h*j/4,z))
                self.relevo.quad(pontos,cor=((.57,.31,.21),(.74,.44,.28),(.58,.34,.24),(.84,.55,.36))[k])
        self.animal=construir_animal("Cavalo",4,True)
        self.posicoes=[translacao(x,-.1,z)@rotacao(a)@escala(s)
                       for x,z,a,s in ((11,17,-34,3.3),(17,18,125,3.6),(-29,0,78,3.2))]
        self.animais=self.fauna.lote(self.animal.malha,self.posicoes)

    def deserto(self):
        for x,z,tamanho in PIRAMIDES:
            self.estrutura("Pirâmide",x,z,(tamanho*6.,metros(12)*tamanho/10,tamanho*6.))
        for x,z,a in ((13,-9,-64),(-10,14,135)):
            self.estrutura("Colunata em ruínas",x,z,(9,10,3.6),a)
        self.estrutura("Hieróglifos",10,10,(2.4,8.8,2.4),-135)
        self.estrutura("Poço do oásis",-23,-10,(4,5,4))
        self.tochas=((10.8,-6.5),(-8.4,11.7))
        for x,z in self.tochas:
            self.estrutura("Tocha",x,z,(.85,4.1,.85))
        rng=Random(89)
        for especie,pontos in (("Mandacaru",((13,-20),(18,12),(-13,-19),(31,5),(-33,8))),
                               ("Palma florida",((15,-23),(20,11),(-12,-21),(-30,10),(30,8)))):
            matrizes=[translacao(x,-.09,z)@rotacao(rng.randrange(360))@escala(rng.uniform(2.7,4.8)) for x,z in pontos]
            self.plantar(especie,8,matrizes)
        juncos=[]
        for i in range(60):
            a,b=tau*i/60,tau*(i+1)/60
            pontos=[]
            for raio,u in ((.96,a),(1.23,a),(1.23,b),(.96,b)):
                r=raio if raio<1 else raio+.09*sin(5*u)+.035*cos(11*u)
                pontos.append((-16+6.5*r*cos(u),-.045 if raio>1 else .025,-5.4+8*r*sin(u)))
            self.relevo.quad(pontos,(0,1,0),(.48+.05*sin(3*a),.48,.28))
            if sin(3*a)>.25 and i%2==0:
                juncos.append(translacao(-16+6.8*cos(a),.01,-5.4+8.3*sin(a))
                              @rotacao(i*41)@escala(1.3,2.2,1.3))
        self.plantar("Grama",1,juncos)
        # A implantação das dunas é idêntica nos três perfis. A clareira,
        # a elipse do oásis e o caminho da caravana ficam fora destas cristas.
        for x,z,w,d,h in ((22,-25,9,4,2.8),(-5,-31,14,5,3.6),(-34,-21,10,5,3.2),
                           (36,17,9,5,3.8),(-45,29,10,5,3.3),(5,56,18,6,4.8)):
            for i in range(24):
                a,b=tau*i/24,tau*(i+1)/24
                for interno,externo in ((0,.45),(.45,1)):
                    pontos=[]
                    for r,u in ((interno,a),(externo,a),(externo,b),(interno,b)):
                        pontos.append((x+w*(r*cos(u)+.22*(1-r)),h*(1-r*r)-.12,z+d*r*sin(u)))
                    self.relevo.quad(pontos,(0,1,0),(.88,.68,.42))
        self.animal=construir_animal("Camelo",6,True)
        self.posicoes=list(caravana(0))
        self.animais=self.fauna.lote(self.animal.malha,self.posicoes,dinamico=True)
        carga=Malha()
        for lado in (-1,1):
            carga.juntar(caixa(.54,.36,.18),translacao(0,1.01,lado*.235),(.58,.25,.14))
            for x in (-.18,.18):
                carga.juntar(caixa(.046,.38,.19),translacao(x,1.01,lado*.235),(.82,.65,.38))
        self.cargas=self.gpu.lote(carga,self.posicoes,dinamico=True)
        # A inversão e o alongamento das silhuetas simulam uma miragem inferior.
        imagem=Image.new("RGB",(256,64),(162,207,217))
        desenho=ImageDraw.Draw(imagem)
        for centro,h in ((69,18),(75,23),(116,14),(147,27),(157,17),(204,12)):
            desenho.line((centro,17,centro+3,17+h),fill=(111,133,127),width=2)
            for dx in (-13,-8,6,11):
                desenho.line((centro+3,17+h,centro+dx,19+h,centro+dx*1.4,14+h),
                              fill=(101,133,126),width=2)
        pixels=np.asarray(imagem.filter(ImageFilter.GaussianBlur(.8)))
        y,x=np.mgrid[-1:1:64j,-1:1:256j]
        rgba=np.empty((64,256,4),dtype=np.uint8)
        for i,linha in enumerate(pixels):
            rgba[i,:,:3]=np.roll(linha,round(2*sin(i*.92)),axis=0)
        rgba[:,:,3]=167*np.maximum(0,1-x*x-y*y)**1.5*(.88+.12*np.cos(25*y+3*np.sin(6*x)))
        self.textura_miragem=self.gpu.textura(Image.fromarray(rgba))
        onda=Malha()
        onda.quad(((-1,0,0),(1,0,0),(1,1,0),(-1,1,0)),(0,0,1))
        self.miragem=self.gpu.malha(onda)

    def plantar(self,nome,semente,matrizes):
        malha=criar_modelo(nome,semente,True)
        vertices=malha.vertices[:,:3]
        # Reserva espaço para o balanço das folhas nas bordas da câmera.
        limites=(vertices.min(axis=0)-.12,vertices.max(axis=0)+.12)
        self.adicionar_lote(nome,self.gpu.malha(malha),matrizes,limites,planta=True)

    def efeito(self,tipo,p,v,t,matriz,baixa):
        distancias=self.planos[:,:3]@matriz[:3,3]+self.planos[:,3]
        raios=np.abs(self.planos[:,:3]@matriz[:3,:3]).sum(axis=1)
        if np.any(distancias < -1.7*raios):
            return
        chave=tipo,baixa
        if chave not in self.efeitos:
            malha,n=construir_efeito(tipo,19,baixa)
            self.efeitos[chave]=self.fx.malha(malha),n
        fx=self.fx
        fx.recurso,fx.quantidade=self.efeitos[chave]
        fx.modelo,fx.seed,fx.lod=POR_TIPO[tipo],19,baixa
        fx.exibir(p,v,t,matriz)

    def atualizar_visibilidade(self,vp,v,proteger_tabuleiro):
        vista_atual=(vp.tobytes(),proteger_tabuleiro)
        if vista_atual==self.vista_anterior:
            return
        self.planos=np.array([vp[3]+sinal*linha for linha in vp[:3] for sinal in (-1,1)])
        normais=self.planos[:,:3].T
        self.lotes_visiveis.clear()
        for nome,recurso,matrizes,centros,extensoes,planta in self.lotes:
            distancias=centros@normais+self.planos[:,3]
            visivel=np.all(distancias+extensoes@np.abs(normais)>=0,axis=1)
            if proteger_tabuleiro and nome in ("Colunata em ruínas","Hieróglifos"):
                olho=-v[:3,:3].T@v[:3,3]
                visivel &= ~cobre_tabuleiro(centros,2*extensoes.max(axis=1),olho)
            selecao=np.flatnonzero(visivel)
            if len(selecao):
                chave=tuple(selecao)
                if self.selecoes.get(recurso[0])!=chave:
                    self.gpu.atualizar_lote(recurso,matrizes[selecao])
                    self.selecoes[recurso[0]]=chave
                self.lotes_visiveis.append((recurso,len(selecao),planta))
        self.vista_anterior=vista_atual

    def desenhar(self,p,v,t,qualidade,chuva,proteger_tabuleiro):
        baixa=qualidade=="baixa"
        vp=p@v
        self.atualizar_visibilidade(vp,v,proteger_tabuleiro)
        for recurso,n,planta in self.lotes_visiveis:
            self.gpu.desenhar(recurso,quantidade=n,brisa=(t,.8) if planta else (0.,0.))
        self.gpu.desenhar(self.paisagem)
        self.gpu.desenhar(self.solo,textura=self.textura)
        for recurso,base,eixo in self.giros:
            self.gpu.desenhar(recurso,base@rotacao(55*sin(t*.68)+16*sin(t*1.2),eixo))
        animais_visiveis=True
        if self.tema=="faroeste":
            vento=np.eye(4)
            vento[0,1]=.23*sin(t*1.3)
            self.gpu.desenhar(self.placa,translacao(9,0,-9)@vento)
            z=trem_z(t)
            for i,recurso in enumerate(self.trem):
                self.gpu.desenhar(recurso,translacao(TRILHO_X,-.33,z-i*8.0)@escala(4.2))
        else:
            posicoes=np.asarray(list(caravana(t)))
            centros=posicoes[:,:3,3]+(0.,3.,0.)
            normais=self.planos[:,:3].T
            margens=centros@normais+self.planos[:,3]
            animais_visiveis=np.any(np.all(margens >= -6.*np.linalg.norm(normais,axis=0),axis=1))
            if animais_visiveis:
                self.fauna.atualizar_lote(self.animais[0],posicoes)
                self.gpu.atualizar_lote(self.sombras[0],posicoes)
                self.gpu.atualizar_lote(self.cargas[0],posicoes)
                self.gpu.desenhar(self.cargas[0],quantidade=self.cargas[1])
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            self.gpu.desenhar(self.miragem,translacao(-42+.22*sin(t),.14,9)@rotacao(76)@escala(12,2.4+.36*sin(t*2),1),
                              textura=self.textura_miragem,luz=False)
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
        if animais_visiveis:
            glEnable(GL_BLEND)
            glBlendFunc(GL_SRC_ALPHA,GL_ONE_MINUS_SRC_ALPHA)
            glDepthMask(GL_FALSE)
            self.gpu.desenhar(self.sombras[0],textura=self.textura_sombra,luz=False,quantidade=self.sombras[1])
            glDepthMask(GL_TRUE)
            glDisable(GL_BLEND)
            recurso,n=self.animais
            self.fauna.exibir(recurso,n,vp,self.animal.modo,t,.18 if self.tema=="faroeste" else .94,False)
        if self.tema=="faroeste":
            self.efeito("fumaca",p,v,t,translacao(TRILHO_X,7.2,z+2.)@rotacao(90)@escala(2.8,2.5,1.8),baixa)
            # Percurso aberto na rua transversal, a leste da ferrovia.
            x=12*sin(.35*t)
            self.efeito("tumbleweed",p,v,t,translacao(x,1.28,-14)@rotacao(-x*44,"z")@escala(2.2),baixa)
            if chuva:
                for px,pz in ((-12,3),(12,-9),(5,16)):
                    self.efeito("poeira",p,v,t+pz,translacao(px,1.4,pz)@escala(6,3,4),baixa)
            self.efeito("poeira",p,v,t,translacao(x-1.2,.72,-14)@escala(2.5,1.6,1.5),baixa)
        else:
            self.efeito("lago",p,v,t,translacao(-16,.19,-5.4)@escala(6.5,.9,8),baixa)
            for x,z in self.tochas:
                self.efeito("fogo",p,v,t,translacao(x,4.17,z)@escala(.52,.93,.52),baixa)
            if chuva:
                for z in (-17,18,-37):
                    self.efeito("areia",p,v,t+z,translacao(1,2.2,z)@escala(22,4.6,5.4),baixa)
                for x,z in ((-7,24),(13,-27)):
                    self.efeito("poeira",p,v,t+x,translacao(x,2.1,z)@escala(8.5,4.8,4.),baixa)

    def liberar(self):
        self.fauna.liberar()
        self.fx.liberar()
