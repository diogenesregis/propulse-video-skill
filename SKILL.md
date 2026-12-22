---
name: propulse-video
description: Edição dos Reels da Propulse (academia e assessoria de corrida Propulse Run em BH, unidades Santo Antônio e Santa Lúcia) no padrão aprovado pelo cliente. Três modelos: dica do professor, entrevista com aluno e novidades (vários takes, mais de uma pessoa). Roda no Windows e no Mac. Cobre voz limpa, fala a 1,15x, zoom de corte com o rosto rastreado, coberturas sem rosto, os INDICADORES (pontos verde-menta nas articulações, parados ou acompanhando o exercício), transições e sons do CapCut, trilha do banco grátis do Magnific com virada e suspense, legenda com palavra-chave em menta, cor sem branco estourado, cartela, capa, revisão medida e entrega no POSTAR e no Trello. Use SEMPRE que o pedido envolver vídeo, Reels, corte, legenda, trilha, capa ou card do Trello da Propulse (ou Propulse Run, "a academia", dica de professor, entrevista com aluno, novidades da academia, exercício de corrida), mesmo sem citar a skill.
---

# Reels da Propulse

O P1 de dezembro/2026 ("Dica de professor – correr", card PhAFWiL3) foi aprovado em 21/12/2026 com "FICOU EXCELENTE... Ficou perfeito". Antes disso, quatro versões voltaram. O Diógenes acha os vídeos do Instagram da Propulse ruins (imagem estourada de branco, amarelada) e quer uma academia **elegante**, fora da curva. Ele também quer **investir mais nos indicadores**: os pontos nas articulações. Em todo vídeo com exercício, pense neles primeiro (`references/indicadores.md`).

O P4 ("Entrevista com aluno", card NyQAUmi8) foi aprovado em 21/12/2026 ("pode subir") e trouxe o **indicador em movimento**: os pontos acompanham o aluno treinando em câmera lenta, em vez de congelar a imagem.

O P2 ("Novidades", card zdJ9IO4P) foi aprovado em 22/12/2026 ("aprovado pode subir") na 1ª versão enviada. Cada assunto foi gravado num arquivo, com duas pessoas, e o motor passou a emendar vários takes.

| Modelo | Quando usar | Exemplo |
|---|---|---|
| `dica` | um professor explica o exercício num take só | P1, indicador em quadro parado |
| `entrevista` | conversa com o aluno num take só | P4, indicador em movimento e a piada |
| `novidades` | um take por assunto, ou mais de uma pessoa falando | P2, suspense antes da revelação |

As decisões de cada vídeo ficam em `edit/src/roteiro.py`. O resto de `src/` é motor e não muda.

## Fluxo

Roda no Windows e no Mac (`references/instalacao.md`). No computador novo, ou depois de atualizar a skill, rode `python scripts/prepara_pc.py` até dar `TUDO PRONTO`.
- **Windows:** `PY=python` e `WH=python`. A voz, o rosto e o corpo saem do `sem_mac.py`, com ferramentas grátis; o motor chama sozinho.
- **Mac do Diógenes:** `PY=~/.claude/skills/video-use/.venv/bin/python` (numpy + Pillow) para tudo e `WH=~/Developer/whisper-venv/bin/python` (mlx_whisper) só para o `transcreve.py`. As ferramentas da Apple, em Swift, se compilam sozinhas na 1ª vez.

**0. Card e plano.**
- `$PY src/trello.py le <card>`: capa, legenda, de qual tema da pasta é o vídeo, comentários do Luís. Sem as chaves do Trello no computador, peça o texto do card no chat. A redatora pode trocar o card inteiro no meio do trabalho, por isso releia antes de editar.
  - O endereço do card guarda o nome antigo. No P2 o link dizia "21 a 27/12 - P1" e o card já era o P2 da semana seguinte: vale o nome de agora.
  - Se o vídeo vem de um roteiro em outro card, leia os dois.
- Pasta com vários takes: crie o projeto (passo 1) e rode `$PY src/ve_takes.py "<pasta do tema>"`. Ele mostra as frases e os quadros de cada take sem ocupar o disco. Escolha por ali e baixe só os escolhidos. A pasta `TAKES` do mês serve de cobertura.
- Pasta com um take só: baixe e transcreva SÓ o tema do card (passos 2 a 4) e assista à folha de contato.
- **Compare os fatos da fala com a legenda do card**: dia, hora, preço, lugar, quantas vezes. Se não baterem, avise no topo do plano. O vídeo segue a fala, a legenda do card não se muda por conta própria, e o conflito vai no OBS. Quem abre o card não vê o OBS: ofereça comentar no card.
- Mande um plano curto e espere o OK:
  - o gancho dos 3 primeiros segundos;
  - as seções e títulos;
  - as coberturas;
  - os indicadores, onde vão e quais articulações;
  - a trilha;
  - o tempo: 45 a 50 s na dica e na entrevista, ~30 s nas novidades.
- Se a pasta do tema tiver várias entrevistas ou vários professores, use uma por card e guarde as outras para os próximos cards (no P4 havia três).
- Se for gastar crédito (Magnific/ElevenLabs), diga quanto antes. O P1 não gastou nada.

**1. Projeto.** `$PY <skill>/scripts/projeto_novo.py "USE-VIDEO/PROPULSE <semana> <P>" --modelo dica|entrevista|novidades`. No `edit/src/roteiro.py`, troque `NOME`, `RENDER` (uma pasta nova em `~/Developer/_render/`), `BRUTOS` e `FALA`.
- Vários takes: `FALA` vira uma lista de janelas (arquivo, início, fim no bruto), na ordem da história, com ~1 s de folga em volta da fala. O 4º item, opcional, é um filtro de cor só daquele take. Ver `tomadas.py`.

**2. Brutos.** `cd edit && $PY src/baixa_brutos.py "<Identidade Visual Clientes/PROPULSE BH/<MÊS>/<TEMA>>" [arquivos]`.
- Os brutos ficam só na nuvem (17 GB num mês); baixe só o tema e o script devolve o original à nuvem. Ele para se fosse sobrar menos de 3 GB no disco.
- O disco interno é pequeno e o HD externo sai do Mac, então nada pode depender dele.
- Os brutos são Sony 4K **vertical** (rotação 90 no metadado), H.264, 29,97 qps, com lapela gravando direto na câmera.

**3. Intermediários.** `$PY src/prepara.py` gera o take inteiro todo em quadro-chave (corte por índice), a voz limpa (mostra o ruído antes e depois) e o rosto a 6 qps.
- Com vários takes, ele emenda tudo num **take virtual**, põe todos no mesmo nível de voz e confere a emenda com o bruto ("quadros de diferença": tem que ser tudo 0).
- Daí em diante, todo tempo do roteiro é o do take virtual, o mesmo do `fala_frases.txt`.

**4. Fala.** `$WH src/transcreve.py` gera `verify/fala_frases.txt`, que mostra o tempo do Whisper e onde a voz começa de verdade.
- Escolha `SEGS` na ordem da história.
- Corte o que sobra: "se gostou, curte e comenta", o começo errado e as frases que repetem a mesma ideia.
- As pausas e o fim de cada trecho o motor ajusta sozinho pela energia.

**5. Roteiro visual** (`roteiro.py`):
- `SECOES`: cada uma entra com zoom e desfoque, quick whoosh e um título curto.
- `COBERTURAS`: tomadas de lado ou close **sem rosto**, recortadas do 4K.
- `INDICADORES`, de dois jeitos (`references/indicadores.md`):
  - **parado**: `$PY src/pontos.py <arquivo> --varre <ini> <fim> --recorte "<crop sem rosto>"` acha o melhor quadro e as articulações (Vision). Olhe `verify/indicador_previa.png` e cole os pontos;
  - **em movimento**: `movimento=True`, `vel=0.6`, `alvo`, `topo` (abaixo do queixo), `pos`, `lado` e os pontos pelo nome da articulação do Vision. O motor segue o corpo e o recorte anda junto.
- Opções de montagem:
  - `PAUSA_FICA`: a pausa que fica inteira (o silêncio antes da piada);
  - `DIVIDE`: troca o zoom de corte sem tirar nada;
  - `ZOOM_EM`: fixa o zoom de uma peça (o 1º plano abre aberto; a piada fecha no rosto). O 3º item, opcional, diz onde está o rosto (0 a 1 da largura), se o zoom foi para a pessoa errada;
  - `INSERE`: fala baixa que o Whisper do bruto perdeu, só com prova na energia;
  - `ABAFA`: suspense antes de uma revelação. A trilha abafa, some por 0,3 s e volta cheia com um impacto;
  - `TITULOS_EXTRA`: título sem transição. No suspense, a seção entra SEM título, e o título só aparece na revelação;
  - `VIRADA_EM`: põe a virada da trilha num tempo qualquer, em vez da entrada de uma seção.
- `CHAVE` (palavras em menta), `CARTELA`, `CAPA`.

**6. Trilha.**
- `$PY src/trilha.py busca "energetic workout" "fitness house"`: o banco grátis, por popularidade.
- `$PY src/trilha.py baixa <id>`.
- `$PY src/trilha.py analisa audio/musica/<id>.mp3` dá o segundo da virada, que vai em `VIRADA`.
- Prefira 115–128 bpm, com grave forte e uma virada depois de um respiro.
- Não repita a trilha no feed: já foram Enrik (P1), Rakkas (P4) e Dominion (P2).

**7. Render.** `$PY src/monta.py "$RENDER/v1.mp4"` leva uns 6 min para 47 s. Renderize no disco interno e só depois copie pro POSTAR.

**8. Revisão obrigatória.** `$PY src/revisa.py "$RENDER/v1.mp4"` mede:
- sincronia de cada trecho;
- emendas;
- volume;
- retranscrição comparada com o texto;
- legendas curtas;
- rosto nas coberturas.

Depois **olhe** `verify/folha.jpg` e `verify/transicoes.jpg`. Dizer "revisei" sem ter medido já custou duas reprovações. Detalhes em `references/revisao.md`.

**9. Capa e entrega.**
- `$PY src/capa.py`.
- No `POSTAR/` vão:
  - `<NOME> - REELS.mp4`;
  - `<NOME> - CAPA (REELS).png`;
  - `<NOME> - LEGENDA.txt` com o texto do card sem mudar nada (só tire a "\" antes da 1ª hashtag);
  - `OBS - POSTAGEM.txt`.
- Mande uma prévia em 720p (< 30 MB) com SendUserFile e a pergunta de aprovação no topo, em 1 a 3 linhas.
- Versão reprovada vai para a subpasta `_vN (reprovada)`.

**10. Trello, só depois do OK.** `$PY src/trello.py sobe <card> <reels.mp4> <capa.png>` (sem as chaves, a própria pessoa anexa pelo site). Anexa os dois, põe a capa como imagem do card e leva o card pro topo de PARA APROVAÇÃO; o quadro RADAMÉS - AUDIOVISUAL não tem PRA REVISÃO.

## Regras aprendidas (e o porquê)

- **Sincronia por índice de quadro.** O `-ss` do ffmpeg no bruto Sony errou 6 quadros ou mais em alguns planos e acertou em outros (v2 e v3 reprovadas: "problemas graves de sincronização", "ladeira abaixo"). O motor corta o take por índice (`A_int`) e o som por amostra. Medir um ponto só enganou: o `revisa.py` mede todos.
- **Voz por cima de rosto calado lê como dessincronia.** A cobertura sob a fala é sempre pé, perna, mão ou objeto. O quadro dos indicadores também é recortado sem o rosto.
- **O Whisper adianta 0,2 a 0,5 s.** Corte, fim de frase e entrada da legenda vêm da energia da voz limpa. O fim cru do Whisper comia "posterior." e "anterior.".
- **Áudio: isolador de voz de verdade, não afftdn.** O afftdn não bastou ("áudio horrível, muito ruído"). O AUSoundIsolation (Mac) tira ~22 dB do fundo e quase nada da fala. O DeepFilterNet (Windows) deixa as pausas em −90 dB, com o timbre igual ao do bruto e sem perder palavra. A voz fica em −16 LUFS, a trilha 15 a 18 LU abaixo e o master em −14 LUFS com limitador. O loudness de estéreo se mede em estéreo: a média dos canais erra ~3 dB e deixou a trilha alta.
- **Dinâmica = contraste, não enfeite.** O que funcionou:
  - a virada da trilha cai na entrada do exercício;
  - a trilha fica abafada nos indicadores e abre na cartela;
  - a fala vai a 1,15x com pausas curtas;
  - o zoom de corte alterna aberto e médio.
  "Transições secas" e "preguiça" foram a crítica da v4.
- **Sons só do pacote CapCut do Diógenes** (`edit/capcut`). Os whooshes do Magnific foram chamados de "horríveis" no Cartório da Mota. Mapa de uso em `references/sons-e-trilha.md`.
- **Legenda com o texto da transcrição ORIGINAL e o tempo da voz final.** O Whisper da voz acelerada escreveu "puticóreo" no lugar de "foot core". O bloco tem de 1 a 3 palavras e fica pelo menos 0,38 s na tela; o motor junta o que fica menos.
- **Texto com transparência em camada.** O ImageDraw grava o alfa em vez de misturar: o texto da cartela aparecia antes do logo.
- **Cor sem branco estourado**, que era a reclamação contra o Instagram deles. A cadeia `comum.GRADE` tira o amarelo e o verde das lâmpadas, dessatura a grama e segura as altas luzes, com a pele natural.
- **Plano nunca começa cortado.** O 1º plano abre aberto (zoom 1,0) e o médio vem depois. Na piada, o quadro FECHA no rosto (`ZOOM_EM`), com a virada da trilha caindo nela e o silêncio antes mantido (`PAUSA_FICA`).
- **A legenda não entra antes da fala.** Depois de uma pausa longa, o motor procura a voz até 0,8 s à frente do tempo do Whisper. Com 0,45 s, o "Ele vai continuar no treino" aparecia no silêncio e entregava a piada.
- **Estalo isolado não é fala.** Um estalo de menos de 90 ms, com 0,2 s de silêncio dos dois lados, virava uma peça de 0,2 s com o zoom trocado, um pisca na tela. A cauda grudada no fim de uma palavra fica: testei refazendo o P1, e ele saiu com as mesmas 21 peças.
- **O Whisper também INVENTA.** Uma retranscrição ouviu "skater, skater squat", a outra não. A onda mostrou um "skater" só, com hesitação antes do "squat". Antes de mexer na legenda por causa da retranscrição, olhe a energia do trecho (sílabas) no bruto. Fala baixa sobreposta ("beleza, beleza") só entra com `INSERE` se a energia mostrar a fala ali.
- **Indicador em movimento** (P4):
  - de frente, o Vision troca o joelho esquerdo com o direito quando a perna sobe. Por isso, ponto de músculo fica preso abaixo do quadril (`('left_upLeg_joint', 'abaixo', 170)`);
  - tomada escura pede `ajuste='eq=gamma=1.6'`. A v1 ficou com luma 20 contra 80 do resto;
  - câmera lenta com quadros novos (minterpolate). O clipe fica em cache e leva ~3 min na 1ª vez.
- **Pico verdadeiro.** O limitador fica em 0,79, porque com 0,85 o AAC passava de −1 dBTP.
- **Legenda sem palavra de ligação sozinha no fim do bloco** ("com o / Gabriel" vira "com / o Gabriel").
- **Vários takes** (P2):
  - o nível da voz muda de um take pro outro (8 dB no P2). Sem igualar, o limite de fala do motor corta errado e uma pessoa sai mais baixa que a outra;
  - a cor aprovada é da luz da academia. Num take à luz do dia ela deixou tudo lilás e estourado: use o 4º item da janela (`references/identidade.md`);
  - a 1ª palavra da frase ("A partir", "E a novidade") sumia da legenda, porque o Whisper adianta o começo dela. O motor agora decide pelo meio da palavra;
  - toda troca de take entra com a transição de seção, com ou sem título.
- **Palavra duvidosa se resolve transcrevendo o trecho isolado**, com os dois modelos do Whisper (turbo e large-v3). "Ganhou" na fala inteira era "ganha" em 6 de 6 trechos: entrou no `CORRIGE`.
- **Vídeo em que ninguém explica exercício não leva indicador.** Diga isso no plano.
- **A skill tem cópia pública.** Nada de anúncio que ainda não saiu, conflito de card ou dado do cliente nos exemplos e no histórico.

Identidade, medidas, histórico e sons: `references/identidade.md`, `references/historico.md`, `references/sons-e-trilha.md`.

## Arquivos

- `scripts/`:
  - `projeto_novo.py`;
  - `prepara_pc.py` (instala, baixa e testa tudo) e `sem_mac.py` (voz, rosto, corpo e nuvem no Windows);
  - `modelo_roteiro.py` (modelo `dica`): o P1 aprovado, preenchido;
  - `modelo_entrevista.py` (modelo `entrevista`): o P4 aprovado, preenchido;
  - `modelo_novidades.py` (modelo `novidades`): o P2 aprovado, com os números reais e os textos neutros;
  - `comum.py`;
  - `ve_takes.py` (vê os takes sem ocupar disco), `tomadas.py` (vários takes num só);
  - `baixa_brutos.py`, `prepara.py`, `transcreve.py`, `pontos.py`, `trilha.py`, `monta.py` (o motor), `revisa.py`, `capa.py`, `trello.py`;
  - em Swift: `isola_voz` (AUSoundIsolation), `rosto` (Vision, rosto), `corpo` (Vision, articulações de uma imagem), `corpo_pasta` (Vision, todos os corpos de cada quadro, pro indicador em movimento) e `evict` (devolve à nuvem do OneDrive).
- `assets/`:
  - Inter Tight (OFL), a família da Inter, que é a fonte de apoio da marca; a Greycliff CF é paga e não está instalada;
  - o logo branco (assinatura e símbolo);
  - o pacote CapCut: quick_whoosh, woosh_5, woosh_9, item_15 e os 19 sons tr_01–tr_19.
- `references/`:
  - `instalacao.md`: Windows e Mac, e o que muda de um pro outro;
  - `indicadores.md`: os dois jeitos aprovados e o que ainda explorar;
  - `identidade.md`;
  - `revisao.md`;
  - `historico.md`;
  - `sons-e-trilha.md`.
