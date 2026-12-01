// Constantes de material inseridas pelo carregador a partir do catálogo.
in vec3 ponto;
flat in vec3 origem;
out vec4 saida;
uniform sampler3D densidade;
uniform sampler3D ruido;
uniform sampler2D relevo;
uniform int material, passos;
uniform float tempo, fase;
const float PI=3.14159265;
const vec3 luz=vec3(-.61,.56,.56);

float amostrarRuido(vec3 p){return texture(ruido,p).r;}
mat2 girar(float a){return mat2(cos(a),sin(a),-sin(a),cos(a));}
float hash(float n){return fract(sin(n*57.31+fase)*4375.17);}
vec2 esfera(vec3 o,vec3 d,vec3 centro,float raio){
    vec3 p=o-centro;
    float b=dot(p,d), disc=b*b-dot(p,p)+raio*raio;
    if(disc<0.)return vec2(1000.,-1000.);
    float h=sqrt(disc);
    return vec2(-b-h,-b+h);
}
vec4 sobre(vec4 frente,vec4 fundo){return frente+(1.-frente.a)*fundo;}
vec4 tinta(vec3 cor,float a){a=clamp(a,0.,1.);return vec4(cor*a,a);}

vec4 volume(vec3 o,vec3 d,float inicio,float fim){
    float dt=(fim-inicio)/float(passos);
    vec4 total=vec4(0);
    // Amostragem estratificada estável evita faixas entre fatias.
    float jitter=fract(dot(gl_FragCoord.xy,vec2(.75487767,.56984029)));
    for(int i=0;i<64;i++){
        if(i>=passos || total.a>.987)break;
        vec3 p=o+(inicio+(float(i)+jitter)*dt)*d;
        vec3 q=p;
        float faseLocal=tempo*.18+fase;
        if(material==GALAXIA){
            q.xz=girar(tempo*.026/(.5+length(p.xz)))*q.xz;
        }else if(material==AURORA){
            q.z+=.08*sin(q.x*4.+faseLocal)+.032*sin(q.y*6.+faseLocal*1.7);
        }else{
            q.xz+=.028*vec2(sin(3.*p.y+faseLocal),cos(3.*p.x+faseLocal));
        }
        vec4 s=texture(densidade,q*.5+.5);
        if(s.a<.002)continue;
        float detalhe=amostrarRuido(q*.88+vec3(.016*tempo,0.,fase*.12));
        float dens=s.a*max(0.,.78+1.1*(detalhe-.32));
        if(material==GALAXIA || material==NEBULOSA){
            dens*=.58+1.45*detalhe;
            s.rgb*=.83+.36*detalhe;
        }
        float alfa=1.-exp(-dt*dens*(material==AURORA?11.:6.5));
        total+=(1.-total.a)*tinta(s.rgb,alfa);
    }
    return total;
}

vec2 uvEsfera(vec3 n){
    return vec2(atan(n.z,n.x)/(2.*PI)+.5,acos(clamp(n.y,-1.,1.))/PI);
}
vec3 superficie(vec3 normal,int tipo,float longitude){
    vec3 n=normal;
    n.xz=girar(longitude)*n.xz;
    float f=amostrarRuido(n*.66+.13*fase);
    float fino=amostrarRuido(n*2.4+fase*.04);
    float dif=max(dot(normal,luz),0.);
    vec3 cor;
    if(tipo==GASOSO || tipo==ANEIS){
        float latitude=n.y+.035*sin(n.x*9.+f*6.)+.095*(f-.5)+.014*sin(17.*n.z+7.*fino);
        float bandas=.5+.5*sin(latitude*26.+2.3*sin(latitude*8.)+f*3.);
        vec3 escuro=tipo==ANEIS?vec3(.51,.43,.28):vec3(.62,.32,.19);
        cor=mix(escuro,vec3(.98,.85,.62),smoothstep(.17,.83,bandas));
        float mancha=length((n.xy-vec2(.35,-.19))*vec2(2.8,6.3));
        if(n.z>.2)cor=mix(cor,vec3(.74,.32,.17)*(.84+.16*cos(mancha*27.+f*2.)),1.-smoothstep(.28,.70,mancha));
        cor*=.88+.21*fino+.045*sin(latitude*103.+f*4.);
    }else if(tipo==LUA || tipo==ASTEROIDES || tipo==COMETA || tipo==METEORO){
        vec2 uv=uvEsfera(n);
        vec3 dados=texture(relevo,uv).rgb;
        vec2 texel=1./vec2(textureSize(relevo,0));
        vec2 g=vec2(texture(relevo,uv+vec2(texel.x,0)).r-dados.r,
                    texture(relevo,uv+vec2(0,texel.y)).r-dados.r);
        vec3 tang=normalize(vec3(-n.z,.0001,n.x));
        vec3 perturbada=normalize(n-4.6*(g.x*tang+g.y*cross(n,tang)));
        perturbada.xz=girar(-longitude)*perturbada.xz;
        dif=max(dot(perturbada,luz),0.)*smoothstep(-.07,.14,dot(normal,luz));
        cor=mix(vec3(.32,.33,.35),vec3(.84,.82,.78),dados.g)*(.88+.17*fino);
        if(tipo!=LUA)cor*=vec3(.80,.72,.65);
        cor*=.83+.27*f+.14*fino;
    }else if(tipo==LUAS){
        float fissuras=exp(-58.*abs(f+.11*fino-.56));
        cor=mix(vec3(.38,.59,.62),vec3(.84,.91,.85),smoothstep(.32,.61,f));
        cor=mix(cor,vec3(.13,.30,.38),.78*fissuras);
    }else if(tipo==ATMOSFERA){
        cor=mix(vec3(.05,.22,.44),vec3(.26,.57,.39),smoothstep(.43,.53,f));
        cor=mix(cor,vec3(.93,.98,1.),smoothstep(.49,.65,amostrarRuido(n*.87+vec3(.016*tempo,0,0))+ .08*sin(n.y*16.+4.*f)));
    }else{
        cor=mix(vec3(.34,.18,.17),vec3(.87,.56,.31),smoothstep(.32,.65,f));
        cor=mix(cor,vec3(.40,.27,.25),exp(-35.*abs(f+.13*fino-.55)));
        cor*=.83+.31*fino;
        cor=mix(cor,vec3(.92,.82,.70),smoothstep(.79,.98,abs(n.y)+.16*(f-.5)));
    }
    return cor*(.105+.94*pow(dif,.73));
}

vec4 mundo(vec3 o,vec3 d){
    float raio=material==ANEIS?.42:(material==LUAS?.43:.67);
    float hit=esfera(o,d,vec3(0),raio).x;
    vec4 cor=vec4(0.);
    vec3 normal;
    vec3 eixo=normalize(vec3(.22,1.,-.12));
    if(hit>0. && hit<100.){
        normal=normalize(o+hit*d);
        vec3 albedo=superficie(normal,material,tempo*.09+fase);
        if(material==ANEIS){
            vec3 p=normal*raio;
            float t=-dot(p,eixo)/dot(luz,eixo);
            float r=length(p+t*luz);
            if(t>0. && r>.52 && r<.92)albedo*=.58;
        }
        if(material==ATMOSFERA)albedo+=vec3(.15,.57,.98)*pow(1.-max(0.,dot(normal,-d)),3.)*(.45+.55*max(0.,dot(normal,luz)));
        cor=vec4(albedo,1.);
    }
    if(material==ANEIS && abs(dot(d,eixo))>.0001){
        float t=-dot(o,eixo)/dot(d,eixo);
        vec3 p=o+t*d;
        float r=length(p);
        if(t>0. && t<hit && r>.52 && r<.93){
            float faixa=.5+.5*sin(185.*r+1.4*sin(71.*r)+fase);
            float op=(.48+.47*faixa)*smoothstep(.52,.55,r)*(1.-smoothstep(.90,.93,r));
            op*=.14+.86*smoothstep(.006,.019,abs(r-.765));
            vec3 tom=mix(vec3(.53,.43,.34),vec3(.96,.86,.66),faixa);
            if(esfera(p,luz,vec3(0),raio).x>0. && esfera(p,luz,vec3(0),raio).x<10.)tom*=.38;
            cor=sobre(tinta(tom,op),cor);
        }
    }
    if(material==LUAS){
        for(int i=0;i<3;i++){
            float k=float(i), a=tempo*(.35-.066*k)+fase+2.09*k;
            vec3 centro=(.61+.10*k)*vec3(cos(a),.23*sin(a+k),sin(a));
            float t=esfera(o,d,centro,.060+.021*k).x;
            if(t>0. && t<hit){
                hit=t; cor=vec4(superficie(normalize(o+t*d-centro),LUA,a),1.);
            }
        }
    }
    float b=length(cross(o,d));
    if(material==LUA || material==ATMOSFERA){
        float halo=exp(-max(0.,b-raio)*(material==LUA?95.:36.));
        float lado=.45+.55*max(0.,dot(normalize(o-d*dot(o,d)),luz));
        cor=sobre(cor,tinta(material==LUA?vec3(.67,.71,.80):vec3(.22,.59,1.),halo*lado*.75));
    }
    return cor;
}

vec4 sol(vec3 o,vec3 d){
    float raio=.46;
    vec3 perto=o-dot(o,d)*d;
    float r=length(perto);
    vec3 direcao=perto/max(.001,r);
    float filamento=amostrarRuido(direcao*1.6+vec3(tempo*.023,fase,0));
    float raios=pow(smoothstep(.31,.77,filamento),2.);
    raios*=.69+.53*amostrarRuido(4.*direcao+.2*fase);
    float halo=exp(-max(r-raio,0.)*(12.-6.*raios));
    vec4 corona=tinta(mix(vec3(.94,.34,.06),vec3(1.,.79,.37),raios),halo*(.33+.65*raios));
    float t=esfera(o,d,vec3(0),raio).x;
    if(t>0. && t<100.){
        vec3 n=normalize(o+t*d);
        n.xz=girar(tempo*.055+fase)*n.xz;
        float granulo=amostrarRuido(4.1*n+.009*tempo);
        float manchas=amostrarRuido(n*1.2);
        vec3 disco=mix(vec3(1.,.49,.08),vec3(1.,.92,.48),granulo+.15);
        disco*=.58+.42*smoothstep(.25,.38,manchas);
        return vec4(disco*(.87+.13*sqrt(max(0.,1.-r*r/(raio*raio)))),1.);
    }
    return corona;
}

float distanciaPedra(vec3 p,float s){
    p.xz=girar(.16*tempo+s)*p.xz;
    p.xy=girar(.09*tempo+s*.3)*p.xy;
    return length(p*vec3(1.,1.18,.85))-1.+.25*sin(p.x*4.+s)*cos(p.z*3.)+.17*(amostrarRuido(p*.85+s)-.5);
}
vec4 pedras(vec3 o,vec3 d){
    float melhor=100.;
    vec4 cor=vec4(0.);
    for(int i=0;i<6;i++){
        float k=float(i), s=fase+2.39996*k;
        vec3 c=i==0?vec3(-.14,.03,0.):vec3(.76*cos(s),.46*sin(s*1.3),.68*sin(s));
        float r=i==0?.36:.085+.066*hash(k+4.);
        vec2 intervalo=esfera(o,d,c,r*1.6);
        if(intervalo.y<0.)continue;
        float t=max(0.,intervalo.x);
        for(int j=0;j<35;j++){
            vec3 p=(o+t*d-c)/r;
            float dist=distanciaPedra(p,s);
            if(dist<.005){
                if(t<melhor){
                    vec2 e=vec2(.01,0.);
                    vec3 n=normalize(vec3(distanciaPedra(p+e.xyy,s),distanciaPedra(p+e.yxy,s),distanciaPedra(p+e.yyx,s))-dist);
                    cor=vec4(superficie(n,ASTEROIDES,s)*(.75+.36*amostrarRuido(p*1.9+s)),1.); melhor=t;
                }
                break;
            }
            t+=dist*r*.60;
            if(t>intervalo.y || t>melhor)break;
        }
    }
    return cor;
}

vec4 rastro(vec3 o,vec3 d,float inicio,float fim){
    bool cometa=material==COMETA, meteoro=material==METEORO;
    float ciclo=fract(tempo*(cometa?.065:.20+.03*sin(fase))+.24);
    vec3 cabeca=cometa?vec3(-.52+.10*sin(tempo*.25),-.12,0):vec3(-.42+.97*ciclo,.18-.62*ciclo,0);
    vec3 eixo=normalize(cometa?vec3(.94,.28,.10):vec3(-.91,.47+.20*sin(fase),.16*cos(fase)));
    float fade=cometa?1.:smoothstep(0.,.13,ciclo)*(1.-smoothstep(.75,1.,ciclo));
    float dt=(fim-inicio)/float(passos);
    vec4 total=vec4(0.);
    for(int i=0;i<64;i++){
        if(i>=passos)break;
        vec3 q=o+(inicio+(float(i)+.5)*dt)*d-cabeca;
        float u=dot(q,eixo);
        vec3 delta=q-eixo*u;
        float t=clamp(u,0.,1.4);
        float w=(cometa?.044:.026)+t*(cometa?.093:.019);
        float envelope=smoothstep(-.07,.04,u)*(1.-smoothstep(.22,cometa?1.40:1.02,u));
        float ion=exp(-dot(delta,delta)/(w*w))*envelope;
        vec3 offset=delta-vec3(0.,-.24,.13)*t*t;
        float poeira=exp(-dot(offset,offset)/(2.8*w*w))*envelope;
        float coma=exp(-dot(q,q)/(cometa?.014:.005));
        float vapor=amostrarRuido(q*2.+vec3(tempo*.1,fase,0));
        float gas=(ion*1.7+poeira*.67+coma*5.)*(.55+vapor);
        vec3 tom=cometa?mix(vec3(.93,.78,.55),vec3(.30,.72,1.),ion/(ion+.55*poeira+.001)):
                         (meteoro?mix(vec3(.95,.22,.06),vec3(1.,.82,.40),coma):vec3(.68,.84,1.));
        total+=(1.-total.a)*tinta(tom,1.-exp(-gas*dt*10.*fade));
    }
    float b=length(cross(o-cabeca,d));
    float nucleo=exp(-b*b/(cometa?.0015:.00065))*fade;
    if(cometa){
        float t=esfera(o,d,cabeca,.038).x;
        if(t>0. && t<10.){
            vec3 n=normalize(o+t*d-cabeca);
            return sobre(tinta(superficie(n,COMETA,fase)+vec3(.24,.21,.15),.87),total);
        }
    }
    if(meteoro){
        for(int i=1;i<=4;i++){
            float k=float(i);
            vec3 f=cabeca+eixo*.091*k+vec3(.015*k,-.007*k*k,.02*sin(k+fase));
            float dist=length(cross(o-f,d));
            nucleo+=exp(-dist*dist/.00028)*(.8-.12*k)*fade;
        }
    }
    return sobre(tinta(vec3(1.,.96,.83),nucleo),total);
}

vec4 arco(vec3 o,vec3 d,float inicio,float fim){
    vec4 total=vec4(0.);
    float dt=(fim-inicio)/float(passos);
    for(int i=0;i<64;i++){
        if(i>=passos)break;
        vec3 p=o+(inicio+(float(i)+.5)*dt)*d;
        float r=length(vec2(p.x,p.y+.42+.035*sin(fase)));
        float h=(r-.67)/.115;
        float secundario=(.90-r)/.053;
        bool duplo=abs(secundario-.5)<.56;
        if(duplo)h=secundario;
        vec3 cor=mix(vec3(.64,.32,.90),vec3(.24,.55,1.),smoothstep(0.,.26,h));
        cor=mix(cor,vec3(.33,.87,.56),smoothstep(.24,.48,h));
        cor=mix(cor,vec3(.99,.87,.38),smoothstep(.46,.68,h));
        cor=mix(cor,vec3(1.,.40,.24),smoothstep(.66,.96,h));
        float banda=exp(-pow(abs(h-.5)*1.95,4.))*exp(-40.*p.z*p.z)*smoothstep(-.45,-.31,p.y);
        float nevoa=.73+.46*amostrarRuido(p*1.8+vec3(tempo*.02,fase,0));
        total+=(1.-total.a)*tinta(cor,1.-exp(-dt*banda*nevoa*(duplo?1.35:6.)));
    }
    return total;
}

void main(){
    vec3 d=normalize(ponto-origem);
    vec3 inv=1./mix(vec3(.000001),d,greaterThan(abs(d),vec3(.000001)));
    vec3 a=(-1.-origem)*inv,b=(1.-origem)*inv;
    vec3 lo=min(a,b), hi=max(a,b);
    float inicio=max(0.,max(lo.x,max(lo.y,lo.z))), fim=min(hi.x,min(hi.y,hi.z));
    if(inicio>=fim)discard;
    if(material==SOL)saida=sol(origem,d);
    else if(material==ASTEROIDES)saida=pedras(origem,d);
    else if(material==COMETA || material==CADENTE || material==METEORO)saida=rastro(origem,d,inicio,fim);
    else if(material==ARCO)saida=arco(origem,d,inicio,fim);
    else if(material==LUA || (material>=GASOSO && material<=ATMOSFERA))saida=mundo(origem,d);
    else saida=volume(origem,d,inicio,fim);
    if(saida.a<.003)discard;
}

