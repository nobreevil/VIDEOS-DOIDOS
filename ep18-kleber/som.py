"""Audio do teste do EP18: documentario policial. Quase sem musica: silencio, ruido de sala e som estourado na hora certa"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
VN=1.06; N,K,D,E=ff('narrador.mp3',VN,.97),ff('kleber.mp3',1,.94),ff('medico.mp3',1.04),ff('neide.mp3',1.04,.9)
# falas: (trilha, inicio, fim na gravacao, quando entra)
F=dict(este=('n',.03,1.3,.12),nunca=('n',1.82,3.44,1.5),perna=('d',0,2.66,3.2),vim=('k',.02,1.02,8.0),ficha=('n',4.98,7.3,9.35),morto=('n',7.98,9.64,11.75),acord=('n',10.76,11.9,14.2),flores=('n',12.86,14.6,15.65),beijo=('w',0,3.12,17.6),tb=('k',4.0,4.72,21.6),ouv=('n',15.6,17.6,23.6),graca=('n',18.7,19.85,26.4))
C=[('kleber',0),('leitos',1.42),('medico',3.0),('perna',5.75),('serra',6.65),('vim',7.6),('ficha',9.2),('lencol',11.65),('caixao',13.95),('coroa',15.5),('neide',17.45),('tambem',20.7),('ouviu',22.35),('olhares',25.6),('terra',27.75)]
DUR=30.2; n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
src=dict(n=(N,VN),k=(K,1),d=(D,1.04),w=(E,1.04)); tr={k:np.zeros(n) for k in src}; fim={}
for k,(q,a,b,t) in F.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(t*SR); s=s[:n-i]; tr[q][i:i+len(s)]+=s; fim[k]=round(t+len(s)/SR,3)
G={k:F[k][3] for k in F}
L=[(G['este'],fim['este']+.1,'Este é Kleber.',0,'n'),(G['nunca'],fim['nunca']+.1,'Ele nunca corrigiu ninguém.',0,'n'),(G['perna'],fim['perna']+.05,'Opa! Veio tirar a perna, né?',0,'d'),(G['vim']+.02,fim['vim']+.1,'...Vim.',0,'k'),(G['ficha'],fim['ficha']+.08,'Na mesma tarde,|trocam a ficha de novo.',0,'n'),(G['morto'],fim['morto']+.1,'Kleber é declarado morto.',0,'n'),(G['acord'],fim['acord']+.2,'Ele estava acordado.',0,'n'),(G['flores'],fim['flores']+.1,'Mas já tinham|comprado as flores.',0,'n'),(G['beijo']+.4,fim['beijo'],'Beijo... te amo.',0,'w'),(G['tb'],fim['tb']+.1,'...Também.',0,'k'),(G['ouv'],fim['ouv']+.15,'Quarenta e duas pessoas|ouviram.',0,'n'),(G['graca'],fim['graca']+.25,'Ficaram sem graça.',0,'n')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
M=dict(fala=G['vim'],morto=G['morto'],joia=13.2,troca=10.15,tb=G['tb'],vira=22.5,pa1=28.35,pa2=29.15,preto=29.72)
json.dump(dict(dur=DUR,cenas=C,leg=L,env=env,m=M),open(f'{H}/tempo.json','w'),ensure_ascii=False)
rng=np.random.default_rng(5); fx=np.zeros(n); q=lambda d: np.arange(int(d*SR))/SR
def filt(s,lo,hi): f=np.fft.rfftfreq(len(s),1/SR); return np.fft.irfft(np.fft.rfft(s)/(1+(f/hi)**4)*((f/lo)**4/(1+(f/lo)**4)),len(s))
def add(s,at,k): i=int(max(0,at)*SR); s=s[:max(0,n-i)]; fx[i:i+len(s)]+=k*s
def rui(d,lo,hi): w=filt(rng.normal(size=int(d*SR)),lo,hi); return w/np.percentile(abs(w),99.5)
def bum(at,k,f=46,d=.9): x=q(d); add(np.sin(2*np.pi*(f*x+2.4*(1-np.exp(-x*25))))*np.exp(-x*5),at,k); add(rui(d,40,900)*np.exp(-x*20),at,k*.5)
def bip(at,k=.05): x=q(.11); add(np.sin(2*np.pi*988*x)*np.minimum(1,np.minimum(x*200,(.11-x)*200)),at,k)
def batida(at,k,lo=80,hi=900): x=q(.16); add(rui(.16,lo,hi)*np.exp(-x*34),at,k)
def motor(at,d,f0,f1,k):   # serra eletrica
    x=q(d); f=f0+(f1-f0)*np.minimum(1,x*5); ph=2*np.pi*np.cumsum(f)/SR; s=np.sign(np.sin(ph))*.5+np.sin(ph*.5)+.6*np.sin(ph*3)+rui(d,900,7000)*.7*(1+np.sin(ph)); add(np.tanh(s*1.6)*np.minimum(1,x*40)*np.minimum(1,(d-x)*200),at,k)
def corvo(at,k=.12):
    for i in range(3): x=q(.22); f=760-260*x/.22; s=np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*rui(.22,500,2600); add(s*np.sin(np.pi*x/.22),at+i*.34,k)
# ambientes
h=st['caixao']; add(rui(h,60,900)*.5+np.sin(2*np.pi*120*q(h))*.45+np.sin(2*np.pi*240*q(h))*.2,0,.022)
for t in np.arange(.5,9.2,.95): bip(t,.04)
v=rui(DUR-h,120,700); x=q(DUR-h); add(v*(.7+.3*np.sin(2*np.pi*.23*x)),h,.035)
# tensao grave so nas narracoes
for a,b in ((0,3.0),(9.2,13.9)): x=q(b-a); add((np.sin(2*np.pi*55*x)+.6*np.sin(2*np.pi*58.3*x)+.4*np.sin(2*np.pi*82.4*x))*np.minimum(1,x*2)*np.minimum(1,(b-a-x)*6),a,.055)
bum(0,.5); bum(st['leitos'],.25)
for i in range(3): batida(2.72+i*.13,.12,300,2500)
motor(st['serra'],.95,70,118,.5); bum(st['serra'],.9)
motor(st['vim'],st['ficha']-1.35-st['vim'],62,60,.05); motor(st['ficha']-.32,.32,75,190,.75)
batida(M['troca'],.5,200,4000); batida(M['troca']+.12,.35,200,4000); batida(M['troca']+.55,.3,200,4000); x=q(1.7); add(np.sin(2*np.pi*988*x)*np.minimum(1,(1.7-x)*20),11.7,.03)
add(rui(.5,700,5000)*np.sin(np.pi*q(.5)/.5)**2,12.0,.12); batida(M['joia'],.2,100,700)
bum(st['caixao'],.55); bum(st['coroa']+.02,.2)
bum(st['neide'],.8,40,1.4); add(rui(.4,150,1500)*np.sin(np.pi*q(.4)/.4),20.35,.05)
add(rui(.35,700,4500)*np.sin(np.pi*q(.35)/.35)**2,M['vira']-.12,.32); bum(M['vira']+.1,.8)
corvo(22.95); batida(25.75,.12,400,1800); batida(25.9,.1,400,1800)
for t in (M['pa1'],M['pa2']): add(rui(.35,1200,6000)*np.exp(-q(.35)*9),t-.3,.12); batida(t,.9,50,700); add(rui(.5,500,3500)*np.exp(-q(.5)*9),t,.2)
batida(M['preto'],1.0,40,500); fx[int((M['preto']+.3)*SR):]*=0
y=sum(tr.values())*2.3+fx; y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf,fim); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.85)))
