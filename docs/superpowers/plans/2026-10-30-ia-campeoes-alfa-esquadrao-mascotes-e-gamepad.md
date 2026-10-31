# IA de Campeões Alfa, Esquadrão de Mascotes 2.0 e Paridade Gamepad Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transformar os 10 Campeões Alfa da Horda 3 em verdadeiros Mini-Bosses (com IA híbrida de investida/projétil alfa, escala visual `1.22x` e espólio garantido ao morrer), corrigir e expandir o Esquadrão de Mascotes (disparo cinético do Tails, redução de cooldown de Dash e Ataque Sincronizado no Supremo/Perfect Dash) e fechar a paridade de botões no Gamepad (`LB` e `Y`).

**Architecture:** Evolução modular em `enemy.py` (comportamentos de elite para `eh_campeao_alfa`), `mascote.py` (correção de `player.andando`, projétil cinético do Tails e `disparar_sincronizado`), `player.py` (consistência de `golpe_pesado` via `obter_tipo_arma`) e `main.py` / `ui.py` (espólio de Campeão, gatilhos de esquadrão e botões de controle).

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, `unittest`

**Spec:** `INTERFACES.md`, `README.md` (Seção Mascotes de Suporte Passivo) e `PROGRESS.md`

## Global Constraints

- Resolução lógica fixa de `640x360` pixels (`LARGURA_LOGICA = 640`, `ALTURA_LOGICA = 360`).
- `Player.rect` mantém dimensão `(24, 32)` e `Enemy.rect` mantém `(24, 28)` (a escala `1.22x` do Campeão Alfa é puramente visual na renderização do sprite).
- Preservar 100% de compatibilidade com os 283 testes unitários existentes.
- Não utilizar caracteres Unicode propensos a tofu (`★`, `✦`, `◆`, `●`) em `ui.py`.

## Review Focus

1. **Recompensa duplicada de Campeão Alfa (`recompensa_campeao_entregue`)**: `_verificar_morte_inimigo` é chamado em múltiplos pontos do mesmo frame (colisão melee, projéteis, varredura final); o bônus de `+20 HP`, `+35% Hype` e `+500 PTS` deve ser entregue exatamente uma única vez por Campeão derrotado.
2. **Campeão Alfa do tipo Creeper (`CREEPER ATÔMICO` na Fase 3)**: O comportamento de Campeão Alfa não deve impedir o fusível e detonação nativa do Creeper quando `dist < 55.0`.
3. **Ataque Sincronizado de Mascotes sem inimigos vivos na arena**: Chamar `acionar_esquadrao_mascotes()` quando `self.inimigos` está vazio ou todos estão mortos (`ativo == False`) deve retornar `0` sem levantar exceção nem gerar projéteis órfãos.
4. **Conflito de botões no Gamepad durante o Prólogo ou Diálogos**: Pressionar `Y` (`button 3`) ou `LB` (`button 4`) no controle durante diálogos ativos não deve disparar o Supremo em background.
5. **Compatibilidade de `Mascote do Tails` com mocks ou objetos `Player` reais**: `Mascote.atualizar` deve verificar `getattr(player, "andando", False) or getattr(player, "movendo", False)` e só decrementar `dash_cooldown` se o atributo existir e for `> 0`.

---

### Task 1: IA de Mini-Boss para Campeões Alfa (`eh_campeao_alfa`) e Escala Visual `1.22x` em `enemy.py`

**Files:**
- Modify: `enemy.py`
- Create: `tests/test_campeoes_alfa_e_mascotes.py`

**Interfaces:**
- Consumes: `Enemy.__init__`, `Enemy.atualizar`, `Enemy.desenhar`
- Produces:
  - `Enemy.obter_escala_campeao(self) -> float`: retorna `1.22` se `getattr(self, "eh_campeao_alfa", False) and self.tipo != "shadow_mclovin"`, caso contrário `1.0`.
  - IA Híbrida de Campeão Alfa em `Enemy.atualizar`: inimigos com `eh_campeao_alfa == True` (exceto `shadow_mclovin` e `creeper` em fusível ativo) ganham investida telegrafada (`estado_ia = "telegrafando"` -> `"dash"`) quando `vida > vida_max * 0.65` e disparo de Orbe Alfa (`estado_ia = "telegrafando_tiro"` -> projétil `dano=16`) quando `vida <= vida_max * 0.65`.

- [ ] **Step 1: Write the failing test**

Criar `tests/test_campeoes_alfa_e_mascotes.py` testando a escala visual `1.22x`, a investida telegrafada do Campeão Alfa, o disparo de Orbe Alfa em vida baixa (`<= 65%`) e a preservação do fusível do Creeper Alfa (Review Focus #2):

```python
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from enemy import Enemy


class TestCampeoesAlfaEMascotes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_campeao_alfa_escala_e_ia_hibrida_investida_e_orbe(self) -> None:
        alvo = pygame.Rect(300, 180, 24, 32)
        comum = Enemy(180, 180, vida=40, vel=0.8, dano=12, tipo="infectado")
        self.assertAlmostEqual(comum.obter_escala_campeao(), 1.0)

        campeao = Enemy(180, 180, vida=100, vel=0.8, dano=12, tipo="infectado")
        campeao.eh_campeao_alfa = True
        self.assertAlmostEqual(campeao.obter_escala_campeao(), 1.22)

        # Com HP > 65% e cooldown zerado a média distância (120px), Campeão inicia investida telegrafada
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando")

        # Com HP <= 65% e cooldown zerado, Campeão telegrafa disparo de Orbe Alfa e cria projétil
        campeao.estado_ia = "normal"
        campeao.vida = 60
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando_tiro")
        for _ in range(15):
            campeao.atualizar(alvo, [])
        self.assertEqual(len(campeao.novos_projeteis), 1)
        self.assertEqual(campeao.novos_projeteis[0].dano, 16)

    def test_02_creeper_campeao_alfa_preserva_fusivel_explosivo(self) -> None:
        alvo = pygame.Rect(200, 180, 24, 32)
        creeper_alfa = Enemy(180, 180, vida=80, vel=0.8, dano=20, tipo="creeper")
        creeper_alfa.eh_campeao_alfa = True
        creeper_alfa.atualizar(alvo, [])
        self.assertGreater(creeper_alfa.timer_fusivel, 0, "Creeper Alfa a curta distância deve acionar o fusível")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: FAIL with `AttributeError: 'Enemy' object has no attribute 'obter_escala_campeao'`

- [ ] **Step 3: Implement `obter_escala_campeao` and Champion Alpha AI in `enemy.py`**

Em `enemy.py`:
1. Adicionar `obter_escala_campeao(self) -> float`: retorna `1.22` se `getattr(self, "eh_campeao_alfa", False) and self.tipo != "shadow_mclovin"`, senão `1.0`.
2. Em `Enemy.atualizar`:
   - Definir `eh_campeao = getattr(self, "eh_campeao_alfa", False) and not eh_boss`.
   - Se `eh_campeao` e `self.vida <= self.vida_max * 0.65` e `self.timer_fusivel == 0`: habilitar o bloco `eh_shooter` (disparo telegrafado de Orbe Alfa dourado `cor=(255, 185, 40)`, `dano=16`, `v_proj=3.5`).
   - Se `eh_campeao` e `self.vida > self.vida_max * 0.65` e `self.timer_fusivel == 0`: habilitar o bloco `eh_rusher` (investida telegrafada a média distância `70.0 < dist < 240.0`).
3. Em `Enemy.desenhar`: multiplicar a escala do sprite por `self.obter_escala_campeao()`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: PASS (2 tests)

- [ ] **Step 5: Commit**

```powershell
git add enemy.py tests/test_campeoes_alfa_e_mascotes.py
git commit -m "feat(enemy): adiciona IA hibrida de mini-boss e escala 1.22x para campeoes alfa"
```

---

### Task 2: Overhaul do `Mascote do Tails` e Ataque Sincronizado do Esquadrão em `mascote.py`

**Files:**
- Modify: `mascote.py`
- Test: `tests/test_campeoes_alfa_e_mascotes.py`

**Interfaces:**
- Consumes: `Mascote.atualizar`, `ProjetilMascote`, `Player`
- Produces:
  - `Mascote.disparar_sincronizado(self, inimigos: list, player: Any) -> ProjetilMascote | None`
  - Suporte ativo do `Mascote do Tails` em `Mascote.atualizar`: reduz `player.dash_cooldown` periodicamente e dispara esfera cinética (`dano=7`, `vel=6.2`) a cada 75 frames contra inimigos em raio `220px`.

- [ ] **Step 1: Write the failing test**

Adicionar `test_03_mascote_tails_esfera_cinetica_e_reducao_dash_cooldown` e `test_04_ataque_sincronizado_esquadrao_mascotes` (incluindo o caso sem inimigos vivos do Review Focus #3 e compatibilidade de atributos do Review Focus #5) em `tests/test_campeoes_alfa_e_mascotes.py`:

```python
    def test_03_mascote_tails_esfera_cinetica_e_reducao_dash_cooldown(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        p.andando = True
        p.dash_cooldown = 20
        ini = Enemy(180, 100, vida=40, vel=0.7, dano=10, tipo="infectado")
        tails = Mascote("Mascote do Tails", 100, 100)

        projeteis = []
        for _ in range(75):
            novos = tails.atualizar(p.x, p.y, 0, 1, [ini], p, [])
            projeteis.extend(novos)

        self.assertGreaterEqual(len(projeteis), 1, "Tails deve disparar esfera cinética após 75 frames")
        self.assertEqual(projeteis[0].dano, 7)
        self.assertLess(p.dash_cooldown, 20, "Tails deve acelerar a recarga do dash do jogador")

    def test_04_ataque_sincronizado_esquadrao_mascotes(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        ini = Enemy(220, 120, vida=50, vel=0.7, dano=10, tipo="infectado")
        freddy = Mascote("Mascote do Freddy", 100, 100)

        # Sem inimigos ativos -> retorna None com segurança (Review Focus #3)
        self.assertIsNone(freddy.disparar_sincronizado([], p))
        ini.ativo = False
        self.assertIsNone(freddy.disparar_sincronizado([ini], p))

        # Com inimigo ativo -> dispara projétil sincronizado fortalecido (dano 14)
        ini.ativo = True
        proj = freddy.disparar_sincronizado([ini], p)
        self.assertIsNotNone(proj)
        self.assertEqual(proj.dano, 14)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: FAIL with `AssertionError: 0 not greater than or equal to 1 : Tails deve disparar esfera cinética após 75 frames` and `AttributeError: 'Mascote' object has no attribute 'disparar_sincronizado'`

- [ ] **Step 3: Implement Tails kinetic spheres, dash cooldown reduction, and `disparar_sincronizado` in `mascote.py`**

Em `mascote.py`:
1. No bloco `elif tipo == "velocidade":` de `Mascote.atualizar`:
   - Se `getattr(player, "dash_cooldown", 0) > 0` e `self.timer_acao % 3 == 0`: `player.dash_cooldown = max(0, player.dash_cooldown - 1)`.
   - Quando `self.timer_acao >= 75`: `self.timer_acao = 0`; busca `inimigo_proximo = self._obter_inimigo_proximo(inimigos, raio_max=220)`; se existir e `dist > 0`, cria `ProjetilMascote(self.x, self.y, (dx / dist) * 6.2, (dy / dist) * 6.2, dano=7)`. Se `getattr(player, "andando", False) or getattr(player, "movendo", False)`, toca `"pet_tails"`.
2. Implementar `disparar_sincronizado(self, inimigos: list, player) -> ProjetilMascote | None`:
   - Busca `alvo = self._obter_inimigo_proximo(inimigos, raio_max=380.0)`.
   - Se `alvo is None`: retorna `None`.
   - Calcula vetor `(dx, dy)` até `alvo.rect.center`, velocidade `6.5`, e retorna `ProjetilMascote(self.x, self.y, vx, vy, dano=14)`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: PASS (4 tests)

- [ ] **Step 5: Commit**

```powershell
git add mascote.py tests/test_campeoes_alfa_e_mascotes.py
git commit -m "feat(mascote): adiciona esfera cinetica do Tails, recarga de dash e tiro sincronizado"
```

---

### Task 3: Espólio de Campeão Alfa, Gatilho de Esquadrão e Paridade Gamepad em `main.py`, `player.py` e `ui.py`

**Files:**
- Modify: `main.py`
- Modify: `player.py`
- Modify: `ui.py`
- Test: `tests/test_campeoes_alfa_e_mascotes.py`

**Interfaces:**
- Consumes: `Enemy.eh_campeao_alfa`, `Mascote.disparar_sincronizado`, `Player.alternar_arma`, `Jogo.executar_supremo_jogador`
- Produces:
  - `Jogo.acionar_esquadrao_mascotes(self) -> int` em `main.py`
  - Espólio único de Campeão Alfa em `Jogo._verificar_morte_inimigo(self, ini: Enemy)` (`+20 HP`, `+35.0` energia de Supremo, `+500` pontos, flag `ini.recompensa_campeao_entregue = True`)
  - Mapeamento Gamepad `JOYBUTTONDOWN` em `ESTADO_FASE`: botão `4` (`LB`) alterna arma, botão `3` (`Y`) executa Supremo.

- [ ] **Step 1: Write the failing test**

Adicionar `test_05_espolio_unico_campeao_alfa_e_gatilho_esquadrao_no_supremo` (cobrindo Review Focus #1, #3 e #4) em `tests/test_campeoes_alfa_e_mascotes.py`:

```python
    def test_05_espolio_unico_campeao_alfa_e_gatilho_esquadrao_no_supremo(self) -> None:
        from main import Jogo
        from mascote import Mascote

        jogo = Jogo()
        jogo.iniciar_fase(4)
        jogo._dispensar_dialogo_fase()
        jogo.player.vida = 60
        jogo.player.energia_supremo = 10.0

        campeao = Enemy(200, 180, vida=50, vel=0.8, dano=12, tipo="freddy_animatronico")
        campeao.eh_campeao_alfa = True
        campeao.vida = 0
        campeao.ativo = False
        jogo.inimigos = [campeao]
        pts_antes = jogo.pontos_total_campanha

        # Primeira verificação de morte entrega o espólio de Campeão Alfa
        jogo._verificar_morte_inimigo(campeao)
        self.assertEqual(jogo.player.vida, 80, "Derrotar Campeão Alfa deve curar +20 HP")
        self.assertGreaterEqual(jogo.player.energia_supremo, 45.0, "Deve conceder +35 de energia do Supremo")
        self.assertEqual(jogo.pontos_total_campanha, pts_antes + 500)

        # Segunda chamada no mesmo inimigo não duplica a recompensa (Review Focus #1)
        vida_apos = jogo.player.vida
        pts_apos = jogo.pontos_total_campanha
        jogo._verificar_morte_inimigo(campeao)
        self.assertEqual(jogo.player.vida, vida_apos)
        self.assertEqual(jogo.pontos_total_campanha, pts_apos)

        # Ataque sincronizado do esquadrão ao usar Supremo
        alvo_vivo = Enemy(260, 180, vida=100, vel=0.7, dano=10, tipo="freddy_animatronico")
        jogo.inimigos = [alvo_vivo]
        jogo.mascotes_ativos = [Mascote("Mascote do Freddy", 200, 180), Mascote("Mascote do Tails", 200, 180)]
        jogo.projeteis_mascotes.clear()
        jogo.player.energia_supremo = 100.0

        self.assertTrue(jogo.executar_supremo_jogador())
        self.assertEqual(len(jogo.projeteis_mascotes), 2, "Ambos os mascotes devem disparar sincronizados no Supremo")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: FAIL with `AssertionError: 60 != 80 : Derrotar Campeão Alfa deve curar +20 HP`

- [ ] **Step 3: Implement Champion loot, `acionar_esquadrao_mascotes`, Gamepad bindings, and UI/Player polish**

1. Em `main.py`:
   - Implementar `acionar_esquadrao_mascotes(self) -> int`: percorre `self.mascotes_ativos`, chama `m.disparar_sincronizado(self.inimigos, self.player)` e adiciona projéteis não-nulos em `self.projeteis_mascotes`. Se disparar `> 0`, exibe texto flutuante `"ATAQUE DO ESQUADRAO!"`.
   - Chamar `self.acionar_esquadrao_mascotes()` dentro de `executar_supremo_jogador()` e ao ativar *Perfect Dash*.
   - Em `_verificar_morte_inimigo(self, ini: Enemy)`: quando `ini` entra no bloco de dissipação (ou logo após se estiver morto e `getattr(ini, "eh_campeao_alfa", False)` e `not getattr(ini, "recompensa_campeao_entregue", False)`): marcar `ini.recompensa_campeao_entregue = True`, chamar `self.player.curar(20)`, `self.player.ganhar_energia_supremo(35.0)`, somar `self.pontos_total_campanha += 500` e exibir `"CAMPEAO DERROTADO! +20 HP"`.
   - Em `JOYBUTTONDOWN` (`ESTADO_FASE`): mapear `btn == 4` (`LB`) para `self.player.alternar_arma()` e `btn == 3` (`Y`) para `self.executar_supremo_jogador()`.
   - Unificar o texto flutuante de troca da faca para `"[FACA]"`.
2. Em `player.py`:
   - Em `iniciar_ataque()`: usar `(self.obter_tipo_arma() == "picareta")` na verificação de `self.golpe_pesado`.
3. Em `ui.py`:
   - Em `desenhar_conquistas`: ajustar `rect_desc` para altura `24` quando `total_conquistas > 8`.

- [ ] **Step 4: Run test suite to verify it passes**

Run: `python -m unittest tests/test_campeoes_alfa_e_mascotes.py -v`
Expected: PASS (5 tests)

- [ ] **Step 5: Commit**

```powershell
git add main.py player.py ui.py tests/test_campeoes_alfa_e_mascotes.py
git commit -m "feat(gameplay): integra espolio de campeao alfa, ataque de esquadrao e botoes gamepad"
```
