# -*- coding: utf-8 -*-
"""Trello pela API (chave e token pessoais do Diogenes em ~/Downloads/agente-mpc/.env; nunca imprimir).
  $PY src/trello.py le <card>                          -> titulo, lista, etiquetas, descricao (capa, legenda, video), anexos, comentarios
  $PY src/trello.py sobe <card> <video.mp4> <capa.png> -> SO depois do OK dele: anexa video e capa, poe a capa como imagem do card
                                                         e leva o card pro topo de PARA APROVACAO (ou PRA REVISAO, se o quadro tiver)"""
import os, sys, json, uuid, mimetypes, urllib.request, urllib.parse
env = {}
for l in open(os.path.expanduser('~/Downloads/agente-mpc/.env'), encoding='utf-8'):
    l = l.strip()
    if '=' in l and not l.startswith('#'): k, v = l.split('=', 1); env[k.strip()] = v.strip().strip('"').strip("'")
AUTH = {'key': env['TRELLO_API_KEY'], 'token': env['TRELLO_TOKEN']}; Q = urllib.parse.urlencode(AUTH)
def get(p, **kw): return json.load(urllib.request.urlopen(f'https://api.trello.com/1/{p}?{Q}&' + urllib.parse.urlencode(kw), timeout=120))
def put(p, **kw):
    return json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.trello.com/1/{p}', data=urllib.parse.urlencode({**AUTH, **kw}).encode(), method='PUT')))
def anexa(card, arq):
    nome = os.path.basename(arq); mime = mimetypes.guess_type(arq)[0] or 'application/octet-stream'; b = uuid.uuid4().hex
    campos = [('key', AUTH['key']), ('token', AUTH['token']), ('name', nome), ('mimeType', mime), ('setCover', 'false')]
    corpo = b''.join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n'.encode() for k, v in campos)
    corpo += f'--{b}\r\nContent-Disposition: form-data; name="file"; filename="{nome}"\r\nContent-Type: {mime}\r\n\r\n'.encode()
    corpo += open(arq, 'rb').read() + f'\r\n--{b}--\r\n'.encode()
    req = urllib.request.Request(f'https://api.trello.com/1/cards/{card}/attachments', data=corpo, method='POST',
                                 headers={'Content-Type': f'multipart/form-data; boundary={b}'})
    r = json.load(urllib.request.urlopen(req, timeout=900)); print('anexou', r['name'], r.get('bytes'), 'bytes'); return r['id']
cmd, card = sys.argv[1], sys.argv[2]
c = get(f'cards/{card}', fields='name,desc,idBoard,idList,labels', attachments='true', actions='commentCard')
ls = get(f"boards/{c['idBoard']}/lists", fields='name')
if cmd == 'le':
    print('CARD:', c['name'], '| LISTA:', next(l['name'] for l in ls if l['id'] == c['idList']))
    print('ETIQUETAS:', [x['name'] for x in c.get('labels', [])]); print('\n' + c['desc'])
    print('\nANEXOS:', [(a['name'], a.get('bytes')) for a in c.get('attachments', [])])
    for a in reversed(c.get('actions', [])): print('-', a['date'][:16], a['memberCreator']['fullName'] + ':', a['data']['text'][:600])
elif cmd == 'sobe':
    print('anexos antes:', [a['name'] for a in c.get('attachments', [])])
    anexa(card, sys.argv[3]); capa = anexa(card, sys.argv[4])
    alvo = next((l for l in ls if 'REVIS' in l['name'].upper() and 'ORTOGR' not in l['name'].upper()), None) or \
           next(l for l in ls if l['name'].upper().startswith('PARA APROVA'))
    put(f'cards/{card}', idList=alvo['id'], pos='top', idAttachmentCover=capa)
    print('card no topo de', alvo['name'], 'com a capa como imagem')
