// LETREIROS: titulo de abertura e cartao final. Letra gorda de desenho (Lilita One), com volume,
// brilho e sombra. A palavra apagada se desfaz em poeira, da esquerda para a direita, como o Kleber some das coisas.
import { W, H, cl, sv, sin, cos } from './nucleo.js';
const F = s => `400 ${s}px Lilita`, DEZ = {};
export async function carregaLetra() { const f = new FontFace('Lilita','url(LilitaOne.woff2)'); await f.load(); document.fonts.add(f); }
// palavra pronta (com volume) numa tela propria, feita uma vez so
function placa(tx, s, cor = ['#fffdf4','#ffe9b8'], fundo = '#3a1d5c', vol = .075) { const ch = tx+s+cor; if (DEZ[ch]) return DEZ[ch]; const c = document.createElement('canvas'); let g = c.getContext('2d'); g.font = F(s); g.letterSpacing = s*.012+'px'; const w = g.measureText(tx).width, m = Math.ceil(s*.28); c.width = Math.ceil(w+2*m); c.height = Math.ceil(s*1.05+2*m); g = c.getContext('2d'); g.font = F(s); g.letterSpacing = s*.012+'px'; g.textBaseline = 'alphabetic'; g.lineJoin = 'round'; const x = m, y = m+s*.86;
  g.save(); g.shadowColor = 'rgba(8,4,24,.55)'; g.shadowBlur = s*.12; g.shadowOffsetY = s*.09; g.strokeStyle = fundo; g.lineWidth = s*.12; g.strokeText(tx,x,y+s*vol*.5); g.restore();
  g.strokeStyle = g.fillStyle = fundo; g.lineWidth = s*.12; for (let i = 0; i <= 14; i++) g.strokeText(tx,x,y+s*vol*i/14);
  const b = g.createLinearGradient(0,y-s*.72,0,y); b.addColorStop(0,cor[0]); b.addColorStop(1,cor[1]); g.fillStyle = b; g.fillText(tx,x,y);
  // brilho na metade de cima da letra
  const q = document.createElement('canvas'); q.width = c.width; q.height = c.height; const h = q.getContext('2d'); h.font = F(s); h.letterSpacing = g.letterSpacing; h.fillStyle = 'rgba(255,255,255,.34)'; h.fillText(tx,x,y); h.globalCompositeOperation = 'destination-out'; h.lineJoin = 'round'; h.fillStyle = '#000'; h.fillText(tx,x,y+s*.035); g.drawImage(q,0,0);
  return DEZ[ch] = { c, w, m, s }; }
const poe = (g,p,x,y,a = 1,e = 1) => { if (a <= 0) return; g.save(); g.globalAlpha = a; g.translate(x,y); g.scale(e,e); g.drawImage(p.c,-p.m,-p.m-p.s*.86); g.restore(); };
const ac = (i,j) => { const v = Math.sin(i*127.1+j*311.7)*43758.5453; return v-Math.floor(v); };
// k = 0 inteira, 1 = toda virou poeira
function poeira(g,p,x,y,k) { if (k <= 0) return poe(g,p,x,y); const n = 9, C = p.c, X0 = x-p.m, Y0 = y-p.m-p.s*.86; g.save(); for (let i = 0; i*n < C.width; i++) for (let j = 0; j*n < C.height; j++) { const lim = .62*(i*n/C.width)+.10*Math.sin(j*.23+i*.05)+.12*ac(i>>1,j>>1)+.04, u = cl((k-lim)/.24); if (u >= 1) continue; const d = u*u, dx = d*(90+170*ac(i,j)), dy = -d*(30+150*ac(j,i))+18*sin(u*5+i)*d, z = n*(1-.75*u); g.globalAlpha = 1-u*u; g.drawImage(C,i*n,j*n,n,n,X0+i*n+dx+(n-z)/2,Y0+j*n+dy+(n-z)/2,z+.4,z+.4); } g.restore(); }
// a letra entra com um pulinho
const pulo = (s,a) => { const u = cl((s-a)/.42); return u <= 0 ? 0 : 1+Math.exp(-5.5*u)*-cos(u*9)*(1-u*.4); };
export function abertura(g,s) { const some = 1-sv((s-4.35)/.4); if (some <= 0) return; g.save(); g.globalAlpha = 1; const x = 120, am = ['#ffe680','#ffab1f'];
  const b = g.createLinearGradient(0,0,W*.72,0); b.addColorStop(0,`rgba(14,8,36,${.62*sv(s/.6)*some})`); b.addColorStop(1,'rgba(14,8,36,0)'); g.fillStyle = b; g.fillRect(0,0,W,H);
  const A = placa('O',236), B = placa('GAROTO',236,am), C = placa('QUE O MUNDO',186), D = placa('ESQUECEU',262), xb = x+A.w+58;
  const li = (p,xx,y,a) => { const e = pulo(s,a), al = sv((s-a)/.12)*some; if (al <= 0) return; g.save(); g.globalAlpha = al; g.translate(xx+p.w/2,y-p.s*.36); g.scale(e,e); g.drawImage(p.c,-p.w/2-p.m,-p.m-p.s*.5); g.restore(); };
  li(A,x,440,.25); const k = cl((s-2.0)/2.0); if (k <= 0) li(B,xb,440,.42); else { g.save(); poeira(g,B,xb,440,k); g.restore(); }
  li(C,x+3,640,.62); li(D,x-2,884,.80);
  const e = sv((s-1.25)/.35)*some; if (e > 0) { g.save(); g.globalAlpha = e; g.font = F(54); g.letterSpacing = '6px'; const w = g.measureText('EPISÓDIO 1').width; g.fillStyle = '#19c3b8'; g.beginPath(); g.roundRect(x,136,w+58,82,41); g.fill(); g.fillStyle = '#ffffff'; g.textBaseline = 'middle'; g.fillText('EPISÓDIO 1',x+32,180); g.restore(); } g.restore(); }
export function fim(g,s,a) { const A = placa('CONTINUA…',230,['#ffe680','#ffab1f']), B = placa('FIM DO EPISÓDIO 1',84); poe(g,A,W/2-A.w/2,H/2+40,a); poe(g,B,W/2-B.w/2,H/2+190,a*sv((s-.9)/.4)); }
export const escreve = (g,tx,x,y,s,cor) => poe(g,placa(tx,s,cor),x,y);
