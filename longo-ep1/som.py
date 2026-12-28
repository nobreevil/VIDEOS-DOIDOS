# Som do episodio: vozes e musicas da ElevenLabs, efeitos sintetizados. Rodar depois de roteiro.py. Gera som.wav
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; D=json.load(open('falas.json')); C=json.load(open('cortes.json')); DUR=D['DUR']; N=int(DUR*SR); L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int(s*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
I={x[0]:x[1] for x in D['SC']}; J={x[0]:x[2] for x in D['SC']}; VC={x[0]:x[4:6] for x in D['SC']}; S=lambda n,o=0: I[n]+max(0,o-VC[n][1])/VC[n][0]  # o = tempo da cena, igual ao dos c01.js a c10.js
# tempo parado: (comeca, volta)
GEL=[(S('a3',1.6),S('a9',1.0)),(S('d4',1.15),S('d8',1.7)),(S('h3',1.7),S('i1',.8)),(S('j5',2.55),S('j13',4.35))]
# ---- vozes
A={f:le(f) for f in {C[i][0] for i,*_ in D['F']}}; VO=np.zeros(len(L))
def filtra(x,a,b): X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X*=1/(1+(a/np.maximum(f,1))**4)/(1+(f/b)**6); return np.fft.irfft(X,len(x))
def sala(x,d,v):  # eco curto de ambiente
    n=int(d*SR); h=rg.normal(size=n)*np.exp(-np.arange(n)/n*6); h[:int(.012*SR)]=0; m=len(x)+n; y=np.fft.irfft(np.fft.rfft(x,m)*np.fft.rfft(h,m),m); y=filtra(y,250,5200); y*=v*np.abs(x).max()/max(1e-6,np.abs(y).max()); y[:len(x)]+=x; return y
AMB={'c04':(.9,.16),'c05':(.35,.08),'c06':(.4,.09),'c08':(1.6,.17),'c10':(.5,.10),'c03':(.45,.08)}
for i,a,b,q in D['F']:
    f,x0,x1=C[i]; y=A[f][int(x0*SR):int(x1*SR)].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.60; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at=int(a*SR); VO[at:at+len(y)]+=np.abs(y)
    if q=='v': y=np.tanh(filtra(y,420,3600)*2.2)*.5
    elif q!='kp':
        c=next(c for n,s,e,c,*_ in D['SC'] if s<=a<e); g=AMB.get(c)
        if g: y=sala(y,*g)
    add(y,a,1.18 if q=='i' else 1.05)
VZ=L.copy(); c_=np.concatenate([np.zeros(7200),VO,np.zeros(7201)]).cumsum(); du=(c_[14400:]-c_[:-14400])[:len(L)]/14400; du=1-.82*np.minimum(1,du*8)
M={n:le(n) for n in ('misterio','escola','casa','torre')}
for n in M: M[n]/=np.percentile(np.abs(M[n]),99.5)/.62
def nivel(x):  # trecho fraco da musica sobe e trecho forte desce, para nunca parecer que o som sumiu
    h=SR//4; k=len(x)//h+1; e=np.array([np.sqrt((x[max(0,(j-3)*h):(j+4)*h]**2).mean()+1e-9) for j in range(k)]); g=np.clip(.20/e,.75,2.6); g=np.convolve(np.pad(g,2,'edge'),np.ones(5)/5,'valid'); x*=np.interp(np.arange(len(x)),np.arange(k)*h+h/2,g)
def mus(m,de,at,ate,v,ent,sai):
    at=max(0,at-.4) if ent>=.3 else at; ate=min(DUR,ate+.35) if sai>=.5 else ate  # uma musica entra por cima da outra
    n=int((ate-at)*SR); x=M[m][int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a)**.7; x[-b:]*=np.linspace(1,0,b); i=int(at*SR); nivel(x); add(x*du[i:i+n],at,v)
# ---- efeitos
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
def chimbau(s,v=.05,d=.5,p=0): add(rui(d,5000,14000)*np.exp(-t(d)*7),s,v,p)
def lata(s,v=.3):
    q=t(.9)
    for f,k in ((410,1),(673,.7),(1090,.6),(1711,.35)): add(np.sin(2*np.pi*f*q)*np.exp(-q*(6+f/400)),s,v*k*.4)
    add(rui(.05,400,4000)*np.exp(-t(.05)*60),s,v)
def chuva(a,b,v,ent=.15,sai=.3):  # chuva: chiado + pingos soltos
    d=b-a; n=int(d*SR); x=rui(d,900,9000)*.55+rui(d,180,1200)*.5; g=np.zeros(n)
    for k in range(int(d*70*v)):
        i=rg.integers(0,max(1,n-900)); g[i:i+900]+=rg.uniform(.2,.9)*np.exp(-np.arange(900)/140)*np.sin(np.arange(900)*rg.uniform(.08,.3))
    x=x*.5+g*.10; e,f=int(ent*SR),int(sai*SR); x[:e]*=np.linspace(0,1,e); x[-f:]*=np.linspace(1,0,f); i=int(a*SR); add(x*du[i:i+n]**.6,a,v*.62)
def trovao(s,v=.8,d=2.6):
    q=t(d); add(rui(d,28,260)*np.exp(-q*1.7)*(1+.5*np.sin(q*17)*np.exp(-q)),s,v); add(rui(.35,300,6000)*np.exp(-t(.35)*13),s,v*.45); grave(s,v*.5)
def pingo(s,v=.4):
    q=t(.22); add(np.sin(2*np.pi*(900+900*q/.22)*q)*np.exp(-q*24),s,v); add(rui(.03,1500,7000)*np.exp(-t(.03)*120),s,v*.4)
def guarda(s,v=.3): add(rui(.16,120,1500)*np.sin(np.pi*np.minimum(1,t(.16)/.05)/2)*np.exp(-t(.16)*22),s,v); tac(s+.05,v*.5)
def palmas(a,b,v=.1):
    for k in range(int((b-a)*55)): s=rg.uniform(a,b); add(rui(.05,700,4000)*np.exp(-t(.05)*90),s,v*rg.uniform(.3,1),rg.uniform(-.7,.7))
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
def zunido(a,b,f0,f1,v): d=b-a; q=t(d); add(fq(f0+(f1-f0)*(q/d)**2)*.25*np.minimum(1,q/.05)*np.minimum(1,(d-q)/.08),a,v); liso(a,b,min(f0,f1)*2,6000,v*.6,.1,.05)
def motor(a,b,v,sai=.4,en=.15): liso(a,b,30,420,v,sai,en); liso(a,b,300,2600,v*.35,sai,en)
def prato2(s,v=.12,k=0,p=0):
    q=t(.35); f=1500+370*(k%7)
    add((np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*2.76*q)+.3*np.sin(2*np.pi*f*5.4*q))*np.exp(-q*(16+3*(k%4)))*.5,s,v,p); add(rui(.02,2000,9000)*np.exp(-t(.02)*180),s,v*.6,p)
def crec(s,v=.10):
    for k in range(4): add(rui(.04,1800,7000)*np.exp(-t(.04)*90),s+k*.05,v*rg.uniform(.5,1))
def robo(s,L,v=.09):
    for k,f in enumerate(L): q=t(.11); add(np.sin(2*np.pi*f*q)*np.sin(np.pi*q/.11)+.3*np.sin(4*np.pi*f*q)*np.sin(np.pi*q/.11),s+k*.12,v)
def para(s,v=.55):  # o tempo para: tudo e sugado para um ponto
    q=t(.55); add((rui(.55,300,5000)*(q/.55)**3),s-.55,v*.30); zunido(max(0,s-.5),s,180,1500,v*.10); grave(s,v*.9); q=t(2.2); add((np.sin(2*np.pi*1244*q)+.6*np.sin(2*np.pi*1865*q)+.4*np.sin(2*np.pi*2489*q))*np.exp(-q*2.6),s,v*.10)
def volta(s,v=.5):  # o tempo volta: o contrario
    q=t(.8); add(rui(.8,300,6000)*(q/.8)**2.5,s-.8,v*.26); q=t(.7); add(fq(60+500*np.exp(-q*7))*np.exp(-q*6),s,v*.7); tac(s,v*.8)
def tique(a,b,v=.05):  # relogio dentro do tempo parado
    k=0
    while a+k*.5<b-.05: s=a+k*.5; f=2100 if k%2 else 2600; q=t(.05); add(np.sin(2*np.pi*f*q)*np.exp(-q*130),s,v); add(rui(.03,1200,6000)*np.exp(-t(.03)*160),s,v*.8); k+=1
def botao(s,v=.22): tac(s,v); q=t(.4); add(np.sin(2*np.pi*1568*q)*np.exp(-q*13),s,v*.35)
def anda(n,a,b,v=.12,ritmo=.40,p=0,chao=(90,700)):
    s=S(n,a); ritmo/=VC[n][0]
    while s<S(n,b)-.05: add(rui(.09,*chao)*np.exp(-t(.09)*50),s,v*rg.uniform(.8,1.1),p); s+=ritmo
def obtur(s,v=.3): tac(s,v); add(rui(.05,1500,8000)*np.exp(-t(.05)*60),s+.06,v*.8)   # camera
def some(s,v=.10): q=t(.5); add(fq(1400*np.exp(-q*3)+200)*np.exp(-q*5)*.5,s,v); add(rui(.5,800,6000)*np.sin(np.pi*q/.5)**2,s,v*.5)   # alguem some da foto
def morde(s,v=.16): crec(s,v); tac(s+.02,v*.4)
def porta(s,v=.3): add(fq(90+50*np.exp(-t(.3)*12))*np.exp(-t(.3)*14),s,v); tac(s,v*.5)
def range_(a,b,v=.06,f=150):  # metal rangendo
    d=b-a; q=t(d); add((np.sin(2*np.pi*np.cumsum(f*(1+.35*np.sin(q*3.1)+.12*np.sin(q*17)))/SR)**5)*(.5+.5*np.sin(q*23))*np.minimum(1,q/.2)*np.minimum(1,(d-q)/.15),a,v); add(rui(d,300,1800)*(.4+.6*np.abs(np.sin(q*11)))*np.minimum(1,q/.2)*np.minimum(1,(d-q)/.15),a,v*.6)
def campainha(s,v=.16):
    for d,f in ((0,784),(.42,622)): q=t(1.1); add((np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*3*f*q)*np.exp(-q*6))*np.exp(-q*3.6),s+d,v)
def gente(a,b,v=.05): 
    d=b-a; q=t(d); x=np.zeros(len(q))
    for k in range(9): x+=rui(d,250+60*k,700+190*k)*np.maximum(0,np.sin(q*(5+k*.7)+k)*np.sin(q*(1.3+k*.21)+k*2))
    add(x*np.minimum(1,q/.3)*np.minimum(1,(d-q)/.12)*.5,a,v*2)
def grito(a,b,v=.06):  # torcida / susto
    d=b-a; q=t(d); x=sum(np.sin(2*np.pi*np.cumsum(f*(1+.05*np.sin(q*(5+k))+.12*np.sin(np.pi*q/d)))/SR)*(1+.5*np.sin(q*19+k)) for k,f in enumerate((330,392,440,523,587,698))); add((x*.15+rui(d,600,3200)*.8)*np.sin(np.pi*np.minimum(1,q/d))**.5,a,v)
def grilo(a,b,v=.012):
    s=a
    while s<b-.4:
        for k in range(3): q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045),s+k*.065,v,.4)
        s+=rg.uniform(.7,1.1)
def ave(a,b,v=.03):
    s=a+rg.uniform(.1,.8)
    while s<b-.4:
        f=rg.uniform(2400,3600)
        for k in range(int(rg.integers(2,5))): q=t(.08); add(np.sin(2*np.pi*np.cumsum(f*(1+.25*np.sin(q*39)))/SR)*np.sin(np.pi*q/.08),s+k*.11,v,rg.uniform(-.6,.6))
        s+=rg.uniform(1.2,2.8)
def quica(s,n=4,v=.3,d0=.55):
    d=d0
    for k in range(n): add(fq(95+120*np.exp(-t(.16)*30))*np.exp(-t(.16)*20),s,v); add(rui(.05,200,1500)*np.exp(-t(.05)*70),s,v*.4); s+=d; d*=.72; v*=.7

# ---- trilha
mus('misterio',0,0,S('a16',5.0),.34,.6,1.2)
mus('escola',0,S('b1'),J['b12'],.36,.3,.9); 
mus('escola',50,S('c1'),S('c6',.3),.34,.3,.7); mus('misterio',20,S('c6',.3),J['c16'],.30,1.2,1.0)
mus('escola',8,S('d1'),S('d4',1.15),.34,.2,.05); mus('misterio',56,S('d4',1.3),S('d8',1.65),.30,.8,.2); mus('escola',55,S('d8',3.0),J['d14'],.28,.4,.9)
mus('escola',20,S('e1'),S('e7',.1),.32,.5,.6); mus('casa',2,S('e8',1.9),J['e18'],.23,.5,.8)
mus('casa',38,S('f1'),J['f15'],.21,1.0,1.2)
mus('casa',0,S('g1'),S('g14',.3),.24,1.0,.5); mus('misterio',62,S('g14',.2),J['g15'],.34,.3,.5)
mus('escola',26,S('h1'),S('h2',.8),.34,.2,.15); mus('torre',0,S('h17')-45,S('i1',.75),.36,1.5,.5); mus('escola',26,S('i2',.45),S('i3',1.9),.32,.1,1.2)
mus('casa',66,S('i3',.6),J['i12'],.26,1.8,1.6)
mus('casa',8,S('j1'),S('j4',.1),.22,.8,.5); mus('misterio',4,S('j4',.1),S('j13',4.4),.40,.4,.05); mus('misterio',40,S('j13',4.45),DUR,.34,.3,1.2)
# ---- 1: a rua na chuva
chuva(0,S('a3',1.6),.34,.3,.03); chuva(S('a9',1.0),J['a16'],.36,.05,1.2)
for x in (2.2,2.75): passo(x-1.8,.10)
anda('a1',.2,2.6,.07,.62,0,(300,2500)); motor(S('a1',1.6),S('a3',1.6),.30,.02,1.4); liso(S('a2',.1),S('a3',1.6),700,3800,.10,.02,.3); q=t(1.15); add(fq(880+60*np.sin(q*50))*np.minimum(1,q/.1),S('a2',.25),.07); add(fq(1130+50*np.sin(q*43))*np.minimum(1,q/.1),S('a2',.25),.05)
q=t(1.1); add((np.sin(2*np.pi*311*q)+np.sin(2*np.pi*392*q))*np.minimum(1,q*60)*np.minimum(1,(1.1-q)*20),S('a3',.35),.10)   # buzina
anda('a4',.1,4.5,.13,.42,0,(200,1800)); crec(S('a4',2.7),.05); morde(S('a4',3.5)); crec(S('a4',4.0),.06); morde(S('a6',3.2)); crec(S('a6',3.6),.05)
range_(S('a7',.5),S('a7',4.4),.05,95); [toc(S('a7',.6+k*.5),.10) for k in range(8)]; pano(S('a8',.3),.05,.8); botao(S('a8',2.85))
motor(S('a9',1.0),S('a10',1.5),.34,2.0,.03); liso(S('a9',1.0),S('a9',2.6),700,3800,.08,1.0,.02); splash(S('a9',1.15),.30)
some(S('a10',1.4),.16); plim(S('a10',1.0),1319,.05,1.2)
anda('a14',.1,4.4,.12,.42,-.3,(200,1800)); grave(S('a15',.2),.5); trovao(S('a15',.5),.35); anda('a16',0,4.6,.10,.42,-.2,(200,1800)); grave(S('a16',.55),.45); trovao(S('a16',2.2),.22,3.4)
# ---- 2: chegada
ave(S('b1'),J['b12'],.022); gente(S('b1'),J['b12'],.022); anda('b1',0,4.6); obtur(S('b2',.05),.2); some(S('b2',1.8),.18)
for k in range(5): plim(S('b3',.25+k*.09),1175+80*k,.03,.2); some(S('b3',1.1+k*.45),.08)
for k in range(9): passo(S('b4',k*.28),.14)
guarda(S('b4',2.75),.3); [passo(S('b5',.5+k*.507),.12) for k in range(6)]; pano(S('b6',2.6),.05)
for o,v in ((1.15,.5),(3.40,.6),(4.35,.3)): caixa(S('b7',o),v*.8); toc(S('b7',o),.3)
pano(S('b7',1.95),.08,.8); pano(S('b7',5.0),.05,1.2); [bolha(S('b7',5.3+k*.16),.06,300+40*k) for k in range(7)]; plim(S('b7',6.4),1568,.08,.6)
morde(S('b10',2.2)); [passo(S('b11',k*.57),.13) for k in range(5)]; crec(S('b12',.5),.05)
# ---- 3: a sala
gente(S('c1'),S('c2',1.0),.10); ave(S('c1'),S('c4'),.012); anda('c2',0,3.3); [plim(S('c3',.35+k*.22),988+130*k,.035,.35) for k in range(5)]; gente(S('c3'),J['c3'],.03)
anda('c4',0,1.7); guarda(S('c4b',.05),.2); q=S('c4b',.85); tac(q,.14); tac(q+.16,.08); tac(q+.27,.05); grave(S('c4b',.3),.30)
for k in range(8): obtur(S('c6',.35+k*.42),.16); some(S('c6',.42+k*.42),.05)
[pano(S('c10',.6+k*.09),.04,.25) for k in range(8)]; grave(S('c10',2.6),.35); toc(S('c11',2.8),.18); crec(S('c11',1.8),.06)
for k in range(8): some(S('c15',2.2+k*.42),.06); tac(S('c15',2.2+k*.42),.05)
anda('c16',0,4.0); ave(S('c16'),J['c16'],.02)
# ---- 4: a quadra
[quica(S('d1',.21+k*.419),1,.20) for k in range(8)]; [passo(S('d1',k*.24),.10) for k in range(13)]; [add(fq(1700+300*np.sin(t(.09)*60))*np.sin(np.pi*t(.09)/.09),S('d1',o),.03) for o in (.7,1.9,2.6)]
pano(S('d2',.15),.10,.7); grave(S('d2',1.05),.5); lata(S('d2',1.05),.45); range_(S('d2',1.1),S('d2',2.3),.05,170); quica(S('d2',1.95),4,.26,.5); grito(S('d2',1.0),S('d2',2.2),.03)
range_(S('d3',.2),S('d3',3.2),.018,165); lata(S('d3',2.85),.35); range_(S('d4'),S('d4',1.15),.16,120); grave(S('d4',.05),.35); lata(S('d4',.3),.3)
anda('d5',2.4,4.9); pano(S('d7',.0),.05,.5); anda('d7',0,3.9,.15,.46); botao(S('d8',1.6)); toc(S('d8',.05),.18)
splash(S('d8',2.32),.0); grave(S('d8',2.32),1.0); lata(S('d8',2.32),.8); lata(S('d8',2.40),.5); estouro(S('d8',2.33),.5); trovao(S('d8',2.34),.5,1.8); [prato2(S('d8',2.4+rg.uniform(0,1.1)),.10,k,rg.uniform(-.6,.6)) for k in range(14)]; quica(S('d8',2.2),4,.2)
[passo(S('d9',.95+k*.58),.16) for k in range(4)]; caixa(S('d10',2.0),.22); anda('d13',0,3.3); grave(S('d14',.4),.25)
# ---- 5: o telhado
vento(S('e1'),J['e18'],.035,500); ave(S('e1'),S('e6'),.012); anda('e1',.1,3.6); [passo(S('e5',1.1+k*.63),.10) for k in range(5)]
plim(S('e7',.02),1760,.07,.18); liso(S('e7'),S('e8',1.95),1500,6000,.014,.02,.05); some(S('e8',1.95),.14)   # sem som
plim(S('e9',.02),880,.05,.2); anda('e17',1.4,4.3); grave(S('e13',.3),.25); plim(S('e18',5.0),1319,.06,.7)
# ---- 6: a casa
grilo(S('f1'),S('f7'),.014); vento(S('f1'),S('f7'),.018,400); anda('f1',0,4.4,.10,.42,.1); anda('f1',.2,4.4,.05,.45,-.6); pano(S('f2',.1),.05,.9); campainha(S('f2',2.2)); porta(S('f3',.35),.3); range_(S('f3',.35),S('f3',.95),.03,210)
anda('f7',0,4.1,.13,.42); some(S('f8',1.0),.06)
for n,o in (('f9',3.2),('f10',.95),('f10',2.55),('f11',1.0),('f12',.3),('f13',2.6)): q=t(.25); add(np.sin(2*np.pi*3100*q)*np.exp(-q*22),S(n,o),.03); toc(S(n,o),.05)
pano(S('f9',3.0),.05,.4); grave(S('f11',1.6),.3); plim(S('f11',1.65),622,.05,1.2)
# ---- 7: a calcada
grilo(S('g1'),J['g15'],.013); vento(S('g1'),J['g15'],.016,400); anda('g1',.35,2.6); porta(S('g1',.05),.18); pano(S('g7',.9),.05); obtur(S('g7',1.98),.32); plim(S('g8',.1),1047,.06,.6); crec(S('g9',.6),.10); pano(S('g9',.3),.06,.4); crec(S('g9',2.4),.07)
for o in (.5,.8,1.6): faisca(S('g14',o),.05); tac(S('g14',o),.12)
grave(S('g14',.1),.6); faisca(S('g15',.45),.07); tac(S('g15',.55),.2); desliga(S('g15',.55),.35); grave(S('g15',.9),.5)
# ---- 8: a torre
gente(S('h1'),S('h3',.6),.07); palmas(S('h1'),S('h2'),.05); morde(S('h1',2.8)); ave(S('h1'),S('h2'),.02)
range_(S('h2',.6),S('h3',1.7),.17,85); grave(S('h2',.75),.6); toc(S('h2',.75),.5); lata(S('h2',1.3),.3); grito(S('h3',.4),S('h3',1.7),.09); lata(S('h3',.9),.35); motor(S('h3',.2),S('h3',1.7),.28,.03,.8)
anda('h4',0,4.2,.16,.42); anda('h6',0,3.2,.14,.42,.25); [caixa(S('h6',.15+k*1.208),.35) for k in range(3)]; [caixa(S('h5',o),.16) for o in (.12,2.0)]
grave(S('h7',.1),.35); pano(S('h13',.7),.06); pano(S('h13',2.9),.06); pano(S('h13',5.1),.06); grave(S('h14',.05),.35); grave(S('h15',.05),.35); crec(S('h17',2.0),.05); anda('h18',0,2.8,.12,.42,.4)
for n in ('d7','h19','h20','h21'): liso(S(n),J[n],60,420,.12,.1,.1); anda(n,0,2.8,.14,.26); [borracha(S(n,.3+k*.7),.05) for k in range(4)]; [lata(S(n,.2+k*.9),.05) for k in range(3)]
crec(S('h22',.4),.10); pano(S('h22',.7),.04); anda('h23',0,4.4,.14,.46); toc(S('h24',.85),.12); botao(S('h25',2.4),.26)
# ---- 9: a queda
motor(S('i1',.8),S('i1',1.4),.4,.02,.02); grito(S('i1',.8),S('i1',2.4),.05); grave(S('i1',1.35),1.2); trovao(S('i1',1.35),1.0,3.0); splash(S('i1',1.42),1.0); lata(S('i1',1.37),.9); lata(S('i1',1.5),.6); estouro(S('i1',1.36),.6); chuva(S('i1',1.5),J['i1']+.5,.75,.1,.6); [prato2(S('i1',1.6+rg.uniform(0,1.6)),.08,k,rg.uniform(-.6,.6)) for k in range(12)]
grito(S('i2',.55),J['i2'],.20); palmas(S('i2',.6),S('i3',.5),.32); gente(S('i2',.6),S('i8'),.04); some(S('i3',2.0),.20); anda('i4',0,4.5,.10,.42); caixa(S('i6',1.6),.25); toc(S('i6',.8),.2); anda('i9',0,3.6,.07,.44,-.4); ave(S('i8'),J['i12'],.012); vento(S('i8'),J['i12'],.02,400); plim(S('i11',1.0),1568,.05,1.0); pingo(S('i11',3.4),.10); anda('i12',0,4.0,.06,.44,.1)
# ---- 10: a visita
grilo(S('j1'),S('j4'),.014); vento(S('j1'),S('j4'),.018,400); pano(S('j1',.3),.05,.9); campainha(S('j1',2.7)); porta(S('j2',.2),.3); range_(S('j2',.2),S('j2',.7),.03,210); grave(S('j4',.05),.7)
for o in (.95,2.55): q=t(.25); add(np.sin(2*np.pi*3100*q)*np.exp(-q*22),S('j4',o),.04)
anda('j4',0,2.2,.12,.42,.3); anda('j5',.1,2.1,.07,.42,.2); botao(S('j5',2.45),.2); pano(S('j7',.3),.09,.7); grave(S('j7',1.0),.3); grave(S('j9',.25),.45); pano(S('j12',.05),.08,.45); toc(S('j12',.48),.14); pano(S('j12',.6),.08,.45); toc(S('j12',1.03),.14); liso(S('j12',1.9),S('j12',2.8),300,1500,.04,.1,.3); plim(S('j12',2.85),1047,.10,2.0); plim(S('j12',2.92),1568,.08,2.2); grave(S('j12',2.85),.5); grave(S('j13',.8),.6)
for a,b in GEL: para(a); (volta(b) if b<S('j13') else None); tique(a+.6,b-.1,.050); liso(a,b,45,150,.05,.1,.5)
grave(S('j13',4.36),.5)
# ---- saida
for i,a,b,q in D['F']:
    p=slice(int(a*SR),int(b*SR)); r=lambda z: 20*np.log10(np.sqrt((z[p]**2).mean())+1e-6); x=r(VZ)-r(L-VZ)
    if x<9: print(i,'voz so',round(x,1),'dB acima do fundo')
x=np.stack([L,R],1)[:N]; e=int(.4*SR); x[-e:]*=np.linspace(1,0,e)[:,None]; x=np.tanh(x*1.25); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',DUR,'pico',round(float(np.abs(L).max()),2))
