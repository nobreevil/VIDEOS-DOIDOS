// carrinho de mao empurrado pelo Kleber (usado na quadra e no patio)
import * as N from './nucleo.js'; import * as O from './coisas.js';
const { corpo, coisa, andando, pz, cur, PI, sin } = N;
export const empurra = (t,L,d) => { const p = andando(d,.9,1.7), c = coisa('carro',O.carrinho); c.position.set(...corpo(L,[0,0,5.15])); c.rotation.set(0,L.yaw-PI/2,.02*sin(d*5)); c.roda.rotation.z = -d/.62; pz('k',t,L,{ ...p, hip: [p.hip[0],p.hip[1]-.03,-.05], peito: [p.peito[0],p.peito[1]-.04,.16], me: [-.80,1.93+cur('k'),.60], md: [.80,1.93+cur('k'),.60], fe: .9, fd: .9, cab: [.05,0,0], lid: .28, brilho: 1 }); return c; };
// pernas de quem vai sentado dentro do carrinho: joelho dobrado, pe apoiado no fundo da cacamba
export const PERNA = { pe: [-.19,1.30,.52,-.20,-.06], pd: [.19,1.30,.52,-.20,.06] };
