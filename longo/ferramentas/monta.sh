# Junta os quadros com o som no mp4 final (1080p, abaixo de 100 MB) e confere
# uso: bash ferramentas/monta.sh pasta_dos_quadros saida.mp4   (rode antes: python3 som.py)
cd "$(dirname "$0")/.."; set -e; : "${S:?defina S com uma pasta de rascunho}"
python3 - "$1" <<'P'
import os,sys
n=sorted(int(f[:5]) for f in os.listdir(sys.argv[1]) if f.endswith('.jpg')); falta=sorted(set(range(n[-1]+1))-set(n))
if falta: sys.exit(f'faltam quadros: {falta[:20]}')
P
ffmpeg -v error -y -i som.wav -af loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000 -ar 48000 -ac 2 "$S/mix.wav"
ffmpeg -v error -y -framerate 24 -i "$1/%05d.jpg" -i "$S/mix.wav" -vf scale=in_range=pc:out_range=tv:out_color_matrix=bt709 -c:v libx264 -crf 27 -maxrate 1500k -bufsize 4000k -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest "$2"
ls -l "$2"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$2"
ffmpeg -i "$2" -af silencedetect=n=-50dB:d=1,volumedetect -vn -f null - 2>&1 | grep -E "silence|_volume" || true
echo PRONTO
