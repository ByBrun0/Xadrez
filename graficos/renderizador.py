"""Buffers de vértices e shaders, conforme os exemplos das aulas 15–17."""
import ctypes

import numpy as np
from .escala_mundo import METROS_POR_UNIDADE,matrizes_em_metros
from OpenGL.GL import *
from OpenGL.GL.shaders import compileProgram, compileShader
from .materiais import FOSCO

VERTEX = """
#version 330 core
layout(location=0) in vec3 posicao;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 uv;
layout(location=3) in vec3 corVertice;
layout(location=4) in mat4 matrizInstancia;
layout(location=8) in vec3 corInstancia;
uniform bool instanciado;
uniform bool instanciaColorida;
uniform mat4 modelo;
uniform mat4 vista;
uniform mat4 projecao;
uniform float conversaoMundo;
layout(location=9) in vec3 insercao;
uniform vec2 brisa;
uniform bool botanica;
out float tecido;
uniform vec3 ondas;
uniform int agua;
uniform int iluminado;
out vec3 normalMundo;
out vec2 coordenada;
out vec3 corMalha;
out vec3 posicaoMundo;
out float profundidadeVista;
out float cristaAgua;
void main() {
    vec3 ponto = posicao;
    vec3 n = normal;
    cristaAgua = 0.0;
    if (agua != 0) {
        // Aula 27: soma de ondas e derivadas parciais no plano XZ.
        float escalaOnda = mix(1.0, 2.6, min(1.0,ondas.z));
        float a = 4.5*ponto.x*escalaOnda + 1.8*ondas.x;
        float b = 5.0*ponto.z*escalaOnda + 1.3*ondas.x;
        float c = 6.0*(ponto.x+ponto.z)*escalaOnda - 2.5*ondas.x;
        float terceira = ondas.y;
        float h = .019*sin(a) + .010*cos(b) + terceira*.005*sin(c);
        float raio = length(ponto.xz);
        float t = clamp((raio-1.18)/.25, 0.0, 1.0);
        float margem = 1.0-t*t*(3.0-2.0*t);
        vec2 dm = -6.0*t*(1.0-t)*ponto.xz / (.25*max(raio,.001));
        vec2 d = escalaOnda*margem*(vec2(.0855*cos(a),-.050*sin(b))+.030*terceira*cos(c))+h*dm;
        cristaAgua = h*margem/.034;
        ponto.y += h*margem;
        n = normalize(vec3(-d.x,1.0,-d.y));
    }
    mat4 mundoModelo = instanciado ? modelo * matrizInstancia : modelo;
    tecido = botanica ? (uv.x > .5 ? 1. : (uv.x < -1.5 ? -1. : 0.)) : 0.;
    if (botanica) {
        float fase = brisa.x + dot(mundoModelo[3].xz,vec2(.13,.17));
        float rajada = brisa.y*(.045*sin(fase)+.019*sin(2.3*fase));
        if (tecido > .5) {
            float giro = brisa.y*.19*sin(brisa.x*4.7+dot(insercao,vec3(9.,13.,7.))+fase);
            mat2 balanco = mat2(cos(giro),sin(giro),-sin(giro),cos(giro));
            ponto.xy = insercao.xy + balanco*(ponto.xy-insercao.xy);
            n.xy = balanco*n.xy;
        }
        ponto.x += rajada*ponto.y*ponto.y;
        n.y -= 2.*rajada*ponto.y*n.x;
    }
    vec4 mundo = mundoModelo * vec4(ponto, 1.0);
    if (iluminado == 1 || agua != 0) {
        mat3 eixos = mat3(mundoModelo);
        if (instanciado) {
            // As instâncias usam rotação e escala ortogonal, sem cisalhamento.
            vec3 normas = vec3(dot(eixos[0],eixos[0]),dot(eixos[1],eixos[1]),
                               dot(eixos[2],eixos[2]));
            n = eixos * (n / normas);
        } else {
            n = transpose(inverse(eixos)) * n;
        }
    }
    vec4 naVista = vista * vec4(mundo.xyz*conversaoMundo,mundo.w);
    gl_Position = projecao * naVista;
    profundidadeVista = -naVista.z/conversaoMundo;
    posicaoMundo = mundo.xyz;
    normalMundo = n;
    coordenada = uv;
    corMalha = instanciaColorida ? corVertice*corInstancia : corVertice;
}
"""
FRAGMENT = """
#version 330 core
in vec3 normalMundo;
in vec2 coordenada;
in vec3 corMalha;
in vec3 posicaoMundo;
in float profundidadeVista;
in float cristaAgua;
in float tecido;
uniform vec3 cor;
uniform sampler2D imagem;
uniform int texturizado;
uniform int iluminado;
uniform vec3 ambiente;
uniform vec3 corLuz;
uniform vec3 direcaoLuz;
uniform vec3 olho;
uniform vec3 corEspecular;
uniform vec2 acabamento;
uniform vec3 postes[6];
uniform int noite;
uniform int quantidadePostes;
uniform float pulsacao;
uniform vec3 ceuSuperior;
uniform vec3 ceuInferior;
uniform float alturaCena;
uniform vec2 alcanceAtmosfera;
uniform float sombra;
uniform int agua;
uniform vec3 ondas;
uniform float opacidade;
uniform float emissao;
uniform int nivelReflexo;
uniform int passosNevoa;
out vec4 fragmento;
float phong(vec3 normal, vec3 luz, vec3 observador, float difusa) {
    if (acabamento.x == 0.0 || difusa <= 0.0) return 0.0;
    vec3 reflexo = reflect(-luz, normal);
    return acabamento.x * pow(max(dot(reflexo, observador), 0.0), acabamento.y);
}

void main() {
    if (sombra > 0.0) {
        if (any(greaterThan(abs(posicaoMundo.xz), vec2(4.0)))) discard;
        fragmento = vec4(0.08, 0.06, 0.055, sombra);
        return;
    }
    vec4 base = vec4(cor * corMalha, 1.0);
    if (agua != 0) {
        // Aula 27: reflexão procedural do céu e aproximação de Schlick.
        vec3 n = normalize(normalMundo);
        vec3 v = normalize(olho-posicaoMundo);
        vec3 reflexo = reflect(-v, n);
        float fresnel = .04+.96*pow(1.0-max(dot(n,v),0.0),4.0);
        vec3 ceu = mix(ceuInferior,ceuSuperior,pow(max(reflexo.y,0.0),.6));
        float direcaoRefletida = max(dot(reflexo,normalize(direcaoLuz)),0.0);
        float brilho = pow(direcaoRefletida,nivelReflexo==0 ? 32. : 88.);
        if (nivelReflexo==2)
            brilho = .68*brilho+.16*pow(direcaoRefletida,23.);
        if (ondas.z > .5) {
            // Faixa luminosa no horizonte refletido. As normais das ondas
            // quebram a faixa em reflexos móveis mesmo na câmera de jogo.
            float faixa = exp(-abs(reflexo.y-.57)*5.8);
            fresnel = .20+.80*pow(1.0-max(dot(n,v),0.0),3.5);
            ceu += vec3(.57,.37,.64)*faixa;
            brilho += .24*pow(max(dot(reflexo,normalize(direcaoLuz)),0.0),14.0);
            float crista = smoothstep(.40,.84,cristaAgua);
            base.rgb += vec3(.12,.13,.23)*crista;
            ceu += vec3(.18,.14,.24)*crista;
        }
        if (ondas.z > 2.5) {
            vec2 p = posicaoMundo.xz;
            float lateral = exp(-abs(abs(p.x)-9.8+.23*sin(p.y*4.3+ondas.x*2.))*1.18);
            float linha = .35+.65*pow(.5+.5*cos(p.y*.66),8.);
            base.rgb = vec3(.055,.067,.13)+vec3(.62,.28,.075)*lateral*linha;
            ceu *= .45;
        }
        float alfa = opacidade;
        if (ondas.z > 1.5)
            alfa = mix(alfa, 1.0, smoothstep(13., 34., length(posicaoMundo.xz)));
        vec3 superficie = mix(base.rgb,ceu,fresnel)+corLuz*brilho*.75;
        if (ondas.z > 1.5) {
            float distancia = length(posicaoMundo.xz);
            float faixa = clamp(gl_FragCoord.y/alturaCena,0.,1.);
            superficie = mix(superficie,mix(ceuInferior,ceuSuperior,faixa),
                             smoothstep(64.,82.,distancia));
        }
        fragmento = vec4(superficie,mix(alfa, 1.0, fresnel*.65));
        return;
    }
    if (texturizado == 1) base *= texture(imagem, coordenada);
    if (tecido > .5) {
        float lateral = abs(coordenada.y);
        float nervura = 1.-smoothstep(.012,.055,lateral);
        float veio = abs(fract((coordenada.x-.18*lateral)*7.)-.5);
        base.rgb *= .96+.23*nervura+.095*(1.-smoothstep(.015,.08,veio))*(1.-lateral);
    }
    if (tecido < -.5) {
        float fibra = coordenada.x*170.+2.*sin(21.*coordenada.y+coordenada.x*12.);
        base.rgb *= .92+.12*sin(fibra)+.05*sin(2.7*fibra);
    }
    base.a *= opacidade;
    if (iluminado == 1) {
        vec3 n = normalize(normalMundo);
        vec3 direcao = normalize(direcaoLuz);
        vec3 observador = normalize(olho - posicaoMundo);
        if (tecido > .5 && !gl_FrontFacing) n = -n;
        float luz = max(dot(n, direcao), 0.0);
        float apoio = max(dot(n, normalize(vec3(0.7, 0.3, 0.8))), 0.0);
        vec3 luzTotal = ambiente + luz * corLuz + apoio * 0.08;
        luzTotal += max(tecido,0.)*.24*max(-dot(n,direcao),0.)*corLuz;
        vec3 brilho = corLuz * phong(n, direcao, observador, luz);
        if (noite == 1) {
            for (int i = 0; i < quantidadePostes; i++) {
                vec3 vetor = postes[i] - posicaoMundo;
                vec3 direcaoLocal = normalize(vetor);
                float difusa = max(dot(n, direcaoLocal), 0.0);
                float intensidade = i < 4 ? 1.05 : 1.5;
                vec3 energia = vec3(1.0, 0.70, 0.32) * intensidade * pulsacao /
                               (1.0 + 0.18 * dot(vetor, vetor));
                luzTotal += energia * difusa;
                brilho += energia * phong(n, direcaoLocal, observador, difusa);
            }
        }
        base.rgb = base.rgb * luzTotal + brilho * corEspecular + cor * corMalha * emissao;
    }
    if (iluminado > 0) {
        float atmosfera = smoothstep(alcanceAtmosfera.x, alcanceAtmosfera.y, profundidadeVista);
        float alturaCeu = clamp(gl_FragCoord.y / alturaCena, 0.0, 1.0);
        vec3 horizonte = mix(ceuInferior, ceuSuperior, alturaCeu);
        if (passosNevoa > 0 && profundidadeVista > 23.) {
            float camada = 0.;
            for (int i=0;i<passosNevoa;i++) {
                float t = (float(i)+.5)/float(passosNevoa);
                float alturaMundo = mix(olho.y,posicaoMundo.y,t);
                camada += exp(-max(alturaMundo,0.)*.057);
            }
            float densidade = camada/float(passosNevoa);
            atmosfera = max(atmosfera,1.-exp(-densidade*max(0.,profundidadeVista-23.)*.007));
        }
        base.rgb = mix(base.rgb, horizonte, atmosfera);
    }
    fragmento = base;
}
"""


class Renderizador:
    def __init__(self):
        self.programa = compileProgram(compileShader(VERTEX, GL_VERTEX_SHADER),
                                      compileShader(FRAGMENT, GL_FRAGMENT_SHADER))
        self.uniformes = {nome: glGetUniformLocation(self.programa, nome) for nome in
                          ("modelo", "vista", "projecao", "cor", "imagem", "texturizado", "iluminado",
                           "ambiente", "corLuz", "direcaoLuz", "postes[0]", "noite",
                           "quantidadePostes", "pulsacao", "brisa", "botanica",
                           "ceuSuperior", "ceuInferior", "alturaCena", "alcanceAtmosfera",
                           "olho", "acabamento", "corEspecular", "sombra", "agua", "ondas")}
        for nome in ("instanciado","instanciaColorida","opacidade","emissao",
                     "nivelReflexo","passosNevoa","conversaoMundo"):
            self.uniformes[nome] = glGetUniformLocation(self.programa, nome)
        self.vbos_botanicos = set()
        self.recursos = []
        self.texturas = []
        self.instancias = []
        self.vaos_lotes = []
        self.buffers_lote = {}
        self.lotes_coloridos = set()
        self.estado = {}
        self.textura_ativa = None
        self.identidade = np.eye(4,dtype=np.float32)

    def malha(self, malha):
        dados = np.asarray(malha.vertices, dtype=np.float32)
        vao, vbo = glGenVertexArrays(1), glGenBuffers(1)
        glBindVertexArray(vao)
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER, dados.nbytes, dados, GL_STATIC_DRAW)
        botanica = dados.ndim == 2 and dados.shape[1] == 14
        if botanica:
            self.vbos_botanicos.add(vbo)
        self.atributos_malha(botanica)
        recurso = (vao, vbo, len(dados))
        self.recursos.append(recurso)
        return recurso

    @staticmethod
    def atributos_malha(botanica=False):
        atributos = ((0,3,0), (1,3,12), (2,2,24), (3,3,32))
        if botanica:
            atributos += ((9,3,44),)
        for local, tamanho, offset in atributos:
            glEnableVertexAttribArray(local)
            glVertexAttribPointer(local,tamanho,GL_FLOAT,GL_FALSE,56 if botanica else 44,ctypes.c_void_p(offset))

    def textura(self, imagem, mipmap=True):
        textura = glGenTextures(1)
        self.texturas.append(textura)
        self.atualizar_textura(textura, imagem, mipmap)
        return textura

    def substituir_malha(self, recurso, malha):
        dados = np.asarray(malha.vertices, dtype=np.float32)
        glBindBuffer(GL_ARRAY_BUFFER, recurso[1])
        glBufferData(GL_ARRAY_BUFFER, dados.nbytes, dados, GL_DYNAMIC_DRAW)
        return recurso[0], recurso[1], len(dados)

    def atualizar_textura(self, textura, imagem, mipmap=False):
        glBindTexture(GL_TEXTURE_2D, textura)
        self.textura_ativa = textura
        dados = imagem.convert("RGBA").transpose(1)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, *dados.size, 0,
                     GL_RGBA, GL_UNSIGNED_BYTE, dados.tobytes())
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER,
                        GL_LINEAR_MIPMAP_LINEAR if mipmap else GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_REPEAT)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_REPEAT)
        if mipmap:
            glGenerateMipmap(GL_TEXTURE_2D)

    def iniciar(self, projecao, vista, *, mundo=False):
        glUseProgram(self.programa)
        glActiveTexture(GL_TEXTURE0)
        olho = -vista[:3, :3].T @ vista[:3, 3]
        if mundo:
            projecao,vista = matrizes_em_metros(projecao,vista)
        self._uniforme("conversaoMundo",glUniform1f,METROS_POR_UNIDADE if mundo else 1.)
        glUniformMatrix4fv(self.uniformes["projecao"], 1, GL_TRUE, np.asarray(projecao, dtype=np.float32))
        glUniformMatrix4fv(self.uniformes["vista"], 1, GL_TRUE, np.asarray(vista, dtype=np.float32))
        glUniform1i(self.uniformes["imagem"], 0)
        glUniform3f(self.uniformes["olho"], *olho)

    def configurar_mapa(self, mapa, qualidade, altura, pulsacao=1, chuva=False, efeito=True):
        from .mapas import LUZES_POSTES, TOM_CHUVA
        from .escala_mundo import metros
        ambiente = tuple(c*f for c,f in zip(mapa.ambiente,(0.84,0.92,1.02))) if chuva else mapa.ambiente
        luz = tuple(c*f for c,f in zip(mapa.luz,(0.53,0.64,0.80))) if chuva else mapa.luz
        glUniform3f(self.uniformes["ambiente"], *ambiente)
        glUniform3f(self.uniformes["corLuz"], *luz)
        tom = TOM_CHUVA if chuva else (1, 1, 1)
        for nome, cor in (("ceuSuperior", mapa.ceu_superior), ("ceuInferior", mapa.ceu_inferior)):
            glUniform3f(self.uniformes[nome], *(canal*fator/255 for canal,fator in zip(cor,tom)))
        glUniform1f(self.uniformes["alturaCena"], altura)
        distancia = metros(qualidade.distancia_m)
        alcance = (21,min(82.,distancia*.72)) if chuva else (31.,min(156.,distancia*.83))
        glUniform2f(self.uniformes["alcanceAtmosfera"], *alcance)
        glUniform3f(self.uniformes["direcaoLuz"], *mapa.astro)
        # Lanternas da mesa primeiro, preservando a leitura na qualidade baixa.
        glUniform3fv(self.uniformes["postes[0]"], len(LUZES_POSTES),
                     np.asarray(LUZES_POSTES, dtype=np.float32))
        glUniform1i(self.uniformes["noite"], mapa.noite)
        glUniform1i(self.uniformes["quantidadePostes"], qualidade.luzes_locais if efeito else 0)
        glUniform1f(self.uniformes["pulsacao"], pulsacao)
        self._uniforme("nivelReflexo",glUniform1i,qualidade.nivel_reflexo)
        self._uniforme("passosNevoa",glUniform1i,qualidade.passos_nevoa)

    def _uniforme(self,nome,funcao,*valor):
        if self.estado.get(nome)!=valor:
            funcao(self.uniformes[nome],*valor)
            self.estado[nome] = valor

    def desenhar(self, malha, modelo=None, cor=(1,1,1), textura=0, luz=True, brisa=(0.,0.),
                 material=FOSCO, sombra=0, ondas=None, opacidade=1., emissao=0.,
                 quantidade=0):
        if modelo is not None or not self.estado.get("modelo_identidade"):
            matriz = self.identidade if modelo is None else np.asarray(modelo,dtype=np.float32)
            glUniformMatrix4fv(self.uniformes["modelo"],1,GL_TRUE,matriz)
            self.estado["modelo_identidade"] = modelo is None
        self._uniforme("cor",glUniform3f,*cor)
        self._uniforme("texturizado",glUniform1i,bool(textura))
        self._uniforme("iluminado",glUniform1i,luz)
        self._uniforme("sombra",glUniform1f,sombra)
        self._uniforme("opacidade",glUniform1f,opacidade)
        self._uniforme("emissao",glUniform1f,emissao)
        self._uniforme("instanciado",glUniform1i,bool(quantidade))
        self._uniforme("instanciaColorida",glUniform1i,bool(quantidade and malha[0] in self.lotes_coloridos))
        self._uniforme("agua",glUniform1i,ondas is not None)
        if ondas is not None:
            self._uniforme("ondas",glUniform3f,*ondas)
        if luz==1:
            intensidade, concentracao, cor_especular = material
            self._uniforme("acabamento",glUniform2f,intensidade,concentracao)
            self._uniforme("corEspecular",glUniform3f,*cor_especular)
        self._uniforme("botanica",glUniform1i,malha[1] in self.vbos_botanicos)
        self._uniforme("brisa",glUniform2f,*brisa)
        if textura!=self.textura_ativa:
            glBindTexture(GL_TEXTURE_2D,textura)
            self.textura_ativa = textura
        glBindVertexArray(malha[0])
        if quantidade:
            glDrawArraysInstanced(GL_TRIANGLES, 0, malha[2], quantidade)
        else:
            glDrawArrays(GL_TRIANGLES, 0, malha[2])

    def lote(self, malha, matrizes, *, recurso=None, dinamico=False, cores=None):
        if recurso is None:
            recurso = self.malha(malha)
        else:
            # Compartilha os vértices, com um VAO por conjunto de instâncias.
            vao = glGenVertexArrays(1)
            self.vaos_lotes.append(vao)
            glBindVertexArray(vao)
            glBindBuffer(GL_ARRAY_BUFFER,recurso[1])
            self.atributos_malha(recurso[1] in self.vbos_botanicos)
            recurso = vao,recurso[1],recurso[2]
        dados = np.asarray(matrizes,dtype=np.float32).transpose(0,2,1).reshape(-1,16)
        if cores is not None:
            dados = np.column_stack((dados,np.asarray(cores,dtype=np.float32)))
        dados = np.ascontiguousarray(dados)
        passo = dados.shape[1]*4
        vbo = glGenBuffers(1)
        self.instancias.append(vbo)
        if dinamico:
            self.buffers_lote[recurso[0]] = vbo
        glBindBuffer(GL_ARRAY_BUFFER, vbo)
        glBufferData(GL_ARRAY_BUFFER,dados.nbytes,dados,GL_DYNAMIC_DRAW if dinamico else GL_STATIC_DRAW)
        for coluna in range(4):
            local = 4+coluna
            glEnableVertexAttribArray(local)
            glVertexAttribPointer(local,4,GL_FLOAT,GL_FALSE,passo,ctypes.c_void_p(16*coluna))
            glVertexAttribDivisor(local,1)
        if cores is not None:
            self.lotes_coloridos.add(recurso[0])
            glEnableVertexAttribArray(8)
            glVertexAttribPointer(8,3,GL_FLOAT,GL_FALSE,passo,ctypes.c_void_p(64))
            glVertexAttribDivisor(8,1)
        return recurso, len(dados)

    def atualizar_lote(self,recurso,matrizes):
        dados = np.ascontiguousarray(np.asarray(matrizes,dtype=np.float32).transpose(0,2,1))
        glBindBuffer(GL_ARRAY_BUFFER,self.buffers_lote[recurso[0]])
        glBufferData(GL_ARRAY_BUFFER,dados.nbytes,dados,GL_DYNAMIC_DRAW)

    def liberar(self):
        if self.vaos_lotes:
            glDeleteVertexArrays(len(self.vaos_lotes),self.vaos_lotes)
        for vao, vbo, _ in self.recursos:
            glDeleteVertexArrays(1, [vao])
            glDeleteBuffers(1, [vbo])
        if self.texturas:
            glDeleteTextures(self.texturas)
        if self.instancias:
            glDeleteBuffers(len(self.instancias), self.instancias)
        glDeleteProgram(self.programa)
