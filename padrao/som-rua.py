# som do teste: vento, corda rangendo, puxao da lua (tudo sintetizado, sem creditos)
import numpy as np
import wave
sr=48000;D=5.6;t=np.arange(int(D*sr))/sr;R=np.random.default_rng(3);C=3.1;P=C+.95
def bp(x,a,b):
    f=np.fft.rfftfreq(len(x),1/sr)+1e-3;return np.fft.irfft(np.fft.rfft(x)/np.sqrt((1+(a/f)**4)*(1+(f/b)**4)),len(x))
n=lambda:R.standard_normal(len(t));o=np.zeros((len(t),2))
v=bp(n(),180,700)*(.5+.3*np.sin(t*1.7))*.5;v2=bp(n(),200,800)*(.5+.3*np.sin(t*1.3+1))*.5;o[:,0]+=v;o[:,1]+=v2
def env(a,at,de):u=t-a;return np.where(u<0,0,np.minimum(np.maximum(u,0)/at,1)*np.exp(-np.maximum(u-at,0)/de))
# acorde de misterio que cresce ate a lua aparecer
for i,f in enumerate([73.4,110,146.8,174.6,220,293.7]):
    for d in(-.35,.35):
        x=np.sin(2*np.pi*(f+d)*t+i)+.3*np.sin(4*np.pi*(f+d)*t);o[:,0 if d<0 else 1]+=x*.055*np.clip(t/2.2,0,1)**1.5*np.where(t<C,1,.45)
o+=(np.sin(2*np.pi*(46*t+3*(1-np.exp(-t/.2))))*env(1.95,.02,.6)*.7)[:,None]
for a in(.5,1.5,2.5,3.5):  # corda rangendo
    u=t-a;f=310+90*np.sin(u*9);x=np.sign(np.sin(2*np.pi*np.cumsum(f)/sr))*(np.sin(2*np.pi*23*t)>.2);o+=(bp(x,500,1800)*np.where((u>0)&(u<.4),np.sin(np.clip(u/.4,0,1)*np.pi),0)*.10)[:,None]
u=np.maximum(t-P,0);o+=(np.sin(2*np.pi*(60*u+9*(1-np.exp(-u/.08))))*env(P,.004,.28)*.9+bp(n(),300,2600)*env(P,.05,.16)*.35+np.sin(2*np.pi*(190*u+260*u*u))*env(P,.01,.12)*.25)[:,None]
o+=(bp(n(),80,420)*env(P+.62,.003,.07)*1.6)[:,None]  # pes no chao
k=np.clip(t/.05,0,1)*np.clip((D-t)/.25,0,1);o*=k[:,None];o/=abs(o).max()/.85
w=wave.open('som.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('int16').tobytes())
