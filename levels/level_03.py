"""
Fase 3: Minecraft
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Defesa (+0.15 resistência) + Picareta de Diamante (destrói obstáculos marcados).
"""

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
    "inimigos": [
        {
            "tipo": "zumbi",
            "x": 110,
            "y": 50,
            "vida": 28,
            "vel": 0.68,
            "dano": 18,
            "sprite": "assets/Personagens/Creeper - Fase 3.png",
        },
        {
            "tipo": "zumbi",
            "x": 110,
            "y": 130,
            "vida": 28,
            "vel": 0.68,
            "dano": 18,
            "sprite": "assets/Personagens/Creeper - Fase 3.png",
        },
        {
            "tipo": "creeper",
            "x": 170,
            "y": 45,
            "vida": 32,
            "vel": 0.80,
            "dano": 20,
            "sprite": "assets/Personagens/Creeper - Fase 3.png",
        },
        {
            "tipo": "creeper",
            "x": 170,
            "y": 135,
            "vida": 32,
            "vel": 0.80,
            "dano": 20,
            "sprite": "assets/Personagens/Creeper - Fase 3.png",
        },
        {
            "tipo": "esqueleto",
            "x": 250,
            "y": 90,
            "vida": 30,
            "vel": 0.75,
            "dano": 18,
            "sprite": "assets/Personagens/Creeper - Fase 3.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "resistencia": 0.15,
        },
        "itens": ["Picareta de Diamante"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "lava", "x": 140, "y": 80, "largura": 24, "altura": 18, "dano": 12, "efeito": "dano_imediato", "cor": (230, 80, 20)}
    ],
}
