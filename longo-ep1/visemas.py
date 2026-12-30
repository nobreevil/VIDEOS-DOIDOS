# Formas da boca: acha onde cai cada som da fala dentro da gravacao e grava o desenho da boca, 60 vezes por segundo.
# uso: python3 visemas.py  (depois de cortes.py, antes de roteiro.py)  -> visemas.json {fala: [[abertura, largura], ...]}
import json,re,subprocess,os,sys,numpy as np
from scipy.fft import dct
os.chdir(os.path.dirname(os.path.abspath(__file__))); from linhas import FALAS
C=json.load(open('cortes.json')); TX={i:re.sub(r'\[.*?\]\s*','',t) for L in FALAS.values() for i,t in L}; TX['7mb']='A cabeça dela esqueceu. O CORAÇÃO, não.'
SR=16000; H=160
def sons(w):   # palavra escrita -> sons (regras simples do portugues do Brasil)
    w=w.lower(); w=re.sub(r'(.)\1{2,}',r'\1\1',w); w=w.replace('ee','e').replace('uu','u'); w={'né':'né','oi':'oi','hein':'ein','croc':'króki','é':'é'}.get(w,w); o=[]; i=0; V='aeiouáéíóúâêôãõàü'; forte=re.search('[áéíóúâêôãõ]',w)
    vs=[m.start() for m in re.finditer(f'[{V}]',w)]; ton=forte.start() if forte else (vs[-1] if vs and (len(vs)==1 or re.search(r'([iu]s?|[rlz]|im|um|ei|ou|eu|ai|oi)$',w)) else vs[-2] if len(vs)>1 else -1)
    while i<len(w):
        c=w[i]; d=w[i:i+2]; n=w[i+1] if i+1<len(w) else ''; fim=i>=len(w)-1 or w[i+1:] in('s',)
        if d in('ch','lh','nh'): o.append(({'ch':'S','lh':'L','nh':'N'}[d],0)); i+=2; continue
        if d in('qu','gu') and i+2<len(w) and w[i+2] in 'eiéêí': o.append(('k' if c=='q' else 'g',0)); i+=2; continue
        if d in('rr','ss'): o.append(('R' if c=='r' else 's',0)); i+=2; continue
        t=1 if i==ton else 0
        if c in V:
            nas=n in('m','n') and (i+2>=len(w) or w[i+2] not in V+'h') and w[i+1:i+3]!='nh'
            b={'á':'a','à':'a','â':'a','ã':'a','é':'E','ê':'e','í':'i','ó':'O','ô':'o','õ':'o','ú':'u','ü':'u'}.get(c,c)
            if fim and not t: b={'e':'i','o':'u'}.get(b,b)
            o.append((b,t)); i+=2 if nas and i+2<len(w) and w[i+2] not in 'pb' and w[i+1]=='n' else 1
            if nas and w[i-1:i]=='n': o.append(('n',0))
            continue
        if c=='h': i+=1; continue
        m={'c':'s' if n in tuple('eiéêí') else 'k','ç':'s','q':'k','g':'J' if n in tuple('eiéêí') else 'g','j':'J','x':'S','r':'R' if i==0 else 'r','w':'u','y':'i','z':'z','s':'z' if 0<i<len(w)-1 and w[i-1] in V and n in V else 's'}.get(c,c)
        if c=='l' and (n=='' or n not in V+'h'): m='u'
        if c in 'td' and (n in('i','í') or (n=='e' and i+2>=len(w))): m='S' if c=='t' else 'J'
        if c=='m' and n=='' : i+=1; continue
        if m.isalpha() and m.isascii(): o.append((m,0))
        i+=1
    return o
def fala(tx):   # sons da frase, com silencio possivel entre palavras
    o=[('_',0)]
    for w in re.findall(r"[^\W\d_]+",tx): o+=sons(w)+[('_',0)]
    return o
AU={f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4') for f in {v[0] for v in C.values()}}
mel=lambda f:2595*np.log10(1+f/700); P=np.linspace(mel(80),mel(7600),28); hz=700*(10**(P/2595)-1); fr=np.fft.rfftfreq(512,1/SR); FB=np.array([np.clip(np.minimum((fr-hz[i])/(hz[i+1]-hz[i]),(hz[i+2]-fr)/(hz[i+2]-hz[i+1])),0,None) for i in range(26)])
def traco(y):
    n=max(4,len(y)//H); y=np.pad(y,(200,600)); J=np.hanning(400); Q=np.stack([y[i*H:i*H+400]*J for i in range(n)]); S=np.abs(np.fft.rfft(Q,512))**2; M=np.log(S@FB.T+1e-7); c=dct(M,type=2,norm='ortho',axis=1)[:,:13]; d=np.gradient(c,axis=0); return np.hstack([c,2*d])
IDS=[i for i in C if i in TX and TX[i].strip()]; X={i:traco(AU[C[i][0]][int(C[i][1]*SR):int(C[i][2]*SR)]) for i in IDS}; voz=lambda i:C[i][0][0]
for v in {voz(i) for i in IDS}:   # tira o timbre de cada voz
    A=np.vstack([X[i] for i in IDS if voz(i)==v]); m,s=A.mean(0),A.std(0)+1e-6
    for i in IDS:
        if voz(i)==v: X[i]=(X[i]-m)/s
SQ={i:fala(TX[i]) for i in IDS}; VOG='aeiouEO'; MIN=lambda p:1 if p=='_' else 4 if p in VOG else 3
AL={}
for i in IDS:   # comeco: divide por igual onde ha voz
    q=SQ[i]; n=len(X[i]); e=X[i][:,0]; w=np.array([(0.2 if p=='_' else 1.6+t if p in VOG else 1.) for p,t in q]); act=np.clip(e+1.2,.05,None); ca=np.cumsum(act)/act.sum(); cw=np.r_[0,np.cumsum(w)/w.sum()]; AL[i]=np.clip(np.searchsorted(cw,ca,'left')-1,0,len(q)-1)
def treina():
    D={}
    for i in IDS:
        for t,k in enumerate(AL[i]): D.setdefault(SQ[i][k][0],[]).append(X[i][t])
    G={}; T=np.vstack([X[i] for i in IDS]); vg=T.var(0)
    for p,L in D.items(): L=np.array(L); a=len(L)/(len(L)+12.); G[p]=(L.mean(0)*a,L.var(0)*a+vg*(1-a)+.08)
    return G
def viterbi(i,G):
    q=SQ[i]; x=X[i]; n=len(x); est=[]   # cada som vira MIN estados seguidos
    for k,(p,_) in enumerate(q): est+= [(k,j==MIN(p)-1,j==0) for j in range(MIN(p))]
    B={p:-.5*(((x-G[p][0])**2/G[p][1]+np.log(G[p][1])).sum(1)) for p,_ in q if p in G}; E=np.stack([B.get(q[k][0],np.full(n,-60.)) for k,_,_ in est],1); m=len(est)
    if m>n: return AL[i]
    F=np.full(m,-1e9); F[0]=E[0,0]; nx=1 if m>1 else 0; F[nx]=E[0,nx]; bk=np.zeros((n,m),int)
    ent=[j for j,(k,_,a) in enumerate(est) if a]
    for t in range(1,n):
        c0=np.where([f for _,f,_ in est],F,-1e9)-.1; c1=np.r_[-1e9,F[:-1]]; c2=np.full(m,-1e9)
        for j in ent:
            k=est[j][0]
            if k>=2 and q[k-1][0]=='_': c2[j]=F[ent[k-2]+MIN(q[k-2][0])-1]   # pula o silencio
        Z=np.stack([c0,c1,c2]); a=Z.argmax(0); F=Z[a,range(m)]+E[t]; bk[t]=a
    j=m-1 if F[m-1]>F[m-2] else m-2; r=np.zeros(n,int)
    for t in range(n-1,-1,-1):
        r[t]=est[j][0]; a=bk[t][j]
        if a==1: j-=1
        elif a==2: k=est[j][0]; j=ent[k-2]+MIN(q[k-2][0])-1
    return r
for it in range(14): G=treina(); AL={i:viterbi(i,G) for i in IDS}
# som -> [abertura, largura, forca]: labio fechado manda mais que tudo; t, d, s, r pegam a forma dos vizinhos
FO={'a':(.62,.47,1),'E':(.46,.50,1),'e':(.32,.51,1),'i':(.20,.55,1),'O':(.48,.31,1.1),'o':(.36,.25,1.2),'u':(.22,.19,1.2),'m':(0,.38,3.2),'b':(0,.38,3.2),'p':(0,.38,3.2),'f':(.075,.40,2.2),'v':(.075,.40,2.2),'S':(.17,.31,1),'J':(.17,.31,1),'s':(.12,.46,.8),'z':(.12,.46,.8),'t':(.13,.44,.6),'d':(.13,.44,.6),'n':(.13,.44,.6),'l':(.20,.45,.5),'L':(.18,.46,.6),'N':(.16,.45,.6),'r':(.20,.45,.4),'R':(.24,.42,.4),'k':(.18,.43,.4),'g':(.18,.43,.4),'_':(.0,.40,.7)}
OUT={}; TOT={}
for i in IDS:
    q=SQ[i]; r=AL[i]; y=AU[C[i][0]][int(C[i][1]*SR):int(C[i][2]*SR)]; rm=np.array([np.sqrt((y[max(0,k*H-240):k*H+400]**2).mean()) for k in range(len(r))]); pk=np.percentile(rm,92)+1e-6; seg=[]; a=0
    for t in range(1,len(r)+1):
        if t==len(r) or r[t]!=r[a]: seg.append((r[a],a*.01,t*.01)); a=t
    N=int(np.ceil((C[i][2]-C[i][1])*60))+2; tt=np.arange(N)/60+.030; num=np.zeros((N,2)); den=np.full(N,1e-6)   # a boca chega um pouco antes do som
    for k,a,b in seg:
        p,t=q[k]; o,w,f=FO.get(p,FO['n']); fo=min(1.12,rm[int(a*100):max(int(a*100)+1,int(b*100))].mean()/pk); TOT.setdefault(p,[]).append((b-a,fo))
        if p in VOG: o*=(.50+.55*fo)*(1.08 if t else .84)
        if p=='_' and b-a<.07: f*=.25
        # peso do som: cheio enquanto ele dura, cai em uns 45 ms para os lados
        d=np.maximum(0,np.maximum(a+.012-tt,tt-b+.012)); g=f*np.exp(-(d/(.050 if p in VOG else .036))**2); num[:,0]+=g*o; num[:,1]+=g*w; den+=g
    M=num/den[:,None]; M[den<.02]=(0,.40); g=np.array([.06,.24,.40,.24,.06]); M=np.stack([np.convolve(np.pad(M[:,c],2,'edge'),g,'valid') for c in(0,1)],1); OUT[i]=[[round(float(a),3),round(float(b),3)] for a,b in M]
json.dump(OUT,open('visemas.json','w'))
for p in sorted(TOT): L=np.array(TOT[p]); print(p,len(L),'dur ms',int(1000*np.median(L[:,0])),'forca',round(float(L[:,1].mean()),2),end=' | ')
print(); i=sys.argv[1] if len(sys.argv)>1 else IDS[0]; print(TX[i],[(q[0],round(a,2)) for q,a in ((SQ[i][k],np.argmax(AL[i]==k)*.01) for k in sorted(set(AL[i])))])
