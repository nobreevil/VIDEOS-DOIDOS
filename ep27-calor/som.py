# Som do EP27: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=96; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); A={n:le(n) for n in ('kleber','prefeita')}; env={}; VO=np.zeros(len(L)); I={}; at=0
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
mus(0.0,0,S('b1',.1),.40,.05,.3); mus(9.0,S('b1'),S('c2',.1),.30,.05,.3); mus(1.5,S('c2'),S('d1',.1),.28,.2,.3); mus(18.2,S('d1'),S('d2',.32),.30,.1,.04); mus(23.0,S('e1',.1),S('f1',.1),.30,.05,.3); mus(4.5,S('f1'),S('f2',.2),.34,.3,.4); mus(33.0,S('f2'),S('f3',2.1),.5,.3,.5); mus(27.6,S('f4',.0),S('g1',.0),.32,.05,.1); mus(39.0,S('g1'),S('g2',3.7),.27,.03,.15); mus(43.45,S('h1'),FIM,.36,.15,.1)
frita(S('a1'),S('a1',3.6),.05); [grude(S('a1',.35+k*.58)) for k in range(6)]; [passo(S('a2',.25+k*.55),.22) for k in range(4)]; [tac(S('b1',.05+k*.31),.10) for k in range(9)]; add(rui(.5,200,1800)*np.sin(np.pi*t(.5)/.5),S('a2',1.75),.14); liso(S('a2',1.8),S('b1'),700,6000,.08)
liso(S('b1'),S('d2',.85),250,1800,.045,.05); [plim(S('b1',.4+k*.5),2093+300*(k%3),.02,.3) for k in range(5)]; grave(S('b3',.1),.35); plim(S('b2',1.15),1568,.05,.8)
bipe(S('c1',2.9)); [plim(S('c1',3.0+k*.08),1319*2**(k*4/12),.05,.4) for k in range(3)]; palmas(S('c1',3.1),S('c1',3.9),.07); frita(S('c3'),S('c3',3.1),.022); cai(S('c3',1.35)) if 0 else (bipe(S('c3',1.35),.1),bipe(S('c3',1.5),.1)); grave(S('c3',1.38),.35)
pano(S('d1',1.4),.08,.5); tac(S('d2',.28),.5); faisca(S('d2',.3)); faisca(S('d2',.6),.2); desliga(S('d2',.85),.5); toc(S('d2',.86),.4); tac(S('d2',1.75),.1); [tac(S('d3',.3+k*.08),.08) for k in range(6)]; plim(S('d4',.25),1319,.05,.8)
[pano(S('e1',.3+k*.09),.13,.25) for k in range(9)]; palmas(S('e1',.4),S('e1',2.4),.03); liso(S('e1',.1),S('e2',2.8),90,500,.06,.3); pano(S('e2',.75),.16,.25); [passo(S('f1',.1+k*.56),.2) for k in range(8)]; [passo(S('f2',.1+k*.46),.16) for k in range(3)]
for k in range(12): add(rui(.16,70,500)*np.sin(np.pi*t(.16)/.16),S('f2',.05+.13*k+.018*k*k),.22*max(.15,1-k*.08))
grave(S('f2',1.3),.6); [tac(S('f3',.5+k*.075),.12) for k in range(20)]; plim(S('f3',2.02),1319,.09,.9); grave(S('f4',.1),.3); liso(S('f5'),S('f6'),600,5000,.09,.05,.03); liso(S('f6'),S('g1'),80,900,.2,.1,.04)
add(rui(.6,200,1800)*np.sin(np.pi*t(.6)/.6),S('g1'),.2); liso(S('g1',.2),S('g1',3.0),500,2500,.05,1.0,.5); [plim(S('g1',.8+k*.12),1047*2**([0,4,7,12,16,19][k]/12),.04,.6) for k in range(6)]; palmas(S('g2',2.9),S('h1',.2),.06); palmas(S('g2',1.5),S('g2',2.9),.012); plim(S('g2',1.05),1760,.03,1); tac(S('h1',4.35),.25); plim(FIM-.6,1175,.07,.5)
for f,a,b,at,q,_ in F:
    p=slice(int(at*SR),int((at+b-a)*SR)); r=lambda z: 20*np.log10(np.sqrt((z[p]**2).mean())+1e-6); print(f,round(at,1),'voz acima do fundo',round(r(VZ)-r(L-VZ),1),end=' | ')
x=np.stack([L,R],1)[:int(FIM*SR)]; k=int(.08*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg),'dur',FIM)
