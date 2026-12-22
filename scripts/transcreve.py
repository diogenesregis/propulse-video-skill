# -*- coding: utf-8 -*-
"""Transcricao com tempo por palavra (Whisper large-v3-turbo local, gratis): mlx-whisper no Mac, faster-whisper no Windows.
  $WH src/transcreve.py                    -> a fala inteira (A_audio.wav): verify/fala.json e verify/fala_frases.txt
  $WH src/transcreve.py entrada saida.json -> qualquer audio/video (o motor usa pra voz final; a revisao, pro video pronto)
ATENCAO: o Whisper ADIANTA o comeco das frases (0,2 a 0,5 s neste material). Por isso o fala_frases.txt mostra, ao lado,
onde a voz comeca de verdade (energia da voz limpa). Corte e legenda saem da energia, nunca do tempo cru do Whisper."""
import os, sys, json, subprocess
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
OP = dict(language='pt', word_timestamps=True, condition_on_previous_text=False)

def transcreve(arq):
    try: import mlx_whisper
    except ImportError: return pelo_faster(arq)
    return mlx_whisper.transcribe(arq, path_or_hf_repo='mlx-community/whisper-large-v3-turbo', **OP)
def pelo_faster(arq):
    """mesma saida do mlx-whisper. Usa a placa NVIDIA se ela responder; senao, o processador (int8)"""
    import ctranslate2, numpy as np
    from faster_whisper import WhisperModel
    # o audio vai ja lido pelo ffmpeg: o faster-whisper 1.2.1 nao abre arquivo com o PyAV atual (erro 'metadata_errors', 22/12/2026)
    som = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
    if not len(som): raise SystemExit(f'nao li o som de {arq}')
    modelo = os.environ.get('WHISPER_MODELO', 'large-v3-turbo')
    for disp, tipo in ([('cuda', 'float16')] if ctranslate2.get_cuda_device_count() else []) + [('cpu', 'int8')]:
        try: segs = list(WhisperModel(modelo, device=disp, compute_type=tipo).transcribe(som, **OP)[0]); break
        except Exception as e:                          # placa sem as bibliotecas da CUDA so falha aqui, na hora de transcrever
            if disp == 'cpu': raise
            print('sem a placa de video, vai pelo processador:', str(e)[:120], file=sys.stderr)
    return dict(text=''.join(s.text for s in segs), segments=[dict(start=float(s.start), end=float(s.end), text=s.text, words=[
        dict(word=w.word, start=float(w.start), end=float(w.end), probability=float(w.probability)) for w in (s.words or [])]) for s in segs])
grava = lambda r, arq: json.dump(r, open(arq, 'w', encoding='utf-8'), ensure_ascii=False)

if len(sys.argv) > 2:
    r = transcreve(sys.argv[1]); grava(r, sys.argv[2]); print(r['text']); sys.exit()

from comum import A_WAV, A_ISO, FALA_JSON, E, le_wav, energia_10ms
r = transcreve(A_WAV); grava(r, FALA_JSON)
en = energia_10ms(le_wav(A_ISO)) if os.path.exists(A_ISO) else None
def voz_real(t, ate=0.8):
    if en is None: return None
    for k in range(int(t * 100), min(len(en), int((t + ate) * 100))):
        if en[k] > -50: return k / 100
    return None
with open(f'{E}/verify/fala_frases.txt', 'w', encoding='utf-8') as f:
    f.write('# frase | tempo do Whisper | voz comeca de verdade em (energia da voz limpa)\n')
    for s in r['segments']:
        ws = s.get('words', [])
        if not ws: continue
        vr = voz_real(ws[0]['start'])
        f.write(f"[{ws[0]['start']:6.2f}-{ws[-1]['end']:6.2f}]  voz real {vr if vr is not None else '?'}  {s['text'].strip()}\n")
print(r['text']); print('ok:', FALA_JSON, '+ verify/fala_frases.txt')
