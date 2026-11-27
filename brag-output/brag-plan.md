# Brag Plan: Fake ID: Multiverse Adventure

## What is this app?
Jogo de ação top-down em pixel art desenvolvido em Python e Pygame-CE onde McLovin rompe o multiverso com uma identidade falsa mágica e atravessa 11 dimensões fixas até derrotar o Shadow McLovin.

## The angle
Unir o contraste entre a premissa absurda (*McLovin + carteira falsa do Havaí*) e uma engenharia de software séria: arquitetura modular desacoplada, resolução lógica 640×360 pixel-perfect escalada 3× para 1080p a 60 FPS, 361 testes automatizados e build standalone `.exe`.

## Hook (first 2-3 seconds)
Fundo escuro minimalista, tipografia limpa e direta: *"Uma identidade falsa. 11 dimensões. 100% Python + Pygame-CE."* — entrando rápido e segurando tempo suficiente para leitura.

## Key moments (the middle)
- **Reveal:** Logotipo oficial `Fake ID` em Dourado Havaiano (`#FFC000`) e Ciano Multiversal (`#00E5FF`) sobre a tela real de abertura (`assets/menu_abertura.png`).
- **Gameplay real:** Cortes limpos das 4 capturas pixel-perfect em `1920×1080` (Zona de Quarentena, Reino Nórdico, Colina Verdejante e Torneio Multiversal), destacando combate tático, troca de armas e mascotes autônomos.
- **Engenharia & QA:** Cartões técnicos sequenciais apresentando `640×360 → 1080p @ 60 FPS`, fases declarativas em `levels/level_XX.py`, `361 testes passando` e CI + build `FakeID.exe`.

## Outro / punchline
Monograma oficial `F•ID` (`assets/ui/fake_id_symbol.png`), tag `v1.5.0`, repositório `github.com/daniloofrs/Fake-id` e créditos dos criadores (Danilo Marques, Gabriel Costa, João Marcelo), fechando em silêncio elegante.

## User flow worth showing
Menu de abertura → entrada na arena em 640×360 pixel-perfect com partículas climáticas e inimigos → confronto final na Fase 11 contra Shadow McLovin.

## Tone
- Preset: `polished`
- Creative direction: Apresentação acadêmica e de engenharia de software com elegância e confiança — sem exageros visuais, deixando a pixel art real e os números técnicos falarem.
- Interpretation: Poucas cenas bem resolvidas, holds confortáveis para leitura, transições suaves (crossfade 0.6s) e estética escura com acentos em `#FFC000` e `#00E5FF`.

## Format: landscape — 1920x1080 (30fps)
## Duration: 22

## Visual identity (from the project)
- Background: `#0B0E14` (escuro profundo para destacar a pixel art e o dourado/ciano)
- Accent: `#FFC000` (Dourado Havaiano) e `#00E5FF` (Ciano Multiversal)
- Text: `#F5F7FA` (primário) e `#94A3B8` (secundário)
- Display font: Space Grotesk / Inter (geométrica limpa)
- Body font: Inter + JetBrains Mono (para métricas técnicas)
- Strongest visual element: `assets/ui/fake_id_logo_lockup.png`, `assets/menu_abertura.png` e capturas `1920×1080` com `image-rendering: pixelated`.

## Share copy (draft)
Construímos um jogo de ação top-down em Python + Pygame-CE com 11 dimensões fixas, 640×360 pixel-perfect a 60 FPS e 361 testes automatizados — conheça o Fake ID: Multiverse Adventure.

## Audio direction
- Role: sparse professional accents / clean bed
- Music: trilha eletrônica/synth sutil e elegante (ou faixa bundled do brag se disponível; caso contrário, camada musical limpa detectada em tempo de composição)
- Music treatment: fade-in suave no segundo 0, volume contido (-14dB sob o visual), fade-out elegante nos últimos 1.5s
- Music cue guidance: a ser detectado/ajustado na etapa de composição conforme asset disponível em `<skill-dir>/assets/music/`
- Audio-reactive treatment: subtle (brilho sutil no contorno do logotipo e cartões)
- SFX posture: sparse, motion-matched (apenas acentos sutis de transição e revelação de cartões)
- Audio-coupled moments: chegada dos 3 cartões de engenharia em sequência na Cena 4
- Restraint rule: nunca usar SFX estridentes ou batidas agressivas que quebrem o tom `polished`.

## Storyboard

### Scene 1 — Hook — 3s (0s–3s)
Fundo `#0B0E14` com grade sutil em `#00E5FF` (baixa opacidade). Texto centralizado entra rápido e segura 2.2s:
- Linha principal: `Uma identidade falsa. 11 dimensões.`
- Subtítulo em mono: `100% Python + Pygame-CE`
Sequential/interaction: none
Audio intent: entrada limpa e expectante
Audio-coupled idea: micro-acento suave no surgimento do subtítulo
Transition mood: soft → Scene 2

### Scene 2 — Reveal — 4s (3s–7s)
Tela real de abertura (`assets/menu_abertura.png` com `image-rendering: pixelated`) em frame limpo com borda `#00E5FF`/20%, sobreposta/seguida pelo logotipo oficial (`assets/ui/fake_id_logo_lockup.png`) e legenda discreta `v1.5.0 · Pixel Art Top-Down`.
Sequential/interaction: none
Audio intent: revelação confiante do produto
Audio-coupled idea: swell sutil na aparição do logotipo
Transition mood: clean → Scene 3

### Scene 3 — Highlight 1: O Multiverso em Ação — 5s (7s–12s)
Vitrine com as 4 capturas reais `1920×1080` (`fase_01_quarentena.png`, `fase_02_nordico.png`, `fase_05_colina.png`, `fase_11_torneio.png`) com `image-rendering: pixelated`, alternando em cortes limpos com rótulo fixo discreto no rodapé:
- `11 Dimensões Fixas · Combate Tático 2.0 · Mascotes Autônomos`
Sequential/interaction: yes — as 4 arenas alternam sequencialmente (~1.1s cada) com indicador de fase (`01/11`, `02/11`, `05/11`, `11/11`)
Audio intent: dinamismo controlado mostrando o jogo rodando de verdade
Audio-coupled idea: troca discreta de indicador sincronizada com cada corte
Transition mood: soft → Scene 4

### Scene 4 — Highlight 2: Engenharia & Arquitetura — 6s (12s–18s)
Título superior: `Construído com rigor de engenharia`.
Três cartões minimalistas entram em sequência (1-2-3) e permanecem visíveis por ~3.5s para leitura confortável:
1. `640×360 → 1080p` — Escala inteira 3× a 60 FPS
2. `Arquitetura Modular` — Dados puros em `levels/level_XX.py`
3. `361 Testes · CI Passing` — Qualidade e build `FakeID.exe`
Sequential/interaction: yes — 3 cartões de arquitetura chegam em sequência (0.4s entre cada) e seguram juntos até o fim da cena
Audio intent: credibilidade técnica e precisão
Audio-coupled idea: tick sutil e limpo na entrada de cada um dos 3 cartões
Transition mood: soft → Scene 5

### Scene 5 — Outro — 4s (18s–22s)
Monograma `F•ID` (`assets/ui/fake_id_symbol.png`) centralizado, título `Fake ID: Multiverse Adventure`, link `github.com/daniloofrs/Fake-id` e créditos discretos: `Danilo Marques · Gabriel Costa · João Marcelo`.
Sequential/interaction: none
Audio intent: fechamento elegante com fade-out completo
Audio-coupled idea: none
Transition mood: fade to black

**Music mood for this video:** polished / clean synth bed
**Audio summary:** Base musical eletrônica discreta com fade-in suave, acentos sutis sincronizados com a chegada dos cartões técnicos e encerramento em silêncio no outro.
