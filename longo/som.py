# Som do video longo: vozes e musicas da ElevenLabs (pasta audio), efeitos sintetizados aqui
import numpy as np, wave, json, subprocess, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR=48000; DUR=537.55; OFF=0; N=int(SR*DUR); L=np.zeros(N+SR*3); R=np.zeros(N+SR*3); rg=np.random.default_rng(3)
t=lambda d: np.arange(int(d*SR))/SR
MAPA=1
def novo(x): return x+(21 if x>=460.75 else 19.5 if x>=395.35 else 11 if x>=379.35 else 10.5 if x>=370.15 else 2.5 if x>=363.15 else 0)
def novo2(x): return x+(15.75 if x>=414.85 else 12.5 if x>=406.35 else 6.5 if x>=319.95 else 4.25 if x>=316.65 else 0)
def add(x,s,v=1,p=0):
    s=s if MAPA==2 else novo2(novo(s) if MAPA else s)
    i=int((s+OFF)*SR); n=min(len(x),len(L)-i); L[i:i+n]+=x[:n]*v*min(1,1-p); R[i:i+n]+=x[:n]*v*min(1,1+p)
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
add(rui(21.1,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(21.1))),0,.035)
for s0 in np.arange(.2,20.6,.86):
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
T0=5.9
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
q=t(.34); h=freq(np.where(q<.17,330,262)); h=np.sign(h)*.4+freq(np.where(q<.17,660,524))*.5; add(np.convolve(h,np.ones(14)/14,'same')*np.minimum(1,q*80)*np.minimum(1,(.34-q)*30),F0+3.04,.4)
q=t(.5); add(freq(170+140*np.exp(-q*5)*np.cos(q*50))*np.exp(-q*7),F0+3.76,.4)
# passos: calcanhar e ponta, sincronizados com a passada
def passo(s,v=.12,lo=90,hi=700): add(rui(.09,lo,hi)*np.exp(-t(.09)*55),s,v); add(rui(.05,1200,4000)*np.exp(-t(.05)*90),s+.05,v*.25)
for k in range(4): passo(5.95+k*.625,.13)
for k in range(9): passo(15.95+k*.526,.12,200,1500)
# casa: ferramentas na bolsa, porta, pao, lata, cofre
def metal(s,v=.1,f=1900):
    q=t(.5); add(sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*(9+5*i))/(i+1) for i,r in enumerate((1,1.47,2.09,2.56,3.3))),s,v,.2)
def bate(s,v=.2,f=95): q=t(.25); add(freq(f+60*np.exp(-q*40))*np.exp(-q*18),s,v); add(rui(.12,200,2200)*np.exp(-t(.12)*40),s,v*.6)
N5=21.1; metal(N5+.35,.07,1700); metal(N5+1.95,.05,2300)
bate(N5+8.68,.12)
for k in (.03,.25,.46,.67,.9): passo(N5+k,.05,250,2200)          # Kleber de pe no chao
for k in (2.92,3.3,3.41,3.77): passo(N5+k,.10)                   # pai contorna a mesa
for k in (.15,.49,.83,1.16): passo(28.0+k,.10)                   # pai vai embora
D5=32.75; add(rui(.3,1500,8000)*np.exp(-t(.3)*14),D5+.37,.14); bate(D5+.39,.10,130)
for k,f in ((.46,3900),(.60,4400),(.72,4100),(.86,4700),(.95,4300),(1.05,4500)): metal(D5+k,.05,f)
M5=30.1; bate(M5+.12,.22); [passo(M5+k,.12) for k in (.52,.83,1.15,1.46)]; [passo(M5+k,.05,250,2200) for k in (.63,.85,1.07,1.29)]; add(rui(.35,1800,7000)*np.sin(np.pi*t(.35)/.35),M5+2.05,.10)
for s0,f in ((.0,2600),(1.3,3100),(2.35,2850),(3.1,3300)):   # passarinho da manha
    q=t(.16); add(freq(f+500*np.sin(2*np.pi*14*q))*np.sin(np.pi*q/.16),M5+s0+.5,.022,-.5); add(freq(f*1.1+400*np.sin(2*np.pi*11*q))*np.sin(np.pi*q/.16),M5+s0+.72,.018,-.5)
metal(M5+4.63,.05,1250); add(rui(.25,900,5000)*np.sin(np.pi*t(.25)/.25),M5+5.55,.09); metal(M5+6.4,.09,980); bate(M5+6.42,.06,140)
CLQ=[48.75,49.5,50.25,51.0]
for i,s0 in enumerate(CLQ):
    for k in range(9): add(rui(.012,2500,8000)*np.exp(-t(.012)*250),s0-.42+k*.045,.055)
    metal(s0,.16,1500-60*i); bate(s0,.3,120); add(cel((74,77,81,86)[i],1.6),s0+.01,.10)
for k in range(5):   # no fim ele continua girando, baixinho
    for j in range(7): add(rui(.012,2500,8000)*np.exp(-t(.012)*250),54.6+k*.95+j*.05,.018)
    bate(54.95+k*.95,.06,120)
# ---- parte 3
def range_(s0,d,f0,v):
    q=t(d); f=f0+80*np.sin(q*8)+50*q/d; g=freq(f)*(.5+.5*np.sign(np.sin(2*np.pi*(34+20*np.sin(q*6))*q)))*np.sin(np.pi*q/d); add(np.convolve(g,np.ones(9)/9,'same'),s0,v)
def tilinta(s0,v=.05):
    for j,f in enumerate((3900,4700,5300)): metal(s0+j*.045,v*(1-.2*j),f)
for k in range(4): passo(59.75+k*.96,.05,90,500)
passo(63.4,.10); passo(64.85,.08,300,1800); passo(65.85,.06,250,2200); passo(66.8,.05,400,2400); range_(67.62,.62,290,.30); bate(67.62,.08,120)
for m,s0 in ((62,68.0),(61,68.28),(60,68.6)): add(pizz(m,.5),s0,.16)
for k in range(9):   # louca: agua e esponja
    q=t(.22); add(rui(.22,500,3500)*np.sin(np.pi*q/.22),70.3+k*.32,.05); add(freq(700+500*rg.random()+900*t(.07))*np.sin(np.pi*t(.07)/.07),70.42+k*.32,.05)
for s0 in (70.6,71.7,72.6): metal(s0,.05,2700)
add(rui(31.9,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(31.9))),73.2,.03)
for s0 in np.arange(73.5,104.6,.86):
    for k in range(3): q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045)**2,s0+k*.065,.028,.7*np.sin(s0*3))
for k in range(4): passo(74.0+k*.62,.06)
for s0 in (77.95,78.17,78.39): bate(s0,.42,150); add(rui(.05,600,2600)*np.exp(-t(.05)*80),s0,.22)
add(cel(86,.8),78.5,.09); add(cel(93,.8),78.6,.07)
q=t(.3); add(freq(190+60*np.sin(2*np.pi*13*q))*np.exp(-q*9),83.3,.10); add(rui(.3,1500,7000)*np.sin(np.pi*t(.3)/.3),83.35,.08); bate(83.86,.14,130)
add(rui(.28,1200,6000)*np.sin(np.pi*t(.28)/.28),87.6,.12); bate(88.3,.26,75); add(rui(.4,1500,6500)*np.exp(-t(.4)*9),88.3,.10)
range_(93.1,.9,360,.06); range_(93.25,.8,320,.045); bate(94.15,.09,150)
for k in range(4): passo(97.75+k*.36,.05,150,1500); add(rui(.12,2000,7000)*np.exp(-t(.12)*25),97.75+k*.36,.04)
OFF=5.0
q=t(.16); add(freq(500+900*q/.16)*np.sin(np.pi*q/.16),94.66,.14); bate(95.15,.06,300); add(cel(84,1.2),95.62,.09); add(cel(91,1.2),95.72,.08)
OFF=7.0
# praca: passarinhos, agua da fonte, pombos, algema
add(rui(24.7,900,5000)*(.8+.2*np.sin(2*np.pi*.7*t(24.7))),98.1,.018,-.4)
for s0 in np.arange(98.3,122,1.15):
    f=2600+500*rg.random(); q=t(.15)
    for k in range(2): add(freq(f+450*np.sin(2*np.pi*13*q))*np.sin(np.pi*q/.15),s0+k*.2,.018,.6*np.sin(s0*5))
for k in range(9): add(rui(.06,700,4000)*np.exp(-t(.06)*45),98.62+k*.083,.06,-.3)
for k in range(5): passo(98.3+k*.62,.08)
for k in range(5): tilinta(98.3+k*.57,.03)
add(rui(.05,1500,6000)*np.exp(-t(.05)*60),99.72,.08)
for s0 in (101.35,101.95,102.6,104.6,105.3,108.2,108.7): tilinta(s0,.045)
add(rui(.05,1500,6000)*np.exp(-t(.05)*60),106.95,.07)
OFF=12.6
for s0 in np.r_[np.arange(104.55,105.6,.14),np.arange(106.2,106.95,.12)]: add(rui(.03,2500,8000)*np.exp(-t(.03)*110),s0,.07)
for i,s0 in enumerate((105.7,107.0)):
    metal(s0,.20,1900-120*i); bate(s0,.30,140); add(cel((81,86)[i],1.4),s0+.01,.12); tilinta(s0+.12,.07)
metal(107.42,.16,1300); tilinta(107.46,.10); tilinta(107.6,.06)
for k in range(3): passo(108.1+(k+1)*.419,.10,150,1500)
for k in range(6): add(rui(.16,1400,7000)*np.sin(np.pi*t(.16)/.16)**.5,113.98+k*.507,.13*.72**k,.2)
add(rui(.05,800,4000)*np.exp(-t(.05)*60),114.82,.10); add(rui(.05,800,4000)*np.exp(-t(.05)*60),115.1,.05)
for s0 in (115.75,): q=t(.5); add(freq(330+60*np.sin(2*np.pi*3*q)+25*np.sin(2*np.pi*24*q))*np.sin(np.pi*q/.5),s0,.07,.2)
OFF=0
# ---- parte 4: escola
def chia(s0,d,v,f=900): q=t(d); add(freq(f+260*np.sin(q*31)+500*q)*np.sin(np.pi*q/d)*(.6+.4*np.sin(2*np.pi*47*q)),s0,v)
E=129.8
for a,b in ((-.1,.75),(.95,1.75),(1.95,2.8),(3.0,3.85),(4.05,4.95)):
    chia(E+max(a,.02)+.04,.26,.045,760+90*a); passo(E+max(a,.02)+.18,.13); passo(E+b-.2,.13); passo(E+max(a,.02)+.3,.05,250,2200); passo(E+b-.32,.05,250,2200)
add(rui(9.6,150,900),150.6,.02); add(rui(7,250,1600)*(.5+.5*np.abs(np.sin(2*np.pi*1.3*t(7))))*np.interp(t(7),[0,.3,5,6.6,7],[0,1,1,.15,0]),E,.022)
bate(137.0,.05,170); add(rui(.2,1500,6000)*np.sin(np.pi*t(.2)/.2),136.95,.05)
q=t(.16); add(freq(210-90*q/.16+60*np.sin(2*np.pi*18*q))*np.sin(np.pi*q/.16),139.6,.30); add(rui(.05,500,2500)*np.exp(-t(.05)*60),139.72,.12)
for k in np.arange(151.0,160.2,1.0): add(rui(.02,1800,6000)*np.exp(-t(.02)*200),k,.28 if k<155.5 else .1); add(freq(1500*np.ones(int(.03*SR)))*np.exp(-t(.03)*120),k,.16 if k<155.5 else .05); add(freq(420*np.ones(int(.05*SR)))*np.exp(-t(.05)*70),k,.13 if k<155.5 else .04)
for k in range(6): add(rui(.02,3000,9000)*np.exp(-t(.02)*220),152.25+k*.006,.3)   # todos piscam juntos
for a,d in ((153.55,.5),(154.25,.5),(154.9,.35)): q=t(d); add(rui(d,350,2600)*np.sin(np.pi*q/d)**.6*(.65+.35*np.sin(2*np.pi*29*q)),a,.32,.2); chia(a+.05,d*.8,.02,420)
for k in range(12):
    s0=155.5+.12+k*.34; add(rui(.07,700,5200)*np.exp(-t(.07)*62),s0,.6); add(rui(.12,400,1800)*np.exp(-t(.12)*34),s0+.012,.2)
# ---- partes 5 a 7
def grilo(a,b,v=.026):
    for s0 in np.arange(a,b,.86):
        for k in range(3): q=t(.045); add(np.sin(2*np.pi*4300*q)*np.sin(np.pi*q/.045)**2,s0+k*.065,v,.7*np.sin(s0*3))
def ar(a,b,v=.03): add(rui(b-a,120,500)*(.6+.4*np.sin(2*np.pi*.11*t(b-a)))*np.interp(t(b-a),[0,.3,b-a-.3,b-a],[0,1,1,0]),a,v)
def cor(s0,v=.4):
    for d,w in ((0,1),(.2,.7)): q=t(.22); add(freq(48+34*np.exp(-q*30))*np.exp(-q*16),s0+d,v*w)
def clique(s0,v=1): metal(s0,.13*v,1500); bate(s0,.22*v,150); add(rui(.02,2500,8000)*np.exp(-t(.02)*200),s0,.12*v)
def papel(s0,d,v=.1): q=t(d); add(rui(d,1500,8000)*np.sin(np.pi*q/d)*(.5+.5*np.abs(np.sin(2*np.pi*9*q))),s0,v)
def impacto(s0,v=.6): q=t(1.1); add(freq(52+70*np.exp(-q*22))*np.exp(-q*4),s0,v); add(rui(.4,150,2500)*np.exp(-t(.4)*14),s0,v*.35)
VI=160.3; ar(VI,175.6); grilo(VI+.2,175.4)
for k in range(13): passo(VI+.25+k*.395,.12); 
for k in range(9): passo(VI+.4+k*.303,.03,500,2500)
for k in range(5): passo(165.6+k*.36,.13)
papel(166.95,.3,.05); metal(167.3,.05,820); [passo(168.75+k*.4,.12) for k in range(2)]
for k in range(8): add(rui(.02,2500,8000)*np.exp(-t(.02)*180),169.6+k*.17+.03*(k%3),.07); metal(169.62+k*.17,.018,2900)
clique(171.05,1.2); range_(171.4,.6,300,.09); [passo(172.3+k*.38,.10) for k in range(4)]
impacto(174.0,.5); cor(174.35,.45); cor(175.0,.5); [passo(175.1+k*.15,.08,300,2500) for k in range(4)]
HA=175.6; ar(HA,193,.022); grilo(HA+.2,192.5,.014)
for a,d in ((.35,.4),(.95,.45)): q=t(d); add(rui(d,200,1500)*np.sin(np.pi*q/d)**.6*(.6+.4*np.sin(2*np.pi*33*q)),HA+a,.22)
for k in range(5): add(rui(.015,2500,8000)*np.exp(-t(.015)*220),HA+1.6+k*.11,.08)
clique(HA+2.12,1.1); range_(HA+2.35,.5,240,.12); bate(HA+2.85,.12,180); papel(HA+4.35,.5,.14)
papel(180.7,.35,.08); papel(182.3,.25,.04); papel(184.6,.25,.05); cor(183.2,.3); cor(184.4,.35); cor(185.6,.45); cor(186.5,.5)
FL=187.3
for i in range(5): impacto(FL+i*.42,.55+.06*i); add(rui(.1,1500,8000)*np.exp(-t(.1)*30),FL+i*.42,.15)
cor(189.75,.35); cor(190.7,.35); cor(191.5,.4)
for k in range(4): metal(191.72+k*.07,.05,3600+300*k)
clique(192.0,1.2); range_(192.2,.7,330,.16); cor(192.35,.6)
def passaro(a,b):
    for s0 in np.arange(a,b,1.35):
        f=2600+500*rg.random()
        for k in range(2): q=t(.16); add(freq(f+500*np.sin(2*np.pi*14*q))*np.sin(np.pi*q/.16),s0+k*.22,.02,-.5)
passaro(193.3,199.4); metal(193.1,.04,2700); bate(193.12,.06,240); [passo(196.0+k*.35,.06) for k in range(2)]
for k in range(3): passo(199.75+k*.5,.08)
q=t(.5); add(rui(.5,500,3500)*np.sin(np.pi*q/.5)**.5,201.2,.07); metal(201.25,.02,2600)
for n in range(8): add(rui(.3,200,3000)*np.sin(np.pi*t(.3)/.3),202.25+n*.41,.09); add(cel((74,77,81,86)[n%4],.7),202.35+n*.41,.06); (passaro(202.8+(n-1)*.41,202.81+(n-1)*.41) if n%2 else None)
ar(205.6,223.1,.022); grilo(205.8,222.8,.014)
for a in (205.9,206.5,207.3,208.0): metal(a,.05,1700); bate(a+.02,.05,200)
papel(210.0,.9,.08); bate(211.1,.12,120); cor(211.4,.22); cor(213.0,.25); cor(215.1,.28)
[passo(218.85+k*.35,.11) for k in range(5)]; range_(218.72,.45,310,.08); range_(220.65,.4,360,.08); bate(221.08,.22,100)
passaro(223.3,233.4); add(rui(10.5,300,1500)*np.interp(t(10.5),[0,.4,10,10.5],[0,1,1,0]),223.1,.012)
for k in range(8): passo(223.2+k*.345,.11)
[passo(226.95+k*.4,.10) for k in range(3)]; impacto(229.3,.28)
ar(233.6,266.5,.028); grilo(233.8,266,.022)
for a in (234.2,235.1,236.0): metal(a,.02,2500)
papel(234.0,.3,.05); papel(237.0,.3,.05)
for k in range(3): add(freq(np.full(int(.09*SR),697.+110*k))*.5+freq(np.full(int(.09*SR),1336.))*.5,238.42+k*.08,.03)
for a in (238.85,): q=t(.55); add((np.sin(2*np.pi*425*q))*np.minimum(1,q*60)*np.minimum(1,(.55-q)*60),a,.05,.3)
cor(241.95,.25); cor(246.9,.3); metal(250.28,.06,2400); bate(250.3,.05,260); metal(251.88,.06,2500); bate(251.9,.05,260); metal(252.4,.03,3300)
for a in (253.5,254.3,255.05,256.0,257.2,258.3): cor(a,.32)
for k in range(3): q=t(.16); add(np.sin(2*np.pi*425*q)*np.minimum(1,q*80)*np.minimum(1,(.16-q)*80),259.0+k*.32,.05,.3)
clique(259.95,.35)
# ---- partes 8 a 11
def discos(ss,v=1):
    for i,s0 in enumerate(ss):
        for k in range(9): add(rui(.012,2500,8000)*np.exp(-t(.012)*250),s0-.42+k*.045,.055*v)
        metal(s0,.16*v,1500-60*i); bate(s0,.3*v,120); add(cel((74,77,81,86)[i%4],1.6),s0+.01,.10*v)
def passos(a,b,d,v=.09,lo=90,hi=700): [passo(k,v,lo,hi) for k in np.arange(a,b,d)]
def raspa(s0,d,v,a=120,b=900): q=t(d); add(rui(d,a,b)*np.minimum(1,q*12)*np.minimum(1,(d-q)*8)*(.6+.4*np.sin(2*np.pi*23*q)),s0,v)
def choro(a,b,v=.12):   # choro sintetizado: "ue" com vibrato, folego entre um e outro
    s0=a
    while s0<b:
        d=min(.86,b-s0); q=t(d)
        if d>.15:
            f=(390+130*np.sin(np.pi*np.minimum(1,q/.62)))*(1+.022*np.sin(2*np.pi*7.5*q)); ph=2*np.pi*np.cumsum(f)/SR; g=sum(np.sin(k*ph)*w for k,w in ((1,.6),(2,1),(3,.75),(4,.35),(5,.22),(6,.1))); g=np.tanh(g*.8); add(g*np.minimum(1,q*14)*np.minimum(1,(d-q)*9)*(.8+.2*np.sin(2*np.pi*7.5*q)),s0,v,-.2)
        q=t(.2); add(rui(.2,900,4000)*np.sin(np.pi*q/.2),s0+.95,v*.25,-.2); s0+=1.21
def gluglu(s0,f=620,v=.09):
    q=t(.22); add((freq(f+160*np.sin(np.pi*q/.22))+.4*freq(2*f+320*np.sin(np.pi*q/.22)))*np.sin(np.pi*q/.22)**.7,s0,v)
ar(266.5,278.8,.026); grilo(266.7,271.2,.012); grilo(271.4,278.7,.026); papel(269.0,.3,.05); papel(270.7,.35,.05)
raspa(271.75,.7,.10,300,2500); bate(272.55,.10,150); impacto(273.42,.3); add(rui(.35,1200,6000)*np.exp(-t(.35)*9),273.42,.12); passos(274.05,274.9,.4,.06,900,5000)
for k in np.arange(275.0,277.2,.23): metal(k,.03,2800+500*np.sin(k*9)); add(rui(.02,2500,8000)*np.exp(-t(.02)*180),k+.07,.06)
clique(277.36,1.0); metal(277.45,.08,1300); range_(278.45,.75,280,.13)
ar(278.8,307.8,.032); passos(278.95,281.9,.5,.08); passos(284.4,286.9,.42,.09)
raspa(288.75,.2,.22,900,5000); clique(288.95,1.1); range_(289.75,1.2,250,.14); passos(290.6,292.4,.45,.07)
cor(293.6,.2); cor(295.3,.25); cor(298.5,.3)
q=t(.12); add(np.sin(2*np.pi*1250*q)*np.sin(np.pi*q/.12),302.4,.06); passos(305.62,307.7,.33,.17,120,1400)
passaro(307.9,310.7); passos(307.85,310.8,.218,.12,150,1600)
passaro(311.0,355.0); add(rui(5,300,1500),310.8,.008); add(rui(.35,400,3000)*np.sin(np.pi*t(.35)/.35),311.25,.10); raspa(311.35,.3,.07,500,2500); bate(311.83,.5,80); raspa(311.86,.25,.05,300,2000); passos(312.9,313.8,.42,.09)
for k in (328.6,329.0,329.4): bate(k,.6,110); add(rui(.08,300,1500)*np.exp(-t(.08)*50),k,.3)
passos(335.0,335.9,.4,.07); passos(337.5,338.2,.35,.05); clique(342.3,.9); range_(342.35,.85,230,.11); passos(342.45,343.2,.4,.07)
cor(345.0,.28); papel(346.4,.25,.05); cor(349.4,.3); papel(349.65,.6,.10); papel(350.55,.2,.08); passos(355.6,356.0,.3,.02)
ar(360.0,363.2,.03); raspa(360.25,.5,.20,300,2500); clique(360.72,1.1); impacto(360.75,.3); passos(361.15,363.2,.42,.10)
ar(365.3,372.8,.030); grilo(365.4,372.7,.022); passos(365.35,367.6,.46,.10); metal(365.8,.03,1700); metal(366.7,.03,2100); choro(367.05,370.1,.07)
for k in (370.32,370.62,370.92): bate(k,.45,120)
raspa(372.95,.3,.18,900,5000); clique(373.25,1.1); range_(373.4,.7,260,.12)
ar(374.2,379.4,.028); grilo(374.3,379.3,.008); gluglu(375.6,600,.06); gluglu(377.0,640,.04)
ar(379.4,386.8,.035); grilo(379.5,386.7,.02); passos(379.45,380.5,.45,.10); bate(380.85,.10,170); gluglu(381.2,680,.08); papel(382.0,.4,.08); papel(382.9,.35,.07); bate(383.3,.10,200)
for a0,d0 in ((383.8,.45),(384.35,.5)):
    q=t(d0); add(freq(240+520*(q/d0)**2)*np.sin(np.pi*q/d0)*(.6+.4*np.sin(2*np.pi*55*q)),a0,.13)
q=t(.22); add(freq(180+900*np.exp(-q*30))*np.exp(-q*16),384.98,.55)
q=t(.3); add(freq(110+90*np.exp(-q*25))*np.exp(-q*12),385.9,.55); add(rui(.16,500,3000)*np.exp(-t(.16)*28),385.9,.25); gluglu(386.05,700,.08)
passaro(387.0,389.3); ar(389.5,392.3,.028); passos(389.5,390.2,.38,.11); cor(390.1,.28); passaro(392.4,408.0)
raspa(402.6,.2,.04,800,4000); papel(405.35,.5,.16); papel(405.7,.25,.10); passos(406.6,408.1,.45,.09)
passaro(408.4,414.8); ar(415.0,428.6,.035); grilo(415.2,428.4)
q=t(.55); f=620+260*np.sin(np.pi*q/.55)-120*q/.55; add((freq(f)+.5*freq(2*f)+.3*freq(3*f))*np.sin(np.pi*q/.55)**.8,415.5,.05,.4)   # miau
passos(424.6,426.6,.5,.04)
for k in np.arange(424.7,428.2,.29): metal(k,.025,2700+400*np.sin(k*9)); add(rui(.02,2500,8000)*np.exp(-t(.02)*180),k+.07,.05)
passos(425.7,427.3,.33,.05,150,1500); passaro(428.8,439.1)
ar(439.3,444.9,.028); grilo(439.5,444.8,.010); choro(439.4,442.3,.09); discos((442.3,443.05)); gluglu(443.3,620,.05)
passaro(445.1,474.0); raspa(466.4,.4,.04,600,3000); add(rui(.4,400,3000)*np.sin(np.pi*t(.4)/.4),467.2,.10); bate(467.3,.10,90); add(rui(.3,400,3000)*np.sin(np.pi*t(.3)/.3),469.0,.05)
for k in (471.3,471.8,472.25,472.8): metal(k,.03,2500); add(rui(.04,900,5000)*np.exp(-t(.04)*60),k,.06)
passaro(474.4,483.2); add(rui(9,300,1500),474.3,.010); bate(475.35,.10,110); tilinta(477.65,.08); tilinta(478.4,.08); tilinta(478.8,.06); bate(478.9,.06,200)
ar(483.4,500.7,.03); grilo(483.6,500.4,.018)
for a in (484.1,485.2,486.4,487.7): metal(a,.035,2600)
passos(495.8,499.2,.526,.06,200,1500)
MAPA=0
choro(363.6,365.6,.045); clique(362.9,.5); ar(363.1,365.6,.028)   # a luz apaga e o bebe chora trancado
ar(372.6,381.0,.03); grilo(372.8,380.9,.022); choro(372.7,375.3,.055); passos(373.5,375.6,.46,.09); metal(374.2,.03,1800); metal(375.0,.03,2100)
choro(376.0,376.9,.035); choro(377.6,378.5,.03); choro(379.4,380.3,.035); choro(381.2,382.0,.04); passos(375.75,377.4,.42,.09); passos(378.5,380.7,.27,.13); metal(378.5,.04,1700)
passaro(406.5,414.8); papel(408.7,.5,.12); papel(409.9,.25,.07); papel(411.2,.3,.10)
def funga(a,v=.10,d=.32):   # puxar o nariz: ar curto e agudo, em dois trancos
    q=t(d); add(rui(d,1200,5200)*np.sin(np.pi*q/d)**1.5*(.55+.45*np.sign(np.sin(2*np.pi*q/d*2))),a,v)
def tranco(a,v=.07):   # soluco: folego preso em tres trancos
    for k in range(3): q=t(.12); add(rui(.12,500,2600)*np.sin(np.pi*q/.12)**2,a+k*.13,v*(1-.2*k))
for k in (469.0,473.9,480.6,484.4,489.3,490.9): funga(k)
for k in (471.45,477.5,480.1,487.3,488.6,490.2): tranco(k)
MAPA=2
bate(314.15,.12,190); papel(314.12,.12,.05); ar(324.25,326.5,.03); grilo(324.3,326.45,.02); passaro(413.2,419.0); passaro(427.5,430.4)
MAPA=1
# sala
x=np.stack([L,R])
for d,g in ((.031,.16),(.047,.13),(.083,.09),(.127,.06)):
    k=int(d*SR); y=np.zeros_like(x); y[:,k:]=x[::-1,:-k]*g; x=x+y
x=x[:,:N]*.62
# vozes: (arquivo, inicio, fim, instante no video, quem, volume)
def ler(f,ch=1): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac',str(ch),'-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).reshape(-1,ch).T
F=[('narrador1',0,20.8,.25,'n',1),('narrador1',21.9,23.4,28.2,'n',1),('narrador1',23.5,27.82,30.25,'n',1),('narrador1',27.84,30.3,34.7,'n',1),('narrador1',30.36,36.27,42.3,'n',1),('narrador1',36.28,38.78,51.95,'n',1),('narrador1',38.8,40.28,54.75,'n',1),('narrador1',40.29,42,56.75,'n',1),
('kleber5',0,2.95,21.6,'k',.95),('kleber5',4.4,5.76,37.9,'k',.95),('pai2',0,3.05,24.85,'p',1),('pai2',3.95,5.12,40.0,'p',1),
('narrador3',0,3.3,59.55,'n',1),('pai3',0,4.75,63.05,'p',1),('narrador3',3.3,5.9,70.35,'n',1),('narrador3',5.9,10.5,73.5,'n',1),('pai3',4.75,7.15,79.25,'p',.95),
('kleber8',0,1.4,81.95,'k',.95),('pai3',7.15,8.1,84.1,'p',.9),('kleber8',1.4,3.25,85.0,'k',.95),('pai3',8.1,9.05,86.75,'p',.9),('kleber8b',0,2.6,88.9,'k',.95),('pai3b',.75,6.56,91.5,'p',1),('narrador3b',0,5.6,99.2,'n',1),
('kleber8b',2.7,5.7,108.25,'k',1),('policial3',0,2.4,111.3,'g',1),('kleber8b',5.7,6.88,113.35,'k',1),('policial3b',.62,1.92,115.1,'g',1),('kleber8',3.25,4.82,120.65,'k',1),('policial3',2.4,3.85,122.15,'g',1),('kleber8',4.82,6.08,123.5,'k',1),('policial3',3.85,5.44,124.6,'g',1),
('narrador4',0,4.62,130.1,'n',1),('narrador4',4.62,6.32,134.95,'n',1),('dinho4',0,1.95,137.2,'d',1),('pai4',0,3.0,139.3,'p',1),('dinho4',2.0,2.95,142.55,'d',1),('pai4',3.0,4.75,143.7,'p',1),('dinho4b',0,1.55,146.7,'d',1),('pai5',0,2.7,148.65,'p',.95),
('narrador5',0,4.57,160.7,'n',1),('narrador5',4.57,8.15,165.7,'n',1),('narrador5',8.15,10.45,171.9,'n',1),('narrador5',10.45,15.1,175.95,'n',1),('narrador5',15.1,19.45,180.75,'n',1),('narrador5',19.45,21.8,185.05,'n',1),('narrador6',0,2.66,189.7,'n',1),
('pai5',2.7,3.85,193.45,'p',1),('kleber12',1.8,3.1,194.75,'k',.8),('narrador5',24.25,26.65,196.9,'n',1),('narrador5',26.65,32.05,199.65,'n',1),('narrador5',32.05,34.1,205.8,'n',1),('kleber18',0,1.2,208.25,'j',.95),('pai5',3.85,5.1,211.75,'p',.95),('kleber18',1.2,2.45,214.0,'j',.95),('pai5',5.1,7.3,215.95,'p',.95),('narrador5',34.1,36.2,220.4,'n',1),
('narrador5',36.2,41.55,223.5,'n',1),('narrador5',41.55,45.1,229.5,'n',1),('narrador5',45.1,49.2,234.0,'n',1),('homem7',0,.8,239.5,'h',.85),('kleber18',2.45,4.0,240.45,'j',.95),('homem7',.8,6.2,242.2,'h',.85),('kleber18',4.0,6.2,247.45,'j',.95),('homem7',6.2,7.5,249.9,'h',.85),('homem7',7.5,8.7,251.9,'h',.85),('narrador6',2.66,5.46,253.5,'n',1),('homem7',8.7,11.31,256.4,'h',.85),('pai5',7.3,9.8,261.0,'p',1),('narrador5',50.2,52.61,263.8,'n',1),
('kleber10',0,2.0,156.35,'k',1.05),
('narrador8',0,3.6,267.3,'n',1),('narrador10',0,6.2,271.8,'n',1),('narrador10',6.2,11.35,279.2,'n',1),('narrador8',12.4,16.7,284.8,'n',1),('narrador10',11.4,15.65,293.6,'n',1),('kleber9',0,2.25,299.1,'j',1),('narrador10',15.65,20.48,302.5,'n',1),('pai8',2.06,4.94,316.9,'p',1),('kleber9',10.25,11.78,320.15,'j',1),('pai10',6.17,9.75,330.4,'p',1),('narrador8',30.5,34.8,334.2,'n',1),('kleber18b',0,2.95,338.95,'j',1),('homem9',4.55,5.6,344.9,'m',1),('kleber18b',2.95,5.25,346.9,'j',1),('homem10',0,2.95,350.0,'m',1),('kleber18b',5.25,6.77,353.4,'j',1),('homem10',2.95,9.8,355.85,'m',1),('pai10',9.75,14.06,365.85,'p',1),('homem11',.3,2.5,362.95,'m',1),('pai10',14.06,16.35,370.5,'p',1),('pai11',0,3.25,372.8,'p',1),('pai11',3.25,8.1,375.8,'p',1),('pai10',16.35,19.82,380.8,'p',1),('pai11',8.1,13.4,384.8,'p',1),('pai11',13.4,21.1,406.5,'p',1),('pai10',24.54,28.4,390.5,'p',1),('pai10',28.4,31.38,394.7,'p',1),('homem10',9.8,17.85,398.0,'m',1),('kleber18b',6.77,8.3,415.1,'j',1),('homem10',17.85,20.96,417.2,'m',1),('kleber9',12.75,16.85,427.9,'j',1),('pai10',31.38,34.62,432.45,'p',1),('senhora10',0,4.8,435.9,'s',1),('pai8',38.72,41.76,441.0,'p',1),('kleber18b',8.3,10.85,448.3,'j',1),('pai10',34.62,37.97,451.3,'p',1),('kleber18b',10.85,12.2,455.1,'j',1),('pai10',37.97,45.17,456.85,'p',1),('kleber18b',12.2,13.6,464.6,'j',1),('pai10',45.17,46.96,466.6,'p',1),('kleber18c',.3,2.85,469.05,'j',1),('pai11',21.1,26.55,472.2,'p',1),('kleber18c',3.9,6.05,478.1,'j',1),('pai11',26.55,31.4,482.1,'p',1),('kleber18c',6.05,9.55,487.7,'j',.8),('narrador8',38.8,44.2,492.5,'n',1),('narrador8',44.25,49.3,498.5,'n',1),('narrador8',49.35,53.12,505.0,'n',1),('narrador8',53.2,56.35,509.4,'n',1),('narrador8',56.35,59.0,513.4,'n',1),('narrador8',59.05,61.15,517.2,'n',1)]
F=[(f,a,b,novo2(at),q,v) for f,a,b,at,q,v in F]
F+=[('kleber18d',0,6.56,314.2,'j',1),('kleber18',2.45,4.0,324.45,'j',.6),('pai12',0,6.7,328.4,'p',1),('homem12',0,5.84,412.95,'m',1),('pai12',6.7,9.6,427.45,'p',1)]
def mudo(x,c):   # leva o corte para o meio do silencio mais perto; nunca corta em cima de fala
    H=441; n=len(x)//H; q=np.sqrt((x[:n*H].reshape(-1,H)**2).mean(1))<.004; q=np.r_[True,True,q,True,True]; best=None; i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            if j-i>=3:
                p,r=(i-2)*H/SR,(j-2)*H/SR; k=min(max(c,p+.015),r-.015); 
                if best is None or abs(k-c)<abs(best-c): best=k
            i=j
        else: i+=1
    assert best is not None and abs(best-c)<.35,('corte em cima de fala',c,best); return min(max(best,0),len(x)/SR)
voz=np.zeros(N); por={k:np.zeros(N) for k in 'nkpgdjhms'}; cache={}
for f,a,b,at,q,v in F:
    if f not in cache: cache[f]=ler(f)[0]
    a2,b2=mudo(cache[f],a),mudo(cache[f],b); at+=a2-a; a,b=a2,b2
    s=cache[f][int(a*SR):int(b*SR)].astype(float).copy(); s*=.115*v/np.sqrt(np.mean(s[np.abs(s)>.015]**2)); r=240; s[:r]*=np.linspace(0,1,r); s[-r:]*=np.linspace(1,0,r); i=int(at*SR); s=s[:N-i]; por[q][i:i+len(s)]+=s
X=np.fft.rfft(por['h']); fq=np.fft.rfftfreq(N,1/SR); X*=1/(1+(330/np.maximum(fq,1))**6)/(1+(fq/3300)**8); por['h']=np.tanh(np.fft.irfft(X,N)*3.2)*.66   # voz de telefone
voz=sum(por.values()); voz=np.tanh(voz*1.5)/1.5
# musica: furtiva ate a fala do pai; a cancao entra quando o menino "achou bonito" e some para o cofre ser ouvido
mus=np.zeros((2,N))
def musica(f,de,at,ate,v,ent=.4,sai=1.2):
    at,ate=novo2(at),novo2(ate)
    m=ler(f,2)[:,int(de*SR):].astype(float); n=min(m.shape[1],int((ate-at)*SR)); m=m[:,:n]*v; q=np.arange(n)/SR; i=int(at*SR); mus[:,i:i+n]+=m*np.minimum(1,q/ent)*np.minimum(1,(n/SR-q)/sai)
musica('mus_furtiva',2.2,0,26.6,.62,.1,2.6); musica('mus_ninar',.45,27.7,59.6,.8,.8,1.3)
musica('mus_furtiva',12.0,59.5,73.6,.62,.3,1.2); musica('mus_furtiva',2.2,74.6,88.9,.6,.8,2.0); musica('mus_ninar',.45,88.5,105.4,.8,.6,1.2); musica('mus_praca',0,105.1,126.35,.62,.15,.25); musica('mus_praca',8.0,129.8,137.0,.55,.2,.6); musica('mus_furtiva',12.0,137.0,150.9,.55,.3,.35); musica('mus_furtiva',2.2,160.4,170.2,.6,.4,1.0); musica('mus_tensa',0,169.2,187.45,.75,.8,.15); musica('mus_ninar',.45,196.6,208.6,.55,1.2,1.2); musica('mus_tensa',14,209.6,223.6,.55,1.5,1.5); musica('mus_tensa',4,226.0,234.2,.6,1.0,.8); musica('mus_tensa',10,233.8,260.6,.75,.6,.9); musica('mus_ninar',.45,260.9,266.5,.6,.5,1.0)
musica('mus_tensa',0,266.9,293.0,.55,1.5,1.2); musica('mus_ninar',.45,293.2,302.2,.6,.8,.9); musica('mus_tensa',10,302.0,311.6,.7,.5,1.2); musica('mus_ninar',.45,314.5,328.3,.5,1.2,.15)
musica('mus_tensa',4,330.2,342.2,.5,1.0,.3); musica('mus_tensa',16,343.0,349.4,.5,.6,.2); musica('mus_ninar',.45,350.9,366.0,.55,1.4,1.0); musica('mus_tensa',0,366.0,384.6,.5,.8,.8)
musica('mus_ninar',.45,384.7,415.5,.62,1.0,1.5); musica('mus_ninar',.45,414.7,434.7,.62,1.2,1.0); musica('mus_ninar',.45,435.1,461.5,.6,1.2,.35); musica('mus_ninar',.45,463.1,487.3,.75,1.0,1.2); musica('mus_ninar',.45,485.7,493.0,1.0,.8,1.2)
musica('mus_praca',0,492.2,504.5,.5,.3,.9); musica('mus_ninar',.45,504.0,521.8,.9,.8,1.5)
auto=np.interp(np.arange(N)/SR,[0,7.75,7.9,9.0,9.6,42,48.0,48.5,51.2,52.2,59.4,67.5,67.6,69.2,70.2,77.7,77.9,78.6,79.4,112.6,113.4,118.0,119.8,120.5,129.8],[1,1,.06,.06,1,1,.8,.16,.16,1,1,1,.05,.05,1,1,.12,.12,1,1,.4,.3,.3,1,1])
e=np.convolve(np.abs(voz)[::480],np.ones(28)/28,'same'); e=np.interp(np.arange(N),np.arange(len(e))*480,e); duck=1-.62*np.clip(e/.05,0,1)
x=x+mus*auto*duck*.55+voz; x*=np.minimum(1,(DUR-np.arange(N)/SR)*1.6); x=np.tanh(x*1.05); x/=np.abs(x).max()*1.12
FPS=24; nf=int(DUR*FPS-.01)+1; env={}
for k,v in por.items():
    r=np.array([np.sqrt(np.mean(v[int(f/FPS*SR):int(f/FPS*SR)+2000]**2)+1e-12) for f in range(nf)]); env[k]=[round(float(min(1,z/.17)),2) for z in r]
open('tempo.js','w').write('export default '+json.dumps(dict(dur=DUR,env=env,cliques=CLQ))+';\n')
w=wave.open('som.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x.T*32767).astype('<i2').tobytes()); print('duracao',DUR)
