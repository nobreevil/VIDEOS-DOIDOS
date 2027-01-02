#!/usr/bin/env python3
"""Publica um episodio no Doidos Studio (docs/, GitHub Pages). Rodar na raiz do repositorio, com ffmpeg, ffprobe e Pillow.

  python3 docs/publicar.py ep30-lua/EP30-todo-mundo-dorme.mp4 --seg 32.5 --capa "TODO MUNDO DORME|MENOS EU!"

Textos: le o "EPNN - Titulo.txt" da pasta do video (TITULO, DESCRICAO, TAGS) e, se existir, "redes.json" com "instagram" e "tiktok".
Capa: quadro do segundo --seg com as duas linhas de --capa, ou uma imagem pronta com --imagem. Publicar de novo troca o registro, sem duplicar.
"""
import argparse, glob, json, os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
p = argparse.ArgumentParser(); p.add_argument('video'); p.add_argument('--branch', default='claude/busy-wozniak-os9n9m'); p.add_argument('--nome', help='titulo se nao houver .txt'); p.add_argument('--seg', type=float, default=1.5)
p.add_argument('--capa', default=''); p.add_argument('--zoom', type=float, default=1.25, help='corta a legenda de baixo'); p.add_argument('--foco', type=float, default=.5); p.add_argument('--imagem'); p.add_argument('--caminho', help='caminho do video no GitHub, se for outro'); p.add_argument('--txt'); p.add_argument('--ordem', type=float, help='posicao na lista; maior aparece primeiro (padrao: numero do episodio)'); a = p.parse_args()
rel = a.caminho or os.path.relpath(a.video); pasta = os.path.dirname(rel); ident = pasta.replace('/', '-')
info = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height,avg_frame_rate:format=duration,size', '-of', 'json', a.video])); s = info['streams'][0]; n, d = map(int, s['avg_frame_rate'].split('/'))
W, H, dur = s['width'], s['height'], float(info['format']['duration'])
# textos
txts = [a.txt] if a.txt else [x for x in glob.glob(glob.escape(os.path.dirname(a.video) or '.') + '/*.txt')]; partes = {}
if txts:
    for m in re.finditer(r'^(T[IÍ]TULO|DESCRI[CÇ][AÃ]O|TAGS)[^\n]*:?\s*\n(.*?)(?=^(?:T[IÍ]TULO|DESCRI[CÇ][AÃ]O|TAGS)|\Z)', open(txts[0], encoding='utf-8').read(), re.S | re.M): partes[m[1][0:2].upper()] = m[2].strip()
titulo = partes.get('TÍ') or partes.get('TI') or a.nome or sys.exit('Falta o titulo: use --nome'); desc = partes.get('DE', ''); linhas = desc.split('\n'); hashs = ' '.join(l for l in linhas if l.strip().startswith('#')); desc = '\n'.join(l for l in linhas if not l.strip().startswith('#')).strip()
redes = os.path.join(os.path.dirname(a.video), 'redes.json'); redes = json.load(open(redes, encoding='utf-8')) if os.path.exists(redes) else {}
limpo = re.sub(r'\s*#\w+', '', titulo).strip(); ep = re.match(r'ep(\d+)', pasta)
# capa
capa = f'capas/{ident}.jpg'
if a.imagem: im = Image.open(a.imagem).convert('RGB')
else:
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a.seg), '-i', a.video, '-frames:v', '1', t + '/q.png'], check=True); im = Image.open(t + '/q.png').convert('RGB')
    if a.zoom > 1: w, h = int(W/a.zoom), int(H/a.zoom); x = int((W-w)*a.foco); im = im.crop((x, 0, x+w, h))
im = im.resize((900, 1600) if H > W else (1280, 720), Image.LANCZOS)
if a.capa:
    K = im.width; y = int(im.height*.045)
    for i, l in enumerate(a.capa.split('|')):
        c = int(K*.17) if H > W else int(K*.10)
        while ImageFont.truetype(D + '/Anton.ttf', c).getlength(l) > K*.86: c -= 2
        f = ImageFont.truetype(D + '/Anton.ttf', c); tw = f.getlength(l); hh = int(c*1.5); L = Image.new('RGBA', (K, hh)); g = ImageDraw.Draw(L); x = (K-tw)/2
        g.text((x+c*.05, c*.12+c*.06), l, font=f, fill=(0, 0, 0, 190), stroke_width=int(c*.09), stroke_fill=(0, 0, 0, 190)); g.text((x, c*.12), l, font=f, fill='#ffe000' if i else 'white', stroke_width=int(c*.085), stroke_fill='#0a0714')
        L = L.transform(L.size, Image.AFFINE, (1, .13, -.13*hh/2, 0, 1, 0), Image.BICUBIC); im.paste(L, (0, y), L); y += int(c*1.18)
im.save(os.path.join(D, capa), quality=86, optimize=True)
# copia leve: H.264 que toca em qualquer navegador
video = f'videos/{ident}.mp4'; curto = dur < 180; esc = ('720:-2' if H > W else '-2:720') if curto else ('480:-2' if H > W else '-2:480')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', a.video, '-vf', f'scale={esc}:flags=lanczos', '-c:v', 'libx264', '-preset', 'fast', '-crf', '26', '-maxrate', '1500k' if curto else '900k', '-bufsize', '3000k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '112k', '-movflags', '+faststart', os.path.join(D, video)], check=True)
v = {'id': ident, 'ordem': a.ordem or (float(ep[1]) if ep else 21.5), 'ep': f'EP{ep[1]}' if ep else 'LONGO', 'title': titulo, 'description': desc, 'hash': hashs, 'tags': partes.get('TA', ''), 'instagram': redes.get('instagram') or '\n\n'.join(x for x in (desc or limpo, hashs.replace('#shorts', '#reels')) if x), 'tiktok': redes.get('tiktok') or ' '.join(x for x in (limpo, hashs.replace('#shorts ', '')) if x),
     'duration': round(dur, 1), 'w': W, 'h': H, 'fps': round(n/d), 'mb': round(int(info['format']['size'])/1e6), 'capa': capa, 'video': video, 'hd': f'https://raw.githubusercontent.com/nobreevil/videos-doidos/refs/heads/{a.branch}/{rel}'}
arq = os.path.join(D, 'videos.json'); L = json.load(open(arq, encoding='utf-8')) if os.path.exists(arq) else []; L = [x for x in L if x['id'] != ident] + [v]
L.sort(key=lambda x: x['ordem'], reverse=True); json.dump(L, open(arq, 'w', encoding='utf-8'), ensure_ascii=False, indent=1); print(ident, titulo, os.path.getsize(os.path.join(D, video))//1000, 'kB')
