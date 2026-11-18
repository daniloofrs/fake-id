---
phase: 03-sprite-expressiveness-squash-afterimages-rim
verified: 2026-11-18
status: verified
tests_total: 401
tests_passed: 401
tests_failed: 0
---

# Phase 03 Verification Report

## Verificações Executadas

| Etapa / Escopo | Comando | Resultado Observado | Status |
|---|---|---|---|
| Testes direcionados Phase 03 + Visual + Input + Cache | `.venv\Scripts\python.exe -m unittest tests/test_aaa_expressividade_sprites_fase03.py tests/test_ajustes_visuais_e_audio.py tests/test_input_e_perfect_dash.py tests/test_performance_render_cache.py` | `Ran 22 tests in 5.885s — OK` | Aprovado |
| Suíte completa pós-edição final (`task-21677`) | `.venv\Scripts\python.exe -m unittest discover -s tests` | `Ran 401 tests in 170.910s — OK` (0 falhas, 0 skips) | Aprovado |

## Cobertura Validada
1. **Coreografia 1-2-3 & Dash Direcional (`03-01`):** Hit 1 preserva `1.0x` no startup e comprime (`1.14 / 0.90`) em `registrar_acerto`; Hit 2 aplica `0.90 / 1.14`; Hit 3 / Dash-Strike aplica `1.28 / 0.78`; `iniciar_dash` adapta eixo horizontal (`1.24 / 0.80`) ou vertical (`0.82 / 1.22`).
2. **Sombra Reativa, Afterimages Bicolores & Cache Zero-Alloc (`03-01`):** `_CACHE_SOMBRA_PLAYER` escala conforme `escala_x`; 1º fantasma do dash ancorado em `midbottom` `(rect.centerx, rect.bottom + 1)` em Ciano `(0, 235, 255)` com promoção para Ouro `(255, 215, 0)` em `ativar_perfect_dash`; `_cache_afterimage_dash` e `_cache_hit_flash` operam sem alocar `Surface` pós-warmup.
3. **Contorno Semântico & Cache de Inimigos (`03-02`):** `Enemy.obter_cor_contorno()` diferencia vulnerável/stun/confuso `(0, 235, 255)`, fúria do Boss `(210, 45, 255)`, Campeão Alfa `(255, 200, 35)` e padrão `(235, 35, 35)`; `disparar_animacao_ataque` aplica `1.18 / 0.85`; `_CACHE_SOMBRA_INIMIGO` e `_CACHE_ESCALA_INIMIGO` eliminam alocações `pygame.Surface` pós-warmup junto com halo aditivo em escudo e fúria.
