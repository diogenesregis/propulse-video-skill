# -*- coding: utf-8 -*-
"""Capa do Reels no padrao aprovado: quadro do take da fala (cor aprovada), degrade escuro embaixo, texto do card em
Inter Tight Light grande a esquerda, fio verde-menta e o logo branco. Texto dentro do recorte 3:4 do grid (y 240-1680), sem cobrir o rosto.
uso: $PY src/capa.py [saida.png]      (le CAPA = dict(segundo, zoom, linhas) do roteiro.py)"""
import sys
from PIL import Image, ImageDraw
from comum import *
c = P.CAPA; out = sys.argv[1] if len(sys.argv) > 1 else f'{E}/capa/capa.png'
os.makedirs(os.path.dirname(out), exist_ok=True)
q = int(round(c['segundo'] * FPS)); z = c.get('zoom', 1.12)
cw, ch = int(1440 / z) // 2 * 2, int(2560 / z) // 2 * 2
sh(['ffmpeg', '-v', 'error', '-y', '-i', A_INT, '-vf', f"select=eq(n\\,{q}),crop={cw}:{ch}:{(1440 - cw) // 2}:{int((2560 - ch) * 0.2)},scale={W}:{H}:flags=lanczos",
    '-frames:v', '1', f'{R}/capa_base.png'])
img = Image.open(f'{R}/capa_base.png').convert('RGBA')
g = Image.new('L', (W, H), 0); d = ImageDraw.Draw(g)
for y in range(950, H): d.line([(0, y), (W, y)], fill=int(150 * ((y - 950) / (H - 950)) ** 1.3))
img = Image.composite(Image.new('RGBA', (W, H), (10, 10, 10, 255)), img, g)
f = fonte(108, 300); d = ImageDraw.Draw(img); y = 1130
for ln in c['linhas']:
    bb = d.textbbox((0, 0), ln, font=f); d.text((90, y - bb[1]), ln, font=f, fill=BRANCO); y += bb[3] - bb[1] + 30
d.line([(94, y + 18), (94 + 190, y + 18)], fill=MINT, width=4)
logo = Image.open(LOGO); logo = logo.crop(logo.getbbox()); lw = 250
logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS); img.alpha_composite(logo, (92, y + 62))
if y + 62 + logo.height > 1680: print('AVISO: o logo passou de y 1680 (fora do recorte 3:4 do grid)')
img.convert('RGB').save(out); print('ok', out)
