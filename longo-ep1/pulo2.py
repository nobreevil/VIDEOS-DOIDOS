import json,re,sys
import numpy as np
sc=json.loads(re.search(r'\{.*\}',open('tempo.js').read(),re.S).group())['sc']; D={}; es={}
for l in open(sys.argv[1]):
    p=l.split()
    if p and p[0]=='ESTICA': es.setdefault((p[1],p[3]),[]).append(float(p[4])); continue
    if len(p)==4 and p[0].isdigit(): D.setdefault((p[1],p[2]),{})[int(p[0])]=[float(x) for x in p[3].split(',')]
for n,_,_,_,_,_,a,b in sc:
    A,B=int(np.ceil(a*60-1e-6)),int(np.ceil(b*60-1e-6)); out=[]
    for k,d in D.items():
        f=[i for i in range(A,B) if i in d]
        if len(f)<9: continue
        P=np.array([d[i] for i in f]); v=np.linalg.norm(np.diff(P,axis=0),axis=1); ac=np.linalg.norm(np.diff(P,2,axis=0),axis=1); j=int(ac.argmax())
        if ac[j]>.05 or v.max()>.33: out.append((round(float(ac[j]),3),' '.join(k),round((f[j]-A)/60,2),'v',round(float(v.max()),2)))
        if v.max()<.0004: out.append(('PARADO',' '.join(k)))
    print(n,sorted(out,key=str,reverse=True)[:5])
for k,v in es.items(): print('ESTICA',k,len(v),max(v))
