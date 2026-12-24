# Som do EP24: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=72; OFF=0; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); F=D['F']; A={n:le(n) for n in ('kleber','kleber2','mae')}; env={}; VO=np.zeros(len(L))
def corta(x,s):  # acha o ponto mais quieto perto do corte
    a=max(0,int((s-.07)*SR)); b=min(len(x),int((s+.07)*SR)); w=480
    if b-a<w*2: return min(len(x),max(0,int(s*SR)))
    e=[np.abs(x[i:i+w]).mean() for i in range(a,b-w,w//2)]; return a+int(np.argmin(e))*(w//2)+w//2
for f,a,b,at,q,vol in F:
    x=A[f]; i=corta(x,a) if a>.05 else 0; j=corta(x,b); y=x[i:j].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.62; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at0=at+(i/SR-a)
    add(y,at0,vol*.95); p=int(at0*SR); VO[p:p+len(y)]+=np.abs(y); e=env.setdefault(q,[0]*(DUR*24+24))
    for g in range(int(at0*24),min(len(e),int((at0+len(y)/SR)*24)+1)):
        s=int((g/24-at0)*SR); z=y[max(0,s-600):max(0,s)+1400]; e[g]=round(float(min(1,np.sqrt((z**2).mean())*4.2)),3) if len(z) else 0
leg=[]
for f,i,ls in D['L']:
    _,a,b,at,q,_=F[i]
    for w,x,y in ls: leg.append([w,round(at+x-a,3),round(at+y-a,3),q])
open('tempo.js','w').write('export default '+json.dumps({'env':env,'leg':leg},ensure_ascii=False)+';')
open("vo.tmp","w").close(); os.remove("vo.tmp")
m=le('musica'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7)
def mus(de,at,ate,v,ent,sai):
    n=int((ate-at)*SR); x=m[int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); add(x*du[i:i+n],at,v)
mus(0.2,0,8.55,1.7,.05,.2); mus(12.1,8.5,23.05,.45,.02,.1); mus(24.0,23.05,35.7,.45,.05,.1); mus(43.2,47.0,61.5,.6,.6,.15); mus(60.0,63.55,70.9,.4,.05,.1)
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
# mae na porta
nasce(.25); cai(5.45); cora(6.6,.4); cora(7.3,.45); cora(8.0,.45)
toc(8.5,.25); nasce(9.0); cai(10.5); pano(11.3,.1); add(rui(.1,90,900)*np.exp(-t(.1)*30),11.4,.35)
def bateria(a,b,v=1):
    i=0
    while a+i*.115<b:
        x=a+i*.115; (bumbo(x,.42*v) if i%4 in (0,3) else caixa(x,.17*v,.4*(-1)**i)); prato(x,.03*v,.12); i+=1
        if i%8==0: prato(x,.09*v,.7)
bateria(13.2,13.45,.8); bateria(13.43,16.5,.3); bateria(16.5,18.25,.2); nasce(15.25)
pano(18.3,.05); nasce(19.8); pano(21.15,.09); add(rui(.15,90,900)*np.exp(-t(.15)*24),21.4,.4); grave(21.4,.3)
OFF=4.0  # daqui em diante os tempos sao os da primeira versao
plim(21.75,1568,.09,.8); plim(21.83,2093,.07,.8)
for k in range(3): toc(23.65+k*.19,.6)
pano(24.15,.12,.45); add(rui(.25,60,600)*np.exp(-t(.25)*14),24.78,.7); toc(24.8,.5)
for k in range(7): passo(25.5+k*.36,.14)
for k in range(4): pano(25.6+k*.6,.05,.25)
fone(27.9,31.6)
# chave, porta, balde
for k in range(4): plim(31.72+k*.09,2600+300*(k%2),.05,.12)
tac(32.1,.3); add(np.sign(fq(150+60*np.sin(2*np.pi*3*t(.6))))*np.sin(np.pi*t(.6)/.6)*.3,32.25,.035); passo(32.7,.2); passo(33.0,.2)
pano(33.0,.12); lata(33.36,.55); lata(35.75,.12)
cora(38.2,.3); cora(40.1,.3); cora(41.7,.4); cora(42.4,.4)
pano(42.2,.06,.5); nasce(44.95); cai(46.5)
fone(48.75,50.35,.022); tac(50.35,.2); [sobe(50.55+k*.16,k*2) for k in range(4)]
lata(51.8,.1); pano(51.75,.05,.5)
for k in range(9): sobe(55.05+k*.2,k*1.5)
toc(59.4,.4); cai(59.95); grave(59.55,.5); lata(60.95,.6)
lata(61.75,.1); nasce(62.45); plim(66.3,1175,.12,.7); plim(66.38,1568,.12,.9)
x=np.stack([L,R],1)[:int(70.9*SR)]; k=int(.08*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg))
