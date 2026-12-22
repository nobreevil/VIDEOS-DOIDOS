"""Audio do EP21: adeus ano velho sujo que acelera, golpes, e silencio nas respostas"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}.mp3','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
src=dict(y=(ff('inscreve',1.05),1.05),k=(ff('kleber',1,.94),1),w=(ff('dinho',1.02),1.02),b=(ff('anos',1.05,1.42),1.05),v=(ff('anos',1.0,.88),1),d=(ff('anos',.95,.72),.95),f=(ff('foguete',1.0,1.3),1),o=(ff('onda',1.12),1.12),p=(ff('dinho'),1),q=(ff('foguete'),1))
# cena, duracao, falas (nome, voz, inicio, fim, atraso, legenda, destaque)
P=[('cobra',2.7,[('cade','w',.04,2.3,.35,'KLEBER, CADÊ MEUS CINQUENTA REAIS?!',1)]),('anoq',1.75,[('anoq','k',.08,1.26,.4,'Ano que vem eu te pago.',0)]),('falta',1.85,[('dez','w',3.36,4.98,.12,'FALTAM DEZ SEGUNDOS!',1)]),('pensa',.95,[]),
('bebe',2.9,[('bebe','b',0,2.34,.35,'Bom dia! É meu primeiro dia!',0)]),('caixa',2.6,[]),('embora',2.35,[('emb','v',2.86,4.92,.2,'ACABOU! TÔ INDO EMBORA!',1)]),('extra',3.05,[('hora','k',2.24,2.94,.72,'Hora extra.',0),('denovo','v',5.3,6.78,1.5,'DE NOVO, NÃO!',1)]),
('conta',1.6,[('tres','p',14.4,15.0,.1,'TRÊS!',1),('dois','p',15.32,16.04,.8,'DOIS!',1)]),('trava',2.5,[('dois2','p',15.32,16.04,.25,'DOIS!',1),('dois3','p',15.32,16.04,1.4,'Dois...?',0)]),('fogo',2.75,[('est','f',0,2.5,.15,'MOÇO, EU ESTOURO OU NÃO ESTOURO?!',0)]),('onda',2.75,[('onda','o',1.0,3.54,.3,'Quatro mil, oitocentas e doze...',0)]),
('greve',2.3,[('fer','v',7.14,8.58,.45,'QUEREMOS FÉRIAS!',1)]),('cubro',3.2,[('cub','d',9.06,10.24,1.35,'Eu cubro o turno.',0)]),('corre',1.7,[('ah','q',8.66,9.7,.1,'AAAAAAH!',1)]),('parou',3.2,[('parou','w',5.84,8.86,.12,'VOCÊ PAROU O TEMPO POR CAUSA DE CINQUENTA REAIS?!',0)]),('e',1.15,[('e','k',3.58,3.92,.45,'É.',1)]),
('volta',2.1,[]),('um',3.2,[('um','p',16.44,16.94,.1,'UM!',1),('feliz','p',17.4,18.8,.95,'FELIZ ANO NOVO!',1)]),('virou',1.95,[('virou','w',9.7,11.1,.3,'Virou. Paga.',1)]),('anov',1.35,[('anov','k',4.42,5.04,.5,'Ano que vem.',0)]),('gira',2.7,[('ahe','w',11.76,12.46,.08,'AH, É?!',1)]),
('velhos',6.95,[('paga','w',13.0,13.66,.75,'Paga.',0),('anof','k',5.6,6.76,1.75,'Ano que vem.',0),('entao','y',0,1.98,3.2,'Então paga você.',0),('insc','y',3.06,4.56,5.02,'Ou se inscreve.',1)])]
C=[];L=[];G={};fim={};t=0
for nome,d,fs in P:
    C.append((nome,round(t,3)))
    for k,q,a,b,at,lg,hi in fs: G[k]=(q,a,b,t+at,lg,hi)
    t+=d
DUR=round(t+.12,2); n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}; tr={k:np.zeros(n) for k in 'kwbvdfopqn'}
def seg(q,a,b,g=1):
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); s*=.17*g/np.sqrt(np.mean(s[abs(s)>.02]**2)); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); return s
def CORO(k,q,i):   # a praia inteira grita junto: varias vozes, atrasos e tons
    FQ=dict(tres=(3.46,3.94),dois=(4.6,5.2),dois2=(4.6,5.2),dois3=(4.6,5.2),um=(5.8,6.36),feliz=(6.8,8.24)).get(k)
    FP=dict(tres=(14.4,15.0),dois=(15.32,16.04),dois2=(15.32,16.04),um=(16.44,16.94),feliz=(17.4,18.8)).get(k)
    for S0,V0 in ((FQ,'q'),(FP,'p')):
        if not S0: continue
        base=seg(V0,*S0,.32)
        for z,tom in enumerate((.82,.91,1.08,1.17)):
            y=np.interp(np.arange(0,len(base),tom),np.arange(len(base)),base); j=i+int((.012+.021*z)*SR); y=y[:max(0,n-j)]; tr['n'][j:j+len(y)]+=y*(.6 if k=='dois3' else 1)
for k,(q,a,b,at,lg,hi) in G.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); s*=.17/np.sqrt(np.mean(s[abs(s)>.02]**2))*(.75 if k in ('dois3','onda','paga','entao','insc') else 1); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); w={'q':'p','y':'w'}.get(q,q); s=s[:n-i]; tr[w][i:i+len(s)]+=s; CORO(k,q,i); fim[k]=at+len(s)/SR; L.append([at,fim[k]+.06,lg,hi,w])
def parte(k,tempo,l1,l2,h1=0,h2=1):
    global L; a=G[k][3]; w=[l for l in L if abs(l[0]-a)<1e-6][0]; L.remove(w); v=src[G[k][0]][1]; c=a+(tempo-G[k][1])/v; L+=[[a,c,l1,h1,w[4]],[c,w[1],l2,h2,w[4]]]; return c
tv=parte('cade',.72,'KLEBER,','CADÊ MEUS CINQUENTA REAIS?!',1,1); parte('emb',3.9,'ACABOU!','TÔ INDO EMBORA!',1,1); parte('est',.68,'MOÇO,','EU ESTOURO OU NÃO ESTOURO?!',0,1); tp=parte('parou',7.0,'VOCÊ PAROU O TEMPO','POR CAUSA DE CINQUENTA REAIS?!',1,1); tg=parte('virou',10.5,'Virou.','Paga.',0,1)
L=[[a,min(b,min([x for x in en.values() if x>a+.01])),s,h,w] for a,b,s,h,w in L]; L.sort(); L=[[round(a,3),round(min(b,L[i+1][0]) if i+1<len(L) else b,3),s,h,w] for i,(a,b,s,h,w) in enumerate(L)]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
M={k:v[3] for k,v in G.items()}; M['tp']=tp; M['tg']=tg; M['fanoq']=fim['anoq']; M['fanof']=fim['anof']; M['fcub']=fim['cub']; M['finsc']=fim['insc']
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
def bells(a,b,bpm,k=1,tom=0):   # "adeus ano velho, feliz ano novo" no metal, por cima do baixo sujo
    bt=60/bpm; ln=[(67,1),(72,1.5),(72,.5),(72,1),(76,1),(74,1.5),(72,.5),(74,1),(76,1),(72,1.5),(72,.5),(76,1),(79,1),(81,3),(81,1),(79,1.5),(76,.5),(76,1),(72,1),(74,1.5),(72,.5),(74,1),(76,1),(72,1.5),(69,.5),(69,1),(67,1),(72,3)]; t=a; i=0
    while t<b-.05: m,d=ln[i%len(ln)]; nota(m+tom,t,min(.5,b-t),.8*k,5); nota(m+12+tom,t,min(.4,b-t),.3*k,8); t+=d*bt*.5; i+=1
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
def rojao(at,k=.5): sobe(at-.5,.5,500,1900,.05); bum(at,k,60,.7); [bat(at+.06+rng.random()*.7,.12*k*2,2500,11000,90) for i in range(26)]
def grilo(at,d):
    t=at
    while t<at+d: add(np.sin(2*np.pi*4300*q(.05))*np.hanning(int(.05*SR)),t,.02); t+=.13
g2(0,S['anoq'],132); g2(S['falta'],S['pensa'],140); g2(S['bebe'],S['caixa'],120); g2(S['caixa'],S['embora'],150,1.05); g2(S['embora'],S['extra']+.55,138); groove(S['extra']+1.5,S['conta'],132,.8); groove(S['conta'],M['dois']+.6,170,1.1,5); g2(S['fogo'],S['onda'],138,.8); g2(S['greve'],S['cubro'],156,1.1); g2(S['corre'],S['parou'],180,1.2,2); groove(S['parou'],S['e'],132,.8); g2(S['volta'],S['volta']+1.05,150); g2(M['feliz'],S['virou'],168,1.25,2); g2(S['gira']+.75,S['velhos'],186,1.2,3)
for c in ('falta','bebe','caixa','embora','extra','conta','fogo','greve','corre','volta','virou'): passa(S[c])
bum(0,.6); [sino(.03+i*.08,1046+i*160,.06,.5) for i in range(4)]; gente8(0,2.7,.05); bat(S['falta']+.05,.4); [sino(S['falta']+t,1200,.12,.25) for t in (.1,1.1)]; sino(S['pensa']+.7,1760,.12,.7); bat(S['pensa']+.1,.18,2000,9000,70); bat(S['pensa']+.45,.18,2000,9000,70)
[bat(S['bebe']+.1+i*.19,.2,900,3500) for i in range(9)]; x0=S['caixa']; bat(x0+.32,1.0,80,1500); bum(x0+.32,.6); bat(x0+.82,.9,300,3000); boing(x0+.84,.1,190); add(rui(.5,3000,9000),x0+1.05,.12); add(rui(1.2,80,3500)*np.linspace(1,.05,int(1.2*SR)),x0+1.4,.6); sobe(x0+1.42,1.1,300,2600,.1); bum(x0+1.42,.7)
[bat(S['embora']+.1+i*.21,.25,200,1200) for i in range(10)]; x0=S['extra']; passa(x0+.3,.5,.4); sobe(x0+.05,.45,1200,250,.1); bum(x0+.5,1.0); bat(x0+.5,.7,200,2500); [bat(x0+1.36+i*.07,.4,2500,9000) for i in range(3)]
bum(M['tres'],.7); bum(M['dois'],.7); bat(M['dois']+.62,.7,600,5000); sino(M['dois']+.62,300,.12,.8); [sino(S['trava']+.1+i*.5,880,.06,.12) for i in range(5)]; grilo(S['trava']+2.1,.4)
grilo(S['fogo']+2.55,.2); agua(S['onda'],2.75,.12,200,3500); [agua(S['onda']+.1+i*.9,.5,.16,500,6000) for i in range(3)]; [boing(S['onda']+.05+i*.9,.06,220) for i in range(3)]
[bat(S['greve']+.05+i*.24,.5,60,500) for i in range(9)]; gente8(S['greve'],2.3,.14); x=q(.7); add(np.sign(np.sin(2*np.pi*(2100+90*np.sign(np.sin(2*np.pi*24*x)))*x))*np.minimum(1,(.7-x)*10),S['greve']+.05,.045)
x0=S['cubro']; [bum(x0+.15+i*.38,.45,36,.6) for i in range(3)]; x=q(3.1); add((np.sin(2*np.pi*55*x)+np.sin(2*np.pi*58.3*x)+.5*np.sin(2*np.pi*82*x))*np.minimum(1,x*2)*np.minimum(1,(3.1-x)*4),x0,.1); bat(M['fcub']+.25,.3,2000,9000)
bum(S['corre'],1.0); [bat(S['corre']+rng.random()*1.6,.2,100,1500) for i in range(50)]; gente8(S['corre'],1.7,.4); grilo(S['e']+.8,.3)
x0=S['volta']; [bum(x0+.1+i*.35,.3,40,.4) for i in range(2)]; sobe(x0+.45,.6,2600,250,.12); bum(x0+1.05,1.2,36,1.5); bat(x0+1.05,1.0,60,3000); [bat(x0+1.1+rng.random()*.5,.15,200,2500) for i in range(14)]; boing(x0+1.45,.16,240); sino(x0+1.5,1760,.12,.6)
bum(M['um'],.8); [rojao(M['feliz']+t,k) for t,k in ((.02,.9),(.3,.5),(.55,.7),(.85,.5),(1.15,.7),(1.5,.6),(1.85,.6))]; gente8(M['feliz'],2.2,.25)
bat(S['virou']+.05,.3); x0=S['gira']; bat(x0+.85,.8,300,4000)
for i in range(26): bat(x0+.95+i*.065,.22+.012*i,1500,8000,80)
sobe(x0+.9,1.75,200,3200,.08); add(rui(1.75,100,5000)*np.linspace(.1,1,int(1.75*SR))**2,x0+.95,.35); bum(S['velhos'],.9,34,1.6); add(rui(6.7,150,900)*np.sin(np.pi*q(6.7)/6.7)**.5,S['velhos'],.08); bat(M['entao']-.12,.3); passa(M['entao']-.1,.12); boing(M['insc']-.1,.1,220); sino(M['insc']-.02,1568,.08,.5); grilo(S['velhos']+.35,.35)
v=sum(tr.values()); du=np.convolve(abs(v),np.ones(2400)/2400,'same'); y=v*2.4+(fx+mu*.085)*(1-.45*np.clip(du*12,0,1)); y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
