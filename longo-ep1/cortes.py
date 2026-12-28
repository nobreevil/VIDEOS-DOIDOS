# Corta as gravacoes em falas. Os tempos foram medidos no proprio som (inicio e fim da voz); entre uma fala e outra ha silencio de sobra,
# entao cada corte ganha uma folga antes e depois e nenhuma palavra perde o comeco. Gera cortes.json e confere as bordas
import numpy as np, subprocess, json
from linhas import FALAS
W={
'ka':[.03,3.35,5.04,8.01,9.30,11.11,12.30,15.50,16.37,19.36,20.01,23.16,24.00,26.07,26.80,27.13,27.91,29.49,30.30,33.69,34.28,41.97,42.76,45.64,46.18,46.69,47.34,48.91,49.55,54.05],
'kb':[.12,4.42,6.46,8.06,9.73,11.01,12.33,13.85,15.30,15.73,16.89,24.45,25.68,28.63,29.75,31.69,32.81,35.38,36.30,38.77,39.70,40.99,41.86,42.23],
'kc':[.10,.42,2.16,3.03,4.09,5.94,6.75,9.11,9.95,10.33,11.53,15.48,16.30,18.31,19.20,21.41,22.22,23.87,24.41,25.51,26.28,31.92,32.66,35.48,36.07,38.10],
'kd':[.08,1.76,3.16,6.93,7.84,8.82,9.37,11.40,12.10,14.07,15.15,18.73,19.74,23.35,23.74,25.30,25.71,26.55,26.99,27.38,27.82,28.61,29.01,29.70,30.14,30.96,31.43,33.86,34.20,35.68],
'ke':[.08,3.29,5.09,8.37,9.70,11.66,12.74,14.30,15.29,16.88,17.75,18.36,19.29,21.45,22.30,24.15,24.96,26.63,27.50,30.06,30.68,31.24,31.93,32.60,33.28,34.21,34.86,35.62],
'la':[.08,2.30,3.78,6.42,7.73,10.62,11.62,14.07,14.79,17.23,17.98,19.97,20.65,23.24,23.87,24.81,25.67,27.88,28.45,29.71,30.30,36.55,37.10,38.93,39.46,42.92],
'lb':[.03,4.53,5.34,6.79,7.99,9.89,11.01,12.05,13.10,14.45,15.29,17.48,18.22,19.88,20.70,21.72,22.69,23.46,24.32,29.51,30.37,33.09,33.93,35.40,36.13,37.73,38.31,39.97,40.59,41.39,42.06,47.18,47.90,48.84,49.44,50.74,51.36,52.54],
'da':[.06,2.50,3.66,8.11,9.12,13.13,13.99,15.23,15.98,17.49,18.20,18.67,19.57,21.93,22.42,23.48,24.23,27.74,28.37,30.90,31.53,33.80,34.30,36.12,36.55,37.51,38.11,39.54,40.05,42.43,42.98,45.45,46.09,47.56],
'ma':[.04,2.09,3.35,6.09,7.12,11.83,12.93,15.17,16.17,20.42,21.44,22.95,23.91,27.76,28.83,30.59],
'ia':[.12,4.95,6.25,7.33,8.56,11.63,12.56,14.70,15.89,24.74,25.84,27.73,28.71,30.12,31.16,31.75,32.93,33.56,34.72,38.28]}
SR=48000; out={}; ruim=0; TI=0; PAUSA=.34; DRAMA={'8p','8n','10o','7p','1m','9g','8l','3d'}
for b,T in W.items():
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/bruto/{b}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True).stdout,'f4'); L=FALAS[b]; assert len(T)==2*len(L),(b,len(T),len(L))
    # respiro comprido no meio de uma fala encurta para PAUSA segundos (menos nas falas dramaticas)
    h=SR//100; e=np.sqrt((x[:len(x)//h*h].reshape(-1,h)**2).mean(1)); q=e>max(.003,np.percentile(e,97)*.03); tira=[]
    for i,(k,_) in enumerate(L):
        if k in DRAMA: continue
        j=int(T[2*i]*100)+3; u=j
        while j<int(T[2*i+1]*100)-3:
            if q[j]:
                if (j-u)/100>PAUSA+.06: tira.append((u/100+PAUSA*.6,j/100-PAUSA*.4))
                u=j+1
            j+=1
    y=[]; p=0; m=int(.008*SR)
    for a,z in tira:
        w=x[p:int(a*SR)].copy()
        if y: w[:m]*=np.linspace(0,1,m)
        w[-m:]*=np.linspace(1,0,m); y.append(w); p=int(z*SR)
    w=x[p:].copy()
    if y: w[:m]*=np.linspace(0,1,m)
    y.append(w); x=np.concatenate(y); T=[t-sum(z-a for a,z in tira if z<=t+.001) for t in T]; TI+=sum(z-a for a,z in tira)
    subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','256k',f'audio/{b}.mp3'],input=x.astype('f4').tobytes(),check=True)
    if b=='lb': m7=26.98-sum(z-a for a,z in tira if z<27); 
    for i,(k,_) in enumerate(L):
        a,z=T[2*i],T[2*i+1]; ant=T[2*i-1] if i else 0; pro=T[2*i+2] if i<len(L)-1 else len(x)/SR
        s=max(0,a-min(.10,(a-ant)*.45)); f=min(len(x)/SR,z+min(.20,(pro-z)*.45)); out[k]=[b,round(s,3),round(f,3)]
        y=x[int(s*SR):int(f*SR)]; p=np.sqrt((y**2).mean()); m=int(.03*SR); r=[20*np.log10(max(1e-6,np.sqrt((q**2).mean()))/p) for q in (y[:m],y[-m:])]
        if (r[0]>-24 and s>0) or r[1]>-24: ruim+=1; print('borda com voz:',k,[round(v) for v in r])
out['7mb']=['lb',round(m7-.1,3),out['7m'][2]]  # lembranca da cena 9
json.dump(out,open('cortes.json','w')); print(len(out),'falas,',ruim,'com voz na borda,',round(sum(v[2]-v[1] for v in out.values()),1),'s; tirei',round(TI,1),'s de respiro')
