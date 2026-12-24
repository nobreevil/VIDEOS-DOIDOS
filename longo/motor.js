// Motor do video longo: desenho com tinta sobre 3D (cel shading, contorno, luz no ar, foco, bloom)
import * as T from 'three';
T.ColorManagement.enabled = false;
export const W = 1920, H = 1080, FPS = 24;
const V = (x,y,z) => new T.Vector3(x,y,z);
let R, rt, rtA, rtB, rtQ1, rtQ2, sm, fsScene, fsCam, fsQuad, ids = 1;
export const cam = new T.PerspectiveCamera(30,W/H,.1,400);
const lc = new T.OrthographicCamera(-14,14,14,-14,.1,90); lc.layers.enable(1);
const U = { time:{value:0}, amb0:{value:V(.2,.26,.5)}, amb1:{value:V(.16,.13,.3)}, kDir:{value:V(0,1,0)}, kCor:{value:V(.5,.65,1)}, sMap:{value:null}, sMat:{value:new T.Matrix4()},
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
const FS = `precision highp float;layout(location=0) out vec4 oC;layout(location=1) out vec4 oN;in vec3 vW,vN,vL,vI;in vec2 vU;
uniform vec3 cor,cor2,amb0,amb1,kDir,kCor,fogC,fogP,pl[4];uniform vec4 pc[4],par,par2;uniform float id,emi,time,rim;uniform sampler2D sMap;uniform mat4 sMat;
${NO}
#if TIPO==30
uniform sampler2D tex;
#endif
float sombra(vec3 p,vec3 n){vec4 q=sMat*vec4(p+n*.05,1.);vec3 c=q.xyz*.5+.5;if(c.x<0.||c.x>1.||c.y<0.||c.y>1.||c.z>1.)return 1.;float s=0.;for(int i=0;i<9;i++){vec2 o=vec2(i%3,i/3)*1.3-1.3;s+=step(c.z-.0016,texture(sMap,c.xy+o/3072.).r);}return smoothstep(.15,.85,s/9.);}
void main(){vec3 N=normalize(vN),V=normalize(cameraPosition-vW);if(!gl_FrontFacing)N=-N;vec3 a=cor*vI;float ln=0.,e=emi;
vec3 an=abs(N);vec2 uv=an.y>.7?vW.xz:(an.x>.6?vW.zy:vW.xy);
#if TIPO==1
{float k=vL.x*par.x+.5;float c=floor(k);a*=.86+.28*h3(vec3(c,1.,2.));float g=fb(vec3(vL.x*9.,vL.y*1.1+c*7.,vL.z*4.));a=mix(a,cor2,smoothstep(.5,.62,g)*.45);ln=1.-smoothstep(.0,.05,min(fract(k),1.-fract(k)));}
#endif
#if TIPO==2
{vec2 q=uv*par.xy;q.x+=.5*mod(floor(q.y),2.)+.12*ns(vec3(q*1.7,0.));vec2 c=floor(q),f=abs(fract(q)-.5);float r=h3(vec3(c,3.));a*=.8+.4*r;a=mix(a,cor2,step(.8,r)*.35);ln=1.-smoothstep(.012,.032,min((.5-f.x)/par.x,(.5-f.y)/par.y));}
#endif
#if TIPO==3
{float g=fb(vec3(uv*1.3,1.));a=mix(a,cor2,smoothstep(.45,.6,g)*.5);float g2=fb(vec3(uv.x*.6,uv.y*5.,4.));a*=.94+.12*smoothstep(.45,.55,g2);}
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
#if TIPO==20
{vec3 d=normalize(vL);float h=clamp(d.y*1.5+.1,0.,1.);a=mix(cor2,cor,pow(h,.55));vec3 c=floor(d*150.);float s=h3(c);float st=step(.9975,s)*smoothstep(.65,.0,length(fract(d*150.)-.5));a+=st*(.6+.4*sin(time*3.+s*900.))*smoothstep(.02,.3,d.y);float cl=fb(vec3(d.x*4.+time*.012,d.y*13.,d.z*4.));a=mix(a,mix(cor2,vec3(.62,.72,1.),.45),smoothstep(.53,.6,cl)*.5*smoothstep(.55,.1,d.y));oC=vec4(a,1);oN=vec4(.5,.5,.5,0);return;}
#endif
#if TIPO==30
a=texture(tex,vU).rgb;
#endif
#if TIPO==21
{vec2 p=vL.xy;float g=fb(vec3(p*par.x,2.));a=mix(cor,cor2,smoothstep(.47,.53,g)*.55);oC=vec4(a*(1.+emi),1);oN=vec4(.5,.5,1,.0);return;}
#endif
float b=(fb(vW*3.2+vec3(0,floor(time*0.),0))-.5);
float nk=dot(N,kDir),sh=sombra(vW,N);float k1=smoothstep(-.02,.07,nk+b*.22)*sh,k2=smoothstep(.5,.6,nk+b*.4)*sh;
vec3 L=mix(amb1,amb0,N.y*.5+.5)+kCor*(k1*.7+k2*.3);
for(int i=0;i<4;i++){vec3 d=pl[i]-vW;float r=length(d);if(r>=pc[i].w)continue;d/=r;float at=pow(clamp(1.-r/pc[i].w,0.,1.),1.4);at=mix(at,(floor(at*5.+b*1.1+.5))/5.,.55);L+=pc[i].rgb*max(at,0.)*(smoothstep(-.05,.1,dot(N,d)+b*.25)*.75+.25*smoothstep(.5,.6,dot(N,d)));}
float fr=pow(1.-max(dot(N,V),0.),3.);L+=kCor*fr*rim*smoothstep(-.35,.4,nk)*1.4;
vec3 c=a*L*(1.-.62*ln);c=mix(c,a,clamp(e,0.,1.))+a*max(e-1.,0.);
float D=length(cameraPosition-vW);float f=smoothstep(fogP.x,fogP.y,D)*fogP.z;f=max(f,fogP.z*.55*smoothstep(2.2,-1.,vW.y)*smoothstep(12.,40.,D));c=mix(c,fogC,f);
oC=vec4(c,1);oN=vec4(N*.5+.5,id*(1.-step(.97,f)));}`;
export const mats = [];
export function M(cor, o = {}) { const c = x => { const k = new T.Color(x); return V(k.r,k.g,k.b); };
  const m = new T.ShaderMaterial({ glslVersion: T.GLSL3, defines: { TIPO: o.t||0 }, vertexShader: VS, fragmentShader: FS, side: o.duplo ? T.DoubleSide : T.FrontSide,
    uniforms: { ...U, cor:{value:c(cor)}, cor2:{value:c(o.c2||cor)}, id:{value:o.id ?? (ids = ids%240+1)}, emi:{value:o.emi||0}, par:{value:new T.Vector4(...(o.p||[1,1,0,0]))}, par2:{value:new T.Vector4(...(o.p2||[.42,0,0,0]))}, rim:{value:o.rim ?? .6}, sway:{value:o.sway||0}, ...(o.tex ? { tex:{value:o.tex} } : {}) } });
  if (o.boneco) m.uniforms.id.value += 1000; mats.push(m); return m; }
const PV = `out vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const pass = (fs, un) => new T.ShaderMaterial({ glslVersion: T.GLSL3, vertexShader: PV, fragmentShader: 'precision highp float;in vec2 u;out vec4 o;'+fs, uniforms: un, depthTest: false, depthWrite: false });
let pInk, pBr, pBl, pDof, pFim; const mPre = new T.ShaderMaterial({ vertexShader: `invariant gl_Position;void main(){mat4 m=modelMatrix;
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
  R = new T.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true }); R.outputColorSpace = T.LinearSRGBColorSpace; R.setSize(W,H,false); R.setPixelRatio(1);
  const o = { type: T.HalfFloatType, minFilter: T.LinearFilter, magFilter: T.LinearFilter };
  rt = new T.WebGLRenderTarget(W,H,{ ...o, count: 2 }); rt.depthTexture = new T.DepthTexture(W,H,T.FloatType); rt.textures[1].minFilter = rt.textures[1].magFilter = T.NearestFilter;
  rtA = new T.WebGLRenderTarget(W,H,o); rtB = new T.WebGLRenderTarget(W/2,H/2,o); rtQ1 = new T.WebGLRenderTarget(W/4,H/4,o); rtQ2 = new T.WebGLRenderTarget(W/4,H/4,o);
  sm = new T.WebGLRenderTarget(3072,3072); sm.depthTexture = new T.DepthTexture(3072,3072,T.UnsignedIntType); U.sMap.value = sm.depthTexture;
  fsScene = new T.Scene(); fsCam = new T.OrthographicCamera(-1,1,1,-1,0,1); fsQuad = new T.Mesh(new T.PlaneGeometry(2,2)); fsQuad.frustumCulled = false; fsScene.add(fsQuad);
  const Z = `float lz(vec2 p){float d=texture(tD,p).r*2.-1.;return 2.*nf.x*nf.y/(nf.y+nf.x-d*(nf.y-nf.x));}`;
  pInk = pass(`uniform sampler2D tC,tN,tD;uniform vec2 nf;uniform mat4 iPV;uniform vec3 cp,pl[4];uniform vec4 pc[4];uniform float ar;${Z}
  void main(){vec2 px=1./vec2(${W}.,${H}.);vec3 c=texture(tC,u).rgb;vec4 n=texture(tN,u);float z=lz(u);float mx=n.a,df=0.;for(int i=0;i<4;i++){vec2 d=vec2(i<2?3.:-3.,(i&1)==0?3.:-3.);vec4 m=texture(tN,u+d*px);mx=max(mx,m.a);df=max(df,max(step(.5,abs(m.a-n.a)),step(.3,length(m.xyz-n.xyz))));df=max(df,step(.02,abs(lz(u+d*px)-z)/z));}
  float bo=step(900.,mx);float w=mix(1.15,2.1,bo);float ei=0.,ed=0.,en=0.;if(df>0.)for(int i=0;i<8;i++){float a=float(i)*.785398;vec2 q=u+vec2(cos(a),sin(a))*w*px;vec4 m=texture(tN,q);float y=lz(q);ei+=step(.5,abs(m.a-n.a));ed+=step(.035,(y-z)/z*(1.));en+=step(.55,length(m.xyz-n.xyz));}
  float e=(n.a<0.?.18:1.)*max(smoothstep(.5,3.,ei),max(smoothstep(.5,3.,ed)*.9,smoothstep(1.,4.,en)*.6));e*=mix(1.-smoothstep(18.,60.,z)*.85,1.,bo);
  vec3 ink=c*vec3(.16,.13,.26)+vec3(.012,.008,.035);c=mix(c,ink,e);
  vec4 a=iPV*vec4(u*2.-1.,1.,1.);vec3 rd=normalize(a.xyz/a.w-cp);float D=min(z*1.05,60.);for(int i=0;i<4;i++){if(pc[i].w<=1.)continue;vec3 q=cp-pl[i];float b=dot(rd,q),h=sqrt(max(dot(q,q)-b*b,.0004));c+=pc[i].rgb*ar*.04*(atan((D+b)/h)-atan(b/h))/max(h,.25);}
  o=vec4(c,z);}`, { tC:{value:rt.textures[0]}, tN:{value:rt.textures[1]}, tD:{value:rt.depthTexture}, nf:{value:new T.Vector2()}, iPV:{value:new T.Matrix4()}, cp:{value:cam.position}, pl:U.pl, pc:U.pc, ar:{value:.5} });
  pBr = pass(`uniform sampler2D t;void main(){vec3 c=texture(t,u).rgb;float l=max(c.r,max(c.g,c.b));o=vec4(c*smoothstep(.82,1.25,l),1);}`, { t:{value:rtA.texture} });
  pBl = pass(`uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0);float s=0.;for(int i=-9;i<=9;i++){float w=exp(-float(i*i)/32.);c+=texture(t,u+d*float(i)).rgb*w;s+=w;}o=vec4(c/s,1);}`, { t:{value:null}, d:{value:new T.Vector2()} });
  const C = `uniform float fo,df;float coc(float z){return clamp(abs(1./fo-1./z)*fo*df*2.-.12,0.,1.);}`;
  pDof = pass(`uniform sampler2D t;${C}void main(){vec4 m=texture(t,u);vec3 c=m.rgb;float s=1.;float k=coc(m.a);float pk=k;for(int i=0;i<12;i++){float a=float(i)*2.09;pk=max(pk,coc(texture(t,u+vec2(cos(a),sin(a))*(i<6?13.:6.)/vec2(${W}.,${H}.)).a));}if(pk<=.02){o=vec4(c,1);return;}for(int i=1;i<28;i++){float a=float(i)*2.39996,r=sqrt(float(i)/28.)*13.;vec4 q=texture(t,u+vec2(cos(a),sin(a))*r/vec2(${W}.,${H}.));float w=coc(q.a);w=(q.a<m.a-.3)?w:min(w,k);w=smoothstep(r/13.-.25,r/13.+.05,w);c+=q.rgb*w;s+=w;}o=vec4(c/s,1);}`, { t:{value:rtA.texture}, fo:{value:10}, df:{value:.5} });
  pFim = pass(`uniform sampler2D tA,tB,tQ,tP;uniform float tm,ex,pr;${C}${NO}
  void main(){vec4 s=texture(tA,u);float k=coc(s.a);vec3 c=mix(s.rgb,texture(tB,u).rgb,smoothstep(.02,.3,k));c+=texture(tQ,u).rgb*.75;c*=ex;
  c=mix(c,1.-exp(-c*1.25),.35);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,1.14);c=mix(c,c*vec3(.93,.97,1.1),1.-smoothstep(.0,.45,l));
  vec2 q=u-.5;c*=1.-dot(q,q)*.62;float g=ns(vec3(u*vec2(${W}.,${H}.)*.32,floor(tm*12.)*3.));c*=.985+.03*g;c*=.97+.06*texture(tP,u).r;
  c=clamp(c*(1.-pr),0.,1.);o=vec4(c,dot(c,vec3(.3,.59,.11)));}`, { tA:{value:rtA.texture}, tB:{value:rtB.texture}, tQ:{value:rtQ1.texture}, tP:{value:null}, fo:{value:10}, df:{value:.5}, tm:U.time, ex:{value:1}, pr:{value:0} });
}
let pFx, rtF, smF; const dinam = []; export const movel = o => { dinam.push(o); return o; }; let chave = '', fora = null;
function extras() { rtF = new T.WebGLRenderTarget(W,H,{ minFilter: T.LinearFilter, magFilter: T.LinearFilter }); const rp = new T.WebGLRenderTarget(W/2,H/2,{ minFilter: T.LinearFilter, magFilter: T.LinearFilter }); roda(pass(NO+'void main(){o=vec4(fb(vec3(u*vec2(26.,15.),1.)));}',{}),rp); pFim.uniforms.tP.value = rp.texture;
  smF = new T.WebGLRenderTarget(3072,3072); smF.depthTexture = new T.DepthTexture(3072,3072,T.UnsignedIntType);
  pFx = pass(`uniform sampler2D t;void main(){vec2 p=1./vec2(${W}.,${H}.);vec4 m=texture(t,u);float a=texture(t,u+vec2(-1,-1)*p).a,b=texture(t,u+vec2(1,-1)*p).a,c=texture(t,u+vec2(-1,1)*p).a,d=texture(t,u+vec2(1,1)*p).a;float lo=min(m.a,min(min(a,b),min(c,d))),hi=max(m.a,max(max(a,b),max(c,d)));if(hi-lo<max(.03,hi*.08)){o=vec4(m.rgb,1);return;}
  vec2 g=vec2(-((a+b)-(c+d)),(a+c)-(b+d));float r=max((a+b+c+d)*.03,.0078);g=clamp(g/(min(abs(g.x),abs(g.y))+r),-8.,8.)*p;vec3 A=.5*(texture(t,u-g/6.).rgb+texture(t,u+g/6.).rgb),B=A*.5+.25*(texture(t,u-g*.5).rgb+texture(t,u+g*.5).rgb);float l=dot(B,vec3(.3,.59,.11));o=vec4(l<lo||l>hi?A:B,1);}`,{ t:{value:rtF.texture} }); }
const roda = (m, alvo) => { fsQuad.material = m; R.setRenderTarget(alvo); R.render(fsScene,fsCam); };
export function luz(o) { const c = (k,x,s=1) => { const q = new T.Color(x); U[k].value.set(q.r*s,q.g*s,q.b*s); };
  if (o.amb) { c('amb0',o.amb[0],o.amb[2]); c('amb1',o.amb[1],o.amb[2]); } if (o.key) { c('kCor',o.key[0],o.key[1]); U.kDir.value.set(...o.key[2]).normalize(); } if (o.fog) { c('fogC',o.fog[0]); U.fogP.value.set(...o.fog.slice(1)); }
  if (o.centro) { const s = o.raio||14; lc.left = lc.bottom = -s; lc.right = lc.top = s; lc.position.set(...o.centro).addScaledVector(U.kDir.value,45); lc.lookAt(...o.centro); lc.updateProjectionMatrix(); lc.updateMatrixWorld(); }
  (o.pts||[]).concat([0,0,0,0]).slice(0,4).forEach((p,i) => { if (!p) { U.pl.value[i].set(0,-999,0); U.pc.value[i].set(0,0,0,1); return; } const q = new T.Color(p[1]); U.pl.value[i].set(...p[0]); U.pc.value[i].set(q.r*p[2],q.g*p[2],q.b*p[2],p[3]); }); }
export function ponto(i, p, c, f, raio) { const q = new T.Color(c); U.pl.value[i].copy(p); U.pc.value[i].set(q.r*f,q.g*f,q.b*f,raio); }
export function olhar(p, a, l = 30, roll = 0) { cam.position.set(...p); cam.fov = l; cam.up.set(Math.sin(roll),Math.cos(roll),0); cam.lookAt(...a); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); }
export function desenhar(cena, t, semSombra) { if (globalThis.SEM_IMG) { cena.updateMatrixWorld(true); return { toDataURL: () => ',' }; } U.time.value = t; cena.updateMatrixWorld();
  U.sMat.value.multiplyMatrices(lc.projectionMatrix,lc.matrixWorldInverse); if (!smF) extras(); const k = lc.projectionMatrix.elements.join()+lc.matrixWorldInverse.elements.join()+cena.children.map(o => dinam.includes(o) ? '' : +o.visible).join('');
  const some = l => l.forEach(o => { o.userData.v ??= []; o.userData.v.push(o.visible); o.visible = false; }), volta = l => l.forEach(o => { o.visible = o.userData.v.pop(); }); some(semSombra); cena.overrideMaterial = mSom;
  if (k !== chave) { chave = k; some(dinam); R.setRenderTarget(smF); R.clear(); R.render(cena,lc); volta(dinam); }
  const g = R.getContext(), F = x => R.properties.get(x).__webglFramebuffer; R.setRenderTarget(sm); R.clear(); g.bindFramebuffer(g.READ_FRAMEBUFFER,F(smF)); g.bindFramebuffer(g.DRAW_FRAMEBUFFER,F(sm)); g.blitFramebuffer(0,0,3072,3072,0,0,3072,3072,g.DEPTH_BUFFER_BIT,g.NEAREST); R.state.reset(); R.setRenderTarget(sm);
  const fixos = cena.children.flatMap(o => dinam.includes(o) ? [] : o.children.some(c => dinam.includes(c)) ? o.children.filter(c => !dinam.includes(c)) : [o]); some(fixos); R.autoClear = false; R.render(cena,lc); R.autoClear = true; volta(fixos); volta(semSombra); cena.overrideMaterial = null;
  // 1o so a profundidade (menos olho, boca, folha que balanca e ceu), depois a cor so do que aparece
  if (!fora) { fora = []; cena.traverse(o => { if (o.isMesh && ([8,9,20,21].includes(o.material.defines.TIPO) || o.material.uniforms.sway.value || o.material.side !== T.FrontSide)) fora.push(o); }); }
  fora.forEach(o => o.layers.set(1)); cam.layers.set(0); cena.overrideMaterial = mPre; R.setRenderTarget(rt); R.clear(); R.render(cena,cam); cena.overrideMaterial = null; cam.layers.enable(1); R.autoClear = false; R.render(cena,cam); R.autoClear = true;
  const u = pInk.uniforms; u.nf.value.set(cam.near,cam.far); u.iPV.value.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse).invert(); u.ar.value = cfg.luzAr; roda(pInk,rtA);
  roda(pBr,rtQ1); pBl.uniforms.t.value = rtQ1.texture; pBl.uniforms.d.value.set(1.6/(W/4),0); roda(pBl,rtQ2); pBl.uniforms.t.value = rtQ2.texture; pBl.uniforms.d.value.set(0,1.6/(H/4)); roda(pBl,rtQ1);
  for (const m of [pDof,pFim]) { m.uniforms.fo.value = cfg.foco; m.uniforms.df.value = cfg.dof; } roda(pDof,rtB); pFim.uniforms.ex.value = cfg.exp; pFim.uniforms.pr.value = cfg.preto; roda(pFim,rtF); roda(pFx,null);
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
