"""
Fase 6: Vingadores
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Força (+10 ataque) + Teia do Homem-Aranha (puxa o jogador para pontos marcados).
"""

LEVEL_DATA = {
    "id": 6,
    "nome": "Vingadores",
    "background_color": (36, 42, 54),  # Cidade sob ataque alienígena / Torre Stark
    "background_image": "assets/fases/FASE-6-VINGADORES.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_06.png",
    "cor_parede": (55, 60, 70),
    "cor_borda": (35, 40, 48),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (75, 40, 20, 50),     # Escombros de edifício 1
        (75, 110, 20, 45),    # Escombros de edifício 2
        (150, 70, 25, 40),    # Veículo capotado / barricada
        (225, 40, 20, 45),    # Escombros de edifício 3
        (225, 110, 20, 50),   # Escombros de edifício 4
    ],
    "pontos_teia": [
        (105, 65),            # Ponto de ancoragem de teia 1
        (162, 90),            # Ponto de ancoragem de teia central
        (245, 65),            # Ponto de ancoragem de teia 2
        (245, 135),           # Ponto de ancoragem de teia 3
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
    "inimigos": [
        {
            "tipo": "chitauri",
            "x": 120,
            "y": 50,
            "vida": 38,
            "vel": 0.85,
            "dano": 22,
            "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        },
        {
            "tipo": "chitauri",
            "x": 120,
            "y": 130,
            "vida": 38,
            "vel": 0.85,
            "dano": 22,
            "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        },
        {
            "tipo": "drone_ultron",
            "x": 190,
            "y": 90,
            "vida": 35,
            "vel": 1.10,
            "dano": 24,
            "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        },
        {
            "tipo": "chitauri_blindado",
            "x": 260,
            "y": 50,
            "vida": 48,
            "vel": 0.75,
            "dano": 25,
            "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        },
        {
            "tipo": "drone_ultron",
            "x": 260,
            "y": 130,
            "vida": 35,
            "vel": 1.10,
            "dano": 24,
            "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "ataque": 10,
        },
        "itens": ["Teia do Homem-Aranha"],
        "mascotes": [],
    },
    "hazards": [
        {"tipo": "radiacao", "x": 170, "y": 85, "largura": 20, "altura": 16, "dano": 10, "efeito": "dano_continuo", "cor": (80, 220, 80)}
    ],
}
