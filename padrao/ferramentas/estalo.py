# estalo.py checa.txt [limite]: acha pulo de um quadro so (antes e depois quase parado), que o pulo2.py nao pega por ser pequeno
import json,re,sys
import numpy as np
sc=json.loads(re.search(r'\{.*\}',open('tempo.js').read(),re.S).group())['sc']; lim=float(sys.argv[2]) if len(sys.argv)>2 else .012; D={}
for l in open(sys.argv[1]):
    p=l.split()
    if len(p)==4 and p[0].isdigit(): D.setdefault((p[1],p[2]),{})[int(p[0])]=[float(x) for x in p[3].split(',')]
for n,a,b,*_ in sc:
    A,B=int(np.ceil(a*60-1e-6)),int(np.ceil(b*60-1e-6)); out={}
    for k,d in D.items():
        q=[i for i in range(A,B) if i in d]
        if len(q)<4 or q[-1]-q[0]!=len(q)-1: continue
        P=np.array([d[i] for i in q]); v=np.diff(P,axis=0)
        for j in range(1,len(v)-1):
            viz=(v[j-1]+v[j+1])/2; e=np.linalg.norm(v[j]-viz); w=max(np.linalg.norm(v[j-1]),np.linalg.norm(v[j+1]))
            if e>lim and e>1.5*w: out.setdefault(round((q[j+1]-A)/60,2),[]).append((round(float(e),3),' '.join(k)))
    for s,L in sorted(out.items()): print(n,s,sorted(L,reverse=True)[:3])
