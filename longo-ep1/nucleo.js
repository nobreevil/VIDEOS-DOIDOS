// Base do episodio: relogios, poses, luzes prontas, camera, legenda. As cenas ficam em c01.js a c10.js
import { pinca } from './mao.js';
import { numera, cam as CAM, T, V, M, W, H, U, luz, olhar, cfg, movel, sombraFixa, K, mix, cl, sv, rnd } from './motor.js'; import * as P from './corpo.js'; import * as EL from './elenco.js'; import tempo from './tempo.js'; import { atua } from './atua.js'; import { cx, es, inst } from './pecas.js';
export { CAM, T, V, M, W, H, U, luz, olhar, cfg, movel, sombraFixa, K, mix, cl, sv, rnd, P, tempo, cx, es, inst };
export const { sin, cos, PI, max, min, abs, floor, exp, sqrt, hypot, pow } = Math, FPS = 60, pal = P.pal, Yv = V(0,1,0), fr = x => x-floor(x);
export const X = {}, S = {}, E = { sc: null, NEV: [], semS: [], pinta: [], fixo: '', f: 0, t: 0 }; const O3 = new T.Object3D(), pv = V();
// ---- quem entra em cena; cada um nasce na primeira vez que aparece
const NASCE = { k: EL.klebinho, l: EL.luna, d: EL.dudu, m: EL.mae, i: EL.irmao, p: EL.professor, kp: () => EL.pequeno('#1fb3ab'), ip: () => EL.pequeno('#f0a21e'), ...Object.fromEntries([0,1,2,3,4,5].map(i => ['a'+i,() => EL.aluno(i)])), ...Object.fromEntries([0,1,2,3,4,5].map(i => ['b'+i,() => EL.aluno(i)])) };
export const quem = n => { if (!X[n]) { numera(n); const g = X[n] = NASCE[n](); E.sc.add(g); movel(g); E.semS.push(...(g.o.semS||[]),...(g.o.sb||[])); g.visible = false; } return X[n]; };
export const coisa = (n, faz, o = {}) => { if (!S[n]) { numera(n); const g = S[n] = faz(E.sc); if (!g.parent) E.sc.add(g); if (o.movel !== false) movel(g); if (o.semS) E.semS.push(g); if (o.leve) g.userData.semColisao = 1; } S[n].visible = true; return S[n]; };
// cenario parado: sombra fixa refeita so quando troca
export const lugar = (n, faz, sombra) => { if (!S[n]) { numera(n); const g = S[n] = faz(E.sc); E.semS.push(g); if (g.sp) E.semS.push(g.sp); } S[n].visible = true; if (S[n].sp) S[n].sp.visible = true; const ch = n+'|'+(sombra||[]).join(); E.pedeSombra = [ch,S[n],sombra]; return S[n]; };
export const fechaSombra = () => { const kd = U.kDir.value.toArray().map(v => v.toFixed(3)).join(); if (E.pedeSombra && (E.fixo !== E.pedeSombra[0] || E.fixoSol !== kd)) { const [c,g,s] = E.pedeSombra; E.fixo = c; E.fixoSol = kd;   // sol mudou: refaz a sombra dos predios
  if (s) sombraFixa(g,[s[0],s[1],s[2]],s[3]); else sombraFixa(null); } };
// ---- contas
export const mist = (a,b,u) => a.map((x,i) => mix(x,b[i],u)), soma = (a,b) => a.map((x,i) => x+b[i]), boing = (u,f = 8,a = 5) => u <= 0 ? 0 : 1-exp(-a*u)*cos(f*u), treme = (s,a,k = 4) => s > 0 ? a*exp(-s*k) : 0;
export const passo01 = (s,a,b) => sv(cl((s-a)/(b-a))), pisca = (s,a,d = .24) => s > a && s < a+d ? sin((s-a)/d*PI) : 0, pis = (t,a = 3.7,f = 0) => pisca((t+f)%a,.4,.18);
// t das cenas corre mais rapido que o video (velocidade de cada plano em planos.py); real(t) devolve o tempo do video
let uSC = 0; export const real = t => { const L = tempo.sc; if (!(t >= L[uSC][1] && t < L[uSC][2])) { uSC = L.findIndex(c => t < c[2]); if (uSC < 0) uSC = L.length-1; } const c = L[uSC]; return c[6]+max(0,t-c[1]-c[5])/c[4]; };
export const env = (q,t) => { const e = tempo.env[q]; if (!e) return 0; const x = max(0,real(t)*60), i = floor(x); return .25*(e[i-1]||0)+.5*(e[i]||0)+.25*(e[i+1]||0); };
// formato da boca em cada quadro (visemas.py): abertura, largura e quanto a fala manda na boca
const VB = { k: [.66,.84], i: [.80,.92], d: [1.32,1.10], l: [1.12,1], v: [1.12,1], m: [1.12,1.02] };
export const boq = (q,t) => { const e = tempo.vis?.[q]; if (!e) return [0,.40,0]; const x = max(0,real(t)*60), i = floor(x), u = x-i, z = c => (e[c][i]||0)*(1-u)+(e[c][i+1]||0)*u, m = z(2); return [z(0),m > .01 ? z(1) || .40 : .40,m]; };
export const fala = (q,t,sor = .5,k = 1) => { const [a,l] = boq(q,t), [A,B] = VB[q]||[1,1], o = a*A*min(k,1.12); return [o,q === 'k' ? -.10 : sor*(1-.5*o),max(.17,l*B+(q === 'k' ? 0 : .05*sor)),0]; };
export const nuvem = (p,s,a = .3,cor = '255,246,232') => { if (s > .01 && a > .01) E.NEV.push([V(...p),s,a,cor]); };
export function pintaNev(g) { for (const [p,s,a,c] of E.NEV) { pv.copy(p).project(CAM); if (pv.z > 1) continue; const x = (pv.x*.5+.5)*W, y = (.5-pv.y*.5)*H, R = s*H/(2*Math.tan(CAM.fov*PI/360)*CAM.position.distanceTo(p)); const q = g.createRadialGradient(x,y,0,x,y,R); q.addColorStop(0,`rgba(${c},${a})`); q.addColorStop(.45,`rgba(${c},${a*.55})`); q.addColorStop(1,`rgba(${c},0)`); g.fillStyle = q; g.beginPath(); g.arc(x,y,R,0,7); g.fill(); } }
export const tela2 = p => { pv.set(...p).project(CAM); return [(pv.x*.5+.5)*W,(.5-pv.y*.5)*H,pv.z]; };
// ---- poses
const CORPO = {}, CUR = n => X[n].k.cur, FAS = {}, fase = n => FAS[n] ??= [...n].reduce((a,c) => a*31+c.charCodeAt(0),7)%17*.7;
export function pz(n, t, L = {}, p = {}, v = 1) { const g = quem(n), f = n === 'k' ? 0 : fase(n), a = sin(t*1.25+f), b = sin(t*1.25+f-.55), r = sin(t*2.0+f), h = (q,k) => q && soma(q,[.018*sin(t*1.9+f+k)*v,(.014*sin(t*2.3+f*2+k)+.010*r)*v,.016*sin(t*1.6+k)*v]), cab = p.cab||[0,0,0]; g.visible = true;
  const D = { ...CARA, hip: [.045*a*v,1.70-.012*abs(a),0], peito: [.02*b*v,2.68+.012*r,.02], incl: .10*a*v, omb: -.05*b*v, giro: .05*sin(t*.8+f)*v, quad: .03*a*v, sobe: [.15*r,.15*r], cw: (.28*sin(t*3.1+f)+.12*sin(t*5.7))*v, ch: .06*sin(t*4.3)*v, ...(g.jeito||{}) }, P1 = { ...L, ...p }, R = {}; for (const n of [...LISTA,...NUM]) R[n] = resolve(P1[n],D[n]);
  const u = { ...D, ...P1, ...R, me: h(p.me||[-.55,1.62,.16],1), md: h(p.md||[.55,1.62,.16],2.4), cab: [cab[0]+.022*r*v,cab[1]+.045*sin(t*.9+f)*v,cab[2]+.028*b*v] }, so = +(p.solto||0), an = +(p.anda||0);
  // a boca acompanha a voz mesmo quando a cena nao pediu; o resto da atuacao esta em atua.js
  if (v > 0) { const qv = n === 'l' && boq('v',t)[2] > boq('l',t)[2] ? 'v' : n, k = boq(qv,t)[2]; if (k > 0) { const m = fala(qv,t,u.boca[1]); u.boca = [mix(u.boca[0],m[0],k),mix(u.boca[1],m[1],k*.6),mix(u.boca[2],m[2],k),u.boca[3]||0]; } }
  const perto = (q,l) => q ? 1-sv((hypot(q[0]-l*.55,q[1]-1.62,q[2]-.16)-.05)/.45) : 1, w = atua(n,real(t),u,so,so > 0 ? [1,1] : [perto(p.me,-1)*(1-an),perto(p.md,1)*(1-an)],v*(p.calmo ?? 1)*mix(1,.3,sv((max(p.me?.[1]||0,p.md?.[1]||0)-3.0)/.4)),CORPO[n] ??= { om: g.k.om, ba: g.k.ba, fol: g.k.fol, kc: g.k.kc, brl: g.k.brl||1 }); if (p.hip) w.hip = u.hip;
  g.pose(g.ult = w); g.updateMatrixWorld(true); return g; }
export const mw = (n,l,d = [0,0,0]) => { const g = X[n], m = l > 0 ? g.md : g.me; return g.localToWorld(V(m[0]+d[0],m[1]+d[1],m[2]+d[2])).toArray(); };
export const loc = (n,L,w) => { const g = quem(n); g.position.set(L.x||0,L.y||0,L.z||0); g.rotation.set(L.rx||0,L.yaw||0,L.rola||0,'YXZ'); g.updateMatrixWorld(true); const v = g.worldToLocal(V(...w)); return [v.x,v.y+CUR(n),v.z]; };
export const cabW = (n,p) => X[n].o.cab.localToWorld(V(...p)).toArray();
const junta = (a,b,k) => { const o = { ...(k < .5 ? a : b) }, D0 = { hip: [0,1.70,0], peito: [0,2.68,.02], cab: [0,0,0] }; for (const n of new Set([...Object.keys(a),...Object.keys(b)])) { if (typeof (a[n] ?? b[n]) === 'number') o[n] = mix(a[n] ?? 0,b[n] ?? 0,k); else if (D0[n]) o[n] = mist(a[n]||D0[n],b[n]||D0[n],k); } for (const n of ['me','md','pe','pd','olhar','sobr','poe','pod']) if (a[n] && b[n]) o[n] = [...Array(max(a[n].length,b[n].length)).keys()].map(i => mix(a[n][i]||0,b[n][i]||0,k)); return o; };
const SOLTA = { me: [-.55,1.62,.16], md: [.55,1.62,.16], pe: [-.17,0,.02,0,0], pd: [.17,0,-.02,0,0], fe: .35, fd: .35 };
export const NEU = { hip: [0,1.72,0], peito: [0,2.70,.02], cab: [0,0,0], me: [-.55,1.62,.16], md: [.55,1.62,.16], pe: [-.17,0,.02,0,0], pd: [.17,0,-.02,0,0], fe: .35, fd: .35 };
const gp = (a,b,k) => { const q = new T.Quaternion().setFromEuler(new T.Euler(...a)).slerp(new T.Quaternion().setFromEuler(new T.Euler(...b)),k), e = new T.Euler().setFromQuaternion(q); return [e.x,e.y,e.z]; };
// O que uma pose nao diz vale o padrao do personagem (respiracao, balanco, jeito do rosto), que so o pz conhece. Por isso
// a mistura desses campos fica guardada (mx) e o pz resolve no fim: assim entrar e sair de uma troca nao da estalo.
const LISTA = ['hip','peito','sobe','sobr','olhar','boca'], NUM = ['incl','omb','giro','quad','cw','ch','lid','pup','lidb','ang'], CARA = { sobr: [.3,0], olhar: [0,0], boca: [0,.25,.5,0], lid: .14, pup: .6, lidb: 0, ang: 0 };
class Esc { constructor(a,b,k) { this.mx = [a,b,k]; } valueOf() { const [a,b,k] = this.mx; return mix(+(a ?? 0),+(b ?? 0),k); } }
const mista = (a,b,u) => [...Array(max(a.length,b.length)).keys()].map(i => mix(a[i]||0,b[i]||0,u));
const resolve = (v,d) => v === undefined ? d : v.mx ? (x => Array.isArray(d) ? mista(x[0],x[1],v.mx[2]) : mix(x[0],x[1],v.mx[2]))([resolve(v.mx[0],d),resolve(v.mx[1],d)]) : v;
export const passa = (a,b,k) => { if (k <= 0) return a; if (k >= 1) return b; const sem = o => { const q = { ...NEU, ...o }; for (const n of [...LISTA,...NUM]) delete q[n]; return q; }, o = junta(sem(a),sem(b),k); for (const n of ['re','rd']) { if (a[n] && b[n]) o[n] = gp(a[n],b[n],k); else if (!(k < .5 ? a : b)[n]) delete o[n]; }
  for (const n of LISTA) if (a[n] || b[n]) { const d = NEU[n]||CARA[n]||[0,0,0]; o[n] = mista(a[n]||d,b[n]||d,k); o[n].mx = [a[n],b[n],k]; } for (const n of NUM) if (a[n] !== undefined || b[n] !== undefined) o[n] = new Esc(a[n],b[n],k); return o; };
// varias poses em fila: [[tempo, pose], ...]; dur = quanto dura cada troca
export const fila = (s, L, dur = .35) => { let p = L[0][1]; for (let i = 1; i < L.length; i++) { const d = L[i][2]||dur; if (s <= L[i][0]) break; p = passa(p,L[i][1],sv((s-L[i][0])/d)); } return p; };
export const senta = (h,q = {}) => ({ hip: [0,h,0], peito: [0,h+.96,.03], pe: [-.20,.0,.62,0,-.08], pd: [.20,.0,.62,0,.08], ...q });
// andando: d = distancia andada; devolve a pose das pernas e o balanco dos bracos
export const anda = (d, k = 1, L = 1.9) => { const p = P.passo(d,L,k); return p; };
// ---- camera: u de 0 a 1
export const cama = (u,p0,p1,a0,a1,f0,f1,d0,d1,df,ro = 0) => { olhar(mist(p0,p1,u),mist(a0,a1,u),mix(f0,f1,u),ro); cfg.foco = mix(d0,d1,u); cfg.dof = df; };
// camera curta: de, para, alvo, lente, foco automatico no alvo f
export const cam1 = (u,p0,p1,a0,a1,l,df = .35,ro = 0,fo) => { const p = mist(p0,p1,u), a = mist(a0,a1,u), L = Array.isArray(l) ? mix(l[0],l[1],u) : l; olhar(p,a,L,ro); cfg.foco = fo ? hypot(...p.map((x,i) => x-fo[i])) : hypot(...p.map((x,i) => x-a[i])); cfg.dof = df; };
// ---- instancias soltas (gotas, papeis): f(i, O3) posiciona; escala 0 esconde
export const solta = (n, ge, m, q, f) => { const o = coisa(n,sc => { const o = new T.InstancedMesh(ge(),m(),q); o.frustumCulled = false; o.userData.semColisao = 1; sc.add(o); return o; },{ semS: true }); for (let i = 0; i < q; i++) { O3.position.set(0,-50,0); O3.rotation.set(0,0,0); O3.scale.set(1,1,1); f(i,O3); O3.updateMatrix(); o.setMatrixAt(i,O3.matrix); } o.instanceMatrix.needsUpdate = true; return o; };
// chuva de verdade: gotas no espaco. tw = relogio do mundo (parado = gota parada no ar). k 0..1 = quao parado (gota vira bolinha)
export const chuva = (tw, k, c, r, h = 9, n = 900, v = 13) => { const q = rnd(91); solta('gotas',() => new T.SphereGeometry(1,10,8),() => M('#cfe2ff',{ boneco: 1, m: [.04,2.8,0,0], rim: 2.2, emi: .10 }),1400,(i,o) => { const a = q(), b = q(), d = q(), e = q(); if (i >= n) return; const x = c[0]+(a-.5)*2*r, z = c[2]+(b-.5)*2*r, vv = v*(.85+.3*e), y = c[1]+h-((d*h+tw*vv)%h), g = .014+.012*e; if (hypot(x-CAM.position.x,y-CAM.position.y,z-CAM.position.z) < mix(1.1,2.6,k)) { o.scale.setScalar(1e-4); return; } o.position.set(x+.02*y,y,z); o.scale.set(mix(g*.45,g*1.05,k),mix(g*15,g*1.5,k),mix(g*.45,g*1.05,k)); }); };
// respingos no chao
export const pingos = (t, k, c, r, n = 150, y0 = .03) => { if (k <= 0) return; const q = rnd(33); solta('pingos',() => new T.TorusGeometry(1,.10,5,20),() => M('#e6f0ff',{ boneco: 1, m: [.05,2.4,0,0], rim: 1.6, emi: .12 }),200,(i,o) => { const a = q(), b = q(), d = q(); if (i >= n) return; const u = fr(t*2.6+d), m = floor(t*2.6+d), h = fr(sin(m*12.9+i*78.2)*43758.5), l = fr(sin(m*39.3+i*11.1)*24634.6); o.position.set(c[0]+(h-.5)*2*r,y0,c[2]+(l-.5)*2*r); o.rotation.x = PI/2; o.scale.setScalar(max(1e-4,(.03+.13*u)*k*(1-u*u))); }); };
// ---- luzes prontas
export const LUZ = {
  chuva: (c,r,k = {}) => luz({ amb: ['#8296b8','#4d5268',.80], key: ['#cfdcf4',.62,[.42,.80,.42]], fog: ['#7f8ea8',14,95,.80], centro: c, raio: r, pts: k.pts||[] }),
  dia: (c,r,k = {}) => luz({ amb: ['#86a6f2','#a08078',.54], key: ['#ffe8cc',.70,k.dir||[.55,.72,.50]], fog: ['#bcd8f0',30,150,.55], centro: c, raio: r, pts: k.pts||[] }),
  tarde: (c,r,k = {}) => luz({ amb: ['#8a8ccc','#c4806a',.52], key: ['#ffb988',.72,k.dir||[-.72,.36,.40]], fog: ['#f0b48c',26,140,.62], centro: c, raio: r, pts: k.pts||[] }),
  aula: (c,r,k = {}) => luz({ amb: ['#8fa8d8','#a5806a',.62], key: ['#ffe6c4',.62,[.35,.80,.50]], fog: ['#bcd8f0',30,160,.25], centro: c, raio: r, janela: k.janela, pts: k.pts||[] }),
  noite: (c,r,k = {}) => luz({ amb: ['#4a62a8','#322c50',.62], key: ['#9db8f4',.55,k.dir||[.35,.78,.52]], fog: ['#1c2850',16,95,.70], centro: c, raio: r, pts: k.pts||[] }),
  casa: (c,r,k = {}) => luz({ amb: ['#54508a','#4a3038',.72], key: ['#ffc587',.78,[.45,.62,.64]], cai: k.cai, fog: ['#1c2240',26,120,.2], centro: c, raio: r, pts: k.pts||[] })
};
const CEU = { dia: ['#2f86dc','#bfe2f4'], manha: ['#4a9ae0','#ffe2b8'], tarde: ['#4668b8','#ffb27a'], chuva: ['#5b6b88','#9aa8bc'] };
export const ceu = (modo = 'dia') => { const nt = modo === 'noite'; U.noite.value = nt ? 1 : 0; const o = coisa(nt ? 'ceuN' : 'ceu',sc => { const m = new T.Mesh(new T.SphereGeometry(180,48,32),nt ? M('#000',{ t: 61, id: 0 }) : M('#fff',{ t: 20, c2: '#fff', id: 0 })); m.material.side = T.BackSide; return m; },{ movel: false, semS: true, leve: true }); if (!nt) { const c = CEU[modo], q = o.material.uniforms, p = (u,x) => { const k = new T.Color(x); q[u].value.set(k.r,k.g,k.b); }; p('cor',c[0]); p('cor2',c[1]); } return o; };
// ---- por cima da imagem
const COR = { k: '#9fdcff', kp: '#9fdcff', l: '#ffffff', d: '#ffffff', m: '#ffffff', i: '#ffd23f', v: '#ffffff' };
export function legenda(g, txt, k, q) { const pensa = q === 'kp'; let s = 60; const fo = () => { g.font = `${pensa ? 'italic ' : ''}800 ${s}px Poppins`; }; fo(); const w = g.measureText(txt).width; if (w > 1560) { s *= 1560/w; fo(); } const e = .92+.08*sv(k/.09); g.save(); g.translate(W/2,H-84); g.scale(e,e); g.textAlign = 'center'; g.lineJoin = 'round'; g.shadowColor = 'rgba(0,0,0,.6)'; g.shadowBlur = 16; g.shadowOffsetY = 5; g.strokeStyle = '#0b0a18'; g.lineWidth = s*.19; g.strokeText(txt,0,0); g.shadowColor = 'transparent'; g.fillStyle = COR[q]||'#fff'; g.fillText(txt,0,0); g.restore(); }
// onda que para (ou solta) o tempo a partir de um ponto do mundo
export const gelo = (s, a, b, p) => { const q = tela2(p), c = [cl(q[0]/W,-.2,1.2),cl(1-q[1]/H,-.2,1.2)]; const ab = cl((s-a)/.55), fe = b === undefined ? 0 : cl((s-b)/.45); if (s < a || fe >= 1) { cfg.gelo = null; return; } cfg.gelo = fe > 0 ? [c[0],c[1],2.2*(1-sv(fe)),1] : [c[0],c[1],2.2*ab*(2-ab),1]; };
export const GELO = () => { cfg.gelo = [.5,.5,9,1]; };
export const brilho = (g, p, r, a, cor = '160,240,255') => { const q = tela2(p); if (q[2] > 1) return; const R = r*H/(2*Math.tan(CAM.fov*PI/360)*hypot(...CAM.position.toArray().map((x,i) => x-p[i]))), z = g.createRadialGradient(q[0],q[1],0,q[0],q[1],R); z.addColorStop(0,`rgba(${cor},${a})`); z.addColorStop(1,`rgba(${cor},0)`); g.save(); g.globalCompositeOperation = 'lighter'; g.fillStyle = z; g.fillRect(q[0]-R,q[1]-R,2*R,2*R); g.restore(); };
// ---- atalhos das cenas
export const LN = (id,t) => t-(tempo.f[id]?.[0] ?? 1e9), falando = (id,t) => { const f = tempo.f[id]; return f && t >= f[0]-.1 && t <= f[1]+.15; };
// camera: K(de, alvo, lente, { p1, a1, l1, df, ro, fo, e }) anda de "de" ate "p1" durante o plano, com respiro de mao
export const Kam = (p0,a0,l,o = {}) => (s,t) => { let u = cl((s-(o.t0||0))/((o.t1||E.d)-(o.t0||0))); u = o.lin ? u : mix(u,sv(u),.6); const h = o.mao ?? 1, w = [.016*sin(t*.83)*h,.013*sin(t*1.07+1)*h,0], tr = o.treme ? o.treme(s) : 0; const p = soma(mist(p0,o.p1||p0,u),w), a = soma(mist(a0,o.a1||a0,u),[.010*sin(t*.71+2)*h+tr*sin(t*83),.010*sin(t*.93)*h+tr*cos(t*71),0]); const fo = o.fo ? (typeof o.fo === 'function' ? o.fo(s,t) : o.fo) : a; olhar(p,a,mix(l,o.l1||l,u),o.ro||0); cfg.foco = hypot(...p.map((x,i) => x-fo[i])); cfg.dof = o.df ?? .32; };
// objeto na mao: off e giro no espaco do corpo de quem segura (g.pose ja aplicada)
const qs = new T.Quaternion(), qe = new T.Euler();
export const segura = (o,n,lado,off = [0,0,0],rot = [0,0,0]) => { const g = X[n], h = g.o.maos[lado]; o.position.copy(g.localToWorld(g.worldToLocal(h.localToWorld(V(0,-.02,.12))).add(V(...off)))); o.quaternion.copy(g.getWorldQuaternion(qs)).multiply(new T.Quaternion().setFromEuler(qe.set(...rot))); return o; };
// PEGADA de verdade: o objeto fica preso entre o polegar e o indicador e acompanha o giro da mao, entao nunca atravessa os dedos.
// pegada(lado, sai, frente, z): giro da mao para o objeto sair no rumo "sai" com o indicador do lado "frente" (espaco do corpo)
const LP = [1,-1], pin = {}, garra = (lado,z) => pin[lado+'|'+z] ??= (() => { const q = pinca(LP[lado],z), n = V(...q.n), s = V(...q.meio).sub(V(0,-.03,.09)); s.addScaledVector(n,-s.dot(n)).normalize(); return { m: V(...q.meio), n, s, t: V().crossVectors(s,n) }; })();
export const pegada = (lado,sai,frente,z = .47) => { const g = garra(lado,z), n = V(...frente).normalize(), s = V(...sai); s.addScaledVector(n,-s.dot(n)).normalize(); const R = new T.Matrix4().makeBasis(n,s,V().crossVectors(n,s)).multiply(new T.Matrix4().makeBasis(g.n,g.s,V().crossVectors(g.n,g.s)).transpose()); return P.pal(V(0,0,1).transformDirection(R).toArray(),V(0,1,0).transformDirection(R).toArray()); };
// pega(objeto, quem, lado, { z: dedos, raio: do centro a beira presa, eixo: 'y' (cabo ou disco) ou 'x' (lateral), vira }): encaixa o objeto na pinca
export const pega = (o,quemE,lado,{ z = .47, raio = 0, eixo = 'y', vira = 1, sobe = 0, frente = 1 } = {}) => { const h = X[quemE].o.maos[lado], g = garra(lado,z), nz = g.n.clone().multiplyScalar(frente), s = g.s.clone(); const y = eixo === 'y' ? s.clone().multiplyScalar(vira) : V().crossVectors(nz,s.clone().multiplyScalar(vira)), x = eixo === 'y' ? V().crossVectors(y,nz) : s.clone().multiplyScalar(vira); const m = g.m.clone().addScaledVector(s,raio/h.scale.x).addScaledVector(y,sobe); h.updateWorldMatrix(true,false); o.position.copy(h.localToWorld(m)); o.quaternion.copy(h.getWorldQuaternion(qs)).multiply(new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x,y,nz))); return o; };
// passo de quem anda de verdade: x/z andam v por segundo e a perna acompanha
// corrida com passada menor: com perna curta, a perna de apoio alcanca o chao o passo todo
export const correndo = (d,L) => { const p = P.corrida(d,L); for (const n of ['pe','pd']) { p[n][1] *= .9; p[n][2] *= .6; } p.anda = 1; return p; };
export const andando = (d,k = 1,L = 1.9) => { const p = P.passo(d,L,k); p.me[0] -= .10; p.md[0] += .10; p.me[2] += .05; p.md[2] += .05; p.anda = 1; return p; };
export const PALMA = P.pal;
// fotos: textura que vai da foto inteira (k = 0) ate o buraco (k = 1)
const IMG = {}, TX = {}; export const FOTOS = ['p1','p2','p3','p4','p5','p6','p7','p8','pm','pi','pt','pc'];
export async function carregaFotos(L) { await Promise.all(L.flatMap(n => (n === 'pi' ? ['a','b','c'] : ['a','b']).map(async k => { if (IMG[n+k]) return; const i = new Image(); i.src = 'fotos/'+n+k+'.jpg'; await i.decode(); IMG[n+k] = i; }))); }
export const imagem = n => IMG[n];
export function foto(chave, n, k = 0, alvo = 'b', faz) { let c = TX[chave]; if (!c) { const q = document.createElement('canvas'); q.width = 1280; q.height = 720; const t = new T.CanvasTexture(q); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; c = TX[chave] = { q, g: q.getContext('2d'), t, w: 1280, h: 720 }; } const e = n+'|'+(faz ? k.toFixed(3) : k.toFixed(2))+alvo; if (c.e !== e) { c.e = e; const g = c.g; g.globalAlpha = 1; if (faz) faz(g,1280,720,k); else { g.drawImage(IMG[n+'a'],0,0,1280,720); if (k > 0) { g.globalAlpha = k; g.drawImage(IMG[n+alvo],0,0,1280,720); g.globalAlpha = 1; } } c.t.needsUpdate = true; } return c.t; }
export const poeFoto = (o,t) => { (o.foto||o.tela).material.uniforms.tex.value = t; };
// ponto no corpo de alguem que esta em L (sem precisar do boneco montado)
export const corpo = (L,o) => { const c = cos(L.yaw||0), s = sin(L.yaw||0); return [(L.x||0)+o[0]*c+o[2]*s,(L.y||0)+o[1],(L.z||0)-o[0]*s+o[2]*c]; };
export const noCorpo = (o,L,off,rot = [0,0,0]) => { o.position.set(...corpo(L,off)); o.quaternion.setFromEuler(qe.set(0,L.yaw||0,0)).multiply(new T.Quaternion().setFromEuler(new T.Euler(...rot))); return o; };
// anda em linha reta de A a B entre a e b segundos, virando para o rumo. devolve [L, pose, parou 0..1]
export const vai = (s,A,B,a,b,yF) => { const u = cl((s-a)/(b-a)), D = hypot(B[0]-A[0],B[1]-A[1]), T0 = b-a, ac = min(.35,T0/4), x = s-a, d = x <= 0 ? 0 : x >= T0 ? 1 : (x < ac ? x*x/(2*ac) : x > T0-ac ? T0-ac-(T0-x)**2/(2*ac) : x-ac/2)/(T0-ac), k = sv(cl(x/ac))*sv(cl((T0-x)/ac)); const rumo = Math.atan2(B[0]-A[0],B[1]-A[1]); const yaw = yF === undefined ? rumo : rumo+(((yF-rumo+3*PI)%(2*PI))-PI)*passo01(s,b-.35,b+.25); return [{ x: mix(A[0],B[0],d), z: mix(A[1],B[1],d), yaw },passa(SOLTA,andando(d*D,1,2.0),k),k]; };
export const POSE = { relogio: { me: [-.30,2.42,.62], md: [.10,2.52,.66], cab: [.30,.12,0], olhar: [-.1,-.55], brilho: .4 } };
// mordida: 0 = mao na cintura, 1 = na boca
export const morde = (s,ini) => sv((s-ini)/.42)*(1-sv((s-ini-.86)/.44));
export const texto2 = (g,tx,x,y,s,cor,o = {}) => { g.save(); g.font = `800 ${s}px Poppins`; g.textAlign = o.al||'center'; g.textBaseline = 'middle'; g.lineJoin = 'round'; g.globalAlpha = o.a ?? 1; if (o.som !== 0) { g.shadowColor = 'rgba(0,0,0,.65)'; g.shadowBlur = s*.25; g.shadowOffsetY = s*.06; } if (o.linha) { g.lineWidth = o.lw||s*.05; g.strokeStyle = o.linha; g.strokeText(tx,x,y); } g.shadowColor = 'transparent'; if (cor) { g.fillStyle = cor; g.fillText(tx,x,y); } g.restore(); };
// sentado numa cadeira de assento em y = h (topo); o quadril sobe conforme o tamanho da pessoa
export const sentado = (n,h,q = {}) => { quem(n); const y = h+.46+CUR(n); return { hip: [0,y,-.02], peito: [0,y+.95,.04], pe: [-.20,.30,.84,0,-.06], pd: [.20,.30,.84,0,.06], ...q }; };
export const cur = n => (quem(n),CUR(n));
// tela cheia de foto, com leve aproximacao
export const cheia = (g,im,u,z0 = 1.02,z1 = 1.10,cx0 = .5,cy0 = .5) => { const z = mix(z0,z1,u), w = W*z, h = H*z; g.drawImage(im,cl(W*.5-w*cx0,W-w,0),cl(H*.5-h*cy0,H-h,0),w,h); };
