# -*- coding: utf-8 -*-
"""Copia SO os brutos do tema do card (OneDrive, so na nuvem) pro disco interno (BRUTOS do roteiro.py), um por vez,
e devolve cada original pra nuvem (evict: libera o disco, nao apaga nada). Nada pode depender do HD externo: ele sai do Mac.
uso: $PY src/baixa_brutos.py "<pasta do tema no OneDrive>" [arquivo.MP4 ...]   (sem nomes = todos os .MP4 da pasta)"""
import os, sys, shutil
from comum import *
pasta = sys.argv[1]; nomes = sys.argv[2:] or sorted(f for f in os.listdir(pasta) if f.upper().endswith(('.MP4', '.MOV')))
os.makedirs(BR, exist_ok=True); ev = compila('evict')
livre = shutil.disk_usage(BR).free / 1e9
total = sum(os.path.getsize(f'{pasta}/{n}') for n in nomes) / 1e9
print(f'{len(nomes)} arquivos, {total:.1f} GB; livre no disco interno: {livre:.0f} GB')
if total > livre - 3: raise SystemExit('pouco espaco (precisa sobrar 3 GB): veja os takes com o ve_takes.py e baixe so os escolhidos')
for n in nomes:
    o, d = f'{pasta}/{n}', f'{BR}/{n}'
    if not os.path.exists(d) or os.path.getsize(d) != os.path.getsize(o): hidrata(o); shutil.copyfile(o, d)
    ok = os.path.getsize(d) == os.path.getsize(o)
    if ok: subprocess.run([ev, o], capture_output=True)
    dur = sh(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', d]).stdout.strip()
    print(('ok ' if ok else 'ERRO ') + n, dur, 's')
