#!/bin/bash
# ./fazer.sh pasta_dos_quadros [cena1,cena2]   (precisa de ffmpeg, python3+numpy, node, playwright e three)
set -e; cd "$(dirname "$0")"; T=${1:-/tmp/longo}; [ -n "$2" ] || rm -rf "$T"
python3 som.py; node render.js "$T" "${2:-todos}" 4
N=$(python3 -c "import re;print(round(float(re.search(r'DUR=([0-9.]+)',open('som.py').read())[1])*24))"); for i in $(seq 0 $((N-1))); do f=$(printf %05d $i); [ -s "$T/$f.jpg" ] || { echo "falta o quadro $f"; exit 1; }; done
ffmpeg -v error -y -framerate 24 -i "$T/%05d.jpg" -i som.wav -af loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000 -ar 48000 -ac 2 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:v libx264 -crf 17 -preset veryfast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -movflags +faststart -shortest E-se-voce-parte.mp4
