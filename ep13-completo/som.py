"""Monta narracao + efeitos + musica e gera tempo.json (cortes, legendas, boca)."""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; T0=3.30
PADS=[(11.0,.65),(21.05,.35),(22.35,.35),(23.65,.35),(26.35,.10),(29.03,.30)]
g=lambda u: T0+u+sum(p for c,p in PADS if c<=u)
def load(f): 
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy()
    r=np.sqrt(np.mean(x[abs(x)>.02]**2)); return x*.17/r
a,b=load('fala1.mp3'),load('fala2.mp3'); DUR=round(g(30.62)+1.35,2); n=int(DUR*SR); v=np.zeros(n)
i1=int(3.2*SR); v[:min(i1,len(a))]+=a[:i1]
cs=[0]+[c for c,_ in PADS]+[len(b)/SR]
for c0,c1 in zip(cs,cs[1:]):
    s=b[int(c0*SR):int(c1*SR)].copy(); k=240; s[:k]*=np.linspace(0,1,k); s[-k:]*=np.linspace(1,0,k); i=int(g(c0)*SR); s=s[:n-i]; v[i:i+len(s)]+=s
C=[('A',0),('B',1.6)]+[(k,round(g(u),3)) for k,u in dict(pedi=0,coisas=1.56,desc=2.86,sabe=4.2,cart=5.9,contr=7.25,vigiar=8.34,amigos=9.45,cara1=11.03,cara2=13.1,cara3=14.38,heli=15.6,cima=17.1,mira=19.68,porque=21.15,bolso=22.45,mar=23.78,pe=24.86,voltei=25.72,pediu=26.42,dele=28.0,sombra=29.1,veio=29.62,fim=30.35).items()]
L=[(0,.94,'EU ALUGUEI UM',0),(.94,1.6,'HELICÓPTERO',1),(1.6,2.52,'PRA VIGIAR UM',0),(2.52,3.3,'CHINELO.',1)]
U=[(0,.92,'TUDO PORQUE EU PEDI'),(.92,1.58,'PRA ESSE SENHOR'),(1.58,2.8,'OLHAR MINHAS COISAS.'),(2.88,4.1,'UM DESCONHECIDO...'),(4.2,5.08,'QUE AGORA SABE'),(5.08,5.9,'EXATAMENTE',1),(5.9,7.2,'ONDE TÁ A MINHA CARTEIRA.'),(7.29,8.34,'CONTRATEI UM SEGURANÇA'),(8.34,9.4,'PRA VIGIAR O VELHO.'),(9.48,10.2,'ELES FICARAM'),(10.2,11.02,'AMIGOS.',1),(11.05,11.8,'BOTEI UM CARA'),(11.8,13.08,'PRA VIGIAR O SEGURANÇA.'),(13.1,14.36,'OUTRO PRA VIGIAR O CARA.'),(14.38,15.6,'OUTRO PRA VIGIAR O OUTRO.'),(15.62,16.38,'AÍ EU ALUGUEI O'),(16.38,17.1,'HELICÓPTERO.',1),(17.2,18.44,'LÁ DE CIMA DEU PRA VER:'),(18.44,19.68,'TRINTA PESSOAS...',1),(19.68,20.4,'PROTEGENDO UM'),(20.4,21.1,'CHINELO.',1),(21.25,22.36,'PORQUE A CARTEIRA...'),(22.48,23.7,'TAVA NO MEU BOLSO.'),(23.8,24.86,'ENTREI NO MAR.'),(24.86,25.72,'MOLHEI O PÉ.'),(25.72,26.36,'VOLTEI.'),(26.5,27.74,'AÍ O VELHO PEDIU'),(27.74,28.0,'PRA EU',1),(28.0,28.7,'OLHAR AS COISAS'),(28.7,29.08,'DELE.',1),(29.17,29.74,'E ALUGOU UM'),(29.74,31.9,'HELICÓPTERO.',1)]
for q in U: L.append((round(g(q[0]),3),round(g(q[1]-.001),3),q[2],q[3] if len(q)>3 else 0))
env=[float(np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2))) for f in range(int(round(DUR*30)))]; m=max(env); env=[round(min(1,e/m*1.2),3) for e in env]
json.dump(dict(dur=DUR,cenas=C,leg=L,env=env),open(f'{H}/tempo.json','w'),ensure_ascii=False)
# ---------- efeitos ----------
rng=np.random.default_rng(3); t=np.arange(n)/SR; fx=np.zeros(n); st=dict(C); end={C[i][0]:(C[i+1][1] if i+1<len(C) else DUR) for i in range(len(C))}
def lp(s,fc): return np.fft.irfft(np.fft.rfft(s)/(1+(np.fft.rfftfreq(len(s),1/SR)/fc)**4),len(s))
def add(s,at,k): 
    i=int(at*SR); s=s[:max(0,n-i)]; fx[i:i+len(s)]+=k*s
q=lambda d: np.arange(int(d*SR))/SR
def whoosh(at,k=.13,d=.26): x=q(d); w=rng.normal(size=len(x)); w-=lp(w,900); add(w/abs(w).max()*np.sin(np.pi*x/d)**2,at-d*.6,k)
def pop(at,f=420,k=.2): x=q(.12); add(np.sin(2*np.pi*(f*x+f*4*x*x))*np.exp(-x*32),at,k)
def boom(at,k=.55): x=q(.5); add(np.sin(2*np.pi*(48*x+2.6*(1-np.exp(-x*28))))*np.exp(-x*9),at,k); w=lp(rng.normal(size=len(x)),700); add(w/abs(w).max()*np.exp(-x*22),at,k*.4)
def ding(at,f=1320,k=.09): x=q(.7); add((np.sin(2*np.pi*f*x)+.5*np.sin(2*np.pi*f*2.01*x))*np.exp(-x*8),at,k)
heli=lp(rng.normal(size=n),420)*(.25+.75*np.maximum(0,np.sin(2*np.pi*11.5*t))**3); heli/=abs(heli).max(); e=np.zeros(n)+0.
for k,l in (('A',.34),('B',.04),('heli',.34),('cima',.16),('mira',.10),('sombra',.22),('veio',.36),('fim',.32)): e[int(st[k]*SR):int(end[k]*SR)]=l
e=np.convolve(np.pad(e,2400,'edge'),np.ones(4801)/4801,'valid')[:n]; fx+=heli*e
sea=lp(rng.normal(size=n),1300); fx+=sea/abs(sea).max()*(.02+.05*((t>st['mar'])&(t<end['voltei'])))
for k in ('B','pedi','coisas','cart','vigiar','cara1','cima','mar','voltei','pediu','veio'): whoosh(st[k])
boom(1.6,.4); pop(2.56,300,.2); boom(st['contr']+.3,.6); ding(st['desc'],330,.05)
x=q(1.6); add(np.sin(2*np.pi*(70*x+6*x*x))*np.sin(np.pi*x/1.6)**2,st['sabe'],.22); ding(st['sabe']+.9,1760,.07)
pop(st['amigos']+1.0,260,.22); pop(st['cara1']+.35,420); pop(st['cara2']+.12,500); pop(st['cara3']+.1,580)
for i in range(3,16): pop(st['cara3']+.1+.45+.62*(1-.84**(i-2)),560+45*i,.13)
for j in range(8): pop(st['cima']+.7+j*.09,900,.06)
whoosh(st['mira']+.15,.25,.4); ding(st['mira']+.35,1100,.08); ding(st['mira']+.72,1568,.10); ding(st['mira']+.80,2093,.10)
pop(st['bolso']+.62,240,.25)
for j in range(8): x=q(.06); add(lp(rng.normal(size=len(x)),1200)*np.exp(-x*50),st['mar']+.1+j*.24*(1 if j<4 else 9),.25)
x=q(.55); w=rng.normal(size=len(x)); w-=lp(w,600); add(lp(w,5000)*np.exp(-x*8),st['pe']+.38,.09); pop(st['pe']+.38,180,.2)
pop(st['pediu']+.78,340,.2); pop(st['dele'],420,.2); ding(st['dele']+.15,1568,.07); boom(st['sombra']+.05,.5)
# ---------- musica: baixo + marimba, some nas pausas dramaticas ----------
mu=np.zeros(n); bt=60/126; pr=[(48,(60,64,67)),(45,(60,64,69)),(41,(60,65,69)),(43,(59,62,67))]; hz=lambda m:440*2**((m-69)/12)
def note(m,at,d,k): 
    x=q(d); i=int(at*SR); s=(np.sin(2*np.pi*hz(m)*x)+.25*np.sin(2*np.pi*hz(m)*4*x)*np.exp(-x*30))*np.exp(-x*9)*np.minimum(1,x*400); s=s[:max(0,n-i)]; mu[i:i+len(s)]+=k*s
k=0
while k*bt/2<DUR:
    at=k*bt/2; b0,ch=pr[(k//8)%4]
    if k%4==0: note(b0,at,.5,1)
    if k%4==2: note(b0+7,at,.4,.7)
    if k%8 in (1,2,4,5,7): note(ch[(k*2+k//8)%3]+12,at,.35,.55)
    k+=1
me=np.full(n,.055)
for x0,x1 in ((st['sabe'],end['cart']),(st['amigos']+1.0,end['amigos']),(st['porque']-.3,end['bolso']),(st['dele']+.7,st['fim'])): me[int(x0*SR):int(x1*SR)]=0
me=np.convolve(np.pad(me,1200,'edge'),np.ones(2401)/2401,'valid')[:n]
du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.2+(fx+mu*me)*(1-.4*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.9
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',len(env)); print(','.join(str(int((c[1]+(d-c[1])*z)*30)) for c,d in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.7,)))
