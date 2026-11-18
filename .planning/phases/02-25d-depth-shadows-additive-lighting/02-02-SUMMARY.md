---
phase: 02-25d-depth-shadows-additive-lighting
plan: 02
status: completed
completed_at: 2026-11-18
---

# Summary 02-02: Halos Aditivos `BLEND_RGBA_ADD` Cacheados & Projéteis 2.5D

## O que foi entregue
1. **Halos Radiais Aditivos & Cache em `efeitos.py`:**
   - Adicionados `_CACHE_HALO_LUZ` (teto 128), `_CACHE_SOMBRA_PROJ` (teto 32), `obter_sombra_projetil`, `obter_halo_luz` e `desenhar_halo_luz(..., special_flags=pygame.BLEND_RGBA_ADD)`.
   - `ProjetilInimigo.desenhar` passa a projetar sombra 2.5D abaixo do projétil em voo, cauda direcional em 2 estágios oposta a `(vx, vy)` e halo radial aditivo cacheado.
2. **Projéteis de Mascotes 2.5D (`mascote.py`):**
   - `ProjetilMascote.desenhar` projeta sombra no piso em cache, cauda dourada direcional e halo aditivo dourado via `efeitos.desenhar_halo_luz`.
3. **Iluminação Localizada no Cenário (`props.py`, `main.py`):**
   - Halos aditivos aplicados em `SnackCura`, props luminosos (`monitor_sonic`, `abobora_slasher`, `terminal_shield`), perigos (`esporos`, `lava`, `fogo`, `eletricidade`, `cerca_eletrica`, `fogueira`) e objetos interativos (`runa_gelo`, `fliperama_fnaf`, `nucleo_stark`, `bobina_ingen`, `capsula_sanctum`) com raios fixos para zero alocação pós-warmup.
4. **Suíte TDD (`tests/test_aaa_profundidade_25d_e_luz.py`):**
   - 4 novos testes unitários cobrindo Y-sorting + oclusão, AO + chanfro/sombras 2.5D, cauda/sombra de projéteis e zero alocação `pygame.Surface` após warm-up.

## Verificação
- `tests/test_aaa_profundidade_25d_e_luz.py`, `tests/test_performance_render_cache.py`, `tests/test_props_e_hallmark.py`: `15/15 OK` (`5.975s`).
- Suíte completa `unittest discover -s tests`: `Ran 397 tests in 93.970s — OK`.
