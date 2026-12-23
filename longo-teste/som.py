# Trilha e efeitos do teste (tudo sintetizado)
import numpy as np, wave
SR=48000; DUR=20.5; N=int(SR*DUR); L=np.zeros(N+SR*3); R=np.zeros(N+SR*3); rg=np.random.default_rng(3)
t=lambda d: np.arange(int(d*SR))/SR
def add(x,s,v=1,p=0):
    i=int(s*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
hz=lambda m: 440*2**((m-69)/12)
def pizz(m,d=.5):
    q=t(d); f=hz(m); return sum(np.sin(2*np.pi*f*k*q)*np.exp(-q*(7+4*k))/k**1.1 for k in range(1,7))*np.minimum(1,q*900)
def baixo(m,d=.42):
    q=t(d); f=hz(m); return (np.sin(2*np.pi*f*q)+.5*np.sin(4*np.pi*f*q)*np.exp(-q*6)+.25*np.sin(6*np.pi*f*q)*np.exp(-q*12))*np.exp(-q*4.5)*np.minimum(1,q*500)
def cel(m,d=1.6):
    q=t(d); f=hz(m); return (np.sin(2*np.pi*f*q)+.35*np.sin(2*np.pi*f*4*q)*np.exp(-q*9)+.2*np.sin(2*np.pi*f*2*q))*np.exp(-q*3.4)*np.minimum(1,q*1500)
def clar(m,d):
    q=t(d); f=hz(m)*(1+.004*np.sin(2*np.pi*5.2*q)*np.minimum(1,q*3)); ph=2*np.pi*np.cumsum(f)/SR; return (np.sin(ph)+.32*np.sin(3*ph)+.14*np.sin(5*ph))*np.minimum(1,q*28)*np.minimum(1,(d-q)*18)
def rui(d,a,b):
    n=int(d*SR); X=np.fft.rfft(rg.normal(size=n)); f=np.fft.rfftfreq(n,1/SR); X*=np.exp(-(np.log((f+1)/np.sqrt(a*b))/np.log(b/a)*1.8)**2); x=np.fft.irfft(X,n); return x/np.abs(x).max()
def freq(f): return np.sin(2*np.pi*np.cumsum(f)/SR)
vass=lambda d=.12: rui(d,3000,9000)*np.exp(-t(d)*32)
# noite
add(rui(DUR,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(DUR))),0,.035)
for s0 in np.arange(.2,19.8,.86):
    for k in range(3):
        q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045)**2,s0+k*.065,.035,.7*np.sin(s0*3))
# porta rangendo
for a,d,f0 in ((.15,.75,310),(1.75,.35,380)):
    q=t(d); f=f0+90*np.sin(q*9)+60*q/d; g=freq(f)*(.5+.5*np.sign(np.sin(2*np.pi*(38+22*np.sin(q*7))*q)))*np.sin(np.pi*q/d); add(np.convolve(g,np.ones(9)/9,'same'),a,.12,-.1)
# saco entalado
for a,d in ((3.12,.34),(3.64,.42),(4.24,.5)):
    q=t(d); f=240+520*(q/d)**2; add(freq(f)*np.sin(np.pi*q/d)*(.6+.4*np.sin(2*np.pi*55*q)),a,.15)
q=t(.22); add(freq(180+900*np.exp(-q*30))*np.exp(-q*16),4.75,.75); add(rui(.35,200,1800)*np.exp(-t(.35)*12),4.75,.35)
for i,m in enumerate((88,95,91,98,86)): add(cel(m,.5),4.83+i*.07,.07,.3)
# musica na ponta dos pes: contrabaixo andando, para no tropeco
T0=5.9; b=.625
for i,m in enumerate((38,41,44)): add(baixo(m),T0+i*b,.55,-.15); add(vass(),T0+i*b+b*.66,.08,.4)
for i,m in enumerate((74,77,80,81,None,80,77,74,73)):
    if m and i*b/2<1.9: add(pizz(m-0,.3),T0+i*b/2+(.04 if i%2 else 0),.2,.25)
TR=T0+2.05
q=t(.3); add(freq(110+90*np.exp(-q*25))*np.exp(-q*12),TR,.7); add(rui(.16,500,3000)*np.exp(-t(.16)*28),TR,.3); q=t(.24); add(freq(900+500*np.sin(np.pi*q/.24))*np.sin(np.pi*q/.24),TR+.1,.16)
for i,m in enumerate((62,63,66)): add(clar(m,.55),TR+.12,.07,(i-1)*.3)
# bebe acorda
B0=9.1
for i,(s,m) in enumerate(((.55,79),(.95,83),(1.12,86),(1.75,91),(1.87,95),(1.99,98))): add(cel(m),B0+s,.17,.2*(-1)**i)
for s,f in ((1.8,620),(2.08,760)):
    q=t(.2); add((freq(f+160*np.sin(np.pi*q/.2))+.4*freq(2*f+320*np.sin(np.pi*q/.2)))*np.sin(np.pi*q/.2)**.7,B0+s,.16)
# cara: olha pra la, olha pra ca
F0=11.7
for s,m in ((.7,50),(1.4,56)): add(pizz(m,.6),F0+s,.5); add(pizz(m+12,.4),F0+s,.22); q=t(.14); add(rui(.14,700,2600)*np.sin(np.pi*q/.14),F0+s,.1)
for i,m in enumerate((69,72,76)): add(cel(m,1.4),F0+2.05+i*.14,.13,(i-1)*.3)
q=t(.34); h=freq(np.where(q<.17,330,262)); h=np.sign(h)*.4+freq(np.where(q<.17,660,524))*.5; add(np.convolve(h,np.ones(14)/14,'same')*np.minimum(1,q*80)*np.minimum(1,(.34-q)*30),F0+3.04,.4)
q=t(.5); add(freq(170+140*np.exp(-q*5)*np.cos(q*50))*np.exp(-q*7),F0+3.76,.4)
# lua: tema com clarinete, baixo e celesta
M0=15.9; b=.474
for i,m in enumerate((38,45,43,38,36,43,41,45,38)): add(baixo(m,.5),M0+i*b,.5,-.15); add(vass(),M0+i*b+b*.64,.07,.4); [add(pizz(k,.3),M0+i*b+b*.5,.07,.35) for k in ((57,62,65) if i%4<2 else (55,60,64))]
s=0
for m,d in ((69,1),(74,.66),(77,.34),(76,1),(72,1),(74,1.32),(69,.34),(65,.66),(74,2)): add(clar(m,d*b*.96),M0+s*b,.15,.1); s+=d
for i,m in enumerate((86,89,93,98)): add(cel(m),M0+3.35+i*.11,.09,-.3+.2*i)
# sala
x=np.stack([L,R]); 
for d,g in ((.031,.16),(.047,.13),(.083,.09),(.127,.06)):
    k=int(d*SR); y=np.zeros_like(x); y[:,k:]=x[::-1,:-k]*g; x=x+y
x=x[:,:N]; x*=np.minimum(1,(DUR-np.arange(N)/SR)*2.2); x=np.tanh(x*1.1); x/=np.abs(x).max()*1.12
w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes()); print('duracao',DUR)
