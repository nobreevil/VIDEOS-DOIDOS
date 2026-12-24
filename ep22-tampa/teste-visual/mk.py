g=open('gente.js').read()
g=g.replace("export function jovem(v = {}) { const pele = '#f3bd98'","export function jovem(v = {}) { const pele = v.pele||'#f3bd98'",1)
i=g.index("export function jovem"); j=g.index("// ---- base para gente nova")
g=g[:i]+g[i:j].replace("'#3a2320'","(v.cab||'#3a2320')").replace("'#4d3029'","(v.cab2||'#4d3029')").replace("palp: '#e39f7c'","palp: v.palp||'#e39f7c'").replace("B('#ea9a80')","B(v.nz||'#ea9a80')")+g[j:]
g+="\nexport { olho, boca, E, B, mao };\n"
open('gente.js','w').write(g)
m=open('motor.js').read(); m=m.replace("W = 1920, H = 1080","W = 1080, H = 1920"); open('motor.js','w').write(m)
c=open('cenas.js').read(); c=c.replace("['v9a',307.8,","['v9a',307.8,",1); open('cenas.js','w').write(c)
f=open('fim.js').read(); i=f.index("  v9a(s,t) {"); j=f.index("\n",i)
f=f[:i]+open('cena.txt').read()+f[j:]
f="import * as GX from './gente.js';\n"+f; open('fim.js','w').write(f)
