"""
Fase 7: Slasher
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Esquiva (+0.3 vel) + Faca do Michael Myers (ataque rápido de curto alcance).
"""

LEVEL_DATA = {
    "id": 7,
    "nome": "Slasher",
    "background_color": (32, 16, 20),  # Floresta sombria e nevoeiro sangrento
    "background_image": "assets/fases/FASE-7-SLASHER.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_07.png",
    "cor_parede": (42, 28, 25),
    "cor_borda": (26, 16, 15),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (70, 35, 24, 45),     # Árvore retorcida 1
        (70, 115, 24, 45),    # Árvore retorcida 2
        (150, 65, 35, 55),    # Cabana abandonada
        (230, 35, 24, 45),    # Cerca de madeira quebrada 1
        (230, 115, 24, 45),   # Cerca de madeira quebrada 2
    ],
    "spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 7",
    },
    "inimigos": [
        {
            "tipo": "psicopata_mascarado",
            "x": 115,
            "y": 45,
            "vida": 42,
            "vel": 0.88,
            "dano": 24,
            "sprite": "assets/Personagens/Slasher - Fase 7.png",
        },
        {
            "tipo": "psicopata_mascarado",
            "x": 115,
            "y": 135,
            "vida": 42,
            "vel": 0.88,
            "dano": 24,
            "sprite": "assets/Personagens/Slasher - Fase 7.png",
        },
        {
            "tipo": "assassino_implacavel",
            "x": 195,
            "y": 90,
            "vida": 55,
            "vel": 0.72,
            "dano": 30,
            "sprite": "assets/Personagens/Slasher - Fase 7.png",
        },
        {
            "tipo": "stalker_noturno",
            "x": 255,
            "y": 50,
            "vida": 40,
            "vel": 1.05,
            "dano": 26,
            "sprite": "assets/Personagens/Slasher - Fase 7.png",
        },
        {
            "tipo": "psicopata_mascarado",
            "x": 255,
            "y": 130,
            "vida": 42,
            "vel": 0.88,
            "dano": 24,
            "sprite": "assets/Personagens/Slasher - Fase 7.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "vel": 0.3,
        },
        "itens": ["Faca do Michael Myers"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "armadilha", "x": 155, "y": 100, "largura": 14, "altura": 14, "dano": 12, "efeito": "dano_imediato", "cor": (110, 110, 120)}
    ],
    "iluminacao": {
        "escura": True,
        "raio_player": 42,
        "cor_escuridao": (14, 8, 12, 225),
        "luzes": [
            {"pos": (150, 65), "raio": 24},
        ],
    },
}
