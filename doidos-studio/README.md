# Doidos Studio

Sempre que terminar um vídeo, entregue-o na biblioteca privada do canal. A publicação nas redes é uma decisão separada do Nathan. Leia também [AGENTS.md](../AGENTS.md).

## Entrega para Claude, Codex, Gemini e outras IAs

1. Confira o MP4 final com áudio, legenda e corte aprovados. Mantenha os arquivos de entrega em `entregas-privadas/EPxx/`, fora do Git.
2. Leia [o padrão das capas](../padrao/thumbs.md). Produza uma thumb para a história real. Use 9:16 nos Shorts e 16:9 nos longos. Revise identidade, proporções, ortografia e leitura na tela pequena. Preserve qualquer arte já aprovada.
3. Use [textos.exemplo.json](textos.exemplo.json) como modelo de estrutura. Reescreva tudo em português do Brasil para o episódio atual, sem revelar o final. Use título, descrição, hashtags e tags separadas por vírgulas para o YouTube. Escreva duas legendas independentes com hashtags, uma para Instagram e outra para TikTok. Confira se todas as afirmações aparecem no vídeo.
4. Na raiz do repositório, com Python 3.11+, FFmpeg e FFprobe, execute os comandos abaixo. Ajuste a pasta do episódio. O primeiro valida sem rede. O segundo envia, lê a biblioteca e verifica os textos e o início dos dois arquivos.

```sh
D=entregas-privadas/EP34
python3 doidos-studio/importar.py "$D/final.mp4" "$D/capa.jpg" "$D/textos.json" --validar
python3 doidos-studio/importar.py "$D/final.mp4" "$D/capa.jpg" "$D/textos.json"
```

5. Abra o vídeo no estúdio se tiver acesso à interface. Verifique reprodução, capa e as três abas. Informe ID, etapa e verificações feitas. Se não houver acesso ou a API falhar, entregue os arquivos e o comando exato e indique o que falta. Evite duplicatas. O mesmo MP4 gera o mesmo ID no importador. Um novo corte gera outro ID.

## Se a IA não gera imagens

Se já existe capa aprovada, use-a. Caso contrário, escreva um prompt completo em `prompt-thumb.txt` e **envie o texto ao Nathan na conversa**, pronto para colar no gerador de imagens. Inclua a referência visual que ele deve anexar. Nunca entregue só um modelo com lacunas.

Exemplo para o episódio da fila, a adaptar à história e à fase do personagem

> Crie uma thumbnail vertical 1080 × 1920 para YouTube Shorts. Use a imagem aprovada do Kleber em anexo como referência de rosto, cabelo, proporções e roupa. Animação 3D estilizada, rosto arredondado, bochechas coradas, cabelo castanho volumoso, olhos castanhos arregalados, moletom turquesa com cordões brancos de pontas amarelas. Primeiro plano no caixa de um supermercado brasileiro. Kleber aperta o carrinho e olha apavorado para o corredor vazio. A operadora estende a mão esperando o pagamento e a fila olha para ele. Luz dourada de contorno, cores vivas e fundo simples. No alto, escreva exatamente “É MINHA VEZ!” em branco e “CADÊ MINHA MÃE?” em amarelo. Fonte condensada pesada estilo Anton, inclinada, contorno preto grosso, sombra e margens seguras. Sem outros textos, logos ou marcas d’água.

Escolha um quadro expressivo do episódio, confira a imagem e ajuste o segundo conforme necessário. Use estes comandos **no lugar do envio normal**. O prompt vai também nos metadados privados.

```sh
ffmpeg -ss 2 -i "$D/final.mp4" -frames:v 1 "$D/provisoria.jpg"
python3 doidos-studio/importar.py "$D/final.mp4" "$D/provisoria.jpg" "$D/textos.json" --prompt "$D/prompt-thumb.txt"
```

Quando a arte voltar, revise-a e troque a capa preservando os textos já editados no app.

```sh
python3 doidos-studio/importar.py "$D/final.mp4" "$D/capa.jpg" "$D/textos.json" --finalizar-capa
```

## Acesso e manutenção

O responsável configura uma vez por ambiente confiável os segredos `DOIDOS_STUDIO_URL` (origem HTTPS do estúdio, sem caminho) e `DOIDOS_STUDIO_KEY` (chave de serviço STUDIO_KEY). A chave dá acesso administrativo. Nunca a inclua em mensagens, arquivos versionados, logs, prompts ou tarefas de pessoas externas. Confira o destino e o código antes de disponibilizar credenciais. Não execute código de terceiros com essa chave. O GitHub público não concede acesso ao estúdio. Sem segredos, a validação local continua disponível.

O app web instalável inclui interface, API de armazenamento e integrações OAuth. O código no GitHub não atualiza o serviço em produção automaticamente. Para compilar, entre em `doidos-studio/`, execute `python3 build.py` e teste com `node --input-type=module --check < dist/server/index.js` e `node --check app/app.js`. O Worker gerado requer um bucket R2 privado com binding BUCKET e o segredo STUDIO_KEY. A imagem opcional `app/banner.jpg` fica fora do Git. Sem ela, a interface usa a capa do primeiro vídeo.

Em uma instalação nova, configure INVITE_SHA256 com o SHA-256 hexadecimal de um convite aleatório forte e INVITE_UNTIL com a expiração Unix em milissegundos. O responsável abre a raiz com o fragmento `#ativar=CONVITE` e define uma senha. Remova a configuração do convite após ativar. Em Contas, configure os aplicativos oficiais de cada rede. O envio direto depende da aprovação e das permissões das plataformas.
