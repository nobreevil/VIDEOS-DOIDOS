# Som do EP22: vozes e trilha da ElevenLabs, efeitos sintetizados
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__))); SR=48000; DUR=86; N=SR*DUR; L=np.zeros(N+SR*4); R=np.zeros(N+SR*4); rg=np.random.default_rng(5)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int(s*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
fq=lambda f: np.sin(2*np.pi*np.cumsum(f)/SR)
def le(f): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4').astype(float)
D=json.load(open('falas.json')); F=D['F']; A={n:le(n) for n in ('narra','outro','senhora','mae')}; env={}; VO=np.zeros(len(L))
def corta(x,s):  # acha o ponto mais quieto perto do corte
    a=max(0,int((s-.07)*SR)); b=min(len(x),int((s+.07)*SR)); w=480
    if b-a<w*2: return min(len(x),max(0,int(s*SR)))
    e=[np.abs(x[i:i+w]).mean() for i in range(a,b-w,w//2)]; return a+int(np.argmin(e))*(w//2)+w//2
for f,a,b,at,q,vol in F:
    x=A[f]; i=corta(x,a) if a>.05 else 0; j=corta(x,b); y=x[i:j].copy(); y/=max(.05,np.percentile(np.abs(y),99.5))/.62; k=min(len(y)//2,480); y[:k]*=np.linspace(0,1,k); y[-k:]*=np.linspace(1,0,k); at0=at+(i/SR-a)
    if q=='m':  # voz da mae pelo telefone
        X=np.fft.rfft(y); fr=np.fft.rfftfreq(len(y),1/SR); y=np.fft.irfft(X*(1/(1+(330/(fr+1))**4))*(1/(1+(fr/3600)**6)),len(y)); y*=.62/max(.05,np.percentile(np.abs(y),99.5)); y=np.tanh(y*1.3)/1.15
    if q=='o' and at<6: y=y+.22*np.concatenate([np.zeros(1300),y[:-1300]])
    add(y,at0,vol*.95); p=int(at0*SR); VO[p:p+len(y)]+=np.abs(y); e=env.setdefault(q,[0]*(DUR*24+24))
    for g in range(int(at0*24),min(len(e),int((at0+len(y)/SR)*24)+1)):
        s=int((g/24-at0)*SR); z=y[max(0,s-600):max(0,s)+1400]; e[g]=round(float(min(1,np.sqrt((z**2).mean())*4.2)),3) if len(z) else 0
leg=[]
for f,i,ls in D['L']:
    _,a,b,at,q,_=F[i]
    for w,x,y in ls: leg.append([w,round(at+x-a,3),round(at+y-a,3),q])
open('tempo.js','w').write('export default '+json.dumps({'env':env,'leg':leg},ensure_ascii=False)+';')
# trilha: a queda (62 s da musica) cai exatamente nas 22h (72 s do video)
m=le('musica'); du=np.convolve(VO,np.ones(9600)/9600,'same'); du=1-.45*np.minimum(1,du*7)
def mus(de,at,ate,v,ent,sai):
    n=int((ate-at)*SR); x=m[int(de*SR):int(de*SR)+n].copy(); n=len(x); a,b=int(ent*SR),int(sai*SR); x[:a]*=np.linspace(0,1,a); x[-b:]*=np.linspace(1,0,b); i=int(at*SR); add(x*du[i:i+n],at,v)
mus(0,0,11.4,.3,.05,.6); mus(.8,10.8,48.4,.3,.05,.3); mus(38.3,48.3,90,.42,.05,1.5)
grave=lambda s,v=.8: (add(fq(38+70*np.exp(-t(1.3)*14))*np.exp(-t(1.3)*3.2),s,v),add(rui(.5,80,900)*np.exp(-t(.5)*11),s,v*.35))
def tic(s,v=.1,f=2600): add(rui(.03,1500,7000)*np.exp(-t(.03)*160),s,v); add(np.sin(2*np.pi*f*t(.03))*np.exp(-t(.03)*180),s,v*.5)
def cora(s,v=.4):
    for d,k in ((0,1),(.2,.7)): add(fq(42+38*np.exp(-t(.25)*30))*np.exp(-t(.25)*15),s+d,v*k)
def sobe(a,b,v=.2): q=t(b-a); add(rui(b-a,300,5000)*(q/(b-a))**3,a,v)
def passo(s,v=.12): add(rui(.09,90,700)*np.exp(-t(.09)*55),s,v); add(rui(.05,1200,4000)*np.exp(-t(.05)*90),s+.05,v*.25)
def bip(s,f,v=.12,d=.12): q=t(d); add(np.sin(2*np.pi*f*q)*np.minimum(1,q*300)*np.exp(-q*14),s,v)
def pano(s,v=.06,d=.3): add(rui(d,500,3500)*np.sin(np.pi*t(d)/d),s,v)
# gancho: chiado de gravacao, impacto no "sumir"
add(rui(6.4,200,2500),0,.012); grave(0,.6); add(rui(.12,1000,6000)*np.exp(-t(.12)*30),2.4,.14); add(rui(.12,1000,6000)*np.exp(-t(.12)*30),4.25,.14); grave(5.0,.75); sobe(5.6,6.4,.14)
for s,_,_,_ in ((10.8,0,0,0),(22.05,0,0,0),(35.3,0,0,0),(48.3,0,0,0),(58.7,0,0,0)): sobe(s-.55,s,.16); grave(s,.95); tic(s,.3)
cora(2.5,.45); cora(3.3,.45); pano(9.3,.05); add(rui(3.8,900,5000)*.6,8.3,.012)
for k in range(5): q=t(.09); add(fq(3300+900*np.sin(np.pi*q/.09))*np.sin(np.pi*q/.09),8.9+k*.55+.1*(k%2),.03,.5)
bip(12.2,1320,.12,.2); bip(12.32,1760,.12,.3)
grave(14.4,.6); pano(15.0,.06,.8); pano(16.1,.09,.7); passo(17.0,.1); add(rui(4.2,60,300),14.4,.04)
q=t(1.4); add((np.sin(2*np.pi*311*q)+np.sin(2*np.pi*329*q))*np.sin(np.pi*q/1.4),20.2,.05); 
for k in range(4): bipk=.05; add(fq(1500*np.exp(-t(.07)*9)+500)*np.exp(-t(.07)*50),18.8+k*.8,bipk,.3)
for s in (22.9,23.5,24.1): passo(s,.1)
for s in (24.85,25.42,25.99,26.56): passo(s,.13)
add(rui(7.7,250,1500),24.7,.02); pano(27.0,.05); sobe(31.7,32.4,.12)
q=t(.09)
for k in range(9): add(fq(2800+700*np.sin(np.pi*q/.09))*np.sin(np.pi*q/.09),24.9+k*.8+.13*(k%3),.025,.6*(-1)**k)
# chuva do trecho da ligacao ate o fim, com o vidro abafando
c=rui(51.2,700,7000); c*=1+.12*np.sin(2*np.pi*.13*t(51.2)); c[:SR//4]*=np.linspace(0,1,SR//4); i=int(1.6*SR); c[:i]*=1.7; add(c,35.2,.03); d=t(.02)
for s in np.arange(35.3,85.9,.071): add(rui(.02,2000,8000)*np.exp(-d*220),s+rg.random()*.05,.03*rg.random(),rg.random()*1.6-.8)
q=t(3.2); add(rui(3.2,35,160)*np.exp(-q*1.2)*np.minimum(1,q*6),47.0,.5); cora(46.4,.4); cora(47.3,.45)
for k in range(4): cora(49.0+k*1.1,.3)
add(rui(.25,150,1500)*np.exp(-t(.25)*20),51.95,.3); pano(51.93,.1,.25)
tic(54.27,.22); 
for k in (0,.14): x=t(.13); add(np.sign(np.sin(2*np.pi*190*x))*np.exp(-x*6),54.81+k,.13)
grave(54.81,.4); grave(56.6,.3)
for s in np.arange(58.7+1.0,71.9,.5): tic(s,.05+.09*(s-59)/13,2200 if int(s*2)%2 else 2700)
s=59.2
while s<71.8: cora(s,.25+.3*(s-59)/13); s+=.95-.4*(s-59)/13
pano(58.8,.08,.9); pano(61.6,.07,.6); grave(60.35,.7); grave(62.3,1.0); pano(66.6,.07,.5); grave(67.2,.8); sobe(70.2,72,.3)
# 22h: tudo para, um sino so
q=t(4); add(sum(np.sin(2*np.pi*f*q)*np.exp(-q*k)/(i+1) for i,(f,k) in enumerate(((196,.9),(392,1.3),(523,1.8),(829,2.6)))),72,.32); grave(72,.9)
pano(73.1,.07,.6); pano(74.6,.06,.6)
for k in range(5): add(rui(.018,900,5000)*np.exp(-t(.018)*200),75.5+k*.045+.02*(k%2),.35)
pano(78.2,.05,.6); grave(78.6,.3); grave(85.0,.6)
x=np.stack([L,R],1)[:N]; k=int(.05*SR); x[-k:]*=np.linspace(1,0,k)[:,None]; x=np.tanh(x*1.05); w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x/np.abs(x).max()*.95*32767).astype('<i2').tobytes()); print('ok',len(leg))
