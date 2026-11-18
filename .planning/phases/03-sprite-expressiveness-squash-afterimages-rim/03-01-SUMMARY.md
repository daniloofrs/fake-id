---
phase: 03-sprite-expressiveness-squash-afterimages-rim
plan: 01
status: completed
completed_at: 2026-11-18
---

# Summary 03-01: Squash & Stretch Ofensivo 1-2-3, Sombra Reativa & Afterimages em Cache (`player.py`)

## O que foi entregue
1. **Coreografia Elástica de Combo 1-2-3 & Dash Direcional (`player.py`):**
   - Hit 1 mantém `escala_x = 1.0, escala_y = 1.0` no startup (preservando o contrato visual de proporção) e aplica compressão de impacto `1.14 / 0.90` em `registrar_acerto` ao conectar o golpe.
   - Hit 2 aplica snap vertical `0.90 / 1.14` no uppercut; Hit 3 e Dash-Strike aplicam `1.28 / 0.78`.
   - `iniciar_dash` aplica deformação direcional conforme eixo dominante (`1.24 / 0.80` horizontal, `0.82 / 1.22` vertical).
2. **Sombra de Contato Reativa & Caches Zero-Alloc (`player.py`):**
   - `_CACHE_SOMBRA_PLAYER` e `_obter_sombra_player` dimensionam a elipse de sombra conforme `escala_x` e `fator_fase`.
   - Corrigida a ancoragem do 1º afterimage do dash de top-left `(rect.x, rect.y)` para `midbottom` `(rect.centerx, rect.bottom + 1)`.
   - Afterimages em dois tons estilizados via `_cache_afterimage_dash` (Ciano `(0, 235, 255)` no dash normal e Ouro `(255, 215, 0)` no Perfect Dash, inclusive atualizando fantasmas ativos ao disparar `ativar_perfect_dash`).
   - `_cache_hit_flash` cacheia silhueta vermelha sem `.copy()` ou criação de `Surface` por frame pós-warmup.

## Verificação
- `test_aaa_expressividade_sprites_fase03`, `test_ajustes_visuais_e_audio`, `test_input_e_perfect_dash`, `test_performance_render_cache`: `22/22 OK` (`5.885s`).
- Suíte completa `unittest discover -s tests`: `Ran 401 tests in 170.910s — OK`.
