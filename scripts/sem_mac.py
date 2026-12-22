# -*- coding: utf-8 -*-
"""As ferramentas gratis que fazem no Windows (e no Linux) o papel das da Apple. O motor chama sozinho (comum.ferr). A saida tem o
mesmo formato dos programas em Swift do Mac, entao o resto do motor nao muda. Instalar uma vez: python scripts/prepara_pc.py
  isola_voz entrada.wav saida.wav   voz limpa: DeepFilterNet 3 (deep-filter, licenca MIT/Apache)
  rosto pasta                       maior rosto de cada .jpg: YuNet, do OpenCV (MIT)
  corpo imagem                      articulacoes do corpo principal: MediaPipe Pose Landmarker (Apache 2.0)
  corpo_pasta pasta                 articulacoes de TODOS os corpos de cada .jpg
  evict arquivo [arquivo ...]       devolve arquivos do OneDrive pra nuvem (attrib +U -P), sem apagar
Os modelos sao lidos em bytes, nunca pelo caminho: OpenCV e MediaPipe nao abrem pasta com acento no Windows (C:\\Users\\Radames...)."""
import os, sys, shutil, subprocess, tempfile
FERR = os.environ.get('PROPULSE_FERRAMENTAS') or os.path.join(os.path.expanduser('~'), '.propulse-video')
EXE = 'deep-filter.exe' if os.name == 'nt' else 'deep-filter'
YUNET, POSE = 'face_detection_yunet_2023mar.onnx', 'pose_landmarker_full.task'

def ferramenta(nome):
    p = os.path.join(FERR, nome)
    if not os.path.exists(p): raise SystemExit(f'falta {p}. Rode uma vez: python <skill>/scripts/prepara_pc.py')
    return p
def imagem(arq):
    import numpy as np
    from PIL import Image
    return np.ascontiguousarray(np.asarray(Image.open(arq).convert('RGB')))
jpgs = lambda pasta: sorted(f for f in os.listdir(pasta) if f.endswith('.jpg'))

def isola_voz(entrada, saida, *_mistura):
    d = tempfile.mkdtemp(dir=os.path.dirname(os.path.abspath(saida)))
    r = subprocess.run([ferramenta(EXE), '-o', d, entrada], capture_output=True, text=True, encoding='utf-8', errors='replace')
    feito = os.path.join(d, os.path.basename(entrada))
    if r.returncode or not os.path.exists(feito): raise SystemExit('deep-filter falhou: ' + (r.stderr or r.stdout)[-800:])
    os.replace(feito, saida); shutil.rmtree(d, ignore_errors=True)

def rosto(pasta):
    import numpy as np, cv2
    det = ant = None
    for a in jpgs(pasta):
        im = imagem(f'{pasta}/{a}')[:, :, ::-1].copy(); h, w = im.shape[:2]
        if det is None:
            det = cv2.FaceDetectorYN.create('onnx', np.frombuffer(open(ferramenta(YUNET), 'rb').read(), np.uint8), np.array([], np.uint8), (w, h), 0.6, 0.3, 50)
        det.setInputSize((w, h)); _n, fs = det.detect(im)
        if fs is None or not len(fs): print(a, '-'); continue
        def nota(f):                          # duas pessoas com o rosto quase do mesmo tamanho (a entrevista do P4): vale a mais
            c = (f[0] + f[2] / 2) / w         # central e, no empate, a de antes. Senao o zoom pula de uma pra outra
            return f[2] * f[3] * (1 - 0.6 * abs(c - 0.5)) * (1.2 if ant is not None and abs(c - ant) < 0.12 else 1)
        x, y, fw, fh = max(fs, key=nota)[:4]
        ant = (x + fw / 2) / w
        cx, cy, lw, lh = x + fw / 2, y + fh * 0.566, fw * 1.17, fh * 0.87       # na escala da caixa do Vision (265 quadros do P2)
        print(a, (cx - lw / 2) / w, (cy - lh / 2) / h, lw / w, lh / h)

# nome da articulacao no Vision do Mac -> ponto do MediaPipe (dois pontos = o meio deles)
JUNTAS = {'head_joint': (0,), 'left_eye_joint': (2,), 'right_eye_joint': (5,), 'left_ear_joint': (7,), 'right_ear_joint': (8,),
          'neck_1_joint': (11, 12), 'root': (23, 24), 'left_shoulder_1_joint': (11,), 'right_shoulder_1_joint': (12,),
          'left_forearm_joint': (13,), 'right_forearm_joint': (14,), 'left_hand_joint': (15,), 'right_hand_joint': (16,),
          'left_upLeg_joint': (23,), 'right_upLeg_joint': (24,), 'left_leg_joint': (25,), 'right_leg_joint': (26,),
          'left_foot_joint': (27,), 'right_foot_joint': (28,)}
_pose = {}
def corpos(arq, n=5):
    """[{articulacao: (x, y, confianca)}] em pixels, o corpo maior primeiro"""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    if n not in _pose:
        _pose[n] = vision.PoseLandmarker.create_from_options(vision.PoseLandmarkerOptions(
            base_options=BaseOptions(model_asset_buffer=open(ferramenta(POSE), 'rb').read()), running_mode=vision.RunningMode.IMAGE,
            num_poses=n, min_pose_detection_confidence=0.3, min_pose_presence_confidence=0.3))
    im = imagem(arq); h, w = im.shape[:2]; out = []
    for ls in _pose[n].detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=im)).pose_landmarks:
        c = {}
        for nome, ids in JUNTAS.items():
            conf = min(ls[i].visibility or 0 for i in ids); x, y = [sum(getattr(ls[i], e) for i in ids) / len(ids) for e in 'xy']
            if conf > 0.1 and -0.02 < x < 1.02 and -0.02 < y < 1.02: c[nome] = (int(x * w), int(y * h), conf)
        if sum(p[2] > 0.2 for p in c.values()) >= 4: out.append(c)
    tam = lambda c: (max(p[0] for p in c.values()) - min(p[0] for p in c.values())) * (max(p[1] for p in c.values()) - min(p[1] for p in c.values()))
    return sorted(out, key=tam, reverse=True)
def corpo(arq):
    cs = corpos(arq)
    if not cs: print('nenhum corpo'); sys.exit(2)
    for nome, (x, y, conf) in sorted(cs[0].items()): print(nome, x, y, f'{conf:.2f}')
def corpo_pasta(pasta):
    for a in jpgs(pasta):
        cs = corpos(f'{pasta}/{a}')
        if not cs: print(a, '-')
        for n, c in enumerate(cs):
            for nome, (x, y, conf) in c.items(): print(a, n, nome, x, y, f'{conf:.2f}')

def evict(*arqs):
    for a in arqs:
        if os.name == 'nt': subprocess.run(['attrib', '+U', '-P', os.path.normpath(a)], capture_output=True)
        print('ok', a)

if __name__ == '__main__':
    if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
    {'isola_voz': isola_voz, 'rosto': rosto, 'corpo': corpo, 'corpo_pasta': corpo_pasta, 'evict': evict}[sys.argv[1]](*sys.argv[2:])
