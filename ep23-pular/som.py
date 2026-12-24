# Som do EP23: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=62; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int(s*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); F=D['F']; A={n:le(n) for n in ('kleber','outro','mae','dentista')}; env={}; VO=np.zeros(len(L))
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
mus(1.5,0,10.9,.95,.05,.25); mus(12.0,10.95,28.85,.42,.02,.12); mus(2.5,33.6,41.6,1.15,.3,.1); mus(46.0,41.6,51.45,.42,.03,.06); mus(56.0,55.3,61.0,.42,.03,.05)
grave=lambda s,v=.8: (add(fq(38+70*np.exp(-t(1.3)*14))*np.exp(-t(1.3)*3.2),s,v),add(rui(.5,80,900)*np.exp(-t(.5)*11),s,v*.35))
def cora(s,v=.4):
    for d,k in ((0,1),(.2,.7)): add(fq(42+38*np.exp(-t(.25)*30))*np.exp(-t(.25)*15),s+d,v*k)
def pano(s,v=.06,d=.3): add(rui(d,500,3500)*np.sin(np.pi*t(d)/d),s,v)
def plim(s,f,v=.12,d=.5): q=t(d); add((np.sin(2*np.pi*f*q)+.4*np.sin(2*np.pi*2.01*f*q))*np.minimum(1,q*300)*np.exp(-q*7),s,v)
def botao(s): add(rui(.05,300,3000)*np.exp(-t(.05)*70),s,.5); add(fq(150*np.exp(-t(.12)*12)+60)*np.exp(-t(.12)*22),s,.5); plim(s+.02,880,.14,.18); plim(s+.1,1320,.14,.3)   # sempre o mesmo som de PULAR
def pula(s): q=t(.42); add(rui(.42,300,4500)*np.sin(np.pi*q/.42)**2,s-.2,.2); add(fq(320+900*q/.42)*np.sin(np.pi*q/.42)**2,s-.2,.07)   # a piscada
def broca(a,b,v=.05,mod=0):
    q=t(b-a); f=2650+180*np.sin(2*np.pi*.7*q)+(500*np.sin(2*np.pi*2.3*q) if mod else 0); x=np.tanh(1.6*fq(f))+.5*fq(f*1.5)+.5*rui(b-a,3000,9000); n=int(.12*SR); x[:n]*=np.linspace(0,1,n); x[-n:]*=np.linspace(1,0,n); add(x,a,v)
def prato(s,v=.08,f=2100,p=0): q=t(.3); add((np.sin(2*np.pi*f*q)+.6*np.sin(2*np.pi*f*1.52*q)+.3*np.sin(2*np.pi*f*2.3*q))*np.exp(-q*22),s,v,p)
def tac(s,v=.12): add(rui(.04,900,5000)*np.exp(-t(.04)*110),s,v)
def gota(s,v=.07): q=t(.12); add(fq(700+900*q/.12)*np.exp(-q*30),s,v)
# consultorio
broca(0,1.5,.055,1); broca(1.5,5.25,.028); cora(.3,.5); cora(2.2,.35); cora(3.6,.4); cora(4.5,.4)
# cozinha: pingo, mosca
for k in range(8): gota(5.6+k*.7)
q=t(3.0); add(np.sign(fq(190+30*np.sin(2*np.pi*3*q)))*np.sin(np.pi*q/3)*.5,5.4,.012,.5)
botao(10.65); pula(10.95)
add(rui(2.4,1200,7000),10.98,.035)
for k in range(13): prato(11.1+k*.17,.045,1800+170*(k%5),.5*(-1)**k)
pula(13.4); plim(13.75,1568,.08,.9); plim(13.9,2093,.07,.9)
# trabalho, fila, dentista
for a,b in ((16.8,17.05),(19.4,19.65),(22.05,22.3)): botao(a); pula(b); plim(b+.12,1047,.09,.6); plim(b+.2,1319,.09,.6); plim(b+.28,1568,.09,.9)
for k in range(5): tac(15.85+k*.2,.05)
broca(20.8,22.2,.03)
# mae
botao(25.05); pula(25.3); pula(28.8); grave(28.8,.35)
def piano(s,f,v=.1): q=t(2.2); add(sum(np.sin(2*np.pi*f*h*q)*np.exp(-q*(1.3+h*.8))/h**1.4 for h in (1,2,3,4))*np.minimum(1,q*200),s,v)
for s,f in ((30.2,220),(30.2,261.6),(31.0,329.6),(32.0,196),(32.0,233.1),(32.8,293.7)): piano(s,f)
for k in range(3): add(rui(.09,90,700)*np.exp(-t(.09)*55),32.15+k*.48,.12)
# perde o controle: pisca sem botao nenhum
for s,k in ((35.5,.8),(36.7,.8),(37.8,.45)): pula(s); grave(s,k)
for s in np.arange(33.9,40,.62): cora(s,.35)
broca(37.85,40.0,.035,1)
for k in range(3): add(np.sign(fq(np.full(int(.16*SR),62.)))*np.sin(np.pi*t(.16)/.16),40.2+k*.24,.12)
plim(40.25,1047,.1,.4); plim(40.4,1319,.1,.5); tac(41.45,.3)
# praia: mar e gaivota
def mar(a,b,v=.05): q=t(b-a); add(rui(b-a,250,4000)*(.55+.45*np.sin(2*np.pi*.22*q)),a,v)
mar(41.6,49.75); mar(55.3,61.0)
def gaiv(s,v=.03,p=0):
    for k in range(3): q=t(.22); add(fq(1500-500*q/.22+120*np.sin(2*np.pi*22*q))*np.sin(np.pi*q/.22),s+k*.27,v,p)
gaiv(41.7,.03,-.5); gaiv(47.0,.03,.6); gaiv(55.4,.03,-.4); plim(43.6,880,.06,.4)
grave(49.75,.6); cora(50.4,.45); cora(51.0,.45); pula(51.5); grave(51.5,.4)
broca(51.5,55.25,.022); broca(54.95,55.28,.09,1)
botao(60.54); pula(60.86); grave(60.84,.6)
x=np.stack([L,R],1)[:int(61.4*SR)]; k=int(.05*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg))
