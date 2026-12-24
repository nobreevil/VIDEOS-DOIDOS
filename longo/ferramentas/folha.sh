# Folha com quadros que ja foram renderizados
# uso: W=440 bash ferramentas/folha.sh pasta_dos_quadros saida.png colunas 100 200 300
q=$1; o=$2; c=$3; shift 3; d=$(mktemp -d); i=0
for f in "$@"; do ln -s "$(realpath "$q")/$(printf %05d $f).jpg" "$d/$(printf %03d $i).jpg"; i=$((i+1)); done
ffmpeg -v error -y -i "$d/%03d.jpg" -vf "scale=${W:-384}:-1,tile=${c}x$(( (i+c-1)/c ))" -frames:v 1 "$o"; rm -r "$d"
