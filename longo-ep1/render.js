// uso: node render.js <pasta_saida> [f1,f2,... | cena1,cena2 | todos] [processos]
// O detector de colisoes (colisao.js) roda sempre antes. Em cena inteira ou 'todos', colisao na tela barra o render.
//   CHECA=1        so confere, sem renderizar (tambem roda a checa() do cenas.js, se existir)
//   MAOS=arquivo   so grava o giro das maos de cada quadro, para o alisa_maos.py
//   MESMO_ASSIM=1  renderiza mesmo com colisao
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const D = __dirname, N = process.env.NM || path.join(D,'node_modules'), [,,OUT,FR = 'todos',NP = '3'] = process.argv, { CHECA, MESMO_ASSIM, BRACO, PLANOS } = process.env;
fs.mkdirSync(OUT,{ recursive: true });
const tipo = p => p.endsWith('js') ? 'text/javascript' : p.endsWith('html') ? 'text/html' : 'application/octet-stream';
const s = http.createServer((q,r) => { const u = q.url.split('?')[0], p = u.startsWith('/nm/') ? path.join(N,u.slice(3)) : path.join(D,u === '/' ? 'index.html' : u); fs.readFile(p,(e,d) => { r.writeHead(e ? 404 : 200,{ 'content-type': tipo(p) }); r.end(d); }); }).listen(0);

async function abre() {
  const b = await chromium.launch(process.env.GPU ? { channel: 'chromium', args: ['--use-angle='+process.env.GPU,'--enable-gpu','--ignore-gpu-blocklist'] } : { args: ['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'] }), p = await b.newPage();
  p.on('console',m => { if (m.type() === 'error') console.log(m.text().slice(0,1500)); }); p.on('requestfailed',r => console.log('FALHOU',r.url())); p.on('response',r => { if (r.status() > 399) console.log(r.status(),r.url()); });
  p.on('pageerror',e => { console.log('ERRO',e.message); process.exit(1); });
  await p.goto(`http://localhost:${s.address().port}/?esc=${process.env.ESC||1}`); await p.waitForFunction('window.ok',null,{ timeout: 120000 });
  if (process.env.GPU) console.log('placa',await p.evaluate(() => { const g = document.createElement('canvas').getContext('webgl2'), e = g.getExtension('WEBGL_debug_renderer_info'); return e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : '?'; }));
  if (BRACO) await p.evaluate('globalThis.SO_BRACO=1');
  return p;
}
const cada = (paginas,quadros,faz) => { const fila = [...quadros]; return Promise.all(paginas.map(async p => { while (fila.length) await faz(p,fila.shift()); })); };

// junta quadro a quadro em uma linha por par, com os trechos em que acontece
function resumo(achados) {
  const pares = new Map(); for (const { q, c } of achados) { const k = c.quem+' x '+c.com; if (!pares.has(k)) pares.set(k,{ k, qs: new Set(), f: 0 }); const o = pares.get(k); o.qs.add(q); if (c.f > o.f) Object.assign(o,{ f: c.f, pior: q, em: c.em }); }
  return [...pares.values()].sort((a,b) => b.f-a.f).map(o => { const t = []; for (const q of [...o.qs].sort((a,b) => a-b)) { if (t.length && q === t.at(-1)[1]+1) t.at(-1)[1] = q; else t.push([q,q]); } return `COLISAO ${o.k} | fundura ${o.f.toFixed(2)} | quadros ${t.map(([a,b]) => a === b ? a : a+'-'+b).join(',')} | pior: quadro ${o.pior} em ${o.em.join(',')}`; });
}
async function confere(paginas,quadros) {
  const achados = []; let gente = 0; await cada(paginas,quadros,async (p,q) => { const r = await p.evaluate(f => colisoes(f),q); gente = Math.max(gente,r.gente); for (const c of r.L) achados.push({ q, c }); });
  const tela = resumo(achados.filter(a => a.c.tela)), fora = resumo(achados.filter(a => !a.c.tela)); tela.forEach(l => console.log(l));
  if (!gente) console.log('AVISO: o detector nao achou nenhum personagem nesses quadros');
  console.log(`DETECTOR: ${quadros.length} quadros conferidos, ${tela.length} colisoes na tela, ${fora.length} fora da tela`);
  const arq = path.join(OUT,'colisoes.txt'); fs.writeFileSync(arq,[`${quadros.length} quadros conferidos`,'','NA TELA',...tela,'','FORA DA TELA (nao barra o render)',...fora,''].join('\n')); console.log('relatorio:',arq);
  return tela.length;
}

(async () => {
  const t0 = Date.now(), fim = c => { console.log('segundos',(Date.now()-t0)/1000); process.exit(c); }, paginas = await Promise.all([...Array(+NP)].map(abre)), p = paginas[0];
  if (PLANOS) { for (const n of ['vila','escola','casa','praca','rua','velha']) for (const l of await p.evaluate(n => X.coplana(n),n)) console.log(l); process.exit(0); }
  const total = await p.evaluate('X.total()'), avulsos = /^\d/.test(FR), quadros = FR === 'todos' ? [...Array(total).keys()] : avulsos ? FR.split(',').map(Number) : (await Promise.all(FR.split(',').map(c => p.evaluate(c => X.cena(c),c)))).flat();
  if (process.env.MAOS) { const l = []; await cada(paginas,quadros,async (p,f) => { l.push(...await p.evaluate(f => X.maos(f),f)); }); fs.writeFileSync(process.env.MAOS,l.map(x => JSON.stringify(x)).join('\n')); fim(0); }
  if (CHECA && await p.evaluate('!!X.checa')) { await Promise.all(paginas.map(p => p.evaluate('globalThis.SEM_IMG=1'))); await cada(paginas,quadros,async (p,f) => { for (const l of await p.evaluate(f => X.checa(f),f)) console.log(l); }); await Promise.all(paginas.map(p => p.evaluate('globalThis.SEM_IMG=0'))); }
  const n = await confere(paginas,quadros); if (CHECA) fim(n ? 2 : 0);
  if (n && !avulsos && !MESMO_ASSIM) { console.log('RENDER BARRADO: corrigir as colisoes, ou declarar em "contatos" no cenas.js as que sao de proposito'); fim(2); }
  await cada(paginas,quadros,async (p,f) => fs.writeFileSync(`${OUT}/${String(f).padStart(5,'0')}.jpg`,Buffer.from(await p.evaluate(f => X.quadro(f),f),'base64')));
  fim(0);
})().catch(e => { console.log(e.message); process.exit(1); });
