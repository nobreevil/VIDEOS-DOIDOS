# Tempos do episodio: planos, falas e legendas. Gera falas.json e tempo.js
import json,os,re,subprocess,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); from linhas import FALAS
C=json.load(open('cortes.json')); TX={i:re.sub(r'\[.*?\]\s*','',t) for L in FALAS.values() for i,t in L}
TX['7mb']='A cabeça dela esqueceu. O CORAÇÃO, não.'
# (plano, duracao, [(fala, quando entra no plano, quem)])
R={}
exec(open('planos.py').read())
import sys
so=[a for a in sys.argv[1:] if a in R]
SC=[];F=[];at=0
for arq in (so or list(R)):
    for n,d,L in R[arq]:
        SC.append([n,round(at,4),round(at+d,4),arq])
        for i,o,q in L: a,b=C[i][1:3]; F.append([i,round(at+o,4),round(at+o+b-a,4),q])
        at=round(at+d,4)
SR=16000; AU={f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4') for f in {C[i][0] for i,*_ in F}}
env={};leg=[]
def partes(tx):  # quebra em pedacos curtos, em pontuacao
    p=[x.strip() for x in re.findall(r'[^.?!…]+[.?!…]+["”]?',tx)] or [tx]; o=[]
    for x in p:
        if o and len(o[-1])+len(x)<34: o[-1]+=' '+x
        else: o.append(x)
    r=[]
    for x in o:
        while len(x)>52:
            m=len(x)//2; c=[k for k in range(12,len(x)-8) if x[k]==' ']; k=min(c,key=lambda k:abs(k-m)-(9 if x[k-1]==',' else 0)); r.append(x[:k]); x=x[k+1:]
        r.append(x)
    return r
fim=0
for i,a,b,q in F:
    if a<fim+.02: print('ENCOSTA',i,round(a-fim,2))
    fim=b
    f,x0,x1=C[i]; y=AU[f][int(x0*SR):int(x1*SR)]; n=int((b-a)*60)+2; e=env.setdefault(q,[0]*(int(at*60)+70)); pk=max(.05,np.percentile(np.abs(y),99.5)); R0=[]
    for g in range(n): z=y[max(0,int((g/60-.012)*SR)):int((g/60+.03)*SR)]; v=min(1.,float(np.sqrt((z**2).mean()))/float(pk)*2.6) if len(z) else 0; e[int(a*60)+g]=round(float(v),3); R0.append(float(v))
    P=partes(TX[i]); T=sum(len(p) for p in P); k=0; ini=a-.05
    for j,p in enumerate(P):
        k+=len(p); t1=a+(b-a)*k/T
        if j<len(P)-1:  # encaixa a troca no silencio mais perto
            g=int((t1-a)*60); w=range(max(4,g-26),min(n-4,g+27)); m=min(w,key=lambda h:sum(R0[max(0,h-3):h+4])+abs(h-g)*.012) if len(w) else g; t1=a+m/60
        else: t1=b+.25
        leg.append([p,round(ini,3),round(t1,3),q]); ini=t1
for q,e in env.items(): v=np.array([0]+e+[0]); env[q]=[round(float(x),3) for x in .27*v[:-2]+.46*v[1:-1]+.27*v[2:]]  # boca sem tremer
for x,y in zip(leg,leg[1:]): x[2]=min(x[2],y[1])
leg=[[p,float(a),float(b),q] for p,a,b,q in leg]
json.dump({'SC':SC,'F':F,'DUR':at},open('falas.json','w'),ensure_ascii=False)
open('tempo.js','w').write('export default '+json.dumps({'sc':SC,'env':env,'leg':leg,'f':{i:[a,b] for i,a,b,_ in F}},ensure_ascii=False)+';')
print(len(SC),'planos',at,'s',{k:round(sum(d for _,d,_ in v),1) for k,v in R.items()})
