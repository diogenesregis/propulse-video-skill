# -*- coding: utf-8 -*-
"""Prepara os intermediarios do take da fala (uma vez por video; pula o que ja existe):
  A_int.mp4  - o take INTEIRO em 1440x2560, cor aprovada, todo quadro chave. O motor corta por INDICE de quadro:
               o -ss do ffmpeg no bruto Sony errou 6+ quadros em alguns planos e tirou a boca do som (v2/v3 reprovadas).
  A_audio.wav - o audio inteiro, desde o zero (corte por amostra).
  A_iso.wav   - a voz limpa pelo AUSoundIsolation da Apple (gratis). O atraso do AU (2704 amostras a 48 kHz) e medido e tirado.
  rostos.txt  - o rosto dele a 6 qps (Vision), pro zoom de corte enquadrar.
uso: $PY src/prepara.py"""
import os, numpy as np
from comum import *

src = f'{BR}/{P.FALA}'
assert os.path.exists(src), f'nao achei {src}: rode o baixa_brutos.py'
novo = lambda arq: not os.path.exists(arq) or os.path.getmtime(arq) < os.path.getmtime(src)

if novo(A_INT):
    print('A_int.mp4 (1440x2560, todo quadro chave) ...', flush=True)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', f'scale=1440:2560:flags=lanczos,{COR}', '-fps_mode', 'passthrough',
        '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-g', '1', '-pix_fmt', 'yuv420p', A_INT])
n_bruto = sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', src]).stdout.strip().strip(',')
n_int = sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets', '-of', 'csv=p=0', A_INT]).stdout.strip().strip(',')
print('quadros: bruto', n_bruto, '| A_int', n_int, '(tem que ser igual)')

if novo(A_WAV):
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', A_WAV])

if novo(A_ISO):
    print('voz limpa (AUSoundIsolation) ...', flush=True)
    iso = compila('isola_voz'); cru = f'{R}/A_iso_cru.wav'
    sh([iso, A_WAV, cru, '100'])
    a, b = le_wav(A_WAV), le_wav(cru)
    atrasos = []
    for c in np.linspace(2, max(3, len(a) / SR - 5), 5):
        i0 = int(c * SR); seg = a[i0:i0 + 3 * SR]
        if np.abs(seg).max() < 1e-4: continue
        atrasos.append(max(range(0, 9600), key=lambda k: float(np.dot(seg, b[i0 + k:i0 + k + len(seg)]))))
    k = int(np.median(atrasos)); print('atraso do isolador:', atrasos, '-> tira', k, 'amostras')
    out = b[k:k + len(a)]; out = np.r_[out, np.zeros(len(a) - len(out), np.float32)]
    grava_wav(A_ISO, out)
    e_a, e_b = energia_10ms(a), energia_10ms(out)
    q = np.argsort(e_a)[:len(e_a) // 6]
    print(f'ruido nas pausas: {e_a[q].mean():.1f} dB -> {e_b[q].mean():.1f} dB')

if novo(ROSTOS):
    print('rosto (Vision) ...', flush=True)
    d = f'{R}/rosto_fr'; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', A_INT, '-vf', 'fps=6,scale=540:960', '-q:v', '4', f'{d}/f_%05d.jpg'])
    out = sh([compila('rosto'), d]).stdout
    open(ROSTOS, 'w').write(out)
    print('rosto achado em', sum(1 for l in out.splitlines() if not l.endswith('-')), 'de', len(out.splitlines()), 'amostras')
print('ok. Proximo: $WH src/transcreve.py (fala) e escolher os SEGS no roteiro.py')
