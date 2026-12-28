#!/bin/bash
# folha.sh <pasta dos quadros> <saida.jpg> <colunas> <largura> <quadro> [quadro...]: junta fotos numa folha so, para conferir de uma vez
set -e; d=$1; o=$2; c=$3; w=$4; shift 4; a=(); f=; l=; p=; i=0; h=$((w*16/9))
for q in "$@"; do a+=(-i "$d/$(printf %05d "$q").jpg"); f+="[$i]scale=$w:$h[v$i];"; l+="[v$i]"; p+="$((i%c*w))_$((i/c*h))|"; i=$((i+1)); done
[ $i = 1 ] && { ffmpeg -v error -y "${a[@]}" -vf "scale=$w:$h" -q:v 3 "$o"; exit; }
ffmpeg -v error -y "${a[@]}" -filter_complex "$f${l}xstack=inputs=$i:layout=${p%|}:fill=black" -frames:v 1 -q:v 3 "$o"
