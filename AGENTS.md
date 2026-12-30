# VIDEOS DOIDOS: guia para qualquer IA

Este arquivo vale para qualquer assistente (Claude, ChatGPT/Codex, Gemini, Copilot, Cursor e outros). Leia inteiro antes de criar ou mudar um vídeo. É a única fonte das regras: `CLAUDE.md`, `GEMINI.md` e `.github/copilot-instructions.md` só apontam para cá.

São vídeos curtos de comédia em animação 3D para o canal "Na Teoria Funciona" (YouTube Shorts), feitos só com código: three.js para a imagem, Python para o som, ffmpeg para juntar. Sem Blender e sem IA de gerar vídeo.

**Responda sempre em português do Brasil, com linguagem simples.** O dono do projeto é o Nathan.

**Ao finalizar o vídeo, siga a [entrega no Doidos Studio](#entrega), mesmo se a IA não gerar imagens.**

## O padrão

Desde 27/12/2026, o modelo de todo vídeo novo é o **EP31, "Se esse vídeo acabar, o mundo acaba"**:

- vídeo pronto: `ep31-meteoro/EP31-meteoro.mp4`
- fotos de referência: `padrao/referencia/visual-1.jpg` e `visual-2.jpg`. Compare as suas fotos com elas: tem que parecer o mesmo desenho.
- código: `padrao/`, que já é o EP31 inteiro funcionando.

Todo episódio novo começa copiando `padrao/`. Não parta das pastas antigas e não altere episódios prontos.

## A história

1. **Gancho nos 3 primeiros segundos.** A primeira frase já traz o problema ou a ameaça ("Se esse vídeo acabar, o mundo acaba"), e a imagem mostra isso. Nada de introdução.
2. **Prende do início ao fim.** Começo, meio e fim, com uma piada ou virada a cada 3 a 5 segundos, e um motivo na tela para continuar olhando (contagem, barra, perigo chegando).
3. **Looping no final.** A última fala e o último quadro emendam nos primeiros, na imagem e no som. No EP31, termina em "Só não pode esquecer que..." e recomeça em "se esse vídeo acabar...".
4. **Duração:** 45 a 75 segundos, cenas de 2 a 6 segundos, falas curtas.
5. **Protagonista: Kleber.** Indiferente e sem emoção diante do absurdo. A graça é ele reagir pouco.
6. **Um famoso convidado ajuda muito.** Prefira gente conhecida no mundo todo, que criança conhece. Já foram Elon Musk, IShowSpeed e Mark Zuckerberg. Não usar jogador de futebol nem ator americano, e variar o convidado.
   - Aparência: a mais próxima possível da pessoa real, dentro deste estilo de desenho.
   - Personalidade: a mesma da vida real.
   - Voz: original, **nunca clonada**. A descrição do vídeo sempre avisa que é paródia e que as falas são inventadas.
7. **Chamada infantil, de escolher um lado, ligada à piada.** Exemplo: "Quem é do bem, curte e ajuda a segurar. Quem é do mau, só olha." Fica no meio do vídeo, para não quebrar o looping.
8. **Não usar:** tema "nessa cidade", barbeiro, idosa, casamento.

Se o Nathan ainda não aprovou a ideia, mostre o roteiro com as falas e espere a resposta antes de produzir.

## O visual

- 1080x1920, 60 quadros por segundo, 1 amostra por quadro (com 4 fica 4x mais lento e quase igual).
- Bonecos de cabeça grande e perna curta, contorno de desenho, cores quentes, luz de cinema, fundo levemente desfocado.
- Legenda em toda fala (Poppins ExtraBold): azul-clara para o Kleber, branca para os outros, PALAVRAS IMPORTANTES em maiúsculas. Altura 1500, para não ficar atrás dos botões do Shorts.
- Quando o famoso entra, aparece uma etiqueta com o nome.
- Câmera sempre com um movimento leve. Impacto treme a tela por pouco tempo.
- Ninguém parado como estátua: a função `pz` já dá respiração e balanço.

## Arquivos de `padrao/`

| Arquivo | Para que serve |
|---|---|
| `cenas.js` | **o episódio**: poses, objetos e câmera de cada cena. É o que mais muda |
| `gera_falas.py` | duração das cenas, falas, tempos e legendas. Gera `falas.json` |
| `som.py` | junta vozes, trilha e efeitos. Gera `som.wav` e `tempo.js` (boca e legendas) |
| `casa.js` | apartamento e objetos. Objetos novos entram aqui |
| `corpo.js`, `mao.js` | personagens: `kleberC()`, `zuckC()`, `speedC()`, `vizinhoC()` e a base `pessoa()` |
| `motor.js` | luz, sombra, foco, reflexo, texturas. Só mexer para criar textura nova |
| `cidade.js`, `pecas.js`, `cenas-rua.js`, `som-rua.py` | cenário de rua e o exemplo dele, de noite com chão molhado |
| `telas.js`, `fisica.js` | legendas e telas; peso e balanço |
| `colisao.js`, `render.js` | detector de colisões e render |
| `audio/` | vozes e trilha do exemplo. Trocar pelas do episódio |
| `postagem-exemplo.txt` | formato do texto de postagem |
| `ferramentas/` | `novo.sh`, `folha.sh`, `monta.sh`, `pisca.py`, `pulo2.py`, `tempo_por_etapa.js` |

## Preparar o computador

Precisa de Node 18 ou mais novo, Python 3 com `numpy`, `ffmpeg` e `bash`. As bibliotecas ficam **fora do repositório**:

    mkdir -p ~/vd && cd ~/vd && npm init -y && npm i three@0.188.0 playwright && npx playwright install chromium
    export NM=~/vd/node_modules NODE_PATH=~/vd/node_modules

Se o ambiente já tiver o Playwright com o navegador, instale só o `three` e não defina `NODE_PATH`.

Se você não consegue rodar comandos (um chat comum, por exemplo), diga isso ao Nathan. Dá para ajudar com ideia, roteiro e código, mas não diga que renderizou ou testou.

## Passo a passo

1. **Criar a pasta:** `padrao/ferramentas/novo.sh ep32-nome` (o número seguinte ao último episódio) e entrar nela.
2. **Vozes e trilha.** Feitas na ElevenLabs, modelo `eleven_v4`, em `audio/`. Vozes: Kleber `oArP4WehPe3qjqvCwHNo`, Elon `qFUlzR6oDn8rdvk5O5jr`, Speed `O4zHchxaTYyyLhoM3tNt`, Zuckerberg `Xw47SCqctnN3FVu8IhG8`, vizinho `oSHjab50V5OS5WLcJC5j`. Sem acesso à ElevenLabs, peça os áudios ao Nathan; não troque a voz do Kleber por conta própria.
3. **Tempos:** em `gera_falas.py`, preencher `SC` (cenas e durações) e `F` (arquivo, início e fim no áudio, cena, quando entra, quem fala, volume, legendas). Em `som.py`, trocar os nomes dos áudios na linha `A={...}` e escrever os efeitos entre `#CENAS` e `#FIM`. Rodar `python3 gera_falas.py && python3 som.py`. "ENCOSTA" quer dizer que duas falas se atropelam.
4. **Cenas:** em `cenas.js`, trocar o conteúdo de `G`. Cada cena é `nome: [(s,t,tv) => {o que acontece}, s => câmera]`, onde `s` é o tempo da cena e `t` o tempo do vídeo. Os nomes são os mesmos de `SC`. A barra do vídeo no topo, o meteoro e o contador são da história do EP31: tire o que não for da sua (a barra e a etiqueta do nome ficam na função `camada`).
5. **Fotos de teste:** `node render.js /tmp/fotos 30,150,260 4` e `../padrao/ferramentas/folha.sh /tmp/fotos /tmp/folha.jpg 3 400 30 150 260`. O último número do render é quantos núcleos usar. **Olhe as fotos**: rosto, mãos, sombras, ninguém cortado ou tapado, famoso parecido.
6. **Conferir tudo sem renderizar:** `CHECA=1 node render.js /tmp/checa todos 4 > /tmp/checa.txt`. Tem que dar zero colisões na tela. Depois, trancos nas juntas: `python3 ../padrao/ferramentas/pulo2.py /tmp/checa.txt` (número alto só em queda, batida ou passo).
7. **Render completo, uma vez só:** `node render.js /tmp/quadros todos 4`. Mais ou menos 0,3 s por quadro com 4 núcleos, ou 16 minutos para 55 s. Se houver limite de tempo, faça em blocos: `node render.js /tmp/quadros a1,a2,b1 4`. Se uma cena sair errada, refaça só ela.
8. **Montar:** `../padrao/ferramentas/monta.sh /tmp/quadros som.wav EP32-nome.mp4`. Ele avisa se faltar quadro.
9. **Conferir o vídeo:** `python3 ../padrao/ferramentas/pisca.py EP32-nome.mp4` (picos só nos cortes), o último quadro ao lado do primeiro, e as falas audíveis por cima da trilha.
10. **Entregar:** ver "Entrega".

## Regras do código

- Eixos: x para a direita, y para cima, z para a câmera. O chão é y = 0. Kleber tem uns 4,4 de altura.
- Pose: `pz('k', tv, {x, z, yaw}, {me, md, cab, olhar, boca, lid, ...})`. `me` e `md` são as mãos esquerda e direita em `[x, y, z]` a partir do corpo; `pega2` prende as mãos em pontos do cenário.
- Para mudar de uma pose para outra, use `passa(poseA, poseB, k)`. Troca seca dá tranco.
- Tudo depende só do tempo do quadro. Nunca use `Math.random()` nem guarde estado de um quadro para o outro: os quadros são feitos fora de ordem. Para sorteio, use `rnd(semente)`.
- Personagem novo: em `corpo.js`, com `pessoa()` e um rosto em `ROSTOS`. Quem é feito de outro jeito não é conferido como personagem.
- Manter `export { X, S }` em `cenas.js` (`X` são os personagens, `S` os objetos).
- Borrão da câmera: a matriz da câmera de 1/60 s atrás vai em `cfg.pvAnt`, sem atravessar cortes. A função `monta` já faz.
- Rua molhada: `rua(sc, true)` e `cfg.espelho = S.rua.chao`; `cfg.chaoZ` é o fundo desse chão. Rua seca: `rua(sc)` e `cfg.espelho = null`. Noite com janelas acesas: `U.noite.value = 1`; dia: `0`.
- Textura pesada que não muda se calcula uma vez e se guarda (ver `assaLua`).

### Colisões

O detector roda sozinho em todo render e **barra** cenas inteiras se algo atravessar um personagem na tela. Em fotos avulsas, só avisa. O relatório fica em `<saida>/colisoes.txt`.

- Corrija a cena. Não use `MESMO_ASSIM=1` para passar por cima.
- Contato de propósito (sentar, colher na boca) vai em `export const contatos`, com limite de fundura.
- Fumaça, chuva e luz: `objeto.userData.semColisao = 1`.
- Ele não vê objeto contra objeto, cabelo, chapéu nem roupa solta. Isso se confere nas fotos.

### Como fazer o looping

- **Relógio:** a última cena usa `tv = t - DUR`. Assim, respiração, fogo e tudo que balança chega ao fim no mesmo ponto em que começa. A função `monta` já faz isso com a última cena de `SC`.
- **Pose e objetos:** os mesmos no fim da última cena e no começo da primeira.
- **Câmera:** a última termina parada exatamente onde a primeira começa (`C0`).
- **Fala:** grave a última e a primeira frase juntas, na mesma tomada, e corte no meio.
- **Som:** `som.py` já põe a sobra do áudio por cima do começo. Não faça a música sumir no final com silêncio; deixe um som contínuo passando pela emenda.
- **Prova:** a diferença entre o último quadro e o primeiro tem que ser parecida com a de dois quadros vizinhos, fora a legenda.

## Vídeo longo (deitado, 1920x1080)

O modelo é a pasta `longo-ep1/`. O que o Nathan já reprovou e como ficou resolvido:

- **Gestos** (`atua.js`): movimento copiado de gente real ficou com cara de boneco solto. O braço descansa ao lado do corpo, e a mão só sobe quando a fala pede, pela tabela `GESTO` (fala, tipo de gesto, momento), e desce logo. Nada de mão levantada ou balançando sem motivo nas cenas.
- **Boca** (`visemas.py`): não abrir só pelo volume da voz. O programa acha cada som dentro do áudio e dá o formato certo (fechada em M, B e P, redonda em O e U). Rodar antes de `roteiro.py`.
- **Cabeça**: uma posição por fala, trocando devagar, e aceno só nas sílabas mais fortes. Piscada a cada 3 segundos, mais ou menos.
- **Rostos** (`ROSTOS` em `corpo.js`): todos na família do Kleber: cabeça larga e curta, olho grande e escuro meio coberto pela pálpebra, nariz pequeno, boca perto do nariz.
- **Ordem:** `cortes.py`, `visemas.py`, `roteiro.py`, `som.py`; antes do render, medir as mãos com `MAOS=arquivo` e rodar `alisa_maos.py`. Se mudar um rosto, refazer as fotos da história (`fotos.js`, `fotos.py`).
- Mudança grande de visual ou movimento: mostrar um teste de uns 30 segundos antes de renderizar tudo.

## Entrega

**Todo vídeo final, inclusive episódio longo, vai para o Doidos Studio.** Siga [o procedimento de entrega](doidos-studio/README.md). Prepare MP4, capa conforme [o padrão visual](padrao/thumbs.md) e textos próprios para YouTube, Instagram e TikTok. Confira a presença do vídeo, a capa e os seis campos no app. Informe o ID e a etapa. Essa entrega não autoriza postar nas redes.

Sem gerador de imagens, mande ao Nathan o prompt completo específico do episódio, pronto para colar em outra IA. Salve também em `prompt-thumb.txt`. Envie o vídeo com um quadro provisório e a etapa **Capa pendente**. Assim que receber a arte final, substitua a provisória no mesmo registro. Se faltar acesso, entregue os arquivos e o comando, informe a pendência e nunca declare um envio sem confirmação.

- Na pasta do episódio: o código, `audio/`, `EPNN-nome.mp4` (menos de 100 MB) e `EPNN - Título.txt`, no formato de `padrao/postagem-exemplo.txt` (título com emoji e #shorts, descrição, chamada, aviso de paródia, hashtags, tags). Não envie `som.wav` nem os quadros.
- Acrescente o episódio no fim de `drive/episodios.json`.
- Trabalhe em um branch e abra uma PR. **Só junte na `main` com o ok do Nathan.**
- Diga o que foi conferido de verdade e o que não foi.
- Se um episódio novo trouxer algo útil para os próximos (cenário, objeto, personagem, truque), leve para `padrao/` e atualize este guia.
