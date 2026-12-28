# corta a silhueta do Kleber (e do irmao) das fotos. Uso: fotos.py <pasta dos quadros>
import sys,json,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
D=sys.argv[1]; N=['p1','p2','p3','p4','p5','p6','p7','p8','pm','pi','pt','pc']
le=lambda i:Image.open(f'{D}/{i:05d}.jpg').convert('RGB')
def mancha(a,b,it=7):
    d=np.abs(np.asarray(a.filter(ImageFilter.GaussianBlur(1.5)),np.int16)-np.asarray(b.filter(ImageFilter.GaussianBlur(1.5)),np.int16)).max(2)
    m=d>26; m=nd.binary_closing(m,iterations=it); m=nd.binary_fill_holes(m); m=nd.binary_opening(m,iterations=9); l,n=nd.label(m)
    if n>1: t=nd.sum(m,l,range(1,n+1)); m=np.isin(l,[i+1 for i,x in enumerate(t) if x>.12*t.max()])
    return Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))
CORTE={'p5':(0,.80),'pi':(.17,1),'pic':(0,.86)}
def furo(a,b,n='',sem=None):
    m=mancha(a,b,20 if n in('p3','p8','pm') else 7); q=CORTE.get(n)
    if q: k=np.asarray(m).copy(); k[int(.85*a.height):,:int(.31*a.width)]=0; k[:,:int(q[0]*a.width)]=0; k[:,int(q[1]*a.width):]=0; m=Image.fromarray(k)
    if sem is not None: # o pacote de biscoito continua na foto, por cima do buraco
        d=np.abs(np.asarray(a,np.int16)-np.asarray(sem,np.int16)).max(2)>30; A=np.asarray(a,np.int16); d&=(A[...,0]-A[...,2])>70; d=nd.binary_opening(nd.binary_fill_holes(nd.binary_closing(d,iterations=3)),iterations=6); l,k=nd.label(d); d=l==(1+int(np.argmax(nd.sum(d,l,range(1,k+1))))) ; m=Image.composite(Image.new('L',a.size,0),m,Image.fromarray((d*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))); b=Image.composite(a,b,Image.fromarray((d*255).astype(np.uint8)))
    W,H=a.size; papel=Image.new('RGB',a.size,(246,240,226)); borda=np.asarray(m.filter(ImageFilter.GaussianBlur(16)),np.float32)/255; p=np.asarray(papel,np.float32)*(.80+.20*borda[...,None]**1.5); o=Image.composite(Image.fromarray(p.astype(np.uint8)),b,m); return o
for i,n in enumerate(N):
    a,b,c=le(i*3),le(i*3+1),le(i*3+2); s=lambda im,k:im.resize((1280,720),Image.LANCZOS).save(f'fotos/{n}{k}.jpg',quality=90)
    s(a,'a'); s(furo(a,b,n,c if n in N[:8] else None),'b')
    if n=='pi': s(furo(a,c,'pic'),'c')
