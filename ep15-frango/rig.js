// Boneco v2: cotovelo/joelho com IK, palpebras, bochechas, inercia por mola
import { VIDA } from './vida.js';
import { Toon } from './luz.js';
import { T, Bk, grp, label, blob, MAT, GLOSS, sin, cos, PI, abs, max, min } from './motor.js';
const OLHO = new Toon({ vertexColors: true, esp: .6, emissive: 0x2a2a30 });
export const cl = (x,a=0,b=1) => max(a,min(b,x)), ez = t => { t = cl(t); return t*t*(3-2*t); }, bk = (t,k=1.7) => { t = cl(t); return 1+(k+1)*(t-1)**3+k*(t-1)**2; }, out = t => 1-(1-cl(t))**3, mix = (a,b,t) => Array.isArray(a) ? a.map((v,i) => v+(b[i]-v)*t) : a+(b-a)*t;
// K(s, t0,v0, t1,v1, ...): chaves com suavizacao;  KB: com antecipacao/passada do ponto
const kf = E => (s, ...k) => { if (s <= k[0]) return k[1]; for (let i = 2; i < k.length; i += 2) if (s < k[i]) return mix(k[i-1], k[i+1], E((s-k[i-2])/(k[i]-k[i-2]))); return k.at(-1); };
export const K = kf(ez), KB = kf(bk), KO = kf(out);
// resposta de mola (inercia): segue fn com atraso e balanco. Deterministica por quadro
export const mola = (fn, s, f = 3.2, z = .32) => { const w = 2*PI*f, dt = 1/120; let x = fn(0), v = 0; for (let t = 0; t < s; t += dt) { v += ((fn(t)-x)*w*w - 2*z*w*v)*dt; x += v*dt; } return x; };
// corrida de desenho animado: joelho alto, tronco na frente e os dois pes no ar
export const corre = (s, f = 3.1) => { const w = s*f*2*PI, a = sin(w), b = -a, pe = (v,q) => [v*-.44,.1+max(0,cos(q))*.34,-v*.9]; const e = pe(a,w), d = pe(b,w+PI); return { pE: [-.15,e[0],e[1],e[2]], pD: [.15,d[0],d[1],d[2]], h: .03+.09*abs(cos(w)), inc: [.3,.05*a,.16*a], cab: [-.22,0,-.12*a], mE: [-.42,-.12+a*.5,.86+a*.16], mD: [.42,-.12+b*.5,.86+b*.16], cot: 1 }; };
const V = (...a) => new T.Vector3(...a), DN = V(0,0,-1), D = V(), P = V(), EL = V(), Q = new T.Quaternion();
const seg = (m, a, b, th = 1) => { D.subVectors(b,a); const l = D.length() || 1e-4; D.divideScalar(l); m.position.copy(a); m.quaternion.setFromUnitVectors(DN,D); m.scale.set(th,th,l); };
const membro = (par, c1, r1, c2, r2, L1, L2) => { const o = { L1, L2 }; o.a = new Bk().cyl(c1,[0,0,-.5],r1,1,0,r1*1.08).mesh(par); o.b = new Bk().cyl(c2,[0,0,-.5],r2*.92,1,0,r2).mesh(par); o.s = new Bk().sph(c1,[0,0,0],r1*1.12).mesh(par); o.j = new Bk().sph(c1,[0,0,0],r1*1.0).mesh(par);
  o.set = (A, B, pole) => { D.subVectors(B,A); let d = D.length(); const st = max(1,d/((L1+L2)*.995)), l1 = L1*st, l2 = L2*st; d = max(d,.02); D.normalize(); const a = (l1*l1-l2*l2+d*d)/(2*d), h = Math.sqrt(max(0,l1*l1-a*a)); P.copy(pole).addScaledVector(D,-pole.dot(D)).normalize(); EL.copy(A).addScaledVector(D,a).addScaledVector(P,h); const th = 1/Math.sqrt(st); o.s.position.copy(A); o.j.position.copy(EL); o.j.scale.setScalar(th); const e = EL.clone(); seg(o.a,A,e,th); seg(o.b,e,B,th); return e; }; return o; };
const TIPOS = {
  menino: { skin: '#EE9C62', shirt: '#12B5BE', pants: '#2A3A78', shoes: '#F4F0E6', hair: '#3A1D1E', cap: '#F2402A', collar: '#FFF', estilo: 'bone' },
  velho: { skin: '#AE6B40', shirt: '#FF7038', pants: '#2A3A78', shoes: '#7A4A2C', hair: '#FFF', collar: '#1B2347', estilo: 'velho' },
  entregador: { skin: '#C98552', shirt: '#E5322B', pants: '#22262F', shoes: '#22262F', hair: '#2B1A1E', cap: '#E5322B', collar: '#FFF', estilo: 'bone', emblema: '#FFF' },
};
export function boneco(tipo, opt = {}) {
  const k0 = { ...(TIPOS[tipo] ?? {}), ...opt }, M = tipo === 'menino', VE = k0.estilo === 'velho', BO = k0.estilo === 'bone', r = grp(), p = { root: r, k: k0, tipo, fase: opt.fase ?? 0 };
  p.sombra = blob(r, .5); const B = p.B = grp(r, [0,0,.55]);
  const b = new Bk().box(k0.shirt,[0,0,.31],[.72,.47,.68],0,.15).box(k0.pants,[0,0,-.01],[.68,.45,.17],0,.07).cyl(k0.skin,[0,0,.67],.13,.2).cyl(k0.collar ?? k0.shirt,[0,0,.63],.2,.08);
  if (VE) for (const x of [-1,1]) for (let i = 0; i < 4; i++) b.sph('#FFF4DC',[x*.14,-.24,.17+i*.12],[.032,.02,.032]);
  if (M) b.box('#0B8790',[.18,-.237,.38],[.17,.02,.18],0,.01).box('#FFF',[.18,-.245,.47],[.18,.02,.025],0,.01);
  if (k0.gravata) b.box('#0B0D16',[0,-.245,.36],[.1,.02,.4],0,.01).box('#0B0D16',[0,-.25,.57],[.13,.03,.09],0,.02);
  if (k0.saia) b.cyl(k0.saia,[0,.0,-.17],.5,.4,0,.35).cyl('#FFF',[0,0,-.36],.505,.035);
  b.mesh(B);
  p.br = [-1,1].map(x => membro(B, k0.shirt, .115, k0.manga ? k0.shirt : k0.skin, .085, .28, .28));
  p.mao = [-1,1].map(x => { const g = grp(B), m = new Bk().sph(k0.skin,[0,0,-.05],[.105,.12,.125]).sph(k0.skin,[0,-.1,-.02],[.045,.07,.05],[-.5,0,0]).mesh(g); const ab = new Bk().sph(k0.skin,[0,0,-.04],[.075,.115,.105]); for (const [an,l] of [[-1.15,.13],[-.38,.17],[0,.19],[.38,.17]]) { const y = sin(an), z = -cos(an); ab.tube(k0.skin,[[0,y*.06,-.04+z*.05],[0,y*(.09+l*.45),-.04+z*(.05+l*.5)],[0,y*(.1+l*.8),-.04+z*(.05+l*.85)]],.036); } g.ab = ab.mesh(g); g.ab.visible = false; g.dedo = new Bk().cyl(k0.skin,[0,-.03,-.2],.036,.2).sph(k0.skin,[0,-.03,-.3],.037).mesh(g); g.dedo.visible = false; g.m = m; return g; });
  p.pe = [-1,1].map(x => membro(r, k0.pants, .13, k0.pants, .12, .24, .24)); p.sap = [-1,1].map(x => { const g = grp(r); new Bk().box(k0.shoes,[0,-.07,0],[.25,.42,.18],0,.08).mesh(g); return g; });
  const h = p.C = grp(B,[0,0,.67]), hm = new Toon({ vertexColors: true }), k = new Bk(); p.hm = hm;
  k.sph(k0.skin,[0,0,.42],[.5,.46,.46]).sph(k0.skin,[0,-.47,.36],[.075,.07,.06]); for (const x of [-1,1]) k.sph(k0.skin,[x*.5,.02,.38],[.08,.06,.11]);
  if (VE) { for (const x of [-1,1]) k.sph('#FFF',[x*.45,.1,.5],[.14,.24,.24]); k.sph('#FFF',[0,.14,.46],[.47,.38,.4]); for (const x of [-1,1]) { k.add(new T.TorusGeometry(.17,.019,8,28).rotateX(PI/2),'#8A4A32',[x*.19,-.49,.45],[1,1,1],[0,0,x*.28]); k.sph('#FFF',[x*.1,-.475,.265],[.13,.05,.05],[0,x*.45,0]); } k.box('#8A4A32',[0,-.52,.47],[.07,.02,.025],0,.008); }
  else if (k0.estilo === 'bone') { for (const x of [-1,1]) k.box(k0.hair,[x*.44,.08,.56],[.14,.42,.3],0,.06); k.sph(k0.hair,[0,.09,.5],[.51,.44,.42]); if (M) { for (const x of [-.27,0,.2]) k.sph(k0.hair,[x,-.4,.63],[.16,.07,.06],[0,x,0]); for (const x of [-1,1]) for (const [a,c] of [[.3,.3],[.36,.25]]) k.sph('#B5602F',[x*a,-.46*Math.sqrt(1-(a/.5)**2-((c-.42)/.46)**2)-.004,c],[.018,.012,.018]); } }
  else { k.sph(k0.hair,[0,.1,.54],[.53,.45,.42]); for (const x of [-.22,.05,.28]) k.sph(k0.hair,[x,-.3,.8],[.2,.18,.1],[.5,x,0]); if (k0.estilo === 'coque') { k.sph(k0.hair,[0,.12,1.05],.2); for (const x of [-1,1]) k.sph(k0.hair,[x*.45,.05,.35],[.12,.2,.3]).sph('#FFD35A',[x*.5,-.04,.24],.045); } if (k0.estilo === 'topete') k.sph(k0.hair,[.05,-.2,.95],[.3,.28,.16],[.4,.2,0]); }
  k.mesh(h, hm);
  p.chapeu = grp(h,[0,.05,.68]); const q = new Bk();
  if (VE) q.cyl('#E9C878',[0,-.03,.08],.72,.05,[.06,0,0]).cyl('#5A2F2A',[0,-.03,.14],.445,.1,[.06,0,0]).cyl('#F0D58C',[0,-.03,.26],.44,.2,[.06,0,0],.42);
  if (k0.estilo === 'bone') { q.sph(k0.cap,[0,0,.04],[.56,.55,.25],[.1,0,0]).sph(k0.cap,[0,-.45,-.01],[.42,.33,.055],[.22,0,0]).sph(k0.cap,[0,0,.29],[.05,.05,.03]).sph('#FFF',[0,-.47,.13],[.12,.04,.1],[-.5,0,0]); if (M) q.sph('#FFC21E',[0,-.5,.135],[.065,.03,.055],[-.5,0,0]); }
  if (q.g.length) q.mesh(p.chapeu);
  p.olho = [-1,1].map(x => { const e = grp(h,[x*.18,-.395,.46]); new Bk().sph('#FFF',[0,0,0],[.115,.075,.145],[0,0,x*.25]).mesh(e,OLHO,false); const pu = grp(e); new Bk().sph('#10142B',[0,-.062,0],[.06,.03,.08]).sph('#FFF',[.022,-.09,.035],[.018,.01,.022]).mesh(pu,GLOSS,false); const o = grp(e,[0,0,0],[0,0,x*.25]); o.scale.set(.124,.088,.156); const l = grp(o), c = new T.Color(k0.skin).multiplyScalar(.9); new Bk().add(new T.SphereGeometry(1,24,12,0,2*PI,0,PI/2), '#'+c.getHexString()).mesh(l,hm,false); return { e, pu, l }; });
  p.sob = [-1,1].map(x => { const w = grp(h,[x*.19,-.45,M ? .625 : .66]); new Bk().box(k0.hair,[0,0,0],[.2,.06,.055],[0,0,x*.3],.025).mesh(w,MAT,false); return w; });
  p.bo = [-1,1].map(x => { const g = grp(h,[x*.24,-.3,.24]); new Bk().sph(k0.skin,[0,0,0],[.17,.15,.15]).mesh(g,hm,false); return g; });
  const mz = VE ? .16 : .19, mo = f => { const g = grp(h,[0,-.44,mz]); f(new Bk()).mesh(g,MAT,false); return g; }, L = '#5A2A22';
  p.bocas = { reta: mo(q => q.box(L,[0,0,0],[.17,.03,.03],0,.012)), sorriso: mo(q => q.tube(L,[[-.13,.03,.045],[-.065,0,-.01],[0,-.012,-.028],[.065,0,-.01],[.13,.03,.045]],.016)), triste: mo(q => q.tube(L,[[-.11,.02,-.045],[0,-.012,.012],[.11,.02,-.045]],.016)), fala: mo(q => q.sph('#6B1F24',[0,.01,0],[.13,.045,.09]).sph('#FFF',[0,-.004,.055],[.095,.034,.022]).sph('#F0706A',[0,-.01,-.05],[.075,.03,.03])), dentes: mo(q => q.box(L,[0,.005,0],[.3,.05,.12],0,.05).box('#FFF',[0,-.012,0],[.26,.04,.085],0,.03).box('#C9CCD8',[0,-.034,0],[.25,.004,.01],0,.002)), bico: mo(q => q.sph(L,[0,0,0],[.045,.03,.035])) };
  if (M || k0.bigode) { p.big = grp(h,[0,-.485,.275]); const w = new Bk(); for (const x of [-1,1]) w.tube('#17131A',[[x*.02,0,0],[x*.12,-.005,-.045],[x*.22,.03,-.02],[x*.29,.07,.06]],.034); w.mesh(p.big); }
  p.pose = (o = {}) => {
    const s = o.s ?? 0, f = p.fase, res = o.parado ? 0 : 1; r.visible = true; r.position.set(o.x ?? 0, o.y ?? 0, o.z ?? 0); r.rotation.set(0,0,o.rz ?? 0); if (VIDA.grava) { p._o = o; return p; } const N0 = [0,0,0,0], dn = p.din ?? { cab: N0, chap: N0, big: N0, est: 0, olho: 0, dip: 0, pisca: 0, mao: [N0,N0], vm: N0, fala: 0, voz: o.voz ?? 0 }, pes = res*(o.pE ? 0 : 1)*sin(s*1.15+f*2.1); const q = o.sq ?? 1; r.scale.set(1/Math.sqrt(q),1/Math.sqrt(q),q).multiplyScalar(o.esc ?? 1);
    const br = res*.012*sin(s*4+f*3), i = o.inc ?? [0,0,0]; B.position.set((o.hx ?? 0)+pes*.022, o.hy ?? 0, .55+(o.h ?? 0)); B.rotation.set(i[0]+dn.fala*.03,i[1]-pes*.022,i[2]); const es = 1+dn.est; B.scale.set((1-br)/Math.sqrt(es),(1+br*2)/Math.sqrt(es),(1+br)*es);
    const c = o.cab ?? [0,0,0]; h.rotation.set(c[0]+res*.02*sin(s*2.3+f)+dn.cab[0]+dn.dip-dn.fala*.09, c[1]+res*.025*sin(s*1.7+f*2)+pes*.03+dn.cab[1]+dn.fala*.05*sin(s*3.1+f), c[2]+res*.02*sin(s*1.3+f)+dn.cab[2]); h.scale.set(1-dn.voz*.02,1,1+dn.voz*.045).multiplyScalar(o.cabEsc ?? 1);
    [o.mE ?? [-.5,-.08,.52+br*2], o.mD ?? [.5,-.08,.52+br*2]].forEach((t,j) => { const x = j ? 1 : -1, A = V(x*.36,0,.5), H = V(t[0],t[1],t[2]-.55), e = p.br[j].set(A,H,V(x*(o.cot ?? .8),.7,-.5)); const g = p.mao[j]; D.subVectors(H,e).normalize(); g.position.copy(H); D.x += dn.mao[j][0]; D.y += dn.mao[j][1]; D.z += dn.mao[j][2]; D.normalize(); g.quaternion.setFromUnitVectors(DN,D); g.scale.setScalar(o.maoEsc ?? 1); g.dedo.visible = !!(j ? o.dD : o.dE); const ab = !g.dedo.visible && (o.abre ?? (o.cot === .1 || dn.vm[j] > 3)); g.ab.visible = ab; g.m.visible = !ab; });
    B.updateMatrix(); [o.pE ?? [-.17,0,.09], o.pD ?? [.17,0,.09]].forEach((t,j) => { const x = j ? 1 : -1, A = V(x*.17,0,-.03).applyMatrix4(B.matrix), F = V(...t); p.pe[j].set(A,V(t[0],t[1],t[2]+.05),V(x*.1,o.jo ?? -1,.15)); p.sap[j].position.copy(F); p.sap[j].rotation.set(t[3] ?? 0,0,t[4] ?? x*.12); });
    const sac = res && !o.semPiscar ? Math.floor(s*1.4+f*.37) : 0, sa = sac ? [((sac*7919+f*31) % 13)/13-.5,((sac*104729+f*17) % 11)/11-.5] : [0,0], o0 = o.olhar ?? [0,0], ol = [max(-.44,min(.44,o0[0]+dn.olho+sa[0]*.1)),o0[1]+sa[1]*.06]; let l = o.palp ?? .12; if (dn.pisca && !Array.isArray(l) && !o.semPiscar) l = max(l,dn.pisca*.8); const T0 = (s+f*1.7) % 2.6; if (!o.semPiscar && T0 < .16) l = max(l,1-abs(T0-.08)/.08); const oe = o.olhoEsc ?? 1;
    p.olho.forEach((e,j) => { e.pu.rotation.set(-ol[1],0,ol[0]); e.pu.scale.set(o.pup ?? 1,1,o.pup ?? 1); e.e.scale.setScalar(oe); e.l.rotation.x = (.45+(Array.isArray(l) ? l[j] : l)*2.7); });
    const so = o.sob ?? [0,0]; p.sob.forEach((w,j) => { w.rotation.set(0,(j ? 1 : -1)*so[0]*(BO ? .45 : 1),0); w.position.z = (BO ? .615 : .66)+(so[1]+dn.fala*.035)*(BO ? .3 : 1); });
    let [bn,bw=1,bh=1] = [].concat(o.boca ?? 'reta'); if (o.voz > .1) { bn = 'fala'; const q = VIDA.bri; bw = .62+q*.75; bh = (.28+dn.voz*1.35)*(1.15-q*.35); } for (const n in p.bocas) { const g = p.bocas[n]; g.visible = n === bn; g.scale.set(bw,1,bh); }
    const bo = o.boch ?? 0; p.bo.forEach((g,j) => { g.visible = bo > .02; g.scale.setScalar(.6+bo*.75); }); const v = o.verm ?? 0; hm.color.setRGB(1,1-v*.45,1-v*.5);
    if (p.big) p.big.visible = !!o.big || !!k0.bigode; const ch = o.chap ?? [0,0,0]; p.chapeu.visible = !o.semChapeu; p.chapeu.position.z = .68+(ch[2] ?? 0)+dn.chap[2]; p.chapeu.rotation.set(ch[0]+dn.chap[0],ch[1]+dn.chap[1],dn.chap[3]); if (p.big) p.big.rotation.set(dn.big[1],0,dn.big[0]);
    p.sombra.visible = !o.semSombra; p.sombra.position.set(0,0,.03-(o.z ?? 0)); p.sombra.scale.setScalar(max(.2,1-(o.z ?? 0)*.25)); return p; };
  r.visible = false; return p;
}
// caminhada com pes que pisam de verdade
export const passo = (s, f = 1.6, L = .3, H = .2) => { const u = j => { const t = (s*f+j*.5) % 1; return t < .5 ? [mix(-L,L,t*2),0] : [mix(L,-L,(t-.5)*2), sin((t-.5)*2*PI)*H]; }, a = u(0), b = u(1), w = s*f*2*PI; return { pE: [-.17,a[0],.09+a[1],-a[1]*1.5], pD: [.17,b[0],.09+b[1],-b[1]*1.5], h: -.05+.05*abs(cos(w)), mE: [-.5,-b[0]*1.0-.08,.6], mD: [.5,-a[0]*1.0-.08,.6], inc: [.08,.05*sin(w),.08*sin(w)] }; };
