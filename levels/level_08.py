"""
Fase 8: Clube da Luta
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de lutadores agressivos com dificuldade elevada (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "lutador_clandestino", "x": 125, "y": 55, "vida": 65, "vel": 1.05, "dano": 28, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 200, "y": 90, "vida": 65, "vel": 1.05, "dano": 28, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 125, "y": 135, "vida": 65, "vel": 1.05, "dano": 28, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
]

HORDA_2 = [
    {"tipo": "lutador_clandestino", "x": 115, "y": 50, "vida": 70, "vel": 1.08, "dano": 30, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 260, "y": 50, "vida": 70, "vel": 1.08, "dano": 30, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "pugilista_pesado", "x": 185, "y": 90, "vida": 85, "vel": 0.88, "dano": 34, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 115, "y": 130, "vida": 70, "vel": 1.08, "dano": 30, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 260, "y": 130, "vida": 70, "vel": 1.08, "dano": 30, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
]

HORDA_3 = [
    {"tipo": "lutador_clandestino", "x": 110, "y": 45, "vida": 75, "vel": 1.12, "dano": 24, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "pugilista_pesado", "x": 170, "y": 45, "vida": 90, "vel": 0.90, "dano": 26, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 255, "y": 50, "vida": 75, "vel": 1.12, "dano": 24, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "pugilista_pesado", "x": 280, "y": 90, "vida": 92, "vel": 0.92, "dano": 26, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 110, "y": 135, "vida": 75, "vel": 1.12, "dano": 24, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "pugilista_pesado", "x": 180, "y": 135, "vida": 90, "vel": 0.90, "dano": 26, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
    {"tipo": "lutador_clandestino", "x": 255, "y": 135, "vida": 75, "vel": 1.12, "dano": 24, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
]

LEVEL_DATA = {
    "id": 8,
    "nome": "Clube da Luta",
    "background_color": (32, 26, 22),
    "background_image": "assets/fases/FASE-8-CLUBE-LUTA.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_08.png",
    "cor_parede": (55, 42, 32),
    "cor_borda": (36, 26, 18),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (70, 45, 16, 30),     # Coluna do porão 1
        (70, 105, 16, 30),    # Coluna do porão 2
        (230, 45, 16, 30),    # Coluna do porão 3
        (230, 105, 16, 30),   # Coluna do porão 4
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 225, "y": 35},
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
        "nome": "Fragmento Dimensional 8",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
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
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "fumaca_subterranea",
        "intensidade": 2,
        "cor": (170, 165, 160),
        "duracao": 180,
        "dano": 6,
    },
    "cameos_fundo": [
        {"id": "cartaz_paper_st", "x": 20, "y": 20, "largura": 12, "altura": 12, "cor": (235, 140, 165), "forma": "cartaz", "rotulo": "PAPER ST.", "colisao": False},
        {"id": "pichacao_regra1", "x": 282, "y": 20, "largura": 18, "altura": 10, "cor": (195, 195, 205), "forma": "placa", "rotulo": "REGRA #1", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "combo_minimo",
        "meta": 12,
        "bonus_pts": 700,
        "titulo_pt": "Punhos do Subsolo (Combo 12+)",
        "titulo_en": "Basement Fists (Combo 12+)",
    },
}
