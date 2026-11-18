---
phase: 03-sprite-expressiveness-squash-afterimages-rim
plan: 02
status: completed
completed_at: 2026-11-18
---

# Summary 03-02: Contorno Semântico Reativo, Squash de Ataque & Cache de Escala (`enemy.py`)

## O que foi entregue
1. **Contorno Semântico Reativo (`Enemy.obter_cor_contorno`):**
   - Ciano elétrico `(0, 235, 255)` para inimigos vulneráveis, atordoados ou confusos (`timer_enfraquecido`, `stun_timer`, `timer_confuso_fake_id`).
   - Púrpura abissal `(210, 45, 255)` para `shadow_mclovin` em estado de fúria (`vida <= vida_max * 0.5`).
   - Âmbar dourado `(255, 200, 35)` para Campeões Alfa (`eh_campeao_alfa`).
   - Carmesim `(235, 35, 35)` para inimigos comuns.
2. **Squash de Ataque, Sombra Reativa & Cache de Escala (`enemy.py`):**
   - `Enemy.disparar_animacao_ataque` aplica `escala_x = 1.18, escala_y = 0.85`.
   - `_CACHE_SOMBRA_INIMIGO` (teto 64) e `_CACHE_ESCALA_INIMIGO` (teto 128) eliminam alocações `pygame.Surface` pós-warmup em inimigos escalados, com halo aditivo `desenhar_halo_luz` em `escudo_boss_ativo` e fúria do chefe.
3. **Suíte TDD (`tests/test_aaa_expressividade_sprites_fase03.py`):**
   - 4 testes cobrindo coreografia 1-2-3/dash direcional, afterimages bicolores + ancoragem + sombra reativa, contorno semântico e trava estrita zero-alloc pós-warmup.

## Verificação
- `test_aaa_expressividade_sprites_fase03`, `test_ajustes_visuais_e_audio`, `test_input_e_perfect_dash`, `test_performance_render_cache`: `22/22 OK` (`5.885s`).
- Suíte completa `unittest discover -s tests`: `Ran 401 tests in 170.910s — OK`.
