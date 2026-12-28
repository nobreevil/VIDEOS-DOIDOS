# Gestos de verdade: le gravacoes de movimento de atores (CMU mocap, uso livre) e monta, para cada personagem, uma trilha de
# braco, cabeca e tronco no tempo do video. Quem fala recebe o trecho de conversa cujas maos batem junto com a voz; quem ouve
# recebe um trecho de gente parada ouvindo. Rodar depois de roteiro.py: python3 gestos.py <pasta dos .bvh>. Gera gestos.bin e gestos.json
import numpy as np, json, sys, os, glob
from scipy.ndimage import gaussian_filter1d as gf
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bvh import tracos
D=sys.argv[1]; TP=json.loads(open('tempo.js').read()[len('export default '):-1]); FPS=30; DUR=TP['sc'][-1]; rg=np.random.default_rng(7)
CENAS=[(c[0],c[6],c[6]+(c[2]-c[1]-c[5])/c[4]) for c in TP['sc']]; TOT=CENAS[-1][2]; N=int(TOT*60)+60
FALA=['19_08','19_15','18_15','22_21','23_21','18_08','19_10','18_10']; QUIETO=['137_28','137_41','140_06','77_02','18_08','113_16','140_07']
def clip(n):
    F=tracos(glob.glob(f'{D}/*/{n}.bvh')[0]); k=[]
    for a in ('E','D'): k+=[F['mao'+a],F['dedo'+a],F['costa'+a],F['cot'+a]]
    c=F['cab']-gf(F['cab'],240,axis=0,mode='nearest')*.85; g=F['giro']-gf(F['giro'],240,mode='nearest'); o=F['omb']-gf(F['omb'],240,mode='nearest'); q=F['quad']-gf(F['quad'],240,mode='nearest')
    ch=F['chest']-np.median(F['chest'],0); hp=F['hip']-gf(F['hip'],300,axis=0,mode='nearest')
    X=np.concatenate(k+[c,g[:,None],o[:,None],q[:,None],ch,hp],1); return gf(X,1.2,axis=0,mode='nearest')   # 24+3+3+3+3 = 36 colunas
def espelha(X):
    Y=X.copy(); Y[:,:12]=X[:,12:24]; Y[:,12:24]=X[:,:12]; Y[:,[0,3,6,9,12,15,18,21]]*=-1; Y[:,[25,26,27,28,29,30,33]]*=-1; return Y
def banco(L):
    B=[]
    for n in L:
        X=clip(n)
        for m,Z in ((0,X),(1,espelha(X))):
            v=sum(np.linalg.norm(np.gradient(Z[:,a:a+3],axis=0),axis=1)*60 for a in (0,12)); B.append(dict(n=n,m=m,X=Z,v=gf(v,3),alto=np.maximum(Z[:,1],Z[:,13])))
    return B
BF=banco(FALA); BQ=banco(QUIETO)
QUEM={'k':['k'],'l':['l','v'],'d':['d'],'m':['m'],'i':['i']}
AMP={'k':.62,'l':1.0,'d':1.15,'m':.95,'i':.9}; VIVO={'k':.75,'l':1.35,'d':2.0,'m':1.1,'i':1.0}  # tamanho do gesto e quanta mao se quer de cada um
def escolhe(B,n,env,vivo,ant,uso):
    melhor=None
    e=env[:n]; e=gf(e-gf(e,25),2) if e.max()>0 else None
    for j,b in enumerate(B):
        L=len(b['X'])
        if L<n+4: continue
        for s in range(0,L-n-1,6):
            v=b['v'][s:s+n]; sc=0
            if e is not None:
                a=gf(v,2)-gf(v,25); sc+=2.2*float((a*e).sum()/(np.linalg.norm(a)*np.linalg.norm(e)+1e-6)); sc-=.7*abs(np.log((v.mean()+.05)/vivo)); sc+=.35*min(1,max(0,(b['alto'][s:s+n].max()+.75)*2))
            else: sc-=.9*v.mean()+1.2*max(0,b['alto'][s:s+n].mean()+.86); sc+=.25*rg.random()
            sc-=.9*np.linalg.norm(b['X'][s,[0,1,2,12,13,14]]-ant[[0,1,2,12,13,14]])
            for (u,a0,a1) in uso:
                if u==(b['n'],b['m']) and s<a1 and s+n>a0: sc-=.8
            if melhor is None or sc>melhor[0]: melhor=(sc,j,s)
    if melhor is None: return escolhe(B,n-30,env,vivo,ant,uso)
    return melhor
sai={}; dados=[]
for q in ['k','l','d','m','i','x']:
    env=np.zeros(N)
    for c in QUEM.get(q,[]):
        e=np.array(TP['env'].get(c,[]))[:N]; env[:len(e)]=np.maximum(env[:len(e)],e)
    fr=sorted((l[1],l[2]) for l in TP['leg'] if l[3] in QUEM.get(q,[])); seg=[]
    for a,b in fr:
        if seg and a-seg[-1][1]<1.0 and b-seg[-1][0]<9.5: seg[-1][1]=max(b,seg[-1][1])
        else: seg.append([a,b])
    # linha do tempo: falar (comeca um pouco antes da voz e termina um pouco depois) e ficar quieto, em pedacos
    P=[]; t=0
    for a,b in seg:
        a=max(t,a-.28); b=b+.35
        if a-t>.6: P+= [(t+k*(a-t)/m,t+(k+1)*(a-t)/m,0) for m in [max(1,round((a-t)/5.5))] for k in range(m)]
        elif P: P[-1]=(P[-1][0],a,P[-1][2])
        P.append((a,b,1)); t=b
    if TOT+1-t>.5: m=max(1,round((TOT+1-t)/5.5)); P+=[(t+k*(TOT+1-t)/m,t+(k+1)*(TOT+1-t)/m,0) for k in range(m)]
    Y=np.zeros((N,36)); ant=BQ[0]['X'][300]; uso=[]; X0=24
    for a,b,f in P:
        i=int(a*60); n=min(N,int(b*60))-i
        if n<4: continue
        n2=n+30; _,j,s=escolhe(BF if f else BQ,n2,env[i:i+n2] if f else np.zeros(n2),VIVO.get(q,1),ant,uso[-14:]); B=(BF if f else BQ)[j]; Z=B['X'][s:s+n2]; uso.append(((B['n'],B['m']),s,s+n2))
        if len(Z)<n2: Z=np.pad(Z,((0,n2-len(Z)),(0,0)),'edge')
        n2=min(n2,N-i); w=np.ones(n2); m=min(X0 if f else 36,n2) if i else 0
        if m: x=np.arange(m)/m; w[:m]=x**3*(x*(6*x-15)+10)
        Y[i:i+n2]=Y[i:i+n2]*(1-w[:,None])+Z[:n2]*w[:,None]; ant=Y[min(N-1,i+n-1)]
    Y=gf(Y,1.0,axis=0); 
    for a in (3,6,9,15,18,21): Y[:,a:a+3]/=np.maximum(np.linalg.norm(Y[:,a:a+3],axis=1,keepdims=True),1e-6) if a in(3,6,15,18) else 1
    v=sum(np.linalg.norm(np.gradient(Y[:,a:a+3],axis=0),axis=1)*60 for a in (0,12)); fa=np.zeros(N,bool)
    for a,b in seg: fa[int(a*60):int(b*60)]=1
    print(q,len(P),'pedacos; mao falando %.2f, quieta %.2f'%(v[fa].mean() if fa.any() else 0,v[~fa].mean()),'pico %.1f'%v.max(),sorted({u[0][0] for u in uso}))
    sai[q]=len(dados); dados.append(np.clip(Y[::2]*8000,-32767,32767).astype('<i2'))
np.concatenate(dados).tofile('gestos.bin'); json.dump({'n':len(dados[0]),'c':36,'fps':FPS,'q':sai},open('gestos.json','w')); print(os.path.getsize('gestos.bin')/1e6,'MB')
