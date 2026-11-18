# Fake ID — GSD Roadmap

## Milestones
- **v2.0 — AAA Polish & Academic Showcase** (Active)

## Phases

### Phase 01: AAA Combat Readability, Flow & Showcase Telemetry
- **Goal:** Elevar o *game feel*, a legibilidade de ameaças, a justiça de spawn e o resumo final de campanha ao padrão de grandes estúdios (*Supergiant / Hades*, *Tribute / TMNT:SR*, *Motion Twin / Dead Cells*, *Capcom*), preservando `60 FPS` e os ~5 minutos de duração total.
- **Plans:**
  - [x] `01-01`: Wave 1 [Tracer] — Telemetria Geométrica de Ameaça no Chão + Dash-Strike, Micro-Lunge & Arco de Corte (`3f52296`)
  - [x] `01-02`: Wave 2 — Materialização Dimensional Segura + Marcos de Combo Arcade & Vinheta Crítica (`235c8b7`)
  - [x] `01-03`: Wave 3 — Relatório Mestre de Telemetria da Campanha (Victory Telemetry Card na Fase 11) (`aa1ae19`)
- **Status:** Completed

### Phase 02: 2.5D Depth, Dynamic Shadows & Additive Lighting
- **Goal:** Elevar a fidelidade visual das 11 arenas com profundidade 2.5D (Y-sorting unificado, silhueta de oclusão, sombras projetadas, chanfro 3D nos obstáculos, Ambient Occlusion nas bordas da arena e iluminação aditiva `BLEND_RGBA_ADD` em cache zero-alloc por frame).
- **Plans:**
  - [x] `02-01`: Wave 1 — Cache Zero-Alloc em Props/Anomalias, Paredes 2.5D, Ambient Occlusion, Y-Sorting Unificado & Silhueta de Oclusão
  - [x] `02-02`: Wave 2 — Halos Aditivos `BLEND_RGBA_ADD` Cacheados & Projéteis 2.5D com Sombra e Cauda Direcional
- **Status:** Completed

### Phase 03: Expressive Sprites, Squash & Stretch, Stylized Afterimages & Semantic Rim
- **Goal:** Elevar a expressividade de combate dos sprites (`player.py` e `enemy.py`) com coreografia 1-2-3 e dash direcional, sombra de contato reativa, afterimages bicolores (Ciano Havaí / Ouro Perfeito) ancorados em `midbottom`, contorno semântico reativo de inimigos e cache integral zero-alloc pós-warmup.
- **Plans:**
  - [x] `03-01`: Wave 1 — Squash & Stretch Ofensivo 1-2-3, Sombra Reativa & Afterimages/Hit-Flash em Cache (`player.py`)
  - [x] `03-02`: Wave 2 — Contorno Semântico Reativo, Squash de Ataque & Cache de Escala (`enemy.py`)
- **Status:** Completed

### Phase 04: Reactive HUD, Menu Cursor Spring, Tactical Floor Scars & Zero-Alloc UI
- **Goal:** Elevar o acabamento da interface e da arena com cursor interpolado em mola no menu, HUD reativo (tremor de dano, pulso de Supremo 100%, pop de combo), 3 tipos de marcas táticas no piso (`MarcaChao` em ring-buffer de 24) e eliminação de alocações `pygame.Surface` por frame em `ui.py` e `OndaChoque`.
- **Plans:**
  - [x] `04-01`: Wave 1 — Marcas Táticas de Batalha no Chão (`MarcaChao`), `OndaChoque` Zero-Alloc & Gatilhos de Combate (`efeitos.py`, `main.py`)
  - [x] `04-02`: Wave 2 — Cursor Suave no Menu, HUD Reativo & Caches Zero-Alloc de UI (`ui.py`)
- **Status:** Completed

### Phase 05: Automatic Fullscreen Boot & Pre-Menu Cinematic/Arcade Intro
- **Goal:** Configurar inicialização automática em Tela Cheia (`pygame.FULLSCREEN` por padrão em displays reais) e adicionar uma sequência de abertura em 3 atos (`ESTADO_ABERTURA`) antes de entrar no Menu Principal (`ESTADO_MENU`), com renderização zero-alloc pós-warm-up e compatibilidade preservada com testes headless.
- **Plans:**
  - [x] `05-01`: Wave 1 — Inicialização Automática em Tela Cheia & Máquina de Estados da Abertura Pré-Menu (`save.py`, `main.py`)
  - [x] `05-02`: Wave 2 — Renderizador Zero-Alloc da Abertura Pré-Menu (`ui.py`) & Suíte TDD Fase 05 (`tests/test_aaa_fullscreen_e_intro_pre_menu_fase05.py`)
- **Status:** Completed

### Phase 06: Gemini 16-Bit Art Pack, Stage Select Dossier, Sound Test 24-Track Sync & Final Zero-Alloc Polish
- **Goal:** Substituir os últimos cenários e itens geométricos por artes 16-bit geradas com Gemini e sprites pixel-art (`assets/backgrounds/safe_room_sanctum.jpg`, `abertura_ato_1..3.jpg`, `assets/sprites/prop_*.png` e `snack_*.png`), adicionar Dossiê de Dimensões na Seleção de Fases, sincronizar as 24 faixas no Sound Test, exibir status real de Tela Cheia nas Configurações e eliminar as últimas alocações/escalas por frame em UI/portal.
- **Plans:**
  - [x] `06-01`: Wave 1 — Gemini 16-Bit Art Pack & Sprites Pixel-Art para 11 Props e 11 Snacks (`recursos.py`, `props.py`)
  - [x] `06-02`: Wave 2 — Integração Visual na Safe Room/Abertura, Dossiê de Fases, Sound Test 24 Faixas & Zero-Alloc UI/Portal (`ui.py`, `main.py`, `tests/test_aaa_arte_gemini_dossier_e_zero_alloc_fase06.py`)
- **Status:** Completed
