# Instalação (uma vez por computador, e de novo quando a skill atualizar)

Tudo é gratuito. A skill roda no **Windows** e no **Mac** e faz os mesmos cortes nos dois: conferi refazendo os três vídeos aprovados pelos dois caminhos, e as bordas dos cortes mudam no máximo 2 quadros. Em 22/12/2026 ela também passou inteira num Windows limpo, do bruto à capa, em pastas com acento.

| O que faz | No Mac | No Windows |
|---|---|---|
| voz limpa | AUSoundIsolation, da Apple | DeepFilterNet (`deep-filter.exe`, MIT/Apache) |
| rosto, pro zoom e pra revisão | Vision, da Apple | YuNet, do OpenCV (MIT) |
| articulações, pros indicadores | Vision, da Apple | MediaPipe Pose Landmarker (Apache 2.0) |
| transcrição | mlx-whisper | faster-whisper (usa a placa NVIDIA se ela responder; senão, o processador) |
| chave do Magnific | Keychain | Gerenciador de Credenciais |

## Windows 10/11 (64 bits)

1. **Python 3.12:** `winget install Python.Python.3.12`. Feche e abra o terminal.
2. **ffmpeg completo:** `winget install Gyan.FFmpeg`. Feche e abra o terminal.
3. **O resto, de uma vez:**
   ```
   python "%USERPROFILE%\.claude\skills\propulse-video\scripts\prepara_pc.py"
   ```
   (no Git Bash: `python ~/.claude/skills/propulse-video/scripts/prepara_pc.py`)
   - Instala as bibliotecas do Python e baixa as três ferramentas para `C:\Users\<nome>\.propulse-video` (~37 MB), conferindo a assinatura de cada uma.
   - Testa cada ferramenta e termina em `TUDO PRONTO`. Se disser `FALTA`, a linha traz o comando que resolve. Pode rodar quantas vezes quiser.
   - O modelo do Whisper (~1,6 GB) baixa sozinho na primeira transcrição.
4. **Chave do Magnific** (só para buscar e baixar a trilha do banco grátis). Se a pessoa já guardou a chave para a skill do Cabernet ou da Prime, serve a mesma. Senão, ela mesma roda no terminal e cola a chave: `python -m keyring set magnific-api-key propulse`. Nunca no chat.
5. **Trello:** sem as chaves do Trello, o `trello.py` avisa. Peça para colarem no chat o texto do card (CAPA, LEGENDA e VÍDEO). Depois do OK, a própria pessoa anexa o vídeo e a capa no card, pelo site.

No Windows, onde o `SKILL.md` diz `$PY` e `$WH`, use `python` nos dois.

## Mac (chip Apple)

1. `brew install ffmpeg` e `xcode-select --install`. As ferramentas em Swift se compilam sozinhas na 1ª vez.
2. Um Python com numpy e Pillow para o motor, e um com mlx-whisper para transcrever (a variável `WHISPER_PY` diz onde ele está, se não for `~/Developer/whisper-venv/bin/python`).
3. Confira com `python3 scripts/prepara_pc.py`.
4. Chave do Magnific: `security add-generic-password -s magnific-api-key -a "$USER" -w`, e cole a chave quando pedir.

## O logo

Não vai no repositório público. O `projeto_novo.py` procura na pasta do cliente no OneDrive da agência: `Identidade Visual Clientes/Propulse/ID Visual/branding/assinatura_visual/rgb/png`. Se avisar `NAO ACHEI`, peça o arquivo `PRO_assinatura_visual_rgb_assinatura_visual_principal_branca.png` e ponha em `edit/marca`.

## Diferenças que aparecem no Windows

- **Duas pessoas em quadro:** o zoom vai para o rosto maior e mais central. Se for para a pessoa errada, ponha a posição do rosto (0 a 1 da largura) como 3º item do `ZOOM_EM`: `(19.5, 1.30, 0.30)`.
- **Indicador parado (`pontos.py`):** ele pode escolher a perna de trás. Rode de novo com `--lado direito` ou `--lado esquerdo` e olhe a prévia.
- **Caminho com acento** funciona (o nome do usuário, a pasta do OneDrive).
- **Tempo:** sem placa de vídeo NVIDIA, a transcrição e o render demoram mais. Rode os comandos longos em primeiro plano, com folga no tempo limite.

## Atualizar

```
git -C ~/.claude/skills/propulse-video pull
```
Depois rode o `prepara_pc.py` de novo. Projeto que já estava começado: rode o `projeto_novo.py` na mesma pasta. Ele troca o motor e não mexe no `roteiro.py`.
