# -*- coding: utf-8 -*-
"""Funcoes comuns da skill propulse-video (motor). Nao muda de um video pro outro."""
import os, sys, json, wave, subprocess, numpy as np

SRC = os.path.dirname(os.path.abspath(__file__))          # edit/src
E = os.path.dirname(SRC)                                   # edit/
PROJ = os.path.dirname(E)                                  # pasta do projeto (tem POSTAR/)
sys.path.insert(0, SRC)
import roteiro as P                                        # TODAS as decisoes do video
# No Mac, as ferramentas da Apple (Swift). No Windows, as gratis do sem_mac.py. PROPULSE_SEM_MAC=1 testa no Mac o caminho do Windows.
MAC = sys.platform == 'darwin' and not os.environ.get('PROPULSE_SEM_MAC')
TXT = dict(text=True, encoding='utf-8', errors='replace')  # Windows: sem isso, acento em caminho ou em texto quebra a leitura
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, 'reconfigure'): _s.reconfigure(encoding='utf-8')

R = P.RENDER                                               # disco interno: intermediarios e render
BR = P.BRUTOS
BIN = f'{R}/bin'
os.makedirs(R, exist_ok=True); os.makedirs(BIN, exist_ok=True); os.makedirs(f'{E}/verify', exist_ok=True)
_wh = os.path.expanduser('~/Developer/whisper-venv/bin/python')
WH = os.environ.get('WHISPER_PY') or (_wh if os.path.exists(_wh) else sys.executable)   # Python com mlx_whisper (Mac) ou faster-whisper

W, H, FPS, SR = 1080, 1920, 30000 / 1001, 48000
MINT, HIGH, LOW, MID, BRANCO = (173, 222, 207), (87, 87, 86), (240, 242, 244), (208, 208, 208), (255, 255, 255)
FONTE = f'{E}/fontes/InterTight-VariableFont_wght.ttf'
LOGO = f'{E}/marca/PRO_assinatura_visual_rgb_assinatura_visual_principal_branca.png'
CAP = f'{E}/capcut'
# cor aprovada (21/12/2026): tira o amarelo/verde das lampadas, grama menos saturada, segura as altas luzes, pele natural
GRADE = ("colorbalance=rs=-0.05:gs=-0.04:bs=0.11:rm=-0.02:gm=-0.04:bm=0.08:rh=-0.01:gh=-0.01:bh=0.03,"
         "huesaturation=colors=g+y:saturation=-0.5:strength=1,"
         "curves=all='0/0.015 0.25/0.21 0.55/0.55 0.85/0.83 1/0.94',eq=saturation=0.9")
COR = getattr(P, 'COR', None) or GRADE

A_INT, A_WAV, A_ISO, ROSTOS = f'{R}/A_int.mp4', f'{R}/A_audio.wav', f'{R}/A_iso.wav', f'{R}/rostos.txt'
FALA_JSON = f'{E}/verify/fala.json'

def sh(cmd, ok=False):
    r = subprocess.run(cmd, capture_output=True, **TXT)
    if r.returncode and not ok: print(r.stderr[-2000:]); raise SystemExit(1)
    return r

def abre_onedrive():
    if sys.platform == 'darwin': subprocess.run(['open', '-a', 'OneDrive']); return
    for p in (os.environ.get('LOCALAPPDATA', '') + '/Microsoft/OneDrive/OneDrive.exe', 'C:/Program Files/Microsoft OneDrive/OneDrive.exe'):
        if os.path.exists(p): subprocess.Popen([p, '/background']); return

def hidrata(arq):
    """arquivo so na nuvem do OneDrive: a 1a leitura pode dar 'Operation timed out' (P2). Le o comeco e tenta de novo"""
    import time
    for k in range(4):
        try:
            with open(arq, 'rb') as f: f.read(1 << 20)
            return
        except OSError as e:
            print(f'   {os.path.basename(arq)}: {e.strerror}. Tentando de novo ...', flush=True)
            abre_onedrive(); time.sleep(15)                                 # o app fecha sozinho as vezes
    raise SystemExit(f'o OneDrive nao entregou {arq}: abra o app do OneDrive e rode de novo')

def fonte(px, peso):
    from PIL import ImageFont
    f = ImageFont.truetype(FONTE, px)
    try: f.set_variation_by_axes([peso])
    except Exception: pass
    return f

cl = lambda x: max(0.0, min(1.0, x))
eo = lambda x: 1 - (1 - cl(x)) ** 3
ei = lambda x: cl(x) ** 3

def le_wav(arq, ch=1):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32).copy()
    return x.reshape(-1, ch) if ch > 1 else x

def grava_wav(arq, x):
    ch = 2 if x.ndim == 2 else 1
    with wave.open(arq, 'w') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x.reshape(-1), -1, 1) * 32767).astype(np.int16).tobytes())

def lufs(x):
    """loudness integrado (EBU R128). Estereo medido como estereo (media dos canais erra ~3 dB)."""
    p = f'{R}/_lufs.wav'; grava_wav(p, x)
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', p, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, **TXT).stderr
    return float(r.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])

def lufs_arq(arq):
    r = subprocess.run(['ffmpeg', '-hide_banner', '-i', arq, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, **TXT).stderr
    i = float(r.split('Integrated loudness:')[1].split('I:')[1].split('LUFS')[0])
    pk = float(r.split('True peak:')[1].split('Peak:')[1].split('dBFS')[0]) if 'True peak:' in r else None
    return i, pk

def energia_10ms(x):
    n = len(x) // 480
    return 20 * np.log10(np.sqrt((x[:n * 480].reshape(n, 480) ** 2).mean(1)) + 1e-9)

def compila(nome):
    """compila uma ferramenta Swift do src/ em RENDER/bin (uma vez so)"""
    b = f'{BIN}/{nome}'
    if not os.path.exists(b) or os.path.getmtime(b) < os.path.getmtime(f'{SRC}/{nome}.swift'):
        sh(['swiftc', '-O', '-o', b, f'{SRC}/{nome}.swift'])
    return b

def ferr(nome, *args):
    """o comando de uma ferramenta de voz, rosto, corpo ou nuvem. Mac: o programa em Swift (compila na 1a vez). Windows: sem_mac.py"""
    return ([compila(nome)] if MAC else [sys.executable, f'{SRC}/sem_mac.py', nome]) + list(args)
