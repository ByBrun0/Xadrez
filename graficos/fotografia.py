"""Grava o framebuffer da praça, antes da troca de buffers."""
from datetime import datetime

from OpenGL.GL import GL_RGB, GL_UNSIGNED_BYTE, GL_PACK_ALIGNMENT, glPixelStorei, glReadPixels
from PIL import Image


def salvar_foto(pasta, largura, altura):
    pasta.mkdir(parents=True, exist_ok=True)
    caminho = pasta / datetime.now().strftime("praca-%Y%m%d-%H%M%S-%f.png")
    glPixelStorei(GL_PACK_ALIGNMENT, 1)
    try:
        pixels = glReadPixels(0, 0, largura, altura, GL_RGB, GL_UNSIGNED_BYTE)
    finally:
        glPixelStorei(GL_PACK_ALIGNMENT, 4)
    imagem = Image.frombytes("RGB", (largura, altura), pixels)
    imagem.transpose(Image.Transpose.FLIP_TOP_BOTTOM).save(caminho)
    return caminho
