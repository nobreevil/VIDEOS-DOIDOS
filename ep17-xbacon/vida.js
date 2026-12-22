// Camada automatica de vida: roda a cena no passado e no futuro (sem desenhar) e tira dai a inercia de cada boneco
import { T, sin, cos, abs, max, min, PI } from './motor.js';
export const VIDA = { grava: false, bri: .5, liga: true, ganho: 1 };
const DT = 1/60, N = 36, lim = (x,a) => max(-a,min(a,x)), E = new T.Euler(0,0,0,'ZYX'), V = new T.Vector3();
const foto = p => { const o = p._o; if (!o) return null; const i = o.inc ?? [0,0,0], c = o.cab ?? [0,0,0], r = p.root.position, rz = o.rz ?? 0; V.set(0,0,.67).applyEuler(E.set(i[0],i[1],i[2])); const hx = (o.hx ?? 0)+V.x, hy = (o.hy ?? 0)+V.y, C = cos(rz), S = sin(rz), m = j => { const h = (j ? o.mD : o.mE) ?? [j ? .5 : -.5,-.08,.52]; return [h[0],h[1],h[2]]; };
  return { x: r.x+C*hx-S*hy, y: r.y+S*hx+C*hy, z: r.z+.55+(o.h ?? 0)+V.z, by: rz+i[2], bp: i[0], br: i[1], yaw: rz+i[2]+c[2], pit: i[0]+c[0], rol: i[1]+c[1], rz, voz: o.voz ?? 0, a: m(0), b: m(1) }; };
const mola = (h, get, f, z) => { const w = 2*PI*f; let x = get(h[0]), v = 0; for (let k = 1; k < h.length; k++) for (let q = 0; q < 2; q++) { v += ((get(h[k])-x)*w*w-2*z*w*v)*DT/2; x += v*DT/2; } return x-get(h.at(-1)); };
export function sente(todos, roda, s, d) {
  todos.forEach(p => p.din = null); if (!VIDA.liga) return; VIDA.grava = true; const am = t => { todos.forEach(p => p._o = null); roda(t); return todos.map(foto); };
  const H = [], n = min(N,Math.floor(s/DT)); for (let k = n; k >= 0; k--) H.push(am(s-k*DT)); const fu = am(min(d-.002,s+.1)); VIDA.grava = false;
  todos.forEach((p,i) => { const a = H.at(-1)[i]; if (!a) return; const h = []; for (let k = H.length-1; k >= 0 && H[k][i]; k--) h.unshift(H[k][i]); const b = h.at(-3) ?? h[0], dt = max(1,min(2,h.length-1))*DT, vel = g => h.length < 2 ? 0 : (g(a)-g(b))/dt, C = cos(a.yaw), S = sin(a.yaw);
    const L = (f,z) => [mola(h,q => q.x,f,z),mola(h,q => q.y,f,z)], [dx,dy] = L(3.6,.3), lx = C*dx+S*dy, ly = -S*dx+C*dy, dz = mola(h,q => q.z,4,.3), vz = vel(q => q.z), vy = vel(q => q.yaw), F = fu[i] ?? a;
    const G = VIDA.ganho; p.din = { cab: [lim(mola(h,q => q.bp,3.2,.3)*.45-ly*.5,.3),lim(mola(h,q => q.br,3.2,.3)*.45+lx*.5,.3),lim(mola(h,q => q.by,3.2,.35)*.3,.3)],
      chap: [min(.07,lim(mola(h,q => q.pit,4.6,.22)*.4-ly*.55,.32)),lim(mola(h,q => q.rol,4.6,.22)*.4+lx*.55,.32),max(0,lim(dz*.75,.34)),lim(mola(h,q => q.yaw,4,.25)*.22,.3)],
      big: [lim(mola(h,q => q.yaw,5.5,.16)*.35,.35),lim(mola(h,q => q.pit,5.5,.16)*.6+dz*.4,.4)], est: (min(.13,abs(vz)*.03)+Math.exp(-vz*vz)*lim(min(0,dz)*.7,.16))*cos(a.bp), olho: lim((F.yaw-a.yaw)*.9,.32), dip: min(.13,abs(vy)*.018), pisca: max(0,min(1,(abs(vy)-5)/4)),
      mao: [q => q.a,q => q.b].map(g => [0,1,2].map(j => lim(mola(h,q => g(q)[j],4.2,.28)*1.5,.7))), vm: [q => q.a,q => q.b].map(g => Math.hypot(...[0,1,2].map(j => vel(q => g(q)[j])))), fala: mola(h,q => q.voz,2.2,.6)+a.voz, voz: h.slice(-4).reduce((s,q) => s+q.voz,0)/min(4,h.length) }; if (G !== 1) for (const c of ['cab','chap','big']) p.din[c] = p.din[c].map(x => x*G); });
}
