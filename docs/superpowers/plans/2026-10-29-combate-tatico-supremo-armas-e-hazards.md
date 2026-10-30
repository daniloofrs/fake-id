# Combate Tático 2.0 (Supremo Autoridade Havaiana, Troca de Armas e Hazards em Inimigos) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Adicionar três mecânicas táticas integradas ao combate de *Fake ID*: (1) Troca rápida de armas desbloqueadas em tempo real (`[TAB]`) com estilos de luta distintos, (2) Habilidade Suprema "Autoridade Havaiana" (`[Q]`) carregada por agressividade e *Perfect Dash*, e (3) Interação letal de inimigos arremessados contra armadilhas do cenário (`hazards` / "Acidente de Trabalho").

**Architecture:** Extensão limpa e retrocompatível sobre `Player` (`player.py`), loop de combate de `Jogo` (`main.py`) e sub-row Cyber-Glass do HUD (`ui.py`), preservando intactas as assinaturas públicas exigidas em `INTERFACES.md`. Todos os novos estados possuem valores default seguros e testes determinísticos headless.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, `unittest`

**Spec:** `INTERFACES.md` (Seções 3, 4 e 5) e `PROGRESS.md`

## Global Constraints

- Resolução lógica canônica estrita de `640x360` pixels (`LARGURA_LOGICA = 640`, `ALTURA_LOGICA = 360`).
- `Player.rect` deve permanecer com tamanho físico `(24, 32)` e `Enemy.rect` com `(24, 28)`.
- Nenhuma assinatura existente de `Player` ou `Enemy` documentada em `INTERFACES.md` pode quebrar retrocompatibilidade.
- No Prólogo (`fase_atual == 0`), a Habilidade Suprema permanece bloqueada para não interferir no tutorial do Quarto de Fogell.
- Todos os 277 testes existentes devem continuar passando sem regressões.

## Review Focus

1. **Troca de arma sem itens desbloqueados (Fase 1)**: Pressionar `TAB` quando `player.itens` está vazio não deve levantar `IndexError` nem alterar a arma para um valor inválido; deve retornar `"fake_id"`.
2. **Ativação do Supremo com energia insuficiente ou no Prólogo (`fase_atual == 0`)**: Chamar `ativar_supremo()` com `energia_supremo < 100.0` ou `fase_atual == 0` deve retornar `False` sem consumir a energia acumulada.
3. **Supremo contra Chefe com Escudo Dimensional ativo (`escudo_boss_ativo = True`)**: O Supremo não deve furar o escudo invulnerável de `Shadow McLovin`, respeitando a regra de mecânica da Fase 11.
4. **Dano de Hazard em inimigos por frame (Anti-Insta-Kill)**: Um inimigo arremessado sobre a lava ou espinhos não deve sofrer dano em todos os ticks consecutivos; deve respeitar `ini.cooldown_hazard = 40` frames.
5. **Reset de fase (`reset_fase`)**: Ao reiniciar a fase após morte ou transição, `supremo_timer` deve zerar com segurança mantendo a `arma_equipada` válida para o inventário atual.

---

### Task 1: Troca Tática de Armas (`[TAB]`) e Barra de Energia do Supremo em `player.py`

**Files:**
- Modify: `player.py`
- Test: `tests/test_combate_tatico_supremo.py`

**Interfaces:**
- Consumes: `Player.__init__`, `Player.iniciar_ataque`, `Player.obter_tipo_arma`, `Player.atualizar`, `Player.reset_fase`
- Produces:
  - `Player.energia_supremo: float` (`0.0` a `100.0`)
  - `Player.supremo_timer: int` (`0` a `30`)
  - `Player.arma_equipada: str | None`
  - `Player.obter_armas_disponiveis(self) -> list[str]`
  - `Player.alternar_arma(self) -> str`
  - `Player.ganhar_energia_supremo(self, valor: float) -> float`
  - `Player.ativar_supremo(self) -> bool`

- [ ] **Step 1: Write the failing test**

Criar `tests/test_combate_tatico_supremo.py` testando o ciclo de armas, estilos de golpe por arma e regras de carga/ativação do Supremo (incluindo os casos 1, 2 e 5 do Review Focus):

```python
import os
import unittest
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
import pygame
from player import Player


class TestCombateTaticoSupremo(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_ciclo_troca_armas_e_fallback_sem_itens(self) -> None:
        p = Player(100, 100)
        p.fase_atual = 1
        self.assertEqual(p.obter_armas_disponiveis(), ["fake_id"])
        self.assertEqual(p.alternar_arma(), "fake_id")
        self.assertEqual(p.obter_tipo_arma(), "fake_id")

        p.itens.extend(["Lâmina do Caos", "Picareta de Diamante", "Faca do Michael Myers"])
        self.assertEqual(p.obter_armas_disponiveis(), ["fake_id", "lamina", "picareta", "faca"])
        self.assertEqual(p.alternar_arma(), "lamina")
        self.assertEqual(p.obter_tipo_arma(), "lamina")
        self.assertEqual(p.alternar_arma(), "picareta")
        self.assertEqual(p.obter_tipo_arma(), "picareta")
        self.assertEqual(p.alternar_arma(), "faca")
        self.assertEqual(p.obter_tipo_arma(), "faca")
        self.assertEqual(p.alternar_arma(), "fake_id")

    def test_02_modificadores_estilo_arma_no_ataque(self) -> None:
        p = Player(100, 100)
        p.itens.extend(["Lâmina do Caos", "Picareta de Diamante", "Faca do Michael Myers"])

        p.arma_equipada = "picareta"
        p.iniciar_ataque()
        self.assertTrue(p.golpe_pesado, "Picareta deve aplicar golpe_pesado em qualquer ataque")
        self.assertEqual(p.hitbox_ataque.width, 40)

        p.atacando = False
        p.arma_equipada = "lamina"
        p.iniciar_ataque()
        self.assertEqual(p.hitbox_ataque.width, 56, "Lâmina do Caos deve ter hitbox 56x56")

        p.atacando = False
        p.arma_equipada = "faca"
        p.iniciar_ataque()
        self.assertEqual(p.cooldown_ataque, 8, "Faca equipada deve ter cooldown ultra-rápido de 8 frames")

    def test_03_energia_supremo_carga_bloqueio_prologo_e_reset(self) -> None:
        p = Player(100, 100)
        p.fase_atual = 1
        p.arma_equipada = "fake_id"
        # Fake ID ganha 1.5x de energia
        val = p.ganhar_energia_supremo(20.0)
        self.assertAlmostEqual(val, 30.0)
        self.assertFalse(p.ativar_supremo(), "Não deve ativar com menos de 100 de energia")

        p.ganhar_energia_supremo(100.0)
        self.assertAlmostEqual(p.energia_supremo, 100.0)

        # Bloqueado na Fase 0 (Prólogo)
        p.fase_atual = 0
        self.assertFalse(p.ativar_supremo())
        self.assertAlmostEqual(p.energia_supremo, 100.0)

        # Liberado na Fase 1+
        p.fase_atual = 1
        self.assertTrue(p.ativar_supremo())
        self.assertAlmostEqual(p.energia_supremo, 0.0)
        self.assertEqual(p.supremo_timer, 30)
        self.assertGreaterEqual(p.invulneravel_timer, 60)

        p.reset_fase((120, 120))
        self.assertEqual(p.supremo_timer, 0)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_combate_tatico_supremo.py -v`
Expected: FAIL with `AttributeError: 'Player' object has no attribute 'obter_armas_disponiveis'`

- [ ] **Step 3: Implement weapon switching and Ultimate energy logic in `player.py`**

Em `player.py`:
1. No `__init__`: inicializar `self.arma_equipada: str | None = None`, `self.energia_supremo: float = 0.0`, `self.supremo_timer: int = 0`.
2. Implementar `obter_armas_disponiveis(self) -> list[str]`: começa com `["fake_id"]`; adiciona `"lamina"` se `"Lâmina do Caos"` in `self.itens`, `"picareta"` se `"Picareta de Diamante"` in `self.itens`, `"faca"` se `"Faca do Michael Myers"` in `self.itens`.
3. Implementar `alternar_arma(self) -> str`: obtém `disp = self.obter_armas_disponiveis()`; encontra a arma atual via `self.obter_tipo_arma()`; seleciona a próxima na lista circularmente, salva em `self.arma_equipada` e retorna o valor.
4. Atualizar `obter_tipo_arma(self) -> str`: se `self.arma_equipada` não for `None` e estiver em `self.obter_armas_disponiveis()`, retorna `self.arma_equipada`; caso contrário, mantém o fallback por `fase_atual`.
5. Em `iniciar_ataque(self)` e `_posicionar_hitbox(self)`:
   - Usar `arma_atual = self.obter_tipo_arma()`.
   - `self.golpe_pesado = (self.combo_golpe_atual == 3) or (arma_atual == "picareta") or ("Martelo de Thor" in self.itens)`
   - Se `arma_atual == "faca"`: `self.cooldown_ataque = 8` (mantendo `10` se tiver a faca no inventário mas outra arma equipada, e `22` caso contrário).
   - Em `_posicionar_hitbox(self)`: `tamanho = 56 if (self.obter_tipo_arma() == "lamina" or (self.arma_equipada is None and "Lâmina do Caos" in self.itens)) else 40`.
6. Implementar `ganhar_energia_supremo(self, valor: float) -> float` e `ativar_supremo(self) -> bool`.
7. Em `atualizar(self)`: decrementar `self.supremo_timer` se `> 0`. Em `desenhar(self)`: se `self.supremo_timer > 0`, desenhar anel expansivo dourado/ciano ao redor do jogador. Em `reset_fase(self)`: zerar `self.supremo_timer = 0` e validar `self.arma_equipada`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_combate_tatico_supremo.py -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```powershell
git add player.py tests/test_combate_tatico_supremo.py
git commit -m "feat(player): adiciona troca tatica de armas e barra de energia do supremo"
```

---

### Task 2: Execução do Supremo "Autoridade Havaiana" (`[Q]`), Hazards contra Inimigos e HUD em `main.py`, `ui.py` e `conquistas.py`

**Files:**
- Modify: `main.py`
- Modify: `ui.py`
- Modify: `conquistas.py`
- Test: `tests/test_combate_tatico_supremo.py`

**Interfaces:**
- Consumes: `Player.alternar_arma()`, `Player.ganhar_energia_supremo()`, `Player.ativar_supremo()`, `Enemy.tomar_dano()`
- Produces:
  - `Jogo.executar_supremo_jogador(self) -> bool` em `main.py`
  - `Jogo._processar_hazards_inimigos(self) -> int` em `main.py`
  - Conquista `"autoridade_havaiana"` em `conquistas.CATALOGO_CONQUISTAS`
  - Indicador de Supremo `[SUPREMO: XX%]` / `[SUPREMO: Q]` no HUD Cyber-Glass em `ui.py`

- [ ] **Step 1: Write the failing tests**

Adicionar em `tests/test_combate_tatico_supremo.py` os testes de integração do Supremo na arena (dano AoE, reflexão de projéteis, respeito ao `escudo_boss_ativo` do Review Focus #3) e colisão de inimigos em knockback com `hazards` (incluindo o cooldown anti-insta-kill do Review Focus #4):

```python
    def test_04_execucao_supremo_aoe_reflexao_e_respeito_escudo_boss(self) -> None:
        from main import Jogo
        from enemy import Enemy
        from efeitos import ProjetilInimigo

        jogo = Jogo(usar_audio=False)
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.player.x, jogo.player.y = 320.0, 180.0
        jogo.player.rect.center = (320, 180)
        jogo.player.energia_supremo = 100.0

        ini_perto = Enemy(360, 180, vida=60, vel=0.7, dano=10, tipo="infectado")
        boss_escudo = Enemy(300, 180, vida=200, vel=1.0, dano=20, tipo="shadow_mclovin")
        boss_escudo.escudo_boss_ativo = True
        jogo.inimigos = [ini_perto, boss_escudo]

        proj = ProjetilInimigo(340, 180, -3.0, 0.0, dano=15)
        jogo.projeteis_inimigos = [proj]

        ativou = jogo.executar_supremo_jogador()
        self.assertTrue(ativou)
        self.assertEqual(ini_perto.vida, 15, "Inimigo no raio deve sofrer 45 de dano AoE")
        self.assertGreaterEqual(ini_perto.timer_enfraquecido, 120)
        self.assertEqual(boss_escudo.vida, 200, "Boss com escudo ativo não deve perder vida no Supremo")
        self.assertTrue(proj.refletido, "Projétil inimigo deve ser refletido pelo Supremo")
        self.assertIn("autoridade_havaiana", jogo.conquistas.desbloqueadas)

    def test_05_inimigo_arremessado_em_hazard_sofre_dano_com_cooldown(self) -> None:
        from main import Jogo
        from enemy import Enemy

        jogo = Jogo(usar_audio=False)
        jogo.iniciar_fase(3)
        jogo._dispensar_dialogo_fase()

        jogo.hazards = [{"tipo": "lava", "x": 200, "y": 200, "largura": 40, "altura": 40, "dano": 12, "efeito": "dano_continuo"}]
        ini = Enemy(215, 215, vida=60, vel=0.7, dano=10, tipo="zumbi")
        ini.voando_knockback = True
        jogo.inimigos = [ini]
        pts_antes = jogo.pontos_total_campanha

        atingidos_1 = jogo._processar_hazards_inimigos()
        self.assertEqual(atingidos_1, 1)
        self.assertEqual(ini.vida, 35, "Inimigo arremessado na lava deve sofrer 25 de dano")
        self.assertEqual(jogo.pontos_total_campanha, pts_antes + 300)

        # No frame seguinte imediato, o cooldown_hazard impede segundo dano instantâneo
        atingidos_2 = jogo._processar_hazards_inimigos()
        self.assertEqual(atingidos_2, 0)
        self.assertEqual(ini.vida, 35)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_combate_tatico_supremo.py -v`
Expected: FAIL with `AttributeError: 'Jogo' object has no attribute 'executar_supremo_jogador'`

- [ ] **Step 3: Implement `executar_supremo_jogador`, `_processar_hazards_inimigos`, input bindings, achievement, and HUD chip**

1. Em `conquistas.py`:
   - Adicionar `"autoridade_havaiana"` em `CATALOGO_CONQUISTAS` (sem quebrar a grade da tela de conquistas; na navegação de conquistas usar `len(CATALOGO_CONQUISTAS)`).
2. Em `main.py`:
   - Implementar `executar_supremo_jogador(self) -> bool`:
     - Chama `self.player.ativar_supremo()`. Se `False`, retorna `False`.
     - Dispara som `"subir_nivel"` / `"explosao"`, screenshake (`intensidade=5.0, duracao=12`), hitstop (`4`), desbloqueia `"autoridade_havaiana"`, adiciona texto `"AUTORIDADE HAVAIANA!"` em `(self.player.rect.centerx, self.player.rect.top - 14)`.
     - Para cada `ini` ativo em `self.inimigos` com distância `<= 165.0` px: se `getattr(ini, "escudo_boss_ativo", False)` for `True`, cria faíscas roxas e texto `"BLOQUEADO!"`; caso contrário, calcula vetor `(dx, dy)` do jogador ao inimigo, chama `ini.tomar_dano(45, (dx, dy), self.paredes, golpe_pesado=True)`, define `ini.timer_enfraquecido = max(getattr(ini, "timer_enfraquecido", 0), 120)`, cria faíscas douradas/ciano e chama `self._verificar_morte_inimigo(ini)`.
     - Para cada `proj` ativo e não refletido em `self.projeteis_inimigos`: inverte direção (`-proj.vx * 1.4, -proj.vy * 1.4`) via `proj.refletir(..., multiplicador_dano=2.5)`.
   - Implementar `_processar_hazards_inimigos(self) -> int`:
     - Decrementa `ini.cooldown_hazard` (se `> 0`) para cada inimigo ativo.
     - Para cada `haz` em `self.hazards` com `efeito in ("dano_imediato", "dano_continuo")` e `dano > 0`: cria `hr = pygame.Rect(haz["x"], haz["y"], haz.get("largura", 16), haz.get("altura", 16))`.
     - Para cada `ini` ativo com `(getattr(ini, "voando_knockback", False) or getattr(ini, "tempo_hit", 0) > 0)` e `getattr(ini, "cooldown_hazard", 0) <= 0` que colide com `hr`:
       - Se não estiver com `escudo_boss_ativo`: aplica `ini.tomar_dano(25, (0, 0), self.paredes)`, `ini.cooldown_hazard = 40`, `self.pontos_total_campanha += 300`, adiciona texto `"ACIDENTE DE TRABALHO! +300"`, toca `"hazard"`, cria faíscas na cor do hazard e chama `self._verificar_morte_inimigo(ini)`.
   - Conectar ganhos de energia em `atualizar_fase()`:
     - Acerto melee em inimigo: `self.player.ganhar_energia_supremo(10.0)`
     - *Perfect Dash*: `self.player.ganhar_energia_supremo(25.0)`
     - Reflexão de projétil: `self.player.ganhar_energia_supremo(20.0)`
   - Conectar teclas em `ESTADO_FASE` (`main.py`):
     - `pygame.K_TAB`: chama `arma = self.player.alternar_arma()`, toca `"menu_navegar"`, exibe texto flutuante curto no topo do McLovin com o nome da arma equipada.
     - `pygame.K_q`: chama `self.executar_supremo_jogador()`.
3. Em `ui.py`:
   - Atualizar `_desenhar_slot_arma_cyber_glass` para reconhecer `"fake_id": ("FAKE ID", (255, 215, 0))` além de `lamina`, `picareta`, `teia`, `faca`.
   - Em `desenhar_hud` (sub-row Cyber-Glass, logo após o slot de arma): desenhar o chip de Supremo (`[SUPREMO PRONTO: Q]` piscando em dourado/ciano quando `energia_supremo >= 100.0`, ou `[HYPE: XX%]` com barra de progresso interna quando `0 < energia_supremo < 100`).

- [ ] **Step 4: Run test suite to verify all tests pass**

Run: `python -m unittest tests/test_combate_tatico_supremo.py -v`
Expected: PASS (5 tests)

- [ ] **Step 5: Commit**

```powershell
git add main.py ui.py conquistas.py tests/test_combate_tatico_supremo.py
git commit -m "feat(combate): implementa supremo Autoridade Havaiana, hazards em inimigos e HUD"
```
