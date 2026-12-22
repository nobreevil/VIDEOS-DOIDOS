"""Audio do EP15: narrador, mae e vizinho; efeitos e musica; gera tempo.json"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
# pausas inseridas na narracao (instante na gravacao, segundos)
P=[(5.12,2.1),(6.85,.05),(16.95,.95),(18.75,.25),(20.0,3.15),(25.0,.25),(27.1,5.35)]
g=lambda u: max(0,u-.03)+sum(p for c,p in P if c<=u)
def ff(f):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
N,VE,MA=ff('narrador.mp3'),ff('velho.mp3'),ff('mae.mp3'); T9=g(28.46); L1=T9+.5; FIM=L1+1.2; DUR=round(FIM+1.45,2); n=int(DUR*SR)
tr={k:np.zeros(n) for k in 'nvm'}
def put(k,s,at,gan=1):
    s=s.copy(); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:max(0,n-i)]; tr[k][i:i+len(s)]+=s*gan
cs=[.03]+[c for c,_ in P]+[len(N)/SR]
for a,b in zip(cs,cs[1:]): put('n',N[int(a*SR):int(b*SR)],g(a))
M1=g(5.1)+.12; put('m',MA[int(.2*SR):int(2.12*SR)],M1,1.1)
V1=g(19.99)+.95; put('v',VE,V1,1.05)
M2=g(27.09)+1.5; put('m',MA[int(4.3*SR):int(6.6*SR)],M2); M3=M2+2.4; put('m',MA[int(6.62*SR):int(7.95*SR)],M3); put('m',MA[int(9.05*SR):],L1,1.1)
R=lambda u: round(g(u),3)
C=[('gancho',0),('pediu',R(2.8)),('mae1',round(M1-.14,3)),('horas',R(5.36)),('msg',R(10.45)),('secador',R(13.72)),('cobertor',R(14.84)),('conversar',R(15.8)),('frio',R(17.35)),('vizinho',R(18.95)),('fugiu',R(20.2)),('sala',R(21.62)),('rua',R(22.7)),('cao',R(23.75)),('parou',R(25.05)),('freia',R(27.09)),('mae2',round(M2-.05,3)),('assado',round(M3-.05,3)),('salvo',R(27.3)),('louca',round(L1-.2,3)),('fim',round(FIM,3))]
U=[(.03,1.25,'EU TENHO TRÊS MINUTOS',1),(1.25,2.8,'PRA DESCONGELAR ESSE FRANGO.'),(2.93,3.88,'MINHA MÃE SÓ ME PEDIU'),(3.88,5.0,'UMA COISA.',1),(5.68,6.8,'TÁ BOM!',1),(7.3,8.9,'ISSO FOI ÀS OITO DA MANHÃ.'),(9.05,9.42,'SÃO'),(9.42,10.4,'SEIS DA TARDE.',1),(10.7,11.58,'AÍ ELA MANDOU:'),(11.58,12.5,'TÔ CHEGANDO.'),(12.52,13.0,'COM PONTO'),(13.0,13.7,'FINAL.',1),(13.9,14.84,'TENTEI O SECADOR.'),(14.86,15.8,'TENTEI COBERTOR.'),(15.83,16.94,'TENTEI CONVERSAR.'),(17.45,17.83,'ELE FOI'),(17.83,18.74,'FRIO COMIGO.',2),(19.0,19.99,'CHAMEI O VIZINHO.'),(20.22,20.4,'E O TIJOLO'),(20.4,21.6,'FUGIU!',1),(21.75,22.7,'PASSOU PELA SALA!'),(22.71,23.75,'PASSOU PELA RUA!'),(23.76,24.95,'PASSOU PELO CACHORRO!'),(25.2,26.14,'E PAROU...'),(26.14,27.09,'NO PÉ DELA.',1),(27.4,27.99,'EU TAVA'),(27.99,28.6,'SALVO.',1)]
U[18]=(20.22,20.83,'E O TIJOLO'); U[19]=(20.83,21.6,'FUGIU!',1)
L=[(R(q[0]),R(q[1]),q[2],q[3] if len(q)>3 else 0,'n') for q in U]+[(M1,M1+1.95,'TIRA O FRANGO DO CONGELADOR!',0,'m'),(V1,V1+1.45,'ISSO AÍ...',0,'v'),(V1+1.45,V1+2.55,'É UM TIJOLO.',1,'v'),(M2,M2+2.3,'EU SABIA QUE VOCÊ IA ESQUECER.',0,'m'),(M3,M3+1.4,'COMPREI ASSADO.',1,'m'),(L1,FIM,'E A LOUÇA?',1,'m')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]
for k,v in list(tr.items()):   # brilho da voz (0 = 'O' fechado, 1 = 'E/I' aberto pros lados)
    b=[]
    for f in range(nf):
        q=v[int(f/30*SR):int(f/30*SR)+2048]; p=np.abs(np.fft.rfft(q*np.hanning(len(q))))**2; fr=np.fft.rfftfreq(len(q),1/SR); lo=p[(fr>200)&(fr<900)].sum(); hi=p[(fr>1500)&(fr<4000)].sum(); b.append(np.log10((hi+1e-7)/(lo+1e-7)))
    b=np.array(b); on=np.array(env[k])>.12; lo,hi=np.percentile(b[on],[10,90]); b=np.clip((b-lo)/(hi-lo),0,1); b=np.convolve(np.where(on,b,.5),np.ones(3)/3,'same'); env['b'+k]=[round(float(x),2) for x in b]
st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
M=dict(M1=M1,V1=V1,M2=M2,M3=M3,L1=L1,uma=R(3.93),bom=R(5.7),seis=R(9.45),che=R(11.6),ponto=R(12.6),final=R(13.05),conv=R(16.75),frio=R(17.85),fug=R(20.85),parou=R(25.49),pe=R(26.3),salvo=R(28.0),toc=V1-.62)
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
for k in ('pediu','mae1','horas','secador','cobertor','conversar','vizinho','sala','rua','cao','assado'): whoosh(st[k],.14)
boom(.02,.45); sino(.02,880,.1)
boom(M['uma'],.25); plim(M1-.1,.05)
for i in range(14): click(st['horas']+.1+i*.1,.12)     # botoes do controle
t=M['bom']+1.0
while t<M['seis']-.1: click(t,.2); pop(t,700,.05); t+=.085       # relogio disparado
boom(M['seis'],.45); 
for d in (0,.16): x=q(.13); add(np.sign(np.sin(2*np.pi*150*x))*np.exp(-x*3),st['msg']+.12+d,.07)
plim(M['che'],.13); x=q(M['final']-M['ponto']+.05); add(np.sin(2*np.pi*(90*x+160*x*x))*x/x[-1],M['ponto'],.12); boom(M['final'],.75)
ar(st['secador']+.1,en['secador']-st['secador']-.12,.13); x=q(en['secador']-st['secador']-.12); add(np.sign(np.sin(2*np.pi*118*x))*.5,st['secador']+.1,.02)
for d in (.3,.55,.8): pop(st['cobertor']+d-.02,190,.12)
for i in range(6): x=q(.07); add(np.sin(2*np.pi*(4200*x+900*np.sin(2*np.pi*22*x)/22))*np.sin(np.pi*x/.07),M['conv']+.3+(i%3)*.11+(i//3)*.55,.045)
sino(M['frio'],2400,.07,1.4); sino(M['frio']+.07,3100,.05,1.2)
for d in (0,.2): bate(M['toc']+d,.55); sino(M['toc']+d,1150,.06,.2)
for i,d in enumerate((.12,.42,.72,1.02)): pop(st['fugiu']+d,360+70*i,.16); x=q(.1); add(np.sin(2*np.pi*(1500*x+5000*x*x))*np.exp(-x*20),st['fugiu']+d,.05)
ar(st['sala'],en['cao']-st['sala']-.25,.07,1600); boom(st['sala']+.42,.25)
t=st['rua']
while t<en['rua']+.7: bate(t,.16); t+=.105
for d in (.88,1.06): x=q(.13); add(np.sign(np.sin(2*np.pi*(330*x-500*x*x)))*np.exp(-x*18)*.6+np.sin(2*np.pi*(520*x-900*x*x))*np.exp(-x*16),st['cao']+d,.13)   # au au
ar(st['parou'],M['parou']-st['parou']+.45,.05,1200); bate(M['parou']+.5,.3); boom(M['pe'],.4)
for d in (0,.2,.4): sino(M['pe']+.1+d,1046,.12,.25)
for i,d in enumerate((.1,.3,.5)): x=q(.2); add(np.sin(2*np.pi*(1700*x-2600*x*x+30*np.sin(2*np.pi*40*x)))*np.exp(-x*9),st['freia']+d,.05); bate(st['freia']+d+.12,.2)
for i in range(6): sino(M3-.05+i*.06,[523,659,784,1046,1318,1568][i],.07,1.6)
boom(L1+.15,.4); boom(FIM+.02,.65); sino(FIM+.02,880,.12)
for d,f in ((.55,1900),(.6,2500),(.68,3100),(.78,2700)): sino(FIM+d,f,.07,.25)
for a,b in ((0,en['gancho']),(st['secador'],st['parou']),(FIM,DUR)):      # tique-taque do cronometro
    t=a
    while t<b: click(t,.10 if int((t-a)*2)%2 else .16); t+=.5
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
trecho(0,M1-.1,126,am,'piz'); trecho(st['horas'],M['seis']-.05,112,do,'piz'); trecho(st['msg'],M['ponto'],126,am,'piz'); trecho(st['secador'],M['conv']+.05,132,am,'piz'); trecho(st['vizinho'],M['toc']-.05,126,am,'piz'); trecho(st['fugiu'],M['parou'],176,am,'corre'); trecho(M3-.05,L1-.25,96,do,'org'); trecho(FIM+.05,DUR,126,am,'piz')
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.2+(fx+mu*.055)*(1-.4*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.9
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
