#!/bin/bash
# monta.sh <pasta dos quadros> <som.wav> <saida.mp4>: confere se falta quadro e junta imagem e som (1080x1920, 60 fps, menos de 100 MB)
set -e; n=$(ls "$1" | grep -c '^[0-9]*\.jpg$'); u=$(ls "$1" | grep '^[0-9]*\.jpg$' | tail -1); u=$((10#${u%.jpg}+1)); [ "$n" = "$u" ] || { echo "FALTAM $((u-n)) quadros"; exit 1; }
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$2"); python3 -c "import sys; sys.exit(abs($n/60-$d) > .02)" || { echo "som ($d s) e imagem ($n quadros) com duracoes diferentes"; exit 1; }
k=$(python3 -c "print(min(13000,int(92*8000/$d)-300))")
ffmpeg -v error -y -framerate 60 -i "$1/%05d.jpg" -i "$2" -c:v libx264 -preset medium -crf 18 -maxrate ${k}k -bufsize $((k*3/2))k -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart -shortest "$3"
echo "$n quadros, $(($(stat -c %s "$3" 2>/dev/null || stat -f %z "$3")/1000000)) MB: $3"
