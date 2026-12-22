# -*- coding: utf-8 -*-
"""Trilha do banco GRATIS do Magnific (buscar e baixar nao gasta credito; GERAR musica gasta: avise o custo e espere o OK).
  $PY src/trilha.py busca "energetic workout" "fitness house"   -> lista ordenada por popularidade (so as gratis)
  $PY src/trilha.py baixa 6865 1412                              -> edit/audio/musica/<id>.mp3
  $PY src/trilha.py analisa audio/musica/6865.mp3                -> bpm e as VIRADAS (silencio curto + volta forte) com o segundo exato
A chave vem do cofre do sistema (servico "magnific-api-key": Keychain no Mac, Gerenciador de Credenciais no Windows) ou da variavel
MAGNIFIC_API_KEY; nunca imprimir, gravar em arquivo ou pedir no chat."""
import os, sys, json, subprocess, urllib.request, urllib.parse, numpy as np
from comum import E
API = 'https://api.magnific.com/v1'
def chave():
    if os.environ.get('MAGNIFIC_API_KEY'): return os.environ['MAGNIFIC_API_KEY'].strip()
    if sys.platform == 'darwin':
        r = subprocess.run(['security', 'find-generic-password', '-s', 'magnific-api-key', '-w'], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip(): return r.stdout.strip()
        raise SystemExit('sem chave do Magnific no Keychain. O usuario roda no Terminal: security add-generic-password -s magnific-api-key -a "$USER" -w')
    try:
        import keyring                                # serve tambem a chave que as skills do Cabernet e da Prime ja guardaram
        for quem in ('propulse', 'cab', 'prime', os.environ.get('USERNAME') or os.environ.get('USER') or ''):
            k = keyring.get_password('magnific-api-key', quem)
            if k: return k.strip()
    except Exception: pass
    raise SystemExit('sem chave do Magnific. O usuario roda no terminal dele: python -m keyring set magnific-api-key propulse   (e cola a chave quando pedir)')
def get(url):
    req = urllib.request.Request(url, headers={'x-magnific-api-key': chave(), 'Accept-Language': 'pt-BR'})
    return json.loads(urllib.request.urlopen(req, timeout=120).read().decode())
cmd, args = sys.argv[1], sys.argv[2:]
if cmd == 'busca':
    vistos = {}
    for termo in args:
        j = get(f'{API}/music?' + urllib.parse.urlencode({'term': termo, 'limit': 40}))
        for it in (j.get('data') or j.get('results') or []):
            if not it.get('is_premium'): vistos[it['id']] = it
    for it in sorted(vistos.values(), key=lambda x: -x.get('popularity', 0))[:40]:
        print(it['id'], '|', it['title'], '|', it.get('time'), '| pop', it.get('popularity'), '|',
              ', '.join(g['name'] for g in it.get('genres', [])), '|', ', '.join(m['name'] for m in it.get('moods', [])))
elif cmd == 'baixa':
    os.makedirs(f'{E}/audio/musica', exist_ok=True)
    for i in args:
        j = get(f'{API}/music/{i}/download'); d = j.get('data', j)
        u = d.get('url') or d.get('download_url')
        urllib.request.urlretrieve(u, f'{E}/audio/musica/{i}.mp3'); print('ok', f'audio/musica/{i}.mp3')
elif cmd == 'analisa':
    arq = args[0] if os.path.isabs(args[0]) else f'{E}/{args[0]}'
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', arq, '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'], capture_output=True)
    x = np.frombuffer(r.stdout, np.float32); sr = 22050; w = 110
    e = 20 * np.log10(np.sqrt((x[:len(x) // w * w].reshape(-1, w) ** 2).mean(1)) + 1e-9)    # 5 ms
    n = 2048; h = 512
    fr = np.array([x[i:i + n] * np.hanning(n) for i in range(0, len(x) - n, h)]); S = np.abs(np.fft.rfft(fr, axis=1))
    low = S[:, :int(150 / (sr / n))].sum(1); ons = np.maximum(0, np.diff(low))
    lag = np.arange(int(0.3 * sr / h), int(0.8 * sr / h)); ac = [float(np.dot(ons[:-L], ons[L:])) for L in lag]
    bpm = 60 / (lag[int(np.argmax(ac))] * h / sr); print(f'{arq}: ~{bpm:.1f} bpm, {len(x) / sr:.1f} s')
    m1 = np.convolve(e, np.ones(100) / 100, 'same')              # media de 0,5 s (em dB)
    pot = 10 ** (e / 10); sec = lambda a, b: 10 * np.log10(pot[max(0, a):b].mean() + 1e-12)
    cand = []
    for k in range(200, len(e) - 900):
        antes, depois = m1[k - 120], m1[k + 100]
        if depois - antes > 9 and e[k] - e[k - 1] > 12 and depois > m1.max() - 12:
            sust = sec(k, k + 800) - sec(k - 800, k)                 # 4 s depois x 4 s antes: a musica "sobe de patamar"?
            cand.append((depois - antes + 2 * sust, k * w / sr, depois - antes, sust))
    grupos = []                                                     # um por segundo: o mais forte
    for c in sorted(cand, key=lambda c: c[1]):
        if grupos and c[1] - grupos[-1][1] < 1.0:
            if c[0] > grupos[-1][0]: grupos[-1] = c
        else: grupos.append(c)
    def refina(t):                                                  # o 1o tempo forte de verdade (nao a batida da virada de bateria)
        k0 = int(t * sr / w)
        return max(range(k0 - 80, k0 + 81), key=lambda k: sec(k, k + 60) - sec(k - 60, k)) * w / sr
    grupos = [(n, refina(t), l, s_) for n, t, l, s_ in grupos]
    for i, (nota, t, loc, sust) in enumerate(sorted(grupos, reverse=True)[:6]):
        print(f'  virada em {t:7.3f} s  nota {nota:4.0f}  (respiro {loc:.0f} dB, patamar {sust:+.1f} dB)' + ('  <- a principal' if i == 0 else ''))
    print('use o segundo da virada como VIRADA no roteiro.py (ela cai na entrada da secao VIRADA_NA)')
