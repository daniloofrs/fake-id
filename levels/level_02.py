"""
Fase 2: God of War
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Ataque + Lâmina do Caos (alcance de ataque corpo a corpo maior).
"""

LEVEL_DATA = {
    "id": 2,
    "nome": "God of War",
    "background_color": (42, 45, 52),  # Cinza gélido / pedregoso nórdico
    "background_image": "assets/fases/FASE-2-GOW.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_02.png",
    "cor_parede": (60, 68, 80),
    "cor_borda": (40, 46, 56),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (70, 35, 20, 50),     # Ruína nórdica 1
        (230, 95, 20, 50),    # Ruína nórdica 2
        (150, 60, 30, 20),    # Altar de pedra central
        (150, 120, 30, 20),   # Pilar caído
    ],
    "spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 2",
    },
    "inimigos": [
        {
            "tipo": "draugr",
            "x": 120,
            "y": 45,
            "vida": 26,
            "vel": 0.70,
            "dano": 16,
            "sprite": "assets/Personagens/Draugr - Fase 2.png",
        },
        {
            "tipo": "draugr",
            "x": 120,
            "y": 135,
            "vida": 26,
            "vel": 0.68,
            "dano": 16,
            "sprite": "assets/Personagens/Draugr - Fase 2.png",
        },
        {
            "tipo": "guerreiro_nordico",
            "x": 190,
            "y": 90,
            "vida": 30,
            "vel": 0.75,
            "dano": 18,
            "sprite": "assets/Personagens/Draugr - Fase 2.png",
        },
        {
            "tipo": "draugr",
            "x": 260,
            "y": 50,
            "vida": 28,
            "vel": 0.72,
            "dano": 16,
            "sprite": "assets/Personagens/Draugr - Fase 2.png",
        },
        {
            "tipo": "draugr",
            "x": 260,
            "y": 130,
            "vida": 28,
            "vel": 0.72,
            "dano": 16,
            "sprite": "assets/Personagens/Draugr - Fase 2.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "ataque": 10,
        },
        "itens": ["Lâmina do Caos"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "fogo", "x": 160, "y": 70, "largura": 20, "altura": 20, "dano": 10, "efeito": "dano_imediato", "cor": (220, 70, 20)}
    ],
}
