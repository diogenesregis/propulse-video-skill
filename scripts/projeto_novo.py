# -*- coding: utf-8 -*-
"""Cria um projeto novo da Propulse: <pasta>/edit/{src,fontes,marca,capcut,audio/musica,verify,capa} e <pasta>/POSTAR.
Copia o motor (scripts .py e .swift) pra edit/src, o modelo de decisoes pra edit/src/roteiro.py (se ainda nao existe),
a fonte, o logo e os sons do pacote CapCut.
Uso: projeto_novo.py "<pasta do projeto>" [--modelo dica|entrevista|novidades]
  dica       = P1 (professor explica o exercicio; indicador em quadro parado)    -> scripts/modelo_roteiro.py
  entrevista = P4 (professor entrevista aluno; indicador em movimento, a piada) -> scripts/modelo_entrevista.py
  novidades  = P2 (um take por assunto, mais de uma pessoa; suspense na trilha) -> scripts/modelo_novidades.py"""
import os, shutil, sys
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.abspath(sys.argv[1]); E = f'{P}/edit'
MOD = sys.argv[sys.argv.index('--modelo') + 1] if '--modelo' in sys.argv else 'dica'
MODELO = {'dica': 'modelo_roteiro.py', 'entrevista': 'modelo_entrevista.py', 'novidades': 'modelo_novidades.py'}[MOD]
for d in ('src', 'fontes', 'marca', 'capcut', 'audio/musica', 'verify', 'capa'): os.makedirs(f'{E}/{d}', exist_ok=True)
os.makedirs(f'{P}/POSTAR', exist_ok=True)
for f in os.listdir(f'{SK}/scripts'):
    if f.endswith(('.py', '.swift')) and f != 'projeto_novo.py' and not f.startswith('modelo_'): shutil.copy(f'{SK}/scripts/{f}', f'{E}/src/{f}')
if not os.path.exists(f'{E}/src/roteiro.py'): shutil.copy(f'{SK}/scripts/{MODELO}', f'{E}/src/roteiro.py')
for sub, dst in (('fontes', 'fontes'), ('marca', 'marca'), ('capcut', 'capcut')):
    if not os.path.isdir(f'{SK}/assets/{sub}'): continue
    for f in os.listdir(f'{SK}/assets/{sub}'): shutil.copy(f'{SK}/assets/{sub}/{f}', f'{E}/{dst}/{f}')
if not os.listdir(f'{E}/marca'):   # o logo da Propulse nao vai no repositorio publico: vem da pasta do cliente no OneDrive da agencia
    import glob
    casa = os.path.expanduser('~').replace('\\', '/')
    raizes = [f'{casa}/Library/CloudStorage/OneDrive-*', f'{casa}/OneDrive*', f'{casa}/*'] + [os.environ[v].replace('\\', '/') for v in ('OneDrive', 'OneDriveCommercial', 'OneDriveConsumer') if os.environ.get(v)]
    achados = {}                             # na pasta do OneDrive, ou um nivel abaixo (pasta compartilhada da agencia)
    for r in raizes:
        for f in glob.glob(f'{r}/Identidade Visual Clientes/Propulse/ID Visual/branding/assinatura_visual/rgb/png/*/PRO_assinatura_visual_rgb_*principal_branc*.png') + \
                 glob.glob(f'{r}/*/Identidade Visual Clientes/Propulse/ID Visual/branding/assinatura_visual/rgb/png/*/PRO_assinatura_visual_rgb_*principal_branc*.png'):
            achados.setdefault(os.path.basename(f), f)
    achados = list(achados.values())
    for f in achados: shutil.copy(f, f'{E}/marca/{os.path.basename(f)}')
    print('logo da pasta do cliente:', [os.path.basename(f) for f in achados] or
          'NAO ACHEI. Copie PRO_assinatura_visual_rgb_assinatura_visual_principal_branca.png (Identidade Visual Clientes/Propulse/'
          'ID Visual/branding/assinatura_visual/rgb/png/assinatura_visual_principal) para edit/marca')
print('ok:', E)
print('Proximo: ajuste NOME e RENDER em edit/src/roteiro.py. Pasta com varios takes: ve_takes.py; depois baixa_brutos.py e a FALA.')
