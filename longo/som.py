# Som do video longo: vozes e musicas da ElevenLabs (pasta audio), efeitos sintetizados aqui
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR=48000; DUR=161.5; OFF=0; N=int(SR*DUR); L=np.zeros(N+SR*3); R=np.zeros(N+SR*3); rg=np.random.default_rng(3)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
hz=lambda m: 440*2**((m-69)/12)
def pizz(m,d=.5):
    q=t(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(7+4*k))/k**1.1 for k in range(1,7))*np.minimum(1,q*900)
def baixo(m,d=.42):
    q=t(d); f=hz(m); return (np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)*np.exp(-q*6)+.25*np.sin(6*np.pi*f*q)*np.exp(-q*12))*np.exp(-q*4.5)*np.minimum(1,q*500)
def cel(m,d=1.6):
    q=t(d); f=hz(m); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*4*q)*np.exp(-q*9)+.2*np.sin(2*np.pi*f*2*q))*np.exp(-q*3.4)*np.minimum(1,q*1500)
def clar(m,d):
    q=t(d); f=hz(m)*(1+.004*np.sin(2*np.pi*5.2*q)*np.minimum(1,q*3)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.32*np.sin(3*ph)+.14*np.sin(5*ph))*np.minimum(1,q*28)*np.minimum(1,(d-q)*18)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
def freq(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
vass=lambda d=.12: rui(d,3000,9000)*np.exp(-t(d)*32)
# noite
add(rui(21.1,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(21.1))),0,.035)
for s0 in np.arange(.2,20.6,.86):
    for k in range(3):
        q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045)**2,s0+k*.065,.035,.7*np.sin(s0*3))
# porta rangendo
for a,d,f0 in ((.15,.75,310),(1.75,.35,380)):
    q=t(d); f=f0+90*np.sin(q*9)+60*q/d; g=freq(f)*(.5+.5*np.sign(np.sin(2*np.pi*(38+22*np.sin(q*7))*q)))*np.sin(np.pi*q/d); add(np.convolve(g,np.ones(9)/9,'same'),a,.12,-.1)
# saco entalado
for a,d in ((3.12,.34),(3.64,.42),(4.24,.5)):
    q=t(d); f=240+520*(q/d)**2; add(freq(f)*np.sin(np.pi*q/d)*(.6+.4*np.sin(2*np.pi*55*q)),a,.15)
q=t(.22); add(freq(180+900*np.exp(-q*30))*np.exp(-q*16),4.75,.75); add(rui(.35,200,1800)*np.exp(-t(.35)*12),4.75,.35)
for i,m in enumerate((88,95,91,98,86)): add(cel(m,.5),4.83+i*.07,.07,.3)
T0=5.9
TR=T0+2.05
q=t(.3); add(freq(110+90*np.exp(-q*25))*np.exp(-q*12),TR,.7); add(rui(.16,500,3000)*np.exp(-t(.16)*28),TR,.3); q=t(.24); add(freq(900+500*np.sin(np.pi*q/.24))*np.sin(np.pi*q/.24),TR+.1,.16)
for i,m in enumerate((62,63,66)): add(clar(m,.55),TR+.12,.07,(i-1)*.3)
# bebe acorda
B0=9.1
for i,(s,m) in enumerate(((.55,79),(.95,83),(1.12,86),(1.75,91),(1.87,95),(1.99,98))): add(cel(m),B0+s,.17,.2*(-1)**i)
for s,f in ((1.8,620),(2.08,760)):
    q=t(.2); add((freq(f+160*np.sin(np.pi*q/.2))+.4*freq(2*f+320*np.sin(np.pi*q/.2)))*np.sin(np.pi*q/.2)**.7,B0+s,.16)
# cara: olha pra la, olha pra ca
F0=11.7
for s,m in ((.7,50),(1.4,56)): add(pizz(m,.6),F0+s,.5); add(pizz(m+12,.4),F0+s,.22); q=t(.14); add(rui(.14,700,2600)*np.sin(np.pi*q/.14),F0+s,.1)
q=t(.34); h=freq(np.where(q<.17,330,262)); h=np.sign(h)*.4+freq(np.where(q<.17,660,524))*.5; add(np.convolve(h,np.ones(14)/14,'same')*np.minimum(1,q*80)*np.minimum(1,(.34-q)*30),F0+3.04,.4)
q=t(.5); add(freq(170+140*np.exp(-q*5)*np.cos(q*50))*np.exp(-q*7),F0+3.76,.4)
# passos: calcanhar e ponta, sincronizados com a passada
def passo(s,v=.12,lo=90,hi=700): add(rui(.09,lo,hi)*np.exp(-t(.09)*55),s,v); add(rui(.05,1200,4000)*np.exp(-t(.05)*90),s+.05,v*.25)
for k in range(4): passo(5.95+k*.625,.13)
for k in range(9): passo(15.95+k*.526,.12,200,1500)
# casa: ferramentas na bolsa, porta, pao, lata, cofre
def metal(s,v=.1,f=1900):
    q=t(.5); add(sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*(9+5*i))/(i+1) for i,r in enumerate((1,1.47,2.09,2.56,3.3))),s,v,.2)
def bate(s,v=.2,f=95): q=t(.25); add(freq(f+60*np.exp(-q*40))*np.exp(-q*18),s,v); add(rui(.12,200,2200)*np.exp(-t(.12)*40),s,v*.6)
N5=21.1; metal(N5+.35,.07,1700); metal(N5+1.95,.05,2300)
bate(N5+8.68,.12)
for k in (.03,.25,.46,.67,.9): passo(N5+k,.05,250,2200)          # Kleber de pe no chao
for k in (2.92,3.3,3.41,3.77): passo(N5+k,.10)                   # pai contorna a mesa
for k in (.15,.49,.83,1.16): passo(28.0+k,.10)                   # pai vai embora
D5=32.75; add(rui(.3,1500,8000)*np.exp(-t(.3)*14),D5+.37,.14); bate(D5+.39,.10,130)
for k,f in ((.46,3900),(.60,4400),(.72,4100),(.86,4700),(.95,4300),(1.05,4500)): metal(D5+k,.05,f)
M5=30.1; bate(M5+.12,.22); [passo(M5+k,.12) for k in (.52,.83,1.15,1.46)]; [passo(M5+k,.05,250,2200) for k in (.63,.85,1.07,1.29)]; add(rui(.35,1800,7000)*np.sin(np.pi*t(.35)/.35),M5+2.05,.10)
for s0,f in ((.0,2600),(1.3,3100),(2.35,2850),(3.1,3300)):   # passarinho da manha
    q=t(.16); add(freq(f+500*np.sin(2*np.pi*14*q))*np.sin(np.pi*q/.16),M5+s0+.5,.022,-.5); add(freq(f*1.1+400*np.sin(2*np.pi*11*q))*np.sin(np.pi*q/.16),M5+s0+.72,.018,-.5)
metal(M5+4.63,.05,1250); add(rui(.25,900,5000)*np.sin(np.pi*t(.25)/.25),M5+5.55,.09); metal(M5+6.4,.09,980); bate(M5+6.42,.06,140)
CLQ=[48.75,49.5,50.25,51.0]
for i,s0 in enumerate(CLQ):
    for k in range(9): add(rui(.012,2500,8000)*np.exp(-t(.012)*250),s0-.42+k*.045,.055)
    metal(s0,.16,1500-60*i); bate(s0,.3,120); add(cel((74,77,81,86)[i],1.6),s0+.01,.10)
for k in range(5):   # no fim ele continua girando, baixinho
    for j in range(7): add(rui(.012,2500,8000)*np.exp(-t(.012)*250),54.6+k*.95+j*.05,.018)
    bate(54.95+k*.95,.06,120)
# ---- parte 3
def range_(s0,d,f0,v):
    q=t(d); f=f0+80*np.sin(q*8)+50*q/d; g=freq(f)*(.5+.5*np.sign(np.sin(2*np.pi*(34+20*np.sin(q*6))*q)))*np.sin(np.pi*q/d); add(np.convolve(g,np.ones(9)/9,'same'),s0,v)
def tilinta(s0,v=.05):
    for j,f in enumerate((3900,4700,5300)): metal(s0+j*.045,v*(1-.2*j),f)
for k in range(4): passo(59.75+k*.96,.05,90,500)
passo(63.4,.10); passo(64.85,.08,300,1800); passo(65.85,.06,250,2200); passo(66.8,.05,400,2400); range_(67.62,.62,290,.30); bate(67.62,.08,120)
for m,s0 in ((62,68.0),(61,68.28),(60,68.6)): add(pizz(m,.5),s0,.16)
for k in range(9):   # louca: agua e esponja
    q=t(.22); add(rui(.22,500,3500)*np.sin(np.pi*q/.22),70.3+k*.32,.05); add(freq(700+500*rg.random()+900*t(.07))*np.sin(np.pi*t(.07)/.07),70.42+k*.32,.05)
for s0 in (70.6,71.7,72.6): metal(s0,.05,2700)
add(rui(31.9,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(31.9))),73.2,.03)
for s0 in np.arange(73.5,104.6,.86):
    for k in range(3): q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045)**2,s0+k*.065,.028,.7*np.sin(s0*3))
for k in range(4): passo(74.0+k*.62,.06)
for s0 in (77.95,78.17,78.39): bate(s0,.42,150); add(rui(.05,600,2600)*np.exp(-t(.05)*80),s0,.22)
add(cel(86,.8),78.5,.09); add(cel(93,.8),78.6,.07)
q=t(.3); add(freq(190+60*np.sin(2*np.pi*13*q))*np.exp(-q*9),83.3,.10); add(rui(.3,1500,7000)*np.sin(np.pi*t(.3)/.3),83.35,.08); bate(83.86,.14,130)
add(rui(.28,1200,6000)*np.sin(np.pi*t(.28)/.28),87.6,.12); bate(88.3,.26,75); add(rui(.4,1500,6500)*np.exp(-t(.4)*9),88.3,.10)
range_(93.1,.9,360,.06); range_(93.25,.8,320,.045); bate(94.15,.09,150)
for k in range(4): passo(97.75+k*.36,.05,150,1500); add(rui(.12,2000,7000)*np.exp(-t(.12)*25),97.75+k*.36,.04)
OFF=5.0
q=t(.16); add(freq(500+900*q/.16)*np.sin(np.pi*q/.16),94.66,.14); bate(95.15,.06,300); add(cel(84,1.2),95.62,.09); add(cel(91,1.2),95.72,.08)
OFF=7.0
# praca: passarinhos, agua da fonte, pombos, algema
add(rui(24.7,900,5000)*(.8+.2*np.sin(2*np.pi*.7*t(24.7))),98.1,.018,-.4)
for s0 in np.arange(98.3,122,1.15):
    f=2600+500*rg.random(); q=t(.15)
    for k in range(2): add(freq(f+450*np.sin(2*np.pi*13*q))*np.sin(np.pi*q/.15),s0+k*.2,.018,.6*np.sin(s0*5))
for k in range(9): add(rui(.06,700,4000)*np.exp(-t(.06)*45),98.62+k*.083,.06,-.3)
for k in range(5): passo(98.3+k*.62,.08)
for k in range(5): tilinta(98.3+k*.57,.03)
add(rui(.05,1500,6000)*np.exp(-t(.05)*60),99.72,.08)
for s0 in (101.35,101.95,102.6,104.6,105.3,108.2,108.7): tilinta(s0,.045)
add(rui(.05,1500,6000)*np.exp(-t(.05)*60),106.95,.07)
OFF=12.6
for s0 in np.r_[np.arange(104.55,105.6,.14),np.arange(106.2,106.95,.12)]: add(rui(.03,2500,8000)*np.exp(-t(.03)*110),s0,.07)
for i,s0 in enumerate((105.7,107.0)):
    metal(s0,.20,1900-120*i); bate(s0,.30,140); add(cel((81,86)[i],1.4),s0+.01,.12); tilinta(s0+.12,.07)
metal(107.42,.16,1300); tilinta(107.46,.10); tilinta(107.6,.06)
for k in range(3): passo(108.1+(k+1)*.419,.10,150,1500)
for k in range(6): add(rui(.16,1400,7000)*np.sin(np.pi*t(.16)/.16)**.5,113.98+k*.507,.13*.72**k,.2)
add(rui(.05,800,4000)*np.exp(-t(.05)*60),114.82,.10); add(rui(.05,800,4000)*np.exp(-t(.05)*60),115.1,.05)
for s0 in (115.75,): q=t(.5); add(freq(330+60*np.sin(2*np.pi*3*q)+25*np.sin(2*np.pi*24*q))*np.sin(np.pi*q/.5),s0,.07,.2)
OFF=0
# ---- parte 4: escola
def chia(s0,d,v,f=900): q=t(d); add(freq(f+260*np.sin(q*31)+500*q)*np.sin(np.pi*q/d)*(.6+.4*np.sin(2*np.pi*47*q)),s0,v)
E=129.8
for a,b in ((-.1,.75),(.95,1.75),(1.95,2.8),(3.0,3.85),(4.05,4.95)):
    chia(E+max(a,.02)+.04,.26,.045,760+90*a); passo(E+max(a,.02)+.18,.13); passo(E+b-.2,.13); passo(E+max(a,.02)+.3,.05,250,2200); passo(E+b-.32,.05,250,2200)
add(rui(9.7,150,900),151.8,.02); add(rui(7,250,1600)*(.5+.5*np.abs(np.sin(2*np.pi*1.3*t(7))))*np.interp(t(7),[0,.3,5,6.6,7],[0,1,1,.15,0]),E,.022)
bate(137.0,.05,170); add(rui(.2,1500,6000)*np.sin(np.pi*t(.2)/.2),136.95,.05)
q=t(.16); add(freq(210-90*q/.16+60*np.sin(2*np.pi*18*q))*np.sin(np.pi*q/.16),139.6,.30); add(rui(.05,500,2500)*np.exp(-t(.05)*60),139.72,.12)
for k in np.arange(152.0,161.4,1.0): add(rui(.02,1800,6000)*np.exp(-t(.02)*200),k,.28 if k<156.7 else .1); add(freq(1500*np.ones(int(.03*SR)))*np.exp(-t(.03)*120),k,.16 if k<156.7 else .05); add(freq(420*np.ones(int(.05*SR)))*np.exp(-t(.05)*70),k,.13 if k<156.7 else .04)
for k in range(6): add(rui(.02,3000,9000)*np.exp(-t(.02)*220),153.45+k*.006,.3)   # todos piscam juntos
for a,d in ((154.75,.5),(155.45,.5),(156.1,.35)): q=t(d); add(rui(d,350,2600)*np.sin(np.pi*q/d)**.6*(.65+.35*np.sin(2*np.pi*29*q)),a,.32,.2); chia(a+.05,d*.8,.02,420)
for k in range(12):
    s0=156.7+.12+k*.34; add(rui(.07,700,5200)*np.exp(-t(.07)*62),s0,.6); add(rui(.12,400,1800)*np.exp(-t(.12)*34),s0+.012,.2)
# sala
x=np.stack([L,R])
for d,g in ((.031,.16),(.047,.13),(.083,.09),(.127,.06)):
    k=int(d*SR); y=np.zeros_like(x); y[:,k:]=x[::-1,:-k]*g; x=x+y
x=x[:,:N]*.62
# vozes: (arquivo, inicio, fim, instante no video, quem, volume)
def ler(f,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).T
F=[('narrador1',0,20.8,.25,'n',1),('narrador1',21.9,23.4,28.2,'n',1),('narrador1',23.5,27.82,30.25,'n',1),('narrador1',27.84,30.3,34.7,'n',1),('narrador1',30.36,36.27,42.3,'n',1),('narrador1',36.28,38.78,51.95,'n',1),('narrador1',38.8,40.28,54.75,'n',1),('narrador1',40.29,42,56.75,'n',1),
('kleber5',0,2.95,21.6,'k',.95),('kleber5',4.4,5.76,37.9,'k',.95),('pai2',0,3.05,24.85,'p',1),('pai2',3.95,5.12,40.0,'p',1),
('narrador3',0,3.3,59.55,'n',1),('pai3',0,4.75,63.05,'p',1),('narrador3',3.3,5.9,70.35,'n',1),('narrador3',5.9,10.5,73.5,'n',1),('pai3',4.75,7.15,79.25,'p',.95),
('kleber8',0,1.4,81.95,'k',.95),('pai3',7.15,8.1,84.1,'p',.9),('kleber8',1.4,3.25,85.0,'k',.95),('pai3',8.1,9.05,86.75,'p',.9),('kleber8b',0,2.6,88.9,'k',.95),('pai3b',.75,6.56,91.5,'p',1),('narrador3b',0,5.6,99.2,'n',1),
('kleber8b',2.7,5.7,108.25,'k',1),('policial3',0,2.4,111.3,'g',1),('kleber8b',5.7,6.88,113.35,'k',1),('policial3b',.62,1.92,115.1,'g',1),('kleber8',3.25,4.82,120.65,'k',1),('policial3',2.4,3.85,122.15,'g',1),('kleber8',4.82,6.08,123.5,'k',1),('policial3',3.85,5.44,124.6,'g',1),
('narrador4',0,4.62,130.1,'n',1),('narrador4',4.62,6.32,134.95,'n',1),('dinho4',0,1.95,137.2,'d',1),('pai4',0,3.0,139.3,'p',1),('dinho4',2.0,2.95,142.55,'d',1),('pai4',3.0,4.75,143.7,'p',1),('dinho4',3.1,6.67,145.8,'d',1),('pai4',4.75,6.88,149.75,'p',.95),('kleber10',0,2.0,157.55,'k',1.05)]
def mudo(x,c):   # leva o corte para o meio do silencio mais perto; nunca corta em cima de fala
    H=441; n=len(x)//H; q=np.sqrt((x[:n*H].reshape(-1,H)**2).mean(1))<.004; q=np.r_[True,True,q,True,True]; best=None; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j-i>=3:
                p,r=(i-2)*H/SR,(j-2)*H/SR; k=min(max(c,p+.015),r-.015); 
                if best is None or abs(k-c)<abs(best-c): best=k
            i=j
        else: i+=1
    assert best is not None and abs(best-c)<.35,('corte em cima de fala',c,best); return min(max(best,0),len(x)/SR)
voz=np.zeros(N); por={k:np.zeros(N) for k in 'nkpgd'}; cache={}
for f,a,b,at,q,v in F:
    if f not in cache: cache[f]=ler(f)[0]
    a2,b2=mudo(cache[f],a),mudo(cache[f],b); at+=a2-a; a,b=a2,b2
    s=cache[f][int(a*SR):int(b*SR)].astype(float).copy(); s*=.115*v/np.sqrt(np.mean(s[np.abs(s)>.015]**2)); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:N-i]; por[q][i:i+len(s)]+=s
voz=sum(por.values()); voz=np.tanh(voz*1.5)/1.5
# musica: furtiva ate a fala do pai; a cancao entra quando o menino "achou bonito" e some para o cofre ser ouvido
mus=np.zeros((2,N))
def musica(f,de,at,ate,v,ent=.4,sai=1.2):
    m=ler(f,2)[:,int(de*SR):].astype(float); n=min(m.shape[1],int((ate-at)*SR)); m=m[:,:n]*v; q=np.arange(n)/SR; i=int(at*SR); mus[:,i:i+n]+=m*np.minimum(1,q/ent)*np.minimum(1,(n/SR-q)/sai)
musica('mus_furtiva',2.2,0,26.6,.62,.1,2.6); musica('mus_ninar',.45,27.7,59.6,.8,.8,1.3)
musica('mus_furtiva',12.0,59.5,73.6,.62,.3,1.2); musica('mus_furtiva',2.2,74.6,88.9,.6,.8,2.0); musica('mus_ninar',.45,88.5,105.4,.8,.6,1.2); musica('mus_praca',0,105.1,126.35,.62,.15,.25); musica('mus_praca',8.0,129.8,137.0,.55,.2,.6); musica('mus_furtiva',12.0,137.0,152.1,.55,.3,.35)
auto=np.interp(np.arange(N)/SR,[0,7.75,7.9,9.0,9.6,42,48.0,48.5,51.2,52.2,59.4,67.5,67.6,69.2,70.2,77.7,77.9,78.6,79.4,112.6,113.4,118.0,119.8,120.5,129.8],[1,1,.06,.06,1,1,.8,.16,.16,1,1,1,.05,.05,1,1,.12,.12,1,1,.4,.3,.3,1,1])
e=np.convolve(np.abs(voz)[::480],np.ones(28)/28,'same'); e=np.interp(np.arange(N),np.arange(len(e))*480,e); duck=1-.62*np.clip(e/.05,0,1)
x=x+mus*auto*duck*.55+voz; x*=np.minimum(1,(DUR-np.arange(N)/SR)*1.6); x=np.tanh(x*1.05); x/=np.abs(x).max()*1.12
FPS=24; nf=int(DUR*FPS-.01)+1; env={}
for k,v in por.items():
    r=np.array([np.sqrt(np.mean(v[int(f/FPS*SR):int(f/FPS*SR)+2000]**2)+1e-12) for f in range(nf)]); env[k]=[round(float(min(1,z/.17)),2) for z in r]
open('tempo.js','w').write('export default '+json.dumps(dict(dur=DUR,env=env,cliques=CLQ))+';\n')
w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes()); print('duracao',DUR)
