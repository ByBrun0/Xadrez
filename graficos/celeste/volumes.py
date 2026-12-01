"""Volumes de densidade e iluminação em coordenadas locais (textura Z,Y,X)."""
import numpy as np


def ruido_periodico(n, rng):
    """Soma de grades aleatórias periódicas, interpoladas com tangentes nulas."""
    total = np.zeros((n,n,n), np.float32)
    for frequencia, peso in ((4,.52),(8,.26),(16,.14),(32,.08)):
        grade = rng.random((frequencia,)*3, dtype=np.float32)
        t = np.arange(n)*frequencia/n
        i = t.astype(int)
        f = (t-i)**2*(3-2*(t-i))
        for eixo in range(3):
            forma = [1,1,1]
            forma[eixo] = n
            grade = np.take(grade,i,axis=eixo)*(1-f.reshape(forma))+np.take(grade,(i+1)%frequencia,axis=eixo)*f.reshape(forma)
        total += peso*grade
    return total


def fase_volume(seed):
    return np.random.default_rng(seed+4387).uniform(-np.pi,np.pi)


def campo(tipo, seed, n):
    variacao = {"cirros":13,"poente":29,"mar":41,"raios":53}.get(tipo,0)
    rng = np.random.default_rng(seed+variacao)
    ruido = ruido_periodico(n,rng)
    detalhe = ruido_periodico(n,rng)
    eixo = (np.arange(n,dtype=np.float32)+.5)*2/n-1
    z,y,x = np.meshgrid(eixo,eixo,eixo,indexing="ij",sparse=True)
    r = np.sqrt(x*x+z*z)
    fase = fase_volume(seed)
    ondula = ruido-.5
    borda = np.minimum(1,(1-np.maximum(np.maximum(abs(x),abs(y)),abs(z)))*12)
    if tipo in ("cumulos","poente","mar","raios","cirros"):
        if tipo=="cirros":
            d = np.zeros_like(ruido)
            for i in range(9):
                meio = (i-4)*.066
                curva = meio+.12*np.sin(2.7*x+fase+i*.12)+.14*x*x
                pena = z-curva-.12*x
                altura = y-.15*x-.10*np.sin(4*x+i*.1)-meio*.20
                inicio = -.80+rng.uniform(-.10,.28)
                comprimento = np.exp(-((x-inicio-.60)/.59)**4)
                d += comprimento*np.exp(-pena**2/.0015-altura**2/.006)*(.23+ruido*.45)
            d *= np.clip(.85+3*ondula,0,1.7)
        elif tipo=="mar":
            topo = -.15+.52*ondula+.080*np.sin(10*x+fase)*np.cos(11*z)+.070*np.sin(13*z+8*x+fase)+.18*(detalhe-.5)
            d = np.clip((topo-y)*7,0,1)*np.exp(-42*(y+.21)**2)*(1.4-.35*r*r)
        else:
            massa = np.full_like(ruido,-4.)
            for i in range(16):
                cx,cz = rng.uniform(-.61,.61),rng.uniform(-.38,.38)
                cy = .16+.13*np.cos(cx*4) + rng.uniform(-.1,.12)
                largura, altura = rng.uniform(.23,.46),rng.uniform(.24,.43)
                if tipo=="poente":
                    cy = -.04+.17*np.sin(5*cx+fase)+.17*cz
                    largura *= 1.34
                    altura *= .51
                if tipo=="raios":
                    cx = (-1 if i%2 else 1)*(.27+abs(cx)*.58)
                    cy += .24
                dist = ((x-cx)/largura)**2+((y-cy)/altura)**2+((z-cz)/(.83*largura))**2
                massa = np.maximum(massa,1-dist)
            d = (massa+2.45*ondula+.72*(detalhe-.5)) * 2.4
            if tipo=="poente":
                d = np.maximum(d,np.exp(-70*(y+.19+.07*np.sin(x*3))**2-2*r*r)*(ruido-.28)*2)
        densidade = np.clip(d,0,1)*borda
        # Profundidade óptica acumulada na direção da luz superior esquerda.
        sombra = np.zeros_like(densidade)
        for passo in range(1,11):
            k = max(1,round(n*passo*.014))
            amostra = np.roll(densidade,(k,-k,-k),axis=(0,1,2))
            amostra[:k] = 0
            amostra[:,-k:] = 0
            amostra[:,:,-k:] = 0
            sombra += amostra
        luz = np.exp(-.32*sombra)
        frio, quente = ((.26,.36,.53),(1,.985,.91))
        if tipo=="poente":
            frio,quente = ((.36,.16,.35),(1,.62,.29))
        cores = [a+(b-a)*luz for a,b in zip(frio,quente)]
        if tipo=="raios":
            feixe = np.zeros_like(densidade)
            for i,(centro,espessura,brilho) in enumerate(((-.22,.024,.67),(-.08,.047,1.),(.09,.018,.55),(.19,.033,.72))):
                descida = np.maximum(0,.36-y)
                cx = centro+(.14+.34*centro)*y
                largura = espessura*(1+.75*descida)
                feixe += brilho*np.exp(-((x-cx)/largura)**2-((z-.09*np.sin(i))/.20)**2)
            feixe *= np.clip((.39-y)*3,0,1)*(.62+.38*ruido)*np.exp(-1.5*np.maximum(0,-y))*borda
            cores = [(c*densidade+tom*feixe)/np.maximum(.001,densidade+feixe)
                     for c,tom in zip(cores,(1,.87,.53))]
            densidade += feixe
    elif tipo=="aurora":
        cortina = z-.38*np.sin(x*4+fase+y*.45)-.12*np.sin(10*x+fase)
        base = -.45+.11*np.cos(5*x+fase)
        h = y-base
        estrias = .45+.55*np.sin(65*x+7*detalhe+fase)**2
        densidade = np.exp(-105*cortina**2)*np.clip(h*28,0,1)*np.exp(-2.9*np.maximum(h,0))*estrias
        grad = np.clip(h*1.6,0,1)
        cores = [.12+.58*grad, .98-.65*grad, .54+.44*grad]
    elif tipo=="galaxia":
        ang = np.arctan2(z,x)
        bracos = (.5+.5*np.cos(3*(ang-3.8*np.log(r+.12))+fase+2.7*ondula))**3
        disco = np.exp(-abs(y)/(.035+.055*r)-2.1*r*r)
        nucleo = np.exp(-19*r*r-70*y*y)
        densidade = disco*(.10+bracos*(.5+2*ruido))+2*nucleo
        quente = np.clip(nucleo*2+.15*bracos,0,1)
        poeira = np.clip((detalhe-.49)*6,0,.69)*bracos
        cores = [(.48+.52*quente)*(1-.45*poeira),(.59+.23*quente)*(1-.7*poeira),(.99-.50*quente)*(1-.7*poeira)]
    elif tipo=="nebulosa":
        casca = np.sqrt((x+.21*np.sin(3*y+fase))**2+(1.25*y)**2+(.9*z)**2)
        densidade = np.exp(-18*(casca-.52+1.4*ondula)**2)*np.maximum(0,ruido-.34)*3.6
        densidade *= np.clip(3.5*(detalhe-.20),.13,1.5)
        tom = np.clip(.5+2.4*(detalhe-.5)+x*.46,0,1)
        cores = [.18+.78*tom,.73-.41*tom,.87-.19*tom]
    else:
        raise ValueError(tipo)
    janela = np.clip((1.0-(x*x+.72*y*y+z*z))/.28,0,1)
    alfa = np.clip(densidade*borda*janela,0,1)
    canais = np.broadcast_arrays(*cores,alfa)
    return np.ascontiguousarray(np.clip(np.stack(canais,axis=-1)*255,0,255),dtype=np.uint8)

