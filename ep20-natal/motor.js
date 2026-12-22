// Motor: primitivas, personagens e cenario (Z pra cima, rosto virado para -Y)
import * as T from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { Toon } from './luz.js';
import { mergeGeometries, mergeVertices } from 'three/addons/utils/BufferGeometryUtils.js';
export { T };
export const { sin, cos, PI, abs, max, min } = Math;
let seed = 7; export const rnd = (a = 0, b = 1) => { seed = (seed * 16807) % 2147483647; return a + (b - a) * seed / 2147483647; };
export const E3 = (r = [0,0,0]) => new T.Euler(r[0], r[1], r[2], 'ZYX');
export const MAT = new Toon({ vertexColors: true });
export const GLOSS = new Toon({ vertexColors: true, esp: .6 });
export const FLAT = new T.MeshBasicMaterial({ vertexColors: true });
const cache = {}; let SEG = 28;
export const setSeg = n => { SEG = n; };
// Balde: junta varias pecas numa malha so, com cor por vertice
export class Bk {
  constructor() { this.g = []; }
  add(geo, color, loc = [0,0,0], scale = [1,1,1], rot) {
    let g = geo.clone(); for (const k of Object.keys(g.attributes)) if (!['position','normal'].includes(k)) g.deleteAttribute(k); if (!g.index) g = mergeVertices(g);
    g.applyMatrix4(new T.Matrix4().compose(new T.Vector3(...loc), new T.Quaternion().setFromEuler(E3(rot)), new T.Vector3(...scale)));
    const c = new T.Color(color), n = g.attributes.position.count, a = new Float32Array(n * 3); for (let i = 0; i < n; i++) a.set([c.r, c.g, c.b], i * 3);
    g.setAttribute('color', new T.BufferAttribute(a, 3)); this.g.push(g); return this;
  }
  sph(c, loc, s, rot) { const k = 's' + SEG; cache[k] ??= new T.SphereGeometry(1, SEG, SEG * .6 | 0).rotateX(PI / 2); return this.add(cache[k], c, loc, typeof s === 'number' ? [s,s,s] : s, rot); }
  cyl(c, loc, r, h, rot, r2) { return this.add(new T.CylinderGeometry(r2 ?? r, r, h, SEG).rotateX(PI / 2), c, loc, [1,1,1], rot); }
  box(c, loc, s, rot, b = .06) { return this.add(new RoundedBoxGeometry(...s, SEG > 20 ? 3 : 2, min(b, min(...s) * .49)), c, loc, [1,1,1], rot); }
  tube(c, pts, r) { const cv = new T.CatmullRomCurve3(pts.map(p => new T.Vector3(...p))); this.add(new T.TubeGeometry(cv, 24, r, 14), c); this.sph(c, pts[0], r); return this.sph(c, pts.at(-1), r); }
  poly(c, pts, z, h = 0) { const s = new T.Shape(pts.map(p => new T.Vector2(...p))); return this.add(h ? new T.ExtrudeGeometry(s, { depth: h, bevelEnabled: true, bevelThickness: .012, bevelSize: .014, bevelSegments: 3, curveSegments: 4 }) : new T.ShapeGeometry(s), c, [0,0,z]); }
  mesh(par, m = MAT, shadow = true) { const o = new T.Mesh(mergeGeometries(this.g), m); o.castShadow = shadow; o.receiveShadow = true; par?.add(o); return o; }
}
export const grp = (par, loc = [0,0,0], rot) => { const g = new T.Group(); g.rotation.order = 'ZYX'; g.position.set(...loc); if (rot) g.rotation.set(rot[0], rot[1], rot[2], 'ZYX'); par?.add(g); return g; };
export function label(par, txt, color, loc, h, rot = [PI/2,0,0]) {
  const c = document.createElement('canvas'), x = c.getContext('2d'); x.font = '96px Pop'; const w = x.measureText(txt).width + 20; c.width = w; c.height = 128; x.font = '96px Pop'; x.fillStyle = color; x.textBaseline = 'middle'; x.fillText(txt, 10, 68);
  const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4;
  const m = new T.Mesh(new T.PlaneGeometry(h * w / 128, h), new T.MeshLambertMaterial({ map: t, transparent: true, alphaTest: .05, polygonOffset: true, polygonOffsetFactor: -2 })); m.position.set(...loc); m.rotation.copy(E3(rot)); par.add(m); return m;
}
const blobM = new T.MeshBasicMaterial({ color: 0x9a6a3a, transparent: true, opacity: .32, depthWrite: false });
export function blob(par, r, loc = [0,0,.03]) { const o = new T.Mesh(new T.CircleGeometry(r, 32), blobM); o.position.set(...loc); o.scale.y = .8; par.add(o); return o; }

// ---------- personagens ----------
const TIPOS = {
  menino: { skin: '#E8955A', shirt: '#12B5BE', pants: '#26366E', shoes: '#E8955A', hair: '#3A1D1E', cap: '#F2402A', collar: '#FFFFFF' },
  velho:  { skin: '#A5633A', shirt: '#FF7038', pants: '#26366E', shoes: '#C98552', hair: '#FFFFFF', collar: '#1B2347' },
  guarda: { skin: '#A86840', shirt: '#1E2F5C', pants: '#141F40', shoes: '#0C1228', hair: '#2B1A1E', cap: '#18264D', collar: '#1E2F5C' },
};
export function pessoa(tipo, opt = {}) {
  const K = { ...TIPOS[tipo], ...opt }, M = tipo === 'menino', V = tipo === 'velho', G = tipo === 'guarda';
  const r = grp(), P = { root: r, K, tipo }; P.body = grp(r); if (!opt.semSombra) blob(r, .55);
  P.legs = [-1,1].map(x => { const l = grp(r, [x*.17,0,.55]); new Bk().box(K.shoes, [0,-.06,-.46], [.26,.4,.18], 0, .07).box(K.pants, [0,0,-.2], [.26,.28,.44], 0, .05).mesh(l); return l; });
  const b = new Bk().box(K.shirt, [0,0,.86], [.72,.46,.68], 0, .13).box(K.pants, [0,0,.54], [.68,.45,.14], 0, .05).cyl(K.skin, [0,0,1.22], .13, .2).cyl(K.collar, [0,0,1.18], .2, .08);
  if (G) b.box('#0C1228', [0,0,.6], [.73,.48,.08], 0, .03).box('#FFC21E', [0,-.24,.6], [.12,.03,.08], 0, .015);
  if (V) for (const x of [-1,1]) for (let i = 0; i < 4; i++) b.sph('#FFF4DC', [x*.14,-.235,.72+i*.12], [.032,.02,.032]);
  if (M) b.box('#0B8790', [.18,-.232,.93], [.17,.02,.18], 0, .01).box('#FFFFFF', [.18,-.24,1.02], [.18,.02,.025], 0, .01);
  b.mesh(P.body); if (G) label(P.body, 'SEGURANÇA', '#fff', [0,-.236,.96], .12);
  if (M) { P.wallet = grp(P.body, [-.4,-.06,.5]); new Bk().box('#2F437F', [0,0,-.02], [.14,.36,.3], 0, .03).box('#7A3F2B', [0,0,.17], [.09,.3,.2], 0, .02).box('#A5633E', [-.047,0,.17], [.01,.24,.12], 0, .004).box('#6CCB7C', [.0,0,.29], [.03,.26,.08], 0, .01).mesh(P.wallet); P.wallet.visible = false; }
  P.arms = [-1,1].map(x => { const a = grp(P.body, [x*.38,0,1.08], [0,-x*.2,0]); new Bk().sph(K.shirt, [0,0,-.04], [.14,.15,.16]).box(K.shirt, [0,0,-.17], [.2,.21,.3], 0, .08).cyl(K.skin, [0,0,-.36], .075, .22).sph(K.skin, [0,0,-.52], .115).mesh(a); return a; });
  const h = P.head = grp(P.body, [0,0,1.22]), k = new Bk(); k.sph(K.skin, [0,0,.42], [.5,.46,.46]).sph(K.skin, [0,-.47,.36], [.075,.07,.06]);
  for (const x of [-1,1]) k.sph(K.skin, [x*.5,.02,.38], [.08,.06,.11]);
  if (V) { for (const x of [-1,1]) k.sph('#FFF', [x*.45,.1,.5], [.14,.24,.24]); k.sph('#FFF', [0,.14,.46], [.47,.38,.4]);
    k.cyl('#E9C878', [0,.02,.76], .72, .05, [.06,0,0]).cyl('#5A2F2A', [0,.02,.82], .445, .1, [.06,0,0]).cyl('#F0D58C', [0,.02,.94], .44, .2, [.06,0,0], .42);
    for (const x of [-1,1]) { k.add(new T.TorusGeometry(.165,.02,8,28).rotateX(PI/2), '#8A4A32', [x*.19,-.47,.45], [1,1,1], [0,0,x*.28]); k.sph('#FFF', [x*.1,-.475,.265], [.13,.05,.05], [0,x*.45,0]); }
    k.box('#8A4A32', [0,-.5,.47], [.08,.02,.025], 0, .008); }
  else { for (const x of [-1,1]) k.box(K.hair, [x*.44,.08,.56], [.14,.42,.3], 0, .06); k.sph(K.hair, [0,.09,.5], [.51,.44,.42]);
    k.sph(K.cap, [0,.05,.72], [.56,.55,.25], [.1,0,0]).sph(K.cap, [0,-.4,.67], [.42,.33,.055], [.22,0,0]).sph(K.cap, [0,.05,.97], [.05,.05,.03]);
    if (M) { k.sph('#FFF', [0,-.42,.81], [.12,.04,.1], [-.5,0,0]).sph('#FFC21E', [0,-.45,.815], [.065,.03,.055], [-.5,0,0]); for (const x of [-.27,0,.2]) k.sph(K.hair, [x,-.4,.63], [.16,.07,.06], [0,x,0]); for (const x of [-1,1]) for (const [a,c] of [[.3,.3],[.36,.25]]) k.sph('#B5602F', [x*a,-.46*Math.sqrt(1-(a/.5)**2-((c-.42)/.46)**2)-.004,c], [.018,.012,.018]); }
    else k.box('#FFC21E', [0,-.455,.79], [.14,.05,.1], [-.4,0,0], .03); }
  if (K.shades) { for (const x of [-1,1]) k.sph('#10142B', [x*.19,-.43,.46], [.16,.06,.125], [0,0,x*.3]).sph('#CFE6FF', [x*.19-.05,-.487,.5], [.03,.012,.02], [0,0,x*.3]); k.box('#10142B', [0,-.485,.49], [.12,.03,.035], 0, .01); }
  if (K.bino) { for (const x of [-1,1]) k.cyl('#10142B', [x*.17,-.6,.46], .15, .34, [PI/2,0,0]).cyl('#4DA3D9', [x*.17,-.775,.46], .12, .02, [PI/2,0,0]).sph('#FFF', [x*.17-.04,-.785,.5], [.035,.01,.03]); k.box('#10142B', [0,-.58,.48], [.2,.16,.08], 0, .02); }
  k.mesh(h);
  P.pup = []; P.eyes = []; P.brow = [];
  if (!K.shades && !K.bino) for (const x of [-1,1]) {
    const e = grp(h, [x*.18,-.395,.46]); new Bk().sph('#FFF', [0,0,0], [.115,.075,.145], [0,0,x*.25]).mesh(e, GLOSS, false); P.eyes.push(e);
    const p = grp(e); new Bk().sph('#10142B', [0,-.062,0], [.06,.03,.08]).sph('#FFF', [.022,-.09,.035], [.018,.01,.022]).mesh(p, GLOSS, false); P.pup.push(p);
    const w = grp(h, [x*.19,-.44,M ? .625 : .655]); new Bk().box(K.hair, [0,0,0], [.2,.06,.05], [0,0,x*.3], .02).mesh(w, MAT, false); P.brow.push(w); }
  const mz = V ? .165 : .19, mo = (n, f) => { const g = grp(h, [0,-.435,mz]); f(new Bk()).mesh(g, MAT, false); g.visible = false; return g; };
  P.mouth = { flat: mo(0, q => q.box('#5A2A22', [0,0,0], [.17,.03,.03], 0, .012)), smile: mo(0, q => q.tube('#5A2A22', [[-.12,.03,.04],[-.06,0,-.01],[0,-.012,-.025],[.06,0,-.01],[.12,.03,.04]], .016)),
    sad: mo(0, q => q.tube('#5A2A22', [[-.1,.02,-.04],[0,-.012,.01],[.1,.02,-.04]], .016)), o: mo(0, q => q.sph('#6B1F24', [0,0,0], [.075,.035,.06])), laugh: mo(0, q => q.sph('#6B1F24', [0,.01,-.01], [.15,.04,.095]).sph('#FFF', [0,-.005,.045], [.11,.03,.025]).sph('#F0706A', [0,-.012,-.06], [.08,.025,.03])) };
  if (K.milho) { const c = new Bk().cyl('#FFD23A', [0,0,.12], .085, .3).sph('#FFD23A', [0,0,.27], .085).cyl('#E9D9A0', [0,0,-.1], .025, .22); for (let i = 0; i < 24; i++) c.sph('#FFE680', [cos(i*2.4)*.085, sin(i*2.4)*.085, .0+i*.011], .02); for (const a of [0,2,4]) c.sph('#5DBB4F', [cos(a)*.07,sin(a)*.07,.02], [.05,.05,.13]); const g = grp(P.arms[K.milho > 0 ? 1 : 0], [0,-.12,-.55], [1.7,0,0]); c.mesh(g); }
  P.reset = () => { r.position.set(0,0,0); r.rotation.set(0,0,0); r.scale.set(1,1,1); r.visible = true; P.body.position.set(0,0,0); P.body.rotation.set(0,0,0); h.rotation.set(0,0,0); P.legs.forEach(l => l.rotation.set(0,0,0)); P.arms.forEach((a,i) => { a.rotation.set(0, i ? -.2 : .2, 0); }); P.look(0,0); P.browSet(0,0); P.say('flat'); P.blink(1); return P; };
  P.look = (x, z) => P.pup.forEach(p => p.rotation.set(-z, 0, x));
  P.browSet = (tilt, up = 0) => P.brow.forEach((w,i) => { w.rotation.set(0, (i ? 1 : -1) * tilt * (M ? .55 : 1), 0); w.position.z = (M ? .625 : .655) + up * (M ? .3 : 1); });   // + = preocupado, - = bravo
  P.say = (m, k = 1) => { for (const n in P.mouth) { P.mouth[n].visible = n === m; P.mouth[n].scale.set(1,1,k); } };
  P.blink = k => P.eyes.forEach(e => e.scale.set(1,1,max(.06,k)));
  P.at = (x, y, rz = 0, z = 0) => { r.position.set(x,y,z); r.rotation.z = rz; return P; };
  P.walk = (s, a = .6) => { P.legs.forEach((l,i) => l.rotation.x = (i ? 1 : -1) * sin(s) * a); P.arms.forEach((l,i) => l.rotation.x = (i ? -1 : 1) * sin(s) * a * .8); P.body.position.z = .05 * abs(cos(s)); };
  return P.reset();
}
const SOLA = [[-.02,-.52],[.12,-.49],[.19,-.38],[.18,-.2],[.17,0],[.22,.2],[.24,.36],[.18,.5],[.04,.57],[-.1,.55],[-.2,.44],[-.22,.28],[-.17,.08],[-.16,-.15],[-.18,-.34],[-.13,-.47]];
export function chinelo(cor = '#FFC400', tira = '#FFF06A', base = '#B8662A') {
  const r = grp(), cv = new T.CatmullRomCurve3(SOLA.map(p => new T.Vector3(p[0],p[1],0)), true).getPoints(64).slice(0,-1);
  for (const [m,l,a] of [[1,[-.27,0,0],.14],[-1,[.27,-.04,0],-.18]]) { const g = grp(r, l, [0,0,a]), b = new Bk(), pts = cv.map(p => [p.x*m, p.y]); if (m < 0) pts.reverse(); b.poly(base, pts, .012, .05).poly(cor, pts, .075, .05); for (const x of [-1,1]) b.tube(tira, [[0,.33,.12],[.02*x,.3,.2],[x*.1,.18,.235],[x*.18,.02,.2],[x*.185,-.09,.1]], .034); b.sph(tira, [0,.33,.14], .045); b.mesh(g, GLOSS); }
  return r;
}
export function helicoptero(piloto) {
  const H = grp(), b = new Bk(), S0 = SEG; setSeg(44); const g = new T.SphereGeometry(1, 48, 48).rotateZ(PI/2).toNonIndexed(), p = g.attributes.position; g.deleteAttribute('uv');
  const col = new Float32Array(p.count*3), cc = ['#1C5FA8','#FFC21E','#F04A24'].map(c => new T.Color(c));
  for (let i = 0; i < p.count; i += 3) { const x = (p.getX(i)+p.getX(i+1)+p.getX(i+2))/3, c = cc[x < -.45 ? 0 : x < -.33 ? 1 : 2]; for (let j = 0; j < 3; j++) col.set([c.r,c.g,c.b], (i+j)*3); }
  g.setAttribute('color', new T.BufferAttribute(col,3)); g.scale(1.75,1.12,1.12); b.g.push(g); setSeg(S0);
  b.tube('#F04A24', [[1.1,0,.2],[2.4,0,.35],[4.2,0,.5]], .24).cyl('#FFF', [3,0,.4], .262, .14, [0,PI/2-.08,0]).cyl('#FFF', [3.35,0,.43], .262, .14, [0,PI/2-.08,0]).box('#F04A24', [4.35,0,.95], [.55,.12,1.1], [0,.35,0], .05).box('#F04A24', [3.9,0,.5], [.4,1.3,.08], 0, .03).cyl('#141F40', [0,0,1.3], .12, .55).sph('#FFC21E', [0,0,1.6], [.22,.22,.13]).box('#FFF', [.95,-1,-.12], [1.05,.1,.34], [0,0,.22], .05).sph('#16204A', [.02,-.93,.12], [.52,.24,.62]);
  for (const y of [-1,1]) { b.tube('#141F40', [[-1.75,y*.95,-1.25],[-1.5,y*.95,-1.52],[-1,y*.95,-1.55],[1.5,y*.95,-1.55]], .075); for (const x of [-.6,.7]) b.tube('#141F40', [[x,y*.6,-.8],[x,y*.95,-1.52]], .06); }
  b.mesh(H, GLOSS); label(H, 'PATRULHA', '#F04A24', [.965,-1.06,-.12], .25, [PI/2,0,.22]);
  H.rot = grp(H, [0,0,1.58]); const q = new Bk(); for (let k = 0; k < 3; k++) { const a = k*2*PI/3; q.box('#141F40', [1.75*cos(a),1.75*sin(a),0], [3.3,.26,.05], [0,0,a], .02).box('#FFC21E', [3.6*cos(a),3.6*sin(a),0], [.45,.27,.055], [0,0,a], .02); } q.mesh(H.rot);
  H.tail = grp(H, [4.35,-.2,.65]); new Bk().box('#141F40', [0,0,0], [.09,.04,1], 0, .015).box('#141F40', [0,0,0], [1,.04,.09], 0, .015).mesh(H.tail);
  piloto.root.position.set(.02,-1.02,-1.17); piloto.legs.forEach(l => l.visible = false); H.add(piloto.root); H.p = piloto;
  H.fly = s => { H.rot.rotation.z = s*23-.5; H.tail.rotation.y = s*31; }; return H;
}
// ---------- cenario ----------
export function praia(sc) {
  const b = new Bk(), sh = o => { const p = []; for (let x = -120; x <= 120; x++) p.push([x*.5, -8.6+o+.45*sin(x*.35)+.22*sin(x*.9+1)]); p.push([60,-70],[-60,-70]); return p; };
  b.poly('#F6D491', [[-70,-70],[70,-70],[70,40],[-70,40]], 0).poly('#E3BC78', sh(.9), .006); b.mesh(sc, new T.MeshLambertMaterial({ vertexColors: true }), false);
  const W = grp(sc); new Bk().poly('#FFF', sh(.32), .014).poly('#22C3EE', sh(0), .022).poly('#119FE0', sh(-2.4), .03).mesh(W, new T.MeshLambertMaterial({ vertexColors: true }), false);
  setSeg(10); const d = new Bk(); for (let k = 0; k < 30; k++) d.sph('#FFF', [rnd(-9,9),rnd(-22,-10),.04], [rnd(.25,.6),.05,.01]);
  for (let k = 0; k < 230; k++) { const r = rnd(.8,15), a = rnd(0,2*PI), y = r*sin(a), c = ['#E0B36E','#E8C27F','#FFF2D6'][rnd(0,3)|0]; const s = [rnd(.05,.1),rnd(.04,.07),.018]; if (y > -7.4) d.sph(c, [r*cos(a),y,.01], s, [0,0,rnd(0,3)]); } d.mesh(sc, MAT, false);
  setSeg(32); const h = new Bk(); for (const [x,y,s,c] of [[-14,30,9,'#16866A'],[3,34,11,'#1C7F86'],[17,31,9,'#16866A'],[-26,36,12,'#1C7F86'],[30,38,12,'#1C7F86']]) h.sph(c, [x,y,-1], [s*1.3,s*.7,s*.85]);
  for (let x = -20; x < 21; x += 3) h.sph(x % 2 ? '#1E9B5B' : '#25A862', [x,14.5+rnd(),0], [2.4,1.6,1+rnd()*.6]); h.mesh(sc, MAT, false);
  for (const [x,y,s] of [[-7.5,9.5,1.1],[-4.2,12,1.25],[6.5,10.5,1.15],[9.5,8,1],[1.8,12.5,1.2],[-10.5,6,1]]) { const lean = rnd() < .5 ? -.4 : .35, p = grp(sc, [x,y,0]); p.scale.setScalar(s); const q = new Bk(); setSeg(12); q.tube('#8A5030', [[0,0,-.1],[lean*.3,0,1.6],[lean,0,3.2],[lean*2.2,0,4.6]], .17);
    for (let k = 0; k < 9; k++) { const a = k*2*PI/9+rnd()*.3, L = 2.1+rnd()*.4, g = ['#1F9E4A','#35B34A','#168A48'][k%3], m = new T.Matrix4().compose(new T.Vector3(lean*2.2,0,4.65), new T.Quaternion().setFromEuler(E3([0,0,a])), new T.Vector3(1,1,1)); for (let j = 0; j < 8; j++) { const t = (j+.5)/8; q.sph(g, [L*t,0,.55*sin(t*2.6)-t*t*1.25], [.24,.36*sin(PI*(.15+t*.8))+.08,.05], [0,.1+t-.4,0]); q.g.at(-1).applyMatrix4(m); } }
    for (const a of [0,2.1,4.2]) q.sph('#6A3B22', [lean*2.2+.2*cos(a),.2*sin(a),4.45], .17); q.mesh(p); }
  for (const [x,y,c] of [[-6.8,5.6,'#FFB61E'],[6.9,5.2,'#F2402A'],[3.6,8.8,'#FFB61E'],[-3,8.6,'#2A7DE0'],[-8.2,-.6,'#F2402A'],[8.2,-1.6,'#2A7DE0']]) { const p = grp(sc, [x,y,0], [.1,.12,0]), q = new Bk().cyl('#FFF', [0,0,1.1], .045, 2.3); for (let i = 0; i < 10; i++) q.add(new T.ConeGeometry(1.35,.55,4,1,true,i*PI/5,PI/5).rotateX(PI/2), i%2 ? c : '#FFF', [0,0,2.28]); q.mesh(p, new T.MeshLambertMaterial({ vertexColors: true, side: T.DoubleSide })); const l = new Bk(); for (const dx of [-.5,.5]) l.box(c, [dx,-1,.18], [.6,1.5,.1], 0, .03); l.mesh(p); }
  setSeg(16); const n = new Bk(); for (let k = 0; k < 9; k++) { const cx = -24+k*6, cz = 15+rnd()*7; for (let j = 0; j < 4; j++) n.sph('#F4F9FF', [cx+j*1.5,46,cz+rnd()], [1.7,1,1+rnd()*.6]); } n.mesh(sc, FLAT, false).receiveShadow = false;
  const sg = new T.SphereGeometry(110, 32, 40).rotateX(PI/2), P = sg.attributes.position, C = new Float32Array(P.count*3), c0 = new T.Color('#9ADCFF'), c1 = new T.Color('#2E9BF0'); for (let i = 0; i < P.count; i++) { const c = c0.clone().lerp(c1, min(1,max(0,P.getZ(i)/110/.6))); C.set([c.r,c.g,c.b], i*3); } sg.setAttribute('color', new T.BufferAttribute(C,3)); sc.add(new T.Mesh(sg, new T.MeshBasicMaterial({ vertexColors: true, side: T.BackSide })));
  setSeg(28); return W;
}
export const caixa = (w, d, h) => new RoundedBoxGeometry(w,d,h,3,.1);
