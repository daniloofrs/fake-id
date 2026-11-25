"""
Fase 4: Five Nights at Freddy's
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de animatrônicos (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "bonnie", "x": 120, "y": 45, "vida": 34, "vel": 0.74, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "foxy", "x": 200, "y": 90, "vida": 30, "vel": 1.05, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "chica", "x": 120, "y": 135, "vida": 34, "vel": 0.74, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
]

HORDA_2 = [
    {"tipo": "bonnie", "x": 115, "y": 50, "vida": 36, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "chica", "x": 260, "y": 50, "vida": 36, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "freddy", "x": 185, "y": 90, "vida": 42, "vel": 0.72, "dano": 24, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "chica", "x": 115, "y": 130, "vida": 36, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "bonnie", "x": 260, "y": 130, "vida": 36, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
]

HORDA_3 = [
    {"tipo": "foxy", "x": 110, "y": 45, "vida": 32, "vel": 1.10, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "bonnie", "x": 165, "y": 45, "vida": 38, "vel": 0.78, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "freddy", "x": 255, "y": 50, "vida": 45, "vel": 0.75, "dano": 25, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "foxy", "x": 280, "y": 90, "vida": 34, "vel": 1.12, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "chica", "x": 110, "y": 135, "vida": 38, "vel": 0.78, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "bonnie", "x": 175, "y": 135, "vida": 38, "vel": 0.78, "dano": 22, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
    {"tipo": "freddy", "x": 255, "y": 135, "vida": 45, "vel": 0.75, "dano": 25, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
]

LEVEL_DATA = {
    "id": 4,
    "nome": "Five Nights at Freddy's",
    "background_color": (22, 18, 25),
    "background_image": "assets/fases/fase-4-FNAF.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_04.png",
    "cor_parede": (40, 32, 45),
    "cor_borda": (25, 20, 30),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 45, 28, 22),     # Mesa da pizzaria 1
        (65, 110, 28, 22),    # Mesa da pizzaria 2
        (155, 45, 28, 22),    # Mesa da pizzaria 3
        (155, 110, 28, 22),   # Mesa da pizzaria 4
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 215, "y": 35},
        {"x": 165, "y": 145},
    ],
"spawn_jogador": (35, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 263,
        "y": 38,
        "largura": 24,
        "altura": 24,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 4 (Palco FNAF)",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {},
        "itens": [],
        "mascotes": ["Mascote do Freddy"],
    },
    "hazards": [
        {"tipo": "eletricidade", "x": 150, "y": 80, "largura": 20, "altura": 20, "dano": 10, "efeito": "dano_continuo", "cor": (100, 180, 255)}
    ],
    "iluminacao": {
        "escura": True,
        "raio_player": 36,
        "cor_escuridao": (10, 8, 12, 230),
        "luzes": [
            {"pos": (160, 90), "raio": 28},
        ],
    },
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "apagao_estatico",
        "intensidade": 2,
        "cor": (180, 180, 220),
        "duracao": 180,
        "dano": 5,
    },
    "cameos_fundo": [
        {"id": "poster_celebrate", "x": 22, "y": 20, "largura": 12, "altura": 14, "cor": (180, 130, 70), "forma": "cartaz", "rotulo": "CELEBRATE!", "colisao": False},
        {"id": "cam_01a", "x": 292, "y": 20, "largura": 10, "altura": 8, "cor": (120, 130, 145), "forma": "camera", "rotulo": "CAM 01A", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "sem_uso_supremo",
        "bonus_pts": 600,
        "titulo_pt": "Turno Silencioso (Sem Supremo)",
        "titulo_en": "Quiet Shift (No Ultimate)",
    },
}
