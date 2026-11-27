# Hyperframes Composition Brief: Fake ID: Multiverse Adventure

## Objective
Create a 22-second `polished` launch/showcase video for **Fake ID: Multiverse Adventure** (academic 2D pixel-art top-down action game in Python + Pygame-CE).

## Output
- Composition directory: `brag-output/composition/`
- Rendered video: `brag-output/brag.mp4`
- Format: landscape — 1920×1080 @ 30fps
- Duration: 22s

## Source Material
- Project root: `c:\Users\danil\Documents\developer\projetos\Fake-id`
- Primary files read: `README.md`, `main.py`, `tests/smoke_test.py`
- Product name: Fake ID: Multiverse Adventure
- Tagline / strongest claim: *"Uma identidade falsa. 11 dimensões. 100% Python + Pygame-CE."*
- Key UI or visual moment to recreate: Official opening screen (`assets/menu_abertura.png`), official logo (`assets/ui/fake_id_logo_lockup.png`), monogram (`assets/ui/fake_id_symbol.png`), and 4 pixel-perfect `1920×1080` arena captures (`brag-output/captures/*.png`).
- Copy that must appear verbatim:
  - `Uma identidade falsa. 11 dimensões.`
  - `100% Python + Pygame-CE`
  - `11 Dimensões Fixas · Combate Tático 2.0 · Mascotes Autônomos`
  - `Construído com rigor de engenharia`
  - `640×360 → 1080p`
  - `Arquitetura Modular`
  - `361 Testes · CI Passing`
  - `Fake ID: Multiverse Adventure`
  - `github.com/daniloofrs/Fake-id`

## Creative Direction
- Tone preset: `polished`
- Creative direction: Apresentação acadêmica e de engenharia de software com elegância e confiança — deixando a pixel art real e as métricas técnicas falarem.
- Interpretation: Poucas cenas bem resolvidas, holds confortáveis para leitura, transições suaves e estética escura com acentos em `#FFC000` e `#00E5FF`.
- Angle: Contrastar a premissa divertida do McLovin com o rigor técnico do projeto (resolução lógica 640×360 escalada 3×, 60 FPS, dados puros em `levels/level_XX.py`, 361 testes, build `.exe`).
- Hook: `Uma identidade falsa. 11 dimensões.` / `100% Python + Pygame-CE`
- Outro / punchline: Monograma `F•ID`, `Fake ID: Multiverse Adventure`, `v1.5.0`, `github.com/daniloofrs/Fake-id`, créditos dos criadores.
- Avoid:
  - Generic SaaS language
  - Abstract filler visuals
  - Blur/interpolation on pixel art (always use `image-rendering: pixelated`)

## Visual Identity
- Background: `#0B0E14`
- Text: `#F5F7FA` (primary), `#94A3B8` (secondary)
- Accent: `#FFC000` (Hawaiian Gold), `#00E5FF` (Multiverse Cyan)
- Display font: Inter / Space Grotesk (system-ui fallback)
- Body font: Inter + JetBrains Mono (monospace fallback)
- Visual references from the project: `assets/ui/fake_id_logo_lockup.png`, `assets/menu_abertura.png`, `assets/ui/fake_id_symbol.png`, `brag-output/captures/fase_*.png`.

## Storyboard
1. **Scene 1 — Hook (3s, 0–3s):** `Uma identidade falsa. 11 dimensões.` + `100% Python + Pygame-CE` over dark `#0B0E14` with subtle `#00E5FF` grid.
2. **Scene 2 — Reveal (4s, 3–7s):** `menu_abertura.png` (pixelated) framed cleanly + `fake_id_logo_lockup.png` + `v1.5.0 · Pixel Art Top-Down`.
3. **Scene 3 — Highlight 1: O Multiverso em Ação (5s, 7–12s):** 4 real arena captures (`fase_01_quarentena.png`, `fase_02_nordico.png`, `fase_05_colina.png`, `fase_11_torneio.png`) cycling cleanly with phase pill (`01/11`, `02/11`, `05/11`, `11/11`) and footer `11 Dimensões Fixas · Combate Tático 2.0 · Mascotes Autônomos`.
4. **Scene 4 — Highlight 2: Engenharia & Arquitetura (6s, 12–18s):** Header `Construído com rigor de engenharia` + 3 sequential cards arriving cleanly (`640×360 → 1080p`, `Arquitetura Modular`, `361 Testes · CI Passing`) holding together for comfortable reading.
5. **Scene 5 — Outro (4s, 18–22s):** `fake_id_symbol.png` + `Fake ID: Multiverse Adventure` + `v1.5.0 · github.com/daniloofrs/Fake-id` + `Danilo Marques · Gabriel Costa · João Marcelo`.

## Audio
- Audio role: sparse professional accents + clean bed
- Audio arc: gentle fade-in on Scene 1, steady subtle bed through Scenes 2–4 with quiet ticks on the 3 engineering cards, smooth fade-out on Scene 5.
- Music: selected from `.agents/skills/brag/assets/music/` (copied locally to `brag-output/composition/assets/music/`).
- Music treatment: low volume (~0.18), fade-in 0.8s, fade-out 1.5s at end.
- SFX posture: sparse, low/medium HF risk only (`interface/drop_001.ogg`, `interface/select_008.ogg` or similar).
- Audio files: copied locally into `brag-output/composition/assets/`.

## Hyperframes Instructions
- Use standard Hyperframes HTML/CSS/JS composition (`index.html` with `data-duration`, `data-start`, `<audio>` tracks, seek-safe CSS/JS animations).
- Ensure `image-rendering: pixelated` on all pixel-art `<img>` elements.
- Copy all referenced images and audio files into `brag-output/composition/assets/` so relative paths resolve cleanly.
- Validate with `npx hyperframes check` inside `brag-output/composition/` before rendering.
