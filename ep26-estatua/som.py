# Som do EP26: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=96; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); A={n:le(n) for n in ('kleber','dinho','mae','menino')}; env={}; VO=np.zeros(len(L)); I={}; at=0
for n,d in D['SC']: I[n]=round(at,3); at+=d
FIM=round(at,3); F=[[f,a,b,round(I[c]+o,3),q,v] for f,a,b,c,o,q,v,_ in D['F']]
def corta(x,s):  # acha o ponto mais quieto perto do corte
    a=max(0,int((s-.07)*SR)); b=min(len(x),int((s+.07)*SR)); w=480
    if b-a<w*2: return min(len(x),max(0,int(s*SR)))
    e=[np.abs(x[i:i+w]).mean() for i in range(a,b-w,w//2)]; return a+int(np.argmin(e))*(w//2)+w//2
for f,a,b,at,q,vol in F:
    x=A[f]; i=corta(x,a) if a>.05 else 0; j=corta(x,b); y=x[i:j].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.62; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at0=at+(i/SR-a)
    add(y,at0,vol*.95); p=int(at0*SR); VO[p:p+len(y)]+=np.abs(y); e=env.setdefault(q,[0]*(DUR*24+24))
    for g in range(int(at0*24),min(len(e),int((at0+len(y)/SR)*24)+1)):
        s=int((g/24-at0)*SR); z=y[max(0,s-600):max(0,s)+1400]; e[g]=round(float(min(1,np.sqrt((z**2).mean())*4.2)),3) if len(z) else 0
leg=[[w,round(at+x-a,3),round(at+y-a,3),q] for (f,a,b,at,q,_),l in zip(F,D['F']) for w,x,y in l[7]]
open('tempo.js','w').write('export default '+json.dumps({'sc':[[n,I[n],round(I[n]+d,3)] for n,d in D['SC']],'env':env,'leg':leg},ensure_ascii=False)+';')
VZ=L.copy(); m=le('musica'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7)
def mus(de,at,ate,v,ent,sai):
    n=int((ate-at)*SR); x=m[int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); add(x*du[i:i+n],at,v)
#MUS
grave=lambda s,v=.8: (add(fq(38+70*np.exp(-t(1.3)*14))*np.exp(-t(1.3)*3.2),s,v),add(rui(.5,80,900)*np.exp(-t(.5)*11),s,v*.35))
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
S=lambda n,o=0: I[n]+o
#MUSICA: pedacos da trilha casados com as cenas
def sino(s,v=.5):
    q=t(3.4)
    for f,k,d in ((131,.7,1.0),(262,1,1.4),(313,.6,1.8),(392,.45,2.2),(524,.5,2.6),(786,.25,3.6),(1050,.14,5)): add(np.sin(2*np.pi*f*q)*np.exp(-q*d)*np.minimum(1,q*400),s,v*k*.42)
    add(rui(.05,500,5000)*np.exp(-t(.05)*60),s,v*.5)
def tique(a,b,v=.05):
    k=0
    while a+k*.5<b: add(rui(.03,1800 if k%2 else 2600,7000)*np.exp(-t(.03)*150),a+k*.5,v); k+=1
def roda(a,b,v=.12):
    d=b-a; q=t(d); x=rui(d,120,900)*(.7+.3*np.sin(2*np.pi*9*q)); e=int(.12*SR); x[:e]*=np.linspace(0,1,e); x[-e:]*=np.linspace(1,0,e); add(x,a,v)
    k=0
    while a+k*.17<b: tac(a+k*.17,v*.45); k+=1
def asas(s,n=7,v=.09):
    for k in range(n): pano(s+k*.075,v,.07)
def racha(s,v=.3):
    for k in range(5): add(rui(.06,300,4500)*np.exp(-t(.06)*55),s+k*.05+rg.uniform(0,.03),v*rg.uniform(.5,1))
mus(0.0,0,S('b2',3.05),.36,.02,.2); mus(16.0,S('c1'),S('d1',2.5),.36,.3,.05); mus(28.0,S('d1',2.75),S('d4',.0),.36,.08,.1); mus(35.2,S('d4',.0),S('d5',.0),.20,.1,.05); mus(37.85,S('d5',.0),S('e2',1.7),.42,.08,.3); mus(42.0,S('f1'),S('f4',.0),.6,.3,.05); mus(50.0,S('g2'),S('g3',.05),.55,.3,.05); mus(53.9,S('g4',.1),S('h1',.0),.5,.2,.2); mus(59.0,S('h2'),S('h3',1.0),.42,.2,.1); mus(62.0,S('h3',1.05),S('i2',1.5),.29,.05,.04); mus(0.0,S('j1',.6),FIM,.34,.4,.2)
sino(S('a1',.5),.42); tique(S('a1',1.0),S('b2',1.7),.05); add(rui(3.4,700,3500)*.6,S('a1',.1),.05); add(rui(3.1,900,4000)*.5,S('a1',1.0),.05); [pingo(S('a1',2.9+k*.22),.10) for k in range(5)]; [pingo(S('a2',.75+k*.55),.13) for k in range(4)]
q=t(2.5); add((np.sign(np.sin(2*np.pi*118*q))*.5+np.sin(2*np.pi*236*q)*.4),S('b1'),.045)
sino(S('b2',1.75),.6); [passo(S('b2',1.85+k*.11),.22) for k in range(11)]; pano(S('b2',1.8),.15,.25)
grave(S('c1',2.7),.28); asas(S('c2',0)); [plim(S('c2',2.2+k*.2),520+60*k,.02,.15) for k in range(3)]; toc(S('c2',1.45),.12)
[passo(S('d1',.1+k*.42),.16) for k in range(3)]; toc(S('d1',1.05),.6); lata(S('d1',1.08),.10); tac(S('d1',1.75),.2); roda(S('d1',1.1),S('d1',2.55),.07); sino(S('d1',2.55),.4); roda(S('d1',2.6),S('d2',2.3),.10); roda(S('d3'),S('d3',1.8),.24); [cora(S('d4',k*.62),.2) for k in range(4)]; roda(S('d5'),S('d5',1.1),.26); roda(S('e1'),S('e2',.45),.16)
[passo(S('e1',.03+k*.19),.32) for k in range(14)]; pano(S('e1'),.2,.4); add(rui(.5,500,3500)*np.exp(-t(.5)*5),S('e2',.1),.26); lata(S('e2',.42),.2); grave(S('e2',.45),.5); pano(S('e2',.95),.12,.35)
grave(S('f1',.05),.35); [plim(S('f1',.72+k*.1),1700+120*k,.03,.12) for k in range(4)]; [racha(S('f2',.1+k*.32),.26+.05*k) for k in range(4)]; add(rui(2.6,28,140)*np.sin(np.pi*t(2.6)/2.6),S('f2'),.4); grave(S('f2',1.02),.8); [racha(S('f3',.2+k*.3),.1) for k in range(4)]
grave(S('f4'),.35); add(rui(.7,200,4000)*np.exp(-t(.7)*9),S('f4',-.05),.17); pano(S('g2'),.16,.4); plim(S('g2',.05),1568,.06,1); grave(S('g3',.15),.2); sino(S('g5',.35),.27); [passo(S('g5',1.0+k*.17),.14) for k in range(9)]; [pano(S('g6',.72*k+.55),.12,.25) for k in range(3)]; asas(S('g6',.72),4,.05); asas(S('h3',1.0),9)
[sino(S('i1',k),.2) for k in (1.2,2.0,2.8,3.6)]; palmas(S('h3',1.1),S('i2',.2),.045); palmas(S('i2',.2),S('i2',1.3),.025); grave(S('i2',1.7),.25); tique(S('j1',.1),FIM-.8,.05); asas(S('j1',3.5)); toc(S('j1',4.6),.14); plim(FIM-.55,1175,.08,.5)
for f,a,b,at,q,_ in F:
    p=slice(int(at*SR),int((at+b-a)*SR)); r=lambda z: 20*np.log10(np.sqrt((z[p]**2).mean())+1e-6); print(f,round(at,1),'voz acima do fundo',round(r(VZ)-r(L-VZ),1),end=' | ')
x=np.stack([L,R],1)[:int(FIM*SR)]; k=int(.08*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg),'dur',FIM)
