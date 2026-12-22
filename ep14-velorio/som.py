"""Audio do EP14: 3 vozes, efeitos, musica; gera tempo.json"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
# pausas inseridas na narracao (instante na gravacao, segundos)
P=[(9.78,1.45),(10.87,.12),(11.75,.95),(13.3,.25),(14.85,.40),(17.15,.45),(20.5,.2),(23.7,.35),(25.85,.12),(27.7,.35),(29.2,4.0),(30.65,.75),(32.18,.55),(34.45,2.35)]
g=lambda u: max(0,u-.12)+sum(p for c,p in P if c<=u)
def ff(f,fil=None):
    c=['ffmpeg','-v','error','-i',f'{H}/{f}']+(['-af',fil] if fil else [])+['-ac','1','-ar',str(SR),'-f','f32le','-']
    x=np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
N,VE,EN=ff('narrador.mp3'),ff('velho.mp3'),ff('entregador.mp3'); DUR=round(g(35.2)+.75,2); n=int(DUR*SR)
tr={k:np.zeros(n) for k in 'nve'}
def put(k,s,at,gan=1): 
    s=s.copy(); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:max(0,n-i)]; tr[k][i:i+len(s)]+=s*gan
cs=[.12]+[c for c,_ in P]+[len(N)/SR]
for a,b in zip(cs,cs[1:]): put('n',N[int(a*SR):int(b*SR)],g(a))
G1=g(9.77)+.12; put('v',VE[0:int(1.15*SR)],G1,1.1)
D1=g(29.19)+.2; put('v',VE[int(2.8*SR):int(3.9*SR)],D1); D2=D1+1.35; put('v',VE[int(4.55*SR):],D2)
E1=g(34.44)+.12; put('e',EN,E1)
nao=N[int(34.6*SR):int(35.2*SR)]; tN=g(34.6)
for f in (.80,.88,1.14,1.26,1.38): i=np.arange(0,len(nao)-1,f); put('n',np.interp(i,np.arange(len(nao)),nao),tN+(f*7%1)*.05,.38)
R=lambda u: round(g(u),3)
C=[('velo0',0),('camp',R(1.93)),('sofa',R(3.66)),('chao',R(4.86)),('tv',R(5.95)),('resp',R(7.1)),('viz',R(8.42)),('resp2',R(9.98)),('nao',R(10.9)),('sil',R(11.76)-.42),('janela',R(11.86)),('abajur',R(13.32)),('entrou',R(14.95)),('acendeu',R(16.0)),('jornal',R(17.2)),('velorio',R(20.55)),('bigode',R(22.62)),('chorei',R(23.8)),('cox',R(25.9)),('disc',R(27.75)),('deve',round(D2-.12,3)),('reac',round(D2+1.75,3)),('toca',R(29.25)),('ninguem',R(30.72)),('pizza',R(32.3)),('naoall',round(tN-.08,3))]
U=[(.12,1.08,'EU FUI NO MEU PRÓPRIO'),(1.08,1.93,'VELÓRIO.',1),(1.95,2.88,'TUDO PORQUE TOCOU'),(2.88,3.66,'A CAMPAINHA...'),(3.68,4.86,'E EU NÃO QUIS ATENDER.'),(5.0,5.95,'ME JOGUEI NO CHÃO.'),(6.05,7.1,'DESLIGUEI A TV.'),(7.24,8.4,'PAREI ATÉ DE RESPIRAR.'),(8.55,9.77,'AÍ O VIZINHO GRITOU:'),(10.0,10.86,'E EU RESPONDI:'),(11.0,11.74,'NÃO!',1),(12,13.29,'ELE OLHOU PELA JANELA.'),(13.5,14.18,'EU VIREI UM'),(14.18,14.84,'ABAJUR.',1),(15.03,16.1,'AÍ ELE ENTROU...'),(16.13,16.31,'E ME'),(16.31,17.14,'ACENDEU.',1),(17.34,18.36,'NO DIA SEGUINTE,'),(18.36,19.4,'EU TAVA MORTO.'),(19.44,20.49,'OFICIALMENTE.',1),(20.65,21.74,'FIZERAM O VELÓRIO NA'),(21.74,22.62,'MINHA SALA.',1),(22.69,23.12,'EU FUI DE'),(23.12,23.69,'BIGODE.',1),(23.9,25.84,'CHOREI MAIS QUE TODO MUNDO.'),(25.96,26.5,'COMI'),(26.5,27.69,'ONZE COXINHAS.',1),(27.8,29.19,'O VELHO FEZ UM DISCURSO:'),(29.42,30.64,'AÍ A CAMPAINHA TOCOU.'),(30.8,31.34,'E NINGUÉM',1),(31.34,32.17,'QUIS ATENDER.'),(32.33,33.39,'ERA A PIZZA...'),(33.4,33.98,'QUE EU PEDI'),(33.98,34.44,'ONTEM.',1)]
L=[(R(q[0]),R(q[1]),q[2],q[3] if len(q)>3 else 0,'n') for q in U]+[(G1,G1+1.2,'TEM ALGUÉM AÍ?',1,'v'),(D1,D1+1.1,'ELE...',0,'v'),(D2,D2+1.05,'ME DEVIA CINQUENTA',0,'v'),(D2+1.05,D2+1.9,'REAIS.',1,'v'),(E1+.2,E1+1.25,'Ô DE CASA!',0,'e'),(E1+1.3,tN-.1,'TEM ALGUÉM AÍ?',1,'e'),(tN-.05,DUR+1,'NÃO!',1,'n')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]
for k,v in list(tr.items()):   # brilho da voz (0 = 'O' fechado, 1 = 'E/I' aberto pros lados)
    b=[]
    for f in range(nf):
        q=v[int(f/30*SR):int(f/30*SR)+2048]; p=np.abs(np.fft.rfft(q*np.hanning(len(q))))**2; fr=np.fft.rfftfreq(len(q),1/SR); lo=p[(fr>200)&(fr<900)].sum(); hi=p[(fr>1500)&(fr<4000)].sum(); b.append(np.log10((hi+1e-7)/(lo+1e-7)))
    b=np.array(b); on=np.array(env[k])>.12; lo,hi=np.percentile(b[on],[10,90]); b=np.clip((b-lo)/(hi-lo),0,1); b=np.convolve(np.where(on,b,.5),np.ones(3)/3,'same'); env['b'+k]=[round(float(x),2) for x in b]
st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
M=dict(campainha=R(2.92)-.02,G1=G1,D1=D1,D2=D2,E1=E1,tN=tN,ding2=R(30.64),nao=R(10.99),acende=R(16.36),ofic=R(19.5),abj=R(14.02),bang=G1+1.0)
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
for k in ('sofa','chao','tv','viz','resp2','janela','entrou','velorio','chorei','disc','toca','pizza'): whoosh(st[k])
dingdong(M['campainha']); dingdong(M['ding2'],.26); boom(st['chao']+.52,.55); pop(st['chao']+.05,300,.2)
x=q(.35); add(np.sin(2*np.pi*(2400*x-3000*x*x))*np.exp(-x*9),st['tv']+.55,.06); click(st['tv']+.55)
for d in (.0,.17,.34): bate(G1-.45+d,.35); bate(M['bang']+.12+d,.3)
boom(M['nao'],.35); x=q(.9); add(np.sin(2*np.pi*(1500*x))*np.exp(-x*5),st['sil']+.45,.02)
for i in range(3): x=q(.07); add(np.sin(2*np.pi*(4200*x+900*np.sin(2*np.pi*22*x)/22))*np.sin(np.pi*x/.07),st['sil']+.5+i*.11,.04)  # grilo
pop(M['abj'],520,.25); click(M['acende'],.45); sino(M['acende']+.02,1318,.09); bate(st['entrou']+.12,.2); x=q(.6); w=np.sin(2*np.pi*(95*x+40*x*x)+6*np.sin(2*np.pi*31*x)); add(w*np.sin(np.pi*x/.6),st['entrou'],.05)
whoosh(st['jornal']+.25,.25,.6); boom(st['jornal']+.45,.35); boom(M['ofic'],.6); pop(st['bigode']+.62,380,.25)
for i in range(9): x=q(.16); add(np.sin(2*np.pi*(700*x-900*x*x))*np.sin(np.pi*x/.16)*.6,st['chorei']+.15+i*.21,.045)
for i in range(11): pop(st['cox']+.1+i*(en['cox']-st['cox']-.6)/11,300+(i%3)*60,.14); w=rng.normal(size=int(.05*SR)); add(lp(w,3000)/2*np.exp(-q(.05)*70),st['cox']+.17+i*(en['cox']-st['cox']-.6)/11,.10)
x=q(.25); add(np.sin(2*np.pi*(420*x+500*x*x))*np.sin(np.pi*x/.25),D1+1.05,.05); boom(D2+1.9,.3)
x=q(.35); w=rng.normal(size=len(x)); w-=lp(w,700); add(w/abs(w).max()*np.sin(np.pi*x/.35)**2*(x/.35),M['ding2']+.45,.12)
for d in (.30,.36,.41,.47,.55): boom(st['ninguem']+d,.28)
for d in (.0,.15): bate(E1-.35+d,.3)
boom(tN,.45)
hz=lambda m:440*2**((m-69)/12); mu=np.zeros(n)
def note(m,at,d,k,dec=9): 
    x=q(d); s=(np.sin(2*np.pi*hz(m)*x)+.25*np.sin(2*np.pi*hz(m)*4*x)*np.exp(-x*30))*np.exp(-x*dec)*np.minimum(1,x*400); i=int(at*SR); s=s[:max(0,n-i)]; mu[i:i+len(s)]+=k*s
def org(ms,at,d,k): 
    x=q(d); e=np.minimum(1,x*12)*np.minimum(1,(d-x)*12)
    for m in ms: s=sum(np.sin(2*np.pi*hz(m)*h*x)/h**1.3 for h in (1,2,3,4))*e*(1+.05*np.sin(2*np.pi*5.5*x)); i=int(at*SR); s2=s[:max(0,n-i)]; mu[i:i+len(s2)]+=k*s2
bt=60/118; k=0; pr=[(45,(57,60,64)),(41,(57,60,65)),(43,(59,62,67)),(40,(56,59,64))]   # la menor, pizzicato sorrateiro
quiet=[(st['resp'],st['resp2']),(M['nao']-.1,st['janela']),(M['abj']-.1,st['jornal']),(D1-.1,st['toca']),(M['ding2']-.1,st['pizza']),(E1-.1,DUR)]
fun=(st['velorio'],st['disc']+1.2)
while k*bt/2<DUR:
    at=k*bt/2; b0,ch=pr[(k//8)%4]
    if not any(a<=at<b for a,b in quiet):
        if fun[0]<=at<fun[1]:
            if k%4==0: org((b0+12,)+ch,at,bt*2*.96,.16); note(b0,at,.5,.8)
            if k%4==2: note(b0+7,at,.3,.5)
        else:
            if k%4==0: note(b0,at,.5,1)
            if k%4==2: note(b0+7,at,.4,.7)
            if k%8 in (1,3,4,6): note(ch[(k*2+k//8)%3]+12,at,.25,.55,14)
    k+=1
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.2+(fx+mu*.055)*(1-.4*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.9
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
