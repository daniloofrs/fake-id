# Correção do Portal e Escala no Prólogo (Fase 0) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Corrigir a posição inacessível do portal do Dr. Estranho no Quarto de Fogell (que ficava sobre o monitor do computador e dentro da parede sólida da escrivaninha) e ajustar a escala visual do McLovin e da Caixa de Treino na Fase 0 para harmonizar com a proporção close-up do quarto 16-bit.

**Architecture:** Atualizaremos os dados declarativos de `levels/level_00.py` (em coordenadas base `320x180`, escaladas `2.0x` por `carregar_dados_fase` para `640x360`) para posicionar o portal (`objetivo`) no centro do tapete circular do quarto (`(344, 236)` em `640x360`), totalmente livre das paredes. Em `player.py` e `enemy.py`, aplicaremos um multiplicador de escala visual indoor (`ESCALA_QUARTO_PROLOGO = 1.85`) exclusivamente quando `fase_atual == 0` (elevando o McLovin de `44px` para `~81px` e a `caixa_treino` de `42px` para `56px`), preservando intacto o `self.rect` físico (`24x32`) exigido por `INTERFACES.md`.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, `unittest`.

**Spec:** `levels/SCHEMA.md`, `INTERFACES.md`.

## Global Constraints

- Resolução lógica canônica: `640x360` (`levels/level_XX.py` declara coordenadas em base `320x180` que `carregar_dados_fase()` multiplica por `2`).
- `levels/level_00.py` deve conter apenas dados declarativos puros conforme `levels/SCHEMA.md`.
- `Player.rect` deve permanecer `(24, 32)` e `Enemy.rect` deve permanecer `(24, 28)` conforme `INTERFACES.md`.
- Todos os 275 testes existentes devem continuar passando.

## Review Focus

- `objetivo` (`fragmento_rect`) na Fase 0 colidindo com alguma parede de `paredes`: o jogador ficaria impedido de entrar no portal após quebrar a caixa de treino.
- `spawn_jogador` ou `caixa_treino` na Fase 0 colidindo com `paredes` ou sobrepondo o portal central.
- `Player.escala_x` / `Player.escala_y` durante squash/stretch de dano ou ataque na Fase 0: o fator indoor (`1.85`) deve multiplicar `self.escala_x` e `self.escala_y` sem sobrescrever o efeito de squash/stretch.
- `Player.fase_atual` ao avançar da Fase 0 para a Fase 1: o jogador deve voltar imediatamente à escala `1.0x` (`44px` de altura) nas arenas das Fases 1 a 11.
- Sombra nos pés e arco de ataque (`_desenhar_golpe`) na Fase 0: devem acompanhar a escala `1.85x` para não parecerem minúsculos sob o sprite ampliado.

---

### Task 1: Reposicionar Portal, Spawn, Caixa de Treino e Colisões na Fase 0

**Files:**
- Modify: `levels/level_00.py:7-55`
- Test: `tests/test_prologo_e_detritos.py`

**Interfaces:**
- Consumes: `main.carregar_dados_fase(0) -> dict`
- Produces: `levels.level_00.LEVEL_DATA` com `objetivo`, `spawn_jogador`, `inimigos` e `paredes` livres de sobreposição.

- [ ] **Step 1: Write the failing test in `tests/test_prologo_e_detritos.py`**

```python
    def test_09_portal_prologo_fora_das_paredes_e_no_chao(self):
        """Garante que o portal (objetivo), spawn e caixa de treino na Fase 0 não colidem com paredes e ficam no chão."""
        dados = carregar_dados_fase(0)
        paredes = [pygame.Rect(*p) for p in dados["paredes"]]

        obj = dados["objetivo"]
        rect_portal = pygame.Rect(obj["x"], obj["y"], obj["largura"], obj["altura"])
        # O portal deve ficar no chão central (tapete, y >= 200 em 640x360), nunca em cima da mesa/computador
        self.assertGreaterEqual(rect_portal.centery, 200)
        for p in paredes:
            self.assertFalse(rect_portal.colliderect(p), f"Portal {rect_portal} colide com a parede {p}")

        sx, sy = dados["spawn_jogador"]
        rect_player = pygame.Rect(0, 0, 24, 32)
        rect_player.center = (sx, sy)
        for p in paredes:
            self.assertFalse(rect_player.colliderect(p), f"Spawn do jogador {rect_player} colide com a parede {p}")
        self.assertFalse(rect_player.colliderect(rect_portal), "Spawn do jogador não deve sobrepor o portal")

        for ini in dados["inimigos"]:
            rect_ini = pygame.Rect(0, 0, 24, 28)
            rect_ini.center = (ini["x"], ini["y"])
            for p in paredes:
                self.assertFalse(rect_ini.colliderect(p), f"Inimigo {rect_ini} colide com a parede {p}")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_prologo_e_detritos.TestPrologoEDetritos.test_09_portal_prologo_fora_das_paredes_e_no_chao -v`
Expected: FAIL (`AssertionError: 130 not greater than or equal to 200` / colisão com a parede da escrivaninha).

- [ ] **Step 3: Update `levels/level_00.py` coordinates**

Atualizar `levels/level_00.py` (em coordenadas base `320x180`):
- `INIMIGOS_PROLOGO[0]`: `"x": 238, "y": 124` (`(476, 248)` em `640x360`, à direita do tapete).
- `paredes`:
  - `(0, 0, 320, 16)` (borda superior)
  - `(0, 172, 320, 8)` (borda inferior)
  - `(0, 0, 8, 180)` (borda esquerda)
  - `(312, 0, 8, 180)` (borda direita)
  - `(74, 20, 90, 53)` (cama de solteiro)
  - `(189, 20, 50, 48)` (escrivaninha do computador)
  - `(240, 16, 43, 52)` (guarda-roupa)
  - `(6, 98, 44, 74)` (estante de quadrinhos)
- `spawn_jogador`: `(112, 124)` (`(224, 248)` em `640x360`, à esquerda do tapete).
- `objetivo`: `{"tipo": "coletar_fragmento", "x": 164, "y": 110, "largura": 16, "altura": 16, "cor": (255, 215, 0), "nome": "Portal Dimensional (Saída do Quarto)"}` (centro `(344, 236)` em `640x360`, exatamente no centro do tapete circular azul).

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests.test_prologo_e_detritos.TestPrologoEDetritos.test_09_portal_prologo_fora_das_paredes_e_no_chao -v`
Expected: PASS (`OK`)

- [ ] **Step 5: Commit**

```powershell
git add levels/level_00.py tests/test_prologo_e_detritos.py
git commit -m "fix(prologo): reposiciona portal no tapete central fora da escrivaninha e ajusta colisoes da Fase 0"
```

---

### Task 2: Ajustar Escala Visual do Personagem e da Caixa de Treino na Fase 0

**Files:**
- Modify: `player.py:14-18,100-107,611-653,731-765`
- Modify: `enemy.py:54-60`
- Test: `tests/test_prologo_e_detritos.py`

**Interfaces:**
- Consumes: `Player.fase_atual: int` (definido por `Jogo.iniciar_fase(numero_fase)`)
- Produces:
  - `player.ESCALA_QUARTO_PROLOGO: float = 1.85`
  - `Player.obter_escala_visual(self) -> tuple[float, float]` retornando `(self.escala_x * f, self.escala_y * f)` onde `f = ESCALA_QUARTO_PROLOGO` se `self.fase_atual == 0` senão `1.0`.
  - `Enemy.__init__` carregando `alt_sp = 56` quando `tipo == "caixa_treino"`.

- [ ] **Step 1: Write the failing test in `tests/test_prologo_e_detritos.py`**

```python
    def test_10_escala_visual_personagem_e_caixa_no_quarto_fase_0(self):
        """Valida que o McLovin e a Caixa de Treino usam escala ampliada compatível com o quarto na Fase 0 e 1.0x nas demais."""
        jogo = Jogo()
        jogo.iniciar_fase(0)
        ex, ey = jogo.player.obter_escala_visual()
        self.assertAlmostEqual(ex, 1.85, places=2)
        self.assertAlmostEqual(ey, 1.85, places=2)
        self.assertEqual(jogo.player.rect.size, (24, 32))

        # Caixa de treino deve ter sprite ampliado (56px) para o quarto
        self.assertEqual(len(jogo.inimigos), 1)
        caixa = jogo.inimigos[0]
        self.assertEqual(caixa.tipo, "caixa_treino")
        if caixa.sprite is not None:
            self.assertEqual(caixa.sprite.get_height(), 56)

        # Ao avançar para a Fase 1, a escala visual do jogador deve voltar ao padrão 1.0x
        jogo.iniciar_fase(1)
        ex1, ey1 = jogo.player.obter_escala_visual()
        self.assertAlmostEqual(ex1, 1.0, places=2)
        self.assertAlmostEqual(ey1, 1.0, places=2)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests.test_prologo_e_detritos.TestPrologoEDetritos.test_10_escala_visual_personagem_e_caixa_no_quarto_fase_0 -v`
Expected: FAIL (`AttributeError: 'Player' object has no attribute 'obter_escala_visual'`)

- [ ] **Step 3: Implement `Player.obter_escala_visual()` in `player.py` and crate height in `enemy.py`**

Em `player.py`:
- Definir constante `ESCALA_QUARTO_PROLOGO = 1.85`.
- Adicionar método `obter_escala_visual(self) -> tuple[float, float]`: multiplica `(self.escala_x, self.escala_y)` por `ESCALA_QUARTO_PROLOGO` quando `getattr(self, "fase_atual", 1) == 0`, caso contrário por `1.0`.
- Em `Player.desenhar(self, surface: pygame.Surface)`:
  - Escalar a sombra nos pés proporcionalmente quando `fase_atual == 0`.
  - Usar `sx, sy = self.obter_escala_visual()` ao dimensionar `img` e as `sombras_dash`.
- Em `Player._desenhar_golpe(self, surface: pygame.Surface)`:
  - Multiplicar `raio` por `ESCALA_QUARTO_PROLOGO` quando `getattr(self, "fase_atual", 1) == 0` para que o arco de soco acompanhe o tamanho do personagem no quarto.

Em `enemy.py`:
- Na linha 54 (`Enemy.__init__`), definir `alt_sp = 54 if tipo == "shadow_mclovin" else (56 if tipo == "caixa_treino" else ALTURA_SPRITE)`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_prologo_e_detritos.py -v`
Expected: PASS (`Ran 10 tests ... OK`)

- [ ] **Step 5: Commit**

```powershell
git add player.py enemy.py tests/test_prologo_e_detritos.py
git commit -m "fix(prologo): ajusta escala visual do McLovin e caixa de treino para proporcao indoor na Fase 0"
```
