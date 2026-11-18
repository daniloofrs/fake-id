---
phase: 01-aaa-combat-readability-flow-telemetry
plan: 03
status: completed
completed_at: 2026-11-18
---

# Summary 01-03: Relatório Mestre de Telemetria da Campanha (Victory Telemetry Card)

## O que foi entregue
1. **Rastreamento Global da Campanha (`main.py`):**
   - `Jogo._resetar_telemetria_campanha()` inicializa em `__init__` e zera em `iniciar_nova_campanha()` os contadores: `perfect_dashes`, `deflects`, `wall_splats`, `dash_strikes`, `combo_maximo`.
   - Incrementos acoplados exatamente nos gatilhos de `Perfect Dash`, `Deflect`, `Dash-Strike`, `Wall Splat` e `_incrementar_combo()`.
   - `ESTADO_VITORIA` encaminha `telemetria_campanha` e `historico_ranks_run` para `UI.desenhar_vitoria`.
2. **Cartão Executivo na Vitória da Fase 11 (`ui.py`):**
   - Assinatura retrocompatível (`telemetria_campanha=None`, `historico_ranks=None`) exibindo no card `r_recompensa` da Fase 11 o `RANK GLOBAL` (via `rankings.calcular_rank_geral`), combo máximo, contagens AAA e `[PORTAL PARA A CENA FINAL DOS CRIADORES]`.

## Verificação
- Suite direcionada UI/AAA (`42/42` OK) + regressão de props/resync (`15/15` OK).
- Suite completa `unittest` (`python -m unittest discover -s tests`): `Ran 393 tests in 129.811s — OK`.
