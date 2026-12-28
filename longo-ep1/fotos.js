// As fotos da historia, feitas no proprio motor. Quadro 0 = todo mundo; 1 = sem o Kleber; 2 = sem o irmao. fotos.py corta a silhueta
import { X, S, E, M, T, U, cfg, pz, cam1, LUZ, ceu, coisa, lugar, mw, PI } from './nucleo.js'; import * as C from './cenarios.js'; import * as O from './coisas.js';
const RI = { boca: [.10,1,.58,0], lid: .10 }, NAD = { boca: [0,-.06,.30,0] }, q = s => Math.round(s*60);
const pac = (p,ry = 0) => { const o = coisa('pac',O.pacote); o.position.set(...p); o.rotation.set(0,ry,.1); };
// Luna abraca o Kleber de lado; ele segura o biscoito
const par = (s,{ x = 0, z = 0, y = 0, L = {}, K = {}, yl = .16, yk = -.10, d = 1.42, b = [.30,2.05,.62] } = {}) => { pz('l',1,{ x: x-d/2, z, y, yaw: yl },{ ...RI, incl: .06, cab: [0,.10,-.10], me: [-.78,2.15,.55], md: [.88,2.55,.20], olhar: [.05,.02], ...L }); if (q(s) !== 1) pz('k',1,{ x: x+d/2, z, y, yaw: yk },{ ...NAD, cab: [0,-.05,.05], me: [-.42,2.0,.50], md: [.40,1.95,.55], ...K }); if (q(s) !== 2) pac([x+d/2+b[0],y+b[1],z+b[2]],b[2] < 0 ? PI : 0); };
const sel = (p = [0,3.2,6.2],a = [0,2.75,0],l = 34) => () => cam1(0,p,p,a,a,l,.22);
const patio = m => { lugar('patio',C.patio,[0,4,0,30]); ceu(m||'dia'); LUZ.dia([0,2,0],9); };
export const G = {
 p1: [s => { lugar('ruaD',C.ruaDia,[0,4,-5,22]); ceu('dia'); LUZ.dia([0,2,0],9); par(s,{ z: 1 }); },sel([.3,3.3,7.2],[0,2.8,1])],
 p2: [s => { patio(); par(s,{ x: 1, z: -2, L: { md: [.88,2.55,.20], me: [-1.05,3.6,.3] } }); },sel([1.6,2.6,5.0],[.9,3.0,-2],40)],
 p3: [s => { lugar('aula',C.aula,[0,3,1,14]); cfg.espelho = [S.aula.chao]; cfg.chaoZ = -5; ceu(); LUZ.aula([0,2,1],9,{}); par(s,{ x: 0, z: 6.6 }); },sel([-.6,3.5,12.1],[0,2.9,6.6],38)],
 p4: [s => { lugar('quadra',C.quadra,[0,4,0,24]); cfg.espelho = [S.quadra.chao]; cfg.chaoZ = -9; LUZ.aula([0,3,1],10,{}); coisa('cesta',C.cesta).position.set(-6.4,0,-2); par(s,{ x: 0, z: 2, K: { incl: .05 }, L: { me: [-.9,1.9,.7] } }); },sel([.8,2.5,8.4],[-.2,3.0,2],40)],
 p5: [s => { lugar('telhado',C.telhado,[0,2,0,16]); ceu('tarde'); LUZ.tarde([0,2,0],9); par(s,{ x: 1, z: 0 }); },sel([0,3.3,6.0],[.9,3.0,0],38)],
 p6: [s => { lugar('casaF',C.casaFora,[0,4,0,20]); ceu('noite'); LUZ.noite([0,2,2],10,{ pts: [[[-1,4.4,7.5],'#ffd9a0',1.2,8],[[-2.6,3.4,-.6],'#ffb35c',1.3,6]] }); const f = coisa('folha',C.folha); f.position.set(.7,0,-1.8); par(s,{ x: -1, z: 3 }); },sel([-1.6,3.2,8.8],[-1,2.9,3],38)],
 p7: [s => { patio('manha'); LUZ.dia([0,2,3],9,{ dir: [-.45,.70,-.55] }); par(s,{ x: 0, z: 3, d: -1.42, yl: PI+.16, yk: PI-.10, b: [-.30,2.05,-.62], L: { me: [-1.0,3.5,.35] } }); },sel([-1,3.0,-3.6],[0,3.0,3],38)],
 p8: [s => { lugar('casaD',C.casaDentro,[0,3,0,13]); cfg.espelho = [S.casaD.chao]; cfg.chaoZ = -4; LUZ.casa([0,2,.4],6.5,{ pts: [[[0,5.7,.4],'#ffb45c',1.0,8],[[2,4,6],'#ffd9b0',.45,7]] }); par(s,{ x: 0, z: 3.4 }); },sel([.5,3.4,8.8],[0,2.9,3.4],38)],
 // a mae com o filho
 pm: [s => { lugar('casaD',C.casaDentro,[0,3,0,13]); cfg.espelho = [S.casaD.chao]; cfg.chaoZ = -4; LUZ.casa([0,2,.4],6.5,{ pts: [[[0,5.7,.4],'#ffb45c',1.0,8],[[2,4,6],'#ffd9b0',.45,7]] }); pz('m',1,{ x: -.72, z: 3.4, yaw: .30 },{ boca: [.06,1,.56,0], lid: .22, cab: [0,.05,-.12], me: [-.45,2.2,.60], md: [.90,2.55,.25] }); if (q(s) !== 1) pz('k',1,{ x: .72, z: 3.4, yaw: -.15 },{ ...NAD, me: [-.55,1.62,.16] }); },sel([0,3.4,8.6],[0,2.9,3.4],36)],
 // os dois irmaos pequenos
 pi: [s => { patio(); const i = q(s); if (i !== 1) pz('kp',1,{ x: -.74, z: 0, yaw: .22 },{ boca: [.12,1,.6,0], me: [-.7,2.6,.4], md: [.82,2.35,.20], cab: [0,.05,-.10] }); if (i !== 2) pz('ip',1,{ x: .74, z: 0, yaw: -.22 },{ boca: [.12,1,.6,0], md: [.7,2.6,.4], me: [-.62,1.75,.38], cab: [0,-.05,.10] }); },sel([0,2.5,5.6],[0,2.1,0],35)],
 // a turma
 pt: [s => { patio(); const l = (n,x,z,p = {},y = 0) => pz(n,1+x,{ x, z, y },{ boca: [.06,1,.52,0], ...p }); cx9(); l('p',-3.9,-3.2,{},1.1); l('a0',-2.3,-3.2,{},1.1); l('a3',-.7,-3.2,{},1.1); l('a5',.9,-3.2,{},1.1); l('a2',2.5,-3.2,{},1.1); l('a4',4.0,-3.2,{},1.1); l('a1',-3.1,-1.4); l('l',-1.5,-1.4); if (q(s) !== 1) l('k',.1,-1.4,NAD); l('d',1.7,-1.4,{ md: [.9,3.7,.2], boca: [.2,1,.6,0] }); },sel([0,3.6,9.8],[0,2.9,-2],34)],
 // a foto da calcada: ele quase sorri
 pc: [s => { lugar('casaF',C.casaFora,[0,4,0,20]); ceu('noite'); LUZ.noite([0,2,4],10,{ pts: [[[5.4,5.0,8.4],'#ffd9a0',1.5,9],[[-2.6,3.4,-.6],'#ffb35c',1.3,6]] }); coisa('folha',C.folha).position.set(.7,0,-1.8); pz('l',1,{ x: 3.1, z: 4.0, yaw: .2 },{ ...RI, incl: .1, cab: [0,.1,-.14], me: [-.75,2.2,.7], md: [.5,1.7,.3] }); if (q(s) !== 1) pz('k',1,{ x: 4.6, z: 4.0, yaw: -.1 },{ boca: [.0,.55,.40,0], sobr: [.5,-.1], lid: .3, cab: [0,-.08,.06] }); },sel([3.6,3.3,8.9],[3.8,3.0,4],36)]
};
const cx9 = () => coisa('degrau',sc => { const g = new T.Group(); sc.add(g); const m = new T.Mesh(new T.BoxGeometry(10.4,1.1,1.8),M('#a8693f',{ t: 1, c2: '#8a5232', p: [1,0,0,0] })); m.position.set(0,.55,-3.2); g.add(m); return g; });
