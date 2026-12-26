"""Monta a abertura de 7 s com a versão musical de 27 s e o WAV da trilha."""
from pathlib import Path
import subprocess as sp
import sys
import numpy as np

video, trilha, efeitos = map(Path, sys.argv[1:4])
sr=48000
def ler(arquivo):
    dados=sp.check_output(['ffmpeg','-v','error','-i',arquivo,'-vn','-ar',str(sr),'-ac','2','-f','f32le','-'])
    return np.frombuffer(dados,np.float32).reshape(-1,2)[:27*sr]

def suave(t,ini,fim):
    x=np.clip((t-ini)/(fim-ini),0,1)
    return x*x*(3-2*x)

# Reaproveita o som de contagem e mantém a mixagem original após a largada.
musica=ler(trilha)
fx=ler(efeitos)
antigo=ler(video)
t=np.arange(7*sr)[:,None]/sr
intro=musica[:7*sr]*.92
intro*=1-.24*suave(t,5.85,6.95)
for segundo in range(2,7):
    tam=int(.21*sr)
    intro[segundo*sr:segundo*sr+tam]+=fx[int(1.5*sr):int(1.5*sr)+tam]*.93
rampa=suave(t[4*sr:],6.73,6.99)
intro[4*sr:]=intro[4*sr:]*(1-rampa)+antigo[:3*sr]*rampa
mix=np.concatenate((intro,antigo[3*sr:]))
assert len(mix)==31*sr
assert np.max(abs(mix))<1
mix.astype('f4').tofile('out/escolha.f32')
sp.run(['ffmpeg','-v','error','-y','-i','out/abertura.mp4','-i',video,'-f','f32le','-ar',str(sr),'-ac','2','-i','out/escolha.f32',
    '-filter_complex','[0:v]setpts=PTS-STARTPTS[a];[1:v]trim=start_frame=180,setpts=PTS-STARTPTS[b];[a][b]concat=n=2:v=1:a=0[v]',
    '-map','[v]','-map','2:a','-c:v','libx264','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-r','60','-c:a','aac','-b:a','224k','-movflags','+faststart','out/escolha.mp4'],check=True)
