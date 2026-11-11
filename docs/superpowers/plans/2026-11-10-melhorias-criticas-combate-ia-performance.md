# Melhorias Críticas de Combate, Input, IA & Performance Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Corrigir os bugs funcionais silenciosos identificados na auditoria com `awesome-gamedev-agent-skills` (Perfect Dash inativo, teclas `J`/`K` e pill HUD `[E]`/`[F]` dessincronizadas, bloqueio do Hadouken do chefe Shadow McLovin, arquétipos sem comportamento nas Fases 4–6, gimmicks duplicados na arena e alocações de `Surface` por frame a 60 FPS), além de aplicar curva perceptual no áudio e cartão de controles na Pausa.

**Architecture:** As correções respeitam estritamente os contratos existentes em `Player`, `Enemy`, `AudioManager`, `UI`, `props.py`, `efeitos.py` e `mascote.py`, mantendo a simulação desacoplada da renderização e preservando 100% de compatibilidade com execuções headless (`SDL_VIDEODRIVER=dummy`) e gamepad. Os testes seguem o padrão `unittest.TestCase` executado via `.venv\Scripts\python.exe -m unittest`.

**Tech Stack:** Python 3.12, `pygame-ce 2.5.8`, `unittest` (headless SDL dummy drivers).

**Spec:** Auditoria técnica de 2026-11-10 guiada pelas skills `pygame-core`, `input-systems`, `game-feel`, `game-ai`, `level-design`, `audio-design`, `game-ui-ux`, `physics-tuning` e `performance-optimization` + `docs/designs/gimmicks_interativos_10_fases.md`.

## Global Constraints

- **Taxa de Quadros & Orçamento de Memória:** Zero alocação recorrente de `pygame.Surface(..., SRCALPHA)` ou geração de partículas dentro de métodos `desenhar()`.
- **Tempo de Run da Banca:** Preservar o ritmo rápido (~25–30s por fase, ~5 min totais nas 11 fases) sem introduzir lentidão ou barreiras extras.
- **Compatibilidade Headless:** Todos os caches de superfície e cálculos de áudio devem funcionar com `SDL_VIDEODRIVER=dummy` e `SDL_AUDIODRIVER=dummy` (sem mixer ou com display headless).
- **Contratos Públicos & Saves:** Atributos `volume_geral`, `volume_bgm`, `volume_sfx` em `AudioManager` continuam armazenando `0.0..1.0` linear para persistência em `save.py`; a curva perceptual aplica-se apenas na saída do mixer.
- **Preservação de Testes:** Todos os 361 testes existentes + os novos testes adicionados por este plano devem passar integralmente antes do merge/conclusão.

## Review Focus

1. Jogador pressiona `ESPAÇO` ou `SHIFT` (ou `J`/`K`) exatamente durante os 2–5 frames de `hitstop`: o comando deve ser enfileirado no input buffer sem ser descartado, executando no primeiro frame livre após o congelamento.
2. Jogador pressiona `SHIFT` ou `K` estando com uma mock/fake teia ou durante movimento diagonal próximo a um inimigo a menos de 50px: o Perfect Dash dispara exatamente 1 vez por dash (não 0 vezes como antes e nem múltiplas vezes no mesmo dash).
3. Shadow McLovin em Fase 2 (`vida <= 50%`) contra jogador estacionado a `120px` (faixa média `70..240px`): deve conseguir alternar entre investida (`telegrafando` -> `dash`) e disparo sombrio (`telegrafando_boss` -> Hadouken) com cooldown decrementado apenas 1 vez por tick.
4. `DetritoFisico` com valores de alpha em transição rápida (`tempo_vida` de 30 até 1) e cores RGB variadas não pode vazar memória infinita no cache de superfícies nem causar erro de blit em `surface` RGB sem canal alfa.
5. `AudioManager.definir_volume_geral()` ou `definir_volume_bgm()` chamado enquanto `ducking_ativo=True` (fala do Codec em curso) deve preservar `ducking_fator` aplicado sobre o ganho perceptual sem dar pico súbito de volume.

---

### Task 1: Input (`J`/`K`), Detecção Real do Perfect Dash, Buffer em Hit-Stop e Pill Dinâmico `[E]`/`[F]`

**Files:**
- Modify: `player.py:82-92, 199-290`
- Modify: `main.py:3895-3997`
- Modify: `ui.py:1664-1675, 3548-3574`
- Test: `tests/test_input_e_perfect_dash.py`

**Interfaces:**
- Produces em `player.py`: `Player.dash_just_started: bool` (definido como `True` em `iniciar_dash()`, consumido no loop de `main.py` e limpo em `reset_fase()`).
- Produces em `ui.py`: `UI._obter_rotulo_fake_id(self, player: Any) -> tuple[str, bool]` (retorna `(texto_pill, pronto)` exibindo `[F: ...]` se `"Teia do Homem-Aranha" in items` ou `[E: ...]` caso contrário).
- Consumes: `player.py` (`buffer_ataque`, `iniciar_dash`, `processar_input`), `efeitos.py` (`hitstop_ativo`).

- [ ] **Step 1: Write the failing test**

Criar `tests/test_input_e_perfect_dash.py`:

```python
from collections import defaultdict
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from main import Jogo
from player import Player
from enemy import Enemy
from ui import UI


class TestInputEPerfectDash(unittest.TestCase):
    def test_teclas_j_e_k_funcionam_para_atacar_e_dash(self) -> None:
        p = Player(100, 100)
        p.processar_input({pygame.K_j: True}, [])
        self.assertTrue(p.atacando, "Tecla J deveria iniciar ataque")

        p2 = Player(100, 100)
        p2.processar_input({pygame.K_k: True}, [])
        self.assertGreater(p2.dash_timer, 0, "Tecla K deveria iniciar dash")
        self.assertTrue(p2.dash_just_started)

    def test_perfect_dash_dispara_no_jogo_quando_inimigo_esta_proximo(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        ini = Enemy(jogo.player.rect.centerx + 30, jogo.player.rect.centery, tipo="infectado")
        jogo.inimigos = [ini]

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_LSHIFT: True})
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertGreater(jogo.player.perfect_dash_timer, 0, "Perfect Dash deve ativar em runtime!")
        self.assertFalse(jogo.player.dash_just_started, "Flag deve ser consumida após um dash")

    def test_buffer_ataque_registrado_durante_hitstop(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.efeitos.aplicar_hitstop(3)
        jogo.player.cooldown_ataque = 5
        jogo.player.atacando = False

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_SPACE: True})
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertGreater(jogo.player.buffer_ataque_timer, 0)

    def test_hud_pill_fake_id_muda_para_f_com_teia(self) -> None:
        ui = UI()
        p = Player(100, 100)
        p.itens = []
        txt_sem_teia, _ = ui._obter_rotulo_fake_id(p)
        self.assertTrue(txt_sem_teia.startswith("[E:"))

        p.itens = ["Teia do Homem-Aranha"]
        txt_com_teia, _ = ui._obter_rotulo_fake_id(p)
        self.assertTrue(txt_com_teia.startswith("[F:"))
        self.assertLessEqual(ui.obter_largura_action_pills(p), 110)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_input_e_perfect_dash.py -v`
Expected: FAIL (teclas J/K ignoradas, `dash_just_started` ausente, Perfect Dash não dispara, hitstop ignora input, `_obter_rotulo_fake_id` ausente).

- [ ] **Step 3: Implement input fixes in `player.py`, `main.py`, and `ui.py`**

1. Em `player.py`:
   - Inicializar `self.dash_just_started: bool = False` em `__init__` e resetar em `reset_fase()`.
   - Em `processar_input()`: incluir `_tecla(pygame.K_k)` na condição de acionamento de dash (`line 206`) e `_tecla(pygame.K_j)` em `quer_atacar` (`line 240`). Atualizar docstring para refletir `ESPAÇO`/`J` e `SHIFT`/`K`.
   - Em `iniciar_dash()`: definir `self.dash_just_started = True`.
2. Em `main.py`:
   - No bloco `if hitstop:` (`line 3895-3897`): manter a simulação pausada por `self.efeitos.atualizar_hitstop()`, mas ainda capturar pressionamento de ataque (`K_SPACE`/`K_j` via leitura segura `[...]` com guarda contra `KeyError`/`IndexError`/`TypeError`, ou gamepad A) para chamar `self.player.buffer_ataque(8)` durante o freeze.
   - Em `main.py:3980`: substituir `if self.player.dash_timer == 12:` por:
     `if getattr(self.player, "dash_just_started", False):`
     `    self.player.dash_just_started = False`
     e rodar a lógica do Perfect Dash.
3. Em `ui.py`:
   - Implementar `_obter_rotulo_fake_id(self, player: Any) -> tuple[str, bool]` que retorna `("[{tecla}: {status}]", pronto)`, usando `tecla = "F"` quando `"Teia do Homem-Aranha" in getattr(player, "itens", [])` e `"E"` caso contrário.
   - Reutilizar `_obter_rotulo_fake_id(player)` em `_desenhar_hud_minimalista` (`ui.py:1665-1668`) e `obter_largura_action_pills` (`ui.py:3561-3564`).

- [ ] **Step 4: Run test and regression check**

Run: `.venv\Scripts\python.exe -m unittest tests/test_input_e_perfect_dash.py tests/test_gamedev_improvements.py tests/test_hud_cyberglass.py tests/test_hud_hallmark.py -v`
Expected: PASS (all green).

- [ ] **Step 5: Commit**

```bash
git add player.py main.py ui.py tests/test_input_e_perfect_dash.py
git commit -m "fix(input): habilitar J/K, ativar Perfect Dash real, buffer em hitstop e pill E/F dinamico"
```

---

### Task 2: Unificação dos Gimmicks de Arena, Hit Único em Gimmicks e Loop com `dt` Real

**Files:**
- Modify: `main.py:934-950, 1363-1441, 3493-3520, 3998-4001, 4470-4482, 5460-5466`
- Modify: `tests/test_eventos_arena_e_mutadores_ccgs.py:26-104`
- Modify: `tests/test_novos_sistemas_e_gameplay.py:162-185`
- Test: `tests/test_gimmicks_unicidade.py`

**Interfaces:**
- Consumes: `props.criar_gimmicks_fase()`, `GimmickInterativo`, `Player.registrar_acerto(alvo)`.
- Produces em `main.py`: `self.ultimo_dt: float` atualizado a cada tick do loop principal (`min(clock.tick(FPS) / 1000.0, 0.05)`); `objetos_arena` mantém apenas `tijolo` (Fase 1) e `capsula_sanctum` (Hordas 2/3) sem duplicar os gimmicks polimórficos das Fases 2–11.

- [ ] **Step 1: Write the failing test**

Criar `tests/test_gimmicks_unicidade.py`:

```python
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from main import Jogo


class TestGimmicksUnicidadeEDT(unittest.TestCase):
    def test_sem_gimmicks_duplicados_nas_fases_2_a_11(self) -> None:
        tipos_legados_duplicados = {
            "runa_gelo", "bloco_tnt", "fliperama_fnaf", "mola",
            "nucleo_stark", "armadilha_urso", "tambor_quimico",
            "lego", "bobina_ingen", "gongo_dojo",
        }
        jogo = Jogo(escala=1)
        for fase in range(2, 12):
            jogo.iniciar_fase(fase)
            self.assertGreater(len(jogo.gimmicks_arena), 0, f"Fase {fase} deve ter gimmicks_arena")
            for obj in jogo.objetos_arena:
                self.assertNotIn(
                    obj.get("tipo"),
                    tipos_legados_duplicados,
                    f"Fase {fase} não deve duplicar gimmick legado '{obj.get('tipo')}' com props.py",
                )

    def test_golpe_melee_em_gimmick_aciona_apenas_uma_vez_por_ataque(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(6)
        jogo.dialogo_fase_ativo = False
        g = jogo.gimmicks_arena[0]

        chamadas = 0
        orig_ao_atingir = g.ao_atingir

        def spy_atingir(*args, **kwargs):
            nonlocal chamadas
            chamadas += 1
            return orig_ao_atingir(*args, **kwargs)

        g.ao_atingir = spy_atingir
        jogo.player.iniciar_ataque()
        jogo.player.hitbox_ataque = g.rect.inflate(10, 10)

        for _ in range(5):
            jogo._atualizar_gimmicks(0.016)

        self.assertEqual(chamadas, 1, "Mesmo ataque melee deve chamar ao_atingir apenas 1 vez por golpe")

    def test_ultimo_dt_armazenado_e_clamped(self) -> None:
        jogo = Jogo(escala=1)
        self.assertTrue(hasattr(jogo, "ultimo_dt"))
        self.assertGreater(jogo.ultimo_dt, 0.0)
        self.assertLessEqual(jogo.ultimo_dt, 0.05)


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_gimmicks_unicidade.py -v`
Expected: FAIL (objetos_arena ainda duplica fases 2–11, `_atualizar_gimmicks` chama `ao_atingir` 5 vezes, `ultimo_dt` não existe).

- [ ] **Step 3: Implement gimmick deduplication, single hit per attack, and clamped `dt`**

1. Em `main.py`:
   - Inicializar `self.ultimo_dt: float = 1.0 / FPS` em `Jogo.__init__`.
   - Em `iniciar_fase()` (`main.py:1370-1440`): manter apenas o bloco `if numero_fase == 1:` com os `tijolo`s chutáveis; remover os blocos `elif numero_fase == 2..11:` que populavam `runa_gelo`, `bloco_tnt`, `fliperama_fnaf`, `mola`, `nucleo_stark`, `armadilha_urso`, `tambor_quimico`, `lego`, `bobina_ingen`, `gongo_dojo` duplicados em `self.objetos_arena`. (Manter suporte de `capsula_sanctum` em `_spawna_horda` e `_atualizar_objetos_arena`).
   - Em `_atualizar_gimmicks(self, dt: float = 0.016)`: ao detectar `g.rect.colliderect(jogador.hitbox_ataque)`, validar antes via `if not hasattr(jogador, "registrar_acerto") or jogador.registrar_acerto(g):` para garantir exatamente 1 impacto por ataque melee por gimmick.
   - Em `Jogo.run()` (`main.py:5462`): capturar `self.ultimo_dt = min(self.relogio.tick(FPS) / 1000.0, 0.05)` e passar `self.ultimo_dt` na chamada `self._atualizar_gimmicks(getattr(self, "ultimo_dt", 0.016))` (`line 4000`).
2. Atualizar os 2 arquivos de testes legados que ainda buscavam os dicts removidos de `objetos_arena`:
   - Em `tests/test_eventos_arena_e_mutadores_ccgs.py`: atualizar `test_01_objetos_interativos_em_todas_as_11_dimensoes` e `test_02_interacao_combate_objetos_arena_tnt_runa_e_armadilha` para validar `jogo.gimmicks_arena` nas fases 2–11 (e `tijolo` na fase 1), testando `GimmickRunaMidgard`, `GimmickBlocoTNT` e `GimmickArmadilhaSlasher`.
   - Em `tests/test_novos_sistemas_e_gameplay.py`: atualizar `test_objetos_arena_fase_05_mola` e `test_objetos_arena_fase_09_lego` para inspecionar e acionar os respectivos objetos em `jogo.gimmicks_arena` (`GimmickMolaRetro`, `GimmickBlocoLego`).

- [ ] **Step 4: Run test and regression check**

Run: `.venv\Scripts\python.exe -m unittest tests/test_gimmicks_unicidade.py tests/test_eventos_arena_e_mutadores_ccgs.py tests/test_novos_sistemas_e_gameplay.py tests/test_gimmicks_lote1.py tests/test_gimmicks_lote2.py tests/test_gimmicks_lote3.py -v`
Expected: PASS (all green).

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_gimmicks_unicidade.py tests/test_eventos_arena_e_mutadores_ccgs.py tests/test_novos_sistemas_e_gameplay.py
git commit -m "refactor(props): remover gimmicks legados duplicados, aplicar hit unico em gimmicks e usar dt clamped"
```

---

### Task 3: Correção da IA do Chefe (`Shadow McLovin`) e Ativação de Arquétipos das Fases 4, 5 e 6

**Files:**
- Modify: `enemy.py:70-85, 340-470`
- Test: `tests/test_ia_chefes_e_arquetipos.py`

**Interfaces:**
- Consumes: `Enemy.atualizar()`, `Enemy.estado_ia`, `Enemy.novos_projeteis`.
- Produces em `Enemy`: `self._boss_alternar_ataque: bool` para alternância justa entre investida e Hadouken em Fase 2 (`vida <= vida_max * 0.5`); arquétipos corretos em `atualizar()` (`foxy` em `eh_rusher`; `buzz_bomber`, `chitauri`, `soldado_thanos` em `eh_shooter`).

- [ ] **Step 1: Write the failing test**

Criar `tests/test_ia_chefes_e_arquetipos.py`:

```python
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from enemy import Enemy


class TestIAChefesEArquetipos(unittest.TestCase):
    def test_shadow_mclovin_fase2_alterna_investida_e_hadouken_sem_duplo_decremento(self) -> None:
        boss = Enemy(220, 100, vida=400, vel=1.25, dano=30, tipo="shadow_mclovin")
        boss.vida = 160  # <= 50% (Modo Fúria)
        alvo = pygame.Rect(100, 100, 24, 32)  # 120px (dentro de 70..240)

        boss.cooldown_especial = 10
        boss.atualizar(alvo, [])
        self.assertEqual(
            boss.cooldown_especial, 9,
            "cooldown_especial deve decrementar apenas 1 por tick, nunca 2x!"
        )

        # Força disparos sucessivos em distância média (120px)
        modos_vistos = set()
        for _ in range(2):
            boss.pos_x = 220.0
            boss.pos_y = 100.0
            boss.rect.topleft = (220, 100)
            boss.estado_ia = "normal"
            boss.cooldown_especial = 1
            boss.atualizar(alvo, [])
            modos_vistos.add(boss.estado_ia)
            # Consome a ação telegrafada até finalizar
            for _ in range(40):
                boss.atualizar(alvo, [])

        self.assertIn("telegrafando", modos_vistos)
        self.assertIn("telegrafando_boss", modos_vistos)

    def test_arquetipos_fases_4_5_6_ativos(self) -> None:
        alvo = pygame.Rect(100, 100, 24, 32)

        chitauri = Enemy(240, 100, tipo="chitauri")
        chitauri.cooldown_especial = 1
        chitauri.atualizar(alvo, [])
        self.assertEqual(chitauri.estado_ia, "telegrafando_tiro")

        buzz = Enemy(240, 100, tipo="buzz_bomber")
        buzz.cooldown_especial = 1
        buzz.atualizar(alvo, [])
        self.assertEqual(buzz.estado_ia, "telegrafando_tiro")

        foxy = Enemy(240, 100, tipo="foxy")
        foxy.cooldown_especial = 1
        foxy.atualizar(alvo, [])
        self.assertEqual(foxy.estado_ia, "telegrafando")


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_ia_chefes_e_arquetipos.py -v`
Expected: FAIL (`telegrafando_boss` nunca ocorre em `dist=120`; `chitauri`, `buzz_bomber` e `foxy` ficam com `estado_ia == "normal"`).

- [ ] **Step 3: Fix Shadow McLovin Phase 2 routing and expand enemy archetypes in `enemy.py`**

1. Em `Enemy.__init__` (`enemy.py:72`): adicionar `self._boss_alternar_ataque: bool = False`.
2. Em `Enemy.atualizar` (`enemy.py:341-343`):
   - `eh_rusher = self.tipo in ("velociraptor", "dilofossauro", "carnotauro_jovem", "robo_pilhas", "stalker_noturno", "foxy")`
   - `eh_shooter = self.tipo in ("soldado_plastico", "chitauri", "soldado_thanos", "buzz_bomber")`
3. Em `Enemy.atualizar` (`enemy.py:388-468`):
   - Separar explicitamente `eh_boss` do bloco `#1 (Rusher)` (`if eh_campeao_rusher:`) para que o chefe use exclusivamente seu bloco tático `#3 (Shadow McLovin Fase 2)`.
   - No bloco `#3` (`if eh_boss and self.vida <= self.vida_max * 0.5:`):
     - Se `estado_ia == "dash"` ou `estado_ia == "telegrafando"`, executar a investida e retornar.
     - Se `estado_ia == "telegrafando_boss"`, preparar/disparar Hadouken sombrio e retornar.
     - Se `estado_ia == "normal"`: decrementar `self.cooldown_especial -= 1` uma única vez por frame; quando `<= 0`, alternar `self._boss_alternar_ataque` (se `70.0 < dist < 240.0` e `self._boss_alternar_ataque`, entrar em `"telegrafando"` com `timer_ia = 15`; caso contrário, entrar em `"telegrafando_boss"` com `timer_ia = 16`) e inverter `self._boss_alternar_ataque`.

- [ ] **Step 4: Run test and regression check**

Run: `.venv\Scripts\python.exe -m unittest tests/test_ia_chefes_e_arquetipos.py tests/test_m3_systems.py tests/test_gamedev_improvements.py -v`
Expected: PASS (all green).

- [ ] **Step 5: Commit**

```bash
git add enemy.py tests/test_ia_chefes_e_arquetipos.py
git commit -m "fix(ai): corrigir alternancia Hadouken/Dash do Shadow McLovin e arquetipos das fases 4-6"
```

---

### Task 4: Cache de Superfícies a 60 FPS e Remoção de Spawn de Partículas no Render Loop

**Files:**
- Modify: `efeitos.py:127-195, 459-475`
- Modify: `mascote.py:11-37, 210-225`
- Modify: `main.py:4465-4475, 4875-4885`
- Test: `tests/test_performance_render_cache.py`

**Interfaces:**
- Produces em `efeitos.py`: `_CACHE_DETRITOS_SURF: dict[tuple, pygame.Surface]` (cache por `(tipo, cor_rgb, alpha_quantizado)`) e `_SOMBRA_DROP_CACHE: pygame.Surface | None`.
- Produces em `mascote.py`: `Mascote._obter_sombra_cache() -> pygame.Surface`.
- Consumes: `efeitos.GerenciadorEfeitos.criar_brasas_fogueira` movido para `atualizar()`.

- [ ] **Step 1: Write the failing test**

Criar `tests/test_performance_render_cache.py`:

```python
import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from efeitos import DetritoFisico, ItemDrop
from mascote import Mascote
from main import Jogo, ESTADO_PAUSA


class TestPerformanceRenderCache(unittest.TestCase):
    def test_detrito_drop_e_mascote_nao_alocam_surface_a_cada_frame(self) -> None:
        surf = pygame.Surface((640, 360))
        d = DetritoFisico(100, 100, 1.0, -1.0, "lego", (220, 40, 40), tempo_vida=100)
        drop = ItemDrop(120, 120, "cerveja")
        pet = Mascote("Mascote do Freddy", 140, 140)

        # Warm-up do cache no primeiro frame
        d.desenhar(surf)
        drop.desenhar(surf)
        pet.desenhar(surf)

        # No segundo frame com mesmo estado visual, zero pygame.Surface deve ser alocada
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no hot loop!")):
            d.desenhar(surf)
            drop.desenhar(surf)
            pet.desenhar(surf)

    def test_fogueira_nao_gera_brasas_enquanto_jogo_pausado(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(7)  # Fase 7 possui hazard tipo 'fogueira'
        jogo.efeitos.particulas.clear()
        jogo.estado = ESTADO_PAUSA

        qtd_antes = len(jogo.efeitos.particulas)
        jogo.desenhar()
        self.assertEqual(
            len(jogo.efeitos.particulas),
            qtd_antes,
            "desenhar() não pode criar novas partículas de brasa quando o jogo está em pausa!",
        )


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_performance_render_cache.py -v`
Expected: FAIL (`AssertionError: Alocação de pygame.Surface no hot loop!` em `DetritoFisico`, `ItemDrop`, `Mascote`; e `desenhar()` cria brasas mesmo em `ESTADO_PAUSA`).

- [ ] **Step 3: Implement surface caches and move fogueira ember spawn out of draw()**

1. Em `efeitos.py`:
   - Criar cache modular `_CACHE_DETRITOS_SURF: dict[tuple[str, tuple[int, int, int], int], pygame.Surface] = {}` (com teto seguro de 256 entradas — limpando quando atingir o limite para evitar crescimento ilimitado) e função/método auxiliar em `DetritoFisico` que quantiza `alpha` em degraus (`255` se `>= 30` ticks restantes, ou `(alpha // 32) * 32`). Reutilizar a superfície pré-desenhada `SRCALPHA` de 8×8 px em `DetritoFisico.desenhar()`.
   - Criar cache `_SOMBRA_DROP_CACHE: pygame.Surface | None = None` em módulo/classe para `ItemDrop.desenhar()`, eliminando a alocação de `pygame.Surface((12, 4), pygame.SRCALPHA)` por frame.
2. Em `mascote.py`:
   - Criar cache estático/de classe `_sombra_padrao: pygame.Surface | None = None` em `Mascote` e reutilizar em `Mascote.desenhar()` (`mascote.py:212`).
3. Em `main.py`:
   - Remover `self.efeitos.criar_brasas_fogueira(hr.centerx, hr.centery - 4)` de dentro de `desenhar_cenario_e_entidades()` (`main.py:4881`).
   - Adicionar geração de brasas no passo lógico de atualização de hazards/clima dentro de `atualizar()` (`main.py` quando `estado == ESTADO_FASE`, percorrendo `self.hazards` com `tipo == "fogueira"`).

- [ ] **Step 4: Run test and regression check**

Run: `.venv\Scripts\python.exe -m unittest tests/test_performance_render_cache.py tests/test_prologo_e_detritos.py tests/test_bloco_a.py -v`
Expected: PASS (all green).

- [ ] **Step 5: Commit**

```bash
git add efeitos.py mascote.py main.py tests/test_performance_render_cache.py
git commit -m "perf(render): cachear superficies de detritos/sombras a 60fps e mover brasas para atualizar"
```

---

### Task 5: Curva Logarítmica de Áudio, Preservação de Ducking nos Sliders e Guia de Controles na Pausa

**Files:**
- Modify: `audio.py:889-922, 950-996`
- Modify: `ui.py:3458-3547`
- Test: `tests/test_audio_mixer_e_pausa_controles.py`

**Interfaces:**
- Produces em `audio.py`: `AudioManager._ganho_perceptual(vol: float) -> float` (`vol_clamped ** 2`), `AudioManager._aplicar_volume_bgm() -> None` (aplica `_ganho_perceptual(volume_bgm) * _ganho_perceptual(volume_geral) * ducking_fator`).
- Produces em `ui.py`: faixa compacta de lembrete de atalhos de combate no rodapé de `desenhar_pausa()` (`ESPAÇO/J: Golpe • SHIFT/K: Dash • TAB: Arma • E/F: Teia/ID • Q: Supremo`) sem colidir com os botões existentes.

- [ ] **Step 1: Write the failing test**

Criar `tests/test_audio_mixer_e_pausa_controles.py`:

```python
import os
import unittest
from unittest.mock import MagicMock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from audio import AudioManager
from ui import UI, LARGURA, ALTURA


class TestAudioMixerEPausaControles(unittest.TestCase):
    def test_curva_perceptual_nao_linear_e_preservacao_de_ducking(self) -> None:
        am = AudioManager()
        am.disponivel = True
        mock_canal = MagicMock()
        am.canal_bgm = mock_canal

        # Slider em 0.5 deve produzir ganho perceptual ~0.25 (e não 0.5 linear)
        self.assertAlmostEqual(am._ganho_perceptual(0.5), 0.25, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(1.0), 1.0, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(0.0), 0.0, places=4)

        # Preservação do ducking ao mexer nos sliders durante fala do Codec
        am.definir_volume_geral(1.0)
        am.definir_volume_bgm(1.0)
        am.duck_bgm(True, fator=0.50)
        mock_canal.set_volume.reset_mock()

        am.definir_volume_geral(0.5)  # ganho perceptual = 0.25; com ducking 0.50 -> 0.125
        self.assertEqual(am.volume_geral, 0.5)
        chamado_vol = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol, 0.125, places=3)

    def test_pausa_renderiza_com_lembrete_de_controles_sem_erro(self) -> None:
        ui = UI()
        surf = pygame.Surface((LARGURA, ALTURA))
        ui.desenhar_pausa(surf, opcao_sel=0, fase_id=2, fase_nome="God of War", tick=10)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))


if __name__ == "__main__":
    unittest.main()
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_audio_mixer_e_pausa_controles.py -v`
Expected: FAIL (`AttributeError: 'AudioManager' object has no attribute '_ganho_perceptual'`).

- [ ] **Step 3: Implement perceptual audio curve, non-destructive ducking, and pause controls hint**

1. Em `audio.py`:
   - Implementar `@staticmethod def _ganho_perceptual(vol: float) -> float`: clamp `[0.0, 1.0]` e retornar `v * v` (conforme `audio-design`).
   - Implementar `def _aplicar_volume_bgm(self) -> None`: se `self.disponivel and self.canal_bgm`, aplicar `self._ganho_perceptual(self.volume_bgm) * self._ganho_perceptual(self.volume_geral) * self.ducking_fator`.
   - Usar `_aplicar_volume_bgm()` dentro de `duck_bgm()`, `definir_volume_geral()`, `definir_volume_bgm()`, e usar `_ganho_perceptual()` ao setar volume de trilha em `tocar_bgm()`, `tocar_arquivo_som()` e SFX em `tocar()` (mantendo `self.volume_geral`, `self.volume_bgm`, `self.volume_sfx` intactos como floats lineares `0.0..1.0`).
2. Em `ui.py`:
   - Em `desenhar_pausa()` (`ui.py:3459`): expandir `h_modal` de `216` para `232` (ainda bem centralizado dentro da altura `360`), manter `y_botoes` e inserir uma linha compacta acima do rodapé exibindo `"Combate: [ESPAÇO/J] Golpe • [SHIFT/K] Dash • [TAB] Arma • [E/F] Teia/ID • [Q] Supremo"` com `self.fonte_pequena`.

- [ ] **Step 4: Run test and full test suite**

Run: `.venv\Scripts\python.exe -m unittest tests/test_audio_mixer_e_pausa_controles.py tests/test_audio_calmo.py tests/test_todos_os_sons.py tests/test_pause_e_healthbar.py -v`
Expected: PASS, followed by full test suite:
Run: `.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"`
Expected: `OK` (374 tests passing: 361 existentes + 13 novos, 0 failures).

- [ ] **Step 5: Commit & Finalize**

```bash
git add audio.py ui.py tests/test_audio_mixer_e_pausa_controles.py
git commit -m "feat(audio-ux): aplicar curva perceptual de ganho, preservar ducking e exibir atalhos na pausa"
```
