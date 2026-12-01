"""Composição da cena 3D com brilho e desfoque fora da região focal."""
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader
from OpenGL.raw.GL.VERSION.GL_1_1 import glTexImage2D as alocar_imagem


VERTEX = """#version 330 core
out vec2 uv;
void main() {
    uv = vec2(float((gl_VertexID << 1) & 2),float(gl_VertexID & 2));
    gl_Position = vec4(uv*2.-1.,0.,1.);
}
"""

FRAGMENT = """#version 330 core
in vec2 uv;
out vec4 fragmento;
uniform sampler2D corCena;
uniform sampler2D profCena;
uniform float bloom;
uniform float desfoque;
uniform float foco;
uniform float longe;
void main() {
    vec2 pixel = 1./vec2(textureSize(corCena,0));
    vec3 centro = texture(corCena,uv).rgb;
    float d = texture(profCena,uv).r;
    float profundidade = .1*longe/(longe - d*(longe-.1));
    float confusao = min(2.5,abs(profundidade-foco)*.055)*desfoque;
    vec3 cor = vec3(0.);
    vec3 aura = vec3(0.);
    const vec2 eixos[4] = vec2[4](vec2(1,0),vec2(-1,0),vec2(0,1),vec2(0,-1));
    for (int i=0;i<4;i++) {
        vec2 eixo = eixos[i]*pixel;
        cor += texture(corCena,uv+eixo*confusao).rgb;
        vec3 luz = texture(corCena,uv+eixo*5.).rgb;
        aura += max(vec3(0.),luz-.79);
    }
    fragmento = vec4(mix(centro,cor*.25,min(confusao*.29,.64))+aura*bloom*.45,1.);
}
"""


class PosProcessamento:
    def __init__(self):
        self.fbo = glGenFramebuffers(1)
        self.texturas = glGenTextures(2)
        self.vao = glGenVertexArrays(1)
        self.programa = compileProgram(compileShader(VERTEX,GL_VERTEX_SHADER),
                                      compileShader(FRAGMENT,GL_FRAGMENT_SHADER))
        self.uniformes = {nome:glGetUniformLocation(self.programa,nome)
                          for nome in ("corCena","profCena","bloom","desfoque","foco","longe")}
        self.dimensoes = (0,0)
        self.disponivel = False

    def iniciar(self,largura,altura):
        glBindFramebuffer(GL_FRAMEBUFFER,self.fbo)
        if self.dimensoes!=(largura,altura):
            for textura,interno,formato,tipo,anexo,filtro in (
                    (self.texturas[0],GL_RGBA8,GL_RGBA,GL_UNSIGNED_BYTE,GL_COLOR_ATTACHMENT0,GL_LINEAR),
                    (self.texturas[1],GL_DEPTH24_STENCIL8,GL_DEPTH_STENCIL,GL_UNSIGNED_INT_24_8,
                     GL_DEPTH_STENCIL_ATTACHMENT,GL_NEAREST)):
                glBindTexture(GL_TEXTURE_2D,textura)
                alocar_imagem(GL_TEXTURE_2D,0,interno,largura,altura,0,formato,tipo,None)
                for nome in (GL_TEXTURE_MIN_FILTER,GL_TEXTURE_MAG_FILTER):
                    glTexParameteri(GL_TEXTURE_2D,nome,filtro)
                for nome in (GL_TEXTURE_WRAP_S,GL_TEXTURE_WRAP_T):
                    glTexParameteri(GL_TEXTURE_2D,nome,GL_CLAMP_TO_EDGE)
                glFramebufferTexture2D(GL_FRAMEBUFFER,anexo,GL_TEXTURE_2D,textura,0)
            self.dimensoes = largura,altura
            self.disponivel = glCheckFramebufferStatus(GL_FRAMEBUFFER)==GL_FRAMEBUFFER_COMPLETE
        if not self.disponivel:
            glBindFramebuffer(GL_FRAMEBUFFER,0)
        return self.disponivel

    def compor(self,brilho,desfoque,foco,longe):
        glBindFramebuffer(GL_FRAMEBUFFER,0)
        glViewport(0,0,*self.dimensoes)
        glDisable(GL_DEPTH_TEST)
        glUseProgram(self.programa)
        for i,nome in enumerate(("corCena","profCena")):
            glActiveTexture(GL_TEXTURE0+i)
            glBindTexture(GL_TEXTURE_2D,self.texturas[i])
            glUniform1i(self.uniformes[nome],i)
        for nome,valor in (("bloom",brilho),("desfoque",desfoque),("foco",foco),("longe",longe)):
            glUniform1f(self.uniformes[nome],valor)
        glBindVertexArray(self.vao)
        glDrawArrays(GL_TRIANGLES,0,3)
        glActiveTexture(GL_TEXTURE0)
        glEnable(GL_DEPTH_TEST)

    def liberar(self):
        glDeleteTextures(self.texturas)
        glDeleteFramebuffers(1,[self.fbo])
        glDeleteVertexArrays(1,[self.vao])
        glDeleteProgram(self.programa)
