"""Legendas + som + video final. uso: python montar.py <pasta_frames> <saida.mp4>"""
import sys, os, subprocess, wave, glob
import numpy as np
from PIL import Image, ImageDraw, ImageFont
SRC, OUT = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)); SR = 48000; FPS = 30
fr = sorted(glob.glob(SRC+'/A*.png'))+sorted(glob.glob(SRC+'/B*.png')); NA = len(glob.glob(SRC+'/A*.png')); D = len(fr)/FPS; CUT = NA/FPS
# inicio, fim, texto, destaque (tempos medidos na narracao)
CAP = [(0,.94,'EU ALUGUEI UM',0),(.94,CUT,'HELICÓPTERO',1),(CUT,2.52,'PRA VIGIAR UM',0),(2.52,D,'CHINELO.',1)]
def cap(t):
    for a,b,s,hi in CAP:
        if a <= t < b:
            f = ImageFont.truetype(H+'/Poppins-ExtraBold.ttf', 104 if hi else 66); im = Image.new('RGBA', (1080,260)); d = ImageDraw.Draw(im)
            if hi: d.text((540,130), s, font=f, anchor='mm', fill='#FFC92E', stroke_width=16, stroke_fill='#15172B')
            else:
                w = d.textlength(s, font=f)/2+44; d.rounded_rectangle((540-w,72,540+w,188), 32, fill='#15172B'); d.text((540,130), s, font=f, anchor='mm', fill='white')
            u = (t-a)/.13; k = 1 if u >= 1 or a == 0 else .72+.36*u if u < .8 else 1.008
            if k != 1: im = im.resize((int(1080*k),int(260*k)), Image.LANCZOS)
            return im
# ---- som ----
raw = subprocess.run(['ffmpeg','-v','error','-i',H+'/narracao.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
n = int(D*SR); t = np.arange(n)/SR; v = np.zeros(n); x = np.frombuffer(raw,np.float32)[:n]; v[:len(x)] = x; v /= abs(v).max()
rng = np.random.default_rng(1)
def lp(s, fc): 
    F = np.fft.rfft(s); q = np.fft.rfftfreq(len(s),1/SR); return np.fft.irfft(F/(1+(q/fc)**4), len(s))
heli = lp(rng.normal(size=n),420)*(.25+.75*np.maximum(0,np.sin(2*np.pi*11.5*t))**3); heli /= abs(heli).max()
heli *= np.where(t < CUT, .34, .34*np.exp(-(t-CUT)*7)+.035)
sea = lp(rng.normal(size=n),1500); sea *= .03/abs(sea).max()
mix = heli+sea
def add(s, at, g): 
    global mix; i = int(at*SR); s = s[:max(0,n-i)]; mix[i:i+len(s)] += g*s
q = np.arange(int(.28*SR))/SR; wh = rng.normal(size=len(q)); wh = (wh-lp(wh,900)); wh /= abs(wh).max(); add(wh*np.sin(np.pi*q/.28)**2, CUT-.17, .22)      # whoosh no corte
q = np.arange(int(.35*SR))/SR; add(np.sin(2*np.pi*(55*q+2.2*(1-np.exp(-q*30))))*np.exp(-q*11), CUT, .5)                                               # impacto
add(np.sin(2*np.pi*(260*q+420*q*q))*np.exp(-q*12), 2.56, .20)                                                                                       # pulo do chinelo
add(np.sin(2*np.pi*(130*q-90*q*q))*np.exp(-q*22), 2.81, .35)                                                                                        # aterrissagem
q = np.arange(int(.4*SR))/SR; 
for k,(f0,dt) in enumerate(((880,0),(1320,.0))): add(np.sin(2*np.pi*f0*q)*np.exp(-q*13), CUT+1.27+dt, .07)                                          # guarda encara
env = np.convolve(abs(v), np.ones(2400)/2400, 'same'); mix *= 1-.45*np.clip(env*5,0,1)
y = v*.85+mix; fo = int(.04*SR); y[-fo:] *= np.linspace(1,0,fo); y = np.tanh(y*1.1)*.9
with wave.open(OUT+'.wav','wb') as w: w.setparams((1,2,SR,0,'NONE','')); w.writeframes((y*32767).astype('<i2').tobytes())
p = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r',str(FPS),'-i','-','-i',OUT+'.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=7','-ar','48000','-ac','2',
  '-vf','eq=saturation=1.08:contrast=1.03,scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-crf','16','-preset','medium','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',OUT],stdin=subprocess.PIPE)
for i,f in enumerate(fr):
    im = Image.open(f).convert('RGB').resize((1080,1920)); c = cap(i/FPS+1e-6); im.paste(c, (540-c.width//2, 1478-c.height//2), c); p.stdin.write(im.tobytes())
p.stdin.close(); assert p.wait() == 0; os.remove(OUT+'.wav')
