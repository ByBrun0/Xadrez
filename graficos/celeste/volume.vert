#version 330 core
layout(location=0) in vec3 vertice;
layout(location=4) in mat4 instancia;
uniform mat4 vistaProjecao;
uniform vec3 camera;
out vec3 ponto;
flat out vec3 origem;
void main(){
    origem = (inverse(instancia)*vec4(camera,1)).xyz;
    ponto = vertice;
    gl_Position = vistaProjecao*instancia*vec4(vertice,1);
}
