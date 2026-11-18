---
phase: 02-25d-depth-shadows-additive-lighting
plan: 01
status: completed
completed_at: 2026-11-18
---

# Summary 02-01: Profundidade 2.5D, Sombras Projetadas, AO & Oclusão Zero-Alloc

## O que foi entregue
1. **Cache Zero-Alloc em Props, Snacks & Anomalias (`props.py`, `main.py`):**
   - `_CACHE_SOMBRA_ELIPSE` (teto 128) e `_obter_sombra_elipse` substituíram alocações de `pygame.Surface` por frame em `SnackCura.desenhar` e `PropDestrutivel.desenhar`.
   - `_desenhar_objetos_arena` eliminou a criação por frame de `surf_z = pygame.Surface(...)` em `zonas_anomalia`.
2. **Paredes 2.5D, Chanfro, Rachaduras & Ambient Occlusion (`main.py`):**
   - `Jogo._obter_ambient_occlusion_arena` (`self._surf_ao_arena` `640x360` em cache) desenha escurecimento suave ao longo da moldura interna da arena (fases 1–11).
   - `Jogo._obter_sombra_retangulo` (`self._cache_sombra_parede`, teto 128) projeta sombra sudeste (+3, +4) sob obstáculos internos.
   - Adicionados chanfro 2.5D iluminado topo/esquerda, face inferior de espessura escurecida (3px) e rachaduras ramificadas em paredes destrutíveis (exceto Lego da Fase 9).
3. **Y-Sorting Unificado & Silhueta de Oclusão (`mascote.py`, `player.py`, `main.py`):**
   - `Mascote.rect` exposto em `mascote.py` para ordenação espacial uniforme.
   - `Jogo.desenhar_cenario_e_entidades` agora ordena `props_destrutiveis`, `snacks_cura`, `inimigos`, `mascotes_ativos` e `player` por `rect.bottom`.
   - `Player.desenhar_silhueta_oclusao` (com cache `_cache_silhueta_oclusao`) renderiza contorno ciano translúcido quando `player.ocluso_no_frame` detecta entidade, prop ou obstáculo em frente ao McLovin.

## Verificação
- `tests/test_aaa_profundidade_25d_e_luz.py`, `tests/test_performance_render_cache.py`, `tests/test_props_e_hallmark.py`: `15/15 OK` (`5.975s`).
- Suíte completa `unittest discover -s tests`: `Ran 397 tests in 93.970s — OK`.
