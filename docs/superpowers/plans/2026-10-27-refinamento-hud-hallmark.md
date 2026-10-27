# Refinamento de Interface & HUD Hallmark — Fake ID

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transformar o HUD in-game e a interface de combate de Fake ID de uma barra escura plana e simples em uma experiência arcade 16-bit premium de três módulos flutuantes (Placa de Herói com Ghost Bar, Distintivo de Universo e Display Digital de Hordas) inspirada nos princípios Hallmark e em clássicos como TMNT: Shredder's Revenge, Castlevania e Streets of Rage 4.

**Architecture:** Substituição da faixa contínua plana de 28px por três módulos flutuantes desacoplados em pixel art (Módulo Esquerdo de Status do McLovin com barra de vida segmentada e ghost bar de dano recente; Módulo Central de Cartucho de Dimensão com paletas temáticas por universo; Módulo Direito de Radar Tático com LEDs de hordas, contagem de inimigos e Fragmento Cósmico). Toda a renderização utiliza paleta de tokens declarada, cantos chanfrados (beveling), highlights de 1px e zero alocação de memória no loop principal de 60 FPS.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, Pixel Art 8-bit/16-bit em 640x360.

**Spec:** Baseado nas diretrizes do skill `/hallmark` (visual hierarchy, design de três ilhas, tokens de cor semitransparentes com bordas chanfradas, eliminação de caixas genéricas) e nas regras fixas de `AGENTS.md` (640x360 resolução lógica, 11 dimensões fixas, 60 FPS estáveis).

---

## Global Constraints

- Resolução lógica de 640x360 escalada em múltiplos inteiros (3x = 1920x1080) para a janela.
- Nenhuma alocação dinâmica de Surfaces pesadas ou criação de buffers por frame no loop de renderização.
- Compatibilidade total com todas as 11 fases, Modo Maratona, Cronômetro de Speedrun e Modo Daltônico.
- Preservar todas as assinaturas públicas de `desenhar_hud` em `ui.py` para não quebrar testes legados.
- Preservar 100% dos 222 testes unitários passando.

---

## Review Focus

1. **Ghost Bar de Dano Recente:** Ao sofrer dano, a barra residual de decaimento suave não pode ultrapassar a vida máxima nem ficar dessincronizada ao curar com snacks.
2. **Largura e Quebra de Texto no Módulo Central:** Dimensões com títulos longos (ex: *"Fase 4: Five Nights at Freddy's"*) devem se ajustar com respiro sem transbordar sobre o módulo esquerdo ou direito.
3. **Visibilidade e Espaço de Combate:** Os três módulos flutuantes devem manter a faixa central de combate desobstruída (altura máxima de 32px com respiro).
4. **Legibilidade com Filtros Retrô CRT:** Contornos e fontes com sombra projetada devem permanecer 100% nítidos mesmo com scanlines ativadas.
5. **Modo Daltônico:** A barra de vida deve respeitar as paletas de cores calibradas (Deuteranopia, Protanopia e Tritanopia) já existentes no jogo.

---

## File Structure

- **Novo:** `tests/test_hud_hallmark.py` — Testes unitários para renderização dos módulos, segmentação de barra, ghost bar e persistência visual.
- **Modificar:** `ui.py` — Implementação dos 3 módulos flutuantes do HUD, painéis chanfrados de arcade, ghost bar e display digital de hordas.
- **Modificar:** `main.py` — Atualização do tracking de vida recente (`player_vida_ghost`) para a animação da barra de decaimento.

---

## Task Structure

### Task 1: Tokens e Utilitários Gráficos de Painéis Arcade (`ui.py`)

**Files:**
- Modify: `ui.py:440-475`
- Test: `tests/test_hud_hallmark.py`

**Interfaces:**
- Produces: `UI._desenhar_placa_arcade(surface, rect, cor_borda, cor_fundo, chanfro, rebites)`
- Produces: `UI._obter_cor_vida_arcade(proporcao, modo_daltonico)`

- [ ] **Step 1: Escrever teste de falha para os novos utilitários de placa arcade**

```python
# tests/test_hud_hallmark.py
import unittest
import pygame
from ui import UI

class TestHUDHallmark(unittest.TestCase):
    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((640, 360))

    def test_desenhar_placa_arcade_e_cores(self):
        r = pygame.Rect(10, 10, 120, 30)
        self.ui._desenhar_placa_arcade(self.surface, r, cor_borda=(241, 196, 15), rebites=True)
        cor_cheia = self.ui._obter_cor_vida_arcade(1.0, "padrao")
        self.assertEqual(cor_cheia, (46, 204, 113))
        cor_baixa = self.ui._obter_cor_vida_arcade(0.2, "padrao")
        self.assertEqual(cor_baixa, (231, 76, 60))
```

- [ ] **Step 2: Executar teste para verificar que falha**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: FAIL (`AttributeError: 'UI' object has no attribute '_desenhar_placa_arcade'`)

- [ ] **Step 3: Implementar `_desenhar_placa_arcade` e `_obter_cor_vida_arcade` em `ui.py`**

Adicionar as constantes de tokens do HUD e o método de desenho de placa chanfrada com highlights metálicos de 1px e rebites de canto 8-bit.

- [ ] **Step 4: Executar teste para verificar que passa**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add ui.py tests/test_hud_hallmark.py
git commit -m "feat(hud): adicionar utilitarios graficos e tokens de placa arcade"
```

---

### Task 2: Módulo Esquerdo de Status do McLovin & Barra de Vida Segmentada com Ghost Bar (`ui.py` e `main.py`)

**Files:**
- Modify: `ui.py:475-530`
- Modify: `main.py:740-755, 3470-3500`
- Test: `tests/test_hud_hallmark.py`

**Interfaces:**
- Consumes: `player.vida`, `player.vida_max`, `main.player_vida_ghost`
- Produces: Placa de herói flutuante `Rect(6, 4, 185, 26)` com visor chanfrado, barra com gradiente, ghost bar de decaimento e chips luminosos.

- [ ] **Step 1: Escrever teste de regressão para a barra de vida e ghost bar**

```python
    def test_barra_vida_com_ghost_bar(self):
        class MockPlayer:
            vida = 60
            vida_max = 100
            timer_rosto_anim = 0
            escudo_ativo = True
            boost_vel_timer = 10
            perfect_dash_timer = 0
        p = MockPlayer()
        self.ui.desenhar_hud(self.surface, p, 1, "The Last of Us", vida_ghost=80)
        # Deve renderizar sem exceções
```

- [ ] **Step 2: Executar teste para verificar falha ou assinatura**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: FAIL se `vida_ghost` não estiver suportado.

- [ ] **Step 3: Implementar o Módulo Esquerdo com Ghost Bar e Chips Luminosos**

No `main.py`, adicionar `self.player_vida_ghost: float = 100.0` no `__init__` e decaimento suave no `atualizar()`. No `ui.py:desenhar_hud`, desenhar a placa chanfrada de status do McLovin, a barra de fundo escura, o preenchimento de ghost bar em laranja/vermelho, a barra principal com gradiente luminoso e linha de reflexo de vidro, além dos chips de escudo/boost.

- [ ] **Step 4: Executar teste para verificar que passa**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add ui.py main.py tests/test_hud_hallmark.py
git commit -m "feat(hud): implementar modulo de heroi com barra segmentada e ghost bar"
```

---

### Task 3: Módulo Central — Distintivo de Universo & Cartucho Dimensional (`ui.py`)

**Files:**
- Modify: `ui.py:530-565`
- Test: `tests/test_hud_hallmark.py`

**Interfaces:**
- Consumes: `id_fase`, `nome_fase`
- Produces: Placa central flutuante `Rect(220, 4, 200, 26)` com brasão da dimensão, paleta temáticas por universo e tipografia com relevo.

- [ ] **Step 1: Escrever teste para o Módulo Central de Dimensão**

```python
    def test_modulo_central_dimensao(self):
        class MockPlayer:
            vida = 100
            vida_max = 100
        self.ui.desenhar_hud(self.surface, MockPlayer(), 2, "God of War")
        # Confere se os 11 universos mapeiam cores temáticas distintas
        for f in range(1, 12):
            cor = self.ui._obter_cor_tema_dimensao(f)
            self.assertIsInstance(cor, tuple)
```

- [ ] **Step 2: Executar teste para verificar que falha**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: FAIL (`AttributeError: 'UI' object has no attribute '_obter_cor_tema_dimensao'`)

- [ ] **Step 3: Implementar `_obter_cor_tema_dimensao` e o Cartucho Central de Dimensão**

Criar o mapeamento cromático temático para cada universo (ex: TLoU = Verde oliva, GoW = Carmesim, Minecraft = Ciano, FNAF = Púrpura, Sonic = Ouro/Azul, Vingadores = Azul cósmico, Slasher = Vermelho sangue, Clube = Cinza asfalto, Toy Story = Dourado, Jurassic = Verde floresta, SF = Amarelo arcade) e renderizar a placa chanfrada centralizada com o nome do universo e badge `DIMENSÃO XX`.

- [ ] **Step 4: Executar teste para verificar que passa**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add ui.py tests/test_hud_hallmark.py
git commit -m "feat(hud): implementar cartucho central de dimensao com cores tematicas"
```

---

### Task 4: Módulo Direito — Display Digital de Hordas & Fragmento Cósmico (`ui.py`)

**Files:**
- Modify: `ui.py:565-620`
- Test: `tests/test_hud_hallmark.py`

**Interfaces:**
- Consumes: `horda_atual`, `total_hordas`, `inimigos_derrotados`, `inimigos_total`, `player.fragmentos`
- Produces: Placa direita flutuante `Rect(450, 4, 184, 26)` com display digital retrô de hordas `[◆][◇][◇]`, caveira de combate `☠ X/Y` e Fragmento Cósmico pulsante `✦ FRAG X/10`.

- [ ] **Step 1: Escrever teste para o Módulo Direito**

```python
    def test_modulo_direito_hordas_e_fragmento(self):
        class MockPlayer:
            vida = 100
            vida_max = 100
            fragmentos = 4
        self.ui.desenhar_hud(self.surface, MockPlayer(), 1, "TLoU", horda_atual=2, total_hordas=3, inimigos_derrotados=5, inimigos_total=15)
        # Renderização segura
```

- [ ] **Step 2: Executar teste para verificar que passa ou valida**

Run: `python -m unittest tests/test_hud_hallmark.py`

- [ ] **Step 3: Implementar Display Digital de LEDs de Hordas e Relíquia Cósmica**

Construir o display arcade direito com losangos de neon para as 3 hordas, ícone de caveira militar para inimigos restantes e contador com ícone luminoso de cristal dimensional para os fragmentos.

- [ ] **Step 4: Executar teste para verificar que passa**

Run: `python -m unittest tests/test_hud_hallmark.py`
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add ui.py tests/test_hud_hallmark.py
git commit -m "feat(hud): implementar display digital de hordas e fragmentos cosmicos"
```

---

### Task 5: Refinamento de Combo Meter e Validação Completa da Suíte

**Files:**
- Modify: `ui.py:620-660`
- Modify: `main.py:4080-4105`
- Test: `tests/test_hud_hallmark.py`

**Interfaces:**
- Consumes: `combo`, `combo_timer`, `combo_rank`
- Produces: Medidor de combo arcade estilizado com placa de neon e barra com partículas de fogo.

- [ ] **Step 1: Escrever teste para combo e maratona no novo HUD**

```python
    def test_combo_e_maratona(self):
        class MockPlayer:
            vida = 100
            vida_max = 100
            fragmentos = 10
        # Testa modo Maratona (id_fase=99) e Combo ativo
        self.ui.desenhar_hud(self.surface, MockPlayer(), 99, "Maratona", combo=8, combo_timer=100)
```

- [ ] **Step 2: Executar teste e validar**

Run: `python -m unittest tests/test_hud_hallmark.py`

- [ ] **Step 3: Ajustar integração no `main.py` e refinamento do combo**

Garantir que `player_vida_ghost` seja passado em `main.py:4080` ao chamar `desenhar_hud`.

- [ ] **Step 4: Executar suíte completa de testes e smoke test**

Run:
```bash
python -m unittest discover -s tests -p "test_*.py"
python tests/smoke_test.py --max-fase 11
```
Expected: Todos os 222+ testes unitários e o smoke test de 11 fases passando com 100% de sucesso.

- [ ] **Step 5: Capturar screenshots visuais e documentar**

Capturar screenshots do novo HUD na Fase 01, Fase 02 e Fase 10, e atualizar `README.md` e `walkthrough.md`.

- [ ] **Step 6: Commit final e Push**

```bash
git add ui.py main.py tests/test_hud_hallmark.py README.md
git commit -m "feat(hallmark): refinar interface e hud do jogo com estetica arcade modular 16-bit"
git push origin main
```
