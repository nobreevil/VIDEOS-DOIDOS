#!/bin/bash
# Gera o video inteiro. Precisa de: ffmpeg, python3+numpy, node, playwright e three (npm i)
set -e; cd "$(dirname "$0")"; T=${1:-/tmp/ep14}; rm -rf "$T"; python3 som.py | head -1; node render.js "$T" todos 4
ffmpeg -v error -y -framerate 30 -i "$T/%05d.jpg" -i som.wav -af loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000,alimiter=limit=0.82:level=false -ar 48000 -ac 2 -vf "scale=in_range=pc:out_range=tv:out_color_matrix=bt709" -c:v libx264 -crf 17 -preset fast -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart -shortest EP14-velorio.mp4
