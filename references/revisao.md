# Revisão obrigatória (antes de mandar qualquer versão)

O Diógenes revisa vendo o vídeo inteiro. A v2 voltou com "problemas graves de sincronização... nem terminei de ver". A v3 voltou com "não tem como você falar que revisou seu trabalho... na hora que ele começa a falar 'estabilidade de...' é só ladeira abaixo". Só diga "revisei" depois de medir E olhar.

## 1. Medir: `$PY src/revisa.py render/vN.mp4`

| Linha | O que tem que dar | Se não der |
|---|---|---|
| sincronia | pior trecho ≤ 15 ms (voz × bruto e vídeo × voz) | algo cortou fora do índice de quadro. Nunca usar `-ss` no take da fala |
| emenda dos takes (sai no `prepara.py`) | 0 quadros de diferença em cada take | a sincronia acima compara som com som e não pegaria uma janela deslocada. Apague o `A_int.mp4` e rode de novo |
| emendas | nenhuma acima de −50 dB | o corte pegou voz. "Perto do limite" (−55 a −50) é para ouvir: geralmente é respiração |
| master | −14 LUFS, pico ≤ −1 dBTP | o motor regula sozinho. Se falhar, ver o limitador |
| voz × trilha | 15 a 18 LU | ajustar `TRILHA_LUFS` |
| retranscrição | só diferenças explicáveis | ver abaixo |
| legendas | nenhuma < 0,38 s | o motor junta. Se sobrar, reescreva `CHAVE`/blocos |
| rosto | nenhum em cobertura/indicador | descer o recorte (`crop`) até o rosto sair |

**Diferença na retranscrição.** Transcreva o MESMO trecho do bruto sozinho. Se lá também sai assim, é a fala dele: no P1, o "né" que ele diz e o "E aqui". Se não sai, o corte comeu som: dê mais ar. Atenção: o Whisper inventa palavras na voz acelerada ("puticóreo" = foot core). A legenda usa o texto original justamente por isso.

**Retranscrição que inventa.** O Whisper também ACRESCENTA. Um "skater, skater squat" apareceu numa retranscrição e não na outra. Antes de corrigir a legenda, imprima a energia do trecho do bruto em janelas de 20 ms e conte as sílabas. Palavra que a voz final tem e o bruto "perdeu" (fala baixa, sobreposta) só entra com `INSERE` quando a energia mostra fala ali.

**Medir também:**
- **Luz de cada plano:** a luma média de um quadro por plano. O indicador em movimento da v1 ficou com 20, contra 80 do resto.
- **Legenda da piada:** ela não pode aparecer no silêncio antes da fala.
- **Começo das frases:** um "insert" de uma letra na retranscrição ("a", "e") costuma ser a 1ª palavra da frase que ficou fora da legenda. Comece o `SEGS` antes dela.
- **Fatos:** dia, hora, preço e lugar ditos no vídeo × legenda do card × cartela. Diferença vai no topo da mensagem.
- **Palavras no fim, sem ninguém falando** ("E aí" na cartela): é o Whisper inventando em cima da música. A voz acaba no `t_fala` do `pecas.json`.
- **Peças de 0,2 s:** procure em `verify/pecas.json`. São estalos que viravam um pisca de zoom.

## 2. Olhar

- `verify/folha.jpg` (2 quadros por segundo), lida como história:
  - a ordem faz sentido?
  - toda cobertura mostra o que ele está dizendo?
  - o título não cobre o rosto?
  - a legenda está sempre legível?
- `verify/transicoes.jpg` (cada transição principal, quadro a quadro): saída com zoom crescendo e borrando, entrada vindo de perto e assentando em ~0,3 s. Na cartela: o logo entra primeiro e o texto depois.
- O quadro dos indicadores em tamanho cheio: cada ponto no centro da articulação, rótulos sem encostar e a legenda embaixo livre. No indicador em movimento, olhe 4 quadros em tamanho cheio, com destaque para o instante em que cada ponto entra: o ponto tem que estar NO músculo, não entre as pernas.
- Cor: um quadro com rosto e um com parede ou luz branca. Pele natural, nada estourado. Com vários takes, um quadro de CADA take: a luz muda de um lugar pro outro.

## 3. Entregar

- A prévia vai em 720p, abaixo de 30 MB, mandada com SendUserFile.
- A mensagem tem de 1 a 3 linhas: a pergunta de aprovação no topo e, embaixo, só o que mudou e o que foi medido.
- A versão anterior vai para `_vN (reprovada)`.
