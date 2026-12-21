# -*- coding: utf-8 -*-
"""TODAS as decisoes deste video ficam aqui; o resto de src/ e motor e nao muda.
Exemplo preenchido: P1 de dezembro/2026, "Dica de professor - correr" (card PhAFWiL3), APROVADO em 21/12/2026 ("FICOU EXCELENTE").
Tempos em segundos do bruto da FALA. Use verify/fala_frases.txt (transcreve.py) pra achar as frases; a borda certa vem da energia."""
import os

NOME = 'PROPULSE - DICA DE PROFESSOR CORRER'                   # prefixo dos arquivos do POSTAR
RENDER = os.path.expanduser('~/Developer/_render/propulse_p1')  # disco interno (nada no HD externo, nada pesado no OneDrive)
BRUTOS = RENDER + '/brutos'                                    # onde o baixa_brutos.py copiou os MP4 do tema
FALA = 'C5416.MP4'                                             # o take em que o professor fala (Sony 4K vertical)
COR = None                                                     # None = a cor aprovada (comum.GRADE)

# fala que fica, NA ORDEM DA HISTORIA: (inicio, fim) no bruto. Sem "se gostou, curte e comenta" nem o comeco errado.
# O motor encurta sozinho as pausas internas (>= 0,30 s viram ~0,14 s) e estende o fim ate a voz acabar.
SEGS = [(3.05, 8.00), (8.28, 11.68), (12.22, 19.12), (39.40, 56.64), (57.12, 61.30), (66.55, 76.72), (77.40, 89.98)]
VEL = 1.15                                                     # fala acelerada (imagem e som juntos)
ZOOM_MEDIO = 1.30                                              # zoom de corte: alterna 1,0 (aberto) e isto, com o rosto enquadrado

# secoes: (tempo no bruto onde comeca, titulo ou None). Cada uma entra com zoom+desfoque e o quick whoosh.
SECOES = [(8.30, 'Cadeia posterior'), (57.15, 'Cadeia anterior')]
VIRADA_NA = 0                                                  # a virada da trilha cai na entrada desta secao

# coberturas SEM ROSTO sob a fala: (inicio, fim no bruto da FALA, arquivo, segundo do arquivo, recorte no 2160x3840)
COBERTURAS = [
    (16.20, 19.10, 'C5417.MP4', 1.0, 'crop=1080:1920:580:1880'),   # "estabilidade de tornozelo, joelho e quadril": pes e kettlebell
    (41.00, 45.56, 'C5417.MP4', 4.9, 'crop=1080:1920:580:1880'),   # "meu pe vai ficar o tempo todo querendo desabar": close no pe
    (71.70, 76.70, 'C5418.MP4', 0.5, 'crop=1080:1920:760:1840'),   # "desce ate encostar no chao": pernas no caixote
]

# INDICADORES (o recurso que o cliente quer explorar mais): quadro parado SEM ROSTO, pontos verde-menta nas articulacoes,
# cada ponto entra na palavra dita (procurada na voz final). Pontos em pixels do quadro 1080x1920 JA recortado (pontos.py acha).
INDICADORES = [dict(
    inicio=80.40, fim=87.98,                                   # trecho da fala coberto pelo quadro parado
    arquivo='C5418.MP4', segundo=7.5, recorte='crop=1440:2560:640:1300',
    lado='esq',                                                # rotulos a esquerda (onde o fundo escurece)
    pontos=[('Arco plantar', (500, 866), 'arco', 'baixo'), ('Tornozelo', (610, 795), 'tornozelo', 'cima'),
            ('Joelho', (330, 435), 'joelho', 'cima'), ('Quadril', (807, 312), 'quadril', 'cima')],
    pulso='três', pulsam=['Tornozelo', 'Joelho', 'Quadril'],   # "as tres articulacoes": esses pulsam juntos
)]

# trilha (banco gratis do Magnific; trilha.py busca, baixa e acha a virada)
MUSICA = 'audio/musica/6865.mp3'                               # "Enrik", 125 bpm, a mais popular do banco
VIRADA = 14.495                                                # segundo da virada dentro da musica
TRILHA_LUFS = -32                                              # 16 LU abaixo da voz (-16)

CARTELA = dict(duracao=2.7, linhas=['Assessoria de corrida', 'Santo Antônio'])

# legenda: palavras em verde-menta e correcoes do Whisper
CHAVE = {'2027', 'correr', 'corrida', 'posterior', 'anterior', 'arco', 'plantar', 'tornozelo', 'joelho', 'quadril', 'foot', 'core',
         'valgo', 'dinâmico', 'articulações', 'três', 'pronar', 'desabar', 'caixinha'}
CORRIGE = {'footcore': 'foot core', 'footcore,': 'foot core,'}

# capa (capa.py): quadro do take da fala, zoom e texto do card
CAPA = dict(segundo=4.8, zoom=1.12, linhas=['Uma dica do', 'professor para', 'quem corre'])
