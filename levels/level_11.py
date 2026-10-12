"""
Fase 11: Street Fighter
Arquivo de dados puro conforme levels/SCHEMA.md.
Batalha Final contra Shadow McLovin (versão sombria de McLovin).
Recompensa: Multiverso restaurado (sem atributos extras).
"""

LEVEL_DATA = {
    "id": 11,
    "nome": "Street Fighter",
    "background_color": (35, 20, 45),  # Arena de torneio sob céu de crepúsculo púrpura
    "background_image": "assets/fases/FASE-11-STREET.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_11.png",
    "cor_parede": (65, 48, 36),
    "cor_borda": (42, 30, 22),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (50, 40, 20, 20),     # Tambor de óleo / pilar do dojô 1
        (50, 125, 20, 20),    # Tambor de óleo / pilar do dojô 2
        (250, 40, 20, 20),    # Estátua de pedra tradicional 1
        (250, 125, 20, 20),   # Estátua de pedra tradicional 2
    ],
    "spawn_jogador": (45, 95),
    "objetivo": {
        "tipo": "derrotar_chefe",
        "nome": "Derrotar Shadow McLovin",
    },
    "inimigos": [
        {
            "tipo": "shadow_mclovin",
            "chefe": True,
            "x": 240,
            "y": 95,
            "vida": 250,
            "vel": 1.15,
            "dano": 25,
            "sprite": "assets/Personagens/Shadow McLovin - Fase 11.png",
        },
        {
            "tipo": "clone_sombrio",
            "x": 210,
            "y": 55,
            "vida": 35,
            "vel": 0.85,
            "dano": 12,
            "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png",
        },
        {
            "tipo": "clone_sombrio",
            "x": 210,
            "y": 135,
            "vida": 35,
            "vel": 0.85,
            "dano": 12,
            "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png",
        },
    ],
    "recompensa": {
        "atributos": {},
        "itens": [],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "fogo", "x": 160, "y": 140, "largura": 24, "altura": 14, "dano": 12, "efeito": "dano_imediato", "cor": (140, 30, 200)}
    ],
}
