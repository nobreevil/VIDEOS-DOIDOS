# Corta as gravacoes em falas: tempos das palavras (dados pela ElevenLabs) ajustados no silencio mais proximo. Gera cortes.json
import numpy as np, subprocess, json
W={
'k1':[('1a',.08,3.6),('1b',5.52,8.72),('1c',10.32,10.8),('2a',11.84,15.76),('2b',16.72,24.64),('2c',25.88,28.8),('2d',29.72,30.32),('2e',30.95,32.8),('2f',33.5,37.24),('3a',37.6,39.16),('3b',39.51,41.2),('3c',41.84,42.72),('3d',43.18,50.48),('3e',51.26,54.1)],
'k2':[('4a',.08,2.74),('4b',4.44,4.72),('5a',5.92,6.34),('5b',7.52,8.48),('5c',9.6,11.65),('5d',12.56,15.06),('5e',16.16,16.66),('5f',17.8,22.73),('6a',23.76,25.67),('6b',26.64,28.32),('6c',29.4,35.6),('6d',36.52,39.6),('6e',40.52,42.8),('7a',43.68,47.21),('7b',48.24,49.67),('7c',50.6,53.04)],
'k3':[('8a',.08,1.14),('8b',2.32,2.74),('8c',3.92,4.87),('8d',5.76,6.71),('8e',7.52,9.22),('8f',10.4,11.27),('10a',12.24,12.79),('10b',13.68,14.63),('10c',15.44,16.42),('10d',17.44,18.32)],
'l1':[('1l',.08,1.4),('1m',2.67,4.9),('3l',6.16,9.24),('3m',9.84,12.51),('3n',13.52,15.14),('3o',16.0,16.82),('4l',17.92,20.64)],
'l2':[('5l',.08,6.88),('5m',8.61,10.24),('5n',11.96,15.52),('5v',17.1,20.72),('5w',21.49,22.8),('5o',24.16,26.72),('5p',27.75,29.04),('5q',30.29,31.63),('5r',32.53,34.96)],
'l3':[('7l',.4,1.52),('7m',2.93,8.67),('7n',9.96,12.87),('7o',13.9,15.76),('7p',16.88,22.4),('9l',24.24,25.92)],
'd1':[('2l',.27,2.64),('2m',3.6,7.88),('2n',8.72,9.83),('4m',10.64,14.2),('4n',15.02,16.96),('4o',17.35,20.24),('9m',20.64,23.44),('9n',23.84,25.68)],
'm1':[('6l',.08,2.12),('6m',4.3,6.84),('6n',8.08,12.76),('6o',13.97,18.76),('6p',19.59,21.64),('10l',22.4,25.84)],
'i1':[('8l',.08,4.52),('8m',5.64,6.76),('8n',7.92,10.42),('8o',11.68,14.11),('8p',15.12,22.98),('10m',24.16,25.52),('10n',25.84,27.14),('10o',27.68,31.2)]}
SR=48000; out={}
for b,ls in W.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{b}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4'); h=480; n=len(x)//h
    e=np.sqrt((x[:n*h].reshape(n,h)**2).mean(1)); e=np.convolve(e,np.ones(3)/3,'same'); lim=max(.0035,np.percentile(e,97)*.022); q=e>lim
    for i,(k,a,z) in enumerate(ls):
        lo=(ls[i-1][2]+a)/2 if i else 0; hi=(ls[i+1][1]+z)/2 if i<len(ls)-1 else n/100
        # inicio: recua enquanto houver som; fim: avanca enquanto houver som, sem passar do meio do intervalo
        lo=max(lo,a-.35); hi=min(hi,z+.55); j=[t for t in range(int(lo*100),min(n,int(hi*100))) if q[t]]
        s=max(0,j[0]/100-.04); f=min(n/100,j[-1]/100+.09); ini=j[0]==int(lo*100); fim=j[-1]>=min(n,int(hi*100))-1
        out[k]=[b,round(s,3),round(f,3)]
        if (ini and lo>0) or (fim and hi<n/100-.02): print('olhar',b,k,'inicio colado' if ini else '','fim colado' if fim else '',round(lo,2),round(hi,2),e[j[0]].round(4),e[j[-1]].round(4),lim.round(4))
out['4m'][2]=14.25; out['4n'][1]=14.97
json.dump(out,open('cortes.json','w')); print(len(out),{k:round(v[2]-v[1],2) for k,v in out.items()}, sum(v[2]-v[1] for v in out.values()))
C=json.load(open('cortes.json')); C['7mb']=['l3',5.50,8.72]; json.dump(C,open('cortes.json','w'))  # lembranca da cena 9
