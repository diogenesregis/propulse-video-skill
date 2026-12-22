# -*- coding: utf-8 -*-
"""Varios takes numa fala so (modelo "novidades", P2 aprovado em 22/12/2026: um arquivo por assunto e duas pessoas falando).
FALA no roteiro.py pode ser:
  'C5416.MP4'                       um take so (P1 e P4). Os tempos do roteiro sao os do proprio bruto.
  [('C5363.MP4', 2.40, 16.80),      varios takes: janelas (arquivo, inicio, fim no bruto), NA ORDEM DA HISTORIA, com ~1 s de
   ('C5376.MP4', 3.60, 12.60, cor)] folga dos dois lados da fala. O 4o item e opcional: filtro de cor SO daquele take, aplicado
                                    antes da cor aprovada (take a luz do dia: ver references/identidade.md).
O prepara.py emenda as janelas num take virtual (imagem por INDICE de quadro, som por AMOSTRA) e o resto do motor trabalha nele.
Todos os tempos do roteiro (SEGS, SECOES, COBERTURAS, PAUSA_FICA...) ficam no take virtual, que e o tempo do verify/fala_frases.txt.
Se voce achou o ponto olhando o bruto, converta: em = mapa(FALA); em('C5376', 7.60) = segundo 7,60 do C5376 no take virtual."""
FPS = 30000 / 1001

def janelas(fala):
    """[(arquivo, q0, q1, quadro onde a janela comeca no take virtual)]; um take so -> [(arquivo, 0, None, 0)]"""
    if isinstance(fala, str): return [(fala, 0, None, 0)]
    out, off = [], 0
    for (arq, a, b, *_cor) in fala:
        q0, q1 = int(round(a * FPS)), int(round(b * FPS))
        out.append((arq, q0, q1, off)); off += q1 - q0
    return out

def mapa(fala):
    J = janelas(fala)
    def em(arq, t):
        q = t * FPS
        for (a, q0, q1, off) in J:
            if a.upper().startswith(arq.upper()) and q0 - 1 <= q <= (q1 if q1 is not None else 1e12) + 1:
                return (off + q - q0) / FPS
        raise KeyError(f'{arq} {t} s nao esta em nenhuma janela da FALA')
    return em
