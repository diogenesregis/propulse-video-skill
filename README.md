# propulse-video: skill do Claude para os Reels da Propulse

Padrão de edição dos Reels da Propulse (academia e assessoria de corrida Propulse Run, BH). Três vídeos aprovados em dezembro de 2026 viraram os três modelos da skill:
- **dica** (P1, "Dica de professor – correr"): o professor explica o exercício para a câmera. Aprovado com "FICOU EXCELENTE... Ficou perfeito".
- **entrevista** (P4, "Entrevista com aluno"): o professor pergunta ao aluno o exercício que ele mais gosta e o que mais odeia. Aprovado com "pode subir".
- **novidades** (P2, anúncio de novidades): um take por assunto, com duas pessoas. O motor emenda os takes, iguala as vozes e monta o suspense antes da revelação. Aprovado com "aprovado pode subir".

A edição cobre:
- voz limpa (isolador da Apple no Mac, DeepFilterNet no Windows);
- fala a 1,15x com as pausas encurtadas, e o silêncio antes da piada mantido;
- zoom de corte com o rosto rastreado (abre aberto e fecha no rosto na piada);
- coberturas sem rosto;
- os **indicadores**: pontos verde-menta nas articulações, que entram na palavra dita, achados pela detecção de corpo (Vision no Mac, MediaPipe no Windows). Eles aparecem num quadro parado ou **acompanhando o exercício em câmera lenta**;
- transições e sons do pacote CapCut;
- trilha dinâmica do banco grátis do Magnific, com a virada no momento certo e o suspense antes de uma revelação;
- vários takes num vídeo só, com cor própria para o take de outra luz;
- legenda dinâmica;
- cartela com o logo e capa;
- revisão medida (sincronia trecho a trecho, emendas, volume e retranscrição) e entrega no POSTAR e no Trello.

## Instalar (instruções para o Claude)

O repositório é público: não precisa de login no GitHub. Roda no **Windows** e no **Mac**, com ferramentas grátis.

**1. Baixe a skill direto na pasta de skills.** O `SKILL.md` tem que ficar direto dentro de `~/.claude/skills/propulse-video/`.
- Windows (PowerShell): `git clone https://github.com/diogenesregis/propulse-video-skill "$env:USERPROFILE\.claude\skills\propulse-video"`
- Mac ou Git Bash: `git clone https://github.com/diogenesregis/propulse-video-skill ~/.claude/skills/propulse-video`

**2. Prepare o computador** seguindo `references/instalacao.md`: Python, ffmpeg e o `python scripts/prepara_pc.py`, que instala, baixa e testa o resto. Só siga quando ele terminar em `TUDO PRONTO`.

**3. Chaves nunca no chat nem em arquivo da skill.** A do Magnific (trilha do banco grátis) fica no cofre do sistema. O Trello é opcional: sem as chaves, o card vai colado no chat.

**4. Use no mesmo chat.** Leia o `SKILL.md` inteiro logo depois de instalar ou atualizar e siga por ele. Não precisa abrir outra conversa.

## Atualizar (instruções para o Claude)

1. Dentro de `~/.claude/skills/propulse-video`, rode `git pull`. Se acusar mudança local (algum conserto feito na versão antiga), guarde com `git stash` e puxe de novo. Se a pasta não veio do git, renomeie a antiga e clone de novo.
2. Rode `python scripts/prepara_pc.py` até dar `TUDO PRONTO`.
3. Leia o `SKILL.md` inteiro de novo: o que estava neste chat é da versão antiga.
4. Projeto começado na versão antiga: rode o `projeto_novo.py` na mesma pasta. Ele troca o motor e não mexe no `roteiro.py`.

## O que tem aqui

- `SKILL.md`: o fluxo, do card ao Trello, e as regras aprendidas, com o porquê de cada uma.
- `scripts/`:
  - o motor e os ajudantes;
  - `projeto_novo.py --modelo dica|entrevista|novidades` cria o projeto;
  - `prepara_pc.py` instala e testa tudo; `sem_mac.py` tem as ferramentas do Windows;
  - `ve_takes.py` mostra as frases e os quadros de cada take sem ocupar o disco;
  - `modelo_roteiro.py` (P1), `modelo_entrevista.py` (P4) e `modelo_novidades.py` (P2) são os exemplos preenchidos.
- `references/`:
  - `instalacao.md`: Windows e Mac;
  - `indicadores.md`: o parado e o em movimento, e as ideias para ir além;
  - `identidade.md`;
  - `revisao.md`;
  - `historico.md`;
  - `sons-e-trilha.md`.
- `assets/`: Inter Tight (SIL Open Font License 1.1) e o pacote de sons do CapCut do Diógenes.

A fonte editável fica em `USE-VIDEO/PROPULSE SKILL/propulse-video`, no OneDrive da agência, e também no repositório privado SKILL-CLIENTES. Se mudar algo, edite a fonte, copie para `~/.claude/skills/propulse-video`, gere o .zip de novo e atualize os dois repositórios.
