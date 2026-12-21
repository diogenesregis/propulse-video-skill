# Identidade visual da Propulse no vídeo

Fonte: livro da marca e guia de redes em `Identidade Visual Clientes/Propulse/ID Visual/branding` (PDF). Os logos em PNG ficam em `assinatura_visual/rgb/png`.

## Cores

| Nome | Hex | Uso no vídeo |
|---|---|---|
| High Gray | `#575756` | fundo da cartela final |
| Low Gray | `#F0F2F4` | (reserva) |
| Vital Green | `#ADDECF` | verde-menta: indicadores, palavra-chave da legenda, fios dos títulos e da cartela |
| Mid Gray | `#D0D0D0` | (reserva) |

Branco `#FFFFFF` nos textos. Nada de amarelo nem saturação forte.

## Tipografia

- A marca usa Greycliff CF (títulos, paga, não instalada) e Inter (apoio). No vídeo vai a **Inter Tight** (variável, OFL), que fica em `edit/fontes`.
- **Legenda:** peso 640, 68 px, branca, palavra-chave em menta, halo escuro suave (desfoque de 10 px a 55%). Centro em y = 1350 e até 780 px de largura: bloco mais largo encolhe. De 1 a 3 palavras por bloco, no máximo 17 caracteres, quebra na pontuação, frase normal sem ponto final.
- **Título de seção:** peso 300, 92 px, em x 60 e y 1110. Fio menta de 4 px em y 1238, que cresce até 200 px. Entra deslizando 40 px com fade em 0,35 s e fica ~2,6 s.
- **Rótulo do indicador:** peso 520, 44 px.
- **Cartela:** linhas em peso 300 (44 px branca, 36 px menta).
- **Capa:** peso 300, 108 px, em 3 linhas à esquerda (x 90, a partir de y 1130). Fio menta de 190 px e o logo branco de 250 px embaixo.

## Imagem

- Cor aprovada (`comum.GRADE`):
  1. `colorbalance` tira o amarelo e o verde das lâmpadas;
  2. `huesaturation` derruba 50% de verde e amarelo (a grama);
  3. a curva segura as altas luzes (o branco vai a 0,94, nunca estoura) e dá um leve abrir no preto;
  4. saturação 0,9.
  O resultado é a pele natural e o cinza das paredes neutro. Conferir sempre num quadro com rosto e num com parede branca.
- Enquadramento: plano aberto do professor inteiro alternando com o médio (1,30x, rosto a 28% da altura). Empurrão lento de 3,5% dentro de cada trecho.
- Coberturas e indicadores: recortes do 4K (2x ou 1,5x), sem o rosto.

## Cartela final (~2,7 s)

Fundo High Gray. O logo branco (assinatura principal, 640 px) entra crescendo de 0,94 a 1,0 em 0,45 s, centrado em y 770. Depois o fio menta (96 px) em y 905, "Assessoria de corrida" (y 950) e "Santo Antônio" em menta (y 1012). A trilha sobe 9 dB, sai em fade no fim e tem um impacto (`tr_18`) no logo.

## Área segura do Reels (1080x1920)

- Nada de texto abaixo de y 1536.
- Nada em x > 930 entre y 950 e 1536 (os ícones).
- Acima de y 190 só o que não importa.
- Na capa, texto e logo dentro do recorte 3:4 do grid (y 240–1680), sem cobrir o rosto.
