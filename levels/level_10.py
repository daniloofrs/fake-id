"""
Fase 10: Jurassic Park
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de dinossauros ferozes e Carnotauro Alfa (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "velociraptor", "x": 120, "y": 45, "vida": 60, "vel": 1.25, "dano": 28, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 190, "y": 90, "vida": 60, "vel": 1.25, "dano": 28, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 120, "y": 135, "vida": 60, "vel": 1.25, "dano": 28, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
]

HORDA_2 = [
    {"tipo": "velociraptor", "x": 115, "y": 50, "vida": 65, "vel": 1.28, "dano": 22, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "dilofossauro", "x": 260, "y": 50, "vida": 72, "vel": 1.15, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 185, "y": 90, "vida": 65, "vel": 1.28, "dano": 22, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 115, "y": 130, "vida": 65, "vel": 1.28, "dano": 22, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "dilofossauro", "x": 260, "y": 130, "vida": 72, "vel": 1.15, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
]

HORDA_3 = [
    {"tipo": "velociraptor", "x": 110, "y": 45, "vida": 70, "vel": 1.30, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "dilofossauro", "x": 165, "y": 45, "vida": 75, "vel": 1.18, "dano": 24, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "carnotauro_alfa", "x": 255, "y": 90, "vida": 140, "vel": 1.05, "dano": 42, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 280, "y": 50, "vida": 70, "vel": 1.30, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 110, "y": 135, "vida": 70, "vel": 1.30, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "dilofossauro", "x": 175, "y": 135, "vida": 75, "vel": 1.18, "dano": 24, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
    {"tipo": "velociraptor", "x": 280, "y": 135, "vida": 70, "vel": 1.30, "dano": 23, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
]

LEVEL_DATA = {
    "id": 10,
    "nome": "Jurassic Park",
    "background_color": (28, 42, 25),
    "background_image": "assets/fases/FASE-10-JURASSIC.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_10.png",
    "cor_parede": (45, 68, 40),
    "cor_borda": (28, 45, 25),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (70, 38, 14, 40),     # Cerca eletrificada alta voltagem 1
        (70, 105, 14, 40),    # Cerca eletrificada alta voltagem 2
        (230, 38, 14, 40),    # Cerca eletrificada alta voltagem 3
        (230, 105, 14, 40),   # Cerca eletrificada alta voltagem 4
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 215, "y": 55},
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
        "nome": "Fragmento Dimensional 10",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "resistencia": 0.15,
        },
        "itens": [],
        "mascotes": [
            "Mascote de Dinossauro",
        ],
    },
    "hazards": [
        {"tipo": "cerca_eletrica", "x": 68, "y": 36, "largura": 18, "altura": 44, "dano": 8, "efeito": "choque", "cor": (100, 200, 255)},
        {"tipo": "cerca_eletrica", "x": 68, "y": 103, "largura": 18, "altura": 44, "dano": 8, "efeito": "choque", "cor": (100, 200, 255)},
        {"tipo": "cerca_eletrica", "x": 228, "y": 36, "largura": 18, "altura": 44, "dano": 8, "efeito": "choque", "cor": (100, 200, 255)},
        {"tipo": "cerca_eletrica", "x": 228, "y": 103, "largura": 18, "altura": 44, "dano": 8, "efeito": "choque", "cor": (100, 200, 255)},
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "tempestade_tropical",
        "intensidade": 3,
        "cor": (110, 190, 240),
        "duracao": 180,
        "dano": 8,
    },
    "cameos_fundo": [
        {"id": "placa_10000v", "x": 18, "y": 20, "largura": 14, "altura": 10, "cor": (245, 205, 45), "forma": "placa", "rotulo": "10.000 V", "colisao": False},
        {"id": "pegada_trex", "x": 286, "y": 148, "largura": 14, "altura": 12, "cor": (85, 100, 75), "forma": "marca", "rotulo": "T-REX", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "tempo_alvo",
        "meta": 50,
        "bonus_pts": 800,
        "titulo_pt": "Fuga Jurássica (<50s)",
        "titulo_en": "Jurassic Escape (<50s)",
    },
}
