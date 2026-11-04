# Despoluição Visual, Hierarquia de Combate e Sequenciamento Cinemático Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Eliminar a sobreposição caótica de elementos de interface (Banner VS no centro, Caixa de Codec no topo, Chip de Evento Dimensional e Chips de Ação) durante o combate em tempo real, implementando freeze-frame cinemático para introdução de chefes/campeões, reposicionamento lateral não-obstrutivo do rádio Codec e unificação compacta dos indicadores de habilidades.

**Architecture:** 
1. **Desacoplamento e Sequenciamento Temporal (`main.py`):** Introduzir freeze-frame cinematográfico de 1.0s (60 frames) no spawn de Campeões/Chefes na Horda 3 para exibir o card VS sem combate ativo em segundo plano (evitando dano cego do jogador sob o banner); enfileirar a transmissão do Codec para disparar somente após o término do VS Splash.
2. **Reposicionamento Periférico do Rádio Codec (`codec.py`):** Migrar a caixa de diálogo do topo central (`y=32`, 332px) para um Toast Periférico elegante no canto inferior esquerdo (`x=12`, `y=286`, `w=280`, `h=44`) no padrão consagrado de jogos como *Star Fox*, *Cyberpunk 2077* e *Metal Gear Solid*, deixando o centro e topo 100% livres para leitura de projéteis e telégrafos de inimigos.
3. **Resolução de Colisão e Compactação de HUD (`ui.py`):** Reancorar o chip de Anomalia Dimensional (`[EVENTO: ...]`) para abaixo do contador de Kills à direita; condensar os 3 chips soltos de habilidades em um único *Action Pill* minimalista ocupando 45% menos espaço horizontal.
4. **Modo Foco em Combate nas Configurações (`save.py`, `ui.py`, `main.py`):** Permitir alternar o nível de avisos de combate (`"cinematico"` vs `"foco_combate"`) persistido no save.

**Tech Stack:** Python 3.10+, Pygame CE (Community Edition), unittest.

**Spec:** Baseado na evidência de playtesting enviada pelo usuário (`media_1793766836854_36c0641d.jpg`), demonstrando concorrência visual direta entre Codec, VS Banner, Evento e Chips de Habilidade sobre a arena da Fase 1.

---

## Global Constraints

- Resolução lógica inegociável de 640x360 pixels (HD 16-bit).
- Manter taxa de quadros a 60 FPS com zero alocações supérfluas no loop principal.
- Garantir que todos os 313 testes unitários continuem 100% verdes a cada tarefa.
- Nenhuma informação de jogo deve tapar o jogador ou os inimigos durante combate em tempo real.
- Suportar avanço/pulo instantâneo com `[ESPAÇO]`, `[ENTER]`, `[BOTÃO A]` ou `[ESC]`.

---

## Review Focus

1. **Dano durante Intro de Campeão:** Garantir que o jogador e os inimigos fiquem imunes e parados durante o freeze-frame do banner VS, evitando que o jogador morra sem conseguir ver o próprio personagem.
2. **Concorrência de Texto:** Garantir que o Codec nunca desenhe na tela simultaneamente com o banner VS de campeão (sequenciamento estrito).
3. **Colisão de Retângulos de HUD:** Garantir que `[EVENTO: ...]` nunca colida com caixas de diálogo ou contadores de horda/kills.
4. **Legibilidade de Fontes em Resolução 640x360:** Garantir que todos os textos compactados mantenham contraste mínimo de 4.5:1 e renderização sem antialias nítida.
5. **Persistência Segura em save.json:** Garantir que a nova opção de foco de combate seja sanitizada e gravada atomicamente via `.tmp` + `os.replace`.

---

## Task Breakdown

### Task 1: Freeze-Frame Cinemático e Sequenciamento de Introdução de Campeão

**Files:**
- Modify: `main.py:1600-1630` (orquestração do spawn da Horda 3)
- Modify: `main.py:3800-3840` (pausa lógica de combate durante o freeze de intro)
- Modify: `main.py:4360-4375` (decaimento de timers e sequenciamento do Codec)
- Test: `tests/test_intro_campeao_cinematica.py`

- [ ] **Step 1.1:** Escrever teste unitário falhando em `tests/test_intro_campeao_cinematica.py` validando:
  - Ao atingir Horda 3 com campeão, `congelar_combate_intro` é definido para 60 frames (1.0s).
  - Enquanto `congelar_combate_intro > 0`, os inimigos não se movem e o player não sofre dano.
  - O Codec de rádio não inicia enquanto o banner VS estiver ativo, aguardando o término do VS Splash para abrir a transmissão.
- [ ] **Step 1.2:** Executar o teste para certificar que falha antes da implementação:
  `python -m unittest tests/test_intro_campeao_cinematica.py`
- [ ] **Step 1.3:** Implementar em `main.py`:
  - Atributo `self.congelar_combate_intro: int = 0` no `__init__`.
  - No spawn da Horda 3 (`_spawna_horda`), definir `self.congelar_combate_intro = 60` e `self.vs_splash_timer = 60`.
  - No loop de combate (`atualizar_fase`), se `self.congelar_combate_intro > 0`, decair o timer, atualizar animações visuais e partículas, mas suspender o deslocamento de IA e aplicação de dano aos combatentes.
  - Adicionar suporte para pular a intro imediatamente se o jogador pressionar qualquer botão de ataque/ação (`ESPAÇO`, `ENTER`, `BOTÃO A`, `ESC`).
  - No encerramento do VS Splash (`self.vs_splash_timer == 0`), verificar se há diálogo pendente de campeão e só então chamar `self.gerenciador_codec.iniciar_confronto_campeao(self.fase_atual)`.
- [ ] **Step 1.4:** Reexecutar o teste unitário e verificar 100% de aprovação.
- [ ] **Step 1.5:** Executar suíte completa de regressão e commitar:
  `git commit -m "feat(combate): implementa freeze-frame cinematico e sequenciamento de campeao"`

---

### Task 2: Reposicionamento Periférico do Rádio Codec (Toast Não-Obstrutivo)

**Files:**
- Modify: `codec.py:735-790` (método `desenhar` do `GerenciadorCodec`)
- Test: `tests/test_posicionamento_codec.py`

- [ ] **Step 2.1:** Escrever teste unitário em `tests/test_posicionamento_codec.py` validando:
  - O retângulo delimitador (`caixa`) do Codec não intercepta a faixa superior (`y < 90`) nem o centro vertical (`90 <= y <= 270`).
  - A caixa fica ancorada na periferia inferior esquerda (`x=12`, `y=286`, `w=280`, `h=44`) sem interceptar a barra de vida do chefe no centro inferior.
- [ ] **Step 2.2:** Executar o teste e certificar que falha na implementação antiga (`y=32, w=332`).
- [ ] **Step 2.3:** Implementar o novo layout em `codec.py`:
  - Caixa em `pygame.Rect(12, 286, 280, 46)` com fundo Cyber-Glass translúcido e borda de cor temática.
  - Retrato do interlocutor em `(x=16, y=290, 22x22)` com moldura de 1px.
  - Indicador de frequência `[XXX.XX MHz]` em fonte pequena no canto superior da caixa.
  - Texto do diálogo com quebra de linha inteligente em até 2 linhas compactas sem overflow.
- [ ] **Step 2.4:** Reexecutar o teste e verificar aprovação completa.
- [ ] **Step 2.5:** Executar suíte de testes e commitar:
  `git commit -m "refactor(ui): migra codec para toast lateral inferior periferico"`

---

### Task 3: Eliminação de Colisão de Eventos e Compactação de Action Pills no HUD

**Files:**
- Modify: `ui.py:1460-1510` (Action Pills no HUD minimalista)
- Modify: `ui.py:3278-3330` (`desenhar_evento_arena_hud`)
- Test: `tests/test_hud_sem_colisao.py`

- [ ] **Step 3.1:** Escrever teste unitário em `tests/test_hud_sem_colisao.py` validando:
  - O chip de Evento Dimensional (`desenhar_evento_arena_hud`) fica em posição dedicada no canto superior direito abaixo do contador de hordas sem colidir com nenhum diálogo nem caixa central.
  - Os botões de ação do jogador (`[FAKE ID]`, `[ID: PRONTO]`, `[SUPREMO]`) são renderizados como um único grupo de pílulas compacto com largura total $\le 110$ px (reduzindo a sobrecarga visual em mais de 40%).
- [ ] **Step 3.2:** Executar o teste para registrar a falha inicial.
- [ ] **Step 3.3:** Modificar `ui.py`:
  - Em `desenhar_evento_arena_hud`: reposicionar para `bx = LARGURA - w_b - 8`, `by = 24`, garantindo altura fina de 14px e barra de progresso embutida.
  - Em `_desenhar_hud_minimalista`: agrupar o micro-slot de arma e a habilidade Fake ID em um único bloco harmônico:
    - Se a habilidade estiver pronta: badge dourado compacto `[ID: PRONTO (E)]`.
    - Se em cooldown: badge cinza `[ID: {s}s]`.
    - O supremo só exibe badge quando a energia for $> 0\%$.
- [ ] **Step 3.4:** Reexecutar os testes unitários e verificar aprovação.
- [ ] **Step 3.5:** Executar suíte de testes e commitar:
  `git commit -m "style(hud): reposiciona evento de arena e condensa action pills de habilidades"`

---

### Task 4: Configuração de Notificações de Combate (Modo Foco em Combate)

**Files:**
- Modify: `save.py:30-45`, `save.py:185-200`, `save.py:300-320` (persistência de `notificacoes_combate`)
- Modify: `ui.py:desenhar_configuracoes` (opção de ajuste na Aba Jogo)
- Modify: `main.py:_executar_acao_configuracoes` e navegação de configurações
- Test: `tests/test_configuracao_foco_combate.py`

- [ ] **Step 4.1:** Escrever teste unitário em `tests/test_configuracao_foco_combate.py` validando:
  - Campo `"notificacoes_combate": "cinematica" | "foco_combate"` nas configurações padrão.
  - No modo `"foco_combate"`, grandes banners VS no meio da tela são suprimidos ou simplificados para um banner discreto de 1 segundo que não obstrui o jogo.
  - Salvamento e carregamento persistente em `save.json`.
- [ ] **Step 4.2:** Executar o teste e certificar que falha antes da implementação.
- [ ] **Step 4.3:** Implementar a lógica de configuração em `save.py`, `ui.py` e `main.py`.
- [ ] **Step 4.4:** Reexecutar o teste unitário e verificar 100% de aprovação.
- [ ] **Step 4.5:** Executar toda a suíte de testes de regressão do projeto (315+ testes).
- [ ] **Step 4.6:** Gerar screenshot in-game comparativo do momento Horda 3 comprovando a total despoluição visual e limpeza da tela de combate.
- [ ] **Step 4.7:** Executar code review com subagente `code-reviewer` (`pro`).
- [ ] **Step 4.8:** Commitar e sincronizar autonomamente com o Segundo Cérebro.
