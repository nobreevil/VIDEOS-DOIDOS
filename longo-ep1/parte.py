# Uma maquina da fabrica (GitHub Actions) faz uma fatia do video: python3 parte.py <qual> <quantas> [todos | checa | plano1,plano2,...]
# Renderiza os quadros, troca os que sairam com triangulo perdido, limpa o capuz e grava pedacoNN.mp4
import sys,os,json,subprocess,glob,shutil,numpy as np
from PIL import Image
i,n=int(sys.argv[1]),int(sys.argv[2]); QUAIS=sys.argv[3] if len(sys.argv)>3 else 'todos'; os.chdir(os.path.dirname(os.path.abspath(__file__))); Q='/tmp/qd'; os.makedirs(Q,exist_ok=True)
S=json.load(open('falas.json'))['SC']; TOT=round(S[-1][2]*60); PL=[(x[0],max(0,round(x[1]*60)),min(TOT,round(x[2]*60))) for x in S]
if '-' in QUAIS: a,b=map(int,QUAIS.split('-')); F=list(range(a,b+1))   # quadros a-b
elif QUAIS not in ('todos','checa'): so=QUAIS.split(','); F=[f for nm,a,b in PL if nm in so for f in range(a,b)]
else: F=list(range(TOT))
k=len(F); F=F[k*i//n:k*(i+1)//n]
if not F: sys.exit(0)
viz=sorted({g for f in F for g in (f-1,f,f+1) if 0<=g<TOT}); NP=str(os.cpu_count() or 4)
def rende(L,out,np_=NP): subprocess.run(['node','render.js',out,','.join(map(str,L)),np_],check=True)
if QUAIS=='checa': # so confere colisoes e anota o giro das maos, sem renderizar: pedacoNN.txt e maosNN.txt
    f=','.join(map(str,F)); r=subprocess.run(['node','render.js','/tmp/cz',f,NP],env={**os.environ,'CHECA':'1'},capture_output=True,text=True); open(f'/tmp/pedaco{i:02d}.txt','w').write(r.stdout+r.stderr); print(r.stdout[-3000:])
    subprocess.run(['node','render.js','/tmp/cz',f,NP],env={**os.environ,'MAOS':f'/tmp/pedaco{i:02d}.maos.txt'},check=True); sys.exit(0)
rende(viz,Q); falta=[f for f in viz if not os.path.exists(f'{Q}/{f:05d}.jpg')]; assert not falta,falta[:9]
# triangulo perdido: um bloco que pisca num quadro so. Refaz o quadro um tiquinho fora do tempo e fica com o melhor
cortes={a for _,a,_ in PL}; le=lambda p,t:np.asarray(Image.open(p).convert('L').resize(t,Image.BOX),'int16'); M={f:le(f'{Q}/{f:05d}.jpg',(192,108)) for f in viz}; mal=[]
for f in F:
    if f-1 not in M or f+1 not in M or f in cortes or f+1 in cortes: continue
    A,B,C=M[f-1],M[f],M[f+1]; e=np.minimum(abs(B-A),abs(B-C))-abs(C-A); m=e.reshape(9,12,16,12).mean((1,3))
    if m.max()>6: mal.append(f)
print('suspeitos',mal)
if len(mal)>60: mal=mal[:60]
if mal:
    rende([f+d for f in mal for d in (.12,.27,.42)],'/tmp/re'); G=lambda p:le(p,(960,540))
    for f in mal:
        A,C=G(f'{Q}/{f-1:05d}.jpg'),G(f'{Q}/{f+1:05d}.jpg'); r=[]
        for p in [f'{Q}/{f:05d}.jpg']+sorted(glob.glob(f'/tmp/re/*{f}.*.jpg')): B=G(p); e=np.minimum(abs(B-A),abs(B-C))-abs(C-A); r.append((int((e>25).sum()),p))
        if min(r)[1]!=r[0][1] and min(r)[0]<r[0][0]*.5: shutil.copy(min(r)[1],r[0][1]); print('trocado',f,r[0][0],'->',min(r)[0])
for nm,a,b in PL:
    if nm in ('h8','h9','h10','h11','h12','h13'):
        a,b=max(a,F[0]),min(b,F[-1]+1)
        if a<b: subprocess.run(['python3','limpa_capuz.py',str(a),str(b),'1','grava'],check=True)
os.makedirs('/tmp/f',exist_ok=True)
for j,f in enumerate(F): os.symlink(f'{Q}/{f:05d}.jpg',f'/tmp/f/{j:05d}.jpg')
subprocess.run(['ffmpeg','-v','error','-y','-framerate','60','-i','/tmp/f/%05d.jpg','-c:v','libx264','-preset','medium','-crf','15.5','-maxrate','20M','-bufsize','30M','-g','60','-flags','+cgop','-vf','scale=in_color_matrix=bt601:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+bicubic,format=yuv420p','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',f'/tmp/pedaco{i:02d}.mp4'],check=True)
print('pronto',i,F[0],F[-1],os.path.getsize(f'/tmp/pedaco{i:02d}.mp4')/1e6,'MB')
