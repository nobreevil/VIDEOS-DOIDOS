# VIDEOS DOIDOS

Vídeos de comédia em animação 3D (three.js, sem Blender). Responder sempre em português do Brasil, com linguagem simples.

## Visual padrão (desde 25/12/2026)

O visual aprovado é o da pasta `padrao/` (veio da prévia `teste-lua/teste-lua-rapido.mp4`). Todo episódio novo começa copiando `padrao/` para `epNN-nome/`. Não partir das pastas antigas nem alterar episódios prontos.

- `motor.js`: luz, sombras, reflexo, foco, borrão da câmera, acabamento
- `corpo.js` e `mao.js`: personagens e mãos | `fisica.js`: peso e balanço
- `cidade.js` e `pecas.js`: cenários | `telas.js`: legendas
- `cenas.js` e `som.py`: exemplo que funciona (a prévia da lua); trocar pelo episódio
- Exemplo de episódio completo, com falas, voz e mixagem: `ep28-baloes/` (`cenas.js`, `gera_falas.py`, `som.py`)

O que faz parte do padrão:
- 1080x1920, 60 fps, **1 amostra por quadro** (`SUB = 1`). Com 4 fica 4x mais lento e quase igual.
- Borrão da câmera feito na imagem pronta: antes de `desenhar`, guardar em `cfg.pvAnt` a matriz da câmera de 1/60 s atrás, sem atravessar cortes (ver `quadroT`).
- Chão molhado com reflexo real: `rua(sc, true)` e `cfg.espelho = S.rua.chao`. Chão seco: `rua(sc)` e `cfg.espelho = null`. O reflexo só é calculado nas linhas onde há chão; `cfg.chaoZ` é o fundo desse chão.
- Noite com janelas acesas: `U.noite.value = 1`. Dia: `0`.
- Textura pesada e que não muda se calcula uma vez e se guarda (ver `assaLua`).

## Renderizar

Precisa de `three@0.188.0` instalado fora do repositório, com `NM` apontando para o `node_modules`.

    NM=/caminho/node_modules node render.js <saida> 30,150,260 4   # fotos de teste
    NM=/caminho/node_modules node render.js <saida> todos 4        # tudo

Ritmo medido: 336 quadros em 166 s com 4 núcleos (uns 37 min para 75 s de vídeo). Se ficar mais lento, medir com `ferramentas/tempo_por_etapa.js <pasta>`.

### Na nuvem (usar sempre para o episódio inteiro)

O GitHub desenha em 19 máquinas ao mesmo tempo, de graça. Editar `ferramentas/nuvem/pedido.json`, somar 1 em `n`, commit e push; o vídeo volta como commit na pasta do episódio (`git pull`).

    {"pasta":"ep30-lua","video":"EP30-nome","modo":"video","cenas":"todas","previa":true,"maquinas":19,"n":5}

- `"previa": true`: 612 px e 30 quadros, só para ver história e ritmo (20 min para 174 s). Mandar para o usuário antes do HD e não deixar no repositório. `false`: HD (`"hevc": true` para vídeo longo caber em 100 MB).
- `"cenas": "a1,c3"`: refaz só essas; as outras ficam guardadas de uma vez para a outra. Só vale se a duração das cenas não mudou.
- `"modo": "checa"`: roda a `checa` em todos os quadros e devolve `checagem.txt`.
- Um push novo do pedido cancela o que estiver rodando.

## Conferir antes do render completo

1. Fotos de cada cena: rosto, mãos, sombras, ninguém cortado ou tapado.
   - Ampliar as mãos e o objeto: dedos envolvendo de verdade, objeto virado para quem usa. Para colar a mão num ponto, usar `gruda` (ver `ep30-lua/cenas.js`).
   - Toda ação tem resultado visível (puxou a corda, o que está na ponta se mexe).
   - Bordas do cenário em toda câmera, de cima também: nenhum vazio. Cenário novo a cada episódio, não reaproveitar a rua (exemplo fechado em 360 graus: `ep30-lua/vila.js`).
2. Nada atravessando personagem, em todos os quadros: `CHECA=1 node render.js <saida> todos 1` chama a função `checa` do `cenas.js`. A do `padrao/` é um exemplo só com corda, poste e mãos contra cabeça, tronco e coxas: incluir cada objeto do episódio, e também braços e canelas.
3. Trancos nas juntas: `ferramentas/pulo2.py` lê a saída da `checa` do `ep28-baloes/cenas.js` e o `tempo.js` do episódio.
4. Depois do render: quadros faltando e `ferramentas/pisca.py video.mp4` (picos só nos cortes e em movimento rápido de câmera).

Um render completo só, cena por cena; se uma sair errada, refazer apenas ela. Arquivo final com menos de 100 MB.

## Aplicativo do canal (Doidos Studio)

Fica em `docs/` e é publicado pelo GitHub Pages em https://nobreevil.github.io/VIDEOS-DOIDOS/ (sem servidor; substitui a versão antiga, que era hospedada pelo ChatGPT). Todo episódio pronto também vai para ele:

    python3 docs/publicar.py epNN-nome/EPNN-nome.mp4 --seg 12.5 --capa "LINHA BRANCA|LINHA AMARELA"

- Lê o `.txt` de postagem da pasta e, se houver, `redes.json` com as legendas de Instagram e TikTok.
- `--seg` é o segundo do vídeo usado na capa (sem entregar o final). Olhar `docs/capas/` antes de enviar.
- O site é público e tem limite de 1 GB: só cópias leves em `docs/videos/`. O HD é baixado direto do repositório.
