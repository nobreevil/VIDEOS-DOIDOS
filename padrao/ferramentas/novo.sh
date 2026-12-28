#!/bin/bash
# novo.sh <epNN-nome>: cria a pasta do episodio novo a partir de padrao/ (rodar de qualquer lugar)
set -e; R=$(cd "$(dirname "$0")/../.." && pwd); [ -n "$1" ] || { echo "uso: novo.sh epNN-nome"; exit 1; }; D="$R/$1"; [ -e "$D" ] && { echo "ja existe: $D"; exit 1; }
mkdir "$D"; cd "$R/padrao"; cp -r Poppins-ExtraBold.ttf index.html render.js colisao.js motor.js corpo.js mao.js fisica.js casa.js cidade.js pecas.js telas.js cenas.js som.py gera_falas.py falas.json tempo.js audio "$D/"; echo "criado: $D"
