// Atuacao: gestos, cabeca e corpo guiados pela voz. O pz (nucleo.js) chama atua() para cada personagem em cada quadro.
// Cada pedaco de legenda vira um gesto (escolhido pelas palavras), que chega um pouco antes da palavra, passa do ponto e volta,
// bate junto com as silabas fortes e descansa quando a fala acaba. Quem escuta muda o peso do corpo, pisca e concorda.
// So mexe em mao livre: mao que segura algo, empurra ou anda fica como a cena mandou. Na pose: solto: 1 libera as maos a
// partir de onde estao; solto: 2 libera e descansa os bracos ao lado do corpo; solto: -1 nao mexe em nada.
import { T, V, mix, cl, sv, rnd } from './motor.js'; import * as P from './corpo.js'; import tempo from './tempo.js';
const { sin, cos, exp, abs, max, min, floor, hypot } = Math, VOZ = { l: ['l','v'], k: ['k'], d: ['d'], m: ['m'], i: ['i'] };
// tamanho do gesto, forca das batidas, cabeca, frequencia de gesto (0 a 1)
const JEITO = { k: [.62,.35,.55,.62], l: [1,1,1,1], d: [1.16,1.5,1.35,1], m: [.92,.9,1,.95], i: [.95,.8,.75,.9] };
// mola: sai de 0, chega em 1 passando um pouco do ponto, sem comecar de repente
const mola = (x,w = 13,z = .66) => { if (x <= 0) return 0; const d = w*Math.sqrt(1-z*z); return 1-exp(-z*w*x)*(cos(d*x)+z*w/d*sin(d*x)); }, sino = (x,l) => exp(-(x*x)/(l*l));
const hash = s => [...s].reduce((a,c) => (a*31+c.charCodeAt(0))%99991,7), pal = P.pal, mis = (a,b,k) => a.map((x,i) => mix(x,b[i],k)), so = (a,b) => a.map((x,i) => x+b[i]);
const DESC = { m: [.50,1.60,.13], q: null, f: .42 }, ABRE = { i: .14, m: .05, k: .03 }; // braco descansado; quem tem roupa larga descansa com o braco mais aberto
const FR = {}; // frases de cada um, com as silabas fortes
const lista = n => tempo.leg.filter(l => (VOZ[n]||[]).includes(l[3])).flatMap(([tx,a,b,q]) => { // frase comprida vira dois ou tres gestos, trocando no espaco entre palavras
  const m = min(3,Math.round((b-a)/1.25)); if (m < 2) return [[tx,a,b,q]]; const w = tx.split(' '), o = []; let u = 0, c = 0; for (let i = 0; i < m; i++) { const de = c; let s = ''; while (u < w.length && (i === m-1 || c+w[u].length/2 < tx.length*(i+1)/m)) { s += w[u]+' '; c += w[u].length+1; u++; } if (s) o.push([s,mix(a,b,de/(tx.length+1)),mix(a,b,c/(tx.length+1)),q]); } return o; });
const frases = n => { if (FR[n]) return FR[n]; return FR[n] = lista(n).map(([tx,a,b,q],ix) => { const e = tempo.env[q], ac = [], r = rnd(hash(tx)+ix*13); let pk = 0; for (let f = floor(a*60); f < b*60; f++) pk = max(pk,e[f]||0); for (let f = floor(a*60)+3; f < b*60-3; f++) { const x = e[f]||0; if (x > .52*pk && x >= max(e[f-1]||0,e[f-2]||0,e[f-3]||0) && x > max(e[f+1]||0,e[f+2]||0) && (!ac.length || f/60-ac.at(-1)[0] > .30)) ac.push([f/60,.55+.45*x/pk]); }
  return { a, b, ac, cab: [(r()-.5)*.14,(r()-.5)*.24,(r()-.5)*.24], inc: (r()-.5)*.30, gir: (r()-.5)*.30, qx: (r()-.5)*.11, fz: .03+.05*r() }; }); };
let OUT; const outras = () => OUT ??= tempo.leg.filter(l => l[3] !== 'kp');
const PENSA = {}; const pensa = () => PENSA.k ??= tempo.leg.filter(l => l[3] === 'kp').map(l => { const r = rnd(hash(l[0])); return { a: l[1], b: l[2], cab: [(r()-.4)*.12,(r()-.5)*.22,(r()-.5)*.18], ol: (r()-.5)*.5 }; });

// ---- trilha de gestos gravada de gente de verdade (gestos.py): 36 numeros por quadro, 30 quadros por segundo
const GJ = await (await fetch('gestos.json')).json(), GB = new Int16Array(await (await fetch('gestos.bin')).arrayBuffer()), NC = GJ.c, NF = GJ.n;
const trilha = (n, r) => { const q = GJ.q[n]; let x = (q === undefined ? r+hash(n)%97*3.1 : r)*GJ.fps; if (q === undefined) x %= NF-4; x = cl(x,0,NF-2); const i = floor(x), t = x-i, b = (q ?? GJ.q.x)*NF, o = new Float64Array(NC), at = k => (b+cl(i+k,0,NF-1))*NC, p0 = at(-1), p1 = at(0), p2 = at(1), p3 = at(2); for (let c = 0; c < NC; c++) { const A = GB[p0+c], B = GB[p1+c], C = GB[p2+c], D = GB[p3+c]; o[c] = (B+.5*t*(C-A+t*(2*A-5*B+4*C-D+t*(3*(B-C)+D-A))))/8000; } return o; };
const TAM = { k: .66, l: 1, d: 1.12, m: .96, i: .92 }, PEND = [.20,-.955,.10]; // tamanho do gesto; braco pendurado
const un = a => { const l = hypot(...a)||1; return a.map(x => x/l); };
// mao nao entra na barriga nem no rosto: empurra para fora de um tronco oval e da cabeca
const foraTronco = (m, pe, hy, c) => { const dx = m[0]-pe[0], dz = m[2]-pe[2]-.02, y = m[1]; if (y < pe[1]+.28 && y > hy-.62) { const rx = .37*c.om+.17+c.fol*.10, rz = .27+c.ba*.22+c.fol*.10+.17, e = hypot(dx/rx,dz/rz); if (e < 1) { const k = 1/max(e,.05); if (dz > -.05 && abs(dx) < rx*.8) m[2] = pe[2]+.02+rz*Math.sqrt(max(0,1-(dx/rx)**2)); else { m[0] = pe[0]+dx*k; m[2] = pe[2]+.02+dz*k; } } } const cy = pe[1]+.95, d = [m[0]-pe[0],m[1]-cy,m[2]-pe[2]-.08], R = .82*c.kc/1.2, L = hypot(...d); if (L < R) { const k = R/max(L,.1); m[0] = pe[0]+d[0]*k; m[1] = cy+d[1]*k; m[2] = pe[2]+.08+d[2]*k; } return m; };
// r = tempo do video; p = pose ja montada (numeros). Devolve a pose com a atuacao por cima
export function atua(n, r, p, solto, livre, v = 1, corpo = { om: 1, ba: 0, fol: 0, kc: 1.2, brl: 1 }) {
  if (solto === -1 || v <= 0) return p; const J = JEITO[n]||[.9,.9,.9,.8], [,B,CB] = J, F = frases(n), g = trilha(n,r), A = TAM[n]||.95;
  let cab = [g[24]*CB,g[25]*CB*.9,g[26]*CB], gir = g[27]*CB, omb = g[28]*CB*.8, quad = g[29]*.6, pei = [g[30]*1.3*CB,g[31]*.8*CB,g[32]*1.3*CB], qx = g[33]*1.2*CB, sobr = 0, fala = 0;
  // a cabeca marca de leve as silabas fortes; a sobrancelha sobe junto
  for (const h of F) { if (r < h.a-.3) break; if (r > h.b+.9) continue; const k = sv((r-h.a+.3)/.35)*(1-sv((r-h.b-.1)/.7)); fala = max(fala,k); cab = so(cab,h.cab.map(z => z*CB*k*.8)); for (const [t,z] of h.ac) { const d = sino(r-t-.03,.10), s = sino(r-t+.14,.10); cab[0] += .055*z*(d-.35*s)*CB*B**.5; pei[2] += .012*z*d; sobr += .34*z*sino(r-t,.16); } }
  let ol = 0, pis = 0; if (n === 'k') for (const h of pensa()) if (r > h.a-.1 && r < h.b+.5) { const k = mola(r-h.a+.1,9,.8)*(1-sv((r-h.b)/.45)); cab = so(cab,h.cab.map(z => z*k*.8)); ol += h.ol*k*sv(cl((h.b-r)/.3+.2)); pis = max(pis,sin(Math.PI*cl((r-h.b+.12)/.22))); }
  const ouve = 1-cl(fala*3); if (ouve > 0) for (const l of outras()) { if ((VOZ[n]||[]).includes(l[3]) || r < l[1] || r > l[2]+1.2) continue; const q = rnd(hash(l[0]+n)), x = r-l[2]+.15; if (q() < (n === 'k' ? .3 : .55) && x > 0) cab[0] += ouve*.09*CB*(sino(x-.18,.12)-.4*sino(x-.02,.09)+.6*sino(x-.56,.12)); pis = max(pis,ouve*sin(Math.PI*cl((r-l[1]-.25)/.20))); sobr += ouve*.25*CB*sino(r-l[1]-.35,.25); }
  // quem ja esta com a cabeca bem virada pela cena se mexe menos, para nao passar do ponto
  const o = { ...p }, lim = (x,m) => m*Math.tanh(x/m); o.cab = [p.cab[0]+lim(cab[0],.32)*v,p.cab[1]+lim(cab[1],.42)*v,p.cab[2]+lim(cab[2],.24)*v];
  o.hip = so(p.hip,[lim(qx,.14)*v,0,0]); o.peito = so(p.peito,[lim(pei[0]+qx*.6,.16)*v,lim(pei[1],.05)*v,lim(pei[2],.14)*v]); o.incl = (+p.incl)+qx*.9*v; o.omb = (+p.omb)+lim(omb,.16)*v; o.giro = (+p.giro)+lim(gir,.38)*v; o.quad = (+p.quad)+lim(quad,.18)*v; o.sobr = so(p.sobr,[sobr*CB*v,0]); if (ol) o.olhar = so(p.olhar,[ol*v,0]); if (pis > 0) o.lid = mix(+p.lid,1,pis*.95);
  const AL = 1.035*corpo.brl, gi = +o.giro, SX = .3*corpo.om;
  [['me','re','fe','poe',0,-1],['md','rd','fd','pod',12,1]].forEach(([a,b,c,e,j,l],i) => { const w0 = livre[i]; if (w0 <= 0) return; const q = [0,1,2].map(k => mix(PEND[k]*(k ? 1 : l),g[j+k],A*v)), sobe = sv((q[1]+.86)/.30); // sobe: 0 = braco descansado, 1 = gesto
    const m = foraTronco([o.peito[0]+l*SX*cos(gi)+q[0]*AL,o.peito[1]-.06+q[1]*AL,o.peito[2]-l*SX*sin(gi)+q[2]*AL],o.peito,p.hip[1],corpo), w = w0*(solto === 1 ? sobe : 1); if (w <= 0) return;
    o[a] = mis(p[a],m,w); const dedo = un([g[j+3],g[j+4],g[j+5]]), costa = un([g[j+6],g[j+7],g[j+8]]); if (!p[b]) { o[b] = pal(dedo,costa); o['_'+b] = w*.9; } const cot = un([g[j+9]+l*.42,g[j+10]-.10,g[j+11]-.05]), po0 = [l*.45,-.5,-.95]; if (!p[e]) o[e] = mis(po0,cot,w*.85);
    if (w > .5) { const x = .5+.5*sin(r*1.7+i*2+hash(n)), ab = mix(.44,.16+.10*x,sobe*(n === 'k' ? .75 : 1)); o[c] = [ab*.8,ab]; } });
  return o; }
export const falando = (n,r) => frases(n).some(h => r >= h.a && r <= h.b);
