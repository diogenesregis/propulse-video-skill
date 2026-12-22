# -*- coding: utf-8 -*-
"""INDICADORES: acha as articulacoes num quadro (Vision no Mac, MediaPipe no Windows, gratis) e escreve os pontos prontos pro roteiro.py.
  $PY src/pontos.py C5418.MP4 7.5 --recorte "crop=1440:2560:640:1300"                -> pontos desse quadro
  $PY src/pontos.py C5418.MP4 --varre 5 9 --recorte "crop=1440:2560:640:1300"        -> varre o trecho e escolhe o melhor quadro
Opcoes: --juntas arco,tornozelo,joelho,quadril (padrao)  --lado direito|esquerdo (o lado DO CORPO; padrao: o mais confiavel)
Saida: verify/indicador_previa.png (pontos + rotulos + grade de 100 px) e a linha pontos=[...] pra colar no roteiro.
O recorte e no tamanho do bruto girado (Sony vertical = 2160x3840) e tem que deixar o ROSTO DE FORA: voz por cima de
rosto calado le como dessincronia (reprovado em 18/12). O script avisa se achar rosto."""
import os, sys, argparse, numpy as np
from PIL import Image, ImageDraw
from comum import *

ap = argparse.ArgumentParser()
ap.add_argument('arquivo'); ap.add_argument('segundo', nargs='?', type=float)
ap.add_argument('--varre', nargs=2, type=float); ap.add_argument('--recorte', default='')
ap.add_argument('--juntas', default='arco,tornozelo,joelho,quadril'); ap.add_argument('--lado', default='')
a = ap.parse_args()
NOMES = {'tornozelo': ('foot_joint', 'Tornozelo'), 'joelho': ('leg_joint', 'Joelho'), 'quadril': ('upLeg_joint', 'Quadril'),
         'ombro': ('shoulder_1_joint', 'Ombro'), 'cotovelo': ('forearm_joint', 'Cotovelo'), 'punho': ('hand_joint', 'Punho'),
         'pescoco': ('neck_1_joint', 'Pescoço'), 'pelve': ('root', 'Pelve'), 'cabeca': ('head_joint', 'Cabeça'), 'arco': (None, 'Arco plantar')}
PALAVRA = {'arco': 'arco', 'tornozelo': 'tornozelo', 'joelho': 'joelho', 'quadril': 'quadril', 'ombro': 'ombro', 'cotovelo': 'cotovelo',
           'punho': 'punho', 'pescoco': 'pescoço', 'pelve': 'pelve', 'cabeca': 'cabeça'}
juntas = [j.strip() for j in a.juntas.split(',')]
vf = (a.recorte + ',' if a.recorte else '') + f'scale={W}:{H}:flags=lanczos,{COR}'

T_ATUAL = [0.0]
def quadro(t, arq):
    T_ATUAL[0] = t
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{t:.3f}', '-i', f'{BR}/{a.arquivo}', '-frames:v', '1', '-vf', vf, arq])
def juntas_de(arq):
    pts, todo = {}, None
    if not MAC and a.recorte:                 # o MediaPipe acerta mais vendo a pessoa inteira: acha no quadro todo e converte pro recorte
        todo = f'{R}/_inteiro.png'; cw, ch, cx, cy = map(int, a.recorte.split('=')[1].split(':'))
        sh(['ffmpeg', '-v', 'error', '-y', '-ss', f'{T_ATUAL[0]:.3f}', '-i', f'{BR}/{a.arquivo}', '-frames:v', '1', todo])
    for ln in sh(ferr('corpo', todo or arq), ok=True).stdout.splitlines():
        p = ln.split()
        if len(p) != 4: continue
        x, y = float(p[1]), float(p[2])
        if todo: x, y = (x - cx) * W / cw, (y - cy) * H / ch
        pts[p[0]] = (x, y, float(p[3]))
    return pts
def tem_rosto(arq):
    d = f'{R}/_rosto1'; os.makedirs(d, exist_ok=True)
    for f in os.listdir(d): os.remove(f'{d}/{f}')
    Image.open(arq).convert('RGB').save(f'{d}/x.jpg')
    ln = sh(ferr('rosto', d)).stdout.split()
    return len(ln) >= 5 and float(ln[3]) > 0.04
def lado_de(pts):
    if a.lado: return 'right_' if a.lado.startswith('d') else 'left_'
    sc = {s: sum(pts.get(s + j, (0, 0, 0))[2] for j in ('foot_joint', 'leg_joint', 'upLeg_joint')) for s in ('right_', 'left_')}
    return max(sc, key=sc.get)
def nota(pts):
    s = lado_de(pts)
    v = [pts.get((s + NOMES[j][0]) if NOMES[j][0] not in ('root', 'head_joint', 'neck_1_joint') else NOMES[j][0], (0, 0, 0))[2]
         for j in juntas if NOMES[j][0]]
    return float(np.mean(v)) if v else 0.0

# escolhe o quadro
cand = f'{E}/verify/indicador_cand.png'
if a.varre:
    res = []
    for t in np.arange(a.varre[0], a.varre[1] + 1e-6, 0.25):
        quadro(t, cand); pts = juntas_de(cand); r_ = tem_rosto(cand)
        res.append((nota(pts) - (1 if r_ else 0), t, r_))
    res.sort(reverse=True)
    print('melhores quadros (nota, segundo, rosto?):', [(round(n, 2), round(t, 2), r_) for n, t, r_ in res[:5]])
    seg = res[0][1]
else:
    seg = a.segundo
quadro(seg, cand); pts = juntas_de(cand)
if tem_rosto(cand): print('AVISO: tem ROSTO neste recorte. Desca o crop (mais y) ate o rosto sair.')
s = lado_de(pts); print(f'quadro {a.arquivo} {seg:.2f} s | lado do corpo: {"direito" if s == "right_" else "esquerdo"} (se a perna do exercicio e a outra: --lado {"esquerdo" if s == "right_" else "direito"})')

# pontos
saida = []
for j in juntas:
    vis, rot = NOMES[j]
    if j == 'arco':                          # o Vision nao da o pe: estima a partir do tornozelo, pro lado dos dedos
        tz, jo = pts.get(s + 'foot_joint'), pts.get(s + 'leg_joint')
        if not tz or not jo: print('sem tornozelo/joelho pra estimar o arco'); continue
        cab, raiz = pts.get('head_joint'), pts.get('root')
        if abs(jo[0] - tz[0]) > 15: dirx = 1 if jo[0] > tz[0] else -1      # o joelho vai pra frente, por cima dos dedos
        elif cab and raiz: dirx = -1 if cab[0] < raiz[0] else 1           # sem isso, pra onde a cabeca olha
        else: dirx = 1
        canela = float(np.hypot(jo[0] - tz[0], jo[1] - tz[1]))
        x, y, c = tz[0] + dirx * 0.14 * canela, tz[1] + 0.15 * canela, min(tz[2], jo[2])
    else:
        chave = vis if vis in ('root', 'head_joint', 'neck_1_joint') else s + vis
        if chave not in pts: print('nao achei', j); continue
        x, y, c = pts[chave]
    saida.append([rot, (int(round(x)), int(round(y))), PALAVRA[j], 'cima', c])
saida.sort(key=lambda p: p[1][1])                 # de cima pra baixo; rotulos muito perto alternam cima/baixo
for i in range(1, len(saida)):
    if abs(saida[i][1][1] - saida[i - 1][1][1]) < 75: saida[i][3] = 'baixo'
for rot, xy, pal, pos, c in saida: print(f'  {rot:13s} {xy}  confianca {c:.2f}' + ('  <- conferir' if c < 0.5 else ''))

# previa
im = Image.open(cand).convert('RGBA'); d = ImageDraw.Draw(im); f = fonte(40, 520)
for x in range(0, W, 100): d.line([(x, 0), (x, H)], fill=(255, 0, 0, 90))
for y in range(0, H, 100): d.line([(0, y), (W, y)], fill=(255, 0, 0, 90))
for rot, (x, y), pal, pos, c in saida:
    d.ellipse([x - 10, y - 10, x + 10, y + 10], fill=MINT + (255,)); d.line([(x - 22, y), (110, y)], fill=(255, 255, 255, 220), width=2)
    bb = d.textbbox((0, 0), rot, font=f); d.text((110, y - 14 - bb[3] if pos == 'cima' else y + 12), rot, font=f, fill=(255, 255, 255, 255))
im.convert('RGB').save(f'{E}/verify/indicador_previa.png')
print('\nprevia: verify/indicador_previa.png (OLHE: o ponto tem que cair no centro da articulacao)')
print("cole no roteiro.py:\n    arquivo='%s', segundo=%.2f, recorte='%s',\n    pontos=[%s]," % (
    a.arquivo, seg, a.recorte, ', '.join(f"('{r}', {xy}, '{p}', '{q}')" for r, xy, p, q, c in saida)))
