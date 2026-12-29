// Motor do video longo na horizontal. Em cima do motor dos shorts: luz que rebate, feixe de luz da janela, chao encerado, desfoque maior, brilho largo.
// Base: desenho com tinta sobre 3D (cel shading, contorno, luz no ar, foco, bloom)
import * as T from 'three';
T.ColorManagement.enabled = false;
export const W = 1920, H = 1080, FPS = 60; const ESC = +(new URLSearchParams(globalThis.location?.search).get('esc')||1); export const RW = Math.round(W*ESC/16)*16, RH = Math.round(H*ESC/8)*8;
const V = (x,y,z) => new T.Vector3(x,y,z);
let R, rt, rtA, rtB, rtQ1, rtQ2, sm, fsScene, fsCam, fsQuad, ids = 1;
// o numero do material entra no desenho do cabelo e do contorno: cada personagem ou objeto comeca sempre no mesmo, seja qual for a ordem em que nasce
export const numera = nome => { ids = { k: 0, l: 60, d: 120, m: 180, i: 180 }[nome] ?? [...nome].reduce((a,c) => (a*31+c.charCodeAt(0))%239,7); };
export const cam = new T.PerspectiveCamera(30,RW/RH,.1,400);
const lc = new T.OrthographicCamera(-14,14,14,-14,.1,90); lc.layers.enable(1);
export const U = { noite:{value:0}, fase:{value:0}, tR:{value:null}, tLua:{value:null}, rM:{value:new T.Matrix4()}, luzB:{value:.9}, time:{value:0}, amb0:{value:V(.2,.26,.5)}, amb1:{value:V(.16,.13,.3)}, kDir:{value:V(0,1,0)}, kCor:{value:V(.5,.65,1)}, sMap:{value:null}, sMat:{value:new T.Matrix4()}, sTam:{value:28}, sMap2:{value:null}, sMat2:{value:new T.Matrix4()}, sTam2:{value:0}, kPos:{value:new T.Vector4(0,0,0,0)}, wR:{value:new T.Vector4()}, wZ:{value:-4}, wD:{value:V(0,.6,-.8)}, wC:{value:V(0,0,0)},
  pl:{value:[0,1,2,3].map(()=>V(0,-99,0))}, pc:{value:[0,1,2,3].map(()=>new T.Vector4(0,0,0,1))}, fogC:{value:V(.2,.28,.55)}, fogP:{value:new T.Vector3(18,90,.8)} };
const VS = `invariant gl_Position;out vec3 vW,vN,vL,vI;out vec2 vU;uniform float time,sway;
void main(){mat4 m=modelMatrix;vI=vec3(1);
#ifdef USE_INSTANCING
m=m*instanceMatrix;
#endif
#ifdef USE_INSTANCING_COLOR
vI=instanceColor;
#endif
vec4 w=m*vec4(position,1.);w.xz+=vec2(sin(time*1.6+w.x*.7+w.z*.4),cos(time*1.3+w.z*.6)*.5)*sway*max(position.y,0.);
vW=w.xyz;vL=position;vU=uv;vN=normalize(transpose(inverse(mat3(m)))*normal);gl_Position=projectionMatrix*viewMatrix*w;}`;
const NO = `float h3(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float ns(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z);}
float fb(vec3 p){return ns(p)*.55+ns(p*2.1)*.28+ns(p*4.3)*.17;}`;
const JAN = `uniform vec4 kPos,wR;uniform float wZ;uniform vec3 wD,wC;
// luz de fora que passa pelo vao da janela (com a cruz do caixilho). devolve 0 ou 1
float jan(vec3 p){if(wC.b<=0.)return 0.;float t=(wZ-p.z)/wD.z;if(t<0.)return 0.;vec2 q=p.xy+wD.xy*t,c=(wR.xy+wR.zw)*.5,h=(wR.zw-wR.xy)*.5,a=abs(q-c);float s=.03+.022*t;return smoothstep(h.x+s,h.x-s,a.x)*smoothstep(h.y+s,h.y-s,a.y)*smoothstep(.05-s*.6,.05+s,a.x)*smoothstep(.05-s*.6,.05+s,abs(q.y-c.y-.3));}
`;
const FS = `precision highp float;layout(location=0) out vec4 oC;layout(location=1) out vec4 oN;in vec3 vW,vN,vL,vI;in vec2 vU;
uniform vec3 cor,cor2,amb0,amb1,kDir,kCor,fogC,fogP,pl[4];uniform vec4 pc[4],par,par2;uniform float id,emi,time,rim,luzB,noite,fase;uniform sampler2D tR,tLua;uniform mat4 rM;uniform vec4 mt;uniform vec4 fx[6];uniform vec3 ci,cb;uniform sampler2D sMap,sMap2;uniform mat4 sMat,sMat2;uniform float sTam,sTam2;
${NO}
${JAN}
#if TIPO==30
uniform sampler2D tex;
#endif
float ign(vec2 p){p+=5.588238*fase;return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
// sombra com meia-luz medida em metros: nitida perto de quem faz a sombra, macia longe
float sombraEm(sampler2D mp,mat4 mt4,float tam,vec3 p,vec3 n,float wMin,float wMax,float wB){float nl=clamp(dot(n,kDir),0.,1.),sl=min(sqrt(1.-nl*nl)/max(nl,.12),4.);vec4 q=mt4*vec4(p+n*(.02+tam*.0009)*(1.+sl*.5),1.);vec3 c=q.xyz*.5+.5;vec2 bd=abs(c.xy-.5);float fora=smoothstep(.44,.495,max(bd.x,bd.y));if(fora>=1.||c.z>1.)return 1.;float g=ign(gl_FragCoord.xy)*6.283,bl=0.,nb=0.,u=1./tam;for(int i=0;i<10;i++){float a=float(i)*2.39996+g,r=sqrt((float(i)+.5)/10.)*wB;float d=texture(mp,c.xy+vec2(cos(a),sin(a))*r*u).r;if(d<c.z-(.012+r*sl*.8+tam*.0006)/90.){bl+=d;nb+=1.;}}if(nb<.5)return 1.;if(nb>9.5&&wMax<wB)return fora;float w=clamp((c.z-bl/nb)*90.*.16,max(wMin,tam*.0011),wMax),s=0.;for(int i=0;i<22;i++){float a=float(i)*2.39996+g,r=sqrt((float(i)+.5)/22.)*w;s+=step(c.z-(.010+r*sl*.8+tam*.0006)/90.,texture(mp,c.xy+vec2(cos(a),sin(a))*r*u).r);}return mix(smoothstep(0.,1.,s/22.),1.,fora);}
float sombra(vec3 p,vec3 n){float s=sombraEm(sMap,sMat,sTam,p,n,.018,.17,.20);
#ifndef LISO
if(sTam2>0.)s=min(s,sombraEm(sMap2,sMat2,sTam2,p,n,.10,.9,.7));
#endif
return s;}
vec3 relevoN(vec3 N,float h,float k){vec3 dx=dFdx(vW),dy=dFdy(vW);float hx=dFdx(h),hy=dFdy(h);vec3 r1=cross(dy,N),r2=cross(N,dx);float d=dot(dx,r1);vec3 g=sign(d)*(hx*r1+hy*r2);return normalize(max(abs(d),1e-9)*N-g*k);}
void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW);if(!gl_FrontFacing)N=-N;vec3 a=cor*vI;float ln=0.,e=emi;
vec3 an=abs(N);vec2 uv=an.y>.7?vW.xz:(an.x>.6?vW.zy:vW.xy);
#if TIPO==1
{float k=vL.x*par.x+.5;float c=floor(k);a*=.86+.28*h3(vec3(c,1.,2.));float g=fb(vec3(vL.x*9.,vL.y*1.1+c*7.,vL.z*4.));a=mix(a,cor2,smoothstep(.5,.62,g)*.45);ln=1.-smoothstep(.0,.05,min(fract(k),1.-fract(k)));}
#endif
#if TIPO==2
{vec2 q=uv*par.xy;q.x+=.5*mod(floor(q.y),2.)+.12*ns(vec3(q*1.7,0.));vec2 c=floor(q),f=abs(fract(q)-.5);float r=h3(vec3(c,3.));a*=.8+.4*r;a=mix(a,cor2,step(.8,r)*.35);ln=1.-smoothstep(.012,.032,min((.5-f.x)/par.x,(.5-f.y)/par.y));}
#endif
#if TIPO==3
{float g=fb(vec3(uv*1.3,1.));a=mix(a,cor2,smoothstep(.40,.70,g)*.22);vec2 q=uv*vec2(1.5,3.4);q.x+=.5*mod(floor(q.y),2.);vec2 c=floor(q),f=abs(fract(q)-.5);float r=h3(vec3(floor(c/vec2(3.,2.)),2.)),on=step(.80,r)*step(.35,h3(vec3(c,7.)));a=mix(a,cor2*.93,on*step(f.x,.46)*step(f.y,.42)*.75);}
#endif
#if TIPO==4
{float g=fb(vec3(vW.xz*.55,1.));a=mix(a,cor2,smoothstep(.42,.58,g));}
#endif
#if TIPO==5
{vec2 q=vL.xz*par.xy;q.x+=.5*mod(floor(q.y),2.);vec2 c=floor(q),f=fract(q)-vec2(.5,.0);float d=length(vec2(f.x,max(0.,f.y-.45)));float r=h3(vec3(c,5.));a*=.74+.5*r;ln=max(smoothstep(.43,.48,abs(f.x))*step(f.y,.6),smoothstep(.44,.5,d));a*=1.-.35*smoothstep(.3,.0,f.y);}
#endif
#if TIPO==6
{float s=smoothstep(-.12,.12,sin(vU.y*par.x+par.y));a=mix(a,cor2,s);}
#endif
#if TIPO==7
{vec2 q=vec2(atan(vL.x,vL.z)*par.x,vL.y*par.y);float s=mod(floor(q.x)+floor(q.y),2.);a=mix(a,cor2,s*.7);vec2 f=abs(fract(q)-.5);ln=smoothstep(.4,.49,max(f.x,f.y))*.8;}
#endif
#if TIPO==48
// globo do olho em 3D: par.xy olhar, par.z altura da palpebra, par2.x iris, par2.y pupila
{vec3 q=normalize(vL);vec2 p=q.xy,o=par.xy;float d=length(p-o),R=par2.x,aa=max(.012,fwidth(d));a=mix(vec3(.80,.80,.90),vec3(.99,.975,.95),smoothstep(-.9,.1,q.z+q.y*.35));
vec3 ir=mix(ci*1.5+.04,ci*.7,smoothstep(-.6,.7,(p.y-o.y)/R));ir=mix(ir,ci*.28,smoothstep(R*.80,R*.88,d));ir=mix(vec3(.05,.03,.05),ir,smoothstep(R*par2.y-aa,R*par2.y+aa,d));a=mix(ir,a,smoothstep(R-aa,R+aa,d));
a=mix(a,a*vec3(.62,.58,.74),smoothstep(.30,.0,par.z-p.y)*.75);a=mix(a,vec3(1.),smoothstep(R*.27+aa,R*.27-aa,length(p-o-vec2(-.34,.36)*R)));a=mix(a,vec3(1.),.8*smoothstep(R*.11+aa,R*.11-aa,length(p-o-vec2(.30,-.34)*R)));if(q.z<0.)a=vec3(.8);e=max(e,.45);}
#endif
#if TIPO==8
{vec3 q=normalize(vL);vec2 p=q.xy;vec2 o=par.xy;float d=length((p-o)*vec2(1.,.92));a=vec3(.99,.97,.93);a=mix(a,cor,1.-smoothstep(par2.x-.02,par2.x+.02,d));a=mix(a,vec3(1),1.-smoothstep(.26,.32,length(p-o-vec2(-.32,.38)*par2.x)/par2.x));a=mix(a,vec3(1),1.-smoothstep(.1,.16,length(p-o-vec2(.3,-.3)*par2.x)/par2.x));
 float t=1.-2.*par.z+par2.y*p.x+.12*p.x*p.x,b=-1.+2.*par.w+.1*p.x*p.x;a=mix(a,vec3(.66,.85,.97),.85*par2.z*(1.-smoothstep(b+.16,b+.24,p.y-.05*sin(p.x*7.))));float L=max(smoothstep(t-.01,t+.01,p.y),1.-smoothstep(b-.01,b+.01,p.y));a=mix(a,cor2,L);ln=max(1.-smoothstep(.02,.075,abs(p.y-t)),(1.-smoothstep(.0,.05,abs(p.y-b)))*step(.02,par.w));if(q.z<0.)discard;e=max(e,.12*(1.-L));}
#endif
#if TIPO==9
{vec3 q=normalize(vL);float x=q.x*1.12,y=q.y-par.y*(x*x-.35);if(q.z<0.||abs(x)>par.z)discard;float w=1.-(x*x)/(par.z*par.z);float hh=.045+par.x*w;if(abs(y)>hh)discard;a=mix(cor,cor2,(1.-smoothstep(.0,.04,y+par.x*.35-.2*x*x))*step(.12,par.x));if(par.x>.2&&y>hh*.62)a=vec3(1.,.98,.94);}
#endif
#if TIPO==10
{float g=fb(vL*par.x);a=mix(a,cor2,smoothstep(.48,.56,g)*.6);}
#endif
#if TIPO==13
{vec3 q=vL*par.x,c=floor(q);float d=9.;vec3 k;for(int i=0;i<8;i++){vec3 g=c+vec3(i&1,(i>>1)&1,i>>2)-.0;vec3 w=vec3(h3(g),h3(g+7.),h3(g+13.));vec3 e=q-g-(w-.5)*.35;float an=atan(e.y,e.x+e.z);float l=length(e)*(1.+.22*cos(an*5.));if(l<d){d=l;k=w;}}a=mix(a,mix(cor2,vec3(.95,.72,.3),step(.6,k.x)),1.-smoothstep(.30,.33,d));a=mix(a,vec3(1.,.96,.85),1.-smoothstep(.09,.12,d));}
#endif
#if TIPO==12
{vec2 q=vec2(abs(vL.x)-.66,vL.y+.32);a=mix(a,cor2,smoothstep(.3,.08,length(q*vec2(1.,1.3)))*step(0.,vL.z)*.75);}
#endif
#if TIPO==11
{float g=smoothstep(.0,-.12,vL.y+.12*vL.x*vL.x*4.+(fb(vL*7.)-.5)*.25-par.x);a=mix(a,cor2,g*.75);}
#endif
#if TIPO==45
// fachada com janelas. par: largura e altura do andar, chance de luz acesa
if(an.y<.6){vec2 q=vec2(an.x>an.z?vL.z:vL.x,vL.y+100.)/par.xy;vec2 c0=floor(q),f=fract(q)-.5;float h=h3(vec3(c0,floor(vW.x*.13)+9.));float w0=step(abs(f.x),.30)*step(abs(f.y),.32),fr=step(abs(f.x),.37)*step(abs(f.y),.39);a=mix(a,a*1.18+.04,fr);a=mix(a,mix(cor2,cor2*1.5+.12,step(.1,f.y+f.x*.6)),w0);if(h<par.z+.22*noite&&w0>.5){a=vec3(1.,.80,.46);e=.85;}a*=1.-.22*smoothstep(.46,.48,abs(f.y));a*=.82+.18*smoothstep(0.,5.,vW.y+23.);}
#endif
#if TIPO==46
// chao da cidade: grama, calcada, asfalto e faixa
{vec2 q=abs(fract(vW.xz/par.xy)-.5)*par.xy;float d=min(q.x,q.y);vec2 q2=vec2(q.x<q.y?vW.z:vW.x,0.);a=mix(a,a*.82,step(.5,fb(vW*.9)));a=mix(vec3(.86,.76,.68),a,step(1.42,d));a=mix(cor2,a,step(1.06,d));a=mix(a,vec3(1.,.93,.78),step(d,.045)*step(.5,fract(q2.x*.7))*step(1.2,max(q.x,q.y)));}
#endif
#if TIPO==47
a=mix(a,cor2,step(.5,fract(vL.x*par.x)));
#endif
#if TIPO==43
// vidro: reflexo do ceu, faixa diagonal e cortina
{vec2 q=vec2(vL.x,vL.y);a=mix(cor,cor2,smoothstep(-.8,.8,q.y+q.x*.25));float d=q.x*.8+q.y+h3(floor(vW*.21))*0.;float s=smoothstep(.02,.03,abs(d-.12)-.10)*1.;a=mix(vec3(.80,.91,1.),a,mix(.55,1.,s));a=mix(vec3(.80,.91,1.),a,mix(.7,1.,smoothstep(.02,.03,abs(d+.22)-.035)));float cu=abs(q.x)-(.36+.10*sin(q.y*2.2+1.6));vec3 cc=mix(vec3(.96,.90,.80),vec3(.82,.74,.68),step(.5,fract(q.x*9.)));a=mix(a,cc,smoothstep(0.,.012,cu)*.85);float me=min(abs(q.x),abs(q.y-.12));float ac=noite*step(.42,h3(floor(vW*vec3(.42,.38,.1))+3.));vec3 lz=mix(vec3(1.,.62,.26),vec3(1.,.80,.48),smoothstep(-.7,.6,q.y))*(1.-.35*smoothstep(0.,.012,cu));a=mix(a*(1.-.75*noite),lz,ac);e=mix(e,1.35,ac);e*=1.-.9*noite*(1.-ac);a=mix(vec3(.95,.91,.83),a,smoothstep(.026,.032,me));e*=smoothstep(.026,.032,me);}
#endif
#if TIPO==64
// meteoro: pedra escura com rachaduras de lava que pulsam. par: escala, brilho
{vec3 w0=vL*par.x+vec3(ns(vL*3.+2.),ns(vL*3.+6.),ns(vL*3.+11.))*.35;float q=min(abs(ns(w0)-.5),abs(ns(w0*1.7+7.)-.5)*.75),g=ns(vL*4.1+9.);float k=smoothstep(.040+.02*g,.008,q),h=smoothstep(.17,.0,q);a=mix(cor,cor2,.2+.7*fb(vL*6.));a=mix(a,vec3(.72,.16,.05),h*.55);a=mix(a,mix(vec3(1.,.30,.04),vec3(1.,.78,.26),k*k),k);e=max(e,par.y*k);}
#endif
#if TIPO==44
// folhagem: tufos de folha em tres tons
{vec3 q=vL*par.x;float n1=ns(q*2.3),n2=ns(q*9.),n3=ns(q*vec3(19.,14.,19.));float g=N.y*.42+n1*.55+(n2-.5)*.55+(n3-.5)*.35;a=mix(cor2,cor,smoothstep(.20,.26,g));a=mix(a,min(vec3(1),cor*1.25+vec3(.05,.07,0.)),smoothstep(.62,.68,g));}
#endif
#if TIPO==40
// rosto desenhado: olho, cilio, sobrancelha, boca, bochecha, barba
{float cz=vL.z+.12;if(cz>.02){vec2 p=vec2(atan(vL.x,cz)*.5,vL.y);float aa=max(.0022,fwidth(p.y)*.8);float l=p.x<0.?-1.:1.,ax=abs(p.x);const vec3 TI=vec3(.10,.055,.085);
float bl=smoothstep(.105,.02,length(vec2(ax-.25,(p.y-.15)*1.4)));a=mix(a,cor2,bl*fx[1].w*.6);
if(fx[1].w>.75){float hc=smoothstep(.006,.003,abs(fract((ax+(p.y-.155)*.35)*26.)-.5)/26.)*step(abs(ax-.262),.055)*step(abs(p.y-.155),.022);a=mix(a,cor2*.7,hc*.8);}
float pl0=fx[4].x;if(pl0>0.){a=mix(a,vec3(.66,.78,.93),pl0*.8*smoothstep(-.35,.75,p.y));float ris=smoothstep(.16,.10,abs(fract(p.x*17.)-.5))*smoothstep(.50+.07*sin(floor(p.x*17.)*2.4),.72,p.y);}
if(fx[4].z>0.){float d=smoothstep(.006+aa,.006,abs(length(vec2(ax-.10,(p.y-.02)*.8))-.135))*step(ax,.24)*step(.12,ax)*step(-.05,p.y)*step(p.y,.13);d=max(d,smoothstep(.005+aa,.005,abs(length(vec2(ax-.18,p.y-.36))-.185))*step(p.y,.215)*step(abs(ax-.18),.08));a=mix(a,a*vec3(.72,.58,.56),d*fx[4].z);}
if(fx[5].x>0.&&fx[5].x<.9){float my=p.y-par.y,bq=smoothstep(.17,-.05,my-smoothstep(.12,.42,ax)*.16)*smoothstep(.55,.40,ax);a=mix(a,cb,bq*fx[5].x*(.8+.4*ns(vec3(p.x*230.,p.y*170.,1.))));float sm=smoothstep(.022,.0,abs(ax-.105-.32*max(0.,.11-my)))*smoothstep(-.02,.03,my)*smoothstep(.17,.10,my);a=mix(a,a*vec3(.80,.66,.62),sm*.55);}else if(fx[5].x>0.){float m=length((p-vec2(0.,.040))/vec2(.130,.070)),li=mix(.035,.40,smoothstep(.19,.40,ax))+.012*sin(ax*90.);float bb=smoothstep(-aa,aa,li-p.y)*smoothstep(1.-aa*9.,1.+aa*9.,m);a=mix(a,cb*(.92+.2*step(.5,ns(vec3(p.x*60.,p.y*9.,1.)))),bb*min(1.,fx[5].x));}
float es=fx[4].y,ar=fx[1].z;vec2 q=vec2(ax-.168,p.y-.352);q.y-=q.x*.06;if(par.x>1.5)q.y+=9.;float w=.092*es*mix(1.,ar,.35),h=.098*es*ar,x=clamp(q.x/w,-1.,1.),rr=abs(x);
float U0=h*.9*pow(max(0.,1.-pow(rr,2.5)),.58)+.012*x*(1.+fx[2].w),Lo=-h*.8*pow(max(0.,1.-pow(rr,2.8)),.66)+.008*x;float an=fx[1].y;float tp=mix(U0,Lo+.004,fx[0].z);if(an>0.)tp=min(tp,mix(h*2.,h*(.30+.62*x),an));else tp=min(tp,mix(h*2.,h*(.36-.62*x),-an));tp=max(tp,Lo);float bt=min(tp,mix(Lo,U0,fx[0].w*.75));
float dn=step(abs(q.x),w)*smoothstep(-aa,aa,tp-q.y)*smoothstep(-aa,aa,q.y-bt);
float ap=step(.5,fx[5].y);dn*=1.-ap;if(dn>0.){vec3 o=vec3(.985,.975,.97);o=mix(o,vec3(.66,.70,.88),smoothstep(.040,.030,tp-q.y));vec2 ic=vec2(fx[0].x*l*w*.62-.05*w,fx[0].y*h*.55-.004);float ri=.071*mix(1.,fx[1].x,.75)*es;vec2 g=(q-ic)/vec2(ri);float d=length(g);
vec3 ir=mix(ci*1.25,ci*.62,smoothstep(-.75,.55,g.y));ir=mix(ir,TI*.9,smoothstep(.80,.88,d));ir=mix(ir,TI*.6,smoothstep(.47,.42,length(g*vec2(1.08,1.))));
vec2 gb=vec2(g.x*l,g.y);ir=mix(ir,vec3(1.),smoothstep(.27,.21,length(gb-vec2(-.34,.38))));float am=max(.03,fwidth(d));o=mix(o,ir,smoothstep(1.+am,1.-am,d));o=mix(o,o*vec3(.70,.70,.84),smoothstep(.026,.018,tp-q.y)*.7);a=mix(a,o,dn);e=max(e,.5*dn);}
float th=(.0085+.0065*smoothstep(-.8,.9,x)+.006*fx[2].w)*mix(1.,.72,fx[0].z)*sqrt(max(0.,1.-pow(rr,9.)));float ls=smoothstep(th+aa,th-aa,abs(q.y-tp-th*.55))*step(abs(q.x),w);
if(fx[2].w>0.){for(int i=0;i<3;i++){vec2 s0=vec2(w*(.70+.13*float(i)),0.),A=vec2(s0.x,mix(h*.9*pow(max(0.,1.-pow(s0.x/w,2.5)),.58),Lo,fx[0].z)+.012),B=A+vec2(.036+.005*float(i),.034-.013*float(i));vec2 pa=q-A,ba=B-A;float t=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);ls=max(ls,smoothstep(.0085*(1.-t)+aa,.0085*(1.-t),length(pa-ba*t)));}}
ls=max(ls,smoothstep(.003+aa,.003,abs(q.y-bt+.003))*step(-.2,x)*step(abs(q.x),w*.97)*.45);ls*=1.-ap;if(ap>.5){{float yy=-.022+.030*x*x-.012*x;ls=max(ls,smoothstep(.0115+aa,.0115-aa,abs(q.y-yy)/max(.3,1.-.6*rr*rr))*step(abs(x),.999));for(int i=0;i<3;i++){float sg=float(i)-1.;vec2 A=vec2(w*1.10,-.006+sg*.016),B=A+vec2(.042,sg*.026),pa=q-A,ba=B-A;float t=clamp(dot(pa,ba)/dot(ba,ba),0.,1.);a=mix(a,a*vec3(.55,.40,.40),smoothstep(.0055+aa,.0055-aa,length(pa-ba*t)));}a=mix(a,a*vec3(.78,.62,.60),smoothstep(.10,.02,length((q-vec2(0.,.01))*vec2(1.,1.5)))*.55);}}a=mix(a,TI,ls);a=mix(a,a*vec3(.62,.46,.46),(1.-ap)*smoothstep(.004+aa,.004,abs(q.y-tp-.026-.008*(1.-rr)))*step(rr,.86)*.7);
{float by=.158+fx[2].x*.045+(ar-1.)*.12,xb=(q.x-.010)/.118,yb=by+.020*(1.-xb*xb)+fx[2].y*.045*xb;float tb=fx[2].z*mix(1.,.38,smoothstep(-.6,1.,xb))*smoothstep(1.03,.90,abs(xb));a=mix(a,cb,smoothstep(tb+aa,tb-aa,abs(q.y-yb))*step(abs(xb),1.03));}
{vec2 m=vec2(p.x-fx[3].w,p.y-(par.x>1.5?par.y:.038));if(par.x>1.5)m/=par.z;float mw=fx[3].z*.205+fx[3].x*.02,X=m.x/mw,yc=fx[3].y*.085*(X*X-.35),op=max(0.,fx[3].x-.03),k=max(0.,1.-X*X),hh=op*.37,rd=smoothstep(.36,.22,fx[3].z)*smoothstep(.02,.12,op),y1=mix(yc,-.012,rd)+hh*mix(.13,.42,rd)*pow(k,.5),y0=mix(yc,-.012,rd)-hh*mix(1.12,.92,rd)*pow(k,.55);
if(op>.004){float f=step(abs(X),1.)*smoothstep(-aa,aa,y1-m.y)*smoothstep(-aa,aa,m.y-y0);vec3 o=vec3(.36,.07,.13);o=mix(o,vec3(.93,.42,.45),smoothstep(-aa,aa,.80-length((m-vec2(0.,yc-hh*.98))/vec2(mw*.72,hh*.72+.001))));float dt=min(.036,hh*.42)*(1.-.75*rd);o=mix(o,vec3(.99,.98,.96),smoothstep(-aa,aa,m.y-y1+dt)*step(.05,op));if(fx[4].w>.5){float gl=smoothstep(.006,.003,abs(fract(m.x*17.)-.5)/17.);gl=max(gl,smoothstep(.007,.003,abs(m.y-mix(y0,y1,.5))));o=mix(vec3(.99,.98,.96),vec3(.45,.36,.46),gl*.8);}a=mix(a,o,f);e=max(e,.25*f);float lm=smoothstep(.0065+aa,.0065-aa,min(abs(m.y-y1),abs(m.y-y0)))*step(abs(X),1.);a=mix(a,TI,lm);}
else {float lm=smoothstep(.0075+aa,.0075-aa,abs(m.y-yc)/max(.25,1.-.6*pow(abs(X),4.)))*step(abs(X),1.);a=mix(a,TI*1.3,lm);}
if(par.x<1.5)a=mix(a,a*vec3(.74,.60,.60),smoothstep(.005+aa,.005,abs(m.y-(yc-hh*.95-.042)))*step(abs(m.x),.035)*.7);}
}}
#endif
#if TIPO==41
// cabelo: fios e faixa de brilho
{float s=ns(vec3(cos(vU.x*6.283)*3.2,sin(vU.x*6.283)*3.2,id*.7+vU.y*1.2));a*=.88+.22*smoothstep(.45,.55,s);float hb=dot(N,normalize(V*.55+vec3(0.,1.,0.)))+(s-.5)*.16;if(par.y>0.){float fr=smoothstep(.09,.17,min(vU.x,1.-vU.x));a=mix(a,cb,fr*par.y*smoothstep(.52,1.,vU.y+(s-.5)*.12));}}
#endif
#if TIPO==42
// tecido: dobra perto da junta, costura, desgaste. par: junta, alcance, forca, semente. par2.x: 1 jeans, 2 canelado
{float th=vU.x*6.2832,mk=exp(-pow((vU.y-par.x)/par.y,2.));float g=1.-abs(2.*ns(vec3(cos(th)*1.1+par.w,vU.y*par2.y+.55*sin(th+par.w),sin(th)*1.1))-1.);a=mix(a,cor2,smoothstep(.80,.88,g)*mk*par.z);
if(par2.x>.5&&par2.x<1.5){float sx=abs(sin(th))*cos(th);a=mix(a,min(vec3(1),a*1.3+.03),.55*smoothstep(.55,.95,sin(th))*exp(-pow((vU.y-.27)/.17,2.)));float se=min(abs(vU.x-.5),min(vU.x,1.-vU.x));a=mix(a,cor2*.75,smoothstep(.007,.004,se));a=mix(a,vec3(.93,.66,.32),smoothstep(.004,.002,abs(se-.016))*step(.35,fract(vU.y*46.))*.85);}
if(par2.x>1.5){a=mix(a,cor2,mix(.27,smoothstep(.2,.5,sin(th*34.))*.55,1.-smoothstep(.12,.40,fwidth(vU.x)*34.)));}}
#endif
#if TIPO==61
{vec3 d=normalize(vL);float h=clamp(d.y,0.,1.);a=mix(vec3(.060,.075,.20),vec3(.006,.010,.045),pow(h,.55));vec3 q=d*90.;vec3 c0=floor(q);float s=h3(c0);vec3 f=fract(q)-.5;a+=vec3(.8,.9,1.2)*step(.962,s)*smoothstep(.30,.0,length(f))*(.5+.5*sin(time*2.+s*900.))*1.6;float n=fb(vec3(d.xz*4./(d.y+.35)+time*.02,2.));float mo=pow(max(dot(d,normalize(vec3(0.,14.5,-8.))),0.),7.);a+=vec3(.20,.26,.46)*smoothstep(.45,.75,n)*(.25+1.3*mo)+vec3(.16,.22,.42)*mo;oC=vec4(a,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==62
// lua: mares escuros, crateras em tres tamanhos e raios claros
{vec3 p=normalize(vL);vec2 tu=vec2(atan(p.z,p.x)/6.28318+.5,asin(clamp(p.y,-1.,1.))/3.14159+.5);vec2 gx=dFdx(tu),gy=dFdy(tu);gx.x-=floor(gx.x+.5);gy.x-=floor(gy.x+.5);vec4 lt=textureGrad(tLua,tu,gx,gy);float al0=lt.r,hh=lt.g;
vec3 N2=relevoN(normalize(vN),hh,.42);float li=clamp(dot(N2,normalize(vec3(-.55,.30,.78)))*.95+.25,0.,1.3);vec3 V0=normalize(cameraPosition-vW);float bo=pow(1.-max(dot(normalize(vN),V0),0.),3.);a=vec3(1.02,.97,.88)*al0*li*1.55+vec3(.35,.50,.95)*bo*.8;oC=vec4(a,1);oN=vec4(N2*.5+.5,id);return;}
#endif
#if TIPO==20
{vec3 d=normalize(vL);float h=clamp(d.y,-.3,1.);vec3 lo=pow(cor2,vec3(2.2)),hi=pow(cor,vec3(2.2));a=mix(lo*1.25,hi*1.15,smoothstep(-.10,.40,h));a=mix(a,lo*vec3(1.35,.85,.62)*1.3,smoothstep(.16,-.10,h)*.7);float su=max(dot(d,kDir),0.);a+=vec3(1.,.55,.22)*(.55*pow(su,6.)+1.2*pow(su,60.))+vec3(1.,.82,.55)*14.*smoothstep(.9988,.9994,su);
vec3 q=vec3(atan(d.x,-d.z)*2.3+time*.004,d.y*7.5,1.);float w=fb(q*.8+7.);q.xy+=w*.55;float n=fb(q)*.62+fb(q*3.3+3.)*.27+ns(q*13.)*.11;vec3 o2=q+vec3(kDir.x*.20,.26,0.);float n2=fb(o2)*.62+fb(o2*3.3+3.)*.27+ns(o2*13.)*.11;float th=.46+.30*smoothstep(.10,.75,d.y);float m=smoothstep(th,th+.13,n);float li=smoothstep(-.10,.12,n-n2);vec3 cc=mix(vec3(.46,.36,.58),vec3(1.75,1.15,.78),li)+vec3(.9,.45,.18)*pow(su,5.)*(1.-m*.6);a=mix(a,cc,m*smoothstep(-.10,.06,d.y)*smoothstep(.85,.40,d.y)*.92);oC=vec4(a,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==63
// ceu de Marte: rosa-poeira embaixo, escuro com estrelas em cima, sol pequeno e azulado
{vec3 d=normalize(vL);float h=clamp(d.y,-.2,1.);a=mix(vec3(.95,.46,.24),vec3(.48,.20,.17),smoothstep(-.02,.30,h));a=mix(a,vec3(.075,.035,.075),smoothstep(.22,.80,h));vec3 q=d*80.;vec3 c0=floor(q);float s=h3(c0);a+=vec3(1.,.9,.85)*step(.965,s)*smoothstep(.28,.0,length(fract(q)-.5))*smoothstep(.25,.6,h)*1.1;float su=max(dot(d,kDir),0.);a+=vec3(.55,.62,.75)*(.40*pow(su,24.)+.9*pow(su,300.))+vec3(6.)*smoothstep(.9994,.9997,su);float n=fb(vec3(d.xz*3./(d.y+.30)+time*.01,2.));a=mix(a,vec3(1.,.60,.38),smoothstep(.52,.80,n)*.22*smoothstep(.0,.15,h));oC=vec4(a,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==70
// tabua encerada: veio fino, junta escura, cada tabua de um tom. par.x: largura, par.y: comprimento
{vec2 q=vec2(vW.x/par.x,vW.z/par.y);float c=floor(q.x);q.y+=h3(vec3(c,3.,1.));float d=floor(q.y),r0=h3(vec3(c,d,5.));vec2 f=vec2(fract(q.x)*par.x,fract(q.y)*par.y);float an0=fb(vec3(vW.x*3.2+r0*40.,vW.z*.34+r0*9.,r0*7.)),ve=ns(vec3(vW.x*34.+an0*9.,vW.z*1.3+r0*30.,2.));a=mix(cor2,cor,.25+.55*r0+.35*(an0-.5));a*=.86+.20*ve;a=mix(a,cor2*.62,smoothstep(.60,.72,ns(vec3(vW.x*11.+an0*7.,vW.z*.55+r0*50.,4.)))*.45);ln=1.-smoothstep(.006,.022,min(min(f.x,par.x-f.x),min(f.y,par.y-f.y)));}
#endif
#if TIPO==71
// papel de parede: listra larga de dois tons, florzinha e mancha de tempo
{float sx=an.x>.6?vW.z:vW.x;float li=smoothstep(-.10,.10,sin(sx*par.x));a=mix(a,cor2,li*.55);vec2 q=vec2(sx,vW.y)*par.y;q.x+=.5*mod(floor(q.y),2.);vec2 f=fract(q)-.5;float an0=atan(f.y,f.x),fl=smoothstep(.02,-.02,length(f)-.13-.055*cos(an0*5.));a=mix(a,cor2*1.12+.05,fl*.5);a=mix(a,cor2*.7,smoothstep(.03,.0,length(f)-.02)*.7);a*=.90+.16*fb(vec3(sx*.6,vW.y*.6,3.));a*=.94+.08*ns(vec3(sx*26.,vW.y*26.,1.));}
#endif
#if TIPO==72
// cidade molhada fora de foco atras do vidro, com gota escorrendo
{vec2 p=vL.xy;vec2 g0=vec2(floor(p.x*7.),0.);float ru=h3(vec3(g0.x,1.,1.));float gy=fract(p.y*.55+time*(.10+.25*ru)+ru*7.);vec2 gp=vec2(fract(p.x*7.)-.5-.22*sin(p.y*5.+ru*20.),(gy-.5)*2.6);float gota=smoothstep(.20,.05,length(gp*vec2(1.5,1.)))*step(.45,ru);p+=gota*vec2(.35,.7);vec3 c0=mix(vec3(.030,.050,.12),vec3(.10,.09,.17),smoothstep(3.,-2.5,p.y));for(int k=0;k<3;k++){float es=1.6+float(k)*.7;vec2 q=p*es+float(k)*vec2(3.3,1.7),c1=floor(q);for(int i=0;i<9;i++){vec2 g=c1+vec2(i%3-1,i/3-1);float r1=h3(vec3(g,float(k)+2.));if(r1<.52+.10*float(k)+.10*p.y)continue;vec2 ce=g+.5+.35*vec2(h3(vec3(g,7.))-.5,h3(vec3(g,9.))-.5);float R=.20+.20*h3(vec3(g,4.)),dd=length(q-ce);float di=smoothstep(R,R-.05,dd)*(.55+.45*smoothstep(R*.6,R,dd));float hu=h3(vec3(g,12.));vec3 co=hu<.55?vec3(1.,.52,.16):hu<.75?vec3(1.,.16,.12):hu<.9?vec3(.20,.62,1.):vec3(.25,1.,.62);c0+=co*di*(.35+.45*r1)*(.85+.15*sin(time*2.+r1*60.));}}c0+=vec3(.25,.32,.45)*gota*.35;float ch=smoothstep(.86,1.,ns(vec3(p.x*24.+p.y*1.4,p.y*1.1+time*13.,2.)));c0+=vec3(.20,.26,.38)*ch*.35;oC=vec4(c0*(1.+emi),1);oN=vec4(.5,.5,1,0);return;}
#endif
#if TIPO==74
// Terra: mar, terra, gelo, nuvem e halo azul. A parte sem sol mostra as luzes das cidades
{vec3 q=normalize(vL),n0=normalize(vN);vec3 w1=q*2.1+vec3(1.3,4.,2.2);float co=fb(w1+.6*fb(w1*2.)),te=smoothstep(.515,.535,co);float li=max(dot(n0,kDir),0.),am=smoothstep(-.10,.25,dot(n0,kDir));vec3 mar=mix(vec3(.010,.055,.19),vec3(.03,.20,.36),smoothstep(.44,.52,co)),ter=mix(vec3(.05,.15,.035),vec3(.32,.22,.09),smoothstep(.45,.62,fb(q*5.)));ter=mix(ter,vec3(.75),smoothstep(.80,.90,abs(q.y)+.1*fb(q*6.)));a=mix(mar,ter,te);vec3 V0=normalize(cameraPosition-vW);float es=pow(max(dot(n0,normalize(kDir+V0)),0.),50.)*(1.-te);vec3 qn=q*3.+vec3(time*.006,0.,0.);float nu=smoothstep(.47,.68,fb(qn+.9*fb(qn*1.7)));vec3 c0=a*li*2.7+vec3(1.,.85,.6)*es*.9;c0=mix(c0,vec3(1.)*(li*2.1+.01),nu*.9);c0+=vec3(1.,.6,.2)*te*(1.-am)*(1.-nu)*smoothstep(.62,.80,ns(q*40.))*.8;float fz0=pow(1.-max(dot(n0,V0),0.),2.6);c0+=vec3(.16,.42,1.)*fz0*(am*2.2+.05);oC=vec4(c0,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==75
// espaco visto da Lua: preto, estrela fina e a faixa da galaxia
{vec3 d=normalize(vL);a=vec3(.0015,.002,.005);for(int k=0;k<2;k++){vec3 q=d*(110.+90.*float(k)),c0=floor(q);float s0=h3(c0+float(k)*17.);a+=mix(vec3(.65,.8,1.3),vec3(1.3,.95,.7),h3(c0+3.))*step(.975,s0)*smoothstep(.34,.0,length(fract(q)-.5))*(1.-.5*float(k))*2.;}float fa=dot(d,normalize(vec3(.45,.72,.30)));float g=exp(-fa*fa*16.);a+=vec3(.012,.012,.026)*g*(.4+1.2*fb(d*6.))+vec3(.045,.028,.040)*g*smoothstep(.5,.75,fb(d*11.+3.))*.6;oC=vec4(a,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==73
// po da Lua
{float g=fb(vW*.35);a=mix(a,cor2,smoothstep(.40,.66,g)*.6);a*=.86+.26*ns(vW*9.);a=mix(a,a*1.35,smoothstep(.80,.90,ns(vW*5.+4.))*.5);}
#endif
#if TIPO==30
a=texture(tex,vU).rgb;
#endif
#if TIPO==21
{vec2 p=vL.xy;float g=fb(vec3(p*par.x,2.));a=mix(cor,cor2,smoothstep(.47,.53,g)*.55);oC=vec4(pow(a,vec3(2.2))*(1.+emi),1);oN=vec4(.5,.5,1,.0);return;}
#endif
float rg=mt.x,vis=1.;
#if TIPO==42
{vec2 k=vU*vec2(104.,128.);vis=1.-smoothstep(.12,.42,max(fwidth(k.x),fwidth(k.y)));if(par2.x>1.5)vis=0.;if(vis>0.){float kn=abs(fract(k.x)-.5)*2.,h=(1.-kn*kn)*(.6+.4*sin(k.y*6.283+kn*2.6));N=relevoN(N,h,.0055*vis);a*=1.-.16*vis*(1.-h);}float dm=ns(vec3(cos(vU.x*6.283)*1.6+par.w,vU.y*9.,sin(vU.x*6.283)*1.6));N=relevoN(N,dm,.045);}
#endif
#if TIPO==41
{float nf=par.z>0.?par.z:9.,w=vU.x*nf+.55*ns(vec3(vU.x*7.,vU.y*2.6,id)),g=abs(fract(w)-.5)*2.,f2=abs(fract(w*3.+.3)-.5)*2.;vis=1.-smoothstep(.3,1.,fwidth(w)*3.);N=relevoN(N,(1.-g*g)+.35*f2*vis,.012);a*=.62+.38*smoothstep(0.,.55,1.-g*g)+.10*f2*vis;}
#endif
#if TIPO==40
{float po=ns(vL*95.);N=relevoN(N,po,.00035);}
#endif
#if TIPO==2
N=relevoN(N,ns(vec3(uv*7.,1.))-ln*1.2,.05);
#endif
#if TIPO==44
N=relevoN(N,ns(vL*par.x*8.),.10);
#endif
#if TIPO==73
{float q=.55*fb(vW*1.1)+.30*fb(vW*3.7)+.10*ns(vW*17.)*(1.-smoothstep(12.,40.,length(cameraPosition-vW)));N=relevoN(N,q,.26);}
#endif
#if TIPO==70
N=relevoN(N,-ln*.5+.12*ns(vec3(vW.x*30.,vW.z*1.6,1.)),.018);
#endif
#if TIPO==71
N=relevoN(N,ns(vW*22.),.004);
#endif
#if TIPO==50
{float q=fb(vW*.85)+.45*ns(vW*3.6);N=relevoN(N,q,.42);}
#endif
vec3 al=pow(clamp(a,0.,2.),vec3(2.2));
float nk=dot(N,kDir),sh=(nk<-.30&&mt.w<.3)?0.:sombra(vW,normalize(vN)*(gl_FrontFacing?1.:-1.)),nv=max(dot(N,V),0.);vec3 kL=pow(kCor,vec3(2.2))*4.6*(kPos.w>0.?.05+.95*exp(-pow(length((vW-kPos.xyz)*vec3(1.,.8,1.))/kPos.w,2.)):1.),a0=pow(amb0,vec3(2.2))*2.6,a1=pow(amb1,vec3(2.2))*2.6;
float ss=mt.w;
#ifdef LISO
sh=mix(sh,1.,smoothstep(.16,-.10,nk)*min(1.,ss*1.6)*.9);
#endif
vec3 wr=vec3(.34,.22,.17)*ss+.03;vec3 df=clamp((vec3(nk)+wr)/((1.+wr)*(1.+wr)),0.,1.),s3=mix(vec3(sh),pow(vec3(sh),vec3(.80,.95,1.)),ss);
vec3 L=mix(a1,a0,smoothstep(-1.,1.,N.y))+kL*df*s3;
{float jw=jan(vW);L+=wC*jw*max(dot(N,wD),0.)*3.;}
for(int i=0;i<4;i++){vec3 d=pl[i]-vW;float r=length(d);if(r>=pc[i].w)continue;d/=r;float at=pow(clamp(1.-r/pc[i].w,0.,1.),2.);L+=pow(pc[i].rgb,vec3(1.6))*2.*at*clamp((dot(N,d)+.15)/1.15,0.,1.);}
vec3 Hh=normalize(kDir+V);float nh=max(dot(N,Hh),0.),r2=rg*rg,dd=nh*nh*(r2*r2-1.)+1.,D0=r2*r2/(3.1416*dd*dd+1e-5),fz=pow(1.-nv,5.),vi=.25/mix(max(nk,.05)*nv+.02,1.,.5+.5*rg);vec3 sp=kL*mt.y*min(D0,60.)*(.04+.96*pow(1.-max(dot(V,Hh),0.),5.))*vi*max(nk,0.)*sh;
vec3 Rf=reflect(-V,N);vec3 en=mix(a1*.7,mix(vec3(1.05,.62,.36),vec3(.40,.60,1.10),smoothstep(0.,.8,Rf.y)),smoothstep(-.75,.65,Rf.y));en=mix(en,mix(vec3(.55,.34,.16),vec3(.34,.46,.90),smoothstep(-.1,.7,Rf.y)),noite);sp+=en*(.04+.55*fz)*mt.y*(1.-rg)*(1.-rg)*1.5;
// contraluz: borda acesa dos dois lados, como em filme
vec3 dr=normalize(cross(vec3(0.,1.,0.),V));float ld=sign(dot(dr,kDir)+1e-4);float bz=pow(1.-nv,2.6);vec3 bl=vec3(0.);
#ifdef LISO
bl=(kL*.62*luzB*smoothstep(-.1,.75,dot(N,normalize(dr*ld+vec3(0.,.35,0.)-V*.25)))+vec3(.34,.50,1.05)*.95*luzB*smoothstep(.0,.8,dot(N,normalize(-dr*ld+vec3(0.,.25,0.)-V*.25))))*bz*rim;
#if TIPO==41
bl*=.45;
#endif
#endif
vec3 shn=mt.z*pow(1.-nv,2.2)*(a0*1.3+kL*.22*sh);
#if TIPO==41
{float t2=dot(N,normalize(V*.45+kDir*.35+vec3(0.,.8,0.)));float q=ns(vec3(vU.x*40.,vU.y*1.5,id));sp+=pow(cor2,vec3(2.2))*(kL*.55*sh+a0)*pow(clamp((t2+(q-.5)*.10-.72)/.28,0.,1.),3.)*.62*par.x;}
#endif
#if TIPO==48
{vec3 q0=normalize(vL);L=mix(L,vec3(dot(L,vec3(.33))),.35)*mix(.55,1.,smoothstep(-.05,.45,par.z-q0.y));e*=.25;}
#endif
#ifdef BALAO
L+=kL*max(nk,0.)*(1.-sh)*.42;
{float tr=pow(clamp(dot(-V,kDir)*.5+.5,0.,1.),2.);al=pow(al,vec3(1.12));L+=kL*(.22+.75*tr)*(.35+.65*(1.-nv));}
#endif
vec3 c=al*L*(1.-.45*ln);c=mix(c,al*1.1,clamp(e,0.,1.))+al*max(e-1.,0.)*3.+sp+bl*(al*.7+.12)+shn*(al*.8+.06);
#ifdef POLIDO
{float ru0=ns(vec3(vW.x*2.1,vW.z*1.1,5.)),bl0=mix(.004,.013,ru0);vec4 q=rM*vec4(vW,1.);vec2 ru=q.xy/q.w*.5+.5+clamp(N.xz,-.3,.3)*.05;vec3 rf=vec3(0.);float g=ign(gl_FragCoord.xy)*6.283;for(int i=0;i<12;i++){float an0=float(i)*2.39996+g,r0=sqrt((float(i)+.5)/12.)*bl0;rf+=min(texture(tR,ru+vec2(cos(an0),sin(an0)*2.6)*r0).rgb,vec3(6.));}rf/=12.;float fr=(.07+.60*pow(1.-nv,3.2))*(1.-.45*ru0)*(1.-.7*ln);c=c*(1.-fr)+rf*fr;}
#endif
#ifdef MOLHADO
{float pn=fb(vec3(vW.xz*.42+3.,1.)),po=smoothstep(.30,.44,pn),pl0=ns(vec3(uv*7.,1.));vec2 on=vec2(ns(vec3(vW.xz*2.2,time*.7))-.5,ns(vec3(vW.zx*2.2+9.,time*.7))-.5);
for(int i=0;i<5;i++){vec2 c0=vec2(h3(vec3(float(i),1.,floor(time*.8+float(i)*.37))),h3(vec3(float(i),2.,floor(time*.8+float(i)*.37))))*vec2(9.,7.)-vec2(4.5,2.);float tt=fract(time*.8+float(i)*.37),dd=length(vW.xz-c0);on+=normalize(vW.xz-c0+1e-3)*sin((dd-tt*1.6)*22.)*exp(-abs(dd-tt*1.6)*7.)*(1.-tt)*.55;}
vec2 dist=on*mix(.020,.009,po)+(1.-po)*clamp(N.xz,-.3,.3)*.012;vec4 q=rM*vec4(vW,1.);vec2 ru=q.xy/q.w*.5+.5+dist;float bl0=mix(.006,.0006,po);vec3 rf=vec3(0.);float g=ign(gl_FragCoord.xy)*6.283;for(int i=0;i<10;i++){float an0=float(i)*2.39996+g,r0=sqrt((float(i)+.5)/10.)*bl0;rf+=min(texture(tR,ru+vec2(cos(an0),sin(an0)*2.2)*r0).rgb,vec3(5.));}rf/=10.;
float fr=mix(.14,.50,po)+mix(.45,.50,po)*pow(1.-nv,2.2);c=c*mix(.62,.30,po)*(1.-fr*.6)+rf*fr*1.15;}
#endif
float D=length(cameraPosition-vW);float f=smoothstep(fogP.x,fogP.y,D)*fogP.z;f=max(f,fogP.z*.22*smoothstep(2.2,-1.,vW.y)*smoothstep(12.,40.,D));c=mix(c,pow(fogC,vec3(2.2))*1.25,f);
oC=vec4(c,1);oN=vec4(N*.5+.5,id*(1.-step(.97,f)));}`;
const MT = o => o.t === 42 || o.t === 10 || o.t === 13 || o.t === 6 ? [.92,.25,.55,.12] : o.t === 41 ? [.46,.35,.05,.1] : o.t === 40 ? [.52,.75,.10,1] : o.t === 48 ? [.09,1.6,0,.1] : o.t === 43 ? [.08,1.2,0,0] : o.t === 50 ? [.95,0,.5,1] : o.boneco ? [.5,.7,.12,.5] : [.8,.35,0,0];
export const mats = []; const FX0 = [0,1,2,3,4,5].map(() => new T.Vector4());
export function M(cor, o = {}) { const c = x => { const k = new T.Color(x); return V(k.r,k.g,k.b); };
  const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, defines: { TIPO: o.t||0, ...(o.boneco ? { LISO: 1 } : {}), ...(o.balao ? { BALAO: 1 } : {}), ...(o.molhado ? { MOLHADO: 1 } : {}), ...(o.polido ? { POLIDO: 1 } : {}) }, vertexShader: VS, fragmentShader: FS, side: o.duplo ? T.DoubleSide : T.FrontSide,
    uniforms: { ...U, cor:{value:c(cor)}, cor2:{value:c(o.c2||cor)}, id:{value:o.id ?? (ids = ids%240+1)}, emi:{value:o.emi||0}, par:{value:new T.Vector4(...(o.p||[1,1,0,0]))}, par2:{value:new T.Vector4(...(o.p2||[.42,0,0,0]))}, rim:{value:o.rim ?? .6}, mt:{value:new T.Vector4(...(o.m||MT(o)))}, sway:{value:o.sway||0}, fx:{value:o.fx||FX0}, ci:{value:c(o.ci||'#5a3018')}, cb:{value:c(o.cb||'#231718')}, ...(o.tex ? { tex:{value:o.tex} } : {}) } });
  if (o.boneco) m.uniforms.id.value += 1000; mats.push(m); return m; }
const PV = `out vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pass = (fs, un, dois) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: PV, fragmentShader: 'precision highp float;in vec2 u;'+(dois ? 'layout(location=0) out vec4 o;layout(location=1) out vec4 o2;' : 'out vec4 o;')+fs, uniforms: un, depthTest: false, depthWrite: false });
let rtO1, rtO2, pAO, rtAO, pInk, pBr, pBl, pDof, pFim; const mPre = new T.ShaderMaterial({ vertexShader: `invariant gl_Position;void main(){mat4 m=modelMatrix;
#ifdef USE_INSTANCING
m=m*instanceMatrix;
#endif
vec4 w=m*vec4(position,1.);gl_Position=projectionMatrix*viewMatrix*w;}`, fragmentShader: 'void main(){gl_FragColor=vec4(1);}', colorWrite: false }); const mSom = new T.ShaderMaterial({ vertexShader: `void main(){mat4 m=modelMatrix;
#ifdef USE_INSTANCING
m=m*instanceMatrix;
#endif
gl_Position=projectionMatrix*viewMatrix*m*vec4(position,1.);}`, fragmentShader: 'void main(){gl_FragColor=vec4(1);}', side: T.DoubleSide });
export const cfg = { foco: 10, dof: .5, luzAr: .5, exp: 1, preto: 0 };
export function iniciar() {
  R = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.outputColorSpace = T.LinearSRGBColorSpace; R.setSize(RW,RH,false); R.setPixelRatio(1);
  const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
  rt = new T.WebGLRenderTarget(RW,RH,{ ...o, count: 2 }); rt.depthTexture = new T.DepthTexture(RW,RH,T.FloatType); rt.textures[1].minFilter = rt.textures[1].magFilter = T.NearestFilter;
  rtA = new T.WebGLRenderTarget(RW,RH,o); rtB = new T.WebGLRenderTarget(RW/2,RH/2,o); rtQ1 = new T.WebGLRenderTarget(RW/4,RH/4,o); rtQ2 = new T.WebGLRenderTarget(RW/4,RH/4,o);
  sm = new T.WebGLRenderTarget(3072,3072); sm.depthTexture = new T.DepthTexture(3072,3072,T.UnsignedIntType); U.sMap.value = sm.depthTexture;
  fsScene = new T.Scene(); fsCam = new T.OrthographicCamera(-1,1,1,-1,0,1); fsQuad = new T.Mesh(new T.PlaneGeometry(2,2)); fsQuad.frustumCulled = false; fsScene.add(fsQuad);
  const Z = `float lz(vec2 p){float d=texture(tD,p).r*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-d*(nf.y-nf.x));}`;
  rtAO = new T.WebGLRenderTarget(RW/2,RH/2,{ ...o, type: T.HalfFloatType, count: 2, depthBuffer: false }); rtO1 = new T.WebGLRenderTarget(RW/16,RH/16,o); rtO2 = new T.WebGLRenderTarget(RW/16,RH/16,o);
  pAO = pass(NO+JAN+`uniform float time;uniform sampler2D tC,tN,tD;uniform vec2 nf;uniform mat4 iPV,PV;uniform vec3 cp;${Z}
  vec3 wp(vec2 p){vec4 a=iPV*vec4(p*2.-1.,texture(tD,p).r*2.-1.,1.);return a.xyz/a.w;}float ign(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
  void main(){vec4 n=texture(tN,u);float z=lz(u);vec3 P0=wp(u),rd=P0-cp;float vo=0.,Lr=min(length(rd),40.);if(wC.b>0.){rd=normalize(rd);float j=ign(gl_FragCoord.xy+7.);for(int i=0;i<22;i++){vec3 p=cp+rd*Lr*(float(i)+j)/22.;if(p.z<wZ)break;vo+=jan(p)*(.55+.9*ns(p*.9+vec3(time*.10,-time*.05,0.)));}vo*=Lr/22.;}o2=vec4(0.,0.,0.,vo);
  if(n.a==0.&&z>90.||z>70.){o=vec4(1);return;}vec3 gi=vec3(0.);vec3 P=wp(u),N=normalize(n.xyz*2.-1.);float R=mix(.34,1.1,smoothstep(7.,26.,z)),g=ign(gl_FragCoord.xy)*6.283,s=0.;vec3 T0=normalize(cross(N,abs(N.y)<.9?vec3(0,1,0):vec3(1,0,0))),B=cross(N,T0);P+=N*.012*z*.2;for(int i=0;i<12;i++){float a=float(i)*2.39996+g,t=(float(i)+.5)/12.,c=sqrt(1.-t*.92);vec3 d=(T0*cos(a)+B*sin(a))*sqrt(1.-c*c)+N*c;float l=R*mix(.15,1.,fract(float(i)*.618+g*.159));vec4 q=PV*vec4(P+d*l,1.);vec2 v=q.xy/q.w*.5+.5;float zq=q.w,zs=lz(v);float df=zq-zs;float oc=step(.012*z*.16,df)*smoothstep(R*2.2,R*.6,df);s+=oc;gi+=min(texture(tC,v).rgb,vec3(4.))*step(-R*1.6,df)*smoothstep(R*2.2,R*.4,df);}o2.rgb=gi/12.;o=vec4(vec3(1.-s/12.),z);}`,{ tC:{value:rt.textures[0]}, tN:{value:rt.textures[1]}, tD:{value:rt.depthTexture}, nf:{value:new T.Vector2()}, iPV:{value:new T.Matrix4()}, PV:{value:new T.Matrix4()}, cp:{value:cam.position}, time:U.time, kPos:U.kPos, wR:U.wR, wZ:U.wZ, wD:U.wD, wC:U.wC }, true);
  pInk = pass(`uniform sampler2D tC,tN,tD,tO,tG;uniform vec2 nf;uniform mat4 iPV;uniform vec3 cp,pl[4],wC;uniform vec4 pc[4];uniform float ar;${Z}
  void main(){vec3 c=texture(tC,u).rgb;float z=lz(u);vec4 n=texture(tN,u);vec2 px=2./vec2(${RW}.,${RH}.);float s=0.,w=1e-4;vec4 gi=vec4(0.);for(int i=0;i<16;i++){vec2 uo=u+(vec2(i%4,i/4)-1.5)*px;vec4 q=texture(tO,uo);float k=step(abs(q.a-z),.06*z)+1e-3;s+=q.r*k;w+=k;gi+=texture(tG,uo)*vec4(k,k,k,1.);}gi.rgb/=w;gi.a/=16.;float ao=s/w;if(n.a==0.&&z>90.)ao=1.;ao=clamp(ao*1.12,0.,1.);ao*=ao;c*=mix(vec3(.30,.16,.20),vec3(1.),pow(vec3(ao),vec3(.8,1.,.95)));if(n.a>0.){float mc=max(c.r,max(c.g,c.b));c+=gi.rgb*(c/(mc+.12))*.55;}
  vec4 a=iPV*vec4(u*2.-1.,1.,1.);vec3 rd=normalize(a.xyz/a.w-cp);float D=min(z*1.05,60.);for(int i=0;i<4;i++){if(pc[i].w<=1.)continue;vec3 q=cp-pl[i];float b=dot(rd,q),h=sqrt(max(dot(q,q)-b*b,.0004));c+=pc[i].rgb*ar*.04*(atan((D+b)/h)-atan(b/h))/max(h,.25);}
  c+=wC*gi.a*ar*.16;o=vec4(min(c,vec3(24.)),z);}`, { wC:U.wC, tG:{value:rtAO.textures[1]}, tC:{value:rt.textures[0]}, tN:{value:rt.textures[1]}, tD:{value:rt.depthTexture}, tO:{value:rtAO.textures[0]}, nf:{value:new T.Vector2()}, iPV:{value:new T.Matrix4()}, cp:{value:cam.position}, pl:U.pl, pc:U.pc, ar:{value:.5} });
  pBr = pass(`uniform sampler2D t;void main(){vec3 c=texture(t,u).rgb;float l=max(c.r,max(c.g,c.b));o=vec4(c*smoothstep(.95,2.6,l)*min(1.,6./l),1);}`, { t:{value:rtA.texture} });
  pBl = pass(`uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0);float s=0.;for(int i=-9;i<=9;i++){float w=exp(-float(i*i)/32.);c+=texture(t,u+d*float(i)).rgb*w;s+=w;}o=vec4(c/s,1);}`, { t:{value:null}, d:{value:new T.Vector2()} });
  const C = `uniform float fo,df;float coc(float z){return clamp(abs(1./fo-1./z)*fo*df*2.-.12,0.,1.);}`;
  pDof = pass(`uniform sampler2D t;${C}void main(){vec4 m=texture(t,u);vec3 c=m.rgb;float s=1.;float k=coc(m.a);float pk=k;for(int i=0;i<12;i++){float a=float(i)*2.09;pk=max(pk,coc(texture(t,u+vec2(cos(a),sin(a))*(i<6?30.:14.)/vec2(${RW}.,${RH}.)).a));}if(pk<=.02){o=vec4(c,1);return;}for(int i=1;i<44;i++){float a=float(i)*2.39996,r=sqrt(float(i)/44.)*30.;vec4 q=texture(t,u+vec2(cos(a),sin(a))*r/vec2(${RW}.,${RH}.));float w=coc(q.a);w=(q.a<m.a-.3)?w:min(w,k);w=smoothstep(r/30.-.25,r/30.+.05,w)*(1.+.6*min(max(q.r,q.g),4.));c+=q.rgb*w;s+=w;}o=vec4(c/s,1);}`, { t:{value:rtA.texture}, fo:{value:10}, df:{value:.5} });
  pFim = pass(`uniform sampler2D tA,tB,tQ,tP,tO;uniform float tm,ex,pr,sl,lin,imp;uniform vec2 mv,lc;${C}${NO}
  uniform vec4 ge;void main(){vec2 gv=(u-ge.xy)*vec2(1.7778,1.);float gd=length(gv),ga=ge.w*exp(-pow((gd-ge.z)/.045,2.)),gk=ge.w*smoothstep(.03,-.03,gd-ge.z);vec2 u0=u-normalize(gv+1e-5)*ga*.022;vec4 s=texture(tA,u0);float k=coc(s.a);vec3 c=mix(s.rgb,texture(tB,u0).rgb,smoothstep(.02,.3,k));if(abs(mv.x)+abs(mv.y)>0.){float zz=fo*1.22;if(s.a>zz){vec3 q0=c;float w=1.;for(int i=-9;i<=9;i++){vec4 t=texture(tA,u+mv*float(i)/9.);float k0=step(zz,t.a);q0+=t.rgb*k0;w+=k0;}c=q0/w;}}
  c+=texture(tQ,u).rgb*.24+texture(tO,u).rgb*vec3(.20,.17,.22);c+=sl*vec3(1.,.50,.24)*(.26*pow(max(0.,1.-length((u-vec2(1.02,1.02))*vec2(.62,.9))),2.2)+.03*u.y);c*=ex;
  {float l0=dot(c,vec3(.21,.72,.07));vec3 x=c*.82;vec3 f=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);float x1=l0*.82,f1=(x1*(2.51*x1+.03))/(x1*(2.43*x1+.59)+.14);vec3 hq=c*(f1/max(l0,1e-4));c=mix(clamp(hq,0.,1.),f,.62);}c=pow(clamp(c,0.,1.),vec3(1./2.2));
  float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.10);c=mix(c,c*c*(3.-2.*c),.22);c=mix(c,c*vec3(.90,.98,1.12)+vec3(.0,.004,.022),1.-smoothstep(.0,.42,l));c=mix(c,c*vec3(1.03,1.,.95),smoothstep(.45,.95,l));
  if(ge.w>0.){float l2=dot(c,vec3(.3,.59,.11));c=mix(c,vec3(l2)*vec3(.80,.96,1.14)+vec3(.0,.012,.03),.42*gk);c+=ga*vec3(.35,.75,.95)*.55;}vec2 q=u-.5;c*=1.-dot(q,q)*.55;
  if(lin>0.){vec2 z=(u-lc)*vec2(1.7778,1.);float an=atan(z.y,z.x),rr=length(z),c0=floor(an*38.),h=h3(vec3(c0,floor(tm*12.),1.)),wd=abs(fract(an*38.)-.5);float k9=step(.52,h)*smoothstep(.30+.22*h,.62,rr)*smoothstep(.02,-.02,wd-.44*smoothstep(.25+.2*h,.8,rr));c=mix(c,vec3(1.),k9*lin);}
  if(imp>0.){float y9=dot(c,vec3(.3,.59,.11));vec3 k8=mix(vec3(.06,.03,.16),vec3(1.,.97,.90),smoothstep(.36,.42,y9));c=mix(c,imp>1.5?1.-k8:k8,min(imp,1.));}
  float g=ns(vec3(u*vec2(${RW}.,${RH}.)*.32,floor(tm*12.)*3.));c*=.988+.024*g;
  c=clamp(c*(1.-pr),0.,1.);o=vec4(c,dot(c,vec3(.3,.59,.11)));}`, { tA:{value:rtA.texture}, tB:{value:rtB.texture}, tQ:{value:rtQ1.texture}, tO:{value:rtO1.texture}, tP:{value:null}, fo:{value:10}, df:{value:.5}, tm:U.time, ex:{value:1}, pr:{value:0}, sl:{value:0}, lin:{value:0}, imp:{value:0}, mv:{value:new T.Vector2()}, lc:{value:new T.Vector2(.5,.5)}, ge:{value:new T.Vector4(.5,.5,0,0)} });
}
let pMov, rtR, camR, espelha; let pFx, rtF, smF; const dinam = []; export const movel = o => { dinam.push(o); return o; }; let chave = '', fora = null, nFora = 0;
function extras() { rtF = new T.WebGLRenderTarget(RW,RH,{ minFilter: T.LinearFilter, magFilter: T.LinearFilter }); const rp = new T.WebGLRenderTarget(RW/2,RH/2,{ minFilter: T.LinearFilter, magFilter: T.LinearFilter }); roda(pass(NO+'void main(){o=vec4(fb(vec3(u*vec2(26.,15.),1.)));}',{}),rp); pFim.uniforms.tP.value = rp.texture;
  smF = new T.WebGLRenderTarget(3072,3072); smF.depthTexture = new T.DepthTexture(3072,3072,T.UnsignedIntType);
  pFx = pass(`uniform sampler2D t;void main(){vec2 p=1./vec2(${RW}.,${RH}.);vec4 m=texture(t,u);float a=texture(t,u+vec2(-1,-1)*p).a,b=texture(t,u+vec2(1,-1)*p).a,c=texture(t,u+vec2(-1,1)*p).a,d=texture(t,u+vec2(1,1)*p).a;float lo=min(m.a,min(min(a,b),min(c,d))),hi=max(m.a,max(max(a,b),max(c,d)));if(hi-lo<max(.03,hi*.08)){o=vec4(m.rgb,1);return;}
  vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float r=max((a+b+c+d)*.03,.0078);g=clamp(g/(min(abs(g.x),abs(g.y))+r),-8.,8.)*p;vec3 A=.5*(texture(t,u-g/6.).rgb+texture(t,u+g/6.).rgb),B=A*.5+.25*(texture(t,u-g*.5).rgb+texture(t,u+g*.5).rgb);float l=dot(B,vec3(.3,.59,.11));o=vec4(l<lo||l>hi?A:B,1);}`,{ t:{value:rtF.texture} }); }
const roda = (m, alvo) => { fsQuad.material = m; R.setRenderTarget(alvo); R.render(fsScene,fsCam); };
export function luz(o) { const c = (k,x,s=1) => { const q = new T.Color(x); U[k].value.set(q.r*s,q.g*s,q.b*s); };
  if (o.amb) { c('amb0',o.amb[0],o.amb[2]); c('amb1',o.amb[1],o.amb[2]); } if (o.key) { c('kCor',o.key[0],o.key[1]); U.kDir.value.set(...o.key[2]).normalize(); } if (o.fog) { c('fogC',o.fog[0]); U.fogP.value.set(...o.fog.slice(1)); }
  if (o.centro) { const s = o.raio||14; lc.left = lc.bottom = -s; lc.right = lc.top = s; U.sTam.value = 2*s; lc.position.set(...o.centro).addScaledVector(U.kDir.value,45); lc.lookAt(...o.centro); lc.updateProjectionMatrix(); lc.updateMatrixWorld(); }
  U.kPos.value.set(...(o.cai||[0,0,0,0])); if (o.janela) { const j = o.janela; U.wR.value.set(...j.r); U.wZ.value = j.z; U.wD.value.set(...j.d).normalize(); const q = new T.Color(j.c); U.wC.value.set(q.r*j.f,q.g*j.f,q.b*j.f); } else U.wC.value.set(0,0,0);
  (o.pts||[]).concat([0,0,0,0]).slice(0,4).forEach((p,i) => { if (!p) { U.pl.value[i].set(0,-999,0); U.pc.value[i].set(0,0,0,1); return; } const q = new T.Color(p[1]); U.pl.value[i].set(...p[0]); U.pc.value[i].set(q.r*p[2],q.g*p[2],q.b*p[2],p[3]); }); }
const lc2 = new T.OrthographicCamera(-1,1,1,-1,.1,400); let sm2, pede = null; lc2.layers.enable(1); export function sombraFixa(grupo, centro, raio) { pede = grupo ? [grupo,centro,raio] : null; if (!grupo) U.sTam2.value = 0; }
export function ponto(i, p, c, f, raio) { const q = new T.Color(c); U.pl.value[i].copy(p); U.pc.value[i].set(q.r*f,q.g*f,q.b*f,raio); }
export function olhar(p, a, l = 30, roll = 0) { cam.position.set(...p); cam.fov = l; cam.up.set(Math.sin(roll),Math.cos(roll),0); cam.lookAt(...a); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
export function assaLua() { const x = new T.WebGLRenderTarget(4096,2048,{ type: T.HalfFloatType, minFilter: T.LinearMipmapLinearFilter, magFilter: T.LinearFilter, generateMipmaps: true, depthBuffer: false, anisotropy: 4 }); x.texture.wrapS = T.RepeatWrapping;
  roda(pass(`${NO}void main(){float a=(u.x-.5)*6.28318,b=(u.y-.5)*3.14159;vec3 p=vec3(cos(b)*cos(a),sin(b),cos(b)*sin(a));float al0=.80+.25*fb(p*5.)-.42*smoothstep(.46,.62,fb(p*1.7+4.));float hh=0.;float es=3.2,am=1.;for(int o=0;o<3;o++){vec3 q=p*es+float(o)*7.3,c0=floor(q);for(int i=0;i<27;i++){vec3 g=c0+vec3(i%3-1,(i/3)%3-1,i/9-1);float r0=h3(g+1.7);if(r0<.45)continue;vec3 ce=g+vec3(h3(g),h3(g+5.),h3(g+9.));float R=.16+.34*fract(r0*7.);float d=length(q-ce)/R;if(d<1.6){hh+=am*R*(smoothstep(.55,1.,d)*(1.-smoothstep(1.,1.5,d))*1.1-(1.-smoothstep(.3,.95,d))*.8);al0+=am*.10*smoothstep(1.5,1.,d)*step(1.,d);}}es*=2.3;am*=.55;}o=vec4(al0,hh+.10*fb(p*22.)/1.,0.,1.);}`,{}),x); U.tLua.value = x.texture; }
let semImg; export function desenhar(cena, t, semSombra) { if (globalThis.SEM_IMG) { globalThis.VIGIA?.(cena); return semImg ??= Object.assign(document.createElement('canvas'),{ width: 1, height: 1 }); } U.time.value = t; cena.updateMatrixWorld();
  U.sMat.value.multiplyMatrices(lc.projectionMatrix,lc.matrixWorldInverse); if (!smF) extras(); const k = lc.projectionMatrix.elements.join()+lc.matrixWorldInverse.elements.join()+cena.children.map(o => dinam.includes(o) ? '' : +o.visible).join('');
  const some = l => l.forEach(o => { o.userData.v ??= []; o.userData.v.push(o.visible); o.visible = false; }), volta = l => l.forEach(o => { o.visible = o.userData.v.pop(); }); some(semSombra); cena.overrideMaterial = mSom;
  if (pede) { const [gr,ce,ra] = pede; pede = null; sm2 ??= (() => { const x = new T.WebGLRenderTarget(3072,3072); x.depthTexture = new T.DepthTexture(3072,3072,T.UnsignedIntType); return x; })(); lc2.left = lc2.bottom = -ra; lc2.right = lc2.top = ra; lc2.near = 0; lc2.far = 90; lc2.position.set(...ce).addScaledVector(U.kDir.value,45); lc2.lookAt(...ce); lc2.updateProjectionMatrix(); lc2.updateMatrixWorld(); const outros = cena.children.filter(o => o !== gr), dn = gr.children.filter(o => dinam.includes(o)), vg = gr.visible; gr.visible = true; some(outros); some(dn); R.setRenderTarget(sm2); R.clear(); R.render(cena,lc2); volta(dn); volta(outros); gr.visible = vg; U.sMap2.value = sm2.depthTexture; U.sMat2.value.multiplyMatrices(lc2.projectionMatrix,lc2.matrixWorldInverse); U.sTam2.value = 2*ra; }
  if (k !== chave) { chave = k; some(dinam); R.setRenderTarget(smF); R.clear(); R.render(cena,lc); volta(dinam); }
  // reflexo: a mesma cena vista por uma camera espelhada embaixo da agua
  if (cfg.espelho) { rtR ??= new T.WebGLRenderTarget(RW,RH,{ type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter }); if (!camR) { camR = new T.PerspectiveCamera(); camR.layers.enable(1); } espelha = () => { const p = cam.position, d = V(0,0,-1).applyQuaternion(cam.quaternion); camR.position.set(p.x,-p.y,p.z); camR.up.set(-cam.up.x,cam.up.y,cam.up.z); camR.lookAt(p.x+d.x,-(p.y+d.y),p.z+d.z); camR.fov = cam.fov; camR.aspect = RW/RH; camR.near = .1; camR.far = 400; camR.updateProjectionMatrix(); camR.updateMatrixWorld(); some(cfg.espelho); U.tR.value = null; let y1 = -1; for (const x of [-1,-.5,0,.5,1]) for (let y = 1; y >= -1; y -= .02) { const q = V(x,y,.5).unproject(cam).sub(p); if (q.y < 0) { const k = -p.y/q.y, z = p.z+q.z*k; if (z > (cfg.chaoZ ?? -4.9) && k > 0) { y1 = Math.max(y1,y); break; } } }
    const alt = Math.min(RH,Math.ceil((y1*.5+.5)*RH)+50); if (y1 > -1) { rtR.scissorTest = true; rtR.scissor.set(0,RH-alt,RW,alt); R.setRenderTarget(rtR); R.clear(); fora.forEach(o => o.layers.set(1)); camR.layers.set(0); cena.overrideMaterial = mPre; R.render(cena,camR); cena.overrideMaterial = null; camR.layers.enable(1); R.autoClear = false; R.render(cena,camR); R.autoClear = true; } volta(cfg.espelho); U.tR.value = rtR.texture; U.rM.value.multiplyMatrices(camR.projectionMatrix,camR.matrixWorldInverse); }; }
  const g = R.getContext(), F = x => R.properties.get(x).__webglFramebuffer; R.setRenderTarget(sm); R.clear(); g.bindFramebuffer(g.READ_FRAMEBUFFER,F(smF)); g.bindFramebuffer(g.DRAW_FRAMEBUFFER,F(sm)); g.blitFramebuffer(0,0,3072,3072,0,0,3072,3072,g.DEPTH_BUFFER_BIT,g.NEAREST); R.state.reset(); R.setRenderTarget(sm);
  const fixos = cena.children.flatMap(o => dinam.includes(o) ? [] : o.children.some(c => dinam.includes(c)) ? o.children.filter(c => !dinam.includes(c)) : [o]); some(fixos); R.autoClear = false; R.render(cena,lc); R.autoClear = true; volta(fixos); volta(semSombra); cena.overrideMaterial = null;
  if (!fora || nFora !== cena.children.length) { nFora = cena.children.length; fora = []; cena.traverse(o => { if (o.isMesh && ([8,9,20,21].includes(o.material.defines.TIPO) || o.material.uniforms.sway.value || o.material.side !== T.FrontSide)) fora.push(o); }); }
  if (cfg.espelho) espelha();
  // 1o so a profundidade (menos olho, boca, folha que balanca e ceu), depois a cor so do que aparece
  fora.forEach(o => o.layers.set(1)); cam.layers.set(0); cena.overrideMaterial = mPre; R.setRenderTarget(rt); R.clear(); R.render(cena,cam); cena.overrideMaterial = null; cam.layers.enable(1); R.autoClear = false; R.render(cena,cam); R.autoClear = true;
  const u = pInk.uniforms; u.nf.value.set(cam.near,cam.far); u.iPV.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).invert(); u.ar.value = cfg.luzAr; { const v = pAO.uniforms; v.nf.value.copy(u.nf.value); v.iPV.value.copy(u.iPV.value); v.PV.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse); roda(pAO,rtAO); } roda(pInk,rtA);
  roda(pBr,rtQ1); pBl.uniforms.t.value = rtQ1.texture; pBl.uniforms.d.value.set(1.6/(RW/4),0); roda(pBl,rtQ2); pBl.uniforms.t.value = rtQ2.texture; pBl.uniforms.d.value.set(0,1.6/(RH/4)); roda(pBl,rtQ1); pBl.uniforms.t.value = rtQ1.texture; pBl.uniforms.d.value.set(1.5/(RW/16),0); roda(pBl,rtO2); pBl.uniforms.t.value = rtO2.texture; pBl.uniforms.d.value.set(0,1.5/(RH/16)); roda(pBl,rtO1);
  for (const m of [pDof,pFim]) { m.uniforms.fo.value = cfg.foco; m.uniforms.df.value = cfg.dof; } roda(pDof,rtB); pFim.uniforms.ex.value = cfg.exp; pFim.uniforms.pr.value = cfg.preto; { const f = pFim.uniforms; f.sl.value = cfg.sol||0; f.lin.value = cfg.linhas||0; f.imp.value = cfg.impacto||0; f.mv.value.set(...(cfg.corre||[0,0])); f.lc.value.set(...(cfg.centroL||[.5,.55])); f.ge.value.set(...(cfg.gelo||[.5,.5,0,0])); } roda(pFim,rtF); if (cfg.pvAnt) { pMov ??= pass(`uniform sampler2D t,d;uniform mat4 iPV,PA;uniform float k;void main(){float z=texture(d,u).r;vec4 w=iPV*vec4(vec3(u,z)*2.-1.,1.);vec4 q=PA*vec4(w.xyz/w.w,1.);vec2 v=(u-(q.xy/q.w*.5+.5))*k*(abs(w.y/w.w)<.06?.3:1.);float l=length(v*vec2(${RW}.,${RH}.));if(l<1.2){o=texture(t,u);return;}v*=min(1.,60./l);vec4 s=vec4(0.);for(int i=0;i<12;i++)s+=texture(t,u+v*((float(i)+.5)/12.-.5));o=s/12.;}`,{ t:{value:rtF.texture}, d:{value:rt.depthTexture}, iPV:{value:null}, PA:{value:null}, k:{value:.4} }); pMov.uniforms.iPV.value = u.iPV.value; pMov.uniforms.PA.value = cfg.pvAnt; roda(pMov,rtB); pFx.uniforms.t.value = rtB.texture; } else pFx.uniforms.t.value = rtF.texture; roda(pFx,null);
  return R.domElement; }
// ---- formas
export { T, V };
const NR = 26, NS = 18;
export function tuboM(mat, rad) { const g = new T.BufferGeometry(), n = (NR+1)*(NS+1), ix = []; g.setAttribute('position',new T.BufferAttribute(new Float32Array(n*3),3)); g.setAttribute('normal',new T.BufferAttribute(new Float32Array(n*3),3)); const uv = new Float32Array(n*2);
  for (let i = 0; i <= NR; i++) for (let j = 0; j <= NS; j++) { const k = i*(NS+1)+j; uv[k*2] = j/NS; uv[k*2+1] = i/NR; if (i < NR && j < NS) ix.push(k,k+1,k+NS+1,k+1,k+NS+2,k+NS+1); }
  g.setAttribute('uv',new T.BufferAttribute(uv,2)); g.setIndex(ix); const m = new T.Mesh(g,mat); m.frustumCulled = false; m.userData.rad = rad; return m; }
const a1 = V(), b1 = V(), t1 = V(), n1 = V(), p1 = V();
export function tubo(m, A, B, C, ax = [1,0,0], esc = 1, chato = 1) { // curva de A ate C passando perto de B
  const P = m.geometry.attributes.position, Q = m.geometry.attributes.normal, r = m.userData.rad; const cx = [0,1,2].map(i => 2*B[i]-.5*A[i]-.5*C[i]); let ant = 0;
  for (let i = 0; i <= NR; i++) { const t = .5-.5*Math.cos(Math.PI*i/NR), s = 1-t; p1.set(...[0,1,2].map(k => s*s*A[k]+2*s*t*cx[k]+t*t*C[k])); t1.set(...[0,1,2].map(k => 2*s*(cx[k]-A[k])+2*t*(C[k]-cx[k]))); const L = t1.length()||1; t1.divideScalar(L);
    a1.set(...ax); a1.addScaledVector(t1,-a1.dot(t1)).normalize(); b1.crossVectors(t1,a1); const ra = r(t)*esc, dr = (r(Math.min(1,t+.01))-r(Math.max(0,t-.01)))*esc/(.02*L);
    for (let j = 0; j <= NS; j++) { const w = j/NS*Math.PI*2, k = i*(NS+1)+j, c = Math.cos(w), d = Math.sin(w); n1.copy(a1).multiplyScalar(c).addScaledVector(b1,d*chato); P.setXYZ(k,p1.x+n1.x*ra,p1.y+n1.y*ra,p1.z+n1.z*ra); n1.copy(a1).multiplyScalar(c).addScaledVector(b1,d/chato).addScaledVector(t1,-Math.max(-6,Math.min(6,dr))).normalize(); Q.setXYZ(k,n1.x,n1.y,n1.z); } }
  P.needsUpdate = Q.needsUpdate = true; }
// braco ou perna: dois ossos retos com a junta arredondada (nao vira macarrao)
export function membro(m, A, E, C, cotov = .15) { const P = m.geometry.attributes.position, Q = m.geometry.attributes.normal, r = m.userData.rad; const a = V(...A), e = V(...E), c = V(...C), u = e.clone().sub(a), w = c.clone().sub(e), lu = u.length()||1e-4, lw = w.length()||1e-4; u.divideScalar(lu); w.divideScalar(lw); const d = Math.min(cotov,lu*.45,lw*.45), n = new T.Vector3().crossVectors(u,w); if (n.length() < .02) { n.set(0,0,1); if (Math.abs(u.z) > .8) n.set(1,0,0); } const p0 = e.clone().addScaledVector(u,-d), p2 = e.clone().addScaledVector(w,d), arco = p2.clone().sub(p0).length()*.5+d, tot = lu-d+arco+lw-d;
  for (let i = 0; i <= NR; i++) { const t = .5-.5*Math.cos(Math.PI*i/NR), s = t*tot; if (s < lu-d) { p1.copy(a).addScaledVector(u,s); t1.copy(u); } else if (s < lu-d+arco) { const k = (s-lu+d)/arco, q = 1-k; p1.copy(p0).multiplyScalar(q*q).addScaledVector(e,2*q*k).addScaledVector(p2,k*k); t1.copy(u).multiplyScalar(q).addScaledVector(w,k).normalize(); } else { p1.copy(c).addScaledVector(w,s-tot); t1.copy(w); }
    a1.copy(n).addScaledVector(t1,-n.dot(t1)).normalize(); b1.crossVectors(t1,a1); const ra = r(t), dr = (r(Math.min(1,t+.01))-r(Math.max(0,t-.01)))/(.02*tot);
    for (let j = 0; j <= NS; j++) { const g = j/NS*Math.PI*2, k = i*(NS+1)+j, co = Math.cos(g), si = Math.sin(g); n1.copy(a1).multiplyScalar(co).addScaledVector(b1,si); P.setXYZ(k,p1.x+n1.x*ra,p1.y+n1.y*ra,p1.z+n1.z*ra); n1.addScaledVector(t1,-Math.max(-6,Math.min(6,dr))).normalize(); Q.setXYZ(k,n1.x,n1.y,n1.z); } }
  P.needsUpdate = Q.needsUpdate = true; }
export const redondo = (f, k = 10) => t => f(t)*Math.pow(Math.max(0,1-Math.pow(Math.abs(t*2-1),k)),.5);
export const mix = (a,b,t) => a+(b-a)*t, cl = (x,a=0,b=1) => Math.max(a,Math.min(b,x)), sv = t => { t = cl(t); return t*t*(3-2*t); };
export const mola = t => t <= 0 ? 0 : 1-Math.exp(-7*t)*Math.cos(13*t); // chega passando do ponto
export function K(s, ...k) { // K(s, t0,v0, t1,v1, ...) suave
  const m = (a,b,t) => Array.isArray(a) ? a.map((x,i) => x+(b[i]-x)*t) : a+(b-a)*t; if (s <= k[0]) return k[1]; for (let i = 0; i+3 < k.length; i += 2) if (s < k[i+2]) return m(k[i+1],k[i+3],sv((s-k[i])/(k[i+2]-k[i]))); return k[k.length-1]; }
export const rnd = s => () => (s = (s*16807)%2147483647)/2147483647;
