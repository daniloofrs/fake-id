"""
Fase 9: Toy Story
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Aumento de vida máxima (+30 vida_max) + Mascote do Woody.
"""

LEVEL_DATA = {
    "id": 9,
    "nome": "Toy Story",
    "background_color": (45, 38, 55),  # Quarto de brinquedos infantil com piso de madeira escura
    "background_image": "assets/fases/FASE-9-TOY-STORY.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_09.png",
    "cor_parede": (75, 55, 38),
    "cor_borda": (50, 35, 22),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (55, 30, 35, 35),     # Caixa de blocos de montar (LEGO)
        (55, 115, 35, 35),    # Caminhão de brinquedo quebrado
        (140, 60, 40, 60),    # Cama de solteiro (obstáculo central grande)
        (230, 30, 30, 30),    # Balde de soldadinhos verdes
        (230, 120, 30, 30),   # Livro infantil aberto
    ],
    "spawn_jogador": (30, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 285,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 9",
    },
    "inimigos": [
        {
            "tipo": "soldado_plastico",
            "x": 105,
            "y": 45,
            "vida": 50,
            "vel": 0.85,
            "dano": 25,
            "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        },
        {
            "tipo": "soldado_plastico",
            "x": 105,
            "y": 135,
            "vida": 50,
            "vel": 0.85,
            "dano": 25,
            "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        },
        {
            "tipo": "brinquedo_mutante",
            "x": 200,
            "y": 50,
            "vida": 68,
            "vel": 0.92,
            "dano": 30,
            "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        },
        {
            "tipo": "brinquedo_mutante",
            "x": 200,
            "y": 130,
            "vida": 68,
            "vel": 0.92,
            "dano": 30,
            "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        },
        {
            "tipo": "robo_pilhas",
            "x": 260,
            "y": 90,
            "vida": 75,
            "vel": 0.72,
            "dano": 32,
            "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        },
    ],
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
