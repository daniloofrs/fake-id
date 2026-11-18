---
phase: 04-reactive-hud-menu-spring-floor-scars
plan: 01
status: completed
completed_at: 2026-11-18
---

# Summary 04-01: Marcas Táticas de Batalha no Piso, `OndaChoque` Zero-Alloc & Gatilhos de Combate

## O que foi entregue
1. **Marcas Táticas Temporárias no Piso (`MarcaChao` em `efeitos.py`):**
   - Implementados 3 estilos vetoriais sem alocação de `pygame.Surface`: `cratera` (anel chamuscado e raios), `rachadura` (fratura estrelada) e `escoriacao` (marcas direcionais de arrasto).
   - `GerenciadorEfeitos.registrar_marca_chao` limita a arena a um ring-buffer de `24` marcas (`360` frames ~6s com fade gradual nos últimos 90 frames), renderizando abaixo das pegadas em `desenhar_pegadas` e limpando em `limpar_pegadas`/`limpar_boss_efeitos`.
2. **`OndaChoque.desenhar` Zero-Alloc (`efeitos.py`):**
   - Substituída a alocação de `pygame.Surface` por frame em `OndaChoque.desenhar` por círculos vetoriais diretos com atenuação de cor proporcional ao avanço da onda.
3. **Gatilhos em Combate (`main.py`):**
   - Limpeza automática em `iniciar_fase`; marcas registradas no Supremo (`cratera`), explosão de Creeper (`cratera`), golpes pesados/`Dash-Strike` (`rachadura`) e Wall Splat (`escoriacao`).

## Verificação
- `test_aaa_hud_reativo_e_marcas_chao_fase04`, `test_game_feel_combate`, `test_wall_splat_e_deflect`, `test_combate_tatico_supremo`, `test_performance_render_cache`: `25/25 OK` (`6.939s`).
- Suíte completa `unittest discover -s tests`: `Ran 405 tests in 83.846s — OK`.
