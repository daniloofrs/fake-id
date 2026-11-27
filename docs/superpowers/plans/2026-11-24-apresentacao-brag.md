# Plano de Implementação: Teaser de Apresentação com `/brag`

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Gerar um vídeo teaser de 22 segundos (`1920×1080 @ 30fps`, formato landscape 16:9) para o **Fake ID: Multiverse Adventure** usando a skill `/brag` (tom `polished`), destacando o apelo visual pixel-perfect e o rigor de engenharia do projeto sem modificar nenhuma lógica do jogo.

**Architecture:** Pipeline em 4 etapas isoladas — (1) script Python read-only para captura de 4 arenas reais em `640×360` escaladas para `1920×1080` nearest-neighbor, (2) planejamento e storyboard oficial da skill `/brag` em `brag-output/brag-plan.md`, (3) composição Hyperframes com os ativos oficiais + capturas reais, (4) validação (`npx hyperframes check`), renderização de `brag.mp4` com poster no frame 0 e copy pronta para LinkedIn/GitHub.

**Tech Stack:** Python + Pygame-CE, Skill `/brag` (`.agents/skills/brag/`), Hyperframes CLI (`npx hyperframes`).

## Global Constraints
- Nenhum arquivo de lógica do jogo (`main.py`, `player.py`, `levels/level_XX.py`, etc.) será alterado.
- Pixel art sempre renderizada com `image-rendering: pixelated` (escala inteira 3× de `640×360` → `1920×1080`).
- Paleta oficial preservada: Dourado Havaiano (`#FFC000`), Ciano Multiversal (`#00E5FF`) e fundo escuro limpo.
- Duração estrita entre 15–25s (alvo: **22s**), com texto sempre legível (~0,8s para rótulos curtos, ~0,3s por palavra).

## Review Focus
1. **Nitidez da pixel art:** Garantir `image-rendering: pixelated` em todas as `<img>` do Hyperframes para evitar blur bicúbico.
2. **Ambiente Hyperframes no Windows:** Validar se `npx hyperframes` e o Chromium/FFmpeg necessários funcionam sem erro de permissão ou PATH.
3. **Sem impacto no jogo:** Confirmar via `git status` ao final que nenhum arquivo core do jogo foi modificado.

---

### Task 1: Captura automatizada de telas reais do jogo
**Files:**
- Create: `scripts/capturar_showcase.py`
- Output: `brag-output/captures/fase_01_quarentena.png`, `fase_02_nordico.png`, `fase_05_colina.png`, `fase_11_torneio.png`

- [ ] **Step 1:** Inspecionar `tests/smoke_test.py` e `main.py` para reutilizar a inicialização de fases e renderização sem alterar o jogo.
- [ ] **Step 2:** Criar `scripts/capturar_showcase.py` renderizando em `640×360` e escalando 3× nearest-neighbor (`pygame.transform.scale`) para `1920×1080`.
- [ ] **Step 3:** Executar `python scripts/capturar_showcase.py` e confirmar 4 PNGs `1920×1080` em `brag-output/captures/`.

### Task 2: Roteiro e Storyboard `/brag` (Tom `polished`, 22s)
**Files:**
- Create: `brag-output/brag-plan.md`

- [ ] **Step 1:** Ler `.agents/skills/brag/references/step-1-inspect.md`, `step-2-plan.md` e `tones.md`.
- [ ] **Step 2:** Escrever `brag-output/brag-plan.md` com as 9 respostas da rubrica e storyboard de 22s (Hook 0–3s, Reveal 3–7s, Highlight 1 7–12s, Highlight 2 12–18s, Outro 18–22s).

### Task 3: Composição Hyperframes e Validação
**Files:**
- Create: `brag-output/composition/*`

- [ ] **Step 1:** Ler `.agents/skills/brag/references/step-3-compose.md` e `audio.md`.
- [ ] **Step 2:** Construir a composição em `brag-output/composition/` com ativos reais, capturas `1920×1080`, `image-rendering: pixelated`, paleta oficial e áudio.
- [ ] **Step 3:** Executar `npx hyperframes check` em `brag-output/composition/` e garantir 0 erros.

### Task 4: Renderização, Poster Frame, Copy e Sincronização
**Files:**
- Output: `brag-output/brag.mp4`, `brag-output/brag.jpg`, `brag-output/share-copy.txt`

- [ ] **Step 1:** Ler `.agents/skills/brag/references/step-4-deliver.md`.
- [ ] **Step 2:** Renderizar `brag-output/brag.mp4`, extrair melhor frame para `brag-output/brag.jpg` e gravá-lo no frame 0 do MP4.
- [ ] **Step 3:** Escrever `brag-output/share-copy.txt` (variações para LinkedIn e GitHub) e verificar `git status`.
- [ ] **Step 4:** Sincronizar marco no Segundo Cérebro (`diario/2026-11-24.md`).
