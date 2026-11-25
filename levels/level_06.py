"""
Fase 6: Vingadores
Arquivo de dados puro conforme levels/SCHEMA.md.
3 Hordas progressivas de Chitauri e Soldados de Thanos (3 -> 5 -> 7 inimigos, total 15).
"""

HORDA_1 = [
    {"tipo": "chitauri", "x": 120, "y": 50, "vida": 38, "vel": 0.85, "dano": 22, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 190, "y": 90, "vida": 42, "vel": 0.82, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 120, "y": 130, "vida": 38, "vel": 0.85, "dano": 22, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
]

HORDA_2 = [
    {"tipo": "chitauri", "x": 115, "y": 45, "vida": 40, "vel": 0.88, "dano": 22, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 260, "y": 50, "vida": 45, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 185, "y": 90, "vida": 42, "vel": 0.88, "dano": 22, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 115, "y": 135, "vida": 40, "vel": 0.88, "dano": 22, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 260, "y": 130, "vida": 45, "vel": 0.85, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
]

HORDA_3 = [
    {"tipo": "soldado_thanos", "x": 110, "y": 45, "vida": 48, "vel": 0.88, "dano": 25, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 170, "y": 45, "vida": 44, "vel": 0.90, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 255, "y": 50, "vida": 50, "vel": 0.88, "dano": 26, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 280, "y": 90, "vida": 46, "vel": 0.92, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 110, "y": 135, "vida": 48, "vel": 0.88, "dano": 25, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "chitauri", "x": 180, "y": 135, "vida": 44, "vel": 0.90, "dano": 24, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
    {"tipo": "soldado_thanos", "x": 255, "y": 135, "vida": 50, "vel": 0.88, "dano": 26, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
]

LEVEL_DATA = {
    "id": 6,
    "nome": "Vingadores",
    "background_color": (25, 20, 40),
    "background_image": "assets/fases/FASE-6-VINGADORES.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_06.png",
    "cor_parede": (55, 45, 80),
    "cor_borda": (35, 25, 55),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 35, 18, 45),     # Escombro da torre dos Vingadores 1
        (65, 100, 18, 45),    # Escombro da torre dos Vingadores 2
        (235, 35, 18, 45),    # Escombro da nave Chitauri 1
        (235, 100, 18, 45),   # Escombro da nave Chitauri 2
    ],
    "pontos_teia": [
        (75, 45),             # Ponto de ancoragem de teia 1
        (160, 90),            # Ponto de ancoragem de teia central
        (245, 135),           # Ponto de ancoragem de teia 3
    ],
        "props": [
        {"x": 25, "y": 35},
        {"x": 225, "y": 35},
        {"x": 165, "y": 115},
    ],
"spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 6",
    },
    "hordas": [HORDA_1, HORDA_2, HORDA_3],
    "inimigos": HORDA_1 + HORDA_2 + HORDA_3,
    "recompensa": {
        "atributos": {
            "ataque": 10,
        },
        "itens": ["Teia do Homem-Aranha"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "energia_cosmica", "x": 150, "y": 70, "largura": 22, "altura": 14, "dano": 10, "efeito": "dano_imediato", "cor": (160, 60, 240)}
    ],
    "portal_entrada": True,
    "evento_climax": {
        "tipo": "bombardeio_chitauri",
        "intensidade": 3,
        "cor": (180, 80, 255),
        "duracao": 180,
        "dano": 8,
    },
    "cameos_fundo": [
        {"id": "estandarte_wakanda", "x": 18, "y": 20, "largura": 10, "altura": 16, "cor": (130, 80, 210), "forma": "estandarte", "rotulo": "WAKANDA", "colisao": False},
        {"id": "escudo_marcado", "x": 288, "y": 150, "largura": 12, "altura": 12, "cor": (200, 50, 60), "forma": "reliquia", "rotulo": "VIBRANIUM", "colisao": False},
    ],
    "desafio_estilo": {
        "tipo": "combo_minimo",
        "meta": 12,
        "bonus_pts": 650,
        "titulo_pt": "Combo Vingador (12+)",
        "titulo_en": "Avenger Combo (12+)",
    },
}
