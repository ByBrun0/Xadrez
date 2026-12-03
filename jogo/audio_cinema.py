"""Som procedural em WAV. Sem mixer ou dependência externa no Windows."""
from pathlib import Path
import wave

import numpy as np

from jogo.cinematica import ROTEIRO

try:
    import winsound
except ImportError:
    winsound = None


def gerar(caminho, chave, segundos):
    taxa = 22050
    faixa = np.zeros(int(segundos*taxa), dtype=np.float32)
    indice = 1 if chave == "intro" else ROTEIRO[chave.split("-")[0]][3]
    if chave=="intro":
        instantes = np.arange(.10,segundos-1.5,.56)
        notas = (0, 7, 12, 14, 12, 7, 4, 7)
    else:
        instantes = np.array((.10,.76,1.37,2.41,3.52,4.24))
        notas = (0, -5, -3, 0, -5, -12) if chave.endswith("derrota") else (0, 4, 7, 12, 16, 19)
        if chave.endswith("empate"):
            notas = (0, 7, 12, 7, 12, 0)
    for passo, instante in enumerate(instantes):
        inicio = int(instante*taxa)
        n = min(len(faixa)-inicio,int(taxa*(1.81+indice*.025)))
        t = np.arange(n)/taxa
        frequencia = 146.8 * 2**((notas[passo%len(notas)]+indice%4)/12)
        fase = 2*np.pi*frequencia*t
        ataque = np.minimum(1,t*26)
        decai = np.exp(-t*(1.45+indice*.20))*np.minimum(1,(len(faixa)-inicio-np.arange(n))/(taxa*.15))
        som = np.sin(fase)+.23*np.sin(fase*(2+indice*.037))
        faixa[inicio:inicio+n] += som*ataque*decai*(.091 if chave=="intro" else .14)
    if chave.startswith(("faroeste-","mares-","ventos-","dia-")):
        comeco = int(taxa*3.05)
        t = np.arange(min(len(faixa)-comeco,int(taxa*1.8)))/taxa
        if chave.startswith("faroeste-"):
            sinal = np.sin(2*np.pi*337*t)+.31*np.sin(2*np.pi*451*t)
            envelope = np.clip(t*6,0,1)*np.exp(-2.2*t)*(.60+.40*np.sin(19*t)**2)
        else:
            rng = np.random.default_rng(31+indice)
            bruto = rng.standard_normal(len(t))
            sinal = np.convolve(bruto,np.ones(36)/8.,mode="same")
            envelope = np.sin(np.pi*t/1.8)**2
        faixa[comeco:comeco+len(t)] += .11*sinal*envelope
    caminho.parent.mkdir(parents=True,exist_ok=True)
    with wave.open(str(caminho),"wb") as saida:
        saida.setparams((1,2,taxa,0,"NONE","not compressed"))
        saida.writeframes((np.clip(faixa,-1,1)*32767).astype("<i2").tobytes())


class AudioCinema:
    def __init__(self, pasta):
        self.pasta = Path(pasta) if pasta else None
        self.ativo = False

    def tocar(self, cinema):
        if not self.pasta or winsound is None:
            return
        chave = "intro"
        caminho = self.pasta / f"{chave}.wav"
        try:
            if not caminho.exists():
                gerar(caminho,chave,cinema.duracao)
            winsound.PlaySound(str(caminho),winsound.SND_FILENAME|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
            self.ativo = True
        except (OSError,RuntimeError,wave.Error):
            pass

    def parar(self):
        if self.ativo:
            try:
                winsound.PlaySound(None,0)
            except RuntimeError:
                pass
            self.ativo = False
