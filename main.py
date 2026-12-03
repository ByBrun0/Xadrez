"""Entrada do jogo. Recursos gráficos têm o mesmo ciclo de vida da janela."""
from time import perf_counter

import glfw
from OpenGL.GL import *

from graficos.camera import Camera
from graficos.cena import Cena
from graficos.fotografia import salvar_foto
from jogo.interface import Interface
from jogo.salvamento import ARQUIVO


def criar_janela(visivel=True):
    if not glfw.init():
        raise RuntimeError("Não foi possível iniciar o GLFW.")
    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR,3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR,3)
    glfw.window_hint(glfw.OPENGL_PROFILE,glfw.OPENGL_CORE_PROFILE)
    glfw.window_hint(glfw.VISIBLE,visivel)
    glfw.window_hint(glfw.STENCIL_BITS,8)
    janela=glfw.create_window(1100,800,"Praça dos Dois Jogos",None,None)
    if not janela:
        glfw.terminate()
        raise RuntimeError("Não foi possível abrir uma janela OpenGL 3.3, usado nas aulas 15–17.")
    glfw.make_context_current(janela)
    glfw.set_window_size_limits(janela,800,600,glfw.DONT_CARE,glfw.DONT_CARE)
    return janela


def main():
    janela=criar_janela()
    cena=None
    interface=None
    try:
        glfw.swap_interval(1)
        cena=Cena()
        interface=Interface(janela,Camera(),apresentar=True,arquivo_salvo=ARQUIVO)
        if interface.salvo:
            preferencias = interface.salvo[1]
            for nome in ("mapa", "colecao", "acabamento", "qualidade", "chuva"):
                setattr(interface, nome, preferencias[nome])
        cena.preparar_previas(interface)
        interface.abrir_intro(automatica=True)
        anterior=perf_counter()
        inicio_praca=anterior
        inicio_medicao=anterior
        soma=quadros=0
        while not glfw.window_should_close(janela):
            agora=perf_counter()
            dt=min(agora-anterior,0.1)
            anterior=agora
            interface.atualizar(dt)
            largura,altura=glfw.get_framebuffer_size(janela)
            if largura and altura:
                inicio=perf_counter()
                cena.desenhar(largura,altura,interface,agora-inicio_praca if interface.mapa_visual=="dia" else agora)
                if interface.foto_pendente:
                    interface.foto_pendente = False
                    try:
                        caminho = salvar_foto(ARQUIVO.parent / "Capturas", largura, altura)
                        glfw.set_window_title(janela, f"Foto salva · {caminho.name}")
                    except OSError:
                        glfw.set_window_title(janela, "Não foi possível gravar a foto")
                    interface.titulo = ""
                soma+=perf_counter()-inicio
                quadros+=1
                if agora-inicio_medicao>=2:
                    interface.metricas=f"{quadros/(agora-inicio_medicao):.0f} FPS  ·  CPU desenho {soma*1000/quadros:.1f} ms"
                    inicio_medicao=agora
                    soma=quadros=0
                glfw.swap_buffers(janela)
                glfw.poll_events()
            else:
                glfw.wait_events_timeout(0.1)
    finally:
        if interface:
            interface.turno_maquina.cancelar()
            interface.audio_cinema.parar()
            if not interface.salvar_partidas():
                print(interface.aviso_salvo)
        if cena:
            cena.liberar()
        glfw.terminate()


if __name__=="__main__":
    main()
