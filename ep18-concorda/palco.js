// Palco: renderizador, camera, luz, legendas, cronometro e transicoes. Serve para qualquer episodio.
import * as M from './motor.js'; import { cl, ez, bk, out, mix } from './rig.js'; import { acende, suaviza } from './luz.js'; import { VIDA, sente } from './vida.js';
const { T, sin, cos, PI, abs, max, min } = M; export const W = 1080, H = 1920, FPS = 30; const SUB = 3;
export const G = {}; export const zeraG = () => Object.assign(G, { dark: 0, borr: 0, flash: 0, rel: null, relK: 1, chIn: 0, chOut: 0, linhas: 0, d2: null, so2d: false, raios: 0, tremor: 0, peso: null, pesoK: 1, soco: 0, manga: 0, neg: 0, tinta: null, hud: null, crosta: 0, preto: 0 }); zeraG();
export let R, sc, C, L, HL, PL, x2, TM, m, st, en; export const vz = {}; let cv, tG = 0, ep;
export async function abre(e) {
  ep = e; document.fonts.add(await new FontFace('Pop','url(Poppins-ExtraBold.ttf)').load()); TM = await (await fetch('tempo.json')).json(); m = TM.m; st = Object.fromEntries(TM.cenas); en = Object.fromEntries(TM.cenas.map((c,i) => [c[0], TM.cenas[i+1]?.[1] ?? TM.dur]));
  R = new T.WebGLRenderer({ canvas: document.createElement('canvas'), antialias: false, preserveDrawingBuffer: true }); R.setSize(W,H,false); R.shadowMap.enabled = true; cv = document.createElement('canvas'); cv.width = W; cv.height = H; x2 = cv.getContext('2d');
  sc = new T.Scene(); HL = new T.HemisphereLight('#e6ecff','#e0c09a',2.4); HL.position.set(0,0,1); PL = new T.PointLight('#FFC46B',0,9,1.4); L = new T.DirectionalLight('#fff0d4',2.7); L.castShadow = true; L.shadow.mapSize.set(1280,1280); L.shadow.normalBias = .025; L.shadow.radius = 2.5; sc.add(HL,PL,L,L.target); C = new T.PerspectiveCamera(57,W/H,.05,300);
}
export const rend = () => { acende(L,HL,PL); R.render(sc,C); suaviza(R,W,H); };
export const cam = (p, q, l = 33, roll = 0) => { const t = G.tremor*.05; C.up.set(0,0,1); C.position.set(p[0]+.014*sin(tG*1.9)+.008*sin(tG*4.3+1)+t*sin(tG*71),p[1],p[2]+.011*sin(tG*2.3+2)+.006*sin(tG*5.1)+t*sin(tG*83+1)); C.lookAt(q[0]+t*.6*sin(tG*67),q[1],q[2]); C.rotateZ(roll+.004*sin(tG*1.4)+t*.3*sin(tG*59)); C.fov = 2*Math.atan(18/l)*180/PI; C.updateProjectionMatrix(); };
export const luz = (c = [0,1,1], s = 4, k = 1, d = [-5,-14,13], sol = '#fff0d4', ceu = '#e6ecff') => { L.target.position.set(...c); L.position.set(c[0]+d[0],c[1]+d[1],c[2]+d[2]); Object.assign(L.shadow.camera,{ left:-s,right:s,top:s,bottom:-s,near:1,far:50 }); L.shadow.camera.updateProjectionMatrix(); L.color.set(sol); L.intensity = 2.7*k; HL.color.set(ceu); HL.intensity = 2.4*mix(.5,1,k); };
export const tx = (s, x, y, z, c = '#fff', borda = '#15172B') => { x2.font = z+'px Pop'; x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.lineWidth = z*.28; x2.lineJoin = 'round'; x2.strokeStyle = borda; x2.wordSpacing = z*.16+'px'; x2.strokeText(s,x,y); x2.fillStyle = c; x2.fillText(s,x,y); x2.wordSpacing = '0px'; };
const COR = { a: '#fff', s: '#fff', g: '#fff', x: '#fff', k: '#fff', d: '#fff', w: '#fff', n: '#FFC92E', v: '#FF8A66', e: '#6FE3C0', m: '#FF8FC0' };
const voz = f => { f = max(0,min(TM.env.n.length-1,f)); const a = Math.floor(f), b = min(a+1,TM.env.n.length-1), k = f-a; let q = 'n'; for (const c in TM.env) { vz[c] = mix(TM.env[c][a],TM.env[c][b],k); } for (const c of ['k','d','a','s','g','x']) if (vz[c] > vz[q]) q = c; VIDA.bri = vz['b'+q]; };
const quem = t => { const i = TM.cenas.findIndex((c,k) => t < (TM.cenas[k+1]?.[1] ?? 1e9)); const [n,a] = TM.cenas[i]; return [n,a,(TM.cenas[i+1]?.[1] ?? TM.dur)-a]; };
const roda = (n, s, d) => { zeraG(); ep.zera(); ep.CENAS[n](s,d); };
const des = (n, s, d, f, sub) => { const t0 = f/FPS-s; if (!sub) sente(ep.elenco(),t => { voz((t0+t)*FPS); roda(n,t,d); VIDA.ganho = 1; },s,d); tG = f/FPS; voz(f); roda(n,s,d); if (!G.so2d) rend(); };
// cronometro: numeros em casas fixas pra nao tremer
const relogio = () => { const r = Math.ceil(max(0,G.rel)-.02), a = r <= 30, z = r <= 0 && (tG*4|0)%2, s = `0${r/60|0}:${String(r%60).padStart(2,'0')}`; x2.save(); x2.translate(W/2,205); x2.scale(G.relK,G.relK); x2.rotate(a ? .018*sin(tG*37) : 0); x2.fillStyle = z ? '#fff' : a ? '#E3202E' : '#15172B'; x2.strokeStyle = '#fff'; x2.lineWidth = 9; x2.beginPath(); x2.roundRect(-250,-88,500,176,46); x2.fill(); x2.stroke(); x2.font = '136px Pop'; x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.fillStyle = z ? '#E3202E' : '#fff'; [-168,-76,0,76,168].forEach((x,i) => x2.fillText(s[i],x,i === 2 ? -3 : 9)); x2.restore(); };
const balanca = () => { x2.save(); x2.translate(W/2,190); x2.scale(G.pesoK,G.pesoK); x2.rotate((G.pesoK-1)*.12*sin(tG*60)); let z = 104; x2.font = z+'px Pop'; const w0 = x2.measureText(G.peso).width; if (w0 > 800) { z = z*800/w0; x2.font = z+'px Pop'; } const w = max(200,x2.measureText(G.peso).width/2+50); x2.fillStyle = '#15172B'; x2.strokeStyle = '#fff'; x2.lineWidth = 9; x2.beginPath(); x2.roundRect(-w,-72,2*w,144,44); x2.fill(); x2.stroke(); x2.textAlign = 'center'; x2.textBaseline = 'middle'; x2.fillStyle = '#FFC92E'; x2.fillText(G.peso,0,8); x2.restore(); };
const chicote = (k, v) => { const c = chicote.c ??= Object.assign(document.createElement('canvas'),{ width: W/2, height: H/2 }); c.getContext('2d').drawImage(cv,0,0,W/2,H/2); const e = 1+k*.9, o = v*k*W*.44; for (let i = 0; i < 6; i++) { x2.globalAlpha = 1/(i+1); x2.drawImage(c,W/2-W*e/2+o*(1-i*.14),0,W*e,H); } x2.globalAlpha = 1; };
// acabamento de documentario policial: cor morta, granulado, tarja de reconstituicao e imagem 'estourada' na hora da piada
const documento = f => {
  if (G.crosta) { const c = documento.p ??= document.createElement('canvas'), e = G.crosta; c.width = W/e|0; c.height = H/e|0; const q = c.getContext('2d'); q.filter = 'contrast(1.55) saturate(2.1) brightness(1.08)'; q.drawImage(cv,0,0,c.width,c.height); x2.imageSmoothingEnabled = false; x2.drawImage(c,0,0,W,H); x2.imageSmoothingEnabled = true; }
  else { x2.globalCompositeOperation = 'saturation'; x2.globalAlpha = .1; x2.fillStyle = '#808080'; x2.fillRect(0,0,W,H); x2.globalAlpha = 1; x2.globalCompositeOperation = 'source-over'; }
};
export async function quadro(f) {
  const t = f/FPS+1e-5, [n,a,d] = quem(t); des(n,t-a,d,f); x2.setTransform(1,0,0,1,0,0); x2.globalAlpha = 1; if (!G.so2d) x2.drawImage(R.domElement,0,0);
  if (G.borr) for (let k = 1; k < SUB; k++) { des(n,min(d-.001,t-a+k*.6/FPS/SUB),d,f,1); x2.globalAlpha = 1/(k+1); x2.drawImage(R.domElement,0,0); } x2.globalAlpha = 1;
  if (G.chIn > .02) chicote(G.chIn,1); if (G.chOut > .02) chicote(G.chOut,-1);
  if (G.soco > .004) { const e = 1+G.soco; x2.drawImage(cv,W/2-W*e/2,860-860*e,W*e,H*e); }
  if (G.tinta) { x2.globalCompositeOperation = 'multiply'; x2.fillStyle = G.tinta; x2.fillRect(0,0,W,H); x2.globalCompositeOperation = 'source-over'; }
  if (G.neg) { x2.globalCompositeOperation = 'difference'; x2.fillStyle = '#fff'; x2.fillRect(0,0,W,H); x2.globalCompositeOperation = 'source-over'; }
  if (G.manga) { x2.fillStyle = `rgba(255,255,255,${.85*G.manga})`; const q = f>>1; for (let i = 0; i < 44; i++) { const h = ((q*7919+i*10007)%997)/997, a = (i+h*.8)*PI/22, r0 = 640+260*(((q*31+i*577)%89)/89), w = .010+.02*h; x2.beginPath(); x2.moveTo(W/2+cos(a)*r0,880+sin(a)*r0*1.25); x2.lineTo(W/2+cos(a-w)*1700,880+sin(a-w)*1900); x2.lineTo(W/2+cos(a+w)*1700,880+sin(a+w)*1900); x2.fill(); } }
  if (G.raios) { x2.save(); x2.globalCompositeOperation = 'lighter'; x2.translate(W/2,G.raioY ?? 800); const gr = x2.createRadialGradient(0,0,330,0,0,900); gr.addColorStop(0,'rgba(255,214,110,0)'); gr.addColorStop(1,`rgba(255,214,110,${.3*G.raios})`); x2.fillStyle = gr; for (let i = 0; i < 12; i++) { x2.rotate(PI/6); x2.save(); x2.rotate(tG*.35); x2.beginPath(); x2.moveTo(0,0); x2.lineTo(1700,-190); x2.lineTo(1700,190); x2.fill(); x2.restore(); } x2.restore(); }
  if (G.linhas) { x2.fillStyle = `rgba(255,255,255,${.5*G.linhas})`; for (let i = 0; i < 26; i++) { const h = ((f*7919+i*104729) % 997)/997, y = ((i*613+f*37) % 1000)/1000*H; if (y > 520 && y < 1330 && i%3) continue; x2.fillRect(h*W*1.3-W*.3,y,220+420*((i*37%10)/10),3+(i%4)*2); } }
  if (G.dark) { const g = x2.createRadialGradient(W/2,H*.42,W*.3,W/2,H*.42,H*.62); g.addColorStop(0,'rgba(14,10,46,0)'); g.addColorStop(1,`rgba(14,10,46,${min(.95,G.dark*1.7)})`); x2.fillStyle = g; x2.fillRect(0,0,W,H); } if (G.flash > .02) { x2.fillStyle = `rgba(255,240,205,${G.flash})`; x2.fillRect(0,0,W,H); }
  documento(f);
  if (G.d2) { x2.save(); G.d2(); x2.restore(); }
  if (G.preto) { x2.fillStyle = '#000'; x2.fillRect(0,0,W,H); }
  const cp = TM.leg.find(c => t >= c[0] && t < c[1]); if (cp) { x2.save(); x2.textAlign = 'center'; x2.textBaseline = 'middle'; const ls = cp[2].split('|'); x2.font = '60px Pop'; ls.forEach((s,i) => { const y = 1490+i*92, w = x2.measureText(s).width/2+26; x2.fillStyle = 'rgba(0,0,0,.78)'; x2.fillRect(W/2-w,y-46,2*w,92); x2.fillStyle = cp[4] === 'k' ? '#FFE27A' : '#fff'; x2.fillText(s,W/2,y+4); }); x2.restore(); }
  const b = await new Promise(r => cv.toBlob(r,'image/jpeg',.95)), u = new Uint8Array(await b.arrayBuffer()); let s = ''; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode(...u.subarray(i,i+32768)); return btoa(s);
}
export const total = () => Math.round(TM.dur*FPS);
export const cena = n => { const a = Math.ceil(st[n]*FPS-1e-3), b = Math.ceil(en[n]*FPS-1e-3); return st[n] === undefined ? [] : [...Array(min(b,total())-a).keys()].map(k => a+k); };
