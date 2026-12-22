# -*- coding: utf-8 -*-
"""MOTOR dos Reels da Propulse (padrao aprovado em 21/12/2026: "FICOU EXCELENTE"). As decisoes ficam em src/roteiro.py.
O que ele faz, nessa ordem:
  1. trechos da fala (SEGS) -> pecas: pausas internas >= 0,30 s viram ~0,14 s, medidas na ENERGIA da voz limpa (nunca no Whisper);
     o fim de cada trecho vai ate a voz acabar de verdade (o Whisper adianta e comia "posterior."/"anterior.")
  2. fala a VEL (1,15x): imagem por INDICE de quadro e som por AMOSTRA -> sincronia exata (medida pelo mede_sync.py)
  3. zoom de corte: alterna aberto / medio a cada peca, com o rosto (Vision) a 28% da altura; empurrao lento dentro da peca
  4. coberturas SEM ROSTO sob a fala (voz por cima de rosto calado = "dessincronia", reprovado)
  5. INDICADORES: quadro parado sem rosto, pontos verde-menta nas articulacoes, cada um entrando na palavra dita;
     ou EM MOVIMENTO (P4, aprovado 21/12/2026): os pontos seguem o corpo na tomada do exercicio em camera lenta com quadros
     novos (Vision em cada quadro, o mesmo corpo por continuidade, recorte que anda junto e fica abaixo do queixo)
  6. transicoes do CapCut: zoom com desfoque + whoosh do pacote do Diogenes; titulos de secao; cartela cinza com o logo
  7. legenda dinamica (1-3 palavras, palavra-chave em menta) com o TEXTO da transcricao original e o TEMPO da voz final
  8. audio: voz limpa -16 LUFS, trilha 16 LU abaixo com a virada na secao VIRADA_NA, abafada nos indicadores, master -14 LUFS
Opcoes do roteiro (P4): PAUSA_FICA (pausa que fica inteira: o silencio antes da piada), DIVIDE (troca o zoom sem tirar nada),
ZOOM_EM (fixa o zoom de uma peca: o 1o plano aberto, a piada fechando), INSERE (fala baixa que o Whisper do bruto perdeu).
Opcoes do roteiro (P2): FALA com varios takes (tomadas.py), ABAFA (suspense: trilha abafada, respiro e volta cheia com impacto),
TITULOS_EXTRA (titulo sem transicao), VIRADA_EM (a virada da trilha num tempo qualquer, em vez da entrada de uma secao).
uso: $PY src/monta.py render/v1.mp4"""
import os, sys, json, math, subprocess, unicodedata, difflib, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from comum import *

VEL = getattr(P, 'VEL', 1.15)
Z_MED = getattr(P, 'ZOOM_MEDIO', 1.30)
CART = P.CARTELA
CHAVE = {w.lower() for w in P.CHAVE}
CORRIGE = getattr(P, 'CORRIGE', {})

# ---------------------------------------------------------------- 1. pecas
ISO = le_wav(A_ISO)
ENER = energia_10ms(ISO)
LIM = -50                                     # dBFS da voz limpa: acima disso e fala (o fundo do isolador fica perto de -78)
def voz_em(a, b):
    i0, i1 = int(a * 100), int(b * 100)
    v = ENER[i0:i1] > LIM
    k = 0
    while k < len(v):                         # buracos < 80 ms contam como fala (consoantes)
        if not v[k]:
            j = k
            while j < len(v) and not v[j]: j += 1
            if j - k < 8 and k > 0 and j < len(v): v[k:j] = True
            k = j
        else: k += 1
    k = 0
    while k < len(v):                         # estalo ISOLADO (< 90 ms, >= 0,2 s de silencio dos dois lados) nao e fala: virava peca
        if v[k]:                              # de 0,2 s com o zoom trocado (P4). Cauda grudada na fala (fim de palavra) fica.
            j = k
            while j < len(v) and v[j]: j += 1
            p = k - 1
            while p >= 0 and not v[p]: p -= 1
            q = j
            while q < len(v) and not v[q]: q += 1
            if j - k < 9 and k - 1 - p >= 20 and q - j >= 20: v[k:j] = False
            k = j
        else: k += 1
    if len(v) and v[0] and i0 >= 3 and (ENER[i0 - 3:i0] > LIM).all():      # o trecho comeca em cima da CAUDA da palavra de antes
        j = next((n for n in range(len(v)) if not v[n]), len(v)); q = next((n for n in range(j, len(v)) if v[n]), len(v))
        if j < 25 and q - j >= 20: v[:j] = False                           # < 0,25 s e silencio depois: nao e fala deste trecho
    return [a + k / 100 for k in range(len(v))], v
def fim_real(b):
    """se a voz ainda soa em b, estende ate o silencio (sem pegar a proxima fala)"""
    k = int(b * 100)
    while k < len(ENER) - 1 and ENER[k] > LIM and k < int((b + 0.6) * 100): k += 1
    j = k
    while j < len(ENER) - 1 and ENER[j] <= LIM and j < k + 40: j += 1
    return max(b, min(k / 100 + 0.13, (j / 100 - 0.05) if ENER[j] > LIM else k / 100 + 0.13))
FICA = getattr(P, 'PAUSA_FICA', [])        # pausas que ficam INTEIRAS (o silencio antes da piada); a peca divide no fim delas
DIVIDE = getattr(P, 'DIVIDE', [])          # divide a peca nesses tempos do bruto sem tirar nada (o zoom de corte troca ali)
def faz_pecas():
    out = []
    for (a, b) in P.SEGS:
        b = fim_real(b)
        ts, v = voz_em(a, b)
        idx = np.where(v)[0]
        if len(idx) == 0: print('AVISO: trecho sem voz', a, b); continue
        ini, fim = max(a, ts[idx[0]] - 0.09), min(b, ts[idx[-1]] + 0.13)
        cortes = []; k = idx[0]
        while k <= idx[-1]:
            if not v[k]:
                j = k
                while not v[j]: j += 1
                if (j - k) / 100 >= getattr(P, 'PAUSA_MIN', 0.30):
                    if any(ts[k] <= f <= ts[j] for f in FICA): cortes.append((ts[j] - 0.08, ts[j] - 0.08))
                    else: cortes.append((ts[k] + 0.06, ts[j] - 0.08))
                k = j
            else: k += 1
        for x in DIVIDE:
            if ini + 0.2 < x < fim - 0.2 and not any(c0 - 0.05 <= x <= c1 + 0.05 for c0, c1 in cortes): cortes.append((x, x))
        cortes.sort()
        pts = [ini] + [x for c in cortes for x in c] + [fim]
        for x0, x1 in zip(pts[::2], pts[1::2]):
            q0, q1 = int(round(x0 * FPS)), int(round(x1 * FPS))
            if q1 - q0 >= 4: out.append((q0, q1))          # quadros do bruto [q0, q1)
    return out
PECAS = faz_pecas()
P0 = np.cumsum([0] + [q1 - q0 for q0, q1 in PECAS])
QM = int(P0[-1]); NF = int(round(QM / VEL)); NC = int(round(CART['duracao'] * FPS)); NT = NF + NC
T_FALA = NF / FPS
def src_de_saida(k):
    m = min(QM - 1, int(k * VEL)); i = int(np.searchsorted(P0, m, 'right') - 1)
    return i, PECAS[i][0] + (m - P0[i])
def saida(t):
    """tempo do bruto da fala -> tempo de saida (cai na peca mais proxima se o ponto foi cortado)"""
    q = t * FPS
    for i, (q0, q1) in enumerate(PECAS):
        if q0 - 0.5 <= q < q1 + 0.5: return (P0[i] + (q - q0)) / VEL / FPS
    i = min(range(len(PECAS)), key=lambda i: min(abs(PECAS[i][0] - q), abs(PECAS[i][1] - q)))
    q0, q1 = PECAS[i]; q = min(max(q, q0), q1 - 1)
    return (P0[i] + (q - q0)) / VEL / FPS

# ---------------------------------------------------------------- 2. rosto
def carrega_rostos():
    ts, cx, cy = [], [], []
    for ln in open(ROSTOS, encoding='utf-8'):
        p = ln.split()
        if len(p) < 5: continue
        k = int(p[0][2:7]) - 1; x, y, w, h = map(float, p[1:5])
        if w < 0.06: continue                     # rosto pequeno = gente no fundo
        ts.append(k / 6); cx.append(x + w / 2); cy.append(y + h / 2)
    return np.array(ts), np.array(cx), np.array(cy)
RT, RX, RY = carrega_rostos()
def rosto_medio(q0, q1):
    m = (RT >= q0 / FPS) & (RT < q1 / FPS)
    if m.sum() == 0: m = np.abs(RT - (q0 + q1) / 2 / FPS) < 1.0
    if m.sum() == 0: return 0.5, 0.25
    return float(np.median(RX[m])), float(np.median(RY[m]))

# ---------------------------------------------------------------- 3. roteiro visual (tudo em tempo de saida)
SECOES = [(saida(t), tit) for (t, tit) in P.SECOES]
COBS = [(saida(a), saida(b), arq, seg, rec) for (a, b, arq, seg, rec) in P.COBERTURAS]
INDS = []
for ind in P.INDICADORES:
    d = dict(ind); d['t0'], d['t1'] = saida(ind['inicio']), saida(ind['fim']); INDS.append(d)
TITULOS = [(tit, t + 0.30, t + 2.9) for (t, tit) in SECOES if tit]
TITULOS += [(tit, saida(t) + 0.30, saida(t) + 2.9) for (t, tit) in getattr(P, 'TITULOS_EXTRA', [])]   # titulo sem transicao
ROSTO_X = {}
def faz_zooms():
    """alterna aberto/medio a cada peca; ZOOM_EM=[(tempo no bruto, zoom)] fixa o zoom da peca que contem o tempo
    (a piada FECHA o quadro) e as pecas de antes alternam a partir dela"""
    outro = lambda z: 1.0 if z > 1.001 else Z_MED
    zs = [None] * len(PECAS)
    for (tt, zz, *xx) in getattr(P, 'ZOOM_EM', []):          # 3o item opcional: onde esta o rosto (0 a 1 da largura), se o zoom foi pra pessoa errada
        for i, (q0, q1) in enumerate(PECAS):
            if q0 <= tt * FPS < q1:
                zs[i] = zz
                if xx: ROSTO_X[i] = xx[0]
    fixos = [i for i, z in enumerate(zs) if z is not None]
    for i in reversed(fixos):
        j = i - 1
        while j >= 0 and zs[j] is None: zs[j] = outro(zs[j + 1]); j -= 1
    for i in range(len(zs)):
        if zs[i] is None: zs[i] = Z_MED if i == 0 else outro(zs[i - 1])
    return zs
ZOOMS = faz_zooms()
CORTES = [P0[i] / VEL / FPS for i in range(1, len(PECAS))]
# transicoes zoom+desfoque: (tempo, quadros antes, quadros depois, som do pacote CapCut, pico do som no arquivo, pico alvo dB)
TRANS = [(t, 6, 10, 'quick_whoosh.wav', 0.58, -15) for (t, _x) in SECOES if t > 0.5]
for d in INDS: TRANS += [(d['t0'], 5, 9, 'tr_13.wav', 0.51, -17), (d['t1'], 5, 9, 'woosh_5.wav', 0.30, -19)]
TRANS += [(T_FALA, 6, 10, 'quick_whoosh.wav', 0.58, -14)]
PRINCIPAIS = list(TRANS)                                  # a trilha respira nessas
for (a, b, *_r) in COBS: TRANS += [(a, 3, 5, 'tr_09.wav', 0.12, -22), (b, 3, 5, None, 0, 0)]
def em_cob(t):
    for c in COBS:
        if c[0] <= t < c[1]: return c
def em_ind(t):
    for d in INDS:
        if d['t0'] <= t < d['t1']: return d

# ---------------------------------------------------------------- 4. leitores
class LeitorA:
    """take da fala (A_int, 1440x2560 graduado) por INDICE de quadro, no enquadramento da peca"""
    def __init__(self): self.p = None; self.chave = None; self.prox = None
    def quadro(self, i, q, z):
        q0, q1 = PECAS[i]
        if self.chave != (i, z) or self.prox is None or q < self.prox:
            if self.p: self.p.kill()
            fx, fy = rosto_medio(q0, q1); fx = ROSTO_X.get(i, fx); cw, ch = 1440 / z, 2560 / z
            left = 0 if z <= 1.001 else min(max(fx * 1440 - cw / 2, 0), 1440 - cw)
            top = 0 if z <= 1.001 else min(max(fy * 2560 - 0.28 * ch, 0), 2560 - ch)
            vf = (f"select=between(n\\,{q}\\,{q1 - 1}),setpts=N/(30000/1001)/TB,"
                  f"crop={int(cw) // 2 * 2}:{int(ch) // 2 * 2}:{int(left)}:{int(top)},scale={W}:{H}:flags=lanczos")
            self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', A_INT, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                      stdout=subprocess.PIPE)
            self.chave, self.prox, self.ult = (i, z), q, None
        while self.prox <= q:
            b = self.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: break
            self.ult = Image.frombuffer('RGB', (W, H), b); self.prox += 1
        return self.ult
class LeitorB:
    """cobertura sem rosto, em velocidade normal (sem boca, o -ss serve)"""
    def __init__(self): self.p = None; self.chave = None
    def quadro(self, cob, t):
        a, b, arq, seg, rec = cob
        if self.chave != cob:
            if self.p: self.p.kill()
            vf = f'{rec},scale={W}:{H}:flags=lanczos,{COR}' if rec else f'scale={W}:{H}:flags=lanczos,{COR}'
            self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{seg:.3f}', '-i', f'{BR}/{arq}', '-vf', vf, '-r', '30000/1001',
                                       '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            self.chave, self.n, self.ult = cob, 0, None
        alvo = int((t - a) * FPS)
        while self.n <= alvo:
            bb = self.p.stdout.read(W * H * 3)
            if len(bb) < W * H * 3: break
            self.ult = Image.frombuffer('RGB', (W, H), bb); self.n += 1
        return self.ult

def zoom_crop(im, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-4: return im
    w2, h2 = W / z, H / z
    x0 = min(max(cx * W - w2 / 2, 0), W - w2); y0 = min(max(cy * H - h2 / 2, 0), H - h2)
    return im.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + w2, y0 + h2))
def zoom_blur(im, z, forca):
    """transicao 'zoom' do CapCut: aproxima e borra em raios (media de 6 escalas)"""
    if forca < 0.04: return zoom_crop(im, z)
    acc = None
    for j in range(6):
        c = zoom_crop(im, z * (1 + 0.10 * forca * j / 5))
        acc = c if acc is None else Image.blend(acc, c, 1 / (j + 1))
    return acc

# ---------------------------------------------------------------- 5. indicadores e cartela
FT_ROT = fonte(44, 520)
def scrim(lado):
    """escurece o lado dos rotulos (degrade de 720 px, ate 51% de preto) pra branco e menta lerem"""
    sc = Image.new('L', (W, H), 0); dd = ImageDraw.Draw(sc)
    for x in range(720):
        xx = x if lado == 'esq' else W - 1 - x
        dd.line([(xx, 0), (xx, H)], fill=int(130 * (1 - x / 720) ** 1.6))
    return sc
def base_indicador(d, n):
    png = f'{R}/indicador_{n}.png'
    rec = (d['recorte'] + ',') if d.get('recorte') else ''
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', str(d['segundo']), '-i', f"{BR}/{d['arquivo']}", '-frames:v', '1',
        '-vf', f'{rec}scale={W}:{H}:flags=lanczos,' + (f"{d['ajuste']}," if d.get('ajuste') else '') + COR, png])
    im = Image.open(png).convert('RGB')
    return Image.composite(Image.new('RGB', (W, H), (10, 10, 10)), im, scrim(d.get('lado', 'esq')))

# ---- INDICADOR EM MOVIMENTO (P4, 21/12/2026): os pontos acompanham o exercicio em camera lenta, em vez de congelar a imagem.
#      roteiro: movimento=True, vel (0,6 = camera lenta com quadros novos), alvo (x, y do quadril no 1o quadro, em px do quadro
#      1080x1920 do bruto inteiro), topo (y do recorte, ABAIXO do queixo: sem rosto), pos (onde o corpo fica na largura do recorte),
#      pontos=[(rotulo, articulacao do Vision OU (art_a, art_b, fracao), palavra, 'cima'|'baixo')]
def suaviza(x, sig):
    if sig <= 0: return x
    r = int(3 * sig); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sig) ** 2); k /= k.sum()
    return np.convolve(np.pad(x, r, mode='edge'), k, mode='valid')
def clipe_movimento(d, n):
    """a tomada do indicador, ja com a cor e a camera lenta (minterpolate: quadros novos, sem engasgo), 2160x3840 todo quadro chave"""
    vel = d.get('vel', 1.0); nq = int((d['t1'] - d['t0']) * FPS) + 8
    arq, ch = f'{R}/mov_{n}.mp4', f'{R}/mov_{n}.json'
    chave = dict(arquivo=d['arquivo'], segundo=d['segundo'], vel=vel, nq=nq, cor=COR, ajuste=d.get('ajuste'))
    if os.path.exists(arq) and os.path.exists(ch) and json.load(open(ch, encoding='utf-8')) == chave: return arq
    vf = 'scale=2160:3840:flags=lanczos' + (f",{d['ajuste']}" if d.get('ajuste') else '')
    if vel < 0.999: vf += f',setpts=PTS/{vel},minterpolate=fps=30000/1001:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1'
    print(f'indicador em movimento: {d["arquivo"]} {d["segundo"]} s a {vel}x ...', flush=True)
    sh(['ffmpeg', '-v', 'error', '-y', '-ss', f"{d['segundo']:.3f}", '-t', f'{nq / FPS * vel + 0.4:.3f}', '-i', f"{BR}/{d['arquivo']}",
        '-an', '-vf', f'{vf},{COR}', '-r', '30000/1001', '-frames:v', str(nq), '-c:v', 'libx264', '-preset', 'fast', '-crf', '12',
        '-g', '1', '-pix_fmt', 'yuv420p', arq])
    json.dump(chave, open(ch, 'w', encoding='utf-8')); return arq
def prepara_movimento(d, n):
    """Vision em CADA quadro (corpo_pasta); segue o MESMO corpo por continuidade (gente passa na frente), tira saltos, suaviza;
    o recorte anda junto com o quadril (suave) e fica abaixo do queixo. Saida em d['mov']: recorte e pontos por quadro."""
    arq = clipe_movimento(d, n); nq = int((d['t1'] - d['t0']) * FPS) + 8
    pasta = f'{R}/mov_{n}_fr'; os.makedirs(pasta, exist_ok=True)
    for f in os.listdir(pasta): os.remove(f'{pasta}/{f}')
    sh(['ffmpeg', '-v', 'error', '-y', '-i', arq, '-vf', f'scale={W}:{H}', '-q:v', '3', f'{pasta}/f_%05d.jpg'])
    quadros = {}
    for ln in sh(ferr('corpo_pasta', pasta)).stdout.splitlines():
        p = ln.split()
        if len(p) != 6: continue
        quadros.setdefault(int(p[0][2:7]) - 1, {}).setdefault(int(p[1]), {})[p[2]] = (float(p[3]), float(p[4]), float(p[5]))
    def centro(c):
        ps = [c[k] for k in ('root', 'left_upLeg_joint', 'right_upLeg_joint') if k in c and c[k][2] > 0.2]
        return (float(np.mean([p[0] for p in ps])), float(np.mean([p[1] for p in ps]))) if ps else None
    ant, esc = d.get('alvo'), []
    for i in range(nq):
        best, bd = None, 1e9
        for c in quadros.get(i, {}).values():
            ce = centro(c)
            if ce is None: continue
            dist = math.hypot(ce[0] - ant[0], ce[1] - ant[1]) if ant else -len(c)
            if dist < bd: best, bd = c, dist
        if best is not None and (ant is None or bd < 260): esc.append(best); ant = centro(best)
        else: esc.append({})
    def serie(chave, sig=2.5):
        if isinstance(chave, tuple) and chave[1] == 'abaixo':          # (articulacao, 'abaixo', px): ponto preso abaixo dela
            x_, y_ = serie(chave[0], sig); return x_, y_ + chave[2]       # (o joelho de frente troca de lado no Vision: P4)
        xs, ys = np.full(nq, np.nan), np.full(nq, np.nan)
        for i, c in enumerate(esc):
            if isinstance(chave, tuple):
                a_, b_, fr = chave
                if a_ in c and b_ in c and min(c[a_][2], c[b_][2]) > 0.25:
                    xs[i] = c[a_][0] + (c[b_][0] - c[a_][0]) * fr; ys[i] = c[a_][1] + (c[b_][1] - c[a_][1]) * fr
            elif chave == 'centro':
                ce = centro(c)
                if ce: xs[i], ys[i] = ce
            elif chave in c and c[chave][2] > 0.25: xs[i], ys[i] = c[chave][0], c[chave][1]
        for _ in range(2):                                            # salto: > 70 px da mediana dos vizinhos
            mx = np.array([np.nanmedian(xs[max(0, i - 5):i + 6]) if np.isfinite(xs[max(0, i - 5):i + 6]).any() else np.nan for i in range(nq)])
            my = np.array([np.nanmedian(ys[max(0, i - 5):i + 6]) if np.isfinite(ys[max(0, i - 5):i + 6]).any() else np.nan for i in range(nq)])
            ruim = np.hypot(xs - mx, ys - my) > 70; xs[ruim] = np.nan; ys[ruim] = np.nan
        ok = np.isfinite(xs) & np.isfinite(ys)
        print(f'   {str(chave):45s} achado em {ok.sum()} de {nq} quadros')
        if ok.sum() < nq * 0.5: raise SystemExit(f'indicador em movimento: "{chave}" achado em poucos quadros; mude o trecho (segundo)')
        ii = np.arange(nq)
        return suaviza(np.interp(ii, ii[ok], xs[ok]), sig), suaviza(np.interp(ii, ii[ok], ys[ok]), sig)
    cx, _cy = serie('centro', 12)
    topo = d['topo']; chh = H - topo; cw = chh * 9 / 16
    x0 = np.clip(cx - d.get('pos', 0.38) * cw, 0, W - cw)
    hx, hy = serie('neck_1_joint', 4)
    if (hy > topo - 50).any(): print(f'AVISO: o pescoco chega a y {hy.max():.0f} e o recorte comeca em {topo}: o queixo pode entrar. Desca o topo.')
    d['mov'] = dict(arq=arq, x0=x0, topo=topo, cw=cw, ch=chh, pts={})
    for (nome, chave, _pal, _pos) in d['pontos']:
        xs, ys = serie(chave)
        d['mov']['pts'][nome] = ((xs - x0) * W / cw, (ys - topo) * H / chh)
    d['scrim'] = scrim(d.get('lado', 'esq'))
class LeitorM:
    """clipe do indicador em movimento (2160x3840), quadro a quadro; o recorte de cada quadro e feito aqui"""
    def __init__(self): self.p = None; self.chave = None
    def quadro(self, d, i):
        if self.chave is not d or i < self.n - 1:
            if self.p: self.p.kill()
            self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', d['mov']['arq'], '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
            self.chave, self.n, self.ult = d, 0, None
        while self.n <= i:
            b = self.p.stdout.read(2160 * 3840 * 3)
            if len(b) < 2160 * 3840 * 3: break
            self.ult = Image.frombuffer('RGB', (2160, 3840), b); self.n += 1
        return self.ult
LM = LeitorM()
def desenha_movimento(d, t):
    m = d['mov']; i = min(int(round((t - d['t0']) * FPS)), len(m['x0']) - 1)
    x0, cw, chh, topo = m['x0'][i], m['cw'], m['ch'], m['topo']
    img = LM.quadro(d, i).resize((W, H), Image.LANCZOS, box=(x0 * 2, topo * 2, (x0 + cw) * 2, (topo + chh) * 2))
    img = Image.composite(Image.new('RGB', (W, H), (10, 10, 10)), img, d['scrim'])
    return pinta_pontos(d, img, t, lambda nome, _xy: (m['pts'][nome][0][i], m['pts'][nome][1][i]))
def desenha_indicador(d, base, t):
    u = (t - d['t0']) / (d['t1'] - d['t0']); s = 1 + 0.06 * (u * u * (3 - 2 * u)); cx, cy = W / 2, H / 2
    return pinta_pontos(d, zoom_crop(base, s), t, lambda _n, xy: (cx + (xy[0] - cx) * s, cy + (xy[1] - cy) * s))
def pinta_pontos(d, img, t, pos_de):
    img = img.convert('RGBA')
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    esq = d.get('lado', 'esq') == 'esq'; xe = 110 if esq else W - 180
    for (nome, xy, _pal, pos) in d['pontos']:
        ts = d['tempos'][nome] - 0.06
        if t < ts: continue
        x, y = pos_de(nome, xy)
        a = eo((t - ts) / 0.22); b = eo((t - ts - 0.08) / 0.35); c = eo((t - ts - 0.22) / 0.25)
        tp = d['tempos'].get('_pulso')
        pul = ((t - tp) % 0.9) / 0.9 if (tp is not None and nome in d.get('pulsam', [n for n, *_ in d['pontos']]) and 0 <= t - tp < 1.8) else 0
        r = 18 * a + 26 * pul
        dr.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 255, int(160 * a * (1 - pul))), width=2)
        rr = 9 * a; dr.ellipse([x - rr, y - rr, x + rr, y + rr], fill=MINT + (255,))
        x_in = x - 22 if esq else x + 22
        xl = x_in + (xe - x_in) * b
        if b > 0: dr.line([(x_in, y), (xl, y)], fill=(255, 255, 255, 215), width=2)
        if c > 0:
            bb = dr.textbbox((0, 0), nome, font=FT_ROT)
            ty = y - 14 - bb[3] if pos == 'cima' else y + 12 - bb[1]
            tx = xe if esq else xe - (bb[2] - bb[0])
            dr.text((tx, ty + (1 - c) * 8), nome, font=FT_ROT, fill=(255, 255, 255, int(255 * c)))
    img.alpha_composite(lay); return img.convert('RGB')
_logo = Image.open(LOGO); _logo = _logo.crop(_logo.getbbox()); LW = 640
_logo = _logo.resize((LW, round(_logo.height * LW / _logo.width)), Image.LANCZOS)
F_C1, F_C2 = fonte(44, 300), fonte(36, 300)
def desenha_cartela(t):
    img = Image.new('RGBA', (W, H), HIGH + (255,)); lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(lay)
    a = eo((t - 0.10) / 0.45); s = 0.94 + 0.06 * a
    lg = _logo.resize((int(LW * s), int(_logo.height * s)), Image.LANCZOS)
    lg.putalpha(lg.getchannel('A').point(lambda v: int(v * a)))
    img.alpha_composite(lg, ((W - lg.width) // 2, 770 - lg.height // 2))
    lx = int(48 * eo((t - 0.45) / 0.45))
    if lx: dr.line([(W // 2 - lx, 905), (W // 2 + lx, 905)], fill=MINT + (255,), width=3)
    c = eo((t - 0.65) / 0.45); linhas = CART['linhas']
    for k, txt in enumerate(linhas[:2]):
        f, y, cor = (F_C1, 950, BRANCO) if k == 0 else (F_C2, 1012, MINT)
        bb = dr.textbbox((0, 0), txt, font=f); dr.text(((W - bb[2]) // 2, y + (1 - c) * 6), txt, font=f, fill=cor + (int(255 * c),))
    img.alpha_composite(lay); return img.convert('RGB')

# ---------------------------------------------------------------- 6. voz final, legenda, titulos
VOZ = f'{R}/voz.wav'; VOZ_JSON = f'{R}/voz.json'
def voz_final():
    ped = []
    for q0, q1 in PECAS:
        x = ISO[int(round(q0 / FPS * SR)):int(round(q1 / FPS * SR))].copy(); f = int(0.006 * SR)
        x[:f] *= np.linspace(0, 1, f); x[-f:] *= np.linspace(1, 0, f); ped.append(x)
    cru = f'{R}/voz_cru.wav'; grava_wav(cru, np.concatenate(ped))
    sh(['ffmpeg', '-v', 'error', '-y', '-i', cru, '-af',
        f'atempo={VEL},highpass=f=85,equalizer=f=220:t=q:w=1:g=-2,equalizer=f=3200:t=q:w=1.2:g=2,'
        'highshelf=f=9000:g=1.5,acompressor=threshold=-22dB:ratio=2.5:attack=8:release=150:makeup=2,deesser=i=0.25', VOZ])
    if not os.path.exists(VOZ_JSON) or os.path.getmtime(VOZ_JSON) < os.path.getmtime(VOZ):
        sh([WH, f'{SRC}/transcreve.py', VOZ, VOZ_JSON])
VOZ_E = None
def encaixa(t, ate=0.8):
    """empurra um inicio pro primeiro trecho com voz (o Whisper adianta)"""
    for k in range(int(t * 100), min(len(VOZ_E), int((t + ate) * 100))):
        if VOZ_E[k] > -45: return max(t, k / 100 - 0.03)
    return t
def palavras_voz():
    r = json.load(open(VOZ_JSON, encoding='utf-8'))
    return [[w['start'], w['end'], w['word'].strip()] for s in r['segments'] for w in s.get('words', [])]
def _norm(w): return ''.join(c for c in unicodedata.normalize('NFD', w.lower()) if c.isalnum() and not unicodedata.combining(c))
def legendas():
    """TEXTO da transcricao original (certo) + TEMPO da voz final (o Whisper da voz acelerada inventou 'puticoreo')"""
    global VOZ_E
    VOZ_E = energia_10ms(le_wav(VOZ))
    novo = palavras_voz()
    r = json.load(open(FALA_JSON, encoding='utf-8')); orig = []
    for s in r['segments']:
        for w in s.get('words', []):
            if any(s0 - 0.02 <= (w['start'] + w['end']) / 2 <= s1 + 0.05 for s0, s1 in P.SEGS):   # pelo MEIO: o Whisper
                # adianta o comeco da frase, e a 1a palavra ("A partir", "E a novidade") sumia da legenda no P2
                orig.append((w['start'], CORRIGE.get(w['word'].strip(), w['word'].strip())))
    for (ti, pals) in getattr(P, 'INSERE', []):
        orig += [(ti + 0.001 * n, pw) for n, pw in enumerate(pals)]
    orig = [x[1] for x in sorted(orig, key=lambda x: x[0])]
    sm = difflib.SequenceMatcher(a=[_norm(o) for o in orig], b=[_norm(x[2]) for x in novo], autojunk=False)
    tt = [None] * len(orig)
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == 'equal' or (tag == 'replace' and i2 - i1 == j2 - j1):
            for k in range(i2 - i1): tt[i1 + k] = (novo[j1 + k][0], novo[j1 + k][1])
        elif tag == 'replace':
            a0, a1 = novo[j1][0], novo[j2 - 1][1]; L = [len(orig[k]) for k in range(i1, i2)]; acc = a0
            for k, l in zip(range(i1, i2), L):
                dd = (a1 - a0) * l / sum(L); tt[k] = (acc, acc + dd); acc += dd
    for k in range(len(tt)):
        if tt[k] is None:
            p_ = next((tt[j][1] for j in range(k - 1, -1, -1) if tt[j]), 0.0)
            q_ = next((tt[j][0] for j in range(k + 1, len(tt)) if tt[j]), p_ + 0.3)
            tt[k] = (p_, max(p_ + 0.05, q_))
    ws = []
    for (a, b), txt in zip(tt, orig):                 # o Whisper parte "meio-dia" em "meio" + "-dia": junta sem espaco
        if txt.startswith('-') and ws: ws[-1][1] = b; ws[-1][2] += txt
        else: ws.append([a, b, txt])
    blocos, cur = [], []
    for w in ws:
        if cur:
            txt = ' '.join(x[2] for x in cur + [w])
            if len(txt) > 17 or len(cur) >= 3 or cur[-1][2][-1] in '.,?!' or w[0] - cur[-1][1] > 0.25:
                blocos.append(cur); cur = []
        cur.append(w)
    blocos.append(cur)
    LIGA = {'a', 'o', 'as', 'os', 'da', 'do', 'das', 'dos', 'de', 'e', 'com', 'que', 'um', 'uma', 'no', 'na', 'pra', 'por', 'em',
            'essa', 'esse', 'meu', 'seu', 'sua', 'ao', 'aos', 'nos', 'nas', 'para', 'pelo', 'pela'}
    for k in range(len(blocos) - 1):
        b_, n_ = blocos[k], blocos[k + 1]
        while len(b_) >= 2 and b_[-1][2].lower() in LIGA and len(' '.join(x[2] for x in [b_[-1]] + n_)) <= 20:
            n_.insert(0, b_.pop())
    out = [[encaixa(b[0][0]), b[-1][1] + 0.15, [x[2] for x in b]] for b in blocos]
    for k in range(len(out) - 1): out[k][1] = min(max(out[k][1], out[k][0] + 0.30), out[k + 1][0])
    mudou = True
    while mudou:                                  # bloco que fica < 0,38 s na tela junta com o vizinho
        mudou = False
        for k, (a, b, p_) in enumerate(out):
            if b - a >= 0.38: continue
            j = None
            if k + 1 < len(out) and len(' '.join(p_ + out[k + 1][2])) <= 28 and p_[-1][-1] not in '.?!': j = k
            elif k > 0 and len(' '.join(out[k - 1][2] + p_)) <= 28 and out[k - 1][2][-1][-1] not in '.?!': j = k - 1
            if j is not None:
                out[j:j + 2] = [[out[j][0], out[j + 1][1], out[j][2] + out[j + 1][2]]]; mudou = True; break
    for k in range(len(out) - 1):                 # ainda curto ("Boa."): empresta do proximo, que continua legivel
        a, b, p_ = out[k]; falta = 0.40 - (b - a)
        if falta > 0 and out[k + 1][0] - b < 0.05 and out[k + 1][1] - out[k + 1][0] - falta >= 0.6 and falta <= 0.2:
            out[k][1] += falta; out[k + 1][0] += falta
    return out
def tempo_palavra(alvo, depois=0.0):
    alvo = _norm(alvo)
    for a, b, txt in palavras_voz():
        if a >= depois and alvo in _norm(txt): return encaixa(a)
    raise SystemExit(f'nao achei a palavra "{alvo}" na voz final depois de {depois:.2f} s (indicador)')
def tempos_indicadores():
    for d in INDS:
        tm, t = {}, d['t0'] - 0.6
        for (nome, _xy, pal, _pos) in d['pontos']:
            t = tempo_palavra(pal, t); tm[nome] = t
        if d.get('pulso'): tm['_pulso'] = tempo_palavra(d['pulso'], t)
        d['tempos'] = tm
        print('indicadores', {k: round(v, 2) for k, v in tm.items()})
F_LEG = fonte(68, 640)
def img_legenda(palavras):
    limpa = [p.strip('.,;:!') for p in palavras]
    larg = [F_LEG.getlength(p) for p in limpa]; esp = F_LEG.getlength(' ')
    tw = sum(larg) + esp * (len(limpa) - 1); bb = F_LEG.getbbox('Ág')
    h = bb[3] - bb[1] + 60; w = int(tw) + 80
    m = Image.new('L', (w, h), 0); dm = ImageDraw.Draw(m)
    cor = Image.new('RGBA', (w, h), (0, 0, 0, 0)); dc = ImageDraw.Draw(cor)
    x = 40
    for p, lw in zip(limpa, larg):
        dm.text((x, 30 - bb[1]), p, font=F_LEG, fill=255)
        dc.text((x, 30 - bb[1]), p, font=F_LEG, fill=(MINT if p.lower() in CHAVE else BRANCO) + (255,))
        x += lw + esp
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.55)))
    out.alpha_composite(cor)
    if tw > 780: out = out.resize((int(out.width * 780 / tw), int(out.height * 780 / tw)), Image.LANCZOS)   # area segura do Reels
    return out
F_TIT = fonte(92, 300)
def img_titulo(txt):
    bb = F_TIT.getbbox(txt); w, h = bb[2] - bb[0] + 60, bb[3] - bb[1] + 60
    m = Image.new('L', (w, h), 0); ImageDraw.Draw(m).text((30 - bb[0], 30 - bb[1]), txt, font=F_TIT, fill=255)
    out = Image.new('RGBA', (w, h), (0, 0, 0, 0)); out.putalpha(m.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.5)))
    cam = Image.new('RGBA', (w, h), BRANCO + (0,)); cam.putalpha(m); out.alpha_composite(cam); return out

# ---------------------------------------------------------------- 7. audio
def audio(saida_wav):
    v = le_wav(VOZ); N = int(round(NT / FPS * SR))
    v = np.r_[v, np.zeros(max(0, N - len(v)), np.float32)][:N]
    v *= 10 ** ((-16 - lufs(v[:int(T_FALA * SR)])) / 20)
    tv = [t for (t, _x) in SECOES if t > 0.5]
    t_virada = tv[P.VIRADA_NA] if (P.VIRADA is not None and len(tv) > P.VIRADA_NA) else None
    if P.VIRADA is not None and getattr(P, 'VIRADA_EM', None) is not None: t_virada = saida(P.VIRADA_EM)
    off = (P.VIRADA - t_virada) if t_virada is not None else getattr(P, 'MUSICA_INICIO', 0.0)
    mus = le_wav(f'{E}/{P.MUSICA}', ch=2)
    m = mus[max(0, int(round(off * SR))):].copy()[:N]                     # corte por amostra: a virada cai exata
    if off < 0: m = np.r_[np.zeros((int(-off * SR), 2), np.float32), m][:N]
    m = np.r_[m, np.zeros((N - len(m), 2), np.float32)]
    p = f'{R}/_mus.wav'; grava_wav(p, m)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-af', 'lowpass=f=700,lowpass=f=700', '-f', 'f32le', '-ac', '2', '-'], capture_output=True)
    mb = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()[:N]
    t = np.arange(N) / SR
    k = np.zeros(N)
    for d in INDS: k = np.maximum(k, np.clip((t - d['t0'] + 0.05) / 0.35, 0, 1) * np.clip((d['t1'] + 0.10 - t) / 0.25, 0, 1))
    # suspense (P2): ABAFA = [(inicio, fim, respiro)]. A trilha abafa, quase some nos ultimos `respiro` s e volta CHEIA no fim, sem rampa
    sus = [(saida(a0), saida(a1), (r_[0] if r_ else 0.0)) for (a0, a1, *r_) in getattr(P, 'ABAFA', [])]
    for (s0, s1, _d) in sus: k = np.maximum(k, np.clip((t - s0 + 0.05) / 0.35, 0, 1) * (t < s1))
    m = m * (1 - k[:, None]) + mb * k[:, None] * 1.25                      # abafada nos indicadores e no suspense
    for (_s0, s1, d) in sus:
        if d > 0: m = m * (1 - 0.85 * np.clip((t - s1 + d) / d, 0, 1) * (t < s1))[:, None]
    g = 10 ** ((getattr(P, 'TRILHA_LUFS', -32) - lufs(m[:int(T_FALA * SR)])) / 20)
    env = np.full(N, g)
    for (tt, *_r) in PRINCIPAIS: env *= 1 + 0.35 * np.exp(-((t - tt) / 0.35) ** 2)
    for (_s0, s1, _d) in sus: env *= 1 + 0.45 * np.exp(-((t - s1 - 0.25) / 0.45) ** 2)                      # a volta do suspense cresce
    env *= 10 ** (9 * np.clip((t - T_FALA + 0.15) / 0.5, 0, 1) / 20)       # cartela: trilha cheia
    env *= np.clip((NT / FPS - t) / 1.1, 0, 1)
    m = m * env[:, None]
    fx = np.zeros((N, 2), np.float32); cache = {}
    def poe(nome, t_pico, pico_alvo, pico_no_arquivo):
        if nome not in cache: cache[nome] = le_wav(f'{CAP}/{nome}', ch=2)
        x = cache[nome] * (10 ** (pico_alvo / 20) / (np.abs(cache[nome]).max() + 1e-9))
        a = int((t_pico - pico_no_arquivo) * SR)
        if a < 0: x = x[-a:]; a = 0
        n = min(len(x), N - a)
        if n > 0: fx[a:a + n] += x[:n]
    for (tt, _a, _b, nome, pk, gg) in TRANS:
        if nome: poe(nome, tt, gg, pk)
    for (_n, a, _b) in TITULOS: poe('woosh_9.wav', a + 0.08, -21, 0.37)
    for d in INDS:
        for nome, tp in d['tempos'].items():
            if nome != '_pulso': poe('tr_16.wav', tp - 0.04, -24, 0.20)          # clique em cada ponto
    poe('tr_18.wav', T_FALA + 0.12, -13, 0.17)                                   # impacto no logo
    for (_s0, s1, _d) in sus: poe('tr_13.wav', s1, -18, 0.51)                    # impacto grave na volta do suspense
    for i, tc in enumerate(CORTES):                                              # swish baixo nos zooms de corte que fecham
        if ZOOMS[i + 1] > 1 and not em_cob(tc) and not em_ind(tc) and all(abs(tc - tt) > 0.5 for (tt, *_r) in TRANS):
            poe('tr_08.wav', tc, -27, 0.12)
    grava_wav(f'{R}/stem_voz.wav', v); grava_wav(f'{R}/stem_trilha.wav', m); grava_wav(f'{R}/stem_fx.wav', fx)
    pre = f'{R}/mix_pre.wav'; grava_wav(pre, v[:, None] + m + fx)
    gg = -14 - lufs(v[:, None] + m + fx)
    for _ in range(3):                                                           # master -14 LUFS com limitador
        sh(['ffmpeg', '-v', 'error', '-y', '-i', pre, '-af', f'volume={gg:.2f}dB,alimiter=limit=0.79:attack=4:release=60:level=disabled', saida_wav])
        i_, _pk = lufs_arq(saida_wav)
        if abs(i_ + 14) < 0.15: break
        gg += -14 - i_

# ---------------------------------------------------------------- 8. render
def render(saida_mp4):
    voz_final(); legs = legendas(); tempos_indicadores()
    aud = f'{R}/mix.wav'; audio(aud)
    json.dump(legs, open(f'{E}/verify/legendas.json', 'w', encoding='utf-8'), ensure_ascii=False)
    json.dump(dict(pecas=PECAS, P0=[int(x) for x in P0], vel=VEL, t_fala=T_FALA, nt=NT, trans=[x[0] for x in PRINCIPAIS],
                   cobs=[[c[0], c[1], c[2], c[3], c[4]] for c in COBS], inds=[[d['t0'], d['t1']] for d in INDS]),
              open(f'{E}/verify/pecas.json', 'w', encoding='utf-8'))
    cache = {' '.join(p): img_legenda(p) for _a, _b, p in legs}
    tits = {t: img_titulo(t) for t, _a, _b in TITULOS}
    for n, d in enumerate(INDS):
        if d.get('movimento'): prepara_movimento(d, n)
    bases = [None if d.get('movimento') else base_indicador(d, n) for n, d in enumerate(INDS)]
    LA, LB = LeitorA(), LeitorB()
    os.makedirs(os.path.dirname(os.path.abspath(saida_mp4)), exist_ok=True)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30000/1001', '-i', '-',
                            '-i', aud, '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p',
                            '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
                            '-c:a', 'aac', '-b:a', '320k', '-ar', str(SR), '-shortest', '-movflags', '+faststart', saida_mp4], stdin=subprocess.PIPE)
    mapa = []
    for k in range(NT):
        t = k / FPS
        if t >= T_FALA: img = desenha_cartela(t - T_FALA); mapa.append(['CARTELA'])
        elif em_ind(t):
            d = em_ind(t)
            img = desenha_movimento(d, t) if d.get('movimento') else desenha_indicador(d, bases[INDS.index(d)], t)
            mapa.append(['INDICADOR'])
        elif em_cob(t):
            c = em_cob(t); img = LB.quadro(c, t); mapa.append(['COBERTURA', c[2]])
        else:
            i, q = src_de_saida(k)
            img = LA.quadro(i, q, ZOOMS[i])
            pi = (k * VEL - P0[i]) / max(1, PECAS[i][1] - PECAS[i][0])
            img = zoom_crop(img, 1 + 0.035 * cl(pi), 0.5, 0.42); mapa.append(['FALA', int(q), i])
        for (tt, na, nd, *_r) in TRANS:
            da = (tt - t) * FPS
            if 0 < da <= na: u = 1 - (da - 0.5) / na; img = zoom_blur(img, 1 + 0.22 * ei(u), ei(u)); break
            dd = (t - tt) * FPS
            if 0 <= dd < nd: v_ = (dd + 0.5) / nd; e_ = 1 - (1 - v_) ** 2; img = zoom_blur(img, 1.22 - 0.22 * e_, 1 - e_); break
        img = img.convert('RGBA')
        for nome, a, b in TITULOS:
            if a <= t < b:
                al = min(eo((t - a) / 0.35), eo((b - t) / 0.3))
                im = tits[nome].copy(); im.putalpha(im.getchannel('A').point(lambda x: int(x * al)))
                img.alpha_composite(im, (60 - int((1 - al) * 40), 1110))
                lx = int(200 * eo((t - a - 0.15) / 0.5))
                if lx > 0:
                    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                    ImageDraw.Draw(lay).line([(92, 1238), (92 + lx, 1238)], fill=MINT + (int(255 * al),), width=4); img.alpha_composite(lay)
        if t < T_FALA:
            for a, b, pal in legs:
                if a <= t < b:
                    im = cache[' '.join(pal)]; s = 0.90 + 0.10 * eo((t - a) / 0.10)
                    if s < 0.999: im = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
                    img.alpha_composite(im, ((W - im.width) // 2, 1350 - im.height // 2)); break
        enc.stdin.write(img.convert('RGB').tobytes())
        if k % 300 == 0: print('quadro', k, '/', NT, flush=True)
    enc.stdin.close(); enc.wait()
    json.dump(mapa, open(f'{E}/verify/mapa.json', 'w', encoding='utf-8'))
    print('ok', saida_mp4, '| duracao', round(NT / FPS, 2), 's | pecas', len(PECAS), '| fala', round(T_FALA, 2), 's')

if __name__ == '__main__':
    if len(sys.argv) < 2: print(__doc__); sys.exit()
    render(sys.argv[1])
