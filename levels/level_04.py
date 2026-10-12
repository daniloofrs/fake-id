"""
Fase 4: Five Nights at Freddy's
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Mascote do Freddy (suporte passivo com disparo automático à distância).
"""

LEVEL_DATA = {
    "id": 4,
    "nome": "Five Nights at Freddy's",
    "background_color": (28, 22, 34),  # Escuro / pizzaria abandonada
    "background_image": "assets/fases/fase-4-FNAF.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_04.png",
    "cor_parede": (38, 32, 44),
    "cor_borda": (22, 18, 28),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (80, 40, 30, 20),     # Mesa de festa 1
        (80, 120, 30, 20),    # Mesa de festa 2
        (210, 40, 30, 20),    # Mesa de festa 3
        (210, 120, 30, 20),   # Mesa de festa 4
        (145, 65, 30, 50),    # Palco dos animatrônicos
    ],
    "spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 4",
    },
    "inimigos": [
        {
            "tipo": "bonnie",
            "x": 120,
            "y": 45,
            "vida": 34,
            "vel": 0.74,
            "dano": 20,
            "sprite": "assets/Personagens/Freddy - Fase 4.png",
        },
        {
            "tipo": "chica",
            "x": 120,
            "y": 135,
            "vida": 34,
            "vel": 0.74,
            "dano": 20,
            "sprite": "assets/Personagens/Freddy - Fase 4.png",
        },
        {
            "tipo": "foxy",
            "x": 190,
            "y": 90,
            "vida": 30,
            "vel": 1.05,
            "dano": 18,
            "sprite": "assets/Personagens/Freddy - Fase 4.png",
        },
        {
            "tipo": "freddy_animatronico",
            "x": 260,
            "y": 50,
            "vida": 42,
            "vel": 0.70,
            "dano": 22,
            "sprite": "assets/Personagens/Freddy - Fase 4.png",
        },
        {
            "tipo": "bonnie",
            "x": 260,
            "y": 130,
            "vida": 34,
            "vel": 0.74,
            "dano": 20,
            "sprite": "assets/Personagens/Freddy - Fase 4.png",
        },
    ],
    "recompensa": {
        "atributos": {},
        "itens": [],
        "mascotes": ["Mascote do Freddy"],
    },
    "hazards": [
        {"tipo": "eletricidade", "x": 160, "y": 60, "largura": 16, "altura": 16, "dano": 10, "efeito": "dano_continuo", "cor": (60, 100, 200)}
    ],
    "iluminacao": {
        "escura": True,
        "raio_player": 46,
        "cor_escuridao": (8, 6, 16, 220),
        "luzes": [
            {"pos": (160, 60), "raio": 26},
            {"pos": (160, 90), "raio": 20},
        ],
    },
}
