// Detector de colisoes. Vale para qualquer episodio, sem configurar nada: olha a cena que o quadro montou,
// acha sozinho os personagens (tudo que veio de pessoa()) e mede quanto cada parte do corpo entra
// 1) em qualquer objeto visivel da cena, 2) em outro personagem, 3) no proprio corpo.
//
// O corpo vira uma fila de bolas que cabem DENTRO da pele de verdade, tiradas da malha do quadro.
// Se um objeto entra numa bola, ele entrou no corpo.
//
// Ajustes opcionais, no cenas.js do episodio:
//   export { X, S }                 nomes no relatorio (X = personagens, S = objetos)
//   export const contatos = [{ quem: 'k.tronco', com: 'cadeira', ate: .15, de: 0, a: 300 }]
//                                   contato que e de proposito: ate essa fundura, nesses quadros (de/a opcionais)
//   objeto.userData.semColisao = 1  fumaca, luz, respingo: coisa sem corpo
import { T, V, cam } from './motor.js';
const { min, max, sqrt, abs, floor } = Math;
const FOLGA = .05, FOLGA_PROPRIA = .06, FOLGA_AGARRA = .12, GROSSO = .6, LADO = ['E','D'];

// ---- partes do corpo -> bolas [x,y,z,raio] no mundo
const pontos = m => { const p = m.geometry.attributes.position, dr = m.geometry.drawRange, ix = m.geometry.index; let n = p.count; if (ix && dr.count !== Infinity) { n = 0; for (let i = 0; i < dr.count; i++) n = max(n,ix.getX(i)+1); } const o = new Float32Array(n*3), v = V(); for (let i = 0; i < n; i++) v.fromBufferAttribute(p,i).applyMatrix4(m.matrixWorld).toArray(o,i*3); return o; };
const raio = (P,x,y,z,passo = 1) => { let d = Infinity; for (let i = 0; i < P.length; i += 3*passo) { const a = P[i]-x, b = P[i+1]-y, c = P[i+2]-z; d = min(d,a*a+b*b+c*c); } return sqrt(d); };
function bolas(m, de, ate, quantas, largo) { const P = pontos(m), { nr, ns } = m.userData, W = ns+1, o = [];
  for (let q = 0; q < quantas; q++) { const i = Math.round((de+(ate-de)*(q+.5)/quantas)*(nr-1)), c = [0,0,0]; for (let j = 0; j < ns; j++) for (let k = 0; k < 3; k++) c[k] += P[(i*W+j)*3+k]/ns;
    const L = [c]; if (largo) for (let a = 0; a < 8; a++) { const k = (i*W+floor(a*ns/8))*3; L.push(c.map((x,n) => x+(P[k+n]-x)*.5)); }
    for (const b of L) { const r = raio(P,...b); if (r > .025) o.push([...b,r]); } } return o; }
function partes(g) { const o = g.o, L = [], poe = (nome,b) => L.push({ nome, b });
  poe('cabeca',bolas(o.rosto,.04,.96,10,1)); poe('tronco',bolas(o.tronco,.04,.92,12,1)); poe('quadril',bolas(o.quadril,.15,.85,4,1));
  LADO.forEach((l,i) => { poe('braco'+l,bolas(o.bra[i],.06,.46,6)); poe('antebraco'+l,bolas(o.bra[i],.52,.78,5)); poe('pulso'+l,bolas(o.bra[i],.78,.95,4)); poe('coxa'+l,bolas(o.pern[i],.06,.47,7)); poe('canela'+l,bolas(o.pern[i],.52,.94,8)); poe('pe'+l,bolas(o.pes[i].children[0],.1,.9,6));
    const m = o.maos[i].children[0], P = pontos(m); poe('mao'+l,[.05,.10,.15].map(z => { const c = V(0,-.008,z).applyMatrix4(m.matrixWorld).toArray(); return [...c,raio(P,...c,3)]; }).filter(b => b[3] > .025)); });
  for (const p of L) p.cx = caixaDe(p.b); return L; }
const caixaDe = b => { const c = [Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity]; for (const q of b) for (let k = 0; k < 3; k++) { c[k] = min(c[k],q[k]-q[3]); c[k+3] = max(c[k+3],q[k]+q[3]); } return c; };
const toca = (a,b,i = 0) => a[0] < b[i+3] && a[3] > b[i] && a[1] < b[i+4] && a[4] > b[i+1] && a[2] < b[i+5] && a[5] > b[i+2];

// ---- objetos -> caixas e triangulos no mundo, guardados enquanto o objeto nao muda
const guarda = new WeakMap(), m4 = new T.Matrix4(), v3 = V();
function solido(m) { const p = m.geometry.attributes.position, ix = m.geometry.index, dr = m.geometry.drawRange, n = m.isInstancedMesh ? m.count : 1, ch = m.matrixWorld.elements.join()+'|'+p.version+'|'+(ix ? ix.version : 0)+'|'+dr.start+'|'+dr.count+'|'+n+'|'+(m.instanceMatrix?.version ?? 0); let s = guarda.get(m); if (s?.ch === ch) return s;
  let lo = s?.lo; if (!lo || s.vp !== p.version) { lo = new T.Box3().setFromBufferAttribute(p); }
  s = { ch, lo, vp: p.version, n, cx: new Float32Array(n*6), tri: new Map(), mat: i => { if (!m.isInstancedMesh) return m4.copy(m.matrixWorld); m.getMatrixAt(i,m4); return m4.premultiply(m.matrixWorld); } };
  const b = new T.Box3(); for (let i = 0; i < n; i++) { b.copy(lo).applyMatrix4(s.mat(i)); b.min.toArray(s.cx,i*6); b.max.toArray(s.cx,i*6+3); }
  s.tris = i => { let t = s.tri.get(i); if (t) return t; const M = s.mat(i), ini = dr.start, fim = min(ix ? ix.count : p.count,dr.start+dr.count); t = new Float32Array(max(0,fim-ini)*3); for (let k = ini; k < fim; k++) v3.fromBufferAttribute(p,ix ? ix.getX(k) : k).applyMatrix4(M).toArray(t,(k-ini)*3); s.tri.set(i,t); return t; };
  guarda.set(m,s); return s; }
// distancia ao quadrado de um ponto a um triangulo (Ericson)
function d2tri(px,py,pz,t,i) { const ax = t[i], ay = t[i+1], az = t[i+2], ux = t[i+3]-ax, uy = t[i+4]-ay, uz = t[i+5]-az, wx = t[i+6]-ax, wy = t[i+7]-ay, wz = t[i+8]-az, x = px-ax, y = py-ay, z = pz-az, d1 = ux*x+uy*y+uz*z, d2 = wx*x+wy*y+wz*z, D = (a,b) => { const p = x-a*ux-b*wx, q = y-a*uy-b*wy, r = z-a*uz-b*wz; return p*p+q*q+r*r; };
  if (d1 <= 0 && d2 <= 0) return D(0,0); const uu = ux*ux+uy*uy+uz*uz, uw = ux*wx+uy*wy+uz*wz, ww = wx*wx+wy*wy+wz*wz, d3 = d1-uu, d4 = d2-uw; if (d3 >= 0 && d4 <= d3) return D(1,0); const vc = d1*d4-d3*d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return D(d1/(d1-d3),0);
  const d5 = d1-uw, d6 = d2-ww; if (d6 >= 0 && d5 <= d6) return D(0,1); const vb = d5*d2-d1*d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return D(0,d2/(d2-d6)); const va = d3*d6-d5*d4; if (va <= 0 && d4-d3 >= 0 && d5-d6 >= 0) { const w = (d4-d3)/((d4-d3)+(d5-d6)); return D(1-w,w); }
  const s = va+vb+vc; return s ? D(vb/s,vc/s) : D(0,0); }
// dentro de malha fechada: um raio torto cruza a casca um numero impar de vezes para os DOIS lados
const RX = .3713, RY = .8147, RZ = .4451;
function dentro(px,py,pz,t) { let a = 0, b = 0; for (let i = 0; i < t.length; i += 9) { const ux = t[i+3]-t[i], uy = t[i+4]-t[i+1], uz = t[i+5]-t[i+2], wx = t[i+6]-t[i], wy = t[i+7]-t[i+1], wz = t[i+8]-t[i+2], hx = RY*wz-RZ*wy, hy = RZ*wx-RX*wz, hz = RX*wy-RY*wx, de = ux*hx+uy*hy+uz*hz; if (abs(de) < 1e-12) continue; const x = px-t[i], y = py-t[i+1], z = pz-t[i+2], u = (x*hx+y*hy+z*hz)/de; if (u < 0 || u > 1) continue; const qx = y*uz-z*uy, qy = z*ux-x*uz, qz = x*uy-y*ux, w = (RX*qx+RY*qy+RZ*qz)/de; if (w < 0 || u+w > 1) continue; if ((wx*qx+wy*qy+wz*qz)/de > 0) a++; else b++; } return a%2 === 1 && b%2 === 1; }
// quanto a bola entra no objeto: negativo = longe
function fundo(b, t) { const [x,y,z,r] = b; let d = Infinity; for (let i = 0; i < t.length; i += 9) { const l = sqrt(d); if (min(t[i],t[i+3],t[i+6])-x > l || x-max(t[i],t[i+3],t[i+6]) > l || min(t[i+1],t[i+4],t[i+7])-y > l || y-max(t[i+1],t[i+4],t[i+7]) > l || min(t[i+2],t[i+5],t[i+8])-z > l || z-max(t[i+2],t[i+5],t[i+8]) > l) continue; d = min(d,d2tri(x,y,z,t,i)); } d = sqrt(d); return dentro(x,y,z,t) ? r+d : r-d; }

// ---- nomes
let nomes = new Map(); const batiza = (o,n) => { if (o?.isObject3D) nomes.set(o,n); else if (Array.isArray(o)) o.forEach((q,i) => batiza(q,n+i)); };
const nomeDe = m => { for (let o = m; o; o = o.parent) { const n = nomes.get(o)||o.name; if (n) return n; } const c = m.material?.uniforms?.cor?.value; return 'sem-nome'+(c?.x === undefined ? '' : '-#'+new T.Color(c.x,c.y,c.z).getHexString()); };
const naTela = b => { const p = V(b[0],b[1],b[2]).project(cam); return p.z < 1 && p.z > -1 && abs(p.x) < 1.05 && abs(p.y) < 1.05; };

// ---- pares que contam
const ehMao = p => /^(mao|pulso)/.test(p), semLado = p => p.replace(/[ED]$/,''), lado = p => p.at(-1), MEMBRO = /^(braco|antebraco|coxa|canela|pe)/;
function folgaCorpo(a, b) { if (ehMao(a) && ehMao(b)) return Infinity; if (ehMao(a) && MEMBRO.test(b) || ehMao(b) && MEMBRO.test(a)) return FOLGA_AGARRA; return FOLGA; }
// no proprio corpo so conta parte que nao e vizinha da outra
function conferePropria(a, b) { const A = ehMao(a) ? 'mao' : semLado(a), B = ehMao(b) ? 'mao' : semLado(b), par = (x,y) => A === x && B === y || A === y && B === x; for (const x of ['mao','antebraco']) for (const y of ['cabeca','tronco','quadril','coxa','canela']) if (par(x,y)) return true; for (const x of ['canela','pe']) for (const y of ['cabeca','tronco']) if (par(x,y)) return true;
  if (lado(a) === lado(b)) return false; return par('canela','canela') || par('canela','pe') || par('pe','pe') || par('canela','coxa') || par('antebraco','antebraco') || par('mao','antebraco') || par('mao','braco') || par('antebraco','braco'); }
function entreCorpos(P, Q) { let m = -9, onde; for (const a of P.b) for (const b of Q.b) { const d = a[3]+b[3]-Math.hypot(a[0]-b[0],a[1]-b[1],a[2]-b[2]); if (d > m) { m = d; onde = a; } } return [m,onde]; }

function examina(cena) { cena.updateMatrixWorld(true); cam.updateMatrixWorld(); const gente = [], coisas = [];
  const anda = (o) => { if (!o.visible || o.userData.semColisao) return; if (o.o?.rosto && o.o?.tronco && o.jb) { gente.push(o); return; } if (o.isMesh && o.geometry?.attributes.position && o.material.side !== T.BackSide) coisas.push(o); o.children.forEach(anda); }; anda(cena);
  const L = [], corpos = gente.map((g,i) => ({ n: nomes.get(g)||g.name||'personagem'+(i+1), p: partes(g) })), soma = (quem,com,f,b) => L.push({ quem, com, f, tela: naTela(b), em: b.slice(0,3).map(x => +x.toFixed(2)) });
  for (const c of corpos) c.cx = c.p.reduce((a,p) => a.map((x,k) => k < 3 ? min(x,p.cx[k]) : max(x,p.cx[k])),[Infinity,Infinity,Infinity,-Infinity,-Infinity,-Infinity]);
  for (const m of coisas) { const s = solido(m); let nome; for (let i = 0; i < s.n; i++) for (const c of corpos) { if (!toca(c.cx,s.cx,i*6)) continue; const k = i*6, tam = [0,1,2].map(q => s.cx[k+q+3]-s.cx[k+q]).sort((a,b) => a-b); if (tam[2] < .02) continue;
    for (const p of c.p) { if (!toca(p.cx,s.cx,k)) continue; if (ehMao(p.nome) && finoNaMao(s,m,i)) continue; let pior = -9, on; for (const b of p.b) { if (!toca([b[0]-b[3],b[1]-b[3],b[2]-b[3],b[0]+b[3],b[1]+b[3],b[2]+b[3]],s.cx,k)) continue; const f = fundo(b,s.tris(i)); if (f > pior) { pior = f; on = b; } } if (pior > FOLGA) soma(c.n+'.'+p.nome,nome ??= nomeDe(m),pior,on); } } }
  corpos.forEach((c,i) => { for (let j = i+1; j < corpos.length; j++) { const e = corpos[j]; if (!toca(c.cx,e.cx)) continue; for (const p of c.p) for (const q of e.p) if (toca(p.cx,q.cx)) { const [f,on] = entreCorpos(p,q); if (f > folgaCorpo(p.nome,q.nome)) soma(c.n+'.'+p.nome,e.n+'.'+q.nome,f,on); } }
    c.p.forEach((p,a) => { for (let b = a+1; b < c.p.length; b++) { const q = c.p[b]; if (!conferePropria(p.nome,q.nome) || !toca(p.cx,q.cx)) continue; const [f,on] = entreCorpos(p,q); if (f > FOLGA_PROPRIA) soma(c.n+'.'+p.nome,c.n+'.'+q.nome,f,on); } }); });
  return { gente: gente.length, L }; }
// a mao pode agarrar coisa fina (corda, cabo, copo); parede e movel nao. Mede no espaco do objeto, senao corda inclinada parece grossa
function finoNaMao(s, m, i) { if (m.userData.rad) return true; const e = new T.Matrix4().copy(s.mat(i)).elements, t = s.lo.getSize(V()), d = [t.x*Math.hypot(e[0],e[1],e[2]),t.y*Math.hypot(e[4],e[5],e[6]),t.z*Math.hypot(e[8],e[9],e[10])].sort((a,b) => a-b); return d[1] < GROSSO; }

const casa = (nome, filtro) => !filtro || nome === filtro || nome.startsWith(filtro+'.') || semLado(nome) === filtro;
const permitido = (c, f, lista) => lista.some(r => f >= (r.de ?? 0) && f <= (r.a ?? Infinity) && c.f <= (r.ate ?? Infinity) && (casa(c.quem,r.quem) && casa(c.com,r.com) || casa(c.com,r.quem) && casa(c.quem,r.com)));
// Monta o quadro f pelo caminho normal do episodio (quadro -> desenhar), sem pintar, e devolve as colisoes
export function colisoes(E, f) { const vistas = [], pinta = HTMLCanvasElement.prototype.toDataURL, sem = globalThis.SEM_IMG; if (!nomes.size) { for (const [k,o] of Object.entries(E.S||{})) batiza(o,k); for (const [k,o] of Object.entries(E.X||{})) batiza(o,k); }
  globalThis.SEM_IMG = 1; globalThis.VIGIA = c => vistas.push(examina(c)); HTMLCanvasElement.prototype.toDataURL = () => ','; try { E.quadro(f); } finally { globalThis.SEM_IMG = sem; globalThis.VIGIA = null; HTMLCanvasElement.prototype.toDataURL = pinta; }
  if (!vistas.length) throw Error('o detector de colisoes nao viu a cena do quadro '+f+': quadro() tem que chamar desenhar() do motor.js');
  return { gente: max(...vistas.map(v => v.gente)), L: vistas.flatMap(v => v.L).filter(c => !permitido(c,f,E.contatos||[])) }; }
