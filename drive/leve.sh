#!/bin/bash
# leve.sh <entrada.mp4> <saida.mp4>: versao HEVC de ate ~6,5 MB, que cabe no envio direto para o Drive
set -e; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$1"); K=$(python3 -c "print(int(6.4*8000/$D-100))"); P=$(mktemp -d)
for n in 1 2; do X=(-an -f null /dev/null); [ $n = 2 ] && X=(-c:a aac -b:a 96k -movflags +faststart "$2")
ffmpeg -v error -y -i "$1" -c:v libx265 -preset fast -b:v ${K}k -tag:v hvc1 -pix_fmt yuv420p -x265-params "pass=$n:stats=$P/s:log-level=error:pools=4" "${X[@]}"; done
rm -rf "$P"
