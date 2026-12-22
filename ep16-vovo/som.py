"""Audio do EP16: narrador e vovo; efeitos e musica; gera tempo.json"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; VEL=1.07
# trechos da narracao (inicio, fim na gravacao) e o silencio colocado depois de cada um
S=[(.03,2.06,.1),(2.37,4.15,.08),(4.54,5.03,.3),(5.35,6.24,.06),(6.41,7.0,.3),(7.07,8.27,1.55),(8.58,10.4,.25),(10.86,11.47,1.95),(11.9,13.4,1.0),(13.57,15.85,.4),(16.02,20.3,.05),(20.43,22.78,.75),(23.1,23.6,.12),(23.86,24.62,1.6),(24.9,26.34,.1),(26.59,28.87,.1),(29.13,31.63,1.75),(32.11,32.57,.1)]
AT=[.0]
for a,b,p in S: AT.append(AT[-1]+(b-a)/VEL+p)
def g(u):
    r=0
    for (a,b,p),t in zip(S,AT):
        if u>=a-.001: r=t+min(u-a,b-a)/VEL
    return r
def ff(f,v=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}','-af',f'atempo={v}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
N,VO=ff('narrador.mp3',VEL),ff('vovo.mp3'); FIM=AT[-1]; DUR=round(FIM+1.75,2); n=int(DUR*SR)
tr={k:np.zeros(n) for k in 'nm'}
def put(k,s,at,gan=1):
    s=s.copy(); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:max(0,n-i)]; tr[k][i:i+len(s)]+=s*gan
for (a,b,_),t in zip(S,AT): put('n',N[int(a/VEL*SR):int(b/VEL*SR)],t)
fim=lambda i: AT[i]+(S[i][1]-S[i][0])/VEL
def vo(a,b,at,gan=1): put('m',VO[int(a*SR):int(b*SR)],at,gan); return round(at,3)
V1=vo(.26,1.7,fim(5)+.06); V2=vo(4.05,4.78,fim(7)+.75,1.15); V3=vo(5.78,6.5,fim(8)+.12,1.2); V4=vo(7.45,8.8,fim(16)+.3,1.1); V5=vo(9.88,11.7,fim(17)+.08)
R=lambda u: round(g(u),3); F=lambda i,d=0: round(fim(i)+d,3)
C=[('gancho',0),('prato',F(0,.06)),('comi1',R(4.54)-.02),('mais1',R(5.35)-.04),('comi2',R(6.41)),('mais2',R(7.07)-.04),('pouq',F(5,.02)),('proib',R(8.58)-.05),('cheio',R(10.86)-.12),('ofensa',F(7,.12)),('canhao',R(11.9)-.05),('fogo',F(8,.05)),('lasanha',R(13.57)-.03),('pudim',R(14.45)),('boi',R(15.09)),('botao',R(16.02)-.02),('porta',R(18.14)),('casinha',R(19.58)),('rola',R(20.43)),('strike',R(21.4)),('ai',R(23.1)-.03),('arroto',F(13,-.02)),('sobe',R(24.9)-.02),('espaco',R(25.7)),('jornal',R(26.59)-.04),('satelite',R(27.7)),('paz',R(29.13)-.04),('marmita',F(16,.1)),('ahnao',R(32.11)-.05),('fim',F(17,.02))]
C=[(a,round(b,3)) for a,b in C]
U=[(.08,1.24,'MINHA VÓ ME TRANSFORMOU'),(1.12,2.2,'NUM PLANETA!',1),(2.4,3.18,'TUDO COMEÇOU COM'),(3.18,4.4,'UM PRATO DE FEIJÃO.'),(4.54,5.3,'EU COMI.',1),(5.35,6.4,'ELA BOTOU MAIS.'),(6.41,7.05,'EU COMI.',1),(7.07,8.4,'ELA BOTOU MAIS!',1),(8.6,9.82,'AÍ EU FALEI A PALAVRA'),(9.82,10.8,'PROIBIDA...',1),(10.86,11.8,'TÔ CHEIO.',2),(11.9,12.72,'ELA FOI BUSCAR A'),(12.72,13.5,'ARTILHARIA!',1),(13.6,14.44,'VEIO LASANHA!'),(14.44,15.08,'VEIO PUDIM!'),(15.08,15.5,'VEIO UM'),(15.5,16.0,'BOI!',1),(16.1,17.05,'O BOTÃO DA CALÇA'),(17.05,18.1,'SAIU VOANDO!',1),(18.14,19.56,'EU NÃO PASSAVA NA PORTA.'),(19.58,19.86,'NEM NA'),(19.86,20.4,'CASA!',1),(20.43,21.4,'SAÍ ROLANDO!',1),(21.4,22.36,'FIZ STRIKE NO'),(22.36,23.0,'BAIRRO!',1),(23.1,23.8,'AÍ...'),(23.86,24.8,'EU ARROTEI.'),(24.9,25.7,'E FUI PARAR NO'),(25.7,26.5,'ESPAÇO!',2),(26.6,27.68,'VIREI NOTÍCIA.'),(27.7,29.0,'TENHO ATÉ SATÉLITE.'),(29.13,30.4,'PELO MENOS AQUI...'),(30.5,32.0,'NINGUÉM ME MANDA COMER.'),(32.11,32.6,'AH, NÃO.',1)]
L=[]
for i,q in enumerate(U):
    b=R(q[1]); a=R(q[0]); pr=R(U[i+1][0]) if i+1<len(U) else DUR; L.append((a,min(b+.12,pr),q[2],q[3] if len(q)>3 else 0,'n'))
L+=[(V1,V1+1.45,'COME MAIS UM POUQUINHO!',0,'m'),(V2,V2+.95,'CHEIO...?',1,'m'),(V3,V3+.75,'FOGO!',1,'m'),(V4,V4+1.3,'TROUXE MARMITA!',1,'m'),(V5,DUR-.02,'TÁ TÃO MAGRINHO...',0,'m')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]
for k,v in list(tr.items()):   # brilho da voz (0 = 'O' fechado, 1 = 'E/I' aberto pros lados)
    b=[]
    for f in range(nf):
        q=v[int(f/30*SR):int(f/30*SR)+2048]; p=np.abs(np.fft.rfft(q*np.hanning(len(q))))**2; fr=np.fft.rfftfreq(len(q),1/SR); lo=p[(fr>200)&(fr<900)].sum(); hi=p[(fr>1500)&(fr<4000)].sum(); b.append(np.log10((hi+1e-7)/(lo+1e-7)))
    b=np.array(b); on=np.array(env[k])>.12; lo,hi=np.percentile(b[on],[10,90]); b=np.clip((b-lo)/(hi-lo),0,1); b=np.convolve(np.where(on,b,.5),np.ones(3)/3,'same'); env['b'+k]=[round(float(x),2) for x in b]
st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
M=dict(V1=V1,V2=V2,V3=V3,V4=V4,V5=V5,um=R(3.2),proi=R(9.84),ch=R(11.12),art=R(12.74),boi=R(15.56),voa=R(17.36),porta=R(19.2),casa=R(19.92),bai=R(22.4),arr=R(24.08),esp=R(25.75))
json.dump(dict(dur=DUR,cenas=C,leg=sorted(L),env=env,m=M),open(f'{H}/tempo.json','w'),ensure_ascii=False)
rng=np.random.default_rng(3); fx=np.zeros(n); q=lambda d: np.arange(int(d*SR))/SR
lp=lambda s,fc: np.fft.irfft(np.fft.rfft(s)/(1+(np.fft.rfftfreq(len(s),1/SR)/fc)**4),len(s))
def add(s,at,k):
    i=int(max(0,at)*SR); s=s[:max(0,n-i)]; fx[i:i+len(s)]+=k*s
def whoosh(at,k=.12,d=.26): x=q(d); w=rng.normal(size=len(x)); w-=lp(w,900); add(w/abs(w).max()*np.sin(np.pi*x/d)**2,at-d*.6,k)
def pop(at,f=420,k=.2): x=q(.12); add(np.sin(2*np.pi*(f*x+f*4*x*x))*np.exp(-x*32),at,k)
def boom(at,k=.5): x=q(.5); add(np.sin(2*np.pi*(48*x+2.6*(1-np.exp(-x*28))))*np.exp(-x*9),at,k); w=lp(rng.normal(size=len(x)),700); add(w/abs(w).max()*np.exp(-x*22),at,k*.4)
def sino(at,f,k=.2,d=1.1): x=q(d); add((np.sin(2*np.pi*f*x)+.45*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6)+.25*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*12))*np.exp(-x*4.2),at,k)
def dingdong(at,k=.22): sino(at,659,k); sino(at+.32,523,k)
def bate(at,k=.4): x=q(.12); w=lp(rng.normal(size=len(x)),500); add((w/abs(w).max()+np.sin(2*np.pi*110*x))*np.exp(-x*38),at,k)
def click(at,k=.3): x=q(.03); w=rng.normal(size=len(x)); add(w/abs(w).max()*np.exp(-x*250),at,k); add(np.sin(2*np.pi*1800*x)*np.exp(-x*160),at,k*.5)
def plim(at,k=.12): sino(at,1568,k,.8); sino(at+.09,2093,k,.9)
def ar(at,d,k,fc=2500): x=q(d); w=rng.normal(size=len(x)); w=lp(w,fc)-lp(w,400); add(w/abs(w).max()*np.minimum(1,np.minimum(x*12,(d-x)*12)),at,k)
def gulp(at,k=.3): x=q(.2); add(np.sin(2*np.pi*(240*x-620*x*x))*np.sin(np.pi*x/.2)**.6,at,k)
def nhac(at,k=.22):
    for d in (0,.1): click(at+d,k); bate(at+d,k*.6)
def splat(at,k=.35): x=q(.22); w=rng.normal(size=len(x)); w=lp(w,1500); add(w/abs(w).max()*np.exp(-x*22),at,k); bate(at,k)
def boing(at,k=.14,f=180): x=q(.6); add(np.sin(2*np.pi*(f*x+9*np.sin(2*np.pi*11*x)*np.exp(-x*3)))*np.exp(-x*6),at,k)
def crash(at,k=.3,d=1.0): x=q(d); w=rng.normal(size=len(x)); w-=lp(w,2500); add(w/abs(w).max()*np.exp(-x*5),at,k)
def sobe(at,d,f0,f1,k=.1): x=q(d); add(np.sin(2*np.pi*(f0*x+(f1-f0)*x*x/(2*d)))*np.minimum(1,x*20)*np.minimum(1,(d-x)*30),at,k)
def tiro(at,k=.8): boom(at,k); boom(at+.03,k*.6); crash(at,k*.35,.6)
for k in st:
    if k not in ('gancho','cheio','ofensa','ai'): whoosh(st[k],.13)
boom(.0,.5); sobe(0,en['gancho'],180,420,.05); boom(R(1.28),.55); crash(R(1.28),.12)
splat(M['um'],.4); 
for k in ('comi1','comi2'):
    ar(st[k]+.02,en[k]-st[k]-.12,.22,3000); gulp(en[k]-.22,.35)
nhac(st['comi1']+.1)
for i in range(3): splat(st['mais1']+.12+i*.2,.3)
for i in range(8): splat(st['mais2']+.08+i*.13,.22); pop(st['mais2']+.08+i*.13,300+60*i,.1)
sobe(V1,1.35,300,900,.04); nhac(en['pouq']-.16)
boom(st['proib'],.4); ar(st['proib'],en['ofensa']-st['proib'],.035,300); sobe(st['proib'],en['cheio']-st['proib'],70,110,.09)
for i in range(4): bate(st['cheio']+i*.24,.28)
crash(st['ofensa']+.02,.12,1.2); sino(st['ofensa']+.02,1900,.12,1.3); x=q(1.4); add(lp(rng.normal(size=len(x)),90)*np.sin(np.pi*x/1.4)*12,st['ofensa']+.3,.1); boom(M['V2'],.6)
boom(M['art']-.02,.7); crash(M['art'],.15); bate(M['art']+.3,.4); bate(M['art']+.45,.4)
tiro(V3+.3,.95)
for k,z in (('lasanha',.45),('pudim',.36),('boi',.95)):
    b=en[k]-st[k]; tiro(st[k]+.02,.5); sobe(st[k],b*.6,900,350,.07); gulp(en[k]-.2,.4); boing(en[k]-.1,.12,130)
x=q(.55); add(np.sign(np.sin(2*np.pi*(150*x+25*np.sin(2*np.pi*x*1.4))))*np.sin(np.pi*x/.55),M['boi']+.1,.09)      # muuu
sobe(st['botao'],M['voa']-st['botao'],220,900,.07); boom(M['voa'],.5); pop(M['voa'],700,.35); sino(M['voa']+.28,2300,.22,.6); crash(M['voa']+.28,.22,.5)
for d in (.1,.45,.8,1.1): boing(st['porta']+d,.13,150)
boom(M['casa'],.7); crash(M['casa'],.25,.7)
ar(st['rola'],M['bai']-st['rola'],.12,500); t=st['rola']
while t<M['bai']-.05: bate(t,.3); t+=.14
tiro(M['bai'],1.0)
for i in range(7): bate(M['bai']+.03+i*.045,.45); sino(M['bai']+.03+i*.045,700+130*i,.05,.2)
for i in range(5): sino(M['bai']+.35+i*.07,[784,988,1175,1568,1976][i],.08,.7)
x=q(.75); add(np.sin(2*np.pi*(62*x+3*np.sin(2*np.pi*7*x)))*(1+np.sin(2*np.pi*19*x))*np.sin(np.pi*x/.75),st['ai']+.1,.3)      # barriga roncando
x=q(1.5); f=95+38*np.sin(2*np.pi*2.1*x)-22*x; z=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*(.6+.4*np.sin(2*np.pi*31*x)); z=lp(z+.35*rng.normal(size=len(x)),950); add(z*np.minimum(1,x*25)*np.minimum(1,(1.5-x)*6),st['arroto']+.06,.55); boom(st['arroto']+.06,.8)      # arroto
ar(st['sobe']-.3,en['sobe']-st['sobe']+.3,.3,1800); sobe(st['sobe'],en['sobe']-st['sobe'],200,1500,.08); boom(M['esp'],.7); sino(M['esp'],523,.14,2); sino(M['esp']+.08,784,.1,2)
for i in range(5): sino(st['jornal']+.03+i*.1,[880,880,1046,880,1318][i],.1,.2)
for i in range(4): sino(st['satelite']+.1+i*.3,1760,.07,.15)
for d in (.5,.68): x=q(.13); add(np.sign(np.sin(2*np.pi*(330*x-500*x*x)))*np.exp(-x*18)*.6+np.sin(2*np.pi*(520*x-900*x*x))*np.exp(-x*16),st['satelite']+d,.13)
t=en['paz']-1.1
while t<en['paz']: sino(t,1200,.05,.12); t+=.22
ar(en['paz']-.7,.95,.2,1500); tiro(st['marmita']+.1,.8); boom(st['ahnao'],.6); splat(st['ahnao'],.2)
sobe(V5+.3,1.3,200,1300,.07); boom(DUR-.12,.5)
hz=lambda m:440*2**((m-69)/12); mu=np.zeros(n)
def note(m,at,d,k,dec=9): 
    x=q(d); s=(np.sin(2*np.pi*hz(m)*x)+.25*np.sin(2*np.pi*hz(m)*4*x)*np.exp(-x*30))*np.exp(-x*dec)*np.minimum(1,x*400); i=int(at*SR); s=s[:max(0,n-i)]; mu[i:i+len(s)]+=k*s
def org(ms,at,d,k): 
    x=q(d); e=np.minimum(1,x*12)*np.minimum(1,(d-x)*12)
    for m in ms: s=sum(np.sin(2*np.pi*hz(m)*h*x)/h**1.3 for h in (1,2,3,4))*e*(1+.05*np.sin(2*np.pi*5.5*x)); i=int(at*SR); s2=s[:max(0,n-i)]; mu[i:i+len(s2)]+=k*s2
def trecho(a,b,bpm,pr,tipo):
    bt=60/bpm; k=0
    while a+k*bt/2<b-.05:
        at=a+k*bt/2; b0,ch=pr[(k//8)%len(pr)]
        if tipo=='org':
            if k%4==0: org((b0+12,)+ch,at,min(bt*2*.98,b-at),.16)
        else:
            if k%4==0: note(b0,at,.5,1)
            if k%4==2: note(b0+7,at,.4,.7)
            if tipo=='corre' or k%8 in (1,3,4,6): note(ch[(k*2+k//8)%3]+12,at,.22,.5,15)
            if tipo=='corre' and k%2: note(ch[k%3],at,.2,.45,16)
        k+=1
am=[(45,(57,60,64)),(41,(57,60,65)),(43,(59,62,67)),(40,(56,59,64))]; do=[(48,(60,64,67)),(43,(59,62,67)),(45,(60,64,69)),(41,(60,65,69))]
def bateria(a,b,bpm):
    t=a; k=0
    while t<b-.03:
        x=q(.16); i=int(t*SR)
        s=np.sin(2*np.pi*(52*x+3*(1-np.exp(-x*40))))*np.exp(-x*18)*3.2 if k%4 in (0,3) and k%8!=3 else (rng.normal(size=len(x))*np.exp(-x*26)*1.3 if k%4==2 else rng.normal(size=len(x))*np.exp(-x*110)*.7)
        s=s[:max(0,n-i)]; mu[i:i+len(s)]+=s; t+=30/bpm; k+=1
for a,b,bp,pr,tp in ((0,st['pouq'],152,am,'corre'),(M['art'],st['botao'],168,am,'corre'),(st['porta'],M['bai'],176,do,'corre'),(st['sobe'],st['paz'],160,am,'corre'),(st['marmita'],DUR,176,am,'corre')): trecho(a,b,bp,pr,tp); bateria(a,b,bp)
trecho(st['pouq'],en['pouq'],110,do,'piz'); trecho(st['paz'],en['paz']-.8,84,do,'org')
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.2+(fx+mu*.055)*(1-.4*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.9
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
