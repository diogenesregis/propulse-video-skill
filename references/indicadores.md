# Indicadores: os pontos nas articulações

É o recurso que o Diógenes destacou na aprovação: "Quero investir mais nos vídeos da Propulse nesses indicadores que você colocou." O indicador transforma a dica do professor numa aula visual. A imagem para, aparecem pontos verde-menta nas articulações de que ele fala, e cada um entra exatamente na palavra. Sem ícone, sem seta, sem caixa: um ponto, um fio branco fino e o nome.

Ele existe para explicar. Num vídeo em que ninguém fala de exercício (o anúncio de novidades do P2), não entra: seria enfeite.

## Como o aprovado é feito (P1, 21/12/2026)

- **Quando:** na frase que nomeia as partes do corpo. No P1: "trabalho de arco plantar, ativação desse foot core, estabilização de tornozelo, joelho e quadril. São as três articulações principais…".
- **Imagem:** um quadro parado da tomada de lado (C5418, 7,5 s, professor na descida do step-down). O recorte é 1,5x só nas pernas, sem o rosto, porque voz por cima de rosto calado lê como dessincronia. Empurrão lento de 1,0 a 1,06 durante o bloco.
- **Fundo:** escurece no lado dos rótulos (degradê de 720 px, até 51% de preto), pra branco e menta lerem.
- **Ponto:**
  - miolo menta `#ADDECF` de 9 px de raio e anel branco de 18 px a 63%;
  - o miolo cresce em 0,22 s;
  - o fio branco (2 px, 84%) corre do ponto até x = 110 em 0,35 s;
  - o nome sobe e aparece em 0,25 s, em Inter Tight 520, 44 px.
- **Tempo:** cada ponto entra 0,06 s antes da sua palavra, achada na transcrição da voz final. Ordem: arco plantar, tornozelo, joelho, quadril.
- **Pulso:** na palavra "três" ("as três articulações"), os três pontos pulsam juntos, com o anel abrindo 2 vezes.
- **Som:** um clique curto do pacote CapCut (`tr_16`, −24 dB de pico) em cada ponto. A entrada do bloco usa zoom com desfoque e `tr_13`; a saída, `woosh_5`.
- **Trilha:** passa-baixa (700 Hz) durante o bloco, com a música "abafada", e abre de novo na saída. É o contraste que dá peso ao momento.
- **Legenda:** continua normal embaixo (y 1350), com as palavras-chave em menta. Rótulos e legenda não podem encostar.

## O indicador EM MOVIMENTO (P4, aprovado em 21/12/2026: "pode subir")

O plano foi aprovado com "sim" e o vídeo com "pode subir". Em vez de congelar, os pontos acompanham o aluno no exercício.

- **Quando:** na fala que nomeia as partes ("estabilidade de quadril", "força excêntrica de quadríceps").
- **Imagem:** a tomada do aluno treinando (no P4, a marcha com kettlebell em cima da cabeça, C5422, 12,25 s). Ela entra em **câmera lenta 0,6x com quadros novos** (minterpolate) e tem 5 s.
- **Sem rosto:** o recorte anda junto com o quadril, suavizado, e começa **abaixo do queixo** (`topo`, em px do quadro 1080x1920 do bruto inteiro). Ele tem 9:16 e fica com ~1,7x de zoom. O motor avisa se o pescoço chegar perto do topo.
- **Corpo certo:** o Vision acha TODOS os corpos de cada quadro (`corpo_pasta`). O motor começa no `alvo` (x, y do quadril no 1º quadro) e segue o mais perto do anterior, porque na academia tem gente passando na frente.
- **Pontos:** pelo nome da articulação do Vision (`left_upLeg_joint` = quadril esquerdo dele). Para músculo, `('left_upLeg_joint', 'abaixo', 170)` fica preso 170 px abaixo do quadril.
  - De frente, o Vision troca o joelho esquerdo com o direito quando a perna sobe. Por isso o meio da coxa calculado pelo joelho caía entre as pernas e não serve.
  - Os saltos maiores que 70 px são jogados fora; o resto é interpolado e suavizado.
- **Lado:** `lado='dir'` com o corpo a 36% da largura (`pos=0.36`). Os rótulos terminam em x 900, fora dos ícones do Reels.
- **Luz:** a tomada era escura (parede verde, short preto), com luma 20 contra 80 do resto. Por isso `ajuste='eq=gamma=1.6'`, aplicado antes da cor aprovada.
- O resto é igual ao parado: ponto, fio, nome, clique `tr_16`, trilha abafada e entrada/saída com zoom e desfoque.

Exemplo completo: `scripts/modelo_entrevista.py`.

## Como montar um novo

1. **Ache a frase** do professor que nomeia articulações, músculos ou pontos de apoio (pé, joelho, quadril, core, ombro…). Os rótulos usam as palavras DELE, porque são elas que disparam cada ponto.
2. **Ache a tomada de lado** do exercício (as meninas costumam gravar o exercício de lado em takes separados). Varra com `pontos.py`:
   ```
   $PY src/pontos.py C5418.MP4 --varre 5 9 --recorte "crop=1440:2560:640:1300" --juntas arco,tornozelo,joelho,quadril
   ```
   - Ele dá nota aos quadros pela confiança do Vision e descarta os que têm rosto.
   - Escolha um quadro com o movimento no ponto mais expressivo: fundo do agachamento, joelho à frente, pé apoiado.
   - Juntas disponíveis: arco (estimado a partir do tornozelo), tornozelo, joelho, quadril, ombro, cotovelo, punho, pescoço, pelve e cabeça.
3. **Confira a prévia** (`verify/indicador_previa.png`).
   - O Vision dá o centro da articulação. Confiança abaixo de 0,5 vem marcada como "conferir".
   - O arco é estimado: ele vai pro lado dos dedos, pra onde o joelho aponta.
   - Rótulos a menos de 75 px na vertical alternam em cima e embaixo do fio.
4. **Cole no `roteiro.py`**, em `INDICADORES`: o trecho da fala (`inicio`/`fim` no bruto), o arquivo, o segundo, o recorte, o `lado` dos rótulos, os `pontos` (nome, (x, y), palavra, cima/baixo) e o `pulso`, se houver.
5. **Lado dos rótulos:** `esq` é o aprovado. `dir` existe, mas cuidado: os ícones do Reels cobrem x > 930 entre y 950 e 1536.

## Ideias para investir mais (ainda NÃO aprovadas: proponha no plano antes)

- **Parado e em movimento no mesmo vídeo.** Por exemplo, o parado para explicar a postura e o em movimento para mostrar a execução. Não pede mudança no motor: são duas entradas em `INDICADORES`.
- **Um bloco por exercício.** No P1 só o 2º exercício teve indicador. O 1º (levantamento terra unilateral) também tinha tomada de lado (C5417). Dois blocos no mesmo vídeo, cada um com sua palavra, não pedem mudança no motor: é só outra entrada em `INDICADORES`.
- **Linha de alinhamento.** Quando o professor fala de "valgo dinâmico", "joelho pra dentro" ou "pé desabando", ligar quadril, joelho e tornozelo com um fio menta. Se o joelho sai da linha, o fio entorta em branco. Desenhar só o que ele diz, sem inventar ângulo ou número.
- **Antes e depois do erro.** Quando houver tomada do jeito errado e do certo, o mesmo ponto nas duas, lado a lado ou em sequência.
- **Músculo ativado.** Um brilho menta suave sobre a região ("cadeia posterior", "glúteo"), sem desenho anatômico, que vira "cara de IA".

Tudo continua sem ícones, sem rótulo pequeno em cima de texto grande e sem numeração na tela, como a regra "sem cara de Claude" do Diógenes pede.
