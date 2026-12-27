# VIDEOS DOIDOS

Vídeos de comédia em animação 3D (three.js, sem Blender). Responder sempre em português do Brasil, com linguagem simples.

## Visual padrão (desde 25/12/2026)

O visual aprovado é o da pasta `padrao/` (veio da prévia `teste-lua/teste-lua-rapido.mp4`). Todo episódio novo começa copiando `padrao/` para `epNN-nome/`. Não partir das pastas antigas nem alterar episódios prontos.

- `motor.js`: luz, sombras, reflexo, foco, borrão da câmera, acabamento
- `corpo.js` e `mao.js`: personagens e mãos | `fisica.js`: peso e balanço
- `cidade.js` e `pecas.js`: cenários | `telas.js`: legendas
- `colisao.js`: detector de colisões, liga sozinho no `render.js`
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

## Conferir antes do render completo

1. Fotos de cada cena: rosto, mãos, sombras, ninguém cortado ou tapado.
2. Colisões: o detector (`colisao.js`) roda sozinho em todo render, sem configurar nada, e **barra o render** de cena inteira ou `todos` se algo atravessar personagem na tela. Em fotos de teste ele só avisa.
   - Só conferir: `CHECA=1 node render.js <saida> todos 4` (uns 4 min para 75 s de vídeo). Relatório em `<saida>/colisoes.txt`, com quadros, fundura e posição.
   - Confere corpo contra objetos, contra outros personagens e contra o próprio corpo. A mão pode segurar coisa fina (corda, cabo, copo).
   - Corrigir a cena. Só o contato de propósito (sentar, entrar na sopa) vai em `export const contatos` no `cenas.js`, com limite de fundura e de quadros. Chuva, fumaça e luz: `objeto.userData.semColisao = 1`.
   - Manter `export { X, S }` no `cenas.js` (dá nome às coisas no relatório) e criar os personagens com `pessoa()` do `corpo.js`; personagem feito de outro jeito conta como objeto.
   - Não confere: objeto contra objeto, cabelo, chapéu e roupa solta. Isso é nas fotos.
3. Trancos nas juntas: `ferramentas/pulo2.py` lê a saída da `checa` do `ep28-baloes/cenas.js` e o `tempo.js` do episódio.
4. Depois do render: quadros faltando e `ferramentas/pisca.py video.mp4` (picos só nos cortes e em movimento rápido de câmera).

Um render completo só, cena por cena; se uma sair errada, refazer apenas ela. Arquivo final com menos de 100 MB.
