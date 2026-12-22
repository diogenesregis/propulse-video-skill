# propulse-video: skill do Claude para os Reels da Propulse

Padrão de edição dos Reels da Propulse (academia e assessoria de corrida Propulse Run, BH). Três vídeos aprovados em dezembro de 2026 viraram os três modelos da skill:
- **dica** (P1, "Dica de professor – correr"): o professor explica o exercício para a câmera. Aprovado com "FICOU EXCELENTE... Ficou perfeito".
- **entrevista** (P4, "Entrevista com aluno"): o professor pergunta ao aluno o exercício que ele mais gosta e o que mais odeia. Aprovado com "pode subir".
- **novidades** (P2, anúncio de novidades): um take por assunto, com duas pessoas. O motor emenda os takes, iguala as vozes e monta o suspense antes da revelação. Aprovado com "aprovado pode subir".

A edição cobre:
- voz limpa pelo isolador de voz da Apple;
- fala a 1,15x com as pausas encurtadas, e o silêncio antes da piada mantido;
- zoom de corte com o rosto rastreado (abre aberto e fecha no rosto na piada);
- coberturas sem rosto;
- os **indicadores**: pontos verde-menta nas articulações, que entram na palavra dita, achados pela detecção de corpo do Vision. Eles aparecem num quadro parado ou **acompanhando o exercício em câmera lenta**;
- transições e sons do pacote CapCut;
- trilha dinâmica do banco grátis do Magnific, com a virada no momento certo e o suspense antes de uma revelação;
- vários takes num vídeo só, com cor própria para o take de outra luz;
- legenda dinâmica;
- cartela com o logo e capa;
- revisão medida (sincronia trecho a trecho, emendas, volume e retranscrição) e entrega no POSTAR e no Trello.

## Instalar (instruções para o Claude)

O repositório é público: não precisa de login no GitHub. A skill depende do Mac, porque o isolador de voz e o Vision são da Apple.

**1. Baixe a skill direto na pasta de skills.** O `SKILL.md` tem que ficar direto dentro de `~/.claude/skills/propulse-video/`.
```bash
git clone https://github.com/diogenesregis/propulse-video-skill ~/.claude/skills/propulse-video
```
Se a pasta já existir, entre nela e rode `git pull`.

**2. Prepare o Mac.**
- `ffmpeg` e `ffprobe` no PATH.
- Swift (Xcode ou Command Line Tools: `xcode-select --install`). As ferramentas `isola_voz`, `rosto`, `corpo`, `corpo_pasta` e `evict` se compilam sozinhas na 1ª vez.
- Um Python 3 com numpy e Pillow, para o motor.
- Um Python com mlx-whisper, para transcrever (chip Apple).

**3. O logo da Propulse não vai neste repositório.** O `projeto_novo.py` pega o logo branco da pasta do cliente no OneDrive da agência: `Identidade Visual Clientes/Propulse/ID Visual/branding/assinatura_visual/rgb/png`. Se não achar, copie `PRO_assinatura_visual_rgb_assinatura_visual_principal_branca.png` para `edit/marca` do projeto.

**4. Chaves (nunca no chat nem em arquivo da skill).**
- Magnific: só o `trilha.py` usa, para buscar e baixar música do banco grátis. Ele lê a chave do Keychain. Se faltar, peça ao usuário para rodar ele mesmo no Terminal `security add-generic-password -s magnific-api-key -a "$USER" -w` e colar a chave.
- Trello: o `trello.py` lê `TRELLO_API_KEY` e `TRELLO_TOKEN` de `~/Downloads/agente-mpc/.env`.

**5. Avise** que a skill só aparece numa conversa nova do Claude Code.

## Atualizar

Rode `git pull` dentro de `~/.claude/skills/propulse-video`.

## O que tem aqui

- `SKILL.md`: o fluxo, do card ao Trello, e as regras aprendidas, com o porquê de cada uma.
- `scripts/`:
  - o motor e os ajudantes;
  - `projeto_novo.py --modelo dica|entrevista|novidades` cria o projeto;
  - `ve_takes.py` mostra as frases e os quadros de cada take sem ocupar o disco;
  - `modelo_roteiro.py` (P1), `modelo_entrevista.py` (P4) e `modelo_novidades.py` (P2) são os exemplos preenchidos.
- `references/`:
  - `indicadores.md`: o parado e o em movimento, e as ideias para ir além;
  - `identidade.md`;
  - `revisao.md`;
  - `historico.md`;
  - `sons-e-trilha.md`.
- `assets/`: Inter Tight (SIL Open Font License 1.1) e o pacote de sons do CapCut do Diógenes.

A fonte editável fica em `USE-VIDEO/PROPULSE SKILL/propulse-video`, no OneDrive da agência, e também no repositório privado SKILL-CLIENTES. Se mudar algo, edite a fonte, copie para `~/.claude/skills/propulse-video`, gere o .zip de novo e atualize os dois repositórios.
