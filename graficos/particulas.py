"""Fontes e chuva da aula 25, adaptadas ao contexto OpenGL 3.3 da praça."""
import ctypes
import math

import numpy as np
from OpenGL.GL import (
    GL_ARRAY_BUFFER, GL_BLEND, GL_FALSE, GL_FLOAT, GL_FRAGMENT_SHADER,
    GL_LINES, GL_ONE_MINUS_SRC_ALPHA, GL_POINTS, GL_PROGRAM_POINT_SIZE,
    GL_SRC_ALPHA, GL_STATIC_DRAW, GL_TRUE, GL_VERTEX_SHADER, glBindBuffer,
    glBindVertexArray, glBlendFunc, glBufferData, glDeleteBuffers,
    glDeleteProgram, glDeleteVertexArrays, glDepthMask, glDisable,
    glDrawArrays, glEnable, glEnableVertexAttribArray, glGenBuffers,
    glGenVertexArrays, glGetUniformLocation, glUniform1f, glUniform1i,
    glUniformMatrix4fv, glUseProgram, glVertexAttribPointer,
)
from OpenGL.GL.shaders import compileProgram, compileShader

from jogo.configuracao import BRONZE
from .malhas import Malha, revolucao, translacao
from .escala_mundo import METROS_POR_UNIDADE,matrizes_em_metros


CENTROS_FONTES = ((-9.4, 0), (9.4, 0))
ALTURA_AGUA = 0.395
QUEDA = 9.8
JATOS = (240, 76)
GOTAS = (400, 128)

VERTICES = """
#version 330 core
layout(location=0) in vec3 origem;
layout(location=1) in vec3 velocidade;
layout(location=2) in vec3 ciclo;
layout(location=3) in float tipo;
uniform mat4 projecao;
uniform mat4 vista;
uniform float tempo;
uniform int noite;
uniform float conversaoMundo;
flat out int classe;
out vec4 tinta;

void main() {
    classe = int(tipo);
    float idade = mod(tempo + ciclo.y, ciclo.x);
    float fase = idade / ciclo.x;
    vec3 ponto = origem;
    if (classe == 2) {
        ponto += velocidade * (0.22 + 1.15 * fase);
        tinta = vec4(0.54, 0.91, 0.90, 0.38 * sin(3.14159 * fase));
    } else {
        // P = P0 + V0*t + 0.5*a*t², como na inicialização da fonte.
        vec3 aceleracao = vec3(classe == 1 ? 0.65 : 0.0, -9.8, 0.0);
        ponto += velocidade * idade + 0.5 * aceleracao * idade * idade;
        if (classe == 1) {
            // As duas extremidades seguem a direção da velocidade atual.
            ponto += ciclo.z * 0.040 * (velocidade + aceleracao * idade);
            ponto.y = max(0.04, ponto.y);
            float fade = smoothstep(0.0, 0.06, fase) * (1.0 - smoothstep(0.94, 1.0, fase));
            tinta = vec4(0.61, 0.76, 0.89, (0.11 + 0.24 * ciclo.z) * fade);
        } else {
            vec3 agua = noite == 1 ? vec3(0.36, 0.81, 0.93) : vec3(0.48, 0.86, 0.92);
            float fade = smoothstep(0.0, 0.045, fase) * (1.0 - smoothstep(0.9, 1.0, fase));
            tinta = vec4(mix(agua, vec3(0.92, 1.0, 0.99), ciclo.z), 0.88 * fade);
        }
    }
    gl_Position = projecao * vista * vec4(ponto*conversaoMundo, 1.0);
    gl_PointSize = clamp(93.0 / max(gl_Position.w/conversaoMundo, 1.0), 2.2, 6.0);
}
"""

FRAGMENTOS = """
#version 330 core
flat in int classe;
in vec4 tinta;
out vec4 fragmento;
void main() {
    float opacidade = tinta.a;
    if (classe == 0) {
        vec2 eixo = (gl_PointCoord - vec2(0.5)) * vec2(2.55, 2.0);
        opacidade *= 1.0 - smoothstep(0.40, 1.0, length(eixo));
    }
    fragmento = vec4(tinta.rgb, opacidade);
}
"""


def fontes_praca(leve=False):
    """Bacias de pedra, água e bicos nas laterais da praça."""
    segmentos = 24 if leve else 44
    perfil_bacia = (
        (0,.025),(1.83,.025),(1.86,.07),(1.77,.12),(1.73,.17),(1.64,.22),
        (1.62,.34),(1.70,.37),(1.75,.42),(1.75,.49),(1.67,.54),
        (1.48, .54), (1.40, .45), (1.37, .36), (0, .36),
    )
    perfil_metal = ((1.70,.38),(1.76,.414),(1.76,.435),(1.75,.449))
    perfil_bico = (
        (0, .36), (.29, .36), (.29, .42), (.21, .48), (.12, .51),
        (.11, .64), (.16, .655), (.16, .69), (0, .69),
    )
    bacia = revolucao(perfil_bacia, segmentos)
    filete = revolucao(perfil_metal, segmentos)
    bico = revolucao(perfil_bico, 14)
    malha = Malha()
    corpos = Malha()
    for x, z in CENTROS_FONTES:
        matriz = translacao(x, 0, z)
        corpos.juntar(bacia, matriz, (0.88, 0.86, 0.83))
        malha.juntar(filete, matriz, BRONZE)
        malha.juntar(bico, matriz, BRONZE)
    return corpos, malha


def _duracao(altura, velocidade_y):
    """Raiz positiva da equação do encontro com a superfície."""
    return (velocidade_y + math.sqrt(velocidade_y**2 + 2 * QUEDA * altura)) / QUEDA


def _dados_particulas():
    gerador = np.random.default_rng(25)
    vertices = []

    # Os centros se alternam no buffer para equilibrar os dois perfis de qualidade.
    for i in range(JATOS[0]):
        x, z = CENTROS_FONTES[i % len(CENTROS_FONTES)]
        angulo = gerador.uniform(0, math.tau)
        vertical = gerador.uniform(3.5, 5.5)
        vida = _duracao(0.69 - ALTURA_AGUA, vertical)
        raio_final = gerador.uniform(0.46, 1.33)
        if i % 7 < 2:
            raio_final *= 0.38
            vertical += 0.45
            vida = _duracao(0.69 - ALTURA_AGUA, vertical)
        radial = raio_final / vida
        vertices.append((
            x, 0.69, z, radial * math.cos(angulo), vertical, radial * math.sin(angulo),
            vida, gerador.uniform(0, vida), gerador.uniform(0.05, 0.93), 0,
        ))

    inicio_ondas = len(vertices)
    for x, z in CENTROS_FONTES:
        vida = 2.2
        for fase in (0.0, vida / 2):
            for segmento in range(32):
                for ponta in (0, 1):
                    angulo = math.tau * (segmento + ponta) / 32
                    vertices.append((
                        x, ALTURA_AGUA + 0.014, z, math.cos(angulo), 0, math.sin(angulo),
                        vida, fase, 0, 2,
                    ))

    inicio_chuva = len(vertices)
    for _ in range(GOTAS[0]):
        # Reaproveita as gotas na periferia, com a área de jogo livre.
        x, z = gerador.uniform(-17, 17, 2)
        while abs(x) < 7.1 and abs(z) < 6.6:
            x, z = gerador.uniform(-17, 17, 2)
        y = gerador.uniform(8.5, 13)
        vertical = gerador.uniform(-8.0, -5.2)
        vida = _duracao(y - 0.04, vertical)
        idade = gerador.uniform(0, vida)
        lateral = gerador.uniform(-0.24, 0.24)
        for ponta in (0, 1):
            vertices.append((x, y, z, lateral, vertical, 0, vida, idade, ponta, 1))

    return np.asarray(vertices, dtype=np.float32), inicio_ondas, inicio_chuva


class ParticulasPraca:
    """Dois lotes sobre um buffer estático, com trajetórias avaliadas pelo shader."""

    def __init__(self):
        self.programa = compileProgram(compileShader(VERTICES, GL_VERTEX_SHADER),
                                      compileShader(FRAGMENTOS, GL_FRAGMENT_SHADER))
        self.uniformes = {nome: glGetUniformLocation(self.programa, nome)
                          for nome in ("projecao", "vista", "tempo", "noite", "conversaoMundo")}
        dados, self.inicio_ondas, self.inicio_chuva = _dados_particulas()
        self.vao = glGenVertexArrays(1)
        self.vbo = glGenBuffers(1)
        glBindVertexArray(self.vao)
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, dados.nbytes, dados, GL_STATIC_DRAW)
        for local, tamanho, deslocamento in ((0, 3, 0), (1, 3, 12), (2, 3, 24), (3, 1, 36)):
            glEnableVertexAttribArray(local)
            glVertexAttribPointer(local, tamanho, GL_FLOAT, GL_FALSE, 40,
                                  ctypes.c_void_p(deslocamento))
        glBindVertexArray(0)
        self.tempo_inicial = None

    def desenhar(self, projecao, vista, tempo, *, noite=False, baixa=False, chuva=False, fontes=True):
        if not (chuva or fontes):
            return
        if self.tempo_inicial is None or tempo < self.tempo_inicial:
            self.tempo_inicial = tempo
        glUseProgram(self.programa)
        projecao,vista = matrizes_em_metros(projecao,vista)
        glUniform1f(self.uniformes["conversaoMundo"],METROS_POR_UNIDADE)
        glUniformMatrix4fv(self.uniformes["projecao"], 1, GL_TRUE, np.asarray(projecao, dtype=np.float32))
        glUniformMatrix4fv(self.uniformes["vista"], 1, GL_TRUE, np.asarray(vista, dtype=np.float32))
        glUniform1f(self.uniformes["tempo"], (tempo - self.tempo_inicial) % 3600)
        glUniform1i(self.uniformes["noite"], noite)
        glBindVertexArray(self.vao)

        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glEnable(GL_PROGRAM_POINT_SIZE)
        glDepthMask(GL_FALSE)
        try:
            if fontes:
                glDrawArrays(GL_POINTS, 0, JATOS[int(baixa)])
            inicio = self.inicio_ondas if fontes else self.inicio_chuva
            quantidade = self.inicio_chuva - inicio
            if chuva:
                quantidade += GOTAS[int(baixa)] * 2
            glDrawArrays(GL_LINES, inicio, quantidade)
        finally:
            glDepthMask(GL_TRUE)
            glDisable(GL_PROGRAM_POINT_SIZE)
            glDisable(GL_BLEND)

    def liberar(self):
        glDeleteVertexArrays(1, [self.vao])
        glDeleteBuffers(1, [self.vbo])
        glDeleteProgram(self.programa)
