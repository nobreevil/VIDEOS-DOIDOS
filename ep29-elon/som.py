# Som do EP29: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=90; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); A={n:le(n) for n in ('kleber','kleber2','elon')}; env={}; VO=np.zeros(len(L)); I={}; at=0
for n,d in D['SC']: I[n]=round(at,3); at+=d
FIM=round(at,3); F=[[f,a,b,round(I[c]+o,3),q,v] for f,a,b,c,o,q,v,_ in D['F']]
def corta(x,s):  # acha o ponto mais quieto perto do corte
    a=max(0,int((s-.07)*SR)); b=min(len(x),int((s+.07)*SR)); w=480
    if b-a<w*2: return min(len(x),max(0,int(s*SR)))
    e=[np.abs(x[i:i+w]).mean() for i in range(a,b-w,w//2)]; return a+int(np.argmin(e))*(w//2)+w//2
for f,a,b,at,q,vol in F:
    x=A[f]; i=corta(x,a) if a>.05 else 0; j=corta(x,b); y=x[i:j].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.62; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at0=at+(i/SR-a)
    add(y,at0,vol*.95); p=int(at0*SR); VO[p:p+len(y)]+=np.abs(y); e=env.setdefault(q,[0]*(DUR*60+60))
    for g in range(int(at0*60),min(len(e),int((at0+len(y)/SR)*60)+1)):
        s=int((g/60-at0)*SR); z=y[max(0,s-600):max(0,s)+1400]; e[g]=round(float(min(1,np.sqrt((z**2).mean())*4.2)),3) if len(z) else 0
leg=[[w,round(at+x-a,3),round(at+y-a,3),q] for (f,a,b,at,q,_),l in zip(F,D['F']) for w,x,y in l[7]]
open('tempo.js','w').write('export default '+json.dumps({'sc':[[n,I[n],round(I[n]+d,3)] for n,d in D['SC']],'env':env,'leg':leg},ensure_ascii=False)+';')
VZ=L.copy(); m=le('musica'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7)
def mus(de,at,ate,v,ent,sai):
    n=int((ate-at)*SR); x=m[int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); add(x*du[i:i+n],at,v)
#MUS
grave=lambda s,v=.8: (add(fq(38+70*np.exp(-t(1.3)*14))*np.exp(-t(1.3)*3.2),s,v),add(rui(.5,80,900)*np.exp(-t(.5)*11),s,v*.35))
def cora(s,v=.4):
    for d,k in ((0,1),(.2,.7)): add(fq(42+38*np.exp(-t(.25)*30))*np.exp(-t(.25)*15),s+d,v*k)
def pano(s,v=.06,d=.3): add(rui(d,500,3500)*np.sin(np.pi*t(d)/d),s,v)
def plim(s,f,v=.12,d=.5): q=t(d); add((np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*2.01*f*q))*np.minimum(1,q*300)*np.exp(-q*7),s,v)
def nasce(s): plim(s,988,.07,.4); plim(s+.07,1480,.06,.6)   # numero aparece
def cai(s): plim(s,740,.13,.5); plim(s+.12,494,.13,.9); add(fq(110*np.exp(-t(.4)*4)+40)*np.exp(-t(.4)*8),s+.1,.5)   # numero desce
def sobe(s,k=0): plim(s,784*2**(k/12),.1,.5); plim(s+.07,1175*2**(k/12),.09,.7)
def tac(s,v=.12): add(rui(.04,900,5000)*np.exp(-t(.04)*110),s,v)
def toc(s,v=.5): add(fq(190*np.exp(-t(.16)*8)+70)*np.exp(-t(.16)*30),s,v); add(rui(.05,300,2000)*np.exp(-t(.05)*70),s,v*.5)
def passo(s,v=.12): add(rui(.09,90,700)*np.exp(-t(.09)*55),s,v)
def fone(a,b,v=.05):
    q=t(b-a); g=(np.sin(2*np.pi*6*q)>0)*((q%1.0)<.62); add((np.sin(2*np.pi*1250*q)+np.sin(2*np.pi*1600*q)*.8)*g,a,v)
def caixa(s,v=.16,p=0): add(rui(.14,700,7000)*np.exp(-t(.14)*26),s,v,p); add(fq(230*np.exp(-t(.1)*9)+90)*np.exp(-t(.1)*30),s,v*.8,p)
def bumbo(s,v=.45): add(fq(45+110*np.exp(-t(.25)*32))*np.exp(-t(.25)*13),s,v)
def prato(s,v=.05,d=.5,p=0): add(rui(d,5000,14000)*np.exp(-t(d)*7),s,v,p)
def lata(s,v=.3):
    q=t(.9)
    for f,k in ((410,1),(673,.7),(1090,.6),(1711,.35)): add(np.sin(2*np.pi*f*q)*np.exp(-q*(6+f/400)),s,v*k*.4)
    add(rui(.05,400,4000)*np.exp(-t(.05)*60),s,v)
def chuva(a,b,v,ent=.15,sai=.3):  # chuva: chiado + pingos soltos
    d=b-a; n=int(d*SR); x=rui(d,900,9000)*.55+rui(d,180,1200)*.5; g=np.zeros(n)
    for k in range(int(d*70*v)):
        i=rg.integers(0,max(1,n-900)); g[i:i+900]+=rg.uniform(.2,.9)*np.exp(-np.arange(900)/140)*np.sin(np.arange(900)*rg.uniform(.08,.3))
    x=x*.5+g*.10; e,f=int(ent*SR),int(sai*SR); x[:e]*=np.linspace(0,1,e); x[-f:]*=np.linspace(1,0,f); i=int(a*SR); add(x*(1-1.25*(1-du[i:i+n])),a,v*.62)
def trovao(s,v=.8,d=2.6):
    q=t(d); add(rui(d,28,260)*np.exp(-q*1.7)*(1+.5*np.sin(q*17)*np.exp(-q)),s,v); add(rui(.35,300,6000)*np.exp(-t(.35)*13),s,v*.45); grave(s,v*.5)
def pingo(s,v=.4):
    q=t(.22); add(np.sin(2*np.pi*(900+900*q/.22)*q)*np.exp(-q*24),s,v); add(rui(.03,1500,7000)*np.exp(-t(.03)*120),s,v*.4)
def guarda(s,v=.3): add(rui(.16,120,1500)*np.sin(np.pi*np.minimum(1,t(.16)/.05)/2)*np.exp(-t(.16)*22),s,v); tac(s+.05,v*.5)
def palmas(a,b,v=.1):
    for k in range(int((b-a)*55)): s=rg.uniform(a,b); add(rui(.05,700,4000)*np.exp(-t(.05)*90),s,v*rg.uniform(.3,1),rg.uniform(-.7,.7))
S=lambda n,o=0: I[n]+o
#MUSICA: pedacos da trilha casados com as cenas
def liso(a,b,f0,f1,v,sa=.2,en=.1):
    d=b-a; x=rui(d,f0,f1); e,z=int(en*SR),int(sa*SR); x[:e]*=np.linspace(0,1,e); x[-z:]*=np.linspace(1,0,z); add(x,a,v)
def frita(a,b,v=.05):
    liso(a,b,2500,9000,v)
    for k in range(int((b-a)*16)): add(rui(.02,2000,8000)*np.exp(-t(.02)*200),rg.uniform(a,b-.05),v*rg.uniform(1,3))
def bipe(s,v=.12): q=t(.13); add(np.sin(2*np.pi*1900*q)*np.minimum(1,q*400)*np.minimum(1,(.13-q)*200),s,v)
def grude(s,v=.12): q=t(.2); add(np.sin(2*np.pi*np.cumsum(180+700*(q/.2)**2)/SR)*np.exp(-((q-.12)/.06)**2),s,v); tac(s+.17,v*.8)
def faisca(s,v=.3):
    for k in range(7): add(rui(.05,1500,11000)*np.exp(-t(.05)*70),s+k*.06+rg.uniform(0,.03),v*rg.uniform(.4,1))
def desliga(s,v=.3): q=t(1.2); add(fq(190*np.exp(-q*2.2)+26)*np.exp(-q*1.5),s,v)
def estouro(s,v=.5,k=0): add(rui(.10,300+90*(k%5),9000)*np.exp(-t(.10)*(60+6*(k%4))),s,v,((k*7)%9-4)/9); add(fq(260*np.exp(-t(.09)*20)+90)*np.exp(-t(.09)*45),s,v*.7)
def borracha(s,v=.05): q=t(.16); add(np.sin(2*np.pi*np.cumsum(700+260*np.sin(q*70))/SR)*np.sin(np.pi*q/.16)**2,s,v)
def cocha(a,b,v=.035):
    d=b-a; q=t(d); add(rui(d,2500,7500)*(.35+.65*np.maximum(0,np.sin(q*23)*np.sin(q*9)))*np.minimum(1,q/.1)*np.minimum(1,(d-q)/.1),a,v)
def vento(a,b,v,f=700): d=b-a; q=t(d); add(rui(d,120,f)*(.75+.25*np.sin(q*2.1))*np.minimum(1,q/.12)*np.minimum(1,(d-q)/.12),a,v)
def splash(s,v=.8): add(rui(1.3,150,6500)*np.exp(-t(1.3)*4)*np.minimum(1,t(1.3)*60),s,v); add(fq(120*np.exp(-t(.5)*6)+38)*np.exp(-t(.5)*8),s,v*.8)
def bolha(s,v=.07,f=380): q=t(.09); add(np.sin(2*np.pi*np.cumsum(f*(1+q*9))/SR)*np.sin(np.pi*q/.09),s,v)
def zunido(a,b,f0,f1,v): d=b-a; q=t(d); add(fq(f0+(f1-f0)*(q/d)**2)*.25*np.minimum(1,q/.05)*np.minimum(1,(d-q)/.08),a,v); liso(a,b,min(f0,f1)*2,6000,v*.6,.1,.05)
def motor(a,b,v,sai=.4,en=.15): liso(a,b,30,420,v,sai,en); liso(a,b,300,2600,v*.35,sai,en)
def prato2(s,v=.12,k=0,p=0):
    q=t(.35); f=1500+370*(k%7)
    add((np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*2.76*q)+.3*np.sin(2*np.pi*f*5.4*q))*np.exp(-q*(16+3*(k%4)))*.5,s,v,p); add(rui(.02,2000,9000)*np.exp(-t(.02)*180),s,v*.6,p)
def crec(s,v=.10):
    for k in range(4): add(rui(.04,1800,7000)*np.exp(-t(.04)*90),s+k*.05,v*rg.uniform(.5,1))
def robo(s,L,v=.09):
    for k,f in enumerate(L): q=t(.11); add(np.sin(2*np.pi*f*q)*np.sin(np.pi*q/.11)+.3*np.sin(4*np.pi*f*q)*np.sin(np.pi*q/.11),s+k*.12,v)
P=lambda a,b,n,v: [prato2(rg.uniform(a,b),v*rg.uniform(.4,1),int(rg.integers(0,99)),rg.uniform(-.6,.6)) for _ in range(n)]
# trilha
mus(.2,S('p2',.3),S('c1',.05),.26,.1,.2); mus(0,S('c1'),S('c4',1.0),.30,.05,.12); mus(12.0,S('c6'),S('c7',1.6),.28,.4,.1); mus(8.0,S('m1'),S('m4',1.8),.30,.05,.3); mus(25.4,S('m5',.2),S('m8',2.1),.36,.2,.4)
mus(16.0,S('m9'),S('m10',1.9),.26,.1,.1); mus(43.5,S('f1'),S('f3',.1),.42,.05,.5); mus(30.0,S('f3',.1),S('f4',2.75),.24,.5,.2); mus(49.0,S('f5'),S('f6',1.0),.42,.05,.3); mus(0,S('f8'),FIM,.32,.05,.05)
# previa: foguete na parede
crec(S('p1',.02)); zunido(S('p1',0),S('p1',.33),900,240,.35); grave(S('p1',.33),1.0); splash(S('p1',.33),.55); [toc(S('p1',.45+k*.07),.35-.02*k) for k in range(12)]; motor(S('p1',.3),S('p1',.9),.35,.3); borracha(S('p1',.80),.05); [crec(S('p1',x),.12) for x in (1.25,1.7)]
liso(S('p2'),S('p2',.9),1200,8000,.10,.5); toc(S('p2',.10),.4); plim(S('p2',.42),1175,.08,.7); crec(S('p3',.08),.12); cocha(S('p4',.05),S('p4',.35),.05); borracha(S('p4',1.75),.05)
bipe(S('c1',.15),.08); plim(S('c1',.35),1319,.09,.7); [tac(S('c1',2.75+k*.17),.16) for k in range(4)]; desliga(S('c1',3.0),.09); [bipe(S('c1',3.15+k*.16),.05) for k in range(2)]
pano(S('c3',.1),.10); pano(S('c3',1.65),.10); pano(S('c4',.85),.20,.3); tac(S('c4',1.15),.3); plim(S('c4',1.2),988,.09,.8)
P(S('c6',.1),S('c6',2.7),9,.05); zunido(S('c6',.3),S('c6',2.4),160,520,.05); P(S('c7'),S('c7',2.9),4,.04)
robo(S('m1',.15),[880,1175,1568,2093]); [plim(S('m1',.5+k*.12),1568*2**(k*3/12),.05,.5) for k in range(4)]; robo(S('m1',1.6),[1568,1568]); robo(S('m2',.95),[900,700]); robo(S('m2',1.5),[600,480,380,290],.10); prato2(S('m2',.6),.08,3)
cocha(S('m3',.2),S('m3',.6),.07); pano(S('m3',.65),.12,.35); [passo(S('m3',.75+k*.12),.2) for k in range(5)]; pano(S('m3',1.35),.22,.4); robo(S('m3',1.5),[1200,900,650],.05); guarda(S('m3',1.9),.12)
crec(S('m4',1.65),.10); plim(S('m5',.35),1760,.13,.9); plim(S('m5',.43),2217,.10,.9); P(S('m6',.1),S('m6',2.6),75,.10); motor(S('m6'),S('m7',.1),.03); [pano(S('m6',.15+k*.4),.09,.25) for k in range(6)]
tac(S('m7',.5),.5); bipe(S('m7',.52),.14); toc(S('m7',.25),.5); motor(S('m7',.6),S('m8',2.1),.55,.7,.4); P(S('m7',.6),S('m7',1.8),18,.06); pano(S('m7',1.1),.2,.5); grave(S('m8',.05),.7)
[tac(S('m9',.3+k*.16),.16) for k in range(3)]; crec(S('m10',.35),.10); prato2(S('m10',1.1),.10,2); prato2(S('m10',2.15),.08,5); [borracha(S('m11',.35+k*.22),.04) for k in range(6)]; tac(S('m11',.05),.05)
trovao(S('f1',.12),.07,1.2); motor(S('f2'),S('f2',2.1),.5,.4,.1); grave(S('f2',.02),.6); pano(S('f2',.9),.09,.6)
vento(S('f3'),S('f6',.2),.10,600); toc(S('f4',.25),.7); passo(S('f4',.26),.4); grave(S('f4',2.75),.45); zunido(S('f4',2.9),S('f5',1.6),1500,420,.12); motor(S('f5',.1),S('f6',.3),.30,.15,.8)
grave(S('f6',.25),1.0); splash(S('f6',.25),.7); trovao(S('f6',.25),.5,1.6); toc(S('f6',.85),.6); P(S('f6',.95),S('f7',.3),130,.12); liso(S('f6',.95),S('f7',.2),400,3500,.12,.4,.2); P(S('f7',.3),S('f7',1.4),8,.07); vento(S('f7'),S('f8'),.10,600); [pano(S('f7',.5+k*.5),.05,.4) for k in range(4)]; grude(S('f7',2.4),.22); tac(S('f7',2.45),.3); prato2(S('f7',3.1),.10,4)
[crec(S('f8',x),.10) for x in (.05,3.75,6.35)]; robo(S('f8',3.6),[1175,1568],.06); prato2(S('f8',6.3),.08,1); plim(S('f8',1.35),1319,.07,.7); robo(S('f8',6.45),[1568,2093],.06)
for f,a,b,at,q,_ in F:
    p=slice(int(at*SR),int((at+b-a)*SR)); r=lambda z: 20*np.log10(np.sqrt((z[p]**2).mean())+1e-6); print(f,round(at,1),'voz acima do fundo',round(r(VZ)-r(L-VZ),1),end=' | ')
x=np.stack([L,R],1)[:int(FIM*SR)]; k=int(.08*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg),'dur',FIM)
