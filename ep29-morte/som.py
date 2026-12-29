# Som do EP29: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=72; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); A={n:le(n) for n in ('narrador','morte','kleber','caverna','paraq','narrador2','morte2')}; env={}; VO=np.zeros(len(L)); I={}; at=0
VE={n:v for n,_,v in D['SC']}
for n,d,_ in D['SC']: I[n]=round(at,3); at+=d
FIM=round(at,3); F=[[f,a,b,round(I[c]+o,3),q,v] for f,a,b,c,o,q,v,_ in D['F']]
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
VZ=L.copy(); VOZR=R.copy(); m=le('musica'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7)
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
# ---- som do EP29
def zum(s,v=.12,d=.22,p=0): q=t(d); add(rui(d,300,5200)*np.sin(np.pi*q/d)**2,s,v,p)          # algo passando rapido
def explo(s,v=1.0): grave(s,v); add(rui(1.1,60,5200)*np.exp(-t(1.1)*4.6),s,v*.55); add(rui(.06,900,9000)*np.exp(-t(.06)*50),s,v*.7)
def madeira(s,v=.4,n=6):
    for k in range(n): toc(s+rg.uniform(0,.45),v*rg.uniform(.25,.8))
def tijolos(s,v=.5,n=14):
    for k in range(n): u=s+.18+rg.uniform(0,.8)**1.2; add(rui(.12,90,1500)*np.exp(-t(.12)*38),u,v*rg.uniform(.2,.7),rg.uniform(-.5,.5)); tac(u,v*.18)
def lamina(s,v=.14):
    q=t(.9)
    for f0,k in ((2350,1),(3710,.6),(5230,.35)): add(np.sin(2*np.pi*f0*q)*np.exp(-q*6),s,v*k)
def mola(s,v=.22): q=t(.55); add(np.sin(2*np.pi*np.cumsum(170+120*np.sin(q*46)*np.exp(-q*4)+260*q)/SR)*np.exp(-q*5),s,v)
def risca(a,b,v=.12): liso(a,b,1800,7000,v,.05,.03)
def boia(s,v=.10): q=t(.35); add(np.sin(2*np.pi*np.cumsum(300+900*q)/SR)*np.sin(np.pi*q/.35),s,v)
def carimbo(s,v=.7): toc(s,v); grave(s,v*.45)
def rodinha(a,b,v=.07): liso(a,b,160,1400,v,.08,.05); [tac(x,v*.8) for x in np.arange(a,b,.055)]
# musica: baixa no gancho, para no susto, volta cheia; some no fim para emendar no comeco
mus(5.6,0,S('g3',.07),.34,.02,.03); mus(7.1,S('g3',.07),S('r1',.05),.42,.02,.08); mus(1.0,S('r1',.1),S('r3',.95),.50,.05,.06); mus(12.0,S('r4',.2),S('q2',1.06),.30,.03,.03); mus(19.6,S('q3',.15),S('s2',.02),.30,.04,.04); mus(2.0,S('s2',.3),S('s3'),.45,.05,.05); mus(22.6,S('s3',.05),S('c1',.05),.30,.03,.04); mus(34.6,S('c2',.1),S('c4'),.28,.03,.08); mus(25.0,S('c4'),S('v2',.05),.32,.05,.1); mus(0.4,S('v2',.05),FIM-.12,.50,.08,.10)
# gancho
tac(.0,.05); explo(.02,1.15); madeira(.12,.4); zum(.30,.30,.35,.5); zum(S('g1',.95),.16,.25); [zum(S('g1',1.10+k*.105),.20,.12,-.2*k) for k in range(5)]; toc(S('g2',.44),1.0); lamina(S('g2',.44),.16); mola(S('g2',.46),.20); splash(S('g2',.50),.16); [tac(S('g2',.75+k*.045+rg.uniform(0,.02)),.06) for k in range(10)]
explo(S('g3',.07),1.25); tijolos(S('g3',.07),.5); pano(S('g3',.46),.30,.2); grave(S('g3',.46),.6); zum(S('g3',.7),.12,.4); carimbo(S('g3',1.12),.6)
# regra
zum(S('r1',0),.18,.2); pano(S('r1',.12),.20,.2); mola(S('r1',.16),.10); grave(S('r1',.86),.9); [pano(S('r2',.05+k*.15),.10,.13) for k in range(9)]; cocha(S('r2',.16),S('r2',.40),.06); passo(S('r3',.26),.45); [passo(S('r3',.06+k*.10),.28) for k in range(4)]; zum(S('r3',.50),.16,.4); toc(S('r3',.96),.6); mola(S('r3',.97),.22)
toc(S('r4',.20),.6); mola(S('r4',.21),.28); boia(S('r4',.24)); zum(S('r4',.55),.10,.5); toc(S('r4',1.32),.55); mola(S('r4',1.33),.18); cocha(S('r5',.04),S('r5',.42),.08); toc(S('r5',.42),.35); rodinha(S('r5',.45),S('r5',.95),.03); carimbo(S('r5',1.12),.8); rodinha(S('r6',0),S('r6',.5),.07); pano(S('r6',.20),.12,.15); plim(S('r6',.26),1319,.12,.7); plim(S('r6',.33),1760,.10,.7)
# folga
[zum(S('p1',x),.16,.16,(-1)**k*.4) for k,x in enumerate((.08,.30,.52,.70,.86))]; lamina(S('p1',.42),.17); splash(S('p1',.42),.18); rodinha(S('p2',0),S('p2',1.1),.12); [mola(S('p2',.1+k*.39),.10) for k in range(3)]; vento(S('q1'),S('q2'),.24,1500); vento(S('q2'),S('q2',1.09),.42,2600); q=t(1.22); add(np.sin(2*np.pi*np.cumsum(1500-950*q/1.22)/SR)*np.minimum(1,q*8),S('q2',.02),.07)
explo(S('q2',1.08),1.3); tijolos(S('q2',1.1),.4,18); [lata(S('q3',.02+k*.31),.32-.06*k) for k in range(4)]; boia(S('q3',.24),.14); toc(S('q3',.78),.4); [passo(S('q3',1.14+k*.13),.26) for k in range(6)]
[zum(S('s1',.1+k*.42),.13,.2,.4) for k in range(3)]; [passo(S('s1',.17+k*.349),.2) for k in range(4)]; [passo(S('s2',.04+k*.09),.3) for k in range(3)]; grave(S('s2',.30),.8); [tac(S('s2',.34+k*.0924),.10) for k in range(10)]; zum(S('s3',.03),.15,.2); toc(S('s3',.15),.5); lamina(S('s3',.16),.16)
# vizinho
[(grave(S('c1',x),.8+.2*k),tijolos(S('c1',x)-.15,.12,4)) for k,x in enumerate((.06,.42,.78))]; explo(S('c2',.10),1.35); tijolos(S('c2',.10),.6,22); grave(S('c2',.50),.7); lata(S('c2',.95),.3); [grave(S('c2',1.46+k*.15),.30) for k in range(4)]; liso(S('c2',2.02),S('c2',2.38),500,3000,.12); liso(S('c3',0),S('c3',.55),300,1800,.14)
[pingo(S('c3',.2+k*.19),.05) for k in range(11)]; add(rui(2.6,150,1500)*(.6+.4*np.sin(t(2.6)*31)),S('c4'),.06); [bumbo(S('c4',.17+k*.349),.5) for k in range(7)]; [toc(S('c4',.345+k*.349),.22) for k in range(6)]; [tac(S('c4')+rg.uniform(0,2.5),.07) for k in range(18)]
pano(S('c5',.16),.30,.22); grave(S('c5',.16),.45); [zum(S('c5',.3+k*.30),.10,.3,(-1)**k*.4) for k in range(4)]; [grave(S('v1',.05+k*.21),.25) for k in range(9)]; liso(S('v1',0),S('v1',2.1),250,1900,.08); [tac(S('v1',.3+k*.33),.10) for k in range(5)]
# muda a data e emenda
rodinha(S('v2',0),S('v2',.42),.10); toc(S('v2',.42),.25); risca(S('v2',.62),S('v2',.92),.18); [risca(S('v2',1.18+k*.16),S('v2',1.18+k*.16)+.11,.10) for k in range(5)]; plim(S('v2',2.12),988,.08,.5); rodinha(S('v3',.02),S('v3',.72),.10); toc(S('v3',.74),.25); q=t(.42); add(rui(.42,40,700)*(q/.42)**2,FIM-.43,.35)
VR=VOZR  # efeitos e musica descem quando alguem fala; o primeiro instante de cada pancada passa mais
eV=np.convolve(VO,np.ones(7200)/7200,'same'); eV=np.minimum(1,eV*9); g=1-.58*eV; L=VZ+(L-VZ)*g; R=VR+(R-VR)*g
def fala(z): X=np.fft.rfft(z); h=np.fft.rfftfreq(len(z),1/SR); X[(h<300)|(h>4000)]=0; return 20*np.log10(np.sqrt((np.fft.irfft(X,len(z))**2).mean())+1e-6)
for f,a,b,at,q,_ in F: p=slice(int(at*SR),int((at+b-a)*SR)); print(f,round(at,1),'voz acima do fundo na faixa da fala',round(fala(VZ[p])-fala((L-VZ)[p]),1))
x=np.stack([L,R],1)[:int(FIM*SR)]; k=int(.004*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg),'dur',FIM)
