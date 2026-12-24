# Acha braco esticado alem do tamanho dele. Sem resposta = tudo certo
# uso: bash ferramentas/bracos.sh de_segundo ate_segundo passo_em_quadros
cd "$(dirname "$0")/.."; : "${S:?defina S com uma pasta de rascunho}"
CHECA=1 BRACO=1 timeout 110 node render.js "$S/checa" $(python3 -c "import sys;a=sys.argv;print(','.join(map(str,range(int(float(a[1])*24),int(float(a[2])*24),int(a[3])))))" $1 $2 $3) 4 > "$S/br.txt" || echo "ERRO no teste"
grep -i "erro\|evaluate" "$S/br.txt"; awk 'NF==4 && $2=="braco"{printf "%.1f:%s%s ",$1/24,$3,$4}' "$S/br.txt"; echo
