# Tempos do episodio: planos, falas e legendas. Gera falas.json e tempo.js
import json,os,re,subprocess,numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__))); from linhas import FALAS
C=json.load(open('cortes.json')); TX={i:re.sub(r'\[.*?\]\s*','',t) for L in FALAS.values() for i,t in L}
TX['7mb']='A cabeça dela esqueceu. O CORAÇÃO, não.'
# (plano, duracao, [(fala, quando entra no plano, quem)], velocidade, corte do comeco)
# A duracao e a entrada das falas estao no tempo da cena (o relogio que os c01.js a c10.js usam). O video corre "velocidade"
# vezes mais rapido que a cena, menos as falas, que tocam sempre na velocidade normal
R={}
exec(open('planos.py').read())
import sys
so=[a for a in sys.argv[1:] if a in R]
SC=[];F=[];FS={};at=0;ce=0
for arq in (so or list(R)):
    for n,d,L,*m in R[arq]:
        v=m[0] if m else 1; c=m[1] if len(m)>1 else 0; dr=round((d-c)/v,4)
        SC.append([n,round(at,4),round(at+dr,4),arq,v,c,round(ce,4),round(ce+d,4)])
        for i,o,q in L:
            a,b=C[i][1:3]; x=at+(o-c)/v; F.append([i,round(x,4),round(x+b-a,4),q]); FS[i]=[round(ce+o,4),round(ce+o+(b-a)*v,4)]
        at=round(at+dr,4); ce=round(ce+d,4)
SR=16000; AU={f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4') for f in {C[i][0] for i,*_ in F}}
env={};leg=[];VI=json.load(open('visemas.json')) if os.path.exists('visemas.json') else {};vis={}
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
    if i in VI:   # formato da boca: abertura, largura e quanto a fala manda na boca
        w=vis.setdefault(q,[[],[],[]]); f0=int(np.ceil(a*60-1e-6)); d=f0-a*60; z=VI[i]; m=len(z)
        for c in range(3): w[c]+=[0]*(f0+m+12-len(w[c]))
        for g in range(-6,m+8):
            x=min(max(g+d,0),m-1); j=min(int(x),m-2); u=x-j; k=min(1,(g+7)/6,(m+8-g)/8)
            if k>=w[2][f0+g]: w[0][f0+g],w[1][f0+g]=(round(z[j][c]*(1-u)+z[j+1][c]*u,3) for c in(0,1)); w[2][f0+g]=round(k,2)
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
json.dump({'SC':[x[:6] for x in SC],'F':F,'DUR':at},open('falas.json','w'),ensure_ascii=False)
open('tempo.js','w').write('export default '+json.dumps({'sc':[[n,sa,sb,q,v,c,a,b] for n,a,b,q,v,c,sa,sb in SC],'env':env,'vis':vis,'leg':leg,'f':FS},ensure_ascii=False)+';')
print(len(SC),'planos',at,'s',{k:round(sum(x[2]-x[1] for x in SC if x[3]==k),1) for k in R})

for i,a,b,q in F:  # fala que passa do plano: de proposito so no pensamento do Kleber
    e=next(x for x in SC if x[1]<=a<x[2])
    if b>e[2]+.05: print('passa do plano',e[0],i,round(b-e[2],2))
# silencios: trechos longos sem ninguem falar (o som.py cobre com musica e efeito, mas passar de 5 s cansa)
u=0
for i,a,b,_ in F+[['fim',at,at,'']]:
    if a-u>3.2: print('silencio',round(a-u,1),'s antes de',i,'nos planos',[x[0] for x in SC if x[2]>u+.2 and x[1]<a-.2])
    u=b
