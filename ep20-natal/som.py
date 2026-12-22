"""Audio do EP20: jingle bells sujo que acelera, golpes, e silencio nas respostas"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}.mp3','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
src=dict(x=(ff('comenta',1,.94),1),k=(ff('kleber',1,.94),1),m=(ff('mae',1.03),1.03),t=(ff('gui',1.02,1.05),1.02),s=(ff('gui',1,.84),1),e=(ff('gui',1,1.42),1),c=(ff('peru',1.0),1),j=(ff('dinho'),1),r=(ff('dinho',1.04,.86),1.04))
# cena, duracao, falas (nome, voz, inicio, fim, atraso, legenda, destaque)
P=[('garfo',3.1,[('so','m',.18,2.52,.68,'SÓ COME QUANDO TODO MUNDO CHEGAR!',0)]),('falta',1.35,[('tioF','m',3.5,4.56,.15,'FALTA O SEU TIO!',1)]),('pensa',.95,[]),
('tio',2.6,[('ocup','t',.1,1.2,1.3,'TÁ OCUPADO!',1)]),('japao',1.6,[('jap','m',5.26,6.64,.12,'E O SEU PRIMO DO JAPÃO?!',0)]),('furo',2.7,[('bom','j',.02,.92,1.6,'Bom dia?',1)]),
('noel',2.95,[('trab','s',1.86,3.2,1.45,'EU TÔ TRABALHANDO!',1)]),('renas',3.0,[('rapi','r',1.54,4.28,.2,'É RAPIDINHO, MOÇO!',0)]),
('reclama',3.75,[('gente','m',7.34,8.72,.5,'Ainda falta gente.',0),('quem','k',.1,.4,2.0,'Quem?',0),('todo','m',9.18,10.28,2.55,'TODO MUNDO!',1)]),('ta',1.15,[('ta','k',1.46,1.84,.5,'Tá.',1)]),
('mundo',3.0,[]),('passas',3.9,[('arroz','e',4.18,5.52,.75,'TROUXE ARROZ COM PASSAS!',1)]),('quase',2.1,[('um','m',11.06,11.84,1.0,'Falta um.',1)]),('viram',1.7,[]),
('voce',2.05,[('ahe','k',2.58,3.88,.5,'Ah, é.',1)]),('celular',2.2,[]),('mao',3.0,[('lavou','m',12.5,13.32,.95,'Já lavou a mão?',1)]),('fila',4.95,[('frente','k',4.3,5.36,1.6,'Eu tô na sua frente.',0),('coment','x',.06,1.98,2.9,'Comenta aí pra guardar lugar.',0)]),
('engole',2.5,[]),('cachorro',2.6,[('cade','c',.06,1.5,.12,'CADÊ O PERU?!',1)]),('sobrou',3.5,[('sobrou','k',5.86,6.88,.35,'Sobrou o arroz.',0)])]
C=[];L=[];G={};fim={};t=0
for nome,d,fs in P:
    C.append((nome,round(t,3)))
    for k,q,a,b,at,lg,hi in fs: G[k]=(q,a,b,t+at,lg,hi)
    t+=d
DUR=round(t+.12,2); n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}; tr={k:np.zeros(n) for k in 'kmtsejrn'}
for k,(q,a,b,at,lg,hi) in G.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); s*=.17/np.sqrt(np.mean(s[abs(s)>.02]**2))*(.8 if k in ('um','gente') else 1); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); w={'c':'m','x':'k'}.get(q,q); s=s[:n-i]; tr[w][i:i+len(s)]+=s; fim[k]=at+len(s)/SR; L.append([at,fim[k]+.06,lg,hi,w])
def parte(k,tempo,l1,l2,h1=0,h2=1):
    global L; a=G[k][3]; w=[l for l in L if abs(l[0]-a)<1e-6][0]; L.remove(w); v=src[G[k][0]][1]; c=a+(tempo-G[k][1])/v; L+=[[a,c,l1,h1,w[4]],[c,w[1],l2,h2,w[4]]]; return c
parte('so',.86,'SÓ COME','QUANDO TODO MUNDO CHEGAR!',0,1); parte('rapi',3.08,'É RAPIDINHO, MOÇO!','É RAPIDINHO!',0,1)
L=[[a,min(b,min([x for x in en.values() if x>a+.01])),s,h,w] for a,b,s,h,w in L]; L.sort(); L=[[round(a,3),round(min(b,L[i+1][0]) if i+1<len(L) else b,3),s,h,w] for i,(a,b,s,h,w) in enumerate(L)]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
M={k:v[3] for k,v in G.items()}; M['farroz']=fim['arroz']; M['flavou']=fim['lavou']; M['fsobrou']=fim['sobrou']; M['fcade']=fim['cade']
json.dump(dict(dur=DUR,cenas=C,leg=L,env=env,m={k:round(v,3) for k,v in M.items()}),open(f'{H}/tempo.json','w'),ensure_ascii=False)
rng=np.random.default_rng(5); fx=np.zeros(n); q=lambda d: np.arange(int(d*SR))/SR
def filt(s,lo,hi): f=np.fft.rfftfreq(len(s),1/SR); return np.fft.irfft(np.fft.rfft(s)/(1+(f/hi)**4)*((f/lo)**4/(1+(f/lo)**4)),len(s))
def add(s,at,k): i=int(max(0,at)*SR); s=s[:max(0,n-i)]; fx[i:i+len(s)]+=k*s
def rui(d,lo,hi): w=filt(rng.normal(size=int(d*SR)),lo,hi); return w/np.percentile(abs(w),99.5)
def bum(at,k,f=46,d=.9): x=q(d); add(np.sin(2*np.pi*(f*x+2.4*(1-np.exp(-x*25))))*np.exp(-x*5),at,k); add(rui(d,40,900)*np.exp(-x*20),at,k*.5)
def bat(at,k,lo=80,hi=900,c=34): x=q(.16); add(rui(.16,lo,hi)*np.exp(-x*c),at,k)
def passa(at,k=.14,d=.28,lo=600,hi=5000): add(rui(d,lo,hi)*np.sin(np.pi*q(d)/d)**2,at-d*.6,k)
def motor(at,d,f0,f1,k,ru=.7): x=q(d); f=f0+(f1-f0)*np.minimum(1,x/d*3); ph=2*np.pi*np.cumsum(f)/SR; s=np.sign(np.sin(ph))*.5+np.sin(ph*.5)+.6*np.sin(ph*3)+rui(d,900,7000)*ru*(1+np.sin(ph)); add(np.tanh(s*1.6)*np.minimum(1,x*40)*np.minimum(1,(d-x)*200),at,k)
def sino(at,f,k,d=1.0): x=q(d); add((np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6))*np.exp(-x*4),at,k)
def sobe(at,d,a,b,k): x=q(d); add(np.sin(2*np.pi*(a*x+(b-a)*x*x/(2*d)))*np.minimum(1,x*20)*np.minimum(1,(d-x)*30),at,k)
def boing(at,k=.13,f=170): x=q(.6); add(np.sin(2*np.pi*(f*x+9*np.sin(2*np.pi*11*x)*np.exp(-x*3)))*np.exp(-x*6),at,k)
def vidro(at,k=.3):
    x=q(.7); add(rui(.7,3000,12000)*np.exp(-x*7),at,k)
    for i in range(12): sino(at+.03+rng.random()*.5,2200+2600*rng.random(),.035,.3)
hz=lambda m:440*2**((m-69)/12); mu=np.zeros(n)
def nota(m,at,d,k,dec=9): x=q(d); s=(np.sin(2*np.pi*hz(m)*x)+.3*np.sign(np.sin(2*np.pi*hz(m)*x))*np.exp(-x*14))*np.exp(-x*dec)*np.minimum(1,x*400); i=int(at*SR); s=s[:max(0,n-i)]; mu[i:i+len(s)]+=k*s
def groove(a,b,bpm,k=1,tom=0):   # baixo sujo e bateria: nada de musica de crianca
    bt=60/bpm; j=0; ln=[33,33,45,33,36,33,40,43,33,33,45,33,31,31,43,32]; fimi=int(b*SR)
    while a+j*bt/2<b-.02:
        at=a+j*bt/2; nota(ln[j%16]+tom,at,bt*.5,1.0*k,6)
        x=q(.16); i=int(at*SR); s=np.zeros(len(x))
        if j%4==0: s+=np.sin(2*np.pi*(50*x+3*(1-np.exp(-x*40))))*np.exp(-x*17)*3
        if j%4==2: s+=rui(.16,700,7000)*np.exp(-x*20)*1.5
        s+=rui(.16,6000,14000)*np.exp(-x*95)*.55; s=s[:max(0,n-i)]; mu[i:i+len(s)]+=s*k; j+=1
    mu[fimi:fimi+SR]=0

def buz(at,d,f,k):   # buzina de baleia: grave, com o canto no fim
    x=q(d); e=np.minimum(1,x*40)*np.minimum(1,(d-x)*14); g=1+.35*np.clip((x-d*.6)/(d*.4),0,1); ph=2*np.pi*np.cumsum(f*g)/SR; add(np.tanh(1.6*(np.sin(ph)+.6*np.sin(ph*1.26)+.4*np.sin(ph*2)))*e,at,k)
def agua(at,d,k,lo=300,hi=5000): x=q(d); add(rui(d,lo,hi)*np.minimum(1,x*8)*np.minimum(1,(d-x)*8),at,k)
def cliq(at,k=.3): bat(at,k,2000,9000,70)
def bells(a,b,bpm,k=1,tom=0):   # jingle bells no sino, por cima do baixo sujo
    bt=60/bpm; ln=[(76,1),(76,1),(76,2),(76,1),(76,1),(76,2),(76,1),(79,1),(72,1.5),(74,.5),(76,4),(77,1),(77,1),(77,1.5),(77,.5),(77,1),(76,1),(76,1),(76,.5),(76,.5),(76,1),(74,1),(74,1),(76,1),(74,2),(79,2)]; t=a; i=0
    while t<b-.05: m,d=ln[i%len(ln)]; nota(m+tom,t,min(.5,b-t),.8*k,5); nota(m+12+tom,t,min(.4,b-t),.35*k,8); t+=d*bt/1.0*.5; i+=1
    t=a
    while t<b-.05: i=int(t*SR); w=rui(.07,7000,15000)*np.exp(-q(.07)*50)*.5*k; w=w[:max(0,n-i)]; mu[i:i+len(w)]+=w; t+=bt/2
def g2(a,b,bpm,k=1,tom=0): groove(a,b,bpm,k*.85,tom+3); bells(a,b,bpm,k,tom)
def fisga(at): sobe(at-.28,.28,500,2400,.07); passa(at,.4,.3); bat(at,.8,70,1200)
def carr(at,d,k=.1):
    t=at
    while t<at+d: bat(t,k,2500,9000,120); t+=.045
def gente8(at,d,k):   # murmurio de multidao: vozes graves e medias
    x=q(d); s=np.zeros(len(x))
    for i in range(26): f=95+240*rng.random(); s+=np.sign(np.sin(2*np.pi*f*x+4*np.sin(2*np.pi*(2+4*rng.random())*x+i)))*np.clip(np.sin(2*np.pi*(1.5+3*rng.random())*x+i*2),0,1)
    s=filt(s,200,1600); s/=np.percentile(abs(s),99.5); add(s*np.minimum(1,x*8)*np.minimum(1,(d-x)*12),at,k)
S=st
g2(0,S['garfo']+.6,132); groove(S['garfo']+.66,S['falta'],126,.6); g2(S['falta'],S['pensa'],132); g2(S['tio'],S['japao'],144,1.05); g2(S['japao'],S['furo'],132); g2(S['furo'],S['furo']+1.45,150,1.05); g2(S['noel'],S['renas'],156,1.1); g2(S['renas'],S['reclama'],138); groove(S['reclama'],M['quem']-.15,120,.6); g2(M['todo']-.05,S['ta'],150,1.1); g2(S['mundo'],S['passas'],176,1.2,2); g2(S['passas'],M['farroz']-.02,144,1,2); g2(S['engole'],S['engole']+.72,132); g2(S['cachorro'],M['fcade']+.05,150); g2(M['fsobrou']+.15,DUR-.1,138,.9)
for c in ('falta','tio','japao','furo','noel','renas','reclama','mundo','passas','engole'): passa(S[c])
bum(0,.6); [sino(.03+i*.08,1046+i*160,.06,.5) for i in range(5)]; T0=S['garfo']+.62; bat(T0,1.1,400,7000); bat(T0,.6,80,500); [sino(T0+.05+i*.13,2900+i*170,.06,.35) for i in range(4)]
[cliq(S['pensa']+.2+i*.0,.2) for i in range(1)]; sino(S['pensa']+.72,1760,.12,.7)
x0=S['tio']; carr(x0+.05,.7); fisga(x0+.8); sobe(x0+.8,.5,900,260,.1); bum(x0+1.3,.9); bat(x0+1.3,.6,1200,6000); agua(x0+1.32,.7,.22,500,6000); sino(x0+1.32,620,.12,.6)
x0=S['furo']; [bat(x0+.05+i*.11,.5,80,1800) for i in range(4)]; carr(x0+.35,.38); fisga(x0+.75); [bat(x0+.8+rng.random()*.5,.14,200,3000) for i in range(16)]; boing(x0+1.1,.16,150); x=q(1.2)
for f in (880,1318): sino(x0+1.12,f,.05,.8)
x0=S['noel']; passa(x0+.3,.3,.4); [sino(x0+.08+i*.12,2500+(i%2)*350,.05,.18) for i in range(22)]; carr(x0+.55,.38); fisga(x0+.95); sobe(x0+.95,.42,1500,240,.12); bum(x0+1.37,.9); boing(x0+1.38,.14,130)
x0=S['renas']; motor(x0,3.0,30,30,.07,.2); [bat(x0+.1+i*.42,.16,1500,5000) for i in range(6)]; [sino(x0+.1+i*.5,660 if i%2 else 880,.04,.3) for i in range(6)]; [sino(x0+.25+i*.37,2700,.04,.15) for i in range(7)]
bat(S['reclama']+.03,.4,60,700); sino(M['gente']-.02,2600,.05,.3); bum(M['todo'],.8)
x0=S['mundo']; [bum(x0+.05+i*.42,.55,44,.5) for i in range(7)]; add(rui(3.0,50,1500)*np.linspace(.15,1,int(3*SR)),x0,.34); sobe(x0+.2,2.7,110,900,.06); gente8(x0+.2,2.8,.2); carr(x0+.1,2.8,.07); [boing(x0+.4+i*.55,.07,220+30*i) for i in range(5)]; bum(x0+2.93,1.0,38,1.4)
gente8(S['passas'],M['farroz']-S['passas']+.02,.17); boing(M['arroz']-.2,.12,260); x=q(.55); passa(M['farroz']+.45,.3,.4); [bat(M['farroz']+.12+rng.random()*.35,.06,200,1500) for i in range(24)]; [sino(M['farroz']+1.05+i*.0,3100,.015,.3) for i in range(1)]
x0=M['farroz']+.75; xx=q(.16)
for i in range(8): add(np.sin(2*np.pi*4300*q(.05))*np.hanning(int(.05*SR)),x0+i*.12,.02)
gente8(S['quase'],.95,.05); [cliq(S['quase']+.1+i*.22,.12) for i in range(4)]
bum(S['viram']+.6,.9,36,1.4); passa(S['viram']+.66,.5,.4); [bat(S['viram']+.5+rng.random()*.25,.14,120,1200) for i in range(40)]
bat(S['voce']+.98,.3,500,4000); carr(S['voce']+1.05,.4,.08); passa(S['voce']+1.62,.5,.4); sobe(S['voce']+1.5,.5,700,2400,.07)
x0=S['celular']; passa(x0+.12,.35,.4); sino(x0+.92,3300,.14,.5); bat(x0+.92,.5,2000,9000); carr(x0+1.05,.65,.09); fisga(x0+1.75); vidro(x0+1.78,.35); sobe(x0+1.75,.45,300,2600,.12); add(rui(.5,200,8000)*np.linspace(.2,1,int(.5*SR))**2,x0+1.72,.4)
x0=S['mao']; bum(x0+.02,1.0,40,1.2); boing(x0+.05,.14,140); passa(x0+.55,.12,.4)
gente8(S['fila'],1.5,.06); sino(S['fila']+.12,988,.12,.6); sino(S['fila']+.3,784,.12,.8); cliq(S['fila']+1.12,.25); cliq(M['coment']-.1,.25); sino(M['coment']-.05,1568,.05,.3)
x0=S['engole']; [sino(x0+.08+i*.16,1568,.03,.12) for i in range(3)]; sobe(x0+.72,.4,300,1500,.14); add(rui(.4,400,6000)*np.linspace(.2,1,int(.4*SR)),x0+.74,.3); bat(x0+1.13,1.0,100,3000); bum(x0+1.15,.7); boing(x0+1.2,.16,120); bat(x0+1.74,.4,300,2000); [bat(x0+1.97+i*.06,.4,1800,8000) for i in range(4)]; sino(x0+1.98,2200,.1,.4)
x0=S['cachorro']; bum(x0+.05,.7); x0=M['fcade']+.12; x=q(.75); f=78+26*np.sin(2*np.pi*3*x)-20*x; ph=2*np.pi*np.cumsum(f)/SR; add(np.tanh(2.2*np.sign(np.sin(ph))*(.6+.4*np.sin(2*np.pi*29*x))+rui(.75,80,700)*.8)*np.sin(np.pi*np.minimum(1,x/.75))**.5,x0,.32)
boing(M['fsobrou']+.2,.12,250); sino(M['fsobrou']+.62,1318,.1,.6); sino(M['fsobrou']+.72,1760,.1,.8)
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.4+(fx+mu*.085)*(1-.45*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
