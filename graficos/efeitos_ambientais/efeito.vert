layout(location=0) in vec3 pos;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 uv;
layout(location=3) in vec3 pigmento;
uniform mat4 vp,modelo;
uniform vec3 direita,cima;
uniform int tipo,camada;
uniform bool destacar;
uniform float tempo,seed;
out vec3 p,n,cor;
out vec2 st;
out float idade;
flat out int impacto;
float hash(float x){return fract(sin(x*24.357+seed*3.147)*4375.173);}
mat2 giro(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float altura(vec2 q){
    float t=tempo;
    float s=sin(q.x*8.+q.y*3.-t*1.8+seed)+.54*sin(q.y*12.-q.x*4.+t*2.2)+.22*sin(q.x*19.+q.y*11.-t*3.);
    if(tipo==ONDA){
        float crista=q.y-.44*sin(t*.74)-.10*cos(q.x*3.+seed);
        return .62*exp(-crista*crista*11.)+.027*s;
    }
    return (tipo==LAGO?.014:(tipo==RIO?.026:.063))*s;
}
void main(){
    float id=float(gl_InstanceID)+1.;
    vec3 r=vec3(hash(id),hash(id+103.),hash(id+259.));
    impacto=0;p=pos;n=normal;cor=pigmento;st=uv;idade=0.;
    if(camada==5){
        float f=fract(tempo*.68);
        p=vec3(pos.x,-.72,pos.z);
        st=pos.xz;
        if(tipo==SPLASH && f<.32){
            float r=length(st);
            float borda=.10+.77*f;
            float petala=.5+.5*cos(15.*atan(st.y,st.x)+seed);
            p.y+=exp(-1050.*(r-borda)*(r-borda))*(.12+.29*petala)*sin(3.14159*f/.32);
        }
    }else if(camada==6){
        p+=.023*n;
        p.x+=.021*sin(p.y*28.+floor(tempo*8.)+seed);
    }else if(camada==0){
        if(tipo==CACHOEIRA){
            p.z+=.028*sin(27.*p.x+9.*p.y+tempo*4.+seed)*smoothstep(.15,.6,uv.y);
        }else{
            p.y+=altura(p.xz);
            if(tipo==ONDA)p.z-=.23*pow(max(0.,p.y),2.);
        }
    }else if(camada==4){
        p.y-=.14+.045*cos(p.x*9.+seed)*sin(p.z*7.);
    }else if(camada==1){
        float f=fract(tempo*.48+r.z);
        float a=r.x*6.283185;
        vec2 dir=vec2(cos(a),sin(a));
        vec3 centro=vec3(0);
        vec2 tamanho=vec2(.02);
        cor=vec3(.53,.84,1.);
        if(tipo==JATO_ALTO || tipo==JATO_BAIXO || tipo==SPLASH){
            bool alto=tipo==JATO_ALTO;
            float h=alto?1.65:(tipo==SPLASH?.70:.62);
            float alcance=alto?.50:(tipo==SPLASH?.87:.57);
            if(tipo==SPLASH)f=fract(tempo*.68+.19*r.z);
            f=fract(f+.001);
            centro.xz=dir*(.013+alcance*f*f)*(.55+.55*r.y);
            if(tipo==SPLASH)centro.xz=dir*(.09+.81*f)*(.82+.34*r.y);
            centro.y=-.72+4.*f*(1.-f)*h*(.65+.35*r.y);
            tamanho=vec2(.012+.016*r.y,.035+.065*abs(1.-2.*f));
        }else if(tipo==CHUVA || tipo==GOTAS){
            f=fract(tempo*(tipo==CHUVA?1.25:.68)+r.z);
            centro=vec3(1.72*r.x-.86+.16*f,.95-1.85*f*f,1.7*r.y-.85);
            tamanho=tipo==CHUVA?vec2(.005,.093):vec2(.021,.030+.037*f);
            if(f>.86){
                impacto=1;
                centro.y=-.76;
                tamanho=vec2(.014+.50*(f-.86));
            }
        }else if(tipo==POEIRA || tipo==AREIA){
            f=fract(tempo*(tipo==AREIA?.46:.21)+r.x);
            centro=vec3(2.*f-1.,-.41+.64*r.y+.14*sin(f*6.+r.z*9.),1.5*r.z-.75+.19*sin(f*6.+r.y));
            tamanho=tipo==AREIA?vec2(.009,.005):vec2(.035+.065*r.z);
            if(tipo==AREIA){
                centro.y=-.47+.24*r.y+.14*sin(5.*centro.x+4.*centro.z+tempo*.84)+.08*sin(12.*centro.x+7.*r.z);
                tamanho*=1.28;
            }
            cor=mix(vec3(.50,.30,.14),vec3(.96,.76,.48),r.y);
        }else if(tipo==FOGOS){
            float estrela=floor((id-1.)/6.);
            float rastro=mod(id-1.,6.)/6.;
            float grupo=mod(estrela,3.);
            a=6.283185*hash(estrela+23.);dir=vec2(cos(a),sin(a));
            f=fract(tempo*.36+.28*grupo);
            float y=hash(estrela+671.)*2.-1.;
            vec3 d=vec3(dir.x*sqrt(1.-y*y),y,dir.y*sqrt(1.-y*y));
            float cauda=hash(estrela+77.);
            f=max(0.,f-.12*rastro);
            centro=vec3((grupo-1.)*.46,.18*sin(grupo*2.),.18*cos(grupo*3.))
                   +d*(1.-exp(-3.*f))*(.32+.48*cauda)-vec3(0,.64*f*f,0);
            tamanho=vec2((.014+.017*(1.-f))*(1.-.63*rastro));
            cor=(1.-.64*rastro)*(grupo<.5?vec3(1.,.38,.20):(grupo<1.5?vec3(.20,.78,1.):vec3(1.,.74,.23)));
        }else if(tipo==FAISCAS || tipo==FOGUETE){
            if(tipo==FOGUETE){
                float subida=fract(tempo*.38+.18);
                centro=vec3(.26*(subida-.5),-.76+1.60*subida,0);
                centro+=vec3(dir.x*f*.12,-.20-f*.55,dir.y*f*.12);
            }else centro=vec3(dir.x*f*.54,-.70+1.64*f-.52*f*f,dir.y*f*.54);
            cor=mix(vec3(1.,.22,.035),vec3(1.,.87,.31),1.-f);
            tamanho=vec2(.009,.044)*(1.-.5*f);
        }else{
            centro=vec3((r.x-.5)*1.9,.18*sin(r.x*9.+tempo)+.24*(r.z-.5),(r.y-.5)*1.6);
            centro.y+=.13*cos(centro.z*6.+tempo*.58);
            centro.z+=.17*sin(centro.x*8.+tempo*.72);
            tamanho=vec2(.019+.039*pow(.5+.5*cos(tempo*2.5+r.x*17.),3.));
            cor=mix(vec3(.06,.89,.64),vec3(.20,.60,1.),r.y);
        }
        if(destacar && gl_InstanceID==0){cor=vec3(1.,.62,.04);tamanho*=3.;}
        idade=f;st=pos.xy;p=centro;
        if(impacto==1){
            gl_Position=vp*modelo*vec4(centro+vec3(pos.x,0,pos.y)*tamanho.x,1);
            return;
        }
        vec3 mundo=(modelo*vec4(centro,1)).xyz;
        float escala=length(modelo[0].xyz);
        if(tipo==AREIA)escala=min(escala,length(modelo[2].xyz));
        gl_Position=vp*vec4(mundo+escala*(direita*pos.x*tamanho.x+(cima-(tipo==CHUVA?.15:0.)*direita)*pos.y*tamanho.y),1);
        return;
    }else if(camada==3){
        if(tipo==TUMBLEWEED){
            float giroSolo=.48*sin(tempo*.9)/.49+seed;
            p.yx=giro(giroSolo)*p.yx;
            p+=vec3(.48*sin(tempo*.9),-.10+.08*abs(sin(tempo*2.9)),0);
            n.yx=giro(giroSolo)*n.yx;
        }else if(tipo==LANTERNAS || tipo==FOLHAS){
            float f=fract(tempo*(tipo==FOLHAS?.22:.14)+r.z);
            float a=6.28*r.x+tempo*(tipo==FOLHAS?2.:.35);
            float s=.46+.48*r.y;
            if(tipo==FOLHAS){p*=.32;p.yz=giro(2.*a)*p.yz;n.yz=giro(2.*a)*n.yz;}
            p.xz=giro(a)*p.xz;n.xz=giro(a)*n.xz;
            p*=s*smoothstep(0.,.09,f)*(1.-smoothstep(.91,1.,f));
            p+=vec3(1.40*(r.x-.5)+.18*sin(6.*f+a),tipo==FOLHAS?.84-1.68*f:-.88+1.70*f,1.42*(r.y-.5));
            cor*=.86+.22*r.x;
        }else if(tipo==FOGUETE){
            float f=fract(tempo*.38+.18);
            p.xy=giro(-.14)*p.xy;p+=vec3(.26*(f-.5),-.76+1.60*f,0);
        }else if(tipo==RELAMPAGO){
            p.x+=.021*sin(p.y*28.+floor(tempo*8.)+seed);
        }
    }
    gl_Position=vp*modelo*vec4(p,1);
}
