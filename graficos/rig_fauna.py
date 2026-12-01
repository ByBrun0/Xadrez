"""Animação da fauna na GPU; posição e grupo de articulação são locais ao animal."""
import numpy as np
from OpenGL.GL import *
from OpenGL.GL.shaders import compileShader,compileProgram
from .renderizador import Renderizador

VERTEX="""#version 330 core
layout(location=0) in vec3 p;
layout(location=1) in vec3 n;
layout(location=2) in vec2 junta;
layout(location=3) in vec3 cor;
layout(location=4) in mat4 instancia;
uniform mat4 vp;
uniform int modo;
uniform float tempo,atividade;
out vec3 pigmento;
out vec3 normalM;
out vec3 local;
out float fase;
mat2 giro(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
vec3 pose(vec3 q,float t){
    float w=atividade;
    if(modo==1 || modo==2){
        float cauda=pow(clamp((.67-q.x)/1.85,0.,1.),1.7);
        float onda=sin(t*3.6+q.x*3.)*cauda*(.11+.27*w);
        if(modo==1)q.z+=onda;else q.y+=onda;
        q.y+=.027*sin(t*1.7);
    }else if(modo==3 || modo==6){
        float raiz=modo==3?.10:.025;
        float a=sin(t*(modo==3?4.9:8.2))*(.13+.62*w);
        if(abs(junta.x)>.5){
            vec2 base=vec2(0.,junta.x*raiz);
            q.yz=base+giro(-junta.x*a)*(q.yz-base);
        }
        q.y+=.039*sin(t*4.);
    }else if(modo==4){
        float pulso=sin(t*2.6);
        q.xz*=1.+.11*pulso;
        q.y*=1.-.08*pulso;
        q.z+=.10*max(-q.y,0.)*sin(q.y*5.+t*2.);
        q.y+=.055*pulso;
    }else if(modo==5){
        q.y+=(.04+.15*w)*pow(abs(q.z),1.4)*sin(3.*t-2.*abs(q.z));
        q.z+=.075*max(0.,-q.x-.45)*sin(3.*t+3.*q.x);
    }else{
        float grupo=abs(junta.x);
        float altura=grupo>2.5?.94:(grupo>1.5?1.21:.79);
        if(abs(junta.x)>.5){
            float sentido=grupo>1.5 && grupo<2.5?-sign(junta.x):sign(junta.x);
            float ang=sentido*sin(3.*t)*(.035+.34*w)*smoothstep(0.,.31,altura-q.y);
            q.xy=giro(ang)*(q.xy-vec2(junta.y,altura))+vec2(junta.y,altura);
        }
        q.y+=.020*abs(cos(t*3.))*w+.009*sin(t*2.);
    }
    return q;
}
void main(){
    float t=tempo+1.37*float(gl_InstanceID);
    vec3 q=pose(p,t);
    vec3 u=normalize(cross(n,abs(n.y)<.8?vec3(0,1,0):vec3(1,0,0)));
    vec3 v=cross(n,u);
    normalM=transpose(inverse(mat3(instancia)))*normalize(cross(pose(p+.002*u,t)-q,pose(p+.002*v,t)-q));
    pigmento=cor*(.95+.05*cos(float(gl_InstanceID)*2.4));
    if(modo==7 && abs(junta.x)<.5 && pigmento.b>pigmento.r*1.35){
        if(gl_InstanceID==1)pigmento=vec3(.69,.32,.20);
        if(gl_InstanceID==2)pigmento=vec3(.49,.52,.23);
    }
    local=p;fase=t;gl_Position=vp*instancia*vec4(q,1);
}"""
FRAG="""#version 330 core
in vec3 pigmento,normalM,local;
in float fase;
uniform int emissor,modo;
uniform float luminosidade;
out vec4 frag;
void main(){
    vec3 n=normalize(normalM);
    float luz=.47+.59*max(0.,dot(n,normalize(vec3(.45,.81,.55))));
    vec3 c=pigmento*luz;
    if(modo==1){
        float escama=cos(local.x*142.+2.*sin(local.y*99.))*cos(local.y*99.);
        c+=.027*max(0.,escama)*max(n.y+.3,0.);
    }
    if(emissor==1 && local.x<-.125 && pigmento.g>.65)
        c=pigmento*(.67+.63*pow(.5+.5*sin(fase*3.7),3.));
    if(modo==4)c+=vec3(.12,.08,.13)*(1.-abs(n.z));
    frag=vec4(c*luminosidade,1.);
}"""


class GPUFauna(Renderizador):
    def __init__(self):
        super().__init__()
        self.rig=compileProgram(compileShader(VERTEX,GL_VERTEX_SHADER),compileShader(FRAG,GL_FRAGMENT_SHADER))
        self.u={k:glGetUniformLocation(self.rig,k) for k in ("vp","modo","tempo","atividade","emissor","luminosidade")}

    def exibir(self,recurso,numero,vp,modo,tempo,atividade,emissor,luminosidade=1.):
        glUseProgram(self.rig)
        glUniformMatrix4fv(self.u["vp"],1,GL_TRUE,np.asarray(vp,dtype=np.float32))
        glUniform1i(self.u["modo"],modo)
        glUniform1f(self.u["tempo"],tempo)
        glUniform1f(self.u["atividade"],atividade)
        glUniform1i(self.u["emissor"],emissor)
        glUniform1f(self.u["luminosidade"],luminosidade)
        glBindVertexArray(recurso[0])
        glDrawArraysInstanced(GL_TRIANGLES,0,recurso[2],numero)

    def liberar(self):
        glDeleteProgram(self.rig)
        super().liberar()
