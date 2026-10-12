"""
Fase 10: Jurassic Park
Arquivo de dados puro conforme levels/SCHEMA.md.
Recompensa: Aumento de resistência (+0.15 resistencia) + Mascote de Dinossauro.
"""

LEVEL_DATA = {
    "id": 10,
    "nome": "Jurassic Park",
    "background_color": (15, 38, 22),  # Selva tropical densa e perigosa
    "background_image": "assets/fases/FASE-10-JURASSIC.jpg",
    "textura_obstaculo": "assets/obstaculos/obs_fase_10.png",
    "cor_parede": (36, 46, 34),
    "cor_borda": (22, 30, 20),
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (65, 30, 26, 45),     # Cerca eletrificada rompida 1
        (65, 115, 26, 45),    # Cerca eletrificada rompida 2
        (150, 60, 36, 60),    # Jeep de safári destruído e tombado
        (225, 30, 24, 45),    # Raízes gigantes de árvore pré-histórica 1
        (225, 115, 24, 45),   # Raízes gigantes de árvore pré-histórica 2
    ],
    "spawn_jogador": (35, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 285,
        "y": 90,
        "largura": 10,
        "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 10",
    },
    "inimigos": [
        {
            "tipo": "velociraptor",
            "x": 110,
            "y": 45,
            "vida": 55,
            "vel": 0.98,
            "dano": 28,
            "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        },
        {
            "tipo": "velociraptor",
            "x": 110,
            "y": 135,
            "vida": 55,
            "vel": 0.98,
            "dano": 28,
            "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        },
        {
            "tipo": "dilofossauro",
            "x": 190,
            "y": 50,
            "vida": 60,
            "vel": 0.92,
            "dano": 30,
            "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        },
        {
            "tipo": "dilofossauro",
            "x": 190,
            "y": 130,
            "vida": 60,
            "vel": 0.92,
            "dano": 30,
            "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        },
        {
            "tipo": "carnotauro_jovem",
            "x": 255,
            "y": 90,
            "vida": 80,
            "vel": 0.80,
            "dano": 35,
            "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        },
    ],
    "recompensa": {
        "atributos": {
            "resistencia": 0.15,
        },
        "itens": [],
        "mascotes": [
            "Mascote de Dinossauro",
        ],
    },
    "hazards": [
        {"tipo": "eletricidade", "x": 150, "y": 65, "largura": 22, "altura": 14, "dano": 10, "efeito": "dano_continuo", "cor": (255, 220, 40)}
    ],
}
