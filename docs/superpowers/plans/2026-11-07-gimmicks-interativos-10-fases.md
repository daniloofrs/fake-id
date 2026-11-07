# Gimmicks Interativos Polimórficos (10 Fases em 5 Minutos) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar a arquitetura polimórfica de `GimmickInterativo` em `props.py` com 1 mecânica tática de alta letalidade para cada uma das 10 dimensões canônicas (+ boss da fase 11), permitindo zerar o jogo ao vivo na banca acadêmica em ~5 minutos (~30s por fase).

**Architecture:** A classe base abstrata/concreta `GimmickInterativo(pygame.sprite.Sprite)` em `props.py` padroniza o ciclo de vida, detecção de golpes, recarga e efeitos sonoros/partículas. Cada dimensão herda uma subclasse especializada que aplica dano massivo em área quando atingida pelo jogador (tiros, dash ou melee). Em `main.py`, substituímos o acoplamento procedural de ~180 linhas por uma iteração polimórfica direta em `self.gimmicks_arena`.

**Tech Stack:** Python 3.10+, Pygame 2.x, unittest / pytest (modo headless com `SDL_VIDEODRIVER=dummy`).

**Spec:** `docs/designs/gimmicks_interativos_10_fases.md`

## Global Constraints

- **Orçamento Temporal:** Cada fase deve ser vencível em 25 a 30 segundos utilizando o gimmick da arena como multiplicador de força.
- **Taxa de Quadros:** 60 FPS cravados em resolução 640x360 sem alocações de memória ou instanciacões de novos objetos no loop `atualizar()`.
- **Zero Teclas Extras:** Ativação 100% orgânica através dos verbos existentes do jogador (tiro, golpe melee, dash ou colisão física).
- **Preservação de Testes:** Manter 100% dos 327 testes unitários existentes passando e adicionar testes para cada gimmick, superando 345 testes verdes.
- **Fail-Safe Anti-Softlock:** A fase permanece 100% vencível caso os gimmicks sejam ignorados ou destruídos.

## Review Focus

1. Projétil do jogador atinge o gimmick: deve acionar `ao_atingir()` consumindo o projétil apenas se configurado, sem gerar divisão por zero no vetor normal.
2. Inimigo colide com o gimmick ativo: cálculo de distância euclidiana/AABB sem lançar exceções se a lista de inimigos estiver vazia ou com entidade morta.
3. Cooldown de recarga: timer decrementado via delta time (`dt`) estável sem travar em estado de transição caso o FPS oscile.
4. Destruição do gimmick ou saída de limites: remoção limpa do sprite group sem deixar referências soltas em `main.py`.
5. Compatibilidade headless: todos os novos sprites e animações devem carregar via mock/fallback quando `pygame.display.get_surface()` for `None`.

---

### Task 1: Classe Base `GimmickInterativo` e Fábrica em `props.py`

**Files:**
- Modify: `props.py`
- Test: `tests/test_gimmick_base.py`

**Interfaces:**
- Consumes: `props.PropDestrutivel`, `efeitos.GerenciadorEfeitos`, `audio.GerenciadorAudio`
- Produces: `class GimmickInterativo(pygame.sprite.Sprite)`, `criar_gimmicks_fase(fase: int, limites_arena: pygame.Rect) -> list[GimmickInterativo]`

- [ ] **Step 1: Escrever teste de unidade para a classe base `GimmickInterativo` e fábrica**

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickInterativo, criar_gimmicks_fase

class TestGimmickBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_gimmick_base_instancia_e_cooldown(self):
        g = GimmickInterativo(100.0, 100.0, 32, 32, fase=1, tempo_recarga=2.0)
        self.assertEqual(g.fase, 1)
        self.assertTrue(g.pronto)
        self.assertEqual(g.timer_recarga, 0.0)
        
        # Teste de acionamento
        acionou = g.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertFalse(g.pronto)
        self.assertEqual(g.timer_recarga, 2.0)

    def test_fabrica_retorna_lista_para_todas_as_fases(self):
        arena = pygame.Rect(32, 32, 576, 296)
        for fase in range(1, 12):
            gimmicks = criar_gimmicks_fase(fase, arena)
            self.assertIsInstance(gimmicks, list)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `pytest tests/test_gimmick_base.py -v`
Expected: FAIL com `ImportError: cannot import name 'GimmickInterativo' from 'props'`

- [ ] **Step 3: Implementar `GimmickInterativo` e `criar_gimmicks_fase` em `props.py`**

Adicionar a classe `GimmickInterativo(pygame.sprite.Sprite)` com propriedades de posição `x, y`, `rect`, `tempo_recarga`, `timer_recarga`, métodos `ao_atingir()`, `ao_colidir_jogador()`, `atualizar(dt, jogador, inimigos, paredes, efeitos, audio)` e `desenhar(surface, tick)`. Implementar `criar_gimmicks_fase(fase, limites_arena)`.

- [ ] **Step 4: Executar teste para verificar aprovação**

Run: `pytest tests/test_gimmick_base.py -v`
Expected: PASS (2 tests passed)

- [ ] **Step 5: Commit**

```bash
git add props.py tests/test_gimmick_base.py
git commit -m "feat(props): implementar classe base GimmickInterativo e fabrica polimorfica"
```

---

### Task 2: Gimmicks das Fases Iniciais (Fases 1, 2 e 3 - TLOU, GoW, Minecraft)

**Files:**
- Modify: `props.py`
- Test: `tests/test_gimmicks_lote1.py`

**Interfaces:**
- Consumes: `GimmickInterativo` de `props.py`
- Produces: `GimmickEsporosTLOU` (Fase 1), `GimmickRunaMidgard` (Fase 2), `GimmickBlocoTNT` (Fase 3)

- [ ] **Step 1: Escrever teste de unidade para o Lote 1 de Gimmicks**

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickEsporosTLOU, GimmickRunaMidgard, GimmickBlocoTNT

class MockEnemy:
    def __init__(self, x, y, vida=100):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(x - 12, y - 12, 24, 24)
        self.vida = vida
        self.stagger_timer = 0
        self.congelado = False

    def tomar_dano(self, dano):
        self.vida -= dano
        return self.vida <= 0

class TestGimmicksLote1(unittest.TestCase):
    def test_esporos_tlou_atinge_inimigos_em_area(self):
        esporo = GimmickEsporosTLOU(150, 150)
        inimigo = MockEnemy(160, 150, vida=50)
        esporo.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        esporo.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertLess(inimigo.vida, 50)

    def test_runa_midgard_congela_em_raio_72px(self):
        runa = GimmickRunaMidgard(200, 200)
        inimigo = MockEnemy(220, 200)
        runa.ao_atingir(dano=15, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        runa.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertTrue(inimigo.congelado or inimigo.stagger_timer > 0)

    def test_tnt_minecraft_empurravel_e_detona(self):
        tnt = GimmickBlocoTNT(300, 300)
        tnt.empurrar(vetor=(1, 0), forca=8.0)
        self.assertGreater(tnt.vx, 0)
        tnt.ao_atingir(dano=1, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(tnt.pavio_aceso)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `pytest tests/test_gimmicks_lote1.py -v`
Expected: FAIL com `ImportError`

- [ ] **Step 3: Implementar `GimmickEsporosTLOU`, `GimmickRunaMidgard` e `GimmickBlocoTNT` em `props.py`**

Configurar nuvem tóxica de esporos com raio 65px (Fase 1), onda criogênica de raio 72px (Fase 2) e bloco empurrável de TNT com pavio de 35 ticks e raio explosivo de 76px (Fase 3). Conectar na fábrica `criar_gimmicks_fase(fase, limites_arena)`.

- [ ] **Step 4: Executar teste para verificar aprovação**

Run: `pytest tests/test_gimmicks_lote1.py -v`
Expected: PASS (3 tests passed)

- [ ] **Step 5: Commit**

```bash
git add props.py tests/test_gimmicks_lote1.py
git commit -m "feat(props): implementar gimmicks das fases 1, 2 e 3 (TLOU, GoW, Minecraft)"
```

---

### Task 3: Gimmicks das Fases Intermediárias (Fases 4, 5, 6 e 7 - FNAF, Sonic, Vingadores, Halloween)

**Files:**
- Modify: `props.py`
- Test: `tests/test_gimmicks_lote2.py`

**Interfaces:**
- Consumes: `GimmickInterativo` de `props.py`
- Produces: `GimmickFliperamaFNAF` (Fase 4), `GimmickMolaRetro` (Fase 5), `GimmickReatorStark` (Fase 6), `GimmickArmadilhaSlasher` (Fase 7)

- [ ] **Step 1: Escrever teste de unidade para o Lote 2 de Gimmicks**

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickFliperamaFNAF, GimmickMolaRetro, GimmickReatorStark, GimmickArmadilhaSlasher

class MockPlayer:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(x - 10, y - 10, 20, 20)
        self.vx, self.vy = 0.0, 0.0
        self.invulneravel_timer = 0

class TestGimmicksLote2(unittest.TestCase):
    def test_fliperama_fnaf_atrai_e_eletrocuta(self):
        flip = GimmickFliperamaFNAF(200, 200)
        flip.ao_atingir(dano=5, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(flip.arco_ativo)

    def test_mola_retro_sonic_arremessa_jogador(self):
        mola = GimmickMolaRetro(100, 100, direcao=(1, 0))
        jogador = MockPlayer(100, 100)
        mola.ao_colidir_jogador(jogador, efeitos=None, audio=None)
        self.assertGreater(jogador.vx, 5.0)
        self.assertGreater(jogador.invulneravel_timer, 0)

    def test_reator_stark_pulso_repulsor(self):
        reator = GimmickReatorStark(250, 250)
        reator.ao_atingir(dano=10, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(reator.pulso_ativo)

    def test_armadilha_slasher_prende_inimigo(self):
        armadilha = GimmickArmadilhaSlasher(180, 180)
        self.assertTrue(armadilha.armada)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `pytest tests/test_gimmicks_lote2.py -v`
Expected: FAIL com `ImportError`

- [ ] **Step 3: Implementar subclasses do Lote 2 em `props.py`**

Adicionar gabinete magnético Fazbear (Fase 4), mola de impulso com aceleração x3 (Fase 5), reator Stark repulsor (Fase 6) e armadilha de urso com paralisia de 65 ticks (Fase 7). Conectar na fábrica `criar_gimmicks_fase()`.

- [ ] **Step 4: Executar teste para verificar aprovação**

Run: `pytest tests/test_gimmicks_lote2.py -v`
Expected: PASS (4 tests passed)

- [ ] **Step 5: Commit**

```bash
git add props.py tests/test_gimmicks_lote2.py
git commit -m "feat(props): implementar gimmicks das fases 4 a 7 (FNAF, Sonic, Stark, Slasher)"
```

---

### Task 4: Gimmicks das Fases Finais (Fases 8, 9, 10 e 11 - Clube da Luta, Toy Story, Jurassic Park, Street Fighter)

**Files:**
- Modify: `props.py`
- Test: `tests/test_gimmicks_lote3.py`

**Interfaces:**
- Consumes: `GimmickInterativo` de `props.py`
- Produces: `GimmickTamborQuimico` (Fase 8), `GimmickBlocoLego` (Fase 9), `GimmickBobinaInGen` (Fase 10), `GimmickGongoDojo` (Fase 11)

- [ ] **Step 1: Escrever teste de unidade para o Lote 3 de Gimmicks**

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickTamborQuimico, GimmickBlocoLego, GimmickBobinaInGen, GimmickGongoDojo

class TestGimmicksLote3(unittest.TestCase):
    def test_tambor_quimico_lixivia_espalha_poca(self):
        tambor = GimmickTamborQuimico(150, 150)
        tambor.ao_atingir(dano=20, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(tambor.poca_ativa)

    def test_bloco_lego_estilhaca_em_solo(self):
        lego = GimmickBlocoLego(200, 200)
        lego.ao_atingir(dano=30, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(lego.destruido)
        self.assertGreater(len(lego.estilhacos), 0)

    def test_bobina_ingen_jurassic_alta_tensao(self):
        bobina = GimmickBobinaInGen(300, 300)
        bobina.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(bobina.eletrizada)

    def test_gongo_dojo_street_fighter_onda_sonica(self):
        gongo = GimmickGongoDojo(320, 180)
        gongo.ao_atingir(dano=15, vetor=(0, -1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(gongo.onda_ativa)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `pytest tests/test_gimmicks_lote3.py -v`
Expected: FAIL com `ImportError`

- [ ] **Step 3: Implementar subclasses do Lote 3 em `props.py`**

Adicionar tambor cáustico de lixívia (Fase 8), barricada lego estilhaçável (Fase 9), bobina de alta tensão InGen (Fase 10) e gongo sônico do dojo (Fase 11). Atualizar `criar_gimmicks_fase()`.

- [ ] **Step 4: Executar teste para verificar aprovação**

Run: `pytest tests/test_gimmicks_lote3.py -v`
Expected: PASS (4 tests passed)

- [ ] **Step 5: Commit**

```bash
git add props.py tests/test_gimmicks_lote3.py
git commit -m "feat(props): implementar gimmicks das fases 8 a 11 (Clube da Luta, Lego, Jurassic, Street Fighter)"
```

---

### Task 5: Despacho Polimórfico em `main.py` e Calibração de Ritmo (30s / Fase)

**Files:**
- Modify: `main.py`
- Test: `tests/test_integracao_gimmicks_main.py`

**Interfaces:**
- Consumes: `criar_gimmicks_fase` de `props.py`
- Produces: `self.gimmicks_arena: list[GimmickInterativo]` gerenciada e atualizada polimorficamente no loop de combate

- [ ] **Step 1: Escrever teste de integração para o loop de combate com gimmicks em `main.py`**

```python
import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from main import Game

class TestIntegracaoGimmicksMain(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.jogo = Game()

    def tearDown(self):
        pygame.quit()

    def test_fase_instancia_gimmicks_polimorficos(self):
        self.jogo.carregar_fase(1)
        self.assertTrue(hasattr(self.jogo, "gimmicks_arena"))
        self.assertGreater(len(self.jogo.gimmicks_arena), 0)
        for g in self.jogo.gimmicks_arena:
            self.assertEqual(g.fase, 1)

    def test_tiro_jogador_aciona_gimmick(self):
        self.jogo.carregar_fase(3) # Minecraft TNT
        tnt = self.jogo.gimmicks_arena[0]
        # Simula projétil atingindo o rect do gimmick
        self.jogo.processar_impacto_projetil_gimmick(tnt.rect.centerx, tnt.rect.centery, dano=20)
        self.assertTrue(tnt.pavio_aceso or not tnt.pronto)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `pytest tests/test_integracao_gimmicks_main.py -v`
Expected: FAIL com `AttributeError`

- [ ] **Step 3: Refatorar `main.py` com despacho polimórfico e ritmo ágil**

Substituir as verificações procedurais de objetos de arena por:
```python
self.gimmicks_arena = criar_gimmicks_fase(self.fase_atual, self.limites_arena)
```
No loop de update de combate:
```python
for gimmick in self.gimmicks_arena:
    gimmick.atualizar(dt, self.player, self.inimigos, self.paredes, self.efeitos, self.audio)
    if self.player.rect.colliderect(gimmick.rect):
        gimmick.ao_colidir_jogador(self.player, self.efeitos, self.audio)
```
No loop de renderização:
```python
for gimmick in self.gimmicks_arena:
    gimmick.desenhar(self.tela, self.tick_jogo)
```
Adicionar detecção de colisão entre projéteis do jogador e `gimmick.rect` chamando `gimmick.ao_atingir()`.

- [ ] **Step 4: Executar suíte completa de testes de regressão**

Run: `pytest tests/ -v`
Expected: PASS em todos os 327+ testes existentes e novos (100% verde)

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_integracao_gimmicks_main.py
git commit -m "refactor(main): substituir condicionais procedurais por despacho polimorfico de gimmicks"
```
