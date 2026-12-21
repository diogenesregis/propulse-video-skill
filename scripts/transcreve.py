# -*- coding: utf-8 -*-
"""Transcricao com tempo por palavra (mlx-whisper turbo, gratis). Rodar com o Python do Whisper ($WH).
  $WH src/transcreve.py                    -> a fala inteira (A_audio.wav): verify/fala.json e verify/fala_frases.txt
  $WH src/transcreve.py entrada saida.json -> qualquer audio/video (o motor usa pra voz final; a revisao, pro video pronto)
ATENCAO: o Whisper ADIANTA o comeco das frases (0,2 a 0,5 s neste material). Por isso o fala_frases.txt mostra, ao lado,
onde a voz comeca de verdade (energia da voz limpa). Corte e legenda saem da energia, nunca do tempo cru do Whisper."""
import os, sys, json, numpy as np
import mlx_whisper
MODELO = 'mlx-community/whisper-large-v3-turbo'

def transcreve(arq):
    return mlx_whisper.transcribe(arq, path_or_hf_repo=MODELO, language='pt', word_timestamps=True, condition_on_previous_text=False)

if len(sys.argv) > 2:
    r = transcreve(sys.argv[1]); json.dump(r, open(sys.argv[2], 'w'), ensure_ascii=False); print(r['text']); sys.exit()

from comum import A_WAV, A_ISO, FALA_JSON, E, le_wav, energia_10ms
r = transcreve(A_WAV); json.dump(r, open(FALA_JSON, 'w'), ensure_ascii=False)
en = energia_10ms(le_wav(A_ISO)) if os.path.exists(A_ISO) else None
def voz_real(t, ate=0.8):
    if en is None: return None
    for k in range(int(t * 100), min(len(en), int((t + ate) * 100))):
        if en[k] > -50: return k / 100
    return None
with open(f'{E}/verify/fala_frases.txt', 'w') as f:
    f.write('# frase | tempo do Whisper | voz comeca de verdade em (energia da voz limpa)\n')
    for s in r['segments']:
        ws = s.get('words', [])
        if not ws: continue
        vr = voz_real(ws[0]['start'])
        f.write(f"[{ws[0]['start']:6.2f}-{ws[-1]['end']:6.2f}]  voz real {vr if vr is not None else '?'}  {s['text'].strip()}\n")
print(r['text']); print('ok:', FALA_JSON, '+ verify/fala_frases.txt')
