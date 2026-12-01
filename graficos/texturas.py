"""Texturas originais e repetíveis para os materiais da praça."""
import numpy as np
from PIL import Image


def ruido_periodico(gerador, tamanho, colunas, linhas):
    grade = gerador.uniform(-1, 1, (linhas, colunas))
    x = np.arange(tamanho) * colunas / tamanho
    y = np.arange(tamanho) * linhas / tamanho
    coluna, linha = x.astype(int), y.astype(int)
    peso_x, peso_y = x - coluna, y - linha
    peso_x = peso_x * peso_x * (3 - 2 * peso_x)
    peso_y = (peso_y * peso_y * (3 - 2 * peso_y))[:, None]
    seguinte = (coluna + 1) % colunas
    acima = grade[linha[:, None], coluna] * (1 - peso_x) + grade[linha[:, None], seguinte] * peso_x
    linha = (linha + 1) % linhas
    abaixo = grade[linha[:, None], coluna] * (1 - peso_x) + grade[linha[:, None], seguinte] * peso_x
    return acima * (1 - peso_y) + abaixo * peso_y


def criar(tamanho=1024):
    gerador = np.random.default_rng(26)
    amplo = ruido_periodico(gerador, tamanho, 7, 7)
    medio = ruido_periodico(gerador, tamanho, 37, 37)
    grao = gerador.uniform(-1, 1, (tamanho, tamanho))
    fibras = ruido_periodico(gerador, tamanho, 5, 120)
    ondas = np.sin(2 * np.pi * (19 * np.arange(tamanho)[:, None] / tamanho + 0.24 * amplo))
    materiais = {
        "pedra": ((236, 228, 211), 9 * amplo + 10 * medio + 8 * grao),
        "madeira": ((229, 204, 169), 11 * fibras + 10 * ondas + 7 * amplo + 4 * grao),
        "piso": ((215, 207, 192), 10 * amplo + 8 * medio + 7 * grao),
        "bacias": ((221, 198, 165), 14 * amplo + 6 * medio + 4 * grao),
    }
    return {
        nome: Image.fromarray(np.clip(np.array(cor) + relevo[..., None], 0, 255).astype(np.uint8))
        for nome, (cor, relevo) in materiais.items()
    }
