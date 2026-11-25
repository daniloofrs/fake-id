"""
Fase 7: Halloween / Sexta-Feira 13
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de Slashers implacáveis com dificuldade aumentada (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "psicopata_mascarado", "x": 125, "y": 45, "vida": 65, "vel": 0.95, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "stalker_noturno", "x": 200, "y": 90, "vida": 62, "vel": 1.10, "dano": 30, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "psicopata_mascarado", "x": 125, "y": 135, "vida": 65, "vel": 0.95, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
]

HORDA_2 = [
    {"tipo": "psicopata_mascarado", "x": 115, "y": 50, "vida": 70, "vel": 0.98, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "stalker_noturno", "x": 260, "y": 50, "vida": 68, "vel": 1.12, "dano": 30, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "assassino_implacavel", "x": 190, "y": 90, "vida": 80, "vel": 0.85, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "psicopata_mascarado", "x": 115, "y": 130, "vida": 70, "vel": 0.98, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "stalker_noturno", "x": 260, "y": 130, "vida": 68, "vel": 1.12, "dano": 30, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
]

HORDA_3 = [
    {"tipo": "stalker_noturno", "x": 110, "y": 45, "vida": 72, "vel": 1.15, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "psicopata_mascarado", "x": 170, "y": 45, "vida": 75, "vel": 1.02, "dano": 30, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "assassino_implacavel", "x": 255, "y": 50, "vida": 68, "vel": 0.88, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "stalker_noturno", "x": 285, "y": 90, "vida": 74, "vel": 1.15, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "psicopata_mascarado", "x": 110, "y": 135, "vida": 75, "vel": 1.02, "dano": 30, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "assassino_implacavel", "x": 180, "y": 135, "vida": 68, "vel": 0.88, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
    {"tipo": "stalker_noturno", "x": 255, "y": 135, "vida": 74, "vel": 1.15, "dano": 28, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
]

LEVEL_DATA = {
    "id": 7,
    "nome": "Halloween",
    "background_color": (28, 16, 20),
    "background_image": "assets/fases/FASE-7-SLASHER.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_07.png",
    "cor_parede": (48, 28, 36),
    "cor_borda": (30, 18, 24),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 38, 28, 32),     # Cabana de madeira do acampamento 1
        (65, 108, 28, 32),    # Cabana de madeira do acampamento 2
        (225, 38, 28, 32),    # Cabana de madeira do acampamento 3
        (225, 108, 28, 32),   # Cabana de madeira do acampamento 4
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 215, "y": 55},
        {"x": 165, "y": 115},
    ],
"spawn_jogador": (35, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 7",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "vel": 0.3,
        },
        "itens": ["Faca do Michael Myers"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "fogueira", "x": 150, "y": 80, "largura": 20, "altura": 20, "dano": 6, "efeito": "dano_continuo", "cor": (255, 120, 30)},
        {"tipo": "armadilha", "x": 153, "y": 130, "largura": 14, "altura": 14, "dano": 12, "efeito": "dano_imediato", "cor": (130, 130, 140)},
    ],
    "iluminacao": {
        "escura": True,
        "raio_player": 44,
        "cor_escuridao": (14, 8, 12, 225),
        "luzes": [
            {"pos": (160, 90), "raio": 52},
            {"pos": (79, 72), "raio": 26},
            {"pos": (239, 72), "raio": 26},
        ],
    },
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "tempestade_relampago",
        "intensidade": 3,
        "cor": (220, 230, 255),
        "duracao": 180,
        "dano": 7,
    },
    "cameos_fundo": [
        {"id": "placa_crystal_lake", "x": 20, "y": 20, "largura": 16, "altura": 10, "cor": (130, 95, 65), "forma": "placa", "rotulo": "CRYSTAL LK", "colisao": False},
        {"id": "abobora_80s", "x": 288, "y": 150, "largura": 10, "altura": 10, "cor": (245, 130, 30), "forma": "lanterna", "rotulo": "31 OUT", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "sem_dash",
        "bonus_pts": 700,
        "titulo_pt": "Sobrevivente Frio (Sem Dash)",
        "titulo_en": "Cold Survivor (No Dash)",
    },
}

