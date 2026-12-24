# Ferramentas dos vídeos longos

Precisa de ffmpeg, Python com numpy e pillow, e three.js 0.188.0 (`NM` aponta pra pasta `node_modules`).
Antes de usar: `export S=<pasta de rascunho> NM=<pasta>/node_modules`.

1. `previa.sh`: imagens das cenas novas, antes de renderizar.
2. `bracos.sh`: braço esticado demais. Batidas entre objetos: `CHECA=1 node render.js <pasta> <quadros> 4`.
3. `python3 som.py` e depois `python3 ferramentas/vozes.py`: falas atropeladas.
4. `node render.js <pasta> <cenas ou quadros> 4`: renderiza só o que mudou.
5. `monta.sh`: confere se falta quadro, monta e mede o mp4.
6. `folha.sh`: olha os quadros prontos.
