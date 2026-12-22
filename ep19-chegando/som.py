"""Audio do EP19: musica que acelera, golpes, e silencio total so nas respostas"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}.mp3','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
src=dict(k=(ff('kleber',1,.94),1),w=(ff('dinho',1.02),1.02),u=(ff('baleia',1,.86),1),v=(ff('senhora',1.05),1.05))
# cena, duracao, falas (nome, voz, inicio, fim, atraso, legenda, destaque)
P=[('liga',2.6,[('gelo','w',0,1.68,.5,'CADÊ O GELO, KLEBER?!',1)]),('cama',2.0,[('esq','k',.02,1.16,.55,'...Tô na esquina já.',1)]),
('naove',2.75,[('naove','w',3.0,5.42,.15,'EU TÔ NA ESQUINA! NÃO TÔ TE VENDO!',0)]),('pensa',1.0,[]),('arranca',2.3,[]),
('selfie',1.5,[('olha','k',2.4,2.8,.75,'Ó.',1)]),('buraco',1.35,[]),('onibus',2.95,[('oni','v',.06,2.36,.15,'Moço, o ônibus passa aqui?',0),('passa','k',3.74,4.26,2.32,'Passa.',1)]),
('barulho',1.35,[('bar','w',6.56,7.62,.18,'QUE BARULHO É ESSE?',0)]),('chuva',1.5,[('chuva','k',4.88,5.56,.62,'...Chuva.',1)]),('sol',1.6,[('sol','w',8.6,10.14,.05,'KLEBER, TÁ SOL!',1)]),
('puxa',2.3,[]),('onda',1.75,[]),('falei',1.15,[('falei','k',6.34,6.95,.4,'Falei.',1)]),
('barco',2.0,[('barco','w',10.96,12.62,.22,'ENTÃO VEM DE BARCO!',1)]),('parado',2.45,[('par','k',7.42,8.92,.4,'Tá tudo parado aqui.',0)]),
('baleias',2.4,[]),('xinga',2.95,[('xinga','u',0,2.6,.15,'ANDA, Ô LERDA! O SINAL ABRIU!',0)]),('golf',1.8,[]),
('acabou',2.85,[('acab','w',13.7,16.18,.2,'KLEBER... MEU ANIVERSÁRIO ACABOU.',0)]),('nao',1.2,[('nao','k',9.5,10.28,.35,'Acabou não.',1)]),
('gira',3.7,[]),('dino',2.6,[]),('cheguei',2.3,[('cheg','k',10.8,12.26,.65,'Falei que eu tava chegando.',0)]),
('cade',2.1,[('cade','w',17.2,18.95,.25,'CADÊ... O GELO?',1)]),('olha',2.5,[('tache','k',12.84,13.72,1.5,'Tá chegando.',1)]),
('joga',1.2,[]),('cometa',2.3,[]),('cai',1.35,[]),('gelado',4.3,[('gelou','k',14.3,15.4,2.45,'Agora gelou.',1)])]
C=[];L=[];G={};fim={};t=0
for nome,d,fs in P:
    C.append((nome,round(t,3)))
    for k,q,a,b,at,lg,hi in fs: G[k]=(q,a,b,t+at,lg,hi)
    t+=d
DUR=round(t+.12,2); n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}; tr={k:np.zeros(n) for k in 'kwvun'}
for k,(q,a,b,at,lg,hi) in G.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); w=q; s=s[:n-i]; tr[w][i:i+len(s)]+=s; fim[k]=at+len(s)/SR; L.append([at,fim[k]+.06,lg,hi,w])
def parte(k,tempo,l1,l2,h1=0,h2=1):
    global L; a=G[k][3]; w=[l for l in L if abs(l[0]-a)<1e-6][0]; L.remove(w); v=src[G[k][0]][1]; c=a+(tempo-G[k][1])/v; L+=[[a,c,l1,h1,w[4]],[c,w[1],l2,h2,w[4]]]; return c
tv=parte('naove',4.36,'EU TÔ NA ESQUINA!','NÃO TÔ TE VENDO!',0,1); parte('xinga',1.4,'ANDA, Ô LERDA!','O SINAL ABRIU!',1,1); parte('acab',14.6,'KLEBER...','MEU ANIVERSÁRIO ACABOU.',0,0)
L=[[a,min(b,min([x for x in en.values() if x>a+.01])),s,h,w] for a,b,s,h,w in L]; L.sort(); L=[[round(a,3),round(min(b,L[i+1][0]) if i+1<len(L) else b,3),s,h,w] for i,(a,b,s,h,w) in enumerate(L)]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
M={k:v[3] for k,v in G.items()}; M['tv']=tv; M['fgelou']=fim['gelou']; M['fpar']=fim['par']; M['fcade']=fim['cade']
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
S=st
groove(0,S['cama'],126); groove(S['naove'],S['pensa'],126); groove(S['arranca'],S['selfie'],150,1.15); groove(S['buraco'],S['onibus'],126,.8); groove(S['barulho'],S['chuva'],126,.8); groove(S['sol'],S['puxa'],126)
groove(S['puxa'],S['falei'],156,1.15); groove(S['barco'],S['parado'],126); groove(S['baleias'],S['acabou'],138,1.1,2); groove(S['gira'],S['dino'],168,1.15); groove(S['dino'],S['cheguei'],120,1,3); groove(S['joga'],S['gelado'],160,1.1)
for c in ('naove','arranca','buraco','barulho','sol','puxa','barco','baleias','xinga','golf','acabou','gira','dino','cade','joga','cometa','cai'): passa(S[c])
bum(0,.6); [sino(.05+i*.09,784+i*130,.05,.4) for i in range(4)]; agua(0,2.6,.03,2000,9000)
bat(S['cama'],.4,60,700); boing(S['cama']+.05,.05)
for i in range(3): x=q(.16); add(np.sin(2*np.pi*(900+300*(x>.05))*x)*np.sin(np.pi*x/.16),S['naove']+1.05+i*.5,.03)
motor(S['arranca'],2.3,42,58,.32,.5); bum(S['arranca']+.45,1.0); [bat(S['arranca']+.45+rng.random()*1.2,.12,200,3000) for i in range(45)]; add(rui(1.6,50,500),S['arranca']+.45,.3); boing(S['arranca']+1.3,.08,120)
cliq(M['olha']-.12,.5); add(rui(.25,1500,9000)*np.exp(-q(.25)*9),M['olha']-.1,.12); bum(S['selfie'],.5)
bat(S['buraco']+.55,.6,60,900); boing(S['buraco']+.5,.12,140); x=q(.5); add(np.sin(2*np.pi*(700*x-500*x*x)),S['buraco']+.5,.05)
agua(S['barulho'],2.85,.07,1200,9000); agua(S['chuva'],1.5,.16,900,9000)
x=q(1.6); add(np.sin(2*np.pi*4100*x)*(np.sin(2*np.pi*38*x)>0)*.6,S['sol'],.02)
agua(S['puxa'],4.0,.2,60,2400); sobe(S['puxa'],2.2,50,110,.2); [bat(S['puxa']+.3+i*.45,.4,80,700) for i in range(4)]; add(rui(1.75,50,3500)*np.linspace(.2,1,int(1.75*SR))**2,S['onda'],.6); bum(S['onda']+1.35,1.0,40,1.2)
agua(S['barco'],2.0,.05,300,2500); boing(S['barco']+.1,.06); agua(S['parado'],2.45,.025,200,1600)
for at,d,f,k in [(.0,.9,98,.3),(.35,.7,131,.22),(.8,.5,87,.3),(1.15,.35,147,.25),(1.45,.75,110,.3),(1.9,.45,165,.2)]: buz(S['baleias']+at,d,f,k)
for t0 in (S['baleias']+.55,S['baleias']+1.6): x=q(.32); add(np.sin(2*np.pi*2300*x+3*np.sin(2*np.pi*34*x))*np.minimum(1,(.32-x)*20),t0,.07)
buz(S['xinga']+1.25,.22,150,.1); buz(S['xinga']+2.6,.35,87,.3); buz(S['golf']+.1,.5,98,.16); buz(S['golf']+1.15,.6,87,.3)
x=q(1.8); add(np.tanh(2*np.sign(np.sin(2*np.pi*np.cumsum(150+120*np.sin(np.pi*x/1.8))/SR))*.5+rui(1.8,300,4000)*.3)*np.sin(np.pi*x/1.8),S['golf'],.16); bat(S['golf']+.92,.9,500,6000); vidro(S['golf']+.94,.25); [sino(S['golf']+.6+i*.1,2600,.05,.12) for i in range(2)]
agua(S['acabou'],2.85,.03,200,1500); x=q(.5); add(np.sin(2*np.pi*(380*x-160*x*x))*np.exp(-x*3),S['acabou']+.02,.07); bat(S['acabou']+2.55,.35,300,2500)
sobe(S['gira'],3.3,120,1500,.06); [passa(S['gira']+.3+sum(.42*.86**j for j in range(i)),.34,.24) for i in range(14)]; add(rui(3.6,80,1500)*np.linspace(.1,1,int(3.6*SR)),S['gira'],.22); bum(S['gira']+3.45,1.0)
bum(S['dino'],.7); x=q(.9); ph=2*np.pi*np.cumsum(95-35*x+14*np.sin(2*np.pi*27*x))/SR; add(np.tanh(3*np.sin(ph)+rui(.9,100,1200))*np.sin(np.pi*x/.9)**.6,S['dino']+.3,.3); [bat(S['dino']+1.35+i*.22,.16,900,3000) for i in range(5)]
for i in range(5): bat(S['cheguei']+.05+i*.2,.16,300,2500)
bat(S['joga']+.02,.4); sobe(S['joga']+.4,.7,300,1700,.09); passa(S['joga']+.5,.5,.4)
for i in range(2): x=q(.42); add(rui(.42,80,500)*np.sin(np.pi*x/.42)**2,S['cometa']+.05+i*.5,.12)
bat(S['cometa']+1.05,1.0,80,2500); boing(S['cometa']+1.07,.22,190); sobe(S['cometa']+1.45,.85,1400,300,.09)
sobe(S['cai'],1.3,1500,120,.1); add(rui(1.35,50,1800)*np.linspace(.05,1,int(1.35*SR))**2,S['cai'],.7); bum(S['cai']+1.24,1.0,32,1.8)
x=q(1.0); add(rui(1.0,2500,12000)*np.exp(-x*5),S['gelado'],.35); [sino(S['gelado']+.02+i*.05,1500+i*260,.05,.6) for i in range(8)]; agua(S['gelado'],4.2,.03,200,1200)
bat(S['gelado']+.8,.9,1200,8000); sino(S['gelado']+1.42,2500,.13,.5); sino(S['gelado']+1.55,2900,.08,.4); [bat(S['gelado']+1.85+i*.16,.14,150,700) for i in range(2)]
sobe(M['fgelou']+.1,.38,1500,500,.05); bat(M['fgelou']+.47,.7,80,1200); boing(M['fgelou']+.48,.14,210)
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.4+(fx+mu*.085)*(1-.45*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
