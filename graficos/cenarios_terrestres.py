"""Degraus de pedra da clareira."""
from .malhas import chanfrada, translacao


def floresta(estatico, baixa):
    degrau = chanfrada(3.0,.34,1.4)
    for z in (-8.7,8.7):
        estatico.juntar(degrau,translacao(0,.08,z),(.46,.54,.36))
        for x in (-2.4,2.4):
            estatico.juntar(chanfrada(.7,1.65,.7),translacao(x,.82,z),(.42,.48,.34))
