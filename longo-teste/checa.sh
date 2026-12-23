#!/bin/bash
# ./checa.sh [ultimo_quadro] [passo]  -> lista tudo que esta atravessando alguma coisa, com os quadros
cd "$(dirname "$0")"; CHECA=1 node render.js /tmp/checa $(seq -s, 0 ${2:-5} ${1:-344}) 4 | tee /tmp/checa.txt | grep -v segundos | sed -E 's/^([0-9]+) (.*) ([0-9.]+)$/\2|\1|\3/' | sort -t'|' -k1,1 -k2,2n | awk -F'|' '{n[$1]++;if(!($1 in i))i[$1]=$2;u[$1]=$2;if($3>m[$1]){m[$1]=$3;q[$1]=$2}}END{for(k in n)print k" | "n[k]"x de "i[k]" a "u[k]" | pior "m[k]" em "q[k]}' | sort; tail -1 /tmp/checa.txt
