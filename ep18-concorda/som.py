"""Audio do EP18: vozes, musica de elevador que morre na hora da desgraca, e silencio antes de cada resposta"""
import numpy as np, subprocess, json, wave, os
H=os.path.dirname(os.path.abspath(__file__)); SR=48000
def ff(f,v=1,tom=1):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{H}/{f}.mp3','-af',f'asetrate=44100*{tom},aresample={SR},atempo={v/tom}','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).copy(); return x*.17/np.sqrt(np.mean(x[abs(x)>.02]**2))
src=dict(k=(ff('kleber',1,.94),1),q=(ff('vim',1,.94),1),d=(ff('medico',1.05),1.05),a=(ff('aeromoca',1.05),1.05),s=(ff('seguranca'),1),g=(ff('general',1.0,.95),1),x=(ff('deus',1,.88),1))
# cena, duracao; falas com atraso dentro da cena: (nome, trilha, inicio, fim, atraso, legenda)
P=[('medico',2.95,[('perna','d',0,2.66,.22,'Opa! Veio tirar a perna, né?')]),('perna',.8,[]),('serra',.85,[]),('vim',1.45,[('vim','q',.02,1.02,.42,'...Vim.')]),
('saindo',1.95,[]),('aero',3.45,[('piloto','a',0,3.2,.25,'Ai, graças a Deus!|O senhor é o piloto?')]),('sou',1.3,[('sou','k',1.76,2.44,.55,'...Sou.')]),('cabine',1.75,[]),('shopping',1.75,[]),('aplauso',1.9,[]),
('presi',1.65,[('presi','s',0,1.45,.12,'Presidente! Por aqui!')]),('ta',1.05,[('ta','k',3.36,3.88,.42,'...Tá.')]),('guerra',3.45,[('bomba','g',0,3.2,.2,'O senhor vai querer a guerra...|com ou sem bomba?')]),('menu',1.35,[]),('facil',2.85,[('facil','k',4.74,6.85,.55,'...O que for mais fácil|pra vocês.')]),
('bum',2.7,[]),('ceu',4.75,[('engano','x',0,2.1,.75,'Kleber... foi um engano.'),('desf','x',2.92,4.4,3.0,'Quer que eu desfaça tudo?')]),('sim',1.55,[]),('imagina',3.7,[('imag','k',7.45,8.5,.7,'...Imagina.'),('naop','k',8.95,9.85,2.25,'Não precisa.')])]
C=[];L=[];G={};fim={};t=0;tr={}
for nome,d,fs in P:
    C.append((nome,round(t,3)))
    for k,q,a,b,at,lg in fs: G[k]=(q,a,b,t+at,lg)
    t+=d
DUR=round(t+.35,2); n=int(DUR*SR); st=dict(C); en={c[0]:(C[i+1][1] if i+1<len(C) else DUR) for i,c in enumerate(C)}
tr={k:np.zeros(n) for k in 'kdasgx'}
for k,(q,a,b,at,lg) in G.items():
    x,v=src[q]; s=x[int(a/v*SR):int(b/v*SR)].copy(); r=300; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); w='k' if q=='q' else q; s=s[:n-i]; tr[w][i:i+len(s)]+=s; fim[k]=at+len(s)/SR; L.append((round(at,3),round(fim[k]+.06,3),lg,0,w))
pt=G['piloto'][3]; L=[l for l in L if 'graças' not in l[2]]+[(pt,pt+1.68,'Ai, graças a Deus!',0,'a'),(pt+1.68,fim['piloto']+.06,'O senhor é o piloto?',0,'a')]
gt=G['bomba'][3]; L=[l for l in L if 'guerra' not in l[2]]+[(gt,gt+1.62,'O senhor vai querer a guerra...',0,'g'),(gt+1.62,fim['bomba']+.08,'com ou sem bomba?',0,'g')]
nf=int(round(DUR*30)); env={}
for k,v in tr.items():
    e=np.array([np.sqrt(np.mean(v[int(f/30*SR):int(f/30*SR)+1600]**2)) for f in range(nf)]); env[k]=[round(float(min(1,x/max(e.max(),1e-6)*1.25)),3) for x in e]; env['b'+k]=[.5]*nf
env['n']=[0]*nf; env['bn']=[.5]*nf
M=dict(vim=G['vim'][3],bate=st['shopping']+.72,boom=st['bum']+1.0,naop=G['naop'][3],fnao=fim['naop'],imag=G['imag'][3],bomba=gt+1.62)
json.dump(dict(dur=DUR,cenas=C,leg=sorted(L),env=env,m=M),open(f'{H}/tempo.json','w'),ensure_ascii=False)
rng=np.random.default_rng(5); fx=np.zeros(n); q=lambda d: np.arange(int(d*SR))/SR
def filt(s,lo,hi): f=np.fft.rfftfreq(len(s),1/SR); return np.fft.irfft(np.fft.rfft(s)/(1+(f/hi)**4)*((f/lo)**4/(1+(f/lo)**4)),len(s))
def add(s,at,k): i=int(max(0,at)*SR); s=s[:max(0,n-i)]; fx[i:i+len(s)]+=k*s
def rui(d,lo,hi): w=filt(rng.normal(size=int(d*SR)),lo,hi); return w/np.percentile(abs(w),99.5)
def bum(at,k,f=46,d=.9): x=q(d); add(np.sin(2*np.pi*(f*x+2.4*(1-np.exp(-x*25))))*np.exp(-x*5),at,k); add(rui(d,40,900)*np.exp(-x*20),at,k*.5)
def batida(at,k,lo=80,hi=900,c=34): x=q(.16); add(rui(.16,lo,hi)*np.exp(-x*c),at,k)
def passa(at,k,d=.3,lo=600,hi=5000): add(rui(d,lo,hi)*np.sin(np.pi*q(d)/d)**2,at,k)
def motor(at,d,f0,f1,k,ru=.7): x=q(d); f=f0+(f1-f0)*np.minimum(1,x/d*3); ph=2*np.pi*np.cumsum(f)/SR; s=np.sign(np.sin(ph))*.5+np.sin(ph*.5)+.6*np.sin(ph*3)+rui(d,900,7000)*ru*(1+np.sin(ph)); add(np.tanh(s*1.6)*np.minimum(1,x*40)*np.minimum(1,(d-x)*200),at,k)
def toc(at,k=.35): x=q(.09); add((np.sin(2*np.pi*620*x)+.6*np.sin(2*np.pi*1130*x))*np.exp(-x*70),at,k)
def sino(at,f,k,d=1.0): x=q(d); add((np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*6))*np.exp(-x*4),at,k)
# musica de elevador: baixinha, morre seco quando da ruim
hz=lambda m:440*2**((m-69)/12)
def muzak(a,b,k,bpm=112):
    bt=60/bpm; pr=[(41,(60,64,67)),(46,(58,62,65)),(43,(58,62,65)),(36,(58,62,64))]; j=0
    s=np.zeros(int((b-a)*SR))
    def nt(m,at,d,g,dec):
        x=q(d); w=(np.sin(2*np.pi*hz(m)*x)+.3*np.sin(4*np.pi*hz(m)*x))*np.exp(-x*dec)*np.minimum(1,x*300); i=int(at*SR); w=w[:max(0,len(s)-i)]; s[i:i+len(w)]+=g*w
    while j*bt/2<b-a:
        at=j*bt/2; r,ch=pr[(j//8)%4]
        if j%8 in (0,3,4,7): nt(r if j%8 in (0,7) else r+7,at,.5,1,5)
        if j%8 in (1,3,6): [nt(c,at,.4,.42,8) for c in ch]
        if j%8 in (0,2,5): nt(ch[(j*2+j//8)%3]+12,at,.5,.5,6)
        j+=1
    s[-1500:]*=np.linspace(1,0,1500); add(filt(s,120,2600),a,k)
muzak(st['aero'],st['sou']+.05,.05); muzak(st['cabine'],M['bate']-.02,.055); muzak(st['guerra'],st['facil'],.05,92)
add(np.sin(2*np.pi*120*q(st['serra']))*.6+rui(st['serra'],60,900)*.5,0,.02)
for i in range(3): batida(.02+i*.14,.14,300,2500)
motor(st['serra'],.85,70,118,.45); bum(st['serra'],.8); motor(st['vim'],1.1,62,60,.035); motor(en['vim']-.36,.36,75,200,.7)
passa(st['saindo'],.06,1.9,100,700)
for i in range(5): (toc if i%2 else lambda a: batida(a,.22,100,1200))(st['saindo']+.12+i*.36)
sino(st['aero']+.0,784,.06,.8); sino(st['aero']+.18,622,.06,.9)
for i in range(5): batida(st['aero']+i*.13,.12,300,2500)
add(rui(1.0,80,900),st['cabine'],.05); motor(st['cabine'],1.75,40,52,.045,1.5)
for i in range(6): x=q(.13); add(np.sign(np.sin(2*np.pi*880*x))*np.minimum(1,(.13-x)*60),st['cabine']+.1+i*.28,.035)
x=q(.74); add(np.sin(2*np.pi*(1500*x-600*x*x))*x/.74+rui(.74,150,2500)*(x/.74)**2*1.6,st['shopping'],.16)
bum(M['bate'],1.0,40,1.4); add(rui(1.0,200,5000)*np.exp(-q(1.0)*5),M['bate'],.6)
for i in range(9): batida(M['bate']+.25+i*.09,.18,500,5000)
batida(st['aplauso']+.2,.25,200,1500)
for i in range(150): batida(st['aplauso']+.45+rng.random()*1.35,.05+.05*rng.random(),900,4500,60)
passa(st['presi']-.05,.18); batida(st['presi']+.1,.3,150,900)
for i in range(2): sino(st['guerra']+.05,1760,.05,1.2)
passa(st['menu']-.04,.16); batida(st['menu']+.08,.25,300,3000)
add(rui(1.4,50,220),st['facil'],.02)
# bomba: silencio, clarao, BUM atrasado
bum(M['boom'],1.0,34,1.7); add(rui(1.6,40,1400)*np.exp(-q(1.6)*3),M['boom'],.8); x=q(.6); add(np.sin(2*np.pi*(300*x+500*x*x))*(x/.6)*.5,st['bum']+.4,.06)
def coro(a,b,k):
    x=q(b-a); s=sum(np.sin(2*np.pi*hz(m)*(1+d)*x+m) for m in (60,64,67,72) for d in (0,.003,-.004)); add(s*np.minimum(1,x*3)*np.minimum(1,(b-a-x)*12),a,k)
coro(st['ceu'],en['ceu']-.35,.012); coro(st['imagina']+99,st['imagina']+99.1,0) if 0 else None
for i in range(11): passa(st['sim']+.02+i*.135,.11,.13,300,2600)
bum(M['fnao']+.28,.5,38,.6)
fx[int((M['fnao']+.62)*SR):]=0
y=sum(tr.values())*2.3+fx; y=np.tanh(y*.9)*.92
with wave.open(f'{H}/som.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
print('duracao',DUR,'quadros',nf); print(','.join(str(int((a+(b-a)*z)*30)) for (_,a),b in zip(C,[c[1] for c in C[1:]]+[DUR]) for z in (.3,.8)))
