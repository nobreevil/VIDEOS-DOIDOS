import numpy as np, glob, os
from scipy.ndimage import gaussian_filter1d as gf
def le(arq):
    T=open(arq).read().split('MOTION'); tk=T[0].split(); J=[]; pilha=[]; i=0
    while i<len(tk):
        if tk[i] in('ROOT','JOINT'): J.append(dict(n=tk[i+1],p=pilha[-1] if pilha else -1,o=None,c=[])); pilha.append(len(J)-1); i+=3
        elif tk[i]=='End': J.append(dict(n=J[pilha[-1]]['n']+'_fim',p=pilha[-1],o=None,c=[])); pilha.append(len(J)-1); i+=3
        elif tk[i]=='OFFSET': J[pilha[-1]]['o']=np.array(list(map(float,tk[i+1:i+4]))); i+=4
        elif tk[i]=='CHANNELS': n=int(tk[i+1]); J[pilha[-1]]['c']=tk[i+2:i+2+n]; i+=2+n
        elif tk[i]=='}': pilha.pop(); i+=1
        else: i+=1
    L=T[1].strip().split('\n'); M=np.array([list(map(float,l.split())) for l in L[2:]]); M=M[1:]  # 1o quadro e pose em T
    dt=float(L[1].split()[-1]); M=M[::max(1,round(1/60/dt))]; return J,M
def eixo(a,k):
    a=np.radians(a); c,s=np.cos(a),np.sin(a); R=np.zeros((len(a),3,3)); i,j=[(1,2),(2,0),(0,1)][k]; R[:,k,k]=1; R[:,i,i]=c; R[:,j,j]=c; R[:,i,j]=-s; R[:,j,i]=s; return R
def fk(J,M):
    P={};R={};q=0
    for i,j in enumerate(J):
        t=np.tile(j['o'],(len(M),1)); r=np.tile(np.eye(3),(len(M),1,1))
        for c in j['c']:
            v=M[:,q]; q+=1; k='XYZ'.index(c[0])
            if 'pos' in c: t[:,k]=v if j['p']<0 else t[:,k]+v
            else: r=r@eixo(v,k)
        if j['p']<0: P[i]=t;R[i]=r
        else: P[i]=P[j['p']]+np.einsum('nij,nj->ni',R[j['p']],t); R[i]=R[j['p']]@r
    N={j['n']:i for i,j in enumerate(J)}; return {n:P[i] for n,i in N.items()},{n:R[i] for n,i in N.items()},{j['n']:j for j in J}
def un(v): return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def tracos(arq):
    J,M=le(arq); P,R,O=fk(J,M); n=len(M)
    lat=P['LeftUpLeg']-P['RightUpLeg']; yaw=np.unwrap(np.arctan2(-lat[:,2],lat[:,0])); ys=gf(yaw,60,mode='nearest')
    c,s=np.cos(ys),np.sin(ys)
    def C(v): x=v[...,0]*c-v[...,2]*s; z=v[...,0]*s+v[...,2]*c; return np.stack([x,v[...,1],z],-1)   # tira o giro do corpo
    pe=(P['LeftFoot']+P['RightFoot'])/2; arm=np.mean([np.linalg.norm(P[l+'ForeArm']-P[l+'Arm'],axis=1)+np.linalg.norm(P[l+'Hand']-P[l+'ForeArm'],axis=1) for l in('Left','Right')]); leg=np.median(P['Hips'][:,1])
    F={}; h=C(P['Hips']-pe)/leg; F['hip']=h; om=(P['LeftArm']+P['RightArm'])/2; F['chest']=C(om-P['Hips'])/leg
    so=C(P['LeftArm']-P['RightArm']); F['giro']=np.arctan2(-so[:,2],so[:,0]); F['omb']=np.arctan2(so[:,1],np.hypot(so[:,0],so[:,2])); F['quad']=yaw-ys
    hf=C(np.einsum('nij,j->ni',R['Head'],np.array([0,0,1.]))); hu=C(np.einsum('nij,j->ni',R['Head'],np.array([1.,0,0]))); F['cab']=np.stack([-np.arcsin(np.clip(hf[:,1],-1,1)),np.arctan2(hf[:,0],hf[:,2]),np.arcsin(np.clip(hu[:,1],-1,1))],1)
    for k,l in(('D','Left'),('E','Right')):
        F['mao'+k]=C(P[l+'Hand']-P[l+'Arm'])/arm; F['cot'+k]=C(P[l+'ForeArm']-(P[l+'Arm']+P[l+'Hand'])/2)/arm; d=un(O[l+'FingerBase']['o']) if l+'FingerBase' in O else np.array([1. if k=='D' else -1,0,0])
        F['dedo'+k]=un(C(np.einsum('nij,j->ni',R[l+'Hand'],d))); F['costa'+k]=un(C(np.einsum('nij,j->ni',R[l+'Hand'],np.array([0,1.,0]))))
        F['alto'+k]=(P[l+'Arm'][:,1]-P['Neck'][:,1])/arm
    F['vel']=np.linalg.norm(np.gradient(pe,axis=0),axis=1)*60/leg; return F
if __name__=='__main__':
    D='/home/user/una-dinosauria/cmu-mocap/data/'
    for a in sorted(glob.glob(D+'*/*.bvh')):
        F=tracos(a); y=np.stack([F['maoE'][:,1],F['maoD'][:,1]]); v=np.stack([np.linalg.norm(np.gradient(F['mao'+k],axis=0),axis=1)*60 for k in 'ED'])
        print(os.path.basename(a)[:-4],len(y[0]),'anda %.2f'%F['vel'].mean(),'altE %.2f altD %.2f'%tuple(y.mean(1)),'max %.2f %.2f'%tuple(y.max(1)),'vel %.2f %.2f'%tuple(v.mean(1)),'giro %.2f'%np.abs(F['giro']).mean(),'cab',F['cab'].mean(0).round(2))
