# Jelly Rush

Motor de animação vertical com Three.js. Este diretório tem suas próprias dependências. O episódio 01 dura 27 s e apresenta Blox, Zippy, Sprout, Drip, Hex e Bunny em seis pontes sobre a água.

## Rodar

Use Node.js 22 ou 24 com npm. Na pasta jelly-rush, execute

```sh
npm ci
npm start
```

Abra http://127.0.0.1:8080 em um navegador com WebGL 2. A reprodução começa muda. Use o botão Som para ativar os efeitos, pause e arraste a barra para inspecionar um instante. A opção `?w=360` reduz o trabalho da GPU.

Para distribuir o player em um arquivo sem servidor, rode `npm run portable` e copie `out/Jelly-Rush.html`. O HTML já contém o Three.js e os efeitos de áudio.

## Renderizar

Use Chromium ou Chrome e FFmpeg com libx264 e AAC no PATH. O navegador padrão é /usr/bin/chromium. A variável CHROME aceita o caminho de outro executável.

```sh
npm run render -- frames 0 2.5 8 19
npm run render -- preview
npm run render -- hd
npm run render -- final
```

O primeiro comando salva imagens JPEG em out/. Os outros geram preview.mp4 (360 × 640, 60 fps), hd.mp4 (720 × 1280, 60 fps) e final.mp4 (1080 × 1920, 60 fps) em out/. O exportador calcula o tempo por índice de quadro, independente da velocidade da máquina. Os efeitos são sintetizados em 48 kHz e codificados em AAC. Rodar o mesmo modo de novo substitui sua saída local.

## Direção visual

A cena 3D usa MSAA com até 4 amostras no alvo de renderização, seguido de suavização adaptativa no plano de foco. As sombras no chão usam uma projeção elíptica orientada pela iluminação e duas manchas de contato que seguem os pés. A abertura e a altura da projeção acompanham a deformação durante os saltos.


A abertura mostra o elenco em duas filas. Na largada a câmera desce até o nível das pontes. Antes de cada queda, o enquadramento se aproxima do competidor e depois segue o mergulho. O plano final acompanha o vencedor e a coroa.

- camera.js escolhe o plano pelo tempo e pela ordem das quedas. O campo de foco corresponde à faixa de profundidade preservada em torno do alvo. lente.js usa a textura de profundidade para desfocar o restante e aplicar brilho nos realces.
- cristal.js cuida da piscina, do cenário e da luz nas pontes. impacto.js anima a lâmina de água e os anéis de cada mergulho. coroa.js monta o prêmio em 3D.
- Os textos usam Baloo 2 com licença SIL OFL 1.1. O player portátil incorpora a fonte e as licenças.

## Criar outro desafio

- Em corrida.js, prova.queda contém os tempos de eliminação na ordem do elenco. Troque o valor Infinity com o tempo de outro personagem para mudar o vencedor. Mantenha um único Infinity e as demais quedas entre a largada e a chegada. Para este cenário, mantenha os tempos em segundos inteiros e a velocidade em 3 para alinhar os saltos com as placas.
- A trajetória é roteirizada. O salto usa uma parábola, a deformação usa oscilação amortecida com compensação de volume e a queda usa aceleração constante. O material mistura a luz do fundo com a cor da gelatina em função da normal e da espessura aparente. A camada dos olhos e da boca permanece opaca. Os choques laterais usam os volumes aproximados dos personagens.
- gel.js constrói as malhas, articula os membros e desenha as expressões. arena.js cria a piscina, os obstáculos e as partículas. placar.js desenha a sobreposição. som.js cria a faixa de efeitos.
- Para substituir a corrida, passe ao motor(canvas, largura, opções) o projeto e as funções palco, pose, enquadrar e hud. Use o formato retornado por estado() para as poses. O palco recebe a cena e o projeto e retorna uma função (tempo, estados). O enquadramento devolve o alvo, largura, elevação e giro em radianos. O HUD fornece uma função (renderizador, tempo). Mantenha os efeitos de player.js e render.js ligados à mesma prova.
- Para permitir busca e exportação reproduzíveis, derive todo movimento do tempo absoluto em segundos. O método quadro(t) desenha um instante sem depender do anterior.

## Verificar

`npm test` testa a câmera e o movimento com seis vencedores, o pouso e o áudio. `npm run verify` empacota o HTML e usa o Chromium em localhost para testar os controles e a repetição de um quadro Full HD depois de um salto temporal.

Com FFmpeg e ffprobe instalados, execute `node validar-video.js out/hd.mp4` após a exportação para verificar a taxa de 60 fps, formato vertical, duração do áudio e duplicações de quadros consecutivos na decodificação.

## Física da V4

Em fisica.js cada perfil segue a ordem do elenco e define massa relativa, frequência angular e amortecimento. A corrida combina arcos balísticos e respostas de mola ao pouso e à impulsão. O motor recalcula cada malha a partir da forma de repouso e aplica uma onda com atraso entre base e topo. As placas cedem no contato e as sombras acompanham o deslocamento.

No mergulho, a rotação inclui o corpo e os pés. A velocidade horizontal vem do instante em que o corredor perde o apoio. A interseção da trajetória de referência com a superfície determina o início das ondas e do efeito sonoro. O modelo é estilizado e mantém a ordem de eliminação roteirizada.

## Contatos da V5

Em corrida.js, prova.encontros define aproximações entre duplas. Cada linha contém o segundo de referência, índice da raia esquerda, índice da direita, velocidades laterais de aproximação e coeficiente de restituição. Os índices começam em zero. Reserve intervalos distintos para os encontros e crie um novo objeto de prova ao editar a configuração, pois o motor guarda as amostras por projeto. Para desligar os contatos, use uma lista vazia.

O motor aproxima os corredores na direção da pista e testa a distância entre os volumes dos corpos a 240 passos por segundo. A troca de impulso atua no eixo lateral. O recuo usa uma mola amortecida. O estreitamento dos corpos, a pausa curta no impacto, o susto e a recuperação são estilizados. Os contatos acionam a câmera, os brilhos e o som sem alterar o roteiro de eliminações.

## Episódio 01 • Seis pontes

A corrida dura 27 segundos. Os nove obstáculos estão definidos em episodio.js, junto com as reações individuais dos corredores. obstaculos.js coloca cada peça na posição da raia no instante do encontro. A animação dos obstáculos, os saltos especiais e as eliminações seguem o roteiro. A resposta lateral das duplas usa o cálculo de impulso do motor.

Blox encara uma luva de boxe. Sprout perde o equilíbrio na casca de banana. Bunny atravessa um muro de blocos e enfrenta outra luva. Zippy precisa calcular dois saltos antes da prensa. Hex olha para o lado quando se aproxima o pêndulo. Drip vence o medo para saltar pelo aro dourado.

Para mudar a história, ajuste juntos os tempos de desafios, gestos e câmeras em episodio.js e camera.js e as quedas em corrida.js. A saída de produção é gerada por `npm run render -- final`. Confira com `node validar-video.js out/final.mp4`.

## Versão de 31 segundos para o TikTok

A abertura opcional de escolha mostra a chamada por dois segundos e conta de cinco a um. O duplo toque é uma curtida no vídeo. O projeto não contabiliza votos por personagem.

Use `npm run render -- abertura` para criar os 420 quadros da abertura. Em seguida, com Python 3, NumPy e FFmpeg, execute `python3 montar-escolha.py episodio-com-musica.mp4 trilha.wav episodio-so-efeitos.mp4`. Os três arquivos de entrada são as versões de 27 s do episódio 01, com a mesma sincronização. O arquivo resultante fica em out/escolha.mp4. A montagem substitui os três primeiros segundos, aproveita o sinal sonoro anterior e mantém o final da mixagem. A renderização padrão do episódio de 27 s continua disponível.
