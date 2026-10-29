"""
Fase 0: Quarto de Fogell (Prólogo / Tutorial)
Arquivo de dados puro (sem lógica de jogo) conforme levels/SCHEMA.md.
Introdução didática: movimentação, golpe de treino e coleta do Fake ID / Portal.
"""

INIMIGOS_PROLOGO = [
    {
        "tipo": "caixa_treino",
        "nome": "Caixa de Treino",
        "x": 238,
        "y": 124,
        "vida": 10,
        "vel": 0.0,
        "dano": 0,
        "sprite": "assets/obstaculos/caixa_treino.png",
    }
]

LEVEL_DATA = {
    "id": 0,
    "nome": "Quarto de Fogell (Prólogo)",
    "background_color": (28, 22, 36),
    "background_image": "assets/fases/FASE-0-QUARTO.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_00.png",
    "cor_parede": (45, 36, 54),
    "cor_borda": (24, 18, 30),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (cobre a faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (74, 20, 90, 53),     # Cama de solteiro e criado-mudo
        (189, 20, 50, 48),    # Escrivaninha de computador
        (240, 16, 43, 52),    # Guarda-roupa
        (6, 98, 44, 74),      # Estante de quadrinhos e jogos
    ],
    "spawn_jogador": (112, 124),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 164,
        "y": 110,
        "largura": 16,
        "altura": 16,
        "cor": (255, 215, 0),
        "nome": "Identidade Falsa (Fake ID / Portal Dimensional)"
    },
    "hordas": [INIMIGOS_PROLOGO],
    "inimigos": INIMIGOS_PROLOGO,
    "recompensa": {
        "atributos": {},
        "itens": ["Fake ID de Honolulu"],
        "mascotes": []
    }
}
