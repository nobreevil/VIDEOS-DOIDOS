"""Audio do EP18 refeito: musica que acelera, golpes, e silencio total so nas respostas"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}.mp3','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
src=dict(k=(ff('kleber',1,.94),1),q=(ff('vim',1,.94),1),d=(ff('medico',1.08),1.08),a=(ff('aeromoca',1.08),1.08),s=(ff('seguranca'),1),g=(ff('general',1.05,.95),1.05),x=(ff('deus',1.05,.88),1.05),w=(ff('podre',1.04),1.04),n=(ff('noivocir',1.2),1.2),o=(ff('goleiro',1.1),1.1),z=(ff('kleber',1.15,.94),1.15))
MUDO=dict(q='k',z='k',n='a',o='s')
# cena, duracao, falas (nome, voz, inicio, fim, atraso, legenda, destaque)
P=[('medico',2.8,[('perna','d',0,2.66,.12,'VEIO TIRAR A PERNA, NÉ?',0)]),('vim',1.3,[('vim','q',.02,1.02,.4,'...Vim.',1)]),
('avisa',1.75,[('avisa','w',.12,1.72,.05,'MOÇO, A PERNA É MINH—',0)]),('corta',1.15,[]),('janela',1.25,[]),
('aero',3.15,[('piloto','a',0,3.2,.12,'O SENHOR É O PILOTO?',0)]),('sou',1.15,[('sou','k',1.76,2.44,.42,'...Sou.',1)]),
('naoe',2.35,[('naoe','w',2.8,4.42,.08,'ELE NÃO É O PILOT—',1)]),('vidro',2.3,[]),('rasante',2.7,[]),('saida',2.0,[]),
('noivo',1.2,[('q1','n',.02,.8,.02,'É O NOIVO?',0),('s1','z',1.76,2.44,.68,'Sou.',1)]),('gol',1.25,[('q2','o',.02,.84,.02,'É O GOLEIRO?!',0),('s2','z',1.76,2.44,.74,'Sou.',1)]),('cir',1.3,[('q3','n',2.38,3.24,.02,'É O CIRURGIÃO?',0),('s3','z',1.76,2.44,.76,'Sou.',1)]),
('presi',1.5,[('presi','s',0,1.45,.04,'PRESIDENTE! POR AQUI!',0)]),
('guerra',3.2,[('bomba','g',0,3.2,.1,'O SENHOR VAI QUERER A GUERRA...',0)]),('facil',2.65,[('facil','k',4.74,6.85,.4,'...O que for mais fácil pra vocês.',0)]),
('bandeja',1.25,[]),('naoaperta',1.35,[('naoap','w',5.5,6.72,.1,'NÃO APERT—',1)]),('garfada',1.55,[]),
('bum',3.0,[]),('ceu',4.25,[('engano','x',0,2.1,.4,'KLEBER... FOI UM ENGANO.',0),('desf','x',2.92,4.4,2.55,'QUER QUE EU DESFAÇA TUDO?',0)]),('sim',1.5,[]),('imagina',3.1,[('imag','k',7.45,8.5,.55,'...Imagina.',1),('naop','k',8.95,9.85,1.85,'Não precisa.',1)]),
('quero',1.7,[('quero','w',7.76,9.32,.08,'EU QUERO FALAR!',1)]),('viram',1.35,[]),('nada',2.75,[('nada','w',10.72,11.78,1.3,'...Nada não.',0)])]
C=[];L=[];G={};fim={};t=0
for nome,d,fs in P:
    C.append((nome,round(t,3)))
    for k,q,a,b,at,lg,hi in fs: G[k]=(q,a,b,t+at,lg,hi)
    t+=d
DUR=round(t+.12,2); n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}; tr={k:np.zeros(n) for k in 'kdasgxwn'}
for k,(q,a,b,at,lg,hi) in G.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); w=MUDO.get(q,q); s=s[:n-i]; tr[w][i:i+len(s)]+=s; fim[k]=at+len(s)/SR; L.append([at,fim[k]+.06,lg,hi,w])
def parte(k,tempo,l1,l2,h1=0,h2=1):
    global L; a=G[k][3]; w=[l for l in L if abs(l[0]-a)<1e-6][0]; L.remove(w); v=src[G[k][0]][1]; c=a+(tempo-G[k][1])/v; L+=[[a,c,l1,h1,w[4]],[c,w[1],l2,h2,w[4]]]; return c
parte('perna',.42,'OPA!','VEIO TIRAR A PERNA, NÉ?',1,0); parte('piloto',1.78,'AI, GRAÇAS A DEUS!','O SENHOR É O PILOTO?',0,1); tb=parte('bomba',1.66,'O SENHOR VAI QUERER A GUERRA...','COM OU SEM BOMBA?'); parte('engano',.95,'KLEBER...','FOI UM ENGANO.',0,0); parte('presi',.7,'PRESIDENTE!','POR AQUI!',1,1)
L=[[a,min(b,min([x for x in en.values() if x>a+.01])),s,h,w] for a,b,s,h,w in L]; L.sort(); L=[[round(a,3),round(min(b,L[i+1][0]) if i+1<len(L) else b,3),s,h,w] for i,(a,b,s,h,w) in enumerate(L)]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
s_=st; M=dict(vim=G['vim'][3],serra=fim['avisa']-.14,cai=fim['naoe']-.1,limpa=st['vidro']+1.25,sou=G['sou'][3],s1=G['s1'][3],s2=G['s2'][3],s3=G['s3'][3],facil=G['facil'][3],abre=st['bandeja']+.32,toca=st['garfada']+.72,boom=st['bum']+.55,imag=G['imag'][3],naop=G['naop'][3],fnao=fim['naop'],vira=st['viram']+.18,nada=G['nada'][3],fnada=fim['nada'],bomba=tb,mao=G['desf'][3])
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
groove(0,st['vim'],126); groove(st['aero'],st['sou'],126); groove(st['vidro'],st['noivo'],152,1.1); groove(st['noivo'],st['guerra'],164,1.1,2); groove(st['guerra'],st['facil'],96,.6)
bum(st['corta']+.72,.5); boing(st['corta']+.74,.1)
for c in ('vim','aero','naoe','vidro','noivo','gol','cir','presi','guerra','bandeja','naoaperta','quero'): passa(st[c])
bum(0,.6); sobe(0,.35,900,300,.06); bat(.1,.3,300,2500)
motor(M['serra']-.02,st['janela']-M['serra']+.02,75,170,.75); bum(M['serra'],.8); motor(st['vim'],1.3,60,60,.03); motor(st['avisa'],M['serra']-st['avisa'],60,64,.05)
vidro(st['janela']+.12,.45); bum(st['janela']+.12,.9); x=q(1.0); add(np.sin(2*np.pi*np.cumsum(500+260*np.sin(2*np.pi*7*x)-160*x)/SR)*np.minimum(1,(1-x)*8),st['janela']+.2,.05)
for i in range(5): bat(st['aero']+i*.11,.14,300,2500)
sino(st['aero'],784,.07,.8); sino(st['aero']+.18,622,.07,.9)
for i in range(4): bat(st['naoe']+.05+i*.36,.3,100,900); boing(st['naoe']+.05+i*.36,.04,220)
sobe(M['cai']-.55,.55,1800,500,.07); bat(M['cai'],1.0,60,1500); bum(M['cai'],.9); boing(M['cai']+.05,.2,140); [sino(M['cai']+.35+i*.14,1700+i*230,.05,.4) for i in range(5)]
add(rui(2.3,150,1600),st['vidro'],.13); bat(st['vidro']+.12,.9,60,1200); x=q(1.0); add(rui(1.0,300,900)*np.sin(2*np.pi*6*x)**2*np.minimum(1,(1-x)*8),st['vidro']+.25,.12); bat(M['limpa']-.2,.3,1500,6000)
x=q(.55); add(np.sin(2*np.pi*(900*x-500*x*x)+3*np.sin(2*np.pi*40*x)),M['limpa'],.08); passa(M['limpa']+.45,.3,.4)
bum(st['rasante'],1.0,40,1.2); vidro(st['rasante'],.4); add(rui(2.7,100,2600),st['rasante'],.16); [bat(st['rasante']+.3+i*.19+.05*rng.random(),.45,200+100*(i%3),4500) for i in range(12)]; [passa(st['rasante']+.4+i*.27,.16,.2) for i in range(8)]
bum(st['saida'],.8); [bat(st['saida']+.35+i*.17,.55,70,900) or bum(st['saida']+.35+i*.17,.3) for i in range(8)]
for i in range(110): bat(st['saida']+.3+rng.random()*1.6,.05,900,4500,60)
sino(st['noivo'],523,.09); sino(st['noivo']+.1,784,.09); bat(M['s1']+.3,.5); boing(M['s1']+.28,.12); passa(st['gol']+.02,.1); bat(M['s2']+.34,1.0,60,1500); boing(M['s2']+.35,.16,130); add(rui(1.2,300,2500)*np.sin(np.pi*q(1.2)/1.2),st['gol'],.08); [sino(st['cir']+i*.3,988,.05,.15) for i in range(4)]; bat(M['s3']+.3,.4,2000,8000)
passa(st['presi']+.75,.3,.5); bat(st['presi']+.1,.5)
[sino(M['abre']+i*.05,[1046,1318,1568,2093][i],.09,.9) for i in range(4)]; passa(M['abre'],.2)
bat(st['naoaperta']+.02,1.0,60,1200); bum(st['naoaperta']+.02,.7); [bum(st['naoaperta']+.45+i*.3,.35,60,.3) for i in range(3)]
for i in range(3): bum(st['garfada']+.08+i*.27,.3,55,.3)
sino(M['toca'],2400,.1,.7); bat(M['toca'],.35,1800,7000)
sobe(st['bum']+.05,.5,200,1100,.05); bum(M['boom'],1.0,34,2.0); bum(M['boom']+.12,.8,40,1.5); add(rui(1.9,40,1600)*np.exp(-q(1.9)*2.4),M['boom'],.95); [bat(M['boom']+1.15+i*.17,.16,300,2500) for i in range(7)]
def coro(a,b,k): x=q(b-a); s=sum(np.sin(2*np.pi*hz(m)*(1+d)*x+m) for m in (60,64,67,72,76) for d in (0,.003,-.004)); add(s*np.minimum(1,x*4)*np.minimum(1,(b-a-x)*12),a,k)
coro(st['ceu'],st['sim'],.014)
for i in range(11): passa(st['sim']+.08+i*.13,.14,.13,300,2600)
bum(M['fnao']+.12,.6,38,.7); [bat(M['fnao']+.14+i*.02,.12,80,500) for i in range(6)]
bat(st['quero'],.8,60,1200); passa(M['vira'],.5,.35); bum(M['vira']+.05,.9,38,1.1)
for i in range(4): x=q(.18); add(np.sin(2*np.pi*4300*x)*np.sin(2*np.pi*32*x)**2*np.sin(np.pi*x/.18),st['nada']+.15+i*.33,.03)
passa(st['nada']+.02,.1)
fx[int((M['fnada']+.12)*SR):]=0; mu[int(M['fnada']*SR):]=0
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.4+(fx+mu*.085)*(1-.45*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
