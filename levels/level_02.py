"""
Fase 2: God of War
Arquivo de dados puro (sem lógica de jogo) conforme levels/SCHEMA.md.
3 Hordas progressivas de Draugr e Guerreiros Nórdicos (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "draugr", "x": 130, "y": 45, "vida": 26, "vel": 0.70, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 230, "y": 90, "vida": 26, "vel": 0.68, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 140, "y": 135, "vida": 26, "vel": 0.70, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
]

HORDA_2 = [
    {"tipo": "draugr", "x": 120, "y": 50, "vida": 28, "vel": 0.72, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 260, "y": 50, "vida": 28, "vel": 0.72, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "guerreiro_nordico", "x": 190, "y": 90, "vida": 32, "vel": 0.75, "dano": 18, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 120, "y": 130, "vida": 28, "vel": 0.72, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 260, "y": 130, "vida": 28, "vel": 0.72, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
]

HORDA_3 = [
    {"tipo": "draugr", "x": 115, "y": 45, "vida": 32, "vel": 0.75, "dano": 18, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "guerreiro_nordico", "x": 170, "y": 45, "vida": 35, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 255, "y": 50, "vida": 32, "vel": 0.75, "dano": 18, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "guerreiro_nordico", "x": 280, "y": 90, "vida": 38, "vel": 0.78, "dano": 20, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 120, "y": 135, "vida": 32, "vel": 0.75, "dano": 18, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "guerreiro_nordico", "x": 180, "y": 135, "vida": 35, "vel": 0.75, "dano": 20, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
    {"tipo": "draugr", "x": 255, "y": 135, "vida": 32, "vel": 0.75, "dano": 18, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
]

LEVEL_DATA = {
    "id": 2,
    "nome": "God of War",
    "background_color": (45, 30, 25),
    "background_image": "assets/fases/FASE-2-GOW.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_02.png",
    "cor_parede": (60, 45, 35),
    "cor_borda": (40, 28, 20),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (70, 30, 16, 50),     # Pilar rúnico 1
        (70, 100, 16, 50),    # Pilar rúnico 2
        (230, 30, 16, 50),    # Pilar rúnico 3
        (230, 100, 16, 50),   # Pilar rúnico 4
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
        "nome": "Fragmento Dimensional 2",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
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
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "nevasca_runica",
        "intensidade": 2,
        "cor": (200, 225, 255),
        "duracao": 180,
        "dano": 5,
    },
    "cameos_fundo": [
        {"id": "runa_espartana", "x": 20, "y": 22, "largura": 12, "altura": 12, "cor": (190, 60, 50), "forma": "runa", "rotulo": "OMEGA", "colisao": False},
        {"id": "barco_midgard", "x": 284, "y": 148, "largura": 16, "altura": 10, "cor": (110, 80, 55), "forma": "reliquia", "rotulo": "BOI!", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "sem_dash",
        "bonus_pts": 550,
        "titulo_pt": "Fúria Espartana (Sem Dash)",
        "titulo_en": "Spartan Fury (No Dash)",
    },
}
