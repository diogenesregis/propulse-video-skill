# Sons e trilha

## Pacote CapCut do Diógenes (`edit/capcut`)

Ele mandou esse pacote no fork do Cartório da Mota. Os whooshes do banco do Magnific foram chamados de "horríveis" ali. Use só estes. Os 19 sons do `transicoes.wav` foram separados em `tr_01`–`tr_19`. A tabela traz a duração, onde fica o pico e o caráter medido de cada um.

| Arquivo | Dur. | Pico | Caráter | Uso aprovado (P1) |
|---|---|---|---|---|
| quick_whoosh | 1,10 s | 0,58 s | whoosh médio, o favorito dele (aprovado no Mota) | entrada de seção e da cartela, com o pico na troca de quadro, −15 dB |
| woosh_5 | 1,80 s | 0,30 s | whoosh longo | saída do indicador, −19 dB |
| woosh_9 | 0,65 s | 0,37 s | whoosh leve | entrada do título de seção, −21 dB |
| item_15 | 0,80 s | 0,42 s | — | (reserva) |
| tr_01 | 4,4 s | 2,77 s | riser, sobe até ~7,7 kHz | (reserva: subida antes de uma virada) |
| tr_08 / tr_09 | ~0,43 s | 0,12 s | swish curto (agudo → grave) | tr_09 na entrada das coberturas (−22 dB); tr_08 bem baixo (−27 dB) nos zooms de corte que fecham |
| tr_13 | 1,04 s | 0,51 s | whoosh que termina em impacto grave | entrada do indicador, −17 dB; volta da trilha na revelação do suspense, −18 dB (P2) |
| tr_16 | 0,48 s | 0,20 s | clique agudo | cada ponto do indicador, −24 dB |
| tr_18 | 0,65 s | 0,17 s | impacto grave | o logo na cartela, −13 dB |
| tr_12 | 2,0 s | 0,40 s | boom com cauda | (reserva) |
| tr_02, tr_06, tr_15 | curtos | — | cliques e estalos agudos | (reserva) |

Efeito nunca passa da voz. Os níveis acima são de pico, e o motor normaliza cada som pelo pico do arquivo.

## Trilha

- **Aprovada:** "Enrik", Magnific 6865 (banco grátis, popularidade 1263, a maior da busca "workout/fitness/house"). 125,3 bpm, grave forte, ataque marcado. A virada fica em **14,495 s**, depois de ~1 s de respiro com viradinhas de bateria. Uma quebra vem em ~62 s e outra virada em ~76 s.
- **Como entra:** a virada cai exatamente na entrada da seção `VIRADA_NA` (no P1, o "Primeiro exercício"). O respiro da música fica sob o fim do gancho, o "silêncio antes da batida".
- **Nível:**
  - −32 LUFS durante a fala (16 LU abaixo da voz);
  - respira +2,6 dB nas transições principais;
  - abafada (passa-baixa de 700 Hz) nos indicadores;
  - +9 dB na cartela e fade no fim.
- **Outras candidatas grátis** (baixadas e medidas em 21/12): 1412 Teacoma Beach (125 bpm, virada em ~22 s), 5618 Rakkas (123 bpm), 5084 Demenaour (123 bpm), 6187 Moseji Rooftop Remix (134 bpm) e 5749 Hypnotic (120 bpm; foi a da v4, "sem dinâmica").
- **P4 (aprovado):** "Rakkas", Magnific 5618 (123 bpm). A virada principal fica em 108,683 s, depois de ~5 s de subida mais baixa. O vídeo usa o trecho de ~75 a 119 s da música.
  - A virada tem que cair no meio do vídeo (a piada, ~29 s). Então use uma virada que venha pelo menos esse tanto depois do começo da música; o motor começa a música antes, sozinho.
  - Se a virada vier cedo demais, o começo do vídeo fica sem música.
  - Para ver a subida e a virada, imprima a energia da faixa em janelas de 1 s.
- **P2 (aprovado):** "Dominion", Magnific 3380 (123 bpm, 114 s). A virada principal fica em 78,497 s, depois de um respiro de ~1,5 s. Dali até o fim é a parte cheia, e cabe um vídeo de ~30 s.
  - A virada cai na 1ª seção, e o respiro fica sob o gancho.
  - Não ponha a virada numa revelação do fim do vídeo se antes dela a música tem uma quebra longa: nesta, os 15 s de quebra cairiam no meio do vídeo, sem energia. Use o suspense (`ABAFA`).
- **Suspense (`ABAFA`, P2):** na frase que promete a novidade, passa-baixa de 700 Hz. Nos últimos 0,3 s a trilha quase some (−16 dB). Na revelação ela volta cheia, sem rampa, com o `tr_13` e um crescendo de ~3 dB.
- Medidas em 22/12 e não usadas: 5165 Nothing Can Stop Us (disco/funk, energia constante, viradas em 3,05 e 73,05 s) e 81 Feel the Beat (começo fraco até 16 s).
- Não repetir sempre a mesma trilha no feed: para o próximo, busque outra do mesmo perfil, ou pergunte se ele quer o Enrik como assinatura.
