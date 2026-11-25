"""
Fase 5: Sonic the Hedgehog
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de Badniks e Robôs Voadores (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "motobug", "x": 120, "y": 45, "vida": 32, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "buzz_bomber", "x": 190, "y": 90, "vida": 30, "vel": 1.15, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "motobug", "x": 120, "y": 135, "vida": 32, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
]

HORDA_2 = [
    {"tipo": "motobug", "x": 110, "y": 50, "vida": 34, "vel": 0.98, "dano": 18, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "buzz_bomber", "x": 185, "y": 50, "vida": 32, "vel": 1.18, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "robo_pilhas", "x": 250, "y": 90, "vida": 38, "vel": 1.05, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "buzz_bomber", "x": 185, "y": 130, "vida": 32, "vel": 1.18, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "motobug", "x": 110, "y": 130, "vida": 34, "vel": 0.98, "dano": 18, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
]

HORDA_3 = [
    {"tipo": "buzz_bomber", "x": 105, "y": 45, "vida": 35, "vel": 1.20, "dano": 22, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "motobug", "x": 160, "y": 45, "vida": 36, "vel": 1.02, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "robo_pilhas", "x": 260, "y": 50, "vida": 40, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "buzz_bomber", "x": 280, "y": 90, "vida": 36, "vel": 1.22, "dano": 22, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "motobug", "x": 105, "y": 135, "vida": 36, "vel": 1.02, "dano": 20, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "buzz_bomber", "x": 170, "y": 135, "vida": 35, "vel": 1.20, "dano": 22, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
    {"tipo": "robo_pilhas", "x": 260, "y": 135, "vida": 40, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
]

LEVEL_DATA = {
    "id": 5,
    "nome": "Sonic the Hedgehog",
    "background_color": (30, 60, 110),
    "background_image": "assets/fases/FASE-5-SONIC.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_05.png",
    "cor_parede": (40, 95, 160),
    "cor_borda": (20, 50, 90),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (75, 50, 18, 25),     # Loop / rampa 1
        (75, 105, 18, 25),    # Loop / rampa 2
        (225, 50, 18, 25),    # Caixa de itens / totem 1
        (225, 105, 18, 25),   # Caixa de itens / totem 2
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 235, "y": 35},
        {"x": 165, "y": 115},
    ],
"spawn_jogador": (35, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 5",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "vel": 0.5,
        },
        "itens": [],
        "mascotes": ["Mascote do Tails"],
    },
    "hazards": [
        {"tipo": "espinhos", "x": 150, "y": 75, "largura": 20, "altura": 14, "dano": 10, "efeito": "dano_imediato", "cor": (180, 190, 205)}
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "rajada_supersonica",
        "intensidade": 3,
        "cor": (80, 180, 255),
        "duracao": 180,
        "dano": 5,
    },
    "cameos_fundo": [
        {"id": "star_post", "x": 20, "y": 22, "largura": 10, "altura": 14, "cor": (60, 160, 255), "forma": "totem", "rotulo": "CHECKPOINT", "colisao": False},
        {"id": "anel_gigante_fundo", "x": 288, "y": 22, "largura": 12, "altura": 12, "cor": (255, 215, 0), "forma": "anel", "rotulo": "GREEN HILL", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "tempo_alvo",
        "meta": 45,
        "bonus_pts": 650,
        "titulo_pt": "Velocidade Sônica (<45s)",
        "titulo_en": "Sonic Speed (<45s)",
    },
}
