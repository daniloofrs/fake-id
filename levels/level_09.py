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
    {"tipo": "brinquedo_mutante", "x": 110, "y": 45, "vida": 78, "vel": 0.96, "dano": 23, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 170, "y": 45, "vida": 68, "vel": 0.94, "dano": 26, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "robo_pilhas", "x": 255, "y": 50, "vida": 95, "vel": 0.85, "dano": 25, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 280, "y": 90, "vida": 80, "vel": 0.96, "dano": 23, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "soldado_plastico", "x": 110, "y": 135, "vida": 68, "vel": 0.94, "dano": 26, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "robo_pilhas", "x": 180, "y": 135, "vida": 95, "vel": 0.85, "dano": 25, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
    {"tipo": "brinquedo_mutante", "x": 255, "y": 135, "vida": 80, "vel": 0.96, "dano": 23, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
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
        (125, 36, 14, 18),    # Bloco Lego Vermelho Superior 1
        (125, 54, 14, 18),    # Bloco Lego Azul Superior 1
        (125, 72, 14, 18),    # Bloco Lego Amarelo Médio 1
        (125, 96, 14, 18),    # Bloco Lego Verde Inferior 1
        (125, 114, 14, 18),   # Bloco Lego Azul Inferior 1
        (125, 132, 14, 18),   # Bloco Lego Vermelho Base 1
        (155, 42, 14, 16),    # Bloco Lego Amarelo Centro Superior
        (155, 76, 14, 16),    # Bloco Lego Vermelho Centro 1
        (155, 92, 14, 16),    # Bloco Lego Azul Centro 2
        (155, 126, 14, 16),   # Bloco Lego Verde Centro Inferior
        (185, 36, 14, 18),    # Bloco Lego Verde Superior 2
        (185, 54, 14, 18),    # Bloco Lego Amarelo Superior 2
        (185, 72, 14, 18),    # Bloco Lego Vermelho Médio 2
        (185, 96, 14, 18),    # Bloco Lego Azul Inferior 2
        (185, 114, 14, 18),   # Bloco Lego Verde Inferior 2
        (185, 132, 14, 18),   # Bloco Lego Amarelo Base 2
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 225, "y": 55},
        {"x": 155, "y": 145},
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
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "chuva_brinquedos",
        "intensidade": 2,
        "cor": (255, 200, 60),
        "duracao": 180,
        "dano": 6,
    },
    "cameos_fundo": [
        {"id": "poster_pizza_planet", "x": 18, "y": 20, "largura": 14, "altura": 12, "cor": (240, 80, 60), "forma": "cartaz", "rotulo": "PIZZA PLT", "colisao": False},
        {"id": "cubo_andy_abc", "x": 290, "y": 150, "largura": 12, "altura": 12, "cor": (245, 205, 65), "forma": "bloco", "rotulo": "ANDY", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "sem_uso_supremo",
        "bonus_pts": 750,
        "titulo_pt": "Brinquedo Clássico (Sem Supremo)",
        "titulo_en": "Classic Toy (No Ultimate)",
    },
}
