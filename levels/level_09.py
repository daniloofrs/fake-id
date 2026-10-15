"""
Fase 9: Toy Story
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de soldadinhos e brinquedos mecânicos de combate (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "soldado_plastico", "x": 120, "y": 45, "vida": 55, "vel": 0.90, "dano": 24, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 190, "y": 90, "vida": 55, "vel": 0.90, "dano": 24, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 120, "y": 135, "vida": 55, "vel": 0.90, "dano": 24, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
]

HORDA_2 = [
    {"tipo": "soldado_plastico", "x": 115, "y": 50, "vida": 60, "vel": 0.92, "dano": 25, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 260, "y": 50, "vida": 75, "vel": 0.95, "dano": 28, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 185, "y": 90, "vida": 62, "vel": 0.92, "dano": 25, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 115, "y": 130, "vida": 60, "vel": 0.92, "dano": 25, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 260, "y": 130, "vida": 75, "vel": 0.95, "dano": 28, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
]

HORDA_3 = [
    {"tipo": "brinquedo_mutante", "x": 110, "y": 45, "vida": 78, "vel": 0.96, "dano": 30, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 170, "y": 45, "vida": 68, "vel": 0.94, "dano": 26, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "robo_pilhas", "x": 255, "y": 50, "vida": 95, "vel": 0.85, "dano": 34, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 280, "y": 90, "vida": 80, "vel": 0.96, "dano": 30, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 110, "y": 135, "vida": 68, "vel": 0.94, "dano": 26, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "robo_pilhas", "x": 180, "y": 135, "vida": 95, "vel": 0.85, "dano": 34, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 255, "y": 135, "vida": 80, "vel": 0.96, "dano": 30, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
]

LEVEL_DATA = {
    "id": 9,
    "nome": "Toy Story",
    "background_color": (95, 168, 235),
    "background_image": "assets/fases/FASE-9-TOY-STORY.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_09.png",
    "cor_parede": (60, 80, 110),
    "cor_borda": (40, 55, 75),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 45, 18, 25),     # Caixa de brinquedos 1
        (65, 105, 18, 25),    # Caixa de brinquedos 2
        (235, 45, 18, 25),    # Caminhãozinho de madeira 1
        (235, 105, 18, 25),   # Caminhãozinho de madeira 2
    ],
    "paredes_destrutiveis": [
        (125, 42, 14, 20),    # Bloco Lego Vermelho 1
        (125, 62, 14, 20),    # Bloco Lego Azul 1
        (125, 102, 14, 20),   # Bloco Lego Amarelo 1
        (125, 122, 14, 20),   # Bloco Lego Verde 1
        (185, 42, 14, 20),    # Bloco Lego Amarelo 2
        (185, 62, 14, 20),    # Bloco Lego Vermelho 2
        (185, 102, 14, 20),   # Bloco Lego Verde 2
        (185, 122, 14, 20),   # Bloco Lego Azul 2
        (155, 82, 14, 16),    # Bloco Lego Central
    ],
    "spawn_jogador": (35, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 9",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "vida_max": 30,
        },
        "itens": [],
        "mascotes": [
            "Mascote do Woody",
        ],
    },
    "hazards": [
        {"tipo": "blocos", "x": 165, "y": 95, "largura": 16, "altura": 16, "dano": 8, "efeito": "dano_imediato", "cor": (240, 180, 40)}
    ],
}
