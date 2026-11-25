"""
Fase 1: The Last of Us
Arquivo de dados puro (sem lógica de jogo) conforme levels/SCHEMA.md.
3 Hordas progressivas de infectados (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "infectado", "x": 160, "y": 50, "vida": 20, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 240, "y": 90, "vida": 20, "vel": 0.80, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 190, "y": 140, "vida": 20, "vel": 0.82, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
]

HORDA_2 = [
    {"tipo": "infectado", "x": 140, "y": 45, "vida": 22, "vel": 0.84, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 270, "y": 50, "vida": 22, "vel": 0.88, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 165, "y": 85, "vida": 22, "vel": 0.82, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 190, "y": 145, "vida": 22, "vel": 0.86, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 280, "y": 150, "vida": 24, "vel": 0.90, "dano": 14, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
]

HORDA_3 = [
    {"tipo": "infectado", "x": 130, "y": 45, "vida": 24, "vel": 0.88, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 180, "y": 45, "vida": 24, "vel": 0.85, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 250, "y": 50, "vida": 26, "vel": 0.92, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 285, "y": 90, "vida": 26, "vel": 0.95, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 150, "y": 135, "vida": 24, "vel": 0.86, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 210, "y": 145, "vida": 24, "vel": 0.88, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 275, "y": 140, "vida": 26, "vel": 0.92, "dano": 15, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
]


LEVEL_DATA = {
    "id": 1,
    "nome": "The Last of Us",
    "background_color": (32, 38, 30),
    "background_image": "assets/fases/FASE-1-TLOU.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_01.png",
    "cor_parede": (50, 56, 46),
    "cor_borda": (34, 40, 32),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (cobre a faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (80, 40, 24, 60),     # Prédio desabado
        (220, 80, 24, 60),    # Carro abandonado
        (130, 110, 60, 16),   # Barricada
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 235, "y": 55},
        {"x": 135, "y": 145},
    ],
"spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 1"
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "vida_max": 20,
            "resistencia": 0.10
        },
        "itens": [],
        "mascotes": []
    },
    "hazards": [
        {"tipo": "esporos", "x": 150, "y": 80, "largura": 24, "altura": 16, "dano": 8, "efeito": "dano_continuo", "cor": (80, 120, 60)}
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "chuva_esporos",
        "intensidade": 2,
        "cor": (120, 180, 80),
        "duracao": 180,
        "dano": 4,
    },
}
