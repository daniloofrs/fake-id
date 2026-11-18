# Fake ID — Multiverso 8-Bit

## Vision
Action-brawler 16-bit em Python (`pygame-ce`) onde Fogell/McLovin atravessa 11 dimensões icônicas da cultura pop para derrotar o Shadow McLovin e retornar à festa.

## Core Architecture & Constraints
- **Resolução Lógica Interna:** `640x360` escalada para Full HD (`1920x1080` em 3x) com suporte dinâmico e `F11`.
- **Orçamento de Performance:** `60 FPS` constantes; proibido alocar `pygame.Surface(..., pygame.SRCALPHA)` ou instanciar fontes repetidamente dentro de `desenhar()`.
- **Meta de Apresentação Acadêmica:** Run completa das 11 dimensões em ~5 minutos (`~25–30s` por fase), com alta legibilidade de combate no telão e telemetria clara de desempenho.
- **Compatibilidade Headless:** `unittest` deve passar integralmente sob `SDL_VIDEODRIVER=dummy` e `SDL_AUDIODRIVER=dummy`.
- **Contratos Preservados:** `Player`, `Enemy`, `AudioManager`, `UI`, `GerenciadorEfeitos`, `save.py` e `rankings.py`.
