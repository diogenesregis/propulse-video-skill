# -*- coding: utf-8 -*-
"""Ve TODOS os takes de uma pasta do OneDrive sem encher o disco, pra escolher antes de baixar o 4K (P2: 19 takes, 6,8 GB livres).
De cada arquivo: copia leve (960 px de altura) e som em RENDER/takes, original de volta pra nuvem, transcricao e folha de quadros.
uso: $PY src/ve_takes.py "<pasta do tema no OneDrive>" [arquivo.MP4 ...]      (sem nomes = todos os videos da pasta)
sai: verify/takes/<take>.jpg (um quadro a cada 1,5 s, com o tempo) e verify/takes/falas.txt (as frases, com o tempo no BRUTO)
Depois: escolher um take por assunto (o Whisper mostra quem errou e repetiu), baixar so esses e montar a FALA do roteiro.py."""
import os, sys, io, json
from PIL import Image, ImageDraw
from comum import *
pasta = sys.argv[1]; nomes = sys.argv[2:] or sorted(f for f in os.listdir(pasta) if f.upper().endswith(('.MP4', '.MOV')))
T, V, PASSO = f'{R}/takes', f'{E}/verify/takes', 1.5
os.makedirs(T, exist_ok=True); os.makedirs(V, exist_ok=True); ft = fonte(24, 700); falas = []
for n in nomes:
    o, b = f'{pasta}/{n}', os.path.splitext(n)[0]; leve, wav, js = f'{T}/{b}.mp4', f'{T}/{b}.wav', f'{T}/{b}.json'
    if not os.path.exists(leve):
        hidrata(o); parte = f'{T}/{b}_parte.mp4'
        tem_som = sh(['ffprobe', '-v', 'error', '-select_streams', 'a:0', '-show_entries', 'stream=index', '-of', 'csv=p=0', o]).stdout.strip()
        sh(['ffmpeg', '-v', 'error', '-y', '-i', o, '-map', '0:v:0', '-vf', 'scale=-2:960', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '28', parte] +
           (['-map', '0:a:0', '-ac', '1', '-ar', '16000', '-c:a', 'pcm_s16le', wav] if tem_som else []))
        os.replace(parte, leve); subprocess.run(ferr('evict', o), capture_output=True)      # devolve o original pra nuvem
    if os.path.exists(wav) and not os.path.exists(js): sh([WH, f'{SRC}/transcreve.py', wav, js])
    dur = float(sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', leve]).stdout)
    fr = [(w[0]['start'], w[-1]['end'], s['text'].strip()) for s in (json.load(open(js, encoding='utf-8'))['segments'] if os.path.exists(js) else []) if (w := s.get('words'))]
    falas += [f'== {b} ({dur:.1f} s)'] + [f'   [{a:6.2f}-{z:6.2f}] {t}' for a, z, t in fr]; print('\n'.join(falas[-len(fr) - 1:]), flush=True)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', leve, '-vf', f'fps=1/{PASSO},scale=-2:320', '-f', 'image2pipe', '-c:v', 'mjpeg', '-q:v', '4', '-'], capture_output=True).stdout
    qs = [Image.open(io.BytesIO(b'\xff\xd8' + p)) for p in r.split(b'\xff\xd8')[1:]]
    if not qs: continue
    lw = qs[0].width; fo = Image.new('RGB', (10 * (lw + 2), -(-len(qs) // 10) * 322)); dr = ImageDraw.Draw(fo)
    for i, q in enumerate(qs):
        x, y = i % 10 * (lw + 2), i // 10 * 322; fo.paste(q, (x, y))
        dr.text((x + 6, y + 4), f'{i * PASSO:.1f}', font=ft, fill=(255, 230, 0), stroke_width=2, stroke_fill=(0, 0, 0))
    fo.save(f'{V}/{b}.jpg', quality=82)
open(f'{V}/falas.txt', 'w', encoding='utf-8').write('\n'.join(falas) + '\n')
print(f'ok: {len(nomes)} takes. Olhe {V}/*.jpg e {V}/falas.txt')
