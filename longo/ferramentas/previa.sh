# Folha com imagens de alguns segundos do video (pelo menos 2 tempos)
# uso: bash ferramentas/previa.sh "12,15.5,20" 3x1 640   -> $S/previa.png
cd "$(dirname "$0")/.."; : "${S:?defina S com uma pasta de rascunho}"; rm -rf "$S/previa"
node render.js "$S/previa" $(python3 -c "import sys;print(','.join(str(int(float(x)*24)) for x in sys.argv[1].split(',')))" "$1") 4 &&
ffmpeg -v error -y -pattern_type glob -i "$S/previa/*.jpg" -vf "scale=${3:-640}:-2,tile=${2:-3x8}" -frames:v 1 "$S/previa.png"
