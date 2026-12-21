# -*- coding: utf-8 -*-
"""TODAS as decisoes deste video ficam aqui; o resto de src/ e motor e nao muda.
EXEMPLO PREENCHIDO (modelo "entrevista"), APROVADO em 21/12/2026 ("pode subir"). Troque NOME, RENDER, FALA e tudo o que e do video.
P4 de dezembro/2026, "Entrevista com aluno" (card NyQAUmi8): o Davi pergunta ao Gabriel o exercicio que ele mais gosta e o que
ele odeia; os dois continuam no treino ("ma noticia"). Plano aprovado em 21/12/2026 ("sim").
Tempos em segundos do bruto da FALA (C5424). verify/fala_frases.txt tem as frases; a borda certa vem da energia."""
import os

NOME = 'PROPULSE - ENTREVISTA COM ALUNO'                       # prefixo dos arquivos do POSTAR
RENDER = os.path.expanduser('~/Developer/_render/propulse_p4')  # disco interno
BRUTOS = RENDER + '/brutos'                                    # onde o baixa_brutos.py copiou os MP4 do tema
FALA = 'C5424.MP4'                                             # Davi entrevista o Gabriel (Sony 4K vertical)
COR = None                                                     # None = a cor aprovada (comum.GRADE)

# fala que fica, NA ORDEM: sai so o "Pode ir?" do comeco e o "Bem aquele ali, ne? / E aquele, e aquele." (enrola).
SEGS = [(2.70, 28.55), (30.75, 61.75)]
VEL = 1.15
ZOOM_MEDIO = 1.30
PAUSA_FICA = [44.7]                # o silencio entre "ma noticia." e "Ele vai continuar no treino." fica inteiro (a piada)
DIVIDE = [9.60, 33.62]                   # troca o zoom ao voltar da cobertura e na entrada de "E o que voce nao gosta"
ZOOM_EM = [(3.0, 1.0), (43.0, 1.0), (45.3, 1.30)]   # abre aberto (plano nunca comeca cortado); "ma noticia" aberto e "Ele vai continuar no treino" FECHA no rosto (a piada)

# secoes: (tempo no bruto, titulo ou None). Cada uma entra com zoom+desfoque e o quick whoosh.
SECOES = [(21.55, 'O preferido'), (33.62, 'O que ele odeia'), (44.93, None)]
VIRADA_NA = 2                                                  # a virada da trilha cai em "Ele vai continuar no treino"

# coberturas SEM ROSTO sob a fala: (inicio, fim no bruto da FALA, arquivo, segundo do arquivo, recorte no 2160x3840)
COBERTURAS = [
    (6.74, 9.58, 'C5422.MP4', 5.35, None),   # "da turma das 4 horas. Pode terminar ai com calma, viu Gabriel?": ele de costas, kettlebell
]

# INDICADOR EM MOVIMENTO: os pontos acompanham o Gabriel na marcha com a kettlebell (C5422), em camera lenta, sem o rosto.
# Quadril e quadriceps da perna de apoio (a esquerda dele = direita da imagem); cada ponto entra na palavra do Davi.
INDICADORES = [dict(
    inicio=46.70, fim=52.50,                                   # "A gente precisa trabalhar essa estabilidade de quadril, ... de quadriceps."
    arquivo='C5422.MP4', segundo=12.25, movimento=True, vel=0.6,
    alvo=(340, 1120), topo=800, pos=0.36, lado='dir', ajuste='eq=gamma=1.6',   # a tomada e escura (parede verde, short preto)
    pontos=[('Quadril', 'left_upLeg_joint', 'quadril', 'cima'),
            ('Quadríceps', ('left_upLeg_joint', 'abaixo', 170), 'quadríceps', 'cima')],
    # o quadriceps fica preso 170 px abaixo do quadril: de frente, o Vision troca o joelho esquerdo e o direito quando a perna sobe
)]

# trilha (banco gratis do Magnific): "Rakkas", 123 bpm; a subida de ~5 s fica sob "skater squat... ma noticia" e a virada cai na piada
MUSICA = 'audio/musica/5618.mp3'
VIRADA = 108.683
TRILHA_LUFS = -32

CARTELA = dict(duracao=2.7, linhas=['Santo Antônio', 'Santa Lúcia'])

# legenda: palavras em verde-menta e correcoes do Whisper
CHAVE = {'odeia', 'preferido', 'barra', 'h', 'skater', 'squat', 'má', 'notícia', 'continuar', 'quadril', 'quadríceps',
         'estabilidade', 'excêntrica', 'bola'}
CORRIGE = {}
# o Whisper do bruto perdeu fala baixa/sobreposta que a voz final tem: (tempo no bruto onde entra, [palavras])
# (o "skater, skater" que a 1a retranscricao ouviu NAO existe: a onda mostra um "skater" so, com hesitacao antes do "squat")
INSERE = [(57.70, ['Beleza,', 'beleza.']), (61.00, ['Valeu.'])]

# capa (capa.py): quadro do take da fala, zoom e texto do card
CAPA = dict(segundo=60.95, zoom=1.10, linhas=['Quem treina', 'aqui conta', 'como é'])
