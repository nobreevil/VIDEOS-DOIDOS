# Mostra onde duas falas tocam ao mesmo tempo (usa o tempo.js feito pelo som.py)
import json, os
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tempo.js')).read()
E = json.loads(t[len('export default '):].strip().rstrip(';'))['env']
r = [round(f/24, 2) for f in range(min(map(len, E.values()))) if sum(v[f] > .12 for v in E.values()) > 1]
print('falas atropeladas:', r or 'nenhuma')
