in vec3 p,n,cor;
in vec2 st;
in float idade;
flat in int impacto;
uniform vec3 olho;
uniform mat4 modelo;
uniform sampler3D ruido;
uniform float tempo,seed;
uniform float distanciaNevoa;
uniform int tipo,camada,passos;
out vec4 frag;
float ruido3(vec3 q){return texture(ruido,q).r;}
vec4 tinta(vec3 c,float alfa){alfa=clamp(alfa,0.,1.);return vec4(c*alfa,alfa);}
void main(){
    if(camada==5){
        float r=length(st);
        float f=fract(tempo*.68);
        float a=atan(st.y,st.x);
        float anel=r-(.08+.84*f);
        float pulso=exp(-1050.*anel*anel)+.33*exp(-1450.*(anel+.085)*(anel+.085));
        float ondas=.5+.5*cos(78.*anel+1.3*sin(6.*a+seed));
        float alfa=(1.-smoothstep(.77,1.,r))*(.15+.80*pulso*ondas*(1.-f));
        frag=tinta(mix(vec3(.09,.30,.36),vec3(.75,.92,.96),pulso),alfa);
    }else if(camada==6){
        frag=tinta(vec3(.39,.54,1.),.18*(.57+.43*sin(tempo*12.+seed)));
    }else if(camada==0){
        vec3 N=normalize(cross(dFdx(p),dFdy(p)));
        vec3 V=normalize(olho-p);
        if(tipo!=CACHOEIRA){
            vec2 q=p.xz;
            float b=cos(q.x*8.+q.y*3.-tempo*1.8+seed);
            float c=.54*cos(q.y*12.-q.x*4.+tempo*2.2);
            float e=.22*cos(q.x*19.+q.y*11.-tempo*3.);
            vec2 g=(tipo==LAGO?.014:(tipo==RIO?.026:(tipo==ONDA?.027:.063)))*(b*vec2(8,3)+c*vec2(-4,12)+e*vec2(19,11));
            if(tipo==ONDA){
                float k=q.y-.44*sin(tempo*.74)-.10*cos(q.x*3.+seed);
                g+=-.62*22.*k*exp(-11.*k*k)*vec2(.30*sin(q.x*3.+seed),1.);
            }
            N=normalize(vec3(-g.x,1.,-g.y));
        }
        if(dot(N,V)<0.)N=-N;
        float v=ruido3(p*1.8+vec3(seed,0,tempo*.08));
        vec3 ondula=vec3(.045*cos(46.*p.x+6.*v+tempo),0,.039*sin(54.*p.z+5.*v-tempo));
        N=normalize(N+ondula);
        vec3 R=reflect(-V,N);
        float fres=.035+.965*pow(1.-abs(dot(V,N)),5.);
        vec3 ceu=mix(vec3(.78,.84,.85),vec3(.19,.43,.69),smoothstep(-.1,.8,R.y));
        vec3 fundo=tipo==RIO?vec3(.09,.41,.35):(tipo==LAGO?vec3(.10,.42,.47):vec3(.035,.30,.43));
        vec3 agua=mix(fundo*(.74+.36*v),ceu,.16+.80*fres);
        float brilho=pow(max(0.,dot(R,normalize(vec3(-.44,.64,.56)))),65.);
        float crista=smoothstep(.068,.103,p.y+.036*(v-.5));
        if(tipo==ONDA)crista=smoothstep(.39,.66,p.y+.15*v);
        if(tipo==LAGO)crista*=.14;
        float margem=min(min(st.x,1.-st.x),min(st.y,1.-st.y));
        float espuma=crista*smoothstep(.42,.67,ruido3(4.*p+vec3(0,tempo*.17,seed)));
        if(tipo==RIO)espuma+=exp(-margem*65.)*(.4+.6*v);
        if(tipo==LAGO)espuma+=.24*exp(-margem*48.)*v;
        float alfa=.64+.32*fres;
        if(tipo==RIO && distanciaNevoa>0.)
            alfa*=1.-smoothstep(.35*distanciaNevoa,distanciaNevoa,1./gl_FragCoord.w);
        if(tipo==CACHOEIRA){
            float veio=ruido3(vec3(p.x*5.,p.y*.43+tempo*.45,seed));
            espuma=smoothstep(.38,.64,veio)*(.54+.38*st.y);
            alfa*=(1.-smoothstep(.66,1.,st.y)) * smoothstep(0.,.042,min(st.x,1.-st.x)+.018*(veio-.5));
        }
        frag=tinta(mix(agua,vec3(.89,.96,.96),clamp(espuma,0.,1.))+vec3(1.,.87,.59)*brilho,alfa);
    }else if(camada==4){
        float pedra=ruido3(vec3(p.x*3.,p.z*3.,seed));
        frag=vec4(mix(vec3(.18,.25,.20),vec3(.54,.49,.33),pedra),1);
    }else if(camada==1){
        float r=dot(st,st);
        if(r>1.)discard;
        float vida=smoothstep(0.,.045,idade)*(1.-smoothstep(.80,1.,idade));
        float alfa=exp(-3.*r)*vida;
        if(impacto==1)alfa=.57*exp(-65.*abs(sqrt(r)-.76))*(1.-smoothstep(.92,1.,idade));
        if(tipo==BIOLUZ)alfa=(.27*exp(-3.*r)+.83*exp(-23.*r))*vida;
        if(tipo==POEIRA)alfa*=.22;
        vec3 c=cor;
        if(tipo==GOTAS || tipo==SPLASH || tipo==JATO_ALTO || tipo==JATO_BAIXO){
            c=mix(c,vec3(1.),.69*exp(-11.*length(st-vec2(-.28,.34))));
            alfa*=.84;
        }
        if(tipo==FAISCAS || tipo==FOGOS)c=mix(c,vec3(1.,.94,.83),.44*exp(-16.*r));
        frag=tinta(c,alfa);
    }else if(camada==3){
        float luz=.47+.54*max(0.,dot(normalize(n),normalize(vec3(.52,.89,.41))));
        if(tipo==RELAMPAGO)luz=.44+.85*pow(.5+.5*sin(tempo*12.+seed),3.);
        if(tipo==LANTERNAS)luz+=.40+.10*sin(tempo*4.+p.x);
        frag=vec4(cor*luz,1.);
    }else{
        vec3 d=normalize(p-olho);
        vec3 inv=1./mix(vec3(.00001),d,greaterThan(abs(d),vec3(.00001)));
        vec3 a=(-1.-olho)*inv,b=(1.-olho)*inv;
        vec3 lo=min(a,b),hi=max(a,b);
        float inicio=max(0.,max(lo.x,max(lo.y,lo.z))),fim=min(hi.x,min(hi.y,hi.z));
        if(fim<=inicio)discard;
        float dt=(fim-inicio)/float(passos);
        float jitter=fract(dot(gl_FragCoord.xy,vec2(.75488,.56984)));
        vec4 total=vec4(0.);
        for(int i=0;i<56;i++){
            if(i>=passos || total.a>.985)break;
            vec3 q=olho+(inicio+(float(i)+jitter)*dt)*d;
            if((tipo==CACHOEIRA && q.y>-.17) || (tipo==NEVOA && abs(q.y+.15)>.71))continue;
            if((tipo==FOGO || tipo==FUMACA) && (abs(q.z)>.74 || q.x<-.68))continue;
            if(tipo==SUPERNOVA && length(q)>1.)continue;
            float ruidoLocal=ruido3(.65*q+vec3(seed,-tempo*.13,.035*tempo));
            float detalhe=ruido3(1.7*q+vec3(seed,-tempo*.24,0));
            float dens=0.;
            vec3 tom=vec3(.72,.80,.85);
            if(tipo==NEVOA || tipo==CACHOEIRA){
                float y=q.y+(tipo==CACHOEIRA?.75:.15);
                float campo=exp(-q.x*q.x*2.-q.z*q.z*3.-y*y*13.);
                dens=campo*smoothstep(.26,.63,ruidoLocal+.18*(detalhe-.5))*3.;
                tom*=.69+.44*detalhe;
            }else if(tipo==RAIOS){
                float eixo=q.x-.26*q.y;
                for(int j=0;j<4;j++){
                    float k=float(j),centro=(k-1.5)*.31+.055*sin(k+seed);
                    dens+=exp(-pow(abs(eixo-centro)/(.035+.027*(1.-q.y)),2.)-12.*q.z*q.z);
                }
                dens*=1.5*(.46+ruidoLocal);tom=vec3(1.,.87,.55);
            }else if(tipo==FUMACA || tipo==FOGO){
                float h=(q.y+1.)*.5;
                bool fogo=tipo==FOGO;
                float raio=fogo?.39*(1.-h)+.045:.12+.45*h;
                vec2 centro=vec2((fogo?.08:.45)*h+.10*sin(7.*h-tempo*1.6)*h,.07*sin(8.*h-tempo));
                float r=length(q.xz-centro)/raio;
                float campo=1.-r*r+(ruidoLocal-.50)*3.+.8*(detalhe-.5);
                if(!fogo)campo+=.26*cos(17.*h-2.3*tempo+4.*ruidoLocal);
                dens=max(0.,campo)*(1.-h*h)*(fogo?7.:4.);
                tom=fogo?mix(vec3(.98,.17,.025),vec3(1.,.91,.36),clamp(campo*(1.-h),0.,1.)):
                         mix(vec3(.23,.25,.28),vec3(.68,.67,.64),detalhe+.16*h);
            }else if(tipo==FAROL || tipo==NAVE){
                float a=tempo*.72+seed;
                vec3 eixo=tipo==FAROL?normalize(vec3(cos(a),-.10,sin(a))):vec3(0,-1,0);
                vec3 rel=q-(tipo==FAROL?-.72*eixo:vec3(0,.88,0));
                float h=dot(rel,eixo);
                float raio=.044+max(h,0.)*(tipo==FAROL?.16:.34);
                float r=length(rel-h*eixo)/raio;
                dens=(1.-smoothstep(.48,1.,r))*smoothstep(0.,.05,h)*(1.-smoothstep(.9,1.72,h))*(1.+ruidoLocal)*2.;
                dens*=.60+.40*detalhe+.14*sin(h*19.-tempo*3.)*float(tipo==NAVE);
                tom=tipo==FAROL?vec3(1.,.88,.60):vec3(.31,.84,.96);
            }else{
                float f=fract(tempo*.24+.19);
                float r=length(q),frente=.15+.69*f;
                float casca=exp(-pow(abs(r-frente+.22*(ruidoLocal-.5))/.067,2.));
                float jatos=exp(-38.*(q.x*q.x+q.z*q.z)/(.2+abs(q.y)))*exp(-2.*abs(q.y));
                float veio=smoothstep(.28,.68,detalhe);
                dens=(casca*(1.-f)*(1.+5.*veio)+exp(-r*r/.030)*7.+jatos*2.)*(.50+detalhe);
                tom=mix(vec3(.97,.25,.10),vec3(.62,.79,1.),clamp(exp(-r*r/.12)+.35*veio+.55*jatos,0.,1.));
            }
            float borda=1.-smoothstep(.75,1.,max(abs(q.x),max(abs(q.y),abs(q.z))));
            total+=(1.-total.a)*tinta(tom,1.-exp(-dens*borda*dt));
        }
        frag=total;
    }
}
