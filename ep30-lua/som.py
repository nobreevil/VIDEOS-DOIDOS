# Som do EP30: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=176; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); A={n:le(n) for n in ('t1','t2','t3','paiv','lua3','lua','lua2','fone')}; env={}; VO=np.zeros(len(L)); I={}; at=0
VE={n:v for n,_,v in D['SC']}
for n,d,_ in D['SC']: I[n]=round(at,3); at+=d
FIM=round(at,3); # voz da Lua: a doce por cima e uma grossa por baixo, com eco de ceu; fone: caixinha de robo
def filt(f,e): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-af',e,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
def eco(x,d=1.6,k=.35):
    n=int(d*SR); h=np.random.default_rng(3).normal(size=n)*np.exp(-np.arange(n)/SR*4.2); h/=np.sqrt((h**2).sum()); m=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(h,m),m)[:len(x)]; return x+k*y
def grosso(f,r): return filt(f,f'aresample={SR},asetrate={int(SR*r)},aresample={SR},atempo={max(.5,1/r/1.0) if 1/r<=2 else 2}')
_a=A['lua']; _b=grosso('lua',.56); _c=grosso('lua',.80); _n=min(len(_a),len(_b),len(_c)); LU=_a[:_n]*.75+_b[:_n]*1.15+_c[:_n]*.55; A['lua']=eco(np.tanh(LU*2.2)/2.2,1.8,.42)
_a=A['lua2']; _b=grosso('lua2',.56); _c=grosso('lua2',.80); _n=min(len(_a),len(_b),len(_c)); A['lua2']=eco(np.tanh((_a[:_n]*.75+_b[:_n]*1.15+_c[:_n]*.55)*2.2)/2.2,1.8,.42)
_a=A['lua3']; _b=grosso('lua3',.62); _n=min(len(_a),len(_b)); A['lua3']=eco(np.tanh((_a[:_n]*1.0+_b[:_n]*.75)*2)/2,1.8,.40)
_x=filt('paiv','highpass=f=260,lowpass=f=3400'); A['eco']=eco(np.concatenate([_x[:int(2.12*SR)],np.zeros(int(.6*SR))]),2.6,1.1)
_x=filt('fone','highpass=f=420,lowpass=f=4200'); A['fone']=np.tanh(_x*5)/5*(1+.35*np.sign(np.sin(2*np.pi*92*np.arange(len(_x))/SR)))
F=[[f,a,b,round(I[c]+o,3),q,v] for f,a,b,c,o,q,v,_ in D['F']]
def corta(x,s):  # acha o ponto mais quieto perto do corte
    a=max(0,int((s-.07)*SR)); b=min(len(x),int((s+.07)*SR)); w=480
    if b-a<w*2: return min(len(x),max(0,int(s*SR)))
    e=[np.abs(x[i:i+w]).mean() for i in range(a,b-w,w//2)]; return a+int(np.argmin(e))*(w//2)+w//2
for f,a,b,at,q,vol in F:
    x=A[f]; i=corta(x,a) if a>.05 else 0; j=corta(x,b); y=x[i:j].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.62; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at0=at+(i/SR-a)
    add(y,at0,vol*.95); p=int(at0*SR); VO[p:p+len(y)]+=np.abs(y); e=env.setdefault(q,[0]*(DUR*60+60))
    for g in range(int(at0*60),min(len(e),int((at0+len(y)/SR)*60)+1)):
        s=int((g/60-at0)*SR); z=y[max(0,s-600):max(0,s)+1400]; e[g]=round(float(min(1,np.sqrt((z**2).mean())*4.2)),3) if len(z) else 0
leg=[[w,round(at+x-a,3),round(at+y-a,3),q] for (f,a,b,at,q,_),l in zip(F,D['F']) for w,x,y in l[7]]
for a,c in zip(leg,leg[1:]): a[2]=min(a[2],c[1]) # corta legenda antes da proxima
open('tempo.js','w').write('export default '+json.dumps({'sc':[[n,I[n],round(I[n]+d,3)] for n,d,_ in D['SC']],'vel':VE,'env':env,'leg':leg},ensure_ascii=False)+';')
VZ=L.copy(); VOZR=R.copy(); furt=le('furtiva'); praca=le('praca'); tensa=le('tensa'); canto=le('canto'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7); m=praca
def mus(de,at,ate,v,ent,sai,m=m):
    n=int((ate-at)*SR); x=m[int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); add(x*du[i:i+n],at,v)
#MUS
grave=lambda s,v=.8: (lambda v: (add(fq(38+70*np.exp(-t(1.3)*14))*np.exp(-t(1.3)*3.2),s,v),add(rui(.5,80,900)*np.exp(-t(.5)*11),s,v*.35)))(v*.7)
def cora(s,v=.4):
    for d,k in ((0,1),(.2,.7)): add(fq(42+38*np.exp(-t(.25)*30))*np.exp(-t(.25)*15),s+d,v*k)
def pano(s,v=.06,d=.3): add(rui(d,500,3500)*np.sin(np.pi*t(d)/d),s,v)
def plim(s,f,v=.12,d=.5): q=t(d); add((np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*2.01*f*q))*np.minimum(1,q*300)*np.exp(-q*7),s,v)
def nasce(s): plim(s,988,.07,.4); plim(s+.07,1480,.06,.6)   # numero aparece
def cai(s): plim(s,740,.13,.5); plim(s+.12,494,.13,.9); add(fq(110*np.exp(-t(.4)*4)+40)*np.exp(-t(.4)*8),s+.1,.5)   # numero desce
def sobe(s,k=0): plim(s,784*2**(k/12),.1,.5); plim(s+.07,1175*2**(k/12),.09,.7)
def tac(s,v=.12): add(rui(.04,900,5000)*np.exp(-t(.04)*110),s,v)
def toc(s,v=.5): add(fq(190*np.exp(-t(.16)*8)+70)*np.exp(-t(.16)*30),s,v); add(rui(.05,300,2000)*np.exp(-t(.05)*70),s,v*.5)
def passo(s,v=.12): add(rui(.09,90,700)*np.exp(-t(.09)*55),s,v)
def fone(a,b,v=.05):
    q=t(b-a); g=(np.sin(2*np.pi*6*q)>0)*((q%1.0)<.62); add((np.sin(2*np.pi*1250*q)+np.sin(2*np.pi*1600*q)*.8)*g,a,v)
def caixa(s,v=.16,p=0): add(rui(.14,700,7000)*np.exp(-t(.14)*26),s,v,p); add(fq(230*np.exp(-t(.1)*9)+90)*np.exp(-t(.1)*30),s,v*.8,p)
def bumbo(s,v=.45): add(fq(45+110*np.exp(-t(.25)*32))*np.exp(-t(.25)*13),s,v)
def prato(s,v=.05,d=.5,p=0): add(rui(d,5000,14000)*np.exp(-t(d)*7),s,v,p)
def lata(s,v=.3):
    q=t(.9)
    for f,k in ((410,1),(673,.7),(1090,.6),(1711,.35)): add(np.sin(2*np.pi*f*q)*np.exp(-q*(6+f/400)),s,v*k*.4)
    add(rui(.05,400,4000)*np.exp(-t(.05)*60),s,v)
def chuva(a,b,v,ent=.15,sai=.3):  # chuva: chiado + pingos soltos
    d=b-a; n=int(d*SR); x=rui(d,900,9000)*.55+rui(d,180,1200)*.5; g=np.zeros(n)
    for k in range(int(d*70*v)):
        i=rg.integers(0,max(1,n-900)); g[i:i+900]+=rg.uniform(.2,.9)*np.exp(-np.arange(900)/140)*np.sin(np.arange(900)*rg.uniform(.08,.3))
    x=x*.5+g*.10; e,f=int(ent*SR),int(sai*SR); x[:e]*=np.linspace(0,1,e); x[-f:]*=np.linspace(1,0,f); i=int(a*SR); add(x*(1-1.25*(1-du[i:i+n])),a,v*.62)
def trovao(s,v=.8,d=2.6):
    q=t(d); add(rui(d,28,260)*np.exp(-q*1.7)*(1+.5*np.sin(q*17)*np.exp(-q)),s,v); add(rui(.35,300,6000)*np.exp(-t(.35)*13),s,v*.45); grave(s,v*.5)
def pingo(s,v=.4):
    q=t(.22); add(np.sin(2*np.pi*(900+900*q/.22)*q)*np.exp(-q*24),s,v); add(rui(.03,1500,7000)*np.exp(-t(.03)*120),s,v*.4)
def guarda(s,v=.3): add(rui(.16,120,1500)*np.sin(np.pi*np.minimum(1,t(.16)/.05)/2)*np.exp(-t(.16)*22),s,v); tac(s+.05,v*.5)
def palmas(a,b,v=.1):
    for k in range(int((b-a)*55)): s=rg.uniform(a,b); add(rui(.05,700,4000)*np.exp(-t(.05)*90),s,v*rg.uniform(.3,1),rg.uniform(-.7,.7))
S=lambda n,o=0: I[n]+o/VE[n]
#MUSICA: pedacos da trilha casados com as cenas
def liso(a,b,f0,f1,v,sa=.2,en=.1):
    d=b-a; x=rui(d,f0,f1); e,z=int(en*SR),int(sa*SR); x[:e]*=np.linspace(0,1,e); x[-z:]*=np.linspace(1,0,z); add(x,a,v)
def frita(a,b,v=.05):
    liso(a,b,2500,9000,v)
    for k in range(int((b-a)*16)): add(rui(.02,2000,8000)*np.exp(-t(.02)*200),rg.uniform(a,b-.05),v*rg.uniform(1,3))
def bipe(s,v=.12): q=t(.13); add(np.sin(2*np.pi*1900*q)*np.minimum(1,q*400)*np.minimum(1,(.13-q)*200),s,v)
def grude(s,v=.12): q=t(.2); add(np.sin(2*np.pi*np.cumsum(180+700*(q/.2)**2)/SR)*np.exp(-((q-.12)/.06)**2),s,v); tac(s+.17,v*.8)
def faisca(s,v=.3):
    for k in range(7): add(rui(.05,1500,11000)*np.exp(-t(.05)*70),s+k*.06+rg.uniform(0,.03),v*rg.uniform(.4,1))
def desliga(s,v=.3): q=t(1.2); add(fq(190*np.exp(-q*2.2)+26)*np.exp(-q*1.5),s,v)
def estouro(s,v=.5,k=0): add(rui(.10,300+90*(k%5),9000)*np.exp(-t(.10)*(60+6*(k%4))),s,v,((k*7)%9-4)/9); add(fq(260*np.exp(-t(.09)*20)+90)*np.exp(-t(.09)*45),s,v*.7)
def borracha(s,v=.05): q=t(.16); add(np.sin(2*np.pi*np.cumsum(700+260*np.sin(q*70))/SR)*np.sin(np.pi*q/.16)**2,s,v)
def cocha(a,b,v=.035):
    d=b-a; q=t(d); add(rui(d,2500,7500)*(.35+.65*np.maximum(0,np.sin(q*23)*np.sin(q*9)))*np.minimum(1,q/.1)*np.minimum(1,(d-q)/.1),a,v)
def vento(a,b,v,f=700): d=b-a; q=t(d); add(rui(d,120,f)*(.75+.25*np.sin(q*2.1))*np.minimum(1,q/.12)*np.minimum(1,(d-q)/.12),a,v)
def splash(s,v=.8): add(rui(1.3,150,6500)*np.exp(-t(1.3)*4)*np.minimum(1,t(1.3)*60),s,v); add(fq(120*np.exp(-t(.5)*6)+38)*np.exp(-t(.5)*8),s,v*.8)
def bolha(s,v=.07,f=380): q=t(.09); add(np.sin(2*np.pi*np.cumsum(f*(1+q*9))/SR)*np.sin(np.pi*q/.09),s,v)
# ---- som do EP29 (reaproveitado)
def zum(s,v=.12,d=.22,p=0): v*=.45; q=t(d); add(rui(d,300,5200)*np.sin(np.pi*q/d)**2,s,v,p)          # algo passando rapido
def explo(s,v=1.0): v*=.75; grave(s,v); add(rui(1.1,60,5200)*np.exp(-t(1.1)*4.6),s,v*.55); add(rui(.06,900,9000)*np.exp(-t(.06)*50),s,v*.7)
def madeira(s,v=.4,n=6):
    for k in range(n): toc(s+rg.uniform(0,.45),v*rg.uniform(.25,.8))
def tijolos(s,v=.5,n=14):
    for k in range(n): u=s+.18+rg.uniform(0,.8)**1.2; add(rui(.12,90,1500)*np.exp(-t(.12)*38),u,v*rg.uniform(.2,.7),rg.uniform(-.5,.5)); tac(u,v*.18)
def lamina(s,v=.14):
    q=t(.9)
    for f0,k in ((2350,1),(3710,.6),(5230,.35)): add(np.sin(2*np.pi*f0*q)*np.exp(-q*6),s,v*k)
def mola(s,v=.22): v*=.5; q=t(.55); add(np.sin(2*np.pi*np.cumsum(170+120*np.sin(q*46)*np.exp(-q*4)+260*q)/SR)*np.exp(-q*5),s,v)
def risca(a,b,v=.12): liso(a,b,1800,7000,v,.05,.03)
def boia(s,v=.10): v*=.6; q=t(.35); add(np.sin(2*np.pi*np.cumsum(300+900*q)/SR)*np.sin(np.pi*q/.35),s,v)
def carimbo(s,v=.7): toc(s,v); grave(s,v*.45)
def rodinha(a,b,v=.07): liso(a,b,160,1400,v,.08,.05); [tac(x,v*.8) for x in np.arange(a,b,.055)]

# ---- som do EP30
def coro(de,at,ate,v,ent=.2,sai=.4,g=0):  # canto da Lua; g mistura a versao grossa (podre)
    mus(de,at,ate,v*(1-.35*g),ent,sai,canto)
    if g: mus(de,at,ate,v*g,ent,sai,CG)
CG=grosso('canto',.60); CG=eco(np.tanh(CG*1.6)/1.6,2.2,.5)
def corpo(s,v=.35,p=0): add(fq(95*np.exp(-t(.22)*9)+48)*np.exp(-t(.22)*19),s,v,p); add(rui(.12,120,1400)*np.exp(-t(.12)*34),s,v*.5,p); add(rui(.25,400,2600)*np.exp(-t(.25)*16),s+.02,v*.12,p)  # gente caindo no chao
def corda(s,d=.6,v=.10,p=0):  # fibra rangendo sob peso
    q=t(d); y=np.zeros(len(q)); k=0
    while k<d-.03: n=int(.02*SR); i=int(k*SR); y[i:i+n]+=np.exp(-np.arange(n)/150)*np.sin(2*np.pi*rg.uniform(240,420)*np.arange(n)/SR)*rg.uniform(.4,1); k+=rg.uniform(.012,.034)
    add(y*np.sin(np.pi*q/d)**.7,s,v,p); add(rui(d,300,1800)*np.sin(np.pi*q/d)**2,s,v*.35,p)
def gemido(s,d=1.6,f=46,v=.5): q=t(d); add(np.tanh(3*np.sin(2*np.pi*np.cumsum(f*(1+.25*np.sin(q*3.1)+.06*np.sin(q*31)))/SR)*(1+.5*np.sin(q*57)))*np.sin(np.pi*q/d)**1.3,s,v*.5); add(rui(d,60,420)*np.sin(np.pi*q/d)**2,s,v*.6)
def rugido(s,d=1.5,v=.8):
    q=t(d); e=np.minimum(1,q/.10)*np.minimum(1,(d-q)/.5); c=np.tanh(4*np.sin(2*np.pi*np.cumsum(70+40*np.sin(q*5)+18*np.sin(q*83))/SR)*(1+.8*np.sin(2*np.pi*27*q))); add(c*e,s,v*.34); add(rui(d,180,2600)*e*(.6+.4*np.sin(2*np.pi*23*q)),s,v*.55); add(rui(d,30,140)*e,s,v*.6)
    for k,r in enumerate((1.0,1.26,1.59)): add(np.sin(2*np.pi*np.cumsum(620*r+120*np.sin(q*9+k)+60*np.sin(q*71))/SR)*e,s,v*.05)
def osso(s,v=.16,n=5): [tac(s+rg.uniform(0,.30),v*rg.uniform(.4,1)) for k in range(n)]
def bip2(s,f=880,v=.16): q=t(.11); add((np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))*np.minimum(1,q*400)*np.minimum(1,(.11-q)*200),s,v)
def respira(s,d=.5,v=.05): liso(s,s+d,700,3800,v,d*.5,d*.4)
def passaros(a,b,v=.035):
    for k in range(int((b-a)*2.2)):
        s=rg.uniform(a,b-.3); f=rg.uniform(2600,3900)
        for j in range(rg.integers(2,5)): q=t(.07); add(np.sin(2*np.pi*np.cumsum(f*(1+.18*np.sin(q*45)))/SR)*np.sin(np.pi*q/.07)**2,s+j*.10,v*rg.uniform(.5,1),rg.uniform(-.6,.6))
BT=1.30  # um puxao da multidao a cada 1.3 s
def puxao(a,b,v=1):
    s=np.ceil(a/BT)*BT
    while s<b-.15: corda(s,.62,.13*v,-.3); corda(s+.05,.55,.10*v,.35); [passo(s+rg.uniform(0,.12),.16*v) for k in range(5)]; add(rui(.5,90,500)*np.sin(np.pi*t(.5)/.5)**2,s+.05,.11*v); s+=BT
# dia
mus(2,0,S('g1',2.25),.22,.05,.15,praca); passaros(0,S('g1',2.2)); [passo(.1+k*.36,.14) for k in range(6)]; bip2(S('g1',2.28),1046,.15); bip2(S('g1',2.46),1046,.15); bip2(S('g1',2.64),1046,.24)
coro(0,S('g1',2.55),S('h1',.5),.36,.3,.4); [corpo(S('g3',1.16+k*.085+rg.uniform(0,.05)),.42*(1-.06*k),(-1)**k*.07*k) for k in range(9)]; desliga(S('g3',1.15),.35)
def tranco(a,b,v=1):
    s=np.ceil(a/BT)*BT
    while s<b-.3: u=s+.30; add(fq(62*np.exp(-t(.7)*2.2)+26)*np.exp(-t(.7)*4.5),u,.42*v); add(rui(.8,90,1600)*np.sin(np.pi*np.minimum(1,t(.8)/.8))**1.5*np.exp(-t(.8)*2),u+.05,.13*v); s+=BT
mar_=lambda a,b,v: [liso(x,min(b,x+2.2),120,900,v,1.1,.9) for x in np.arange(a,b-1.0,1.7)]
mar_(0,S('c1'),.035); mar_(S('c3'),S('e2b'),.045); mar_(S('e2b'),S('f1'),.03); mar_(S('f1'),FIM,.04)
# abertura: as cabecas viram
gemido(S('h1',.1),1.5,42,.35); [cora(S('h1',.15+k*.55),.5) for k in range(3)]; osso(S('h1',1.48),.34,16); osso(S('h1',1.6),.22,8); grave(S('h1',1.74),1.1); explo(S('h1',1.50),.4); vento(S('h1'),S('h1',2.5),.05,600)
# pai e filho: musica calma, mar e passarinho
mus(6,S('a1'),S('a4',2.3),.24,.3,.9,praca); passaros(S('a1'),S('b4',1.1)); [passo(S('a1',.45+k*.24),.2) for k in range(3)]; [pano(S('a1',1.1+k*.34),.08,.22) for k in range(5)]; pano(S('a1',.1),.06,.3)
[risca(S('a2',.15+k*.20),S('a2',.28+k*.20),.07) for k in range(6)]; pano(S('a2b',.02),.10,.3); plim(S('a2b',.35),1318,.06,.6)
toc(S('a3',.35),.18); pano(S('a3',.2),.08,.35); toc(S('a4',.2),.16); respira(S('a4',3.1),1.0,.07); respira(S('a4',4.1),.7,.05); mus(0,S('a4',2.2),S('c1',.1),.15,1.2,.8,furt)
pano(S('b1',.05),.09,.5); pano(S('b1',1.6),.08,.25); [plim(S('b3',x),f,.09,.5) for x,f in ((.55,659),(1.20,784),(1.85,988))]; [pano(S('b3',x),.07,.3) for x in (.5,1.15,1.8)]
# quarto
[bip2(S('c1',.12+k*.17+.05*(k%3)),[660,880,990,740,1180][k%5],.040) for k in range(18)]; coro(4,S('c1',1.95),S('c2',-.1),.12,.5,.5); corpo(S('c1',2.6),.30,.4)
desliga(S('c1',3.35),.25); bip2(S('c2',0),523,.06); gemido(S('c2',.95),1.3,55,.28); pano(S('c2',1.0),.14,.6); [passo(S('c2b',.2+x),.30) for x in (.0,.38,.76,1.05)]; [cora(x,.42) for x in np.arange(S('c2',1.3),S('c4',.1),.82)]; vento(S('c2'),S('c4',3.5),.022,350)
[passo(S('c4',.3+k*.70),.26) for k in range(4)]; [passo(S('c4',1.6+k*.37),.12) for k in range(6)]; corda(S('c4',.15),.7,.06); respira(S('c4',1.3),.5,.07)
mus(0,S('c2b',.4),S('d2',.3),.20,1.6,.9,furt)
pano(S('c3',.25),.22,.7); osso(S('c3',.3),.16,9); [passo(S('c3',.9+k*.05),.10) for k in range(8)]; explo(S('c3',.3),.35); gemido(S('c3',.1),2.2,36,.35)
for k in range(8): [passo(S('c5',.1+k*.68+rg.uniform(0,.06)),.15,) for j in range(4)]
coro(3,S('c6',.2),S('d2',.4),.14,1.0,.8); respira(S('c5',.2),.5,.07); respira(S('c6',1.4),.6,.06)
# a corda e a Lua
puxao(S('d2',-.1),S('e2',1.3),1.0); [cora(x,.5) for x in np.arange(S('d3',0),S('d4',.3),.62)]; respira(S('d3',.1),.5,.08); gemido(S('d4',.7),2.2,40,.5)
mus(0,S('d2',.1),S('d7',.1),.20,1.2,.4,tensa); explo(S('d5b',0),.5); vento(S('d5b'),S('d5b',2.1),.05,900); plim(S('d4',1.0),196,.10,2.0)
coro(8,S('d6',-.2),S('d7',.2),.27,.3,.25,1.0); osso(S('d6',.55),.22,12); osso(S('d6',2.1),.22,10); gemido(S('d6',.5),2.4,38,.55); [bolha(S('d6',1.0+rg.uniform(0,2.2)),.05,260) for k in range(10)]
rugido(S('d7',1.36),1.5,1.0); explo(S('d7',1.36),.7); [bolha(S('d7',rg.uniform(0,2.4)),.06,220) for k in range(12)]
tranco(S('d2',-.1),S('d6',0),1.0); tranco(S('e1b',0),S('e2',1.0),1.2)
# fingindo: quase so coracao, corda e respiracao
[cora(x,.60) for x in np.arange(S('e1',.1),S('e2',.3),.66)]; respira(S('e1',.2),.5,.09); respira(S('e1c',1.6),.5,.08); respira(S('o2',.2),.6,.10); respira(S('o2',2.3),.6,.10); coro(16,S('e1',0),S('e2',.3),.08,.4,.4,.8)
[bolha(S('o1',.1+k*.14),.04,210) for k in range(12)]; osso(S('o1',1.15),.10,5); gemido(S('o1',.0),2.0,34,.22); gemido(S('o2',.3),2.4,31,.20); plim(S('o2',1.45),147,.08,1.8)
bip2(S('e2',.12),740,.26); bip2(S('e2',.28),554,.26); osso(S('e2b',.28),.30,16); osso(S('e2b',.42),.22,8); explo(S('e2b',.32),.5); grave(S('e2b',1.06),1.0); gemido(S('e2b',1.0),.9,38,.45); [passo(S('e2b',1.5+k*.03),.18) for k in range(7)]
for k,x in enumerate((.95,1.9,2.85)): grave(S('e3',x),.55+.15*k); [passo(S('e3',x+rg.uniform(-.05,.12)),.20) for j in range(6)]; desliga(S('e3',x-.05),.16)
[cora(S('e3',.05+k*(.52-.02*k)),.55) for k in range(9)]; gemido(S('e3',.4),1.3,44,.30); gemido(S('e3',1.8),1.9,40,.35); cora(S('e3b',.02),.8); respira(S('e3b',.1),.45,.12); explo(S('e3b',.02),.35)
# o pai
[pano(S('p1',.2+k*.185),.10,.16) for k in range(12)]; gemido(S('p1',1.0),1.8,50,.22); mus(18,S('p1',1.8),S('r1',.1),.17,1.2,.3,furt)
plim(S('p3',1.42),880,.07,1.2); [osso(S('p3',x),.10,4) for x in (1.3,1.5,3.05,5.75)]; [cora(x,.5) for x in np.arange(S('p3',1.6),S('p3',5.7),.58)]; respira(S('p3',2.9),.5,.10); respira(S('p3',5.3),.4,.08); grave(S('p3',5.80),1.0); explo(S('p3',5.78),.45)
mus(8,S('r1',0),S('r1',3.5),.24,.05,.6,tensa); [passo(S('r1',.05+k*.263),.42) for k in range(7)]; respira(S('r1',.1),.35,.12); respira(S('r1',.6),.35,.12); respira(S('r1',1.1),.35,.12); liso(S('r1',1.6),S('r1',1.95),900,6000,.10,.15,.02); grave(S('r1',2.25),.8)
for k in range(10): [passo(S('r1',.1+k*.34+rg.uniform(0,.05)),.16) for j in range(3)]
bip2(S('e4',.02),554,.20); [bip2(S('e4',.84+k*.09),f,.18) for k,f in enumerate((554,440,330))]; [tac(S('e4',.07+k*.30),.14) for k in range(4)]; respira(S('e4',1.05),.4,.10)
# a luta contra o sono: o canto cresce cena a cena e o coracao vai ficando mais lento
coro(0,S('e5',-.15),S('e8',.05),.25,.6,.30,.60); coro(10,S('e8',-.05),S('e9',.15),.44,.3,.4,.75); coro(13,S('e9',0),S('e10',.2),.22,.3,.5,.5); coro(2,S('e10',0),S('f1',-.1),.24,.5,.6,1.0)
at_=S('e5',.1); ip=.48
while at_<S('e9',1.8): cora(at_,.60); at_+=ip; ip*=1.035
[pano(S('e6',.1+k*.21),.06,.16) for k in range(10)]
for k in range(4): add(rui(.07,500,6500)*np.exp(-t(.07)*55),S('e7',.15+k*.26),.55); toc(S('e7',.15+k*.26),.20)
[pano(S('w1',.1+k*.16),.09,.12) for k in range(6)]; tac(S('w1',1.05),.3); zum(S('w1',1.0),.14); respira(S('w1',2.0),.5,.10)
[risca(S('w2',a),S('w2',a+.13),.10) for a in np.arange(.3,1.15,.17)]; [risca(S('w2',a),S('w2',a+.15),.10) for a in np.arange(1.4,2.15,.19)]; [risca(S('w2',a),S('w2',a+.17),.09) for a in np.arange(2.6,3.25,.21)]; [grave(S('w2',x),.4) for x in (1.45,2.85,3.7)]; respira(S('w2',1.9),.6,.09)
[grave(S('e8',x),.45) for x in (.42,1.12,1.85)]; [passo(S('e8',x+rg.uniform(0,.12)),.16) for x in (.5,1.2) for k in range(5)]
[passo(S('e9',x),.26) for x in (.25,.75,1.25)]; corpo(S('e9',2.47),.65); explo(S('e9',2.47),.30)
[plim(S('e10',.8+k*.26),f,.055,1.1) for k,f in enumerate((1318,1175,1047,988,880,784,659,587,523))]; liso(S('e10',.8),S('e11',.9),1800,7000,.030,.5,1.0)
[plim(S('e11',.05+k*.14),900-k*60,.05,.6) for k in range(7)]; explo(S('e11',1.10),.65); toc(S('e11',1.10),.8); gemido(S('e11',1.12),.7,40,.5)
mus(24,S('e10',2.0),S('f1',-.1),.16,1.4,.6,furt); puxao(S('e4b',0),S('e4b',1.7),1.1); tranco(S('e4b',-.05),S('e4b',1.7),1.2); grave(S('e4b',1.72),.8)
# manha: tudo de novo, igualzinho
mus(2,S('f1'),S('f7',.6),.22,.04,.8,praca); passaros(S('f1'),S('f7',1)); pano(S('f1',.1),.12,.5); toc(S('f4',.25),.18); pano(S('f5',.15),.10,.3); plim(S('f5b',.05),220,.10,1.6); gemido(S('f5b',.1),2.2,48,.16)
[pano(S('f6',.15+k*.10),.11,.09) for k in range(10)]; pano(S('f6',1.25),.10,.3); [passo(S('f7',.1+k*.48),.16) for k in range(6)]
vento(S('f7',.6),S('f7b',4.3),.04,500); gemido(S('f7',1.2),2.8,36,.5); grave(S('f7',1.5),.7); coro(0,S('f7',.8),S('f8',.1),.22,1.2,.4,.5); mus(20,S('f7',.8),S('f7b',4.3),.12,1.0,.3,tensa); [plim(S('f7b',3.05+k*.16),1175-90*(k%2),.05,.4) for k in range(5)]
mus(2,S('f8',0),FIM,.20,.05,.2,praca); pano(S('f8',.03),.12,.25); pano(S('f8',1.0),.10,.25); pano(S('f8',2.3),.08,.25); zum(S('f8',4.0),.16); toc(S('f8',4.2),.3); [bip2(S('f8',5.75+k*.30),1046,.07) for k in range(3)]; [passo(S('f3',.1+k*.34),.14) for k in range(3)]
add(rui(FIM,70,420),0,.012)
VR=VOZR  # efeitos e musica descem quando alguem fala; o primeiro instante de cada pancada passa mais
eV=np.convolve(VO,np.ones(7200)/7200,'same'); eV=np.minimum(1,eV*9); g=1-.58*eV; L=VZ+(L-VZ)*g; R=VR+(R-VR)*g
def fala(z): X=np.fft.rfft(z); h=np.fft.rfftfreq(len(z),1/SR); X[(h<300)|(h>4000)]=0; return 20*np.log10(np.sqrt((np.fft.irfft(X,len(z))**2).mean())+1e-6)
for f,a,b,at,q,_ in F: p=slice(int(at*SR),int((at+b-a)*SR)); print(f,round(at,1),'voz acima do fundo na faixa da fala',round(fala(VZ[p])-fala((L-VZ)[p]),1))
x=np.stack([L,R],1)[:int(FIM*SR)]; k=int(.004*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg),'dur',FIM)
