import subprocess,sys
w,h=108,192
b=subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-vf',f'scale={w}:{h}:flags=area,format=gray','-f','rawvideo','-'],capture_output=True).stdout
n=len(b)//(w*h); F=[b[i*w*h:(i+1)*w*h] for i in range(n)]; r=[]
for i in range(1,n-1):
    d=sum(abs(2*y-x-z) for x,y,z in zip(F[i-1],F[i],F[i+1]))/(w*h); r.append((d,i))
s=sorted(r,reverse=True); print(n,'mediana %.2f'%s[len(s)//2][0],'maiores',[(i,round(d,2)) for d,i in s[:10]])
