# -*- coding: utf-8 -*-
"""REVISAO OBRIGATORIA do video pronto (antes de mandar pro Diogenes). Gera verify/revisao.txt, verify/folha.jpg e verify/transicoes.jpg.
Mede de verdade o que ja foi reprovado: sincronia de CADA trecho, emenda em cima de voz, volume, palavra cortada (retranscricao),
legenda curta, rosto calado debaixo da voz. "Revisei" so vale depois disso E de olhar as folhas.
uso: $PY src/revisa.py render/v1.mp4"""
import os, sys, json, subprocess, unicodedata, numpy as np
from comum import *

V = os.path.abspath(sys.argv[1]); out = []; ruim = []
def diz(s, erro=False):
    out.append(('ERRO  ' if erro else '      ') + s); print(('ERRO  ' if erro else '      ') + s, flush=True)
    if erro: ruim.append(s)
pc = json.load(open(f'{E}/verify/pecas.json', encoding='utf-8')); PECAS, P0, VEL = pc['pecas'], pc['P0'], pc['vel']

# 1. sincronia: voz (stem) x voz limpa do bruto, trecho por trecho; e video final x stem
iso = le_wav(A_ISO); voz = le_wav(f'{R}/stem_voz.wav')
r = subprocess.run(['ffmpeg', '-v', 'error', '-i', V, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
fin = np.frombuffer(r.stdout, np.float32)
def env(x, t0, n, hop):
    w = int(hop * SR); i0 = int(t0 * SR); s = x[i0:i0 + n * w]
    if len(s) < n * w: s = np.r_[s, np.zeros(n * w - len(s))]
    return np.log(np.sqrt((s.reshape(n, w) ** 2).mean(1)) + 1e-6)
pior, pior_f = 0, 0
for i, (q0, q1) in enumerate(PECAS):
    to = P0[i] / VEL / FPS; d = (q1 - q0) / FPS / VEL; n = int(d / 0.005)
    a = env(voz, to, n, 0.005); b = env(iso, q0 / FPS, n, 0.005 * VEL)
    a, b = a - a.mean(), b - b.mean()
    lag = max(range(-12, 13), key=lambda L: float(np.dot(a[max(0, L):n + min(0, L)], b[max(0, -L):n - max(0, L)]))) * 5
    x, y = fin[int(to * SR):int((to + d) * SR)], voz[int(to * SR):int((to + d) * SR)]; m = min(len(x), len(y))
    lf = max(range(-480, 481, 24), key=lambda s: float(np.dot(x[max(0, s):m + min(0, s)], y[max(0, -s):m - max(0, s)]))) / 48
    pior, pior_f = max(pior, abs(lag)), max(pior_f, abs(lf))
diz(f'sincronia: voz x bruto pior trecho {pior} ms | video final x voz pior trecho {pior_f:.0f} ms (limite 15)', pior > 15 or pior_f > 15)

# 2. emendas: nenhum corte com voz soando (energia da voz limpa no ponto do corte)
en = energia_10ms(iso); com_som, perto = [], []
for i, (q0, q1) in enumerate(PECAS):
    e0, e1 = en[int(q0 / FPS * 100)], en[min(len(en) - 1, int(q1 / FPS * 100) - 1)]
    if i and PECAS[i - 1][1] == q0: e0 = -99               # DIVIDE: o zoom troca, mas o som segue sem corte
    if i + 1 < len(PECAS) and PECAS[i + 1][0] == q1: e1 = -99
    item = (i, round(q0 / FPS, 2), round(q1 / FPS, 2), round(float(e0)), round(float(e1)))
    if max(e0, e1) > -50: com_som.append(item)            # -50 = limite de fala do motor
    elif max(e0, e1) > -55: perto.append(item)
diz(f'emendas com voz soando (> -50 dB): {com_som or "nenhuma"}', bool(com_som))
if perto: diz(f'   perto do limite (-55 a -50 dB, ouvir): {perto}')

# 3. volume
i_, pk = lufs_arq(V)
diz(f'master {i_:.1f} LUFS, pico {pk} dBTP (alvo -14 / <= -1)', abs(i_ + 14) > 0.4 or (pk is not None and pk > -0.9))
tf = pc['t_fala']
lv = lufs(voz[:int(tf * SR)]); lt = lufs(le_wav(f'{R}/stem_trilha.wav', 2)[:int(tf * SR)])
diz(f'voz {lv:.1f} LUFS | trilha {lt:.1f} LUFS na fala -> {lv - lt:.1f} LU abaixo (15 a 18)', not 14.5 <= lv - lt <= 18.5)
e = energia_10ms(voz[:int(tf * SR)])
diz(f'voz: fala (p90) {np.percentile(e, 90):.0f} dBFS, fundo nas pausas (p10) {np.percentile(e, 10):.0f} dBFS')

# 4. retranscricao do video pronto x texto original dos SEGS (palavra cortada aparece aqui)
js = f'{R}/revisa.json'
subprocess.run([WH, f'{SRC}/transcreve.py', V, js], capture_output=True)
def norm(w): return ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c.isalnum() and not unicodedata.combining(c))
rv = json.load(open(js, encoding='utf-8')); ouvido = [norm(w['word']) for s in rv['segments'] for w in s.get('words', [])]
CR = getattr(P, 'CORRIGE', {})                             # compara com o texto da LEGENDA (ja corrigido), pelo meio da palavra como o motor
fr = json.load(open(FALA_JSON, encoding='utf-8')); orig = [(w['start'] + 0.0001 * n, norm(pw)) for s in fr['segments'] for w in s.get('words', [])
                                         if any(a - 0.02 <= (w['start'] + w['end']) / 2 <= b + 0.05 for a, b in P.SEGS)
                                         for n, pw in enumerate(CR.get(w['word'].strip(), w['word'].strip()).split())]
orig += [(ti + 0.001 * n, norm(pw)) for (ti, pals) in getattr(P, 'INSERE', []) for n, pw in enumerate(pals)]   # fala baixa que o Whisper do bruto perdeu
orig = [w for _t, w in sorted(orig, key=lambda x: x[0])]   # estavel: empate de tempo mantem a ordem falada
import difflib
dif = [(t, ' '.join(orig[i1:i2]), ' '.join(ouvido[j1:j2])) for t, i1, i2, j1, j2 in
       difflib.SequenceMatcher(a=orig, b=ouvido, autojunk=False).get_opcodes()
       if t != 'equal' and ''.join(orig[i1:i2]) != ''.join(ouvido[j1:j2])]     # "foot core" x "footcore" nao conta
diz(f'retranscricao: {len(dif)} diferencas (cada uma: transcrever o MESMO trecho do bruto sozinho; se la tambem sai assim, e a fala dele)')
for t, a, b in dif: diz(f'   {t}: original "{a}" -> ouvido "{b}"')

# 5. legenda
legs = json.load(open(f'{E}/verify/legendas.json', encoding='utf-8'))
curtas = [(round(a, 2), ' '.join(p)) for a, b, p in legs if b - a < 0.38]
diz(f'legendas: {len(legs)} blocos; curtas (< 0,38 s): {curtas or "nenhuma"}', bool(curtas))

# 6. rosto calado debaixo da voz: nada de rosto nas coberturas e nos indicadores
d = f'{R}/rev_fr'; os.makedirs(d, exist_ok=True)
for f in os.listdir(d): os.remove(f'{d}/{f}')
mapa = json.load(open(f'{E}/verify/mapa.json', encoding='utf-8'))
ks = [k for k, m in enumerate(mapa) if m[0] in ('COBERTURA', 'INDICADOR')][::10]
for k in ks:
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{k / FPS:.3f}', '-i', V, '-frames:v', '1', '-vf', 'scale=540:960', f'{d}/f_{k:05d}.jpg'])
rost = sh(ferr('rosto', d)).stdout.splitlines() if ks else []
com_rosto = [ln.split()[0] for ln in rost if not ln.endswith('-') and float(ln.split()[3]) > 0.05]
diz(f'rosto em cobertura/indicador: {com_rosto or "nenhum"} ({len(ks)} quadros olhados)', bool(com_rosto))

# 7. folhas pra OLHAR
sh(['ffmpeg', '-v', 'error', '-y', '-i', V, '-vf', 'fps=2,scale=135:-1,tile=12x8', '-frames:v', '1', f'{E}/verify/folha.jpg'])
tiras = []
for n, tt in enumerate(pc['trans']):
    f = f'{R}/tr_{n}.jpg'; tiras.append(f)
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, tt - 0.30):.3f}', '-t', '0.66', '-i', V, '-vf', 'scale=120:-1,tile=20x1', '-frames:v', '1', f])
if tiras:
    sh(['ffmpeg', '-v', 'error', '-y'] + sum([['-i', f] for f in tiras], []) +
       ['-filter_complex', ''.join(f'[{i}]' for i in range(len(tiras))) + f'vstack=inputs={len(tiras)}' if len(tiras) > 1 else 'null',
        f'{E}/verify/transicoes.jpg'])
open(f'{E}/verify/revisao.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print('\nRESULTADO:', 'TEM ERRO, nao mande' if ruim else 'medicoes ok. Agora OLHE verify/folha.jpg e verify/transicoes.jpg antes de mandar.')
