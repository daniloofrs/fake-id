"""
Fase 5: Sonic
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Velocidade máxima (+0.5 vel) + Mascote do Tails (suporte passivo de agilidade).
"""

LEVEL_DATA = {
    "id": 5,
    "nome": "Sonic",
    "background_color": (32, 75, 130),  # Azul vibrante / Green Hill Zone
    "background_image": "assets/fases/FASE-5-SONIC.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_05.png",
    "cor_parede": (90, 50, 30),
    "cor_borda": (60, 30, 18),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 45, 20, 45),     # Pilar quadriculado 1
        (65, 110, 20, 45),    # Pilar quadriculado 2
        (150, 75, 25, 40),    # Loop central de terra
        (225, 45, 20, 45),    # Pilar quadriculado 3
        (225, 110, 20, 45),   # Pilar quadriculado 4
    ],
    "spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 5",
    },
    "inimigos": [
        {
            "tipo": "motobug",
            "x": 110,
            "y": 45,
            "vida": 32,
            "vel": 0.95,
            "dano": 18,
            "sprite": "assets/Personagens/Badnik - Fase 5.png",
        },
        {
            "tipo": "motobug",
            "x": 110,
            "y": 135,
            "vida": 32,
            "vel": 0.95,
            "dano": 18,
            "sprite": "assets/Personagens/Badnik - Fase 5.png",
        },
        {
            "tipo": "buzz_bomber",
            "x": 185,
            "y": 50,
            "vida": 30,
            "vel": 1.15,
            "dano": 20,
            "sprite": "assets/Personagens/Badnik - Fase 5.png",
        },
        {
            "tipo": "crabmeat",
            "x": 185,
            "y": 130,
            "vida": 40,
            "vel": 0.85,
            "dano": 22,
            "sprite": "assets/Personagens/Badnik - Fase 5.png",
        },
        {
            "tipo": "buzz_bomber",
            "x": 255,
            "y": 90,
            "vida": 32,
            "vel": 1.15,
            "dano": 20,
            "sprite": "assets/Personagens/Badnik - Fase 5.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "vel": 0.5,
        },
        "itens": [],
        "mascotes": ["Mascote do Tails"],
    },
    "hazards": [
        {"tipo": "mola", "x": 130, "y": 90, "largura": 14, "altura": 14, "dano": 0, "efeito": "impulso", "impulso_x": 4.5, "impulso_y": -2.0, "cor": (220, 40, 40)}
    ],
}
