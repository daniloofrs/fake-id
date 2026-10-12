"""
Fase 8: Clube da Luta
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Aumento de dano físico (+15 ataque).
"""

LEVEL_DATA = {
    "id": 8,
    "nome": "Clube da Luta",
    "background_color": (28, 22, 18),  # Porão escuro, piso de concreto sujo
    "background_image": "assets/fases/FASE-8-CLUBE-LUTA.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_08.png",
    "cor_parede": (48, 44, 40),
    "cor_borda": (32, 28, 26),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (90, 45, 14, 30),     # Pilar de sustentação 1
        (90, 115, 14, 30),    # Pilar de sustentação 2
        (210, 45, 14, 30),    # Pilar de sustentação 3
        (210, 115, 14, 30),   # Pilar de sustentação 4
        (145, 20, 30, 14),    # Caixotes de cerveja no canto
        (145, 150, 30, 14),   # Bancada de ferramentas
    ],
    "spawn_jogador": (45, 95),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 275,
        "y": 95,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 8",
    },
    "inimigos": [
        {
            "tipo": "lutador_clandestino",
            "x": 125,
            "y": 55,
            "vida": 48,
            "vel": 0.88,
            "dano": 26,
            "sprite": "assets/Personagens/Lutador - Fase 8.png",
        },
        {
            "tipo": "lutador_clandestino",
            "x": 125,
            "y": 135,
            "vida": 48,
            "vel": 0.88,
            "dano": 26,
            "sprite": "assets/Personagens/Lutador - Fase 8.png",
        },
        {
            "tipo": "pugilista_pesado",
            "x": 175,
            "y": 95,
            "vida": 65,
            "vel": 0.70,
            "dano": 34,
            "sprite": "assets/Personagens/Lutador - Fase 8.png",
        },
        {
            "tipo": "lutador_clandestino",
            "x": 235,
            "y": 60,
            "vida": 50,
            "vel": 0.90,
            "dano": 28,
            "sprite": "assets/Personagens/Lutador - Fase 8.png",
        },
        {
            "tipo": "lutador_clandestino",
            "x": 235,
            "y": 130,
            "vida": 50,
            "vel": 0.90,
            "dano": 28,
            "sprite": "assets/Personagens/Lutador - Fase 8.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "ataque": 15,
        },
        "itens": [],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "vapor", "x": 145, "y": 75, "largura": 18, "altura": 14, "dano": 8, "efeito": "dano_continuo", "cor": (180, 180, 200)}
    ],
}
