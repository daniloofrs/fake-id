---
phase: 01-aaa-combat-readability-flow-telemetry
plan: 02
status: completed
completed_at: 2026-11-18
---

# Summary 01-02: Spawn Dimensional Seguro + Marcos de Combo Arcade & Vinheta Crítica

## O que foi entregue
1. **Materialização Dimensional Segura (`enemy.py`, `main.py`):**
   - `Enemy` recebeu `timer_materializando` e `duracao_materializando` (22 frames ~0.37s).
   - Durante `timer_materializando > 0`: `Enemy.atualizar()` mantém `vida_ghost` e animação (preservando `tempo_hit -> hurt`), sem mover nem iniciar ataques; `checar_colisao_jogador()` retorna `False` e `Enemy.desenhar()` renderiza anel dimensional de entrada com escala progressiva sem alocar `Surface`.
   - Ativado nas Hordas 2/3 (`_spawna_horda`), Maratona (`onda >= 2`) e reforços dinâmicos de `inimigos_pendentes_horda`.
2. **Marcos de Combo Arcade & SFX `"combo_milestone"` (`audio.py`, `main.py`):**
   - Sintetizado efeito sonoro procedural `"combo_milestone"` em `AudioManager._gerar_sfx`.
   - Callouts e partículas disparados em `Jogo._incrementar_combo` nos marcos `5x RADICAL!`, `10x SUPERBAD!`, `NOTA 10 DO RAVEL!` e `25x McLOVIN SUPREME!`.
3. **Vinheta Periférica Crítica Pré-Alocada (`ui.py`, `main.py`):**
   - `UI.desenhar_vinheta_critica` usa superfície única cacheada (`_surf_vinheta_critica`) com pulso senoidal em alfa quando `0 < vida <= 30%`, zero alocação de `Surface` por frame.

## Verificação
- `test_aaa_spawn_combo_telemetria.py`, `test_todos_os_sons.py`, `test_bloco_a.py`, `test_hordas_e_balanceamento.py`: `20/20` OK (`unittest`).
