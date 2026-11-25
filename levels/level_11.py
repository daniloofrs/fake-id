"""
Fase 11: Street Fighter
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas do Torneio Multiversal contra Clones Sombrios e Batalha Final contra Shadow McLovin.
Recompensa: Multiverso restaurado (sem atributos extras).
"""

HORDA_1 = [
    {"tipo": "clone_sombrio", "x": 140, "y": 55, "vida": 55, "vel": 1.05, "dano": 20, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 220, "y": 95, "vida": 55, "vel": 1.05, "dano": 20, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 140, "y": 135, "vida": 55, "vel": 1.05, "dano": 20, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
]

HORDA_2 = [
    {"tipo": "clone_sombrio", "x": 120, "y": 50, "vida": 65, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 240, "y": 50, "vida": 65, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 180, "y": 95, "vida": 68, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 120, "y": 140, "vida": 65, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 240, "y": 140, "vida": 65, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
]

HORDA_3 = [
    {"tipo": "clone_sombrio", "x": 130, "y": 55, "vida": 70, "vel": 1.10, "dano": 24, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 130, "y": 135, "vida": 70, "vel": 1.10, "dano": 24, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {"tipo": "clone_sombrio", "x": 250, "y": 95, "vida": 70, "vel": 1.10, "dano": 24, "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png"},
    {
        "tipo": "shadow_mclovin",
        "chefe": True,
        "x": 200,
        "y": 95,
        "vida": 420,
        "vel": 1.25,
        "dano": 30,
        "sprite": "assets/Personagens/Shadow McLovin - Fase 11.png",
    },
]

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
        "props": [
        {"x": 25, "y": 35},
        {"x": 225, "y": 35},
        {"x": 145, "y": 155},
    ],
"spawn_jogador": (45, 95),
    "objetivo": {
        "tipo": "derrotar_chefe",
        "nome": "Derrotar Shadow McLovin",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {},
        "itens": [],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "fogo", "x": 160, "y": 140, "largura": 24, "altura": 14, "dano": 12, "efeito": "dano_imediato", "cor": (140, 30, 200)}
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "distorcao_multiversal",
        "intensidade": 4,
        "cor": (255, 120, 220),
        "duracao": 240,
        "dano": 10,
    },
    "cameos_fundo": [
        {"id": "faixa_suzaku", "x": 18, "y": 20, "largura": 16, "altura": 10, "cor": (220, 60, 80), "forma": "estandarte", "rotulo": "ROUND 1", "colisao": False},
        {"id": "estandarte_fake_id", "x": 286, "y": 20, "largura": 14, "altura": 12, "cor": (255, 215, 0), "forma": "cartaz", "rotulo": "FAKE ID", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "combo_minimo",
        "meta": 15,
        "bonus_pts": 1000,
        "titulo_pt": "Mestre do Multiverso (Combo 15+)",
        "titulo_en": "Multiverse Master (Combo 15+)",
    },
}
