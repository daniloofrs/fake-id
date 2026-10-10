"""
Fase 1: The Last of Us
Arquivo de dados puro (sem lógica de jogo) conforme levels/SCHEMA.md.
"""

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
    "inimigos": [
        {
            "tipo": "infectado",
            "x": 140,
            "y": 45,
            "vida": 20,
            "vel": 0.65,
            "dano": 15,
            "sprite": "assets/Personagens/Infectado - Fase 1.png"
        },
        {
            "tipo": "infectado",
            "x": 190,
            "y": 145,
            "vida": 20,
            "vel": 0.60,
            "dano": 15,
            "sprite": "assets/Personagens/Infectado - Fase 1.png"
        },
        {
            "tipo": "infectado",
            "x": 270,
            "y": 50,
            "vida": 25,
            "vel": 0.70,
            "dano": 15,
            "sprite": "assets/Personagens/Infectado - Fase 1.png"
        },
        {
            "tipo": "infectado",
            "x": 165,
            "y": 85,
            "vida": 20,
            "vel": 0.55,
            "dano": 15,
            "sprite": "assets/Personagens/Infectado - Fase 1.png"
        },
        {
            "tipo": "infectado",
            "x": 280,
            "y": 150,
            "vida": 25,
            "vel": 0.65,
            "dano": 15,
            "sprite": "assets/Personagens/Infectado - Fase 1.png"
        }
    ],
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
    ]
}
