"""Audio do EP17: narrador e capeta; efeitos e musica; gera tempo.json"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; VEL=1.07
# trechos da narracao (inicio, fim na gravacao) e o silencio colocado depois de cada um
S=[(.03,2.5,.1),(2.72,3.85,.3),(4.13,6.25,.12),(6.42,7.8,2.25),(8.48,9.35,1.05),(10.05,11.1,1.6),(11.57,14.0,.1),(14.2,15.15,3.4),(15.77,18.7,.1),(19.03,19.9,.1),(20.08,21.8,.2),(22.0,22.85,.3),(23.15,24.05,3.15),(24.62,25.2,.15),(25.45,26.4,.55),(26.9,28.15,.18),(28.4,29.35,.15),(29.5,30.3,.8),(30.75,32.4,.12),(32.72,33.45,.12),(33.72,34.65,.55),(35.0,36.2,0)]
AT=[.0]
for a,b,p in S: AT.append(AT[-1]+(b-a)/VEL+p)
def g(u):
    r=0
    for (a,b,p),t in zip(S,AT):
        if u>=a-.001: r=t+min(u-a,b-a)/VEL
    return r
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
N,VO=ff('narrador.mp3',VEL),ff('capeta.mp3',1,.93); FIM=AT[-1]; DUR=round(FIM+1.9,2); n=int(DUR*SR)
tr={k:np.zeros(n) for k in 'nv'}
def put(k,s,at,gan=1):
    s=s.copy(); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:max(0,n-i)]; tr[k][i:i+len(s)]+=s*gan
for (a,b,_),t in zip(S,AT): put('n',N[int(a/VEL*SR):int(b/VEL*SR)],t)
fim=lambda i: AT[i]+(S[i][1]-S[i][0])/VEL
def vo(a,b,at,gan=1): put('v',VO[int(a*SR):int(b*SR)],at,gan); return round(at,3)
V1=vo(.03,1.8,fim(3)+.3,1.1); V2=vo(3.2,3.72,fim(4)+.25,1.15); V3=vo(4.98,8.15,fim(7)+.1); V4=vo(9.1,10.8,fim(12)+1.35,1.1); V5=vo(12.15,13.6,fim(21)+.4,1.15)
R=lambda u: round(g(u),3); F=lambda i,d=0: round(fim(i)+d,3)
C=[('gancho',0),('xbacon',R(1.6)-.03),('devolve',F(0,.05)),('fome',F(1,.12)),('semreal',R(5.2)),('bueiro',F(2,.04)),('quanto',V1-.12),('xb',R(8.48)-.1),('so',V2-.08),('fritas',R(10.05)-.12),('contrato',F(5,.08)),('saialma',F(5,.95)),('tres',R(11.57)-.08),('porta',R(12.62)),('chorando',R(14.2)-.06),('moco',V3-.04),('defeito',V3+1.12),('chegou',R(15.77)-.08),('wifi',R(17.3)),('quente',F(8,.05)),('ar',F(9,.04)),('einf',R(22.0)-.1),('congelou',R(23.15)-.03),('patina',F(12,.28)),('pega',V4-.06),('naoda',R(24.62)-.12),('comi',R(25.45)-.06),('demit',R(26.9)-.25),('vaga',R(28.4)-.08),('mim',R(29.5)-.04),('narua',R(30.75)-.2),('fomed',R(32.72)-.06),('reald',R(33.72)-.06),('quantod',R(35.0)-.32),('fim',V5-.25)]
C=[(a,round(b,3)) for a,b in C]
U=[(.08,1.6,'VENDI MINHA ALMA PRO CAPETA'),(1.6,2.44,'POR UM X-BACON!',1),(2.75,3.95,'E ELE QUER DEVOLVER!',1),(4.2,5.2,'EU TAVA COM FOME'),(5.2,6.35,'E SEM UM REAL.'),(6.45,7.9,'AÍ ELE BROTOU DO BUEIRO!'),(8.48,9.45,'UM X-BACON.',1),(10.1,11.2,'COM FRITAS.',1),(11.6,12.62,'TRÊS DA MANHÃ...'),(12.62,14.1,'ELE BATE NA MINHA PORTA'),(14.2,15.2,'CHORANDO!',1),(15.8,17.3,'MINHA ALMA CHEGOU NO INFERNO'),(17.3,18.8,'E JÁ PEDIU A SENHA DO WI-FI!'),(19.05,20.0,'ACHOU QUENTE.'),(20.1,20.86,'LIGOU O AR NO'),(20.86,21.95,'DEZESSEIS!',2),(22.05,23.1,'E O INFERNO...'),(23.18,24.1,'CONGELOU!',2),(24.7,25.35,'NÃO DÁ.',1),(25.5,26.5,'JÁ COMI O LANCHE.'),(26.95,28.3,'AÍ ELE PERDEU O EMPREGO.'),(28.45,29.5,'E DERAM A VAGA...'),(29.55,30.4,'PRA MIM!',1),(30.8,32.6,'ONTEM, ACHEI ELE NA RUA.'),(32.75,33.6,'COM FOME.'),(33.75,34.8,'E SEM UM REAL.'),(35.04,36.25,'QUANTO CÊ QUER NA ALMA?',1)]
L=[]
for i,q in enumerate(U):
    b=R(q[1]); a=R(q[0]); pr=R(U[i+1][0]) if i+1<len(U) else DUR; L.append((a,min(b+.12,pr),q[2],q[3] if len(q)>3 else 0,'n'))
L+=[(V1,V1+1.8,'QUANTO CÊ QUER NA ALMA?',0,'v'),(V2,V2+.7,'SÓ?!',1,'v'),(V3,V3+1.1,'MOÇO!',1,'v'),(V3+1.12,V3+3.3,'SUA ALMA VEIO COM DEFEITO!',0,'v'),(V4,V4+1.75,'PEGA ELA DE VOLTA!',1,'v'),(V5,DUR-.02,'UM X-BACON...',1,'v')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]
for k,v in list(tr.items()):   # brilho da voz (0 = 'O' fechado, 1 = 'E/I' aberto pros lados)
    b=[]
    for f in range(nf):
        q=v[int(f/30*SR):int(f/30*SR)+2048]; p=np.abs(np.fft.rfft(q*np.hanning(len(q))))**2; fr=np.fft.rfftfreq(len(q),1/SR); lo=p[(fr>200)&(fr<900)].sum(); hi=p[(fr>1500)&(fr<4000)].sum(); b.append(np.log10((hi+1e-7)/(lo+1e-7)))
    b=np.array(b); on=np.array(env[k])>.12; lo,hi=np.percentile(b[on],[10,90]); b=np.clip((b-lo)/(hi-lo),0,1); b=np.convolve(np.where(on,b,.5),np.ones(3)/3,'same'); env['b'+k]=[round(float(x),2) for x in b]
st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
M=dict(V1=V1,V2=V2,V3=V3,V4=V4,V5=V5,bac=R(1.78),dev=R(3.2),bue=R(6.88),bate=R(13.0),wi=R(18.0),dez=R(20.88),cong=R(23.4),mim=R(29.88))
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
    if k not in ('gancho','so','einf','vaga','moco'): whoosh(st[k],.12)
def choro(at,d,k=.05): x=q(d); add(np.sin(2*np.pi*np.cumsum(620+90*np.sin(2*np.pi*5.5*x)-140*((x*1.6)%1))/SR)*np.minimum(1,np.minimum(x*8,(d-x)*8)),at,k)
def ronco(at,d=.7,k=.3): x=q(d); add(np.sin(2*np.pi*(62*x+3*np.sin(2*np.pi*7*x)))*(1+np.sin(2*np.pi*19*x))*np.sin(np.pi*x/d),at,k)
def fogo(at,d,k=.12): x=q(d); w=lp(rng.normal(size=len(x)),700); add(w/abs(w).max()*np.minimum(1,np.minimum(x*15,(d-x)*8)),at,k)
def moeda(at): sino(at,1976,.09,.3); sino(at+.08,2637,.09,.6)
boom(.0,.5); sobe(0,1.3,300,900,.05); splat(M['bac'],.35); boom(M['bac'],.6); crash(M['bac'],.12)
for i in range(4): bate(st['devolve']+.05+i*.13,.3)
boing(M['dev'],.12)
ronco(st['fome']+.15,.75,.35); pop(st['semreal']+.1,500,.2)
for i in range(9): pop(st['semreal']+.25+i*.06,900+90*(i%2),.03)
tiro(M['bue'],.9); fogo(M['bue'],1.0,.3); sobe(M['bue'],.4,120,700,.08); sino(M['bue']+.95,900,.1,.5)
fogo(st['quanto'],en['quanto']-st['quanto'],.12); boom(st['quanto'],.45); sobe(st['quanto'],1.6,60,85,.1)
plim(st['xb']+.12,.1); boom(st['so'],.4); boing(st['so']+.3,.1,120); plim(st['fritas']+.35,.1)
ar(st['contrato']+.12,.5,.12,1200); splat(st['contrato']+.12,.2); bate(st['contrato']+.7,.5)
nhac(st['saialma']+.1,.3); sobe(st['saialma']+.18,.45,400,1700,.09); moeda(st['saialma']+.4)
sino(st['tres'],392,.12,1.6)
for t in (.0,.17,.34,.62,.79,.96): bate(M['bate']-.25+t,.6)
ar(st['chorando'],.35,.08,600); choro(st['chorando']+.1,en['moco']-st['chorando']-.1,.035); choro(st['defeito'],en['defeito']-st['defeito'],.02); splat(st['defeito']+.05,.25)
fogo(st['chegou'],en['ar']-st['chegou'],.09); boing(st['chegou']+.2,.1); moeda(M['wi']); 
for i in range(5): ar(st['quente']+i*.17,.14,.06,900)
for i in range(5): click(st['ar']+.12+i*.13,.2); sino(st['ar']+.12+i*.13,1300-90*i,.06,.12)
sino(M['dez'],1046,.14,.5); ar(M['dez']+.1,.9,.16,3500); sobe(st['einf'],en['einf']-st['einf'],55,45,.14); fogo(st['einf'],en['einf']-st['einf'],.1)
crash(st['congelou'],.4,1.4); boom(st['congelou'],.8); [sino(st['congelou']+i*.05,1800+260*i,.07,.8) for i in range(7)]; ar(st['congelou'],2.0,.12,3000)
sobe(st['patina']+.05,.5,1200,500,.05); boom(st['patina']+.45,.5); boing(st['patina']+.45,.1)
for i in range(10): click(st['pega']+i*.09,.1)
pop(st['naoda']+.1,350,.2); ronco(st['comi']+.4,.4,.2); bate(st['demit']+.35,.7); boom(st['demit']+.35,.6); ar(st['demit'],1.1,.05,3000)
sobe(st['vaga'],en['vaga']-st['vaga'],80,240,.12); tiro(st['mim']+.04,.9); fogo(st['mim'],1.5,.22); [sino(st['mim']+.05+i*.08,[523,659,784,1046,1318][i],.1,.8) for i in range(5)]
ar(st['narua'],en['reald']-st['narua'],.05,3500); ronco(st['fomed']+.15,.6,.35)
for i in range(9): pop(st['reald']+.25+i*.06,900+90*(i%2),.03)
tiro(st['quantod']+.1,.7); fogo(st['quantod'],en['quantod']-st['quantod'],.15); sobe(st['quantod'],1.4,60,85,.1); plim(st['fim']+.2,.1); sobe(DUR-.7,.68,300,1200,.06); boom(DUR-.1,.5)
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
for a,b,bp,pr,tp in ((0,st['quanto'],156,am,'corre'),(st['chegou'],st['einf'],168,do,'corre'),(st['congelou'],st['pega'],168,do,'corre'),(st['demit'],st['narua'],160,am,'corre'),(st['quantod'],DUR,156,am,'corre')): trecho(a,b,bp,pr,tp); bateria(a,b,bp)
trecho(st['quanto'],st['tres'],112,am,'piz'); trecho(st['tres'],st['porta'],76,am,'org'); trecho(st['pega'],st['demit'],120,do,'piz'); trecho(st['narua'],st['quantod']-.1,72,am,'org')
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.2+(fx+mu*.055)*(1-.4*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.9
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
