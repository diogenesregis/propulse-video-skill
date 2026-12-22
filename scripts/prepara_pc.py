# -*- coding: utf-8 -*-
"""Prepara o computador pra skill da Propulse (uma vez, e de novo quando a skill atualizar). Confere tudo e baixa so o que falta:
  bibliotecas do Python; no Windows, tambem as ferramentas gratis que substituem as da Apple (em ~/.propulse-video):
  deep-filter 0.5.6 (voz limpa, MIT/Apache, GitHub Rikorose/DeepFilterNet), YuNet (rosto, MIT, OpenCV Zoo) e
  Pose Landmarker (corpo, Apache 2.0, Google MediaPipe). Cada arquivo e conferido pela assinatura (sha256).
uso: python <skill>/scripts/prepara_pc.py"""
import os, sys, shutil, hashlib, importlib.util, platform, subprocess, tempfile, urllib.request
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import sem_mac as S
MAC = sys.platform == 'darwin' and not os.environ.get('PROPULSE_SEM_MAC')
DF = 'https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-'
EXES = {('Windows', 'AMD64'): ('x86_64-pc-windows-msvc.exe', '75e11fa16445f560cb6b021521ddb89e89270d13b83089705d98776f58fd7915'),
        ('Darwin', 'arm64'): ('aarch64-apple-darwin', '4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081'),
        ('Linux', 'x86_64'): ('x86_64-unknown-linux-musl', None)}
falta = []
def ok(c, s, resolve=''):
    print(('ok    ' if c else 'FALTA ') + s + ('' if c else f'  ->  {resolve}'), flush=True)
    if not c: falta.append(s)
    return c

print(f'{platform.system()} {platform.machine()}, Python {platform.python_version()} ({sys.executable})')
ok(sys.version_info >= (3, 10), 'Python 3.10 ou mais novo', 'winget install Python.Python.3.12   (feche e abra o terminal)')
libs = {'numpy': 'numpy', 'PIL': 'pillow'}
if not MAC: libs.update({'cv2': 'opencv-contrib-python', 'mediapipe': 'mediapipe', 'faster_whisper': 'faster-whisper', 'keyring': 'keyring'})
pip = [p for m, p in libs.items() if importlib.util.find_spec(m) is None]
if pip: print('instalando:', ', '.join(pip), flush=True); subprocess.run([sys.executable, '-m', 'pip', 'install', '-q', *pip])
importlib.invalidate_caches()
for m, p in libs.items(): ok(importlib.util.find_spec(m) is not None, f'biblioteca {p}', f'{sys.executable} -m pip install {p}')

if ok(bool(shutil.which('ffmpeg') and shutil.which('ffprobe')), 'ffmpeg e ffprobe', 'winget install Gyan.FFmpeg   (feche e abra o terminal)' if os.name == 'nt' else 'brew install ffmpeg'):
    fs = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout.split()
    sem = [f for f in ('huesaturation', 'colorbalance', 'curves', 'minterpolate', 'alimiter', 'deesser', 'acompressor', 'ebur128') if f not in fs]
    ok(not sem, 'filtros do ffmpeg', f'este ffmpeg nao tem {sem}: instale o completo (winget install Gyan.FFmpeg)')

def baixa(nome, url, sha):
    d = os.path.join(S.FERR, nome)
    confere = lambda p: sha is None or hashlib.sha256(open(p, 'rb').read()).hexdigest() == sha
    if not (os.path.exists(d) and confere(d)):
        os.makedirs(S.FERR, exist_ok=True); print('baixando', url.split('/')[-1], '...', flush=True)
        try: urllib.request.urlretrieve(url, d + '.parte')
        except Exception as e: return ok(False, nome, f'nao baixou ({e}). Rode de novo')
        if not confere(d + '.parte'): os.remove(d + '.parte'); return ok(False, nome, 'o arquivo baixado nao confere com a assinatura. Rode de novo')
        os.replace(d + '.parte', d)
        if os.name != 'nt': os.chmod(d, 0o755)
    return ok(True, f'{nome} ({os.path.getsize(d) / 1e6:.1f} MB)')
if MAC: ok(bool(shutil.which('swiftc')), 'Swift (voz, rosto e corpo pelas ferramentas da Apple)', 'xcode-select --install')
else:
    exe = EXES.get((platform.system(), platform.machine()))
    if ok(bool(exe), 'deep-filter pra este sistema', 'so ha versao pronta pra Windows 64 bits, Mac com chip Apple e Linux 64 bits'): baixa(S.EXE, DF + exe[0], exe[1])
    baixa(S.YUNET, 'https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/' + S.YUNET, '8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4')
    baixa(S.POSE, 'https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_full/float16/latest/' + S.POSE, '4eaa5eb7a98365221087693fcc286334cf0858e2eb6e15b506aa4a7ecdcec4ad')
    if not falta:                                   # testa as tres de verdade, com um som e uma imagem inventados
        import wave, numpy as np
        from PIL import Image
        d = tempfile.mkdtemp(prefix='propulse ação '); x = (np.random.default_rng(1).normal(0, 0.05, 96000) * 32767).astype(np.int16)
        with wave.open(f'{d}/a.wav', 'w') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(48000); w.writeframes(x.tobytes())
        Image.new('RGB', (540, 960), (90, 90, 90)).save(f'{d}/q.jpg')
        for nome, args in (('isola_voz', [f'{d}/a.wav', f'{d}/b.wav']), ('rosto', [d]), ('corpo_pasta', [d])):
            r = subprocess.run([sys.executable, f'{AQUI}/sem_mac.py', nome, *args], capture_output=True, text=True, encoding='utf-8', errors='replace')
            bom = r.returncode == 0 and (os.path.exists(f'{d}/b.wav') if nome == 'isola_voz' else r.stdout.strip() == 'q.jpg -')
            ok(bom, f'teste: {nome}', (r.stderr or r.stdout).strip()[-400:])
        shutil.rmtree(d, ignore_errors=True)
print('\nTUDO PRONTO. O Whisper baixa sozinho na 1a transcricao (~1,6 GB).' if not falta else '\nAINDA FALTA: ' + '; '.join(falta))
sys.exit(bool(falta))
