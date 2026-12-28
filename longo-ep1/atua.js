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
// gestos da mao direita (a esquerda espelha): m = lugar, q = para onde vao os dedos e as costas da mao, f = dedos (0 aberta, 1 fechada)
const G = {
  explica: { a: { m: [.64,2.26,.70], q: [[.35,.12,1],[.15,-1,.15]], f: .12 } },
  corta: { a: { m: [.42,2.34,.78], q: [[-.05,.28,1],[1,.05,.1]], f: .08 }, bate: 1.5 },
  duas: { a: { m: [.52,2.30,.76], q: [[-.10,.25,1],[1,-.1,.05]], f: .10 }, b: { m: [.52,2.26,.74], q: [[-.10,.25,1],[1,-.1,.05]], f: .10 }, bate: 1.3 },
  voce: { a: { m: [.40,2.42,.96], q: [[-.05,.10,1],[.25,-1,.1]], f: .10 } },
  aponta: { a: { m: [.40,2.52,.94], q: [[-.05,.12,1],[.15,1,.0]], f: 'aponta' } },
  eu: { a: { m: [.26,2.30,.67], q: [[-1,.30,-.10],[.15,.25,1]], f: .16 } },
  abre: { a: { m: [.98,2.28,.52], q: [[.75,.22,.8],[.1,-1,.2]], f: .04 }, b: { m: [.98,2.24,.50], q: [[.75,.22,.8],[.1,-1,.2]], f: .04 } },
  duvida: { a: { m: [.86,2.36,.46], q: [[.85,.25,.55],[.0,-1,.25]], f: .10 }, b: { m: [.86,2.32,.46], q: [[.85,.25,.55],[.0,-1,.25]], f: .10 }, sobe: 1.6, sobr: .5 },
  duvida1: { a: { m: [.80,2.20,.50], q: [[.8,.2,.6],[.0,-1,.2]], f: .12 }, sobe: .9 },
  nega: { a: { m: [.52,2.44,.74], q: [[-.05,1,.35],[.05,-.3,-1]], f: .06 }, vai: .22 },
  dedo: { a: { m: [.50,2.60,.70], q: [[-.05,1,.25],[.10,-.25,-1]], f: 'aponta' }, bate: .8 },
  punho: { a: { m: [.52,2.42,.74], q: [[-.2,.75,.7],[.8,.2,-.4]], f: .95 }, bate: 1.4 },
  coracao: { a: { m: [.20,2.34,.68], q: [[-1,.25,-.05],[.1,.2,1]], f: .18 }, b: { m: [.24,2.18,.70], q: [[-1,.25,-.05],[.1,.2,1]], f: .18 } } };
const REGRA = [[/coração|gosta|gostei|amo|mãe|filho/i,['coracao','eu']],[/ninguém|nunca|não existe|não foi|não lembro|não é resposta|não dá|azar/i,['nega']],[/tudo|todas|todo|todos|gente|prazer|caraca|vivo|entra/i,['abre']],[/oito|essa também|esse|alguém|secreto|ontem|uma vez|isso não/i,['dedo','corta']],[/[?]/,['duvida','duvida1']],[/você|seu|sua|te |olha/i,['voce','aponta']],[/\beu\b|\bme\b|\bmim\b|sou/i,['eu','explica']],[/!/,['punho','abre']]], RESTO = ['explica','corta','duas','explica'];
const FR = {}; // frases de cada um, com as silabas fortes
const lista = n => tempo.leg.filter(l => (VOZ[n]||[]).includes(l[3])).flatMap(([tx,a,b,q]) => { // frase comprida vira dois ou tres gestos, trocando no espaco entre palavras
  const m = min(3,Math.round((b-a)/1.25)); if (m < 2) return [[tx,a,b,q]]; const w = tx.split(' '), o = []; let u = 0, c = 0; for (let i = 0; i < m; i++) { const de = c; let s = ''; while (u < w.length && (i === m-1 || c+w[u].length/2 < tx.length*(i+1)/m)) { s += w[u]+' '; c += w[u].length+1; u++; } if (s) o.push([s,mix(a,b,de/(tx.length+1)),mix(a,b,c/(tx.length+1)),q]); } return o; });
const frases = n => { if (FR[n]) return FR[n]; let ult = '', lad = 1; return FR[n] = lista(n).map(([tx,a,b,q],ix) => { const e = tempo.env[q], ac = [], r = rnd(hash(tx)+ix*13); let pk = 0; for (let f = floor(a*60); f < b*60; f++) pk = max(pk,e[f]||0); for (let f = floor(a*60)+3; f < b*60-3; f++) { const x = e[f]||0; if (x > .52*pk && x >= max(e[f-1]||0,e[f-2]||0,e[f-3]||0) && x > max(e[f+1]||0,e[f+2]||0) && (!ac.length || f/60-ac.at(-1)[0] > .30)) ac.push([f/60,.55+.45*x/pk]); }
  const L = [...(REGRA.find(x => x[0].test(tx))||[0,[]])[1],...RESTO], k = floor(r()*2); let g = L[k] !== ult ? L[k] : L.find(x => x !== ult); ult = g; if (n === 'k') g = { duvida: 'duvida1', abre: 'explica', punho: 'corta', duas: 'corta', coracao: 'eu' }[g]||g; if (r() > (JEITO[n]||JEITO.l)[3]) g = null; if (r() < .45) lad = 1-lad;
  return { a, b, ac, g, l: lad, cab: [(r()-.5)*.14,(r()-.5)*.24,(r()-.5)*.24], inc: (r()-.5)*.30, gir: (r()-.5)*.30, qx: (r()-.5)*.11, fz: .03+.05*r() }; }); };
let OUT; const outras = () => OUT ??= tempo.leg.filter(l => l[3] !== 'kp');
const PENSA = {}; const pensa = () => PENSA.k ??= tempo.leg.filter(l => l[3] === 'kp').map(l => { const r = rnd(hash(l[0])); return { a: l[1], b: l[2], cab: [(r()-.4)*.12,(r()-.5)*.22,(r()-.5)*.18], ol: (r()-.5)*.5 }; });
const qE = new T.Euler(), qa = new T.Quaternion(), qb = new T.Quaternion();
// r = tempo do video; p = pose ja montada (numeros). Devolve a pose com a atuacao por cima
export function atua(n, r, p, solto, livre, v = 1) {
  if (solto === -1 || v <= 0) return p; const R0 = { ...DESC, m: [DESC.m[0]+(ABRE[n]||0),DESC.m[1],DESC.m[2]] }, J = JEITO[n]||[.9,.9,.9,.8], [A,B,CB] = J, F = frases(n), f0 = hash(n)%7*.31;
  // corpo parado troca o peso de perna de tempos em tempos, em vez de balancar sem parar
  const passo = 2.7, x0 = r/passo+f0, i0 = floor(x0), est = i => { const q = rnd(i*37+hash(n)); return [(q()-.5)*.17,(q()-.5)*.20,(q()-.5)*.16,(q()-.5)*.13,(q()-.5)*.06]; }, u0 = mola((x0-i0)*passo,8,.72); let E = mis(est(i0-1),est(i0),u0).map(z => z*v*(n === 'k' ? .7 : 1));
  let cab = [E[4],E[1]*.8,E[2]], inc = E[2]*.7, gir = E[1]*.7, qx = E[0]*.6, fz = 0, sobe = 0, sobr = 0, ped = 0, fala = 0;
  const M = [0,1].map(l => ({ m: [...R0.m], q: null, f: R0.f, w: 0 })); let anda = 0;
  for (const h of F) { const st = h.a-.20; if (r < st) break; if (r > h.b+14) continue; const k = mola(r-st,n === 'i' ? 9 : 12.5,n === 'k' ? .85 : .64), fim = h.b+.10, prox = F.find(z => z.a > h.a+.01), vai = !prox || prox.a-h.b > .55 ? sv((r-fim)/.60) : 0; if (vai >= 1) { M.forEach(m => { m.w = 0; m.m = [...R0.m]; m.q = null; m.f = R0.f; }); fala = 0; continue; }
    const ga = r >= h.a-.2 && r < fim+.2; fala = max(fala*(1-k),0)+k; fala *= 1-vai; const c = [0,0,0]; let ds = 0;
    if (ga) for (const [t,z] of h.ac) { const d = sino(r-t-.02,.085), s = sino(r-t+.13,.09); ds += z*(d-.55*s); c[0] += .085*z*(d-.35*s); sobr += .34*z*sino(r-t,.16); }
    ped += ds; cab = so(mis(cab,so(h.cab.map(z => z*CB),[E[4],E[1]*.3,E[2]*.4]),k*(1-vai)),c.map(z => z*CB*B**.5)); inc = mix(inc,h.inc*CB,k*(1-vai)); gir = mix(gir,h.gir*CB,k*(1-vai)); qx = mix(qx,h.qx*CB,k*(1-vai)); fz = mix(fz,h.fz,k)*(1-vai);
    const g = h.g && G[h.g]; [0,1].forEach(i => { const o = g ? (i === h.l ? g.a : g.b) : null, m = M[i], al = o ? [mix(R0.m[0],o.m[0],A),mix(R0.m[1],o.m[1],A),mix(R0.m[2],o.m[2],A)] : R0.m; const arco = o ? sin(Math.PI*cl((r-st)/.45))*.10 : 0; m.m = mis(m.m,al,k); m.m[0] += arco*.7; m.m[2] += arco*.6; if (o) { m.m[1] -= ds*.105*B*(g.bate||1); m.m[2] += ds*.05*B; if (g.vai) m.m[0] += g.vai*sin((r-h.a)*9.5)*sv((r-h.a)/.25)*(1-sv((r-h.a-1.0)/.4)); }
      m.w = mix(m.w,o ? 1 : 0,cl(k)); m.f = o && k > .5 ? o.f : o ? (typeof m.f === 'string' ? .5 : mix(m.f,.3,cl(k*2))) : typeof m.f === 'string' ? (k > .4 ? R0.f : m.f) : mix(m.f,R0.f,cl(k)); if (o) { const l = i ? 1 : -1, e = pal([o.q[0][0]*l,o.q[0][1],o.q[0][2]],[o.q[1][0]*l,o.q[1][1],o.q[1][2]]); m.q = m.q ? (qa.setFromEuler(qE.set(...m.q)).slerp(qb.setFromEuler(qE.set(...e)),cl(k)),qE.setFromQuaternion(qa),[qE.x,qE.y,qE.z]) : e; }
      if (vai > 0) { m.m = mis(m.m,R0.m,vai); m.w *= 1-vai; if (vai > .5) m.f = R0.f; } });
    if (g) { sobe = mix(sobe,g.sobe||0,k)*(1-vai); sobr += (g.sobr||0)*k*(1-vai); } }
  // quem pensa inclina a cabeca; quem escuta concorda e reage no fim da frase do outro
  let ol = 0, pis = 0; if (n === 'k') for (const h of pensa()) if (r > h.a-.1 && r < h.b+.5) { const k = mola(r-h.a+.1,9,.8)*(1-sv((r-h.b)/.45)); cab = mis(cab,h.cab,k*.8); ol += h.ol*k*sv(cl((h.b-r)/.3+.2)); pis = max(pis,sin(Math.PI*cl((r-h.b+.12)/.22))); }
  const ouve = 1-cl(fala*3); if (ouve > 0) for (const l of outras()) { if ((VOZ[n]||[]).includes(l[3]) || r < l[1] || r > l[2]+1.2) continue; const q = rnd(hash(l[0]+n)), x = r-l[2]+.15; if (q() < (n === 'k' ? .35 : .65) && x > 0) cab[0] += ouve*.10*CB*(sino(x-.18,.10)-.4*sino(x-.02,.08)+.6*sino(x-.52,.10)); pis = max(pis,ouve*sin(Math.PI*cl((r-l[1]-.25)/.20))); sobr += ouve*.25*CB*sino(r-l[1]-.35,.25); }
  const o = { ...p }; o.cab = so(p.cab,cab.map(z => z*v)); o.hip = so(p.hip,[qx*v,0,0]); o.peito = so(p.peito,[(qx*.5+inc*.10)*v,-.012*ped*v,(fz+.018*ped)*v]); o.incl = (+p.incl)+qx*1.1*v; o.omb = (+p.omb)-inc*.35*v; o.giro = (+p.giro)+gir*v; o.sobr = so(p.sobr,[sobr*CB*v,0]); if (sobe) o.sobe = so(p.sobe,[sobe*v,sobe*v]); if (ol) o.olhar = so(p.olhar,[ol*v,0]); if (pis > 0) o.lid = mix(+p.lid,1,pis*.95);
  [['me','re','fe',0],['md','rd','fd',1]].forEach(([a,b,c,i]) => { const w = livre[i]; if (w <= 0) return; const m = M[i], l = i ? 1 : -1, base = solto === 1 ? mis([p[a][0]*l,p[a][1],p[a][2]],m.m,m.w) : m.m, al = [base[0]*l,base[1],base[2]]; if (m.w < 1) { al[0] += qx*.9*(1-m.w); al[2] += gir*l*-.22*(1-m.w); }
    o[a] = mis(p[a],al,w); if (m.q && m.w > .02 && w > .5) { if (m.w > .55) o[b] = m.q; else { o[b] = m.q; o['_'+b] = m.w; } } if (w > .5 && (solto !== 1 || m.w > .4)) o[c] = m.f; });
  return o; }
// na entrada e na saida do gesto a mao gira aos poucos: o corpo.js mistura a pose livre (dedos seguindo o antebraco) com a do gesto
export const falando = (n,r) => frases(n).some(h => r >= h.a && r <= h.b);
