---
phase: 01-aaa-combat-readability-flow-telemetry
plan: 01
status: completed
completed_at: 2026-11-18
---

# Summary 01-01: Telemetria de Ameaça no Chão + Dash-Strike, Micro-Lunge & Arco de Corte

## O que foi entregue
1. **Telemetria Geométrica no Chão (`enemy.py`, `main.py`):**
   - `Enemy.desenhar_telegrafo_chao(self, tela)` desenha, sem alocar nenhuma `pygame.Surface` por frame:
     - Faixa direcional progressiva para investidas (`estado_ia == "telegrafando"`).
     - Anel de explosão de `62px` para Creepers com pavio ativo (`timer_fusivel > 0`).
     - Linha de mira e retículo para atiradores e Shadow McLovin (`telegrafando_tiro`, `telegrafando_boss`), com travamento nos 3 frames finais.
   - Integrado em `Jogo.desenhar_cenario_e_entidades` imediatamente abaixo das entidades.
2. **Dash-Strike & Micro-Lunge (`player.py`, `main.py`):**
   - `Player.iniciar_ataque(dash_strike=..., obstaculos=...)`: atacar durante `dash_timer > 0` dispara *Dash-Strike* (`golpe_dash_strike = True`, `+25%` de tamanho na `hitbox_ataque`, `golpe_pesado = True`, impulso frontal seguro contra paredes e `+8.0` extra de energia de Supremo ao acertar).
   - Micro-passo ofensivo seguro em ataques normais (`2.0px`), pesados (`3.5px`) e Dash-Strike (`4.5px`) validado por `Player._mover`.
3. **Arco de Corte Vetorial (`efeitos.py`, `main.py`):**
   - Nova classe `ArcoCorte` e método `GerenciadorEfeitos.criar_arco_corte`, sem alocação de `Surface`.

## Verificação
- `tests/test_aaa_combate_telegrafo_dash_strike.py` + `tests/test_performance_render_cache.py`: `10/10` OK.
