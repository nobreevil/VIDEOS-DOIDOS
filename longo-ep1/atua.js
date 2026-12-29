// Atuacao: gestos, cabeca e corpo de quem fala e de quem escuta. O pz (nucleo.js) chama atua() para cada personagem em cada quadro.
// Regra de ator: braco descansa ao lado do corpo. A mao so sobe quando a fala pede (tabela GESTO), chega junto com a silaba forte,
// segura um instante e desce. Fora disso so existe respiracao, troca de peso, cabeca e olhos.
// So mexe em mao livre: mao que segura algo, empurra ou anda fica como a cena mandou. Na pose: solto: 1 libera as maos a
// partir de onde estao; solto: 2 libera e descansa os bracos ao lado do corpo; solto: -1 nao mexe em nada; calmo: 0 a 1 diminui tudo.
import { T, V, mix, cl, sv, rnd } from './motor.js'; import * as P from './corpo.js'; import tempo from './tempo.js';
const { sin, cos, exp, abs, max, min, floor, hypot } = Math, VOZ = { l: ['l','v'], k: ['k'], d: ['d'], m: ['m'], i: ['i'] };
// tamanho do gesto, forca das batidas, cabeca, frequencia de gesto (0 a 1)
const JEITO = { k: [.62,.35,.55,.62], l: [1,1,1,1], d: [1.16,1.5,1.35,1], m: [.92,.9,1,.95], i: [.95,.8,.75,.9] };
// mola: sai de 0, chega em 1 passando um pouco do ponto, sem comecar de repente
const mola = (x,w = 13,z = .66) => { if (x <= 0) return 0; const d = w*Math.sqrt(1-z*z); return 1-exp(-z*w*x)*(cos(d*x)+z*w/d*sin(d*x)); }, sino = (x,l) => exp(-(x*x)/(l*l));
const hash = s => [...s].reduce((a,c) => (a*31+c.charCodeAt(0))%99991,7), pal = P.pal, mis = (a,b,k) => a.map((x,i) => mix(x,b[i],k)), so = (a,b) => a.map((x,i) => x+b[i]);
const FR = {}; // frases de cada um, com as silabas fortes
const lista = n => tempo.leg.filter(l => (VOZ[n]||[]).includes(l[3])).flatMap(([tx,a,b,q]) => { // frase comprida vira dois ou tres gestos, trocando no espaco entre palavras
  const m = min(3,Math.round((b-a)/1.25)); if (m < 2) return [[tx,a,b,q]]; const w = tx.split(' '), o = []; let u = 0, c = 0; for (let i = 0; i < m; i++) { const de = c; let s = ''; while (u < w.length && (i === m-1 || c+w[u].length/2 < tx.length*(i+1)/m)) { s += w[u]+' '; c += w[u].length+1; u++; } if (s) o.push([s,mix(a,b,de/(tx.length+1)),mix(a,b,c/(tx.length+1)),q]); } return o; });
const FD = {}; const falasDe = n => FD[n] ??= tempo.leg.filter(l => (VOZ[n]||[]).includes(l[3])).map(([tx,a,b],i) => { const r = rnd(hash(tx)+i*13), z = (m) => (r() < .5 ? -1 : 1)*(.45+.55*r())*m; return { a, b, cab: [z(.030),z(.075),z(.055)] }; });
const frases = n => { if (FR[n]) return FR[n]; return FR[n] = lista(n).map(([tx,a,b,q],ix) => { const e = tempo.env[q], ac = [], r = rnd(hash(tx)+ix*13); let pk = 0; for (let f = floor(a*60); f < b*60; f++) pk = max(pk,e[f]||0); for (let f = floor(a*60)+3; f < b*60-3; f++) { const x = e[f]||0; if (x > .52*pk && x >= max(e[f-1]||0,e[f-2]||0,e[f-3]||0) && x > max(e[f+1]||0,e[f+2]||0) && (!ac.length || f/60-ac.at(-1)[0] > .30)) ac.push([f/60,.55+.45*x/pk]); }
  const fo = []; for (const x of [...ac].sort((p,q) => q[1]-p[1])) if (fo.every(y => abs(y[0]-x[0]) > .95) && x[0]-a > .08) fo.push(x);   // so as silabas mais fortes ganham aceno
  return { a, b, ac, fo, inc: (r()-.5)*.30, gir: (r()-.5)*.30, qx: (r()-.5)*.11, fz: .03+.05*r() }; }); };
let OUT; const outras = () => OUT ??= tempo.leg.filter(l => l[3] !== 'kp');
const PENSA = {}; const pensa = () => PENSA.k ??= tempo.leg.filter(l => l[3] === 'kp').map(l => { const r = rnd(hash(l[0])); return { a: l[1], b: l[2], cab: [(r()-.4)*.12,(r()-.5)*.22,(r()-.5)*.18], ol: (r()-.5)*.5, pi: r() < .22 }; });

// ---- gestos: q = mao a partir do ombro (x para fora, y para cima, z para a frente; 1 = braco esticado), d = para onde vao os dedos,
// c = para onde vai a costa da mao, f = dedos [indicador, outros], m = quais maos (d direita, e esquerda, a as duas), om = ombros sobem
const TIPO = {
  oferece: { q: [.16,-.60,.56], d: [.35,.10,1], c: [.15,-1,.10], f: [.12,.22], m: 'd' },
  duvida:  { q: [.34,-.58,.46], d: [.75,.10,.75], c: [.10,-1,.05], f: [.10,.20], m: 'a', om: 1 },
  eu:      { q: [-.12,-.36,.55], d: [-1,.28,.12], c: [.10,.15,1], f: [.10,.16], m: 'd' },
  voce:    { q: [-.02,-.36,.74], d: [-.05,.12,1], c: [.10,-.85,.10], f: [.06,.34], m: 'd' },
  chega:   { q: [.02,-.46,.64], d: [-.35,.10,1], c: [0,1,.10], f: [.06,.10], m: 'a' },
  mostra:  { q: [.10,-.30,.62], d: [-.10,.85,.55], c: [.05,-.55,1], f: [.05,.10], m: 'd' },
  coracao: { q: [.00,-.43,.62], d: [-1,.32,.10], c: [.05,.10,1], f: [.12,.18], m: 'd' },
  juntas:  { q: [-.17,-.57,.64], d: [-.75,.20,.60], c: [.30,.55,.80], f: [.30,.42], m: 'a' },
  ombros:  { q: [.10,-.93,.16], d: [.15,-.80,.60], c: [.8,.2,-.2], f: [.2,.3], m: 'a', om: 1 }
};
// comeco da fala -> [gesto, em que ponto da frase cai (0 a 1), mao]
const GESTO = [
  ['como é que eu vim','duvida',.35],['a gente se conhece','duvida',.75],['Desculpa... a gente','voce',.72],
  ['Esse é','oferece',.5],['Cara, eu inventei','eu',.35],['de mão secreto','oferece',.4],['É difícil','voce',.7],['Como é que você sabia','duvida',.45],['Ele lê MENTES','oferece',.55,'e'],
  ['Eu preciso te mostrar','eu',.12],['Eu tenho oito fotos','duvida',.75],['Quem é você?','voce',.7],
  ['Prazer, eu sou','eu',.55],['Você é aluno novo','voce',.2],['Agora me conta','voce',.4],
  ['Você me salvou do ônibus','eu',.35],['eu te esqueci','eu',.15],['Era VOCÊ','voce',.35],['Ah, então é fácil','juntas',.6],['Eu escrevo','oferece',.4],['Eu gravo','oferece',.4,'e'],
  ['Eu achei que esse','eu',.15],['E se alguém','duvida',.5],['Então não me salva','chega',.35],['Por quê?','duvida',.4],['Você não liga','voce',.2],['Ei! Isso não é','chega',.55],
  ['Oi! O moço','oferece',.6],['De novo?','duvida',.35],['Senta, menino','oferece',.25],['Não sei por quê','duvida',.3],['Come mais','oferece',.3],['Eu tenho um filho','coracao',.4],['E a sua mãe','voce',.35],
  ['Mas ela faz comida','oferece',.4],['O coração, não','coracao',.35],['O CORAÇÃO','coracao',.35],['Então por que','duvida',.35],['Quem tava','duvida',.3],['Oito acidentes','oferece',.25],['Isso não é azar','chega',.4],['Tem alguém','juntas',.45],
  ['Todos os acidentes','eu',.8],['Pra você','voce',.4],['Como é ser esquecido','coracao',.75],['Viu?','oferece',.4],['De uma vez','oferece',.35],['Você vai ficar','voce',.2],['Você vai salvar','duvida',.6],['Eles vão','voce',.4],
  ['Opa! Aluno','eu',.8],['Ué. Como','duvida',.55],['Que foto','duvida',.4],['Eu não lembro','duvida',.5],['Por que eu tô','duvida',.35],['O moço do gás! Entra','oferece',.75],['Meu FILHO','oferece',.5],['Um dia, eu','eu',.35],['Seu irmão','eu',.5],
  ['Chutei','ombros',.4],['Não adianta','ombros',.3],['Cada um com','ombros',.3],['É um biscoito','ombros',.4]];
const LG = {}; const gestos = n => LG[n] ??= tempo.leg.filter(l => (VOZ[n]||[]).includes(l[3])).flatMap(([tx,a,b,q]) => { const G = GESTO.find(x => tx.startsWith(x[0])); if (!G) return []; const e = tempo.env[q]; let t = mix(a,b,G[2]), M = 0; const t1 = t; // cai na silaba mais forte perto da palavra
  for (let f = floor((t1-.22)*60); f < (t1+.22)*60; f++) if ((e[f]||0) > M) { M = e[f]; t = f/60; } return [{ g: TIPO[G[1]], t: max(t,a+.12), fim: max(t+.55,min(b-.05,t+1.5)), so: G[3] }]; });
const un = a => { const l = hypot(...a)||1; return a.map(x => x/l); };
const suave = x => { x = cl(x); return x*x*x*(x*(6*x-15)+10); };
const TAM = { k: .80, l: .92, d: 1.06, m: .92, i: .95 };
// mao nao entra na barriga nem no rosto: sai de um ponto perto das costas e cresce aos poucos, sem pular de um lado para o outro
const foraTronco = (m, pe, hy, c) => { const rx = .37*c.om+.17+c.fol*.10, rz = .27+c.ba*.22+c.fol*.10+.17, y = m[1], w = sv((pe[1]+.40-y)/.22)*sv((y-hy+.78)/.22), dx = m[0]-pe[0], dz = m[2]-pe[2]-.02, z0 = -rz*.72; if (w > 0 && hypot(dx/rx,dz/rz) < 1) { const a = dx/rx, b = (dz-z0)/rz, c0 = z0/rz, A = a*a+b*b+1e-6, B = b*c0, C = c0*c0-1, k = (-B+Math.sqrt(B*B-A*C))/A; m[0] += dx*(k-1)*w; m[2] += (dz-z0)*(k-1)*w; }
  const cy = pe[1]+.95, d = [m[0]-pe[0],m[1]-cy,m[2]-pe[2]-.08], R = .82*c.kc/1.2, L = hypot(...d); if (L < R) { const k = R/max(L,.1); m[0] = pe[0]+d[0]*k; m[1] = cy+d[1]*k; m[2] = pe[2]+.08+d[2]*k; } return m; };
// troca de peso: de vez em quando passa o corpo de uma perna para a outra
const passo = (n,r,per,am,sem) => { const x = r/per+hash(n)*.37, i = floor(x), u = suave((x-i)*per/1.1), z = k => (rnd(hash(n)*7+k*31+sem)()-.5)*2*am; return mix(z(i-1),z(i),u); };
// r = tempo do video; p = pose ja montada (numeros). Devolve a pose com a atuacao por cima
export function atua(n, r, p, solto, livre, v = 1, corpo = { om: 1, ba: 0, fol: 0, kc: 1.2, brl: 1 }) {
  if (solto === -1 || v <= 0) return p; const J = JEITO[n]||[.9,.9,.7,.8], [,B,CB] = J, F = frases(n);
  let cab = [passo(n,r,3.4,.035,1)*CB,passo(n,r,4.1,.075,2)*CB,passo(n,r,3.4,.045,3)*CB], qx = passo(n,r,5.3,.050,4), gir = passo(n,r,5.3,.05,5), pei = 0, sobr = 0, fala = 0;
  // a cabeca marca de leve as silabas fortes; a sobrancelha sobe junto
  for (const h of F) { if (r < h.a-.3) break; if (r > h.b+.9) continue; const k = suave((r-h.a+.3)/.45)*(1-suave((r-h.b-.1)/.8)); fala = max(fala,k); for (const [t,z] of h.fo) { const d = sino(r-t-.05,.20), s = sino(r-t+.30,.22); cab[0] += .055*z*(d-.30*s)*CB; pei += .008*z*d; sobr += .34*z*sino(r-t,.22); } }
  // uma posicao de cabeca por fala, trocando devagar: a cabeca nao fica dancando enquanto a pessoa fala
  for (const l of falasDe(n)) { if (r < l.a-.5) break; if (r > l.b+.8) continue; const k = suave((r-l.a+.35)/.75)*(1-suave((r-l.b+.25)/.85)); cab = so(cab,l.cab.map(z => z*CB*k)); }
  let ol = 0, pis = 0; if (n === 'k') for (const h of pensa()) if (r > h.a-.1 && r < h.b+.5) { const k = suave((r-h.a+.1)/.5)*(1-suave((r-h.b)/.5)); cab = so(cab,h.cab.map(z => z*k*.8)); ol += h.ol*k*sv(cl((h.b-r)/.3+.2)); if (h.pi) pis = max(pis,sin(Math.PI*cl((r-h.b+.12)/.22))); }
  const ouve = 1-cl(fala*3); if (ouve > 0) for (const l of outras()) { if ((VOZ[n]||[]).includes(l[3]) || r < l[1] || r > l[2]+1.2) continue; const q = rnd(hash(l[0]+n)), x = r-l[2]+.15; if (q() < (n === 'k' ? .3 : .55) && x > 0) cab[0] += ouve*.08*CB*(sino(x-.18,.12)-.4*sino(x-.02,.09)+.6*sino(x-.56,.12)); if (q() < .2) pis = max(pis,ouve*sin(Math.PI*cl((r-l[1]-.25)/.20))); sobr += ouve*.25*CB*sino(r-l[1]-.35,.25); }
  // maos: descanso + gestos da tabela
  const M = [{ k: 0 },{ k: 0 }]; let ombro = 0; for (const h of gestos(n)) { if (r < h.t-.7 || r > h.fim+.9) continue; const G = h.g, dir = h.so || (G.m === 'd' ? 'd' : G.m); [0,1].forEach(i => { if (dir === (i ? 'e' : 'd')) return; const at = dir === 'a' && !i ? .06 : 0, sb = suave((r-h.t+.48-at)/.46), k = sb*(1-suave((r-h.fim-at)/.70)); if (k <= 0) return; const m = M[i], ar = sin(Math.PI*sb)*(sb < 1 ? 1 : 0); let bat = 0; for (const f of F) for (const [t,z] of f.ac) if (t > h.t+.2 && t < h.fim) bat += z*(sino(r-t-.02,.09)-.5*sino(r-t+.12,.09)); const z = { q: so(G.q,[.10*ar,-.03*bat*B-(dir === 'a' && !i ? .04 : 0),.05*ar]), d: G.d, c: G.c, f: G.f }; if (!m.k) Object.assign(m,z,{ k }); else { for (const w of ['q','d','c','f']) m[w] = mis(m[w],z[w],k); m.k = m.k+(1-m.k)*k; } ombro = max(ombro,(G.om||0)*k); }); }
  // quem ja esta com a cabeca bem virada pela cena se mexe menos, para nao passar do ponto
  const o = { ...p }, lim = (x,m) => m*Math.tanh(x/m); o.cab = [p.cab[0]+lim(cab[0],.28)*v,p.cab[1]+lim(cab[1],.34)*v,p.cab[2]+lim(cab[2]+ombro*.06,.20)*v];
  o.hip = so(p.hip,[qx*v,0,0]); o.peito = so(p.peito,[qx*.45*v,0,pei*v]); o.incl = (+p.incl)+qx*.9*v; o.omb = (+p.omb)-qx*.5*v; o.giro = (+p.giro)+gir*v; o.sobr = so(p.sobr,[(sobr+ombro*.5)*CB*v,0]); if (ombro > 0 && p.sobe) o.sobe = so(p.sobe,[1.5*ombro*v,1.5*ombro*v]); if (ol) o.olhar = so(p.olhar,[ol*v,0]); if (pis > 0) o.lid = mix(+p.lid,1,pis*.95);
  const AL = 1.035*corpo.brl*(TAM[n]||.9), gi = +o.giro, SX = .3*corpo.om;
  [['me','re','fe',-1],['md','rd','fd',1]].forEach(([a,b,c,l],i) => { const w0 = livre[i], m = M[i]; if (solto === 2) o[a] = [l*.53,1.62,.17]; if (o[a] && w0 > 0) o[a] = so(o[a],[(qx*.6*v-(n === 'k' ? 0 : n === 'i' ? -l*.05 : l*.025))*w0,-.08*w0,0]);   /* braco solto de verdade, colado ao corpo */ if (w0 <= 0 || !m.k || p[b] && solto !== 1) return; const k = m.k*w0*v, q = [(m.q[0]+(n === 'i' ? .14 : 0))*l,m.q[1],m.q[2]+(n === 'i' ? .10 : 0)], alvo = foraTronco([o.peito[0]+l*SX*cos(gi)+q[0]*AL,o.peito[1]-.06+q[1]*AL,o.peito[2]-l*SX*sin(gi)+q[2]*AL],o.peito,p.hip[1],corpo);
    { const ar = 4*k*(1-k); o[a] = mis(o[a],alvo,k); o[a] = [o[a][0]+l*.16*ar,o[a][1],o[a][2]+.10*ar]; }   /* a mao faz um arco por fora do corpo */
    const pu = suave((k-.12)/.88); if (!p[b]) { o[b] = pal(un([m.d[0]*l,m.d[1],m.d[2]]),un([m.c[0]*l,m.c[1],m.c[2]])); o['_'+b] = pu; } const z = p[c] ?? .35; if (Array.isArray(z) || typeof z === 'number' || z?.valueOf) { const de = Array.isArray(z) ? z : [+z,+z]; if (!isNaN(de[0])) o[c] = [mix(de[0],m.f[0],pu),mix(de[1],m.f[1],pu)]; } });
  return o; }
export const falando = (n,r) => frases(n).some(h => r >= h.a && r <= h.b);
