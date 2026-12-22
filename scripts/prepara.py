# -*- coding: utf-8 -*-
"""Prepara os intermediarios da fala (uma vez por video; pula o que ja existe). FALA = um take, ou varios emendados (tomadas.py):
  A_int.mp4   - a fala em 1440x2560, cor aprovada, todo quadro chave. O motor corta por INDICE de quadro:
                o -ss do ffmpeg no bruto Sony errou 6+ quadros em alguns planos e tirou a boca do som (v2/v3 do P1 reprovadas).
                Com varios takes, confere a emenda sozinho: 3 quadros de cada janela tem que ser os quadros certos do bruto.
  A_audio.wav - o som da fala, desde o zero (corte por amostra).
  A_iso.wav   - a voz limpa: AUSoundIsolation da Apple no Mac, DeepFilterNet no Windows (gratis). O atraso do filtro (2704 e 1440
                amostras a 48 kHz) e medido e tirado.
                Com varios takes, todos vao pro mesmo nivel de voz (as lapelas do P2 variavam 8 dB).
  rostos.txt  - o rosto de quem fala a 6 qps (Vision), pro zoom de corte enquadrar.
uso: $PY src/prepara.py"""
import os, json, subprocess, numpy as np
from concurrent.futures import ThreadPoolExecutor
from comum import *
from tomadas import janelas

J = janelas(P.FALA); VARIOS = J[0][2] is not None
for (arq, *_r) in J: assert os.path.exists(f'{BR}/{arq}'), f'nao achei {BR}/{arq}: rode o baixa_brutos.py'
src = f'{BR}/{J[0][0]}'
cor_de = lambda k: (',' + P.FALA[k][3]) if VARIOS and len(P.FALA[k]) > 3 else ''     # filtro de cor so daquele take
# mudou a FALA ou a cor -> refaz a imagem e o rosto; mudaram as janelas -> refaz o som (mexer na cor nao refaz o som)
chave = dict(v=json.dumps([P.FALA, COR]), a=json.dumps([list(j[:3]) for j in P.FALA] if VARIOS else P.FALA))
CH = f'{R}/fala_chave.json'; ant = json.load(open(CH, encoding='utf-8')) if os.path.exists(CH) else (None if VARIOS else chave)
mudou = {k: not ant or ant.get(k) != chave[k] for k in chave}
ult = max(os.path.getmtime(f'{BR}/{a}') for (a, *_r) in J)
novo = lambda arq, k: mudou[k] or not os.path.exists(arq) or os.path.getmtime(arq) < ult
X264 = ['-fps_mode', 'passthrough', '-c:v', 'libx264', '-preset', 'fast', '-crf', '10', '-g', '1', '-pix_fmt', 'yuv420p']

def canal(arq):
    """o canal que tem a fala: a lapela pode vir so de um lado (no P2 o canal esquerdo e silencio)"""
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    a = np.frombuffer(r.stdout, np.float32).reshape(-1, 2); e = (a ** 2).mean(0)
    return a[:, int(e[1] > e[0])] if e.max() > 30 * e.min() + 1e-12 else a.mean(1)
def cinza(arq, qs, pre=''):
    """os quadros qs (indices em ordem) de um video, pequenos e em cinza"""
    sel = '+'.join(f'eq(n\\,{q})' for q in qs)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vf', f'select={sel},{pre}scale=135:240,format=gray', '-fps_mode', 'passthrough',
                        '-frames:v', str(len(qs)), '-f', 'rawvideo', '-'], capture_output=True)
    return np.frombuffer(r.stdout, np.uint8).reshape(-1, 240, 135).astype(np.float32)
def confere_emenda():
    """a imagem emendada e o quadro certo do bruto? (a revisao compara som com som e nao pegaria uma janela deslocada)"""
    pts = [[q0 + int((q1 - q0) * f) for f in (0.25, 0.5, 0.75)] for (_a, q0, q1, _o) in J]
    a = cinza(A_INT, [off + c - q0 for (_a, q0, _q1, off), cs in zip(J, pts) for c in cs]).reshape(len(J), 3, 240, 135)
    def um(k):
        arq, qs = J[k][0], [c + d for c in pts[k] for d in range(-3, 4)]
        b = cinza(f'{BR}/{arq}', qs, f'scale=1440:2560:flags=lanczos{cor_de(k)},{COR},').reshape(3, 7, 240, 135)
        return int(np.argmin(((b - a[k][:, None]) ** 2).mean((2, 3)).sum(0))) - 3
    with ThreadPoolExecutor(3) as ex: d = list(ex.map(um, range(len(J))))
    print('emenda, quadros de diferenca pro bruto em cada take:', d, '(tem que ser tudo 0)')
    if any(d): raise SystemExit('a emenda saiu do lugar: apague A_int.mp4 e rode de novo')

fez = novo(A_INT, 'v')
if fez and not VARIOS:
    print('A_int.mp4 (1440x2560, todo quadro chave) ...', flush=True)
    sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-vf', f'scale=1440:2560:flags=lanczos,{COR}'] + X264 + [A_INT])
elif fez:
    print(f'A_int.mp4: {len(J)} janelas emendadas por indice de quadro (1440x2560, todo quadro chave) ...', flush=True)
    ent = sum([['-i', f'{BR}/{arq}'] for (arq, *_r) in J], [])
    fil = [f'[{k}:v]select=between(n\\,{q0}\\,{q1 - 1}),setpts=N/(30000/1001)/TB,scale=1440:2560:flags=lanczos{cor_de(k)}[v{k}]'
           for k, (_a, q0, q1, _o) in enumerate(J)]
    fil.append(''.join(f'[v{k}]' for k in range(len(J))) + f'concat=n={len(J)}:v=1:a=0,{COR}[out]')
    sh(['ffmpeg', '-v', 'error', '-y'] + ent + ['-filter_complex', ';'.join(fil), '-map', '[out]'] + X264 + [A_INT])
cont = lambda f: sh(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_packets', '-show_entries', 'stream=nb_read_packets',
                     '-of', 'csv=p=0', f]).stdout.strip().strip(',')
print('quadros: bruto', sum(q1 - q0 for (_a, q0, q1, _o) in J) if VARIOS else cont(src), '| A_int', cont(A_INT), '(tem que ser igual)')
if fez and VARIOS: confere_emenda()

if novo(A_WAV, 'a'):
    if not VARIOS: sh(['ffmpeg', '-v', 'error', '-y', '-i', src, '-vn', '-ac', '1', '-ar', str(SR), '-c:a', 'pcm_s16le', A_WAV])
    else:
        partes = []
        for (arq, q0, q1, _off) in J:
            s0, n = int(round(q0 / FPS * SR)), int(round((q1 - q0) / FPS * SR))
            x = canal(f'{BR}/{arq}')[s0:s0 + n]; partes.append(np.r_[x, np.zeros(n - len(x), np.float32)])
        grava_wav(A_WAV, np.concatenate(partes))

if novo(A_ISO, 'a'):
    print('voz limpa', '(AUSoundIsolation) ...' if MAC else '(DeepFilterNet) ...', flush=True)
    cru = f'{R}/A_iso_cru.wav'; sh(ferr('isola_voz', A_WAV, cru, '100'))
    a, b = le_wav(A_WAV), le_wav(cru)
    atrasos = []
    for c in np.linspace(2, max(3, len(a) / SR - 5), 5):
        i0 = int(c * SR); seg = a[i0:i0 + 3 * SR]
        if np.abs(seg).max() < 1e-4: continue
        atrasos.append(max(range(0, 9600), key=lambda k: float(np.dot(seg, b[i0 + k:i0 + k + len(seg)]))))
    k = int(np.median(atrasos)); print('atraso do isolador:', atrasos, '-> tira', k, 'amostras')
    out = b[k:k + len(a)]; out = np.r_[out, np.zeros(len(a) - len(out), np.float32)]
    e_a, e_b = energia_10ms(a), energia_10ms(out)
    q = np.argsort(e_a)[:len(e_a) // 6]
    print(f'ruido nas pausas: {e_a[q].mean():.1f} dB -> {e_b[q].mean():.1f} dB')
    if VARIOS:                                    # cada take no MESMO nivel de fala do P1/P4 (mediana de -30 dBFS): sem isso, o limite
        for (arq, q0, q1, off) in J:              # de fala do motor (-50 dBFS) e o volume mudam de uma pessoa pra outra
            s0, s1 = int(round(off / FPS * SR)), int(round((off + q1 - q0) / FPS * SR))
            e = energia_10ms(out[s0:s1]); fala = float(np.median(e[e > np.percentile(e, 95) - 25]))
            g = min(-30 - fala, 20 * np.log10(0.95 / (np.abs(out[s0:s1]).max() + 1e-9))); out[s0:s1] *= 10 ** (g / 20)
            print(f'   {arq}: fala em {fala:.1f} dBFS -> ganho {g:+.1f} dB')
    grava_wav(A_ISO, out)

if novo(ROSTOS, 'v'):
    print('rosto', '(Vision) ...' if MAC else '(YuNet) ...', flush=True)
    d = f'{R}/rosto_fr'; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', A_INT, '-vf', 'fps=6,scale=540:960', '-q:v', '4', f'{d}/f_%05d.jpg'])
    out = sh(ferr('rosto', d)).stdout
    open(ROSTOS, 'w', encoding='utf-8').write(out)
    print('rosto achado em', sum(1 for l in out.splitlines() if not l.endswith('-')), 'de', len(out.splitlines()), 'amostras')
json.dump(chave, open(CH, 'w', encoding='utf-8'))
print('ok. Proximo: $WH src/transcreve.py (fala) e escolher os SEGS no roteiro.py')
