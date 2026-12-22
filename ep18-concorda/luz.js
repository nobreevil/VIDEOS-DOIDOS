// Luz de desenho animado: um shader so, barato na CPU (ceu/chao por vertice, sol + sombra + brilho + contraluz por pixel)
import * as T from 'three';
export const U = { sol: { value: new T.Vector3(0,0,1) }, solC: { value: new T.Color() }, ceu: { value: new T.Color() }, chao: { value: new T.Color() }, sm: { value: null }, smM: { value: new T.Matrix4() }, pP: { value: new T.Vector3() }, pC: { value: new T.Color() }, pK: { value: 0 }, contra: { value: .3 } };
const VS = `
uniform vec3 cor; uniform mat4 smM; varying vec3 vC, vN, vP, vS;
#ifdef CV
attribute vec3 color;
#endif
void main(){ vec4 w = modelMatrix*vec4(position,1.); vP = w.xyz; vec3 n = normalize(mat3(modelMatrix)*(normal/vec3(dot(modelMatrix[0].xyz,modelMatrix[0].xyz),dot(modelMatrix[1].xyz,modelMatrix[1].xyz),dot(modelMatrix[2].xyz,modelMatrix[2].xyz)))); vN = n;
#ifdef CV
vC = color*cor;
#else
vC = cor;
#endif
vS = (smM*vec4(w.xyz+n*.03,1.)).xyz; gl_Position = projectionMatrix*viewMatrix*w; }`;
const FS = `
precision mediump float; precision highp sampler2DShadow;
uniform vec3 sol, solC, pP, pC, emi; uniform float pK, contra, esp, alfa; uniform sampler2DShadow sm; uniform vec3 ceu, chao; varying vec3 vC, vN, vP, vS;
void main(){ vec3 n = normalize(vN);
#ifdef DUPLO
if(!gl_FrontFacing) n = -n;
#endif
float d = dot(n,sol), l = 0.; if (d > 0.) { l = d; vec2 a = abs(vS.xy-.5); if (max(a.x,a.y) < .499) { float k = .00045; l *= .25*(texture(sm,vec3(vS.xy+vec2(-k,-k*.4),vS.z))+texture(sm,vec3(vS.xy+vec2(k*.4,-k),vS.z))+texture(sm,vec3(vS.xy+vec2(k,k*.4),vS.z))+texture(sm,vec3(vS.xy+vec2(-k*.4,k),vS.z))); } }
vec3 e = mix(chao,ceu,.5+.5*n.z)+solC*l;
if (pK > 0.) { vec3 q = pP-vP; float r = dot(q,q); e += pC*pK*max(0.,dot(n,q)*inversesqrt(r)*.8+.2)/(1.+r); }
vec3 c = vC*e+emi;
#ifdef BRILHO
vec3 v = normalize(cameraPosition-vP); float f = 1.-max(0.,dot(n,v)); f *= f; c += (vC*.75+.08)*f*f*contra*(1.+n.z)*1.6; float h = max(0.,dot(n,normalize(sol+v))); h *= h; h *= h; h *= h; h *= h; h *= h; c += h*esp*l;
#endif
c = clamp(c,0.,1.); vec3 a = sqrt(c), b = sqrt(a), g = sqrt(b); gl_FragColor = vec4(clamp(.585122381*a+.783140355*b-.368262736*g,0.,1.),alfa); }`;
export class Toon extends T.ShaderMaterial {
  constructor(o = {}) { const d = {}; if (o.vertexColors) d.CV = 1; if (o.brilho !== 0) d.BRILHO = 1; if (o.side === T.DoubleSide) d.DUPLO = 1; super({ vertexShader: VS, fragmentShader: FS, defines: d, side: o.side ?? T.FrontSide, transparent: o.alfa !== undefined, depthWrite: o.alfa === undefined }); this.color = new T.Color(o.color ?? '#fff'); this.emC = new T.Color(o.emissive ?? 0); this.emV = this.emC.clone(); this.uniforms = { ...U, cor: { value: this.color }, emi: { value: this.emV }, esp: { value: o.esp ?? .12 }, alfa: { value: o.alfa ?? 1 } }; this._e = 1; if (o.emissiveIntensity !== undefined) this.emissiveIntensity = o.emissiveIntensity; }
  get emissiveIntensity() { return this._e; } set emissiveIntensity(v) { this._e = v; this.emV.copy(this.emC).multiplyScalar(v); }
}
// copia as luzes da cena para o shader (chamar antes de cada render)
export function acende(L, HL, PL) { const k = 1/Math.PI; U.sol.value.copy(L.position).sub(L.target.position).normalize(); U.solC.value.copy(L.color).multiplyScalar(L.intensity*k); U.ceu.value.copy(HL.color).multiplyScalar(HL.intensity*k); U.chao.value.copy(HL.groundColor).multiplyScalar(HL.intensity*k); U.pP.value.copy(PL.position); U.pC.value.copy(PL.color); U.pK.value = PL.intensity*k; U.smM.value = L.shadow.matrix; U.sm.value = L.shadow.map?.depthTexture ?? null; }

// Suavizacao de serrilhado barata: so trabalha onde existe borda (area chapada sai de graca)
let ft, fm, fs, fc;
export function suaviza(R, W, H) {
  if (!ft) { ft = new T.FramebufferTexture(W,H); ft.minFilter = ft.magFilter = T.LinearFilter; fs = new T.Scene(); fc = new T.OrthographicCamera(-1,1,1,-1,0,1); fm = new T.ShaderMaterial({ depthTest: false, depthWrite: false, uniforms: { t: { value: ft }, p: { value: new T.Vector2(1/W,1/H) } }, vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = vec4(position.xy,0.,1.); }', fragmentShader: `
varying vec2 u; uniform sampler2D t; uniform vec2 p; const vec3 L = vec3(.299,.587,.114);
void main(){ vec3 c = texture2D(t,u).rgb; float m = dot(c,L), a = dot(texture2D(t,u+vec2(-.5,-.5)*p).rgb,L), b = dot(texture2D(t,u+vec2(.5,-.5)*p).rgb,L), d = dot(texture2D(t,u+vec2(-.5,.5)*p).rgb,L), e = dot(texture2D(t,u+vec2(.5,.5)*p).rgb,L);
float lo = min(m,min(min(a,b),min(d,e))), hi = max(m,max(max(a,b),max(d,e))); if (hi-lo < max(.02,hi*.05)) { gl_FragColor = vec4(c,1.); return; }
vec2 g = vec2(-((a+b)-(d+e)),(a+d)-(b+e)); float r = max((a+b+d+e)*.03125,.0078); g = clamp(g/(min(abs(g.x),abs(g.y))+r),-8.,8.)*p;
vec3 x = .5*(texture2D(t,u+g*(1./3.-.5)).rgb+texture2D(t,u+g*(2./3.-.5)).rgb), y = x*.5+.25*(texture2D(t,u-g*.5).rgb+texture2D(t,u+g*.5).rgb); float q = dot(y,L); gl_FragColor = vec4(q < lo || q > hi ? x : y,1.); }` }); const m = new T.Mesh(new T.PlaneGeometry(2,2),fm); m.frustumCulled = false; fs.add(m); }
  R.copyFramebufferToTexture(ft); const a = R.autoClear, s = R.shadowMap.enabled; R.autoClear = false; R.shadowMap.enabled = false; R.render(fs,fc); R.autoClear = a; R.shadowMap.enabled = s;
}
