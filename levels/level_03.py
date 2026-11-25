"""
Fase 3: Minecraft
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de Creepers e Zumbis (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "zumbi", "x": 120, "y": 50, "vida": 28, "vel": 0.68, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 200, "y": 90, "vida": 26, "vel": 0.80, "dano": 22, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "zumbi", "x": 130, "y": 130, "vida": 28, "vel": 0.68, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
]

HORDA_2 = [
    {"tipo": "zumbi", "x": 110, "y": 50, "vida": 30, "vel": 0.70, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 250, "y": 50, "vida": 28, "vel": 0.82, "dano": 22, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 170, "y": 90, "vida": 28, "vel": 0.82, "dano": 22, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "zumbi", "x": 110, "y": 130, "vida": 30, "vel": 0.70, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 250, "y": 130, "vida": 28, "vel": 0.82, "dano": 22, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
]

HORDA_3 = [
    {"tipo": "zumbi", "x": 105, "y": 45, "vida": 34, "vel": 0.72, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 160, "y": 45, "vida": 30, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 260, "y": 50, "vida": 30, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "zumbi", "x": 280, "y": 90, "vida": 35, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 105, "y": 135, "vida": 30, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "zumbi", "x": 175, "y": 135, "vida": 34, "vel": 0.72, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
    {"tipo": "creeper", "x": 260, "y": 135, "vida": 30, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
]

LEVEL_DATA = {
    "id": 3,
    "nome": "Minecraft",
    "background_color": (38, 58, 30),  # Verde terra / blocos de grama
    "background_image": "assets/fases/FASE-3-MINECRAFT.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_03.png",
    "cor_parede": (70, 70, 70),
    "cor_borda": (45, 45, 45),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (60, 40, 24, 24),     # Bloco de pedra 1
        (60, 116, 24, 24),    # Bloco de pedra 2
        (220, 40, 24, 24),    # Bloco de pedra 3
        (220, 116, 24, 24),   # Bloco de pedra 4
        (140, 70, 20, 40),    # Construção de blocos central
    ],
    "paredes_destrutiveis": [
        (190, 80, 16, 20),    # Bloco de minério que pode ser quebrado com picareta
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 255, "y": 55},
        {"x": 155, "y": 135},
    ],
"spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 3",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "resistencia": 0.15,
        },
        "itens": ["Picareta de Diamante"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "lava", "x": 140, "y": 60, "largura": 20, "altura": 14, "dano": 12, "efeito": "dano_continuo", "cor": (240, 100, 20)}
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "chuva_blocos",
        "intensidade": 2,
        "cor": (110, 160, 70),
        "duracao": 180,
        "dano": 6,
    },
    "cameos_fundo": [
        {"id": "tocha_redstone", "x": 16, "y": 20, "largura": 8, "altura": 12, "cor": (230, 50, 40), "forma": "tocha", "rotulo": "REDSTONE", "colisao": False},
        {"id": "placa_herobrine", "x": 286, "y": 20, "largura": 14, "altura": 10, "cor": (150, 120, 80), "forma": "placa", "rotulo": "SEM TSSSS", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "combo_minimo",
        "meta": 10,
        "bonus_pts": 550,
        "titulo_pt": "Combo Cúbico (10+)",
        "titulo_en": "Cubic Combo (10+)",
    },
}
