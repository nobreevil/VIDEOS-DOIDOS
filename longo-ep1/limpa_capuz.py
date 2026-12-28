# apaga chuvisco dentro do escuro do capuz. capuz.py a b passo [grava]
from PIL import Image, ImageFilter
import numpy as np, sys, os
from multiprocessing import Pool
from scipy import ndimage as N
a,b,p=map(int,sys.argv[1:4]); G=len(sys.argv)>4
def go(f):
    arq=f'/tmp/qd/{f:05d}.jpg'
    if not os.path.exists(arq): return
    im=Image.open(arq); im.load(); g=np.asarray(im.convert('L')); s=g[::4,::4]
    l,n=N.label(s<16)
    if not n: return
    t=np.bincount(l.ravel()); t[0]=0; k=t.argmax()
    if t[k]<2500 or (s[l==k]<9).mean()<.8: return
    R=np.pad(l==k,((14,0),(0,0)),'edge'); R[0]|=(np.maximum.accumulate(R[0])&np.maximum.accumulate(R[0][::-1])[::-1]); R=N.binary_fill_holes(R|np.kron(np.arange(len(R))[:,None]<13,(np.maximum.accumulate(R[0])&np.maximum.accumulate(R[0][::-1])[::-1])[None])); R=N.binary_erosion(R,iterations=2)[14:]; buraco=np.kron(R,np.ones((4,4),bool))
    m=buraco&(g>17)
    if m.sum()<6: return
    q,n=N.label(N.binary_dilation(m,iterations=5)); mx=N.maximum(g*m,q,range(1,n+1)); tam=N.sum(m,q,range(1,n+1)); bom=[i+1 for i in range(n) if mx[i]<130 and tam[i]<4000]
    if not bom: return
    M=np.isin(q,bom)&N.binary_dilation(buraco,iterations=2)
    if G:
        A=np.asarray(im).copy(); A[M]=np.median(A[buraco&~M&(g<17)],axis=0); Image.fromarray(A).save(arq,quality=95,subsampling=im.info.get('ss',0))
    return f,int(m.sum()),float(max(mx)),int(M.sum())
if __name__=='__main__':
    with Pool(2) as P: r=[x for x in P.imap(go,range(a,b,p),8) if x]
    print(len(r),'de',len(range(a,b,p))); print(r[::max(1,len(r)//25)])
