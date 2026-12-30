"""Entrega um episódio em revisão. Não publica em redes sociais."""
import argparse
import hashlib
import json
import os
import subprocess
import time
import urllib.parse
import urllib.request
import urllib.error
from pathlib import Path

FIELDS = ('title', 'description', 'hash', 'tags', 'instagram', 'tiktok')
CHUNK = 8 * 1024 * 1024


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def request(path, body=None, check=False):
    base = os.environ.get('DOIDOS_STUDIO_URL', '').rstrip('/')
    key = os.environ.get('DOIDOS_STUDIO_KEY', '')
    url = urllib.parse.urlsplit(base)
    if not key or url.scheme != 'https' or not url.hostname or url.username or url.path or url.query or url.fragment:
        raise SystemExit('Configure DOIDOS_STUDIO_URL e DOIDOS_STUDIO_KEY no ambiente privado.')
    if isinstance(body, (list, dict)):
        body = json.dumps(body).encode()
    headers = {'Authorization': 'Bearer ' + key, 'User-Agent': 'DoidosStudio/1.0',
               'Content-Type': 'application/octet-stream'}
    if check:
        headers['Range'] = 'bytes=0-63'
    req = urllib.request.Request(base + path, body, headers)
    for attempt in range(3):
        try:
            with urllib.request.build_opener(NoRedirect()).open(req, timeout=180) as response:
                return response.read(64) if check else json.load(response)
        except (OSError, urllib.error.HTTPError) as ex:
            status = getattr(ex, 'code', 0)
            if attempt == 2 or (status and status < 500 and status != 429) or path.startswith(('/start', '/finish')):
                raise SystemExit(f'Falha em {path.split("?")[0]} (HTTP {status}). Confira o ambiente e a biblioteca antes de repetir.') from None
            time.sleep(2 ** attempt)


def lookup(uid):
    return next((v for v in request('/list')['rows'] if v['id'] == uid), None)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('video', type=Path)
    cli.add_argument('capa', type=Path)
    cli.add_argument('textos', type=Path)
    cli.add_argument('--prompt', type=Path, help='Inclua se a capa é provisória')
    cli.add_argument('--finalizar-capa', action='store_true')
    cli.add_argument('--validar', action='store_true', help='Teste local, sem envio')
    args = cli.parse_args()
    data = json.loads(args.textos.read_text(encoding='utf-8'))
    for field in FIELDS:
        if not isinstance(data.get(field), str) or not data[field].strip():
            cli.error('Falta ' + field)
    if len(data['title']) > 100 or len(data['description'] + '\n\n' + data['hash']) > 5000:
        cli.error('Revise os limites de título e descrição do YouTube.')
    info = {k: data[k].strip() for k in FIELDS}
    if args.prompt:
        if args.finalizar_capa:
            cli.error('Use a arte final sem --prompt.')
        info['prompt'] = args.prompt.read_text(encoding='utf-8').strip()
        if not info['prompt']:
            cli.error('Prompt vazio.')
    if args.video.suffix.lower() != '.mp4':
        cli.error('Envie um MP4.')
    with args.video.open('rb') as src:
        uid = hashlib.file_digest(src, 'sha256').hexdigest()[:24]
    streams = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams',
                                                 '-of', 'json', args.video]))['streams']
    if not {'audio', 'video'} <= {s['codec_type'] for s in streams}:
        cli.error('Confira se há vídeo e áudio.')
    v = next(s for s in streams if s['codec_type'] == 'video')
    num, den = map(int, v['avg_frame_rate'].split('/'))
    info.update(id=uid, time=int(time.time()*1000), w=v['width'], h=v['height'],
                duration=float(v['duration']), fps=round(num/den, 2), date='',
                status='Capa pendente' if args.prompt else 'Em revisão')
    img = subprocess.check_output(['ffmpeg', '-loglevel', 'error', '-i', args.capa,
                                   '-frames:v', '1', '-q:v', '2', '-f', 'mjpeg', '-'])
    if not img.startswith(b'\xff\xd8') or len(img) > 2_000_000:
        cli.error('Ajuste a capa para até 2 MB.')
    print(uid, info['w'], info['h'], info['duration'], info['status'])
    if args.validar:
        return
    old = lookup(uid)
    query = '?id=' + uid
    if args.finalizar_capa:
        if not old or old.get('status') != 'Capa pendente':
            cli.error('Não encontrei uma capa pendente para este MP4.')
        info = dict(old, status='Em revisão')
        info.pop('prompt', None)
    elif old:
        cli.error('MP4 já cadastrado. Confira o estúdio ou use --finalizar-capa.')
    else:
        upload = request('/start' + query, b'')['upload']
        q = query + '&upload=' + urllib.parse.quote(upload, safe='')
        parts = []
        with args.video.open('rb') as src:
            while chunk := src.read(CHUNK):
                parts.append(request('/part' + q + '&n=' + str(len(parts)+1), chunk))
        if request('/finish' + q, parts)['size'] != args.video.stat().st_size:
            cli.error('Tamanho incorreto após o envio.')
    request('/cover' + query, img)
    request('/meta' + query, info)
    saved = lookup(uid)
    if not saved or any(saved.get(k) != info[k] for k in (*FIELDS, 'status')):
        cli.error('Metadados não confirmados.')
    if request('/cover' + query, check=True) != img[:64] or request('/media' + query, check=True) != args.video.open('rb').read(64):
        cli.error('Confira a capa e o vídeo no estúdio.')
    print('Entrega conferida no Doidos Studio.', uid, saved['status'])


if __name__ == '__main__':
    main()
