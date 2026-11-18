---
phase: 01-aaa-combat-readability-flow-telemetry
verified: 2026-11-18
status: verified
tests_total: 393
tests_passed: 393
tests_failed: 0
---

# Phase 01 Verification Report

## Verificações Executadas

| Etapa / Plan | Comando / Escopo | Resultado Observado | Commit / Status |
|---|---|---|---|
| Baseline inicial | `.venv\Scripts\python.exe -m unittest discover -s tests` | `Ran 384 tests in 144.884s — OK` | Base pré-Fase 01 |
| Plan `01-01` (Wave 1) | `tests/test_aaa_combate_telegrafo_dash_strike.py` + `tests/test_performance_render_cache.py` | `10/10` OK | Commit `3f52296` |
| Plan `01-02` (Wave 2) | `test_aaa_spawn_combo_telemetria`, `test_todos_os_sons`, `test_bloco_a`, `test_hordas_e_balanceamento` | `20/20` OK | Commit `235c8b7` |
| Plan `01-03` (Wave 3) | Subconjuntos direcionados UI/AAA (`42/42` OK) e após fix `Player._mover` (`test_props_e_hallmark` + AAA: `15/15` OK) | `42/42` OK; `15/15` OK | Branch `main` (este commit) |
| Suite completa pós-edição final | `.venv\Scripts\python.exe -m unittest discover -s tests` (`task-21392`) | `Ran 393 tests in 129.811s — OK` (0 falhas, 0 skips) | Aprovado |

## Cobertura dos Requisitos AAA da Fase 01
1. **Legibilidade geométrica no chão (`01-01`):** `Enemy.desenhar_telegrafo_chao` desenha faixas direcionais de investida, raio `62px` de explosão do Creeper e mira travada nos 3 frames finais de disparo, sem alocar `pygame.Surface` por frame.
2. **Dash-Strike, Micro-Lunge & Arco de Corte (`01-01`):** `Player.iniciar_ataque` ativa golpe especial em sequência ao dash com hitbox +25%, knockback pesado e +8.0 de carga extra de Supremo no acerto; `ArcoCorte` em `efeitos.py` renderiza rastro poligonal sem alocação de `Surface`; `Player._mover` resincroniza `x`/`y` quando `rect` sofre mutação externa (> 1.5 px).
3. **Materialização Dimensional Segura & Feedback Arcade (`01-02`):** `timer_materializando = 22` protege reforços e hordas subsequentes (`checar_colisao_jogador` retorna `False`), preservando `tempo_hit -> hurt`; SFX #28 `"combo_milestone"` sintetizado em `audio.py` com callouts em `_incrementar_combo`; `UI.desenhar_vinheta_critica` reutiliza `_surf_vinheta_critica` em HP crítico (`0 < vida <= 30%`).
4. **Telemetria Global de Campanha (`01-03`):** `Jogo.telemetria_campanha` (`perfect_dashes`, `deflects`, `wall_splats`, `dash_strikes`, `combo_maximo`) persiste durante a run, reseta em `iniciar_nova_campanha()` e alimenta o cartão executivo com `RANK GLOBAL` na vitória da Fase 11 (`UI.desenhar_vitoria`).

## Observação de Script Legado
- O script avulso `tests/test_m1_stress.py` (não descoberto como `unittest.TestCase` padrão) já falhava na linha 78 na baseline antes da Fase 01 por esperar `chefe.dissipado is True` imediato após a sequência atual de 150 frames de `_iniciar_morte_boss`; não faz parte da suíte `unittest` e não foi alterado.
