# -*- coding: utf-8 -*-
"""TODAS as decisoes deste video ficam aqui; o resto de src/ e motor e nao muda.
EXEMPLO PREENCHIDO (modelo "novidades": um take por assunto, mais de uma pessoa), APROVADO em 22/12/2026 ("aprovado pode subir").
P2 de 28/12 a 03/01 (card zdJ9IO4P), 30 s. Os numeros sao os do video aprovado; os TEXTOS foram trocados por neutros, porque a skill tem
copia publica e o anuncio ainda nao tinha saido. O roteiro original: USE-VIDEO/PROPULSE 28-12 A 03-01 P2/edit/src/roteiro.py.
Os tempos sao do take virtual (as janelas da FALA emendadas), o mesmo tempo do verify/fala_frases.txt. A borda certa vem da energia."""
import os

NOME = 'PROPULSE - NOVIDADES'                                  # prefixo dos arquivos do POSTAR
RENDER = os.path.expanduser('~/Developer/_render/propulse_2027')  # disco interno
BRUTOS = RENDER + '/brutos'                                    # onde o baixa_brutos.py copiou os MP4 escolhidos
COR = None                                                     # None = a cor aprovada (comum.GRADE)

# varios takes emendados num so (tomadas.py): (arquivo, inicio, fim no bruto), NA ORDEM DA HISTORIA, com ~1 s de folga da fala.
# Um take por assunto: o que saiu inteiro e sem tropeco. Cuidado com o "vou fazer mais uma" e o "foi mal" que vem depois da fala boa.
FALA = [('C5363.MP4', 2.40, 16.80),    # pessoa 1 entra andando: gancho + assunto 1
        ('C5371.MP4', 0.60, 9.20),     # pessoa 1, com uma acao na mao (poe a anilha na barra): assunto 2
        ('C5374.MP4', 10.80, 17.40),   # pessoa 2: assunto 3 (2o take)
        ('C5376.MP4', 3.60, 12.60,     # pessoa 2 em outro lugar: a revelacao. Take a LUZ DO DIA: a cor da academia deixava lilas e
         "colorbalance=rs=0.05:gs=0.02:bs=-0.10:rm=0.04:gm=0.01:bm=-0.10:rh=0.03:gh=0.01:bh=-0.07,"   # estourado, entao tira o azul
         "curves=all='0/0 0.35/0.28 0.6/0.52 0.85/0.74 1/0.84',eq=saturation=1.15"),                 # e segura o branco
        ('C5380.MP4', 41.00, 46.60)]   # pessoa 1: fecho (ultimo take)

SEGS = [(0.80, 4.40),     # gancho
        (4.50, 13.80),    # assunto 1
        (15.30, 21.95),   # assunto 2
        (23.60, 28.00),   # assunto 3
        (30.60, 37.40),   # suspense ("e a novidade que a gente mais queria contar") + revelacao
        (39.50, 44.05)]   # fecho com o convite
VEL = 1.15
ZOOM_MEDIO = 1.30
DIVIDE = [33.62]                                               # suspense | revelacao: o zoom troca ali
# abre aberto (ele entrando), depois alterna; suspense fechado nela; revelacao aberta (o lugar aparece); fecho fechado nele
ZOOM_EM = [(1.5, 1.0), (6.0, 1.30), (11.0, 1.0), (16.0, 1.0), (20.0, 1.30), (25.0, 1.30), (32.0, 1.30), (36.5, 1.0), (41.0, 1.30)]

# secoes: toda troca de take entra com zoom+desfoque. O suspense vem SEM titulo, senao o titulo entrega a revelacao.
SECOES = [(4.89, 'Assunto um'), (15.44, 'Assunto dois'), (24.12, 'Assunto três'), (30.93, None), (39.71, None)]
TITULOS_EXTRA = [(33.67, 'A revelação')]                       # titulo sem transicao: entra junto com a revelacao
VIRADA_NA = 0                                                  # a virada da trilha cai no assunto 1 (o respiro fica sob o gancho)

# coberturas SEM ROSTO sob a fala: (inicio, fim no take virtual, arquivo, segundo do arquivo, recorte no 2160x3840)
COBERTURAS = [
    (11.80, 13.70, 'C5384.MP4', 2.0, 'crop=1800:3200:60:240'),     # aluna no cabo, de costas
    (18.95, 21.90, 'C5382.MP4', 4.0, None),                        # aluno no unilateral com kettlebell, de costas
    (33.62, 35.58, 'C5400.MP4', 2.0, 'crop=1000:1778:0:700'),      # as maos da profissional no aluno: o rosto dela fica fora do recorte
]
INDICADORES = []                                               # ninguem explica exercicio neste video

# trilha (banco gratis do Magnific): "Dominion" 3380, 123 bpm. Respiro de ~1,5 s e a virada principal em 78,497 s
MUSICA = 'audio/musica/3380.mp3'
VIRADA = 78.497                                                # dali ate o fim do video e a parte cheia da musica
ABAFA = [(30.93, 33.62, 0.30)]                                 # suspense: abafada, some nos ultimos 0,30 s e volta CHEIA na revelacao
TRILHA_LUFS = -32

CARTELA = dict(duracao=2.7, linhas=['Novidades a partir de', 'dia tal'])

# legenda: palavras em verde-menta (o dado de cada frase: dia, hora, lugar) e correcoes do Whisper
CHAVE = {'novidade', 'meio-dia', 'personalizado', 'pulsar'}
CORRIGE = {'ganhou': 'ganha'}                                  # 6 de 6 retranscricoes do trecho isolado ouviram "ganha"

# capa (capa.py): quadro do take virtual (sorrindo, de boca fechada, no fim do fecho), zoom e o texto do card
CAPA = dict(segundo=43.6, zoom=1.12, linhas=['O texto', 'da capa', 'do card'])
