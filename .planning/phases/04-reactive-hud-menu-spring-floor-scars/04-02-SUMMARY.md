---
phase: 04-reactive-hud-menu-spring-floor-scars
plan: 02
status: completed
completed_at: 2026-11-18
---

# Summary 04-02: Cursor Suave no Menu, HUD Reativo & Caches Zero-Alloc em `ui.py`

## O que foi entregue
1. **Cursor com Interpolação em Mola no Menu (`ui.py`):**
   - `_desenhar_menu_hollow_knight` interpola `_cursor_menu_y` suavemente em direção à opção selecionada com brilho aditivo sutil (`desenhar_halo_luz`) sob o marcador.
2. **HUD Reativo em Ambos os Estilos (`minimalista` & `classico`):**
   - Tremor lateral de dano (`jx`) e borda carmesim no retrato/calha quando `player.hit_flash_timer > 0`.
   - Pulso de borda + halo aditivo dourado no chip de Supremo quando `energia_supremo >= 100.0`.
   - Pop do card de Combo (`_timer_pop_combo_hud`) inflando o módulo e iluminando a borda ao subir o combo.
3. **Eliminação de Alocações `pygame.Surface` Pós-Warmup em `ui.py`:**
   - `_obter_sombra_arredondada` (`_cache_sombras_ui` cap 64) em `_desenhar_botao_cyber_glass` e `_desenhar_cartao_fake_id`.
   - Caches `_surf_selo_hawai`, `_cache_sheen_card` (`16` entradas), `_cache_retrato_mclovin` (`smirk`/`ok`/`tenso`/`panico` já escalados 2x) e reuso da superfície `_surf_hud_barra` no HUD clássico.
4. **Suíte TDD (`tests/test_aaa_hud_reativo_e_marcas_chao_fase04.py`):**
   - 4 testes validando ring-buffer/render/limpeza de `MarcaChao`, gatilhos de combate, interpolação de cursor/HUD reativo e trava estrita zero-alloc pós-warmup.

## Verificação
- `test_aaa_hud_reativo_e_marcas_chao_fase04`, `test_game_feel_combate`, `test_wall_splat_e_deflect`, `test_combate_tatico_supremo`, `test_performance_render_cache`: `25/25 OK` (`6.939s`).
- Suíte completa `unittest discover -s tests`: `Ran 405 tests in 83.846s — OK`.
