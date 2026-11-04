"""
codec.py — Sistema de Rádio Comunicador Multiversal (Codec) estilo Metal Gear / Star Fox.
Permite transmissões dinâmicas em tempo real durante a ação, sem congelar o jogador.
Inclui diálogos narrativos em dupla (Dr. Estranho & McLovin) para as 11 dimensões e alertas contextuais.
"""

from __future__ import annotations
import math
import random
import pygame

# Frequências e canais de rádio temáticos
FREQ_ESTRANHO = "140.85 MHz"
FREQ_CRIADORES = "141.12 MHz"

# Diálogos canônicos em dupla para as 11 dimensões (Ato 1: Dr. Estranho, Ato 2: McLovin)
CONVERSAS_DIMENSOES: dict[int, list[dict]] = {
    1: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Cuidado, garoto. Detecto esporos fúngicos altamente infecciosos. Mantenha distância dos infectados e destrua caixotes por suprimentos.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Esporos?! Doutor, essa porcaria cheira pior que o armário do Evan na formatura! Cadê a festa e as garotas?!",
            "duracao": 250,
        },
    ],
    2: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Entramos no reino nórdico de Midgard. Guerreiros Draugr guardam as ruínas. O Kratos não terá piedade se nos encontrar aqui.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Nórdico gigante com machado duplo?! Cara, eu só queria comprar cerveja com meu RG do Havaí, não lutar com um deus!",
            "duracao": 250,
        },
    ],
    3: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Uma dimensão cúbica instável de matéria prismática. Cuidado com criaturas verdes que assobiam antes de detonar.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Por que minha mão é um bloco de pixels?! Se um bicho verde desse explodir minha identidade falsa eu fico maluco!",
            "duracao": 250,
        },
    ],
    4: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Um estabelecimento abandonado impregnado de energias anômalas. Esses autômatos mecânicos reagem ao menor ruído no escuro.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Eu só queria uma fatia de pizza e duas cervejas geladas... Quem diabos colocou dentes de ferro nesses ursos de pelúcia?!",
            "duracao": 250,
        },
    ],
    5: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "As linhas temporais estão aceleradas nesta colina verdejante. A velocidade dos Badniks supera qualquer reflexo humano comum.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Caramba, minhas pernas tão girando feito ventilador! Tô correndo mais rápido do que quando a viatura bateu na festa!",
            "duracao": 250,
        },
    ],
    6: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Invasão Chitauri no espaço aéreo de Wakanda. Utilize a teia e o escudo místico para conter o avanço das tropas alienígenas.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Alienígenas espaciais invadindo a cidade?! Se o Homem-Aranha não aparecer pra me tirar daqui, eu mesmo uso essa teia!",
            "duracao": 250,
        },
    ],
    7: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Uma aura de puro terror psicológico. Um assassino mascarado de passos lentos persegue qualquer intruso neste acampamento.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Máscara branca sem expressão e uma faca de cozinha gigante?! Por que todo assassino slasher escolhe justamente a minha noite?!",
            "duracao": 250,
        },
    ],
    8: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Um submundo de combate clandestino. A brutalidade física aqui dita as leis da realidade. Mantenha sua guarda erguida.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "A primeira regra é não falar do clube... A segunda regra é... cara, esses brutamontes sem camisa vão quebrar meus dentes!",
            "duracao": 250,
        },
    ],
    9: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Nossa escala física foi reduzida dimensionalmente. Soldados de infantaria plástica patrulham o perímetro do quarto.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Eu virei um boneco de plástico articulado?! Espero de verdade que esse tal de Andy não resolva me jogar no lixo!",
            "duracao": 250,
        },
    ],
    10: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Fenda pré-histórica rompida! Répteis carnívoros velozes e vorazes sentem o cheiro de presas frescas na chuva tropical.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "MEU DEUS, DINOSSAUROS DE VERDADE?! Doutor, se um velociraptor mastigar meu RG falso eu nunca mais volto pro ensino médio!",
            "duracao": 250,
        },
    ],
    11: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "O núcleo da fenda final. Sua própria sombra multiversal absorveu a energia das 11 relíquias. Feche este portal agora!",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Um clone sombrio com a minha própria identidade?! Ele pode ter Hadouken cósmico, mas o verdadeiro McLovin de 25 anos sou eu!",
            "duracao": 250,
        },
    ],
}

# Falas manuais ou de suporte quando o jogador aciona a tecla [C]
CURIOSIDADES_MANUAIS: list[dict] = [
    {
        "emissor": "danilo",
        "nome": "DANILO [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (255, 160, 80),
        "cor_badge": (25, 60, 40),
        "texto": "Dica de código: o terceiro golpe do combo é pesado e tem hitstop! Use para atordoar grupos de inimigos.",
        "duracao": 240,
    },
    {
        "emissor": "gabriel",
        "nome": "GABRIEL [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (70, 150, 255),
        "cor_badge": (20, 40, 80),
        "texto": "Curiosidade: Cada dimensão tem 3 caixotes temáticos escondidos. Quebre todos para snacks de cura e pontos!",
        "duracao": 240,
    },
    {
        "emissor": "joao",
        "nome": "JOÃO [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (80, 220, 120),
        "cor_badge": (25, 55, 35),
        "texto": "Curiosidade: Se você estiver sofrendo muito dano, o Assist Mode nas Opções reduz até 50% do impacto!",
        "duracao": 240,
    },
    {
        "emissor": "dr_estranho",
        "nome": "DOUTOR ESTRANHO",
        "freq": FREQ_ESTRANHO,
        "cor_borda": (0, 220, 255),
        "cor_badge": (180, 35, 45),
        "texto": "Foque no objetivo, McLovin. Derrote as três hordas dimensionais para o Fragmento do Selo se materializar.",
        "duracao": 240,
    },
]

FREQ_AMEACA = "666.00 MHz"

# Catálogo CCGS (/team-narrative + /team-combat): Campeões Alfa da Horda 3 e Chefe Final (Fase 11)
CONFRONTOS_CAMPEOES: dict[int, dict] = {
    1: {
        "nome_campeao": "ESTALADOR ALFA",
        "subtitulo": "Terror Fúngico de Boston",
        "sprite": "assets/Personagens/Infectado - Fase 1.png",
        "cor_tema": (110, 210, 80),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "ESTALADOR ALFA",
                "freq": FREQ_AMEACA,
                "cor_borda": (110, 210, 80),
                "cor_badge": (30, 55, 22),
                "sprite_retrato": "assets/Personagens/Infectado - Fase 1.png",
                "texto": "[CLIQUE SÔNICO ESTRIDENTE] *O líder da colônia Cordyceps localizou o cheiro de plástico do seu RG!*",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Sai pra lá, cabeça de champignon! Eu sou doador de órgãos no Havaí, não lanche de zumbi!",
                "duracao": 210,
            },
        ],
    },
    2: {
        "nome_campeao": "DRAUGR BERSERKER",
        "subtitulo": "Campeão Rúnico de Midgard",
        "sprite": "assets/Personagens/Draugr - Fase 2.png",
        "cor_tema": (90, 190, 255),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "DRAUGR BERSERKER",
                "freq": FREQ_AMEACA,
                "cor_borda": (90, 190, 255),
                "cor_badge": (20, 45, 75),
                "sprite_retrato": "assets/Personagens/Draugr - Fase 2.png",
                "texto": "NENHUM MORTAL DE COLETE MARROM PASSARÁ PELOS PORTÕES DE VALHALLA COM DOCUMENTO FALSO!",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN EM PÂNICO!",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (255, 60, 60),
                "cor_badge": (50, 15, 20),
                "texto": "É couro legítimo, seu viking ressecado! E o Kratos disse que eu podia passar!",
                "duracao": 210,
            },
        ],
    },
    3: {
        "nome_campeao": "CREEPER ATÔMICO",
        "subtitulo": "Fusível Supercarregado",
        "sprite": "assets/Personagens/Creeper - Fase 3.png",
        "cor_tema": (80, 240, 100),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "CREEPER ATÔMICO",
                "freq": FREQ_AMEACA,
                "cor_borda": (80, 240, 100),
                "cor_badge": (18, 60, 25),
                "sprite_retrato": "assets/Personagens/Creeper - Fase 3.png",
                "texto": "TSSSSSS... [CARGA DE TNT EM 200%] *Prepare-se para virar blocos de inventário, garoto!*",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Nem vem chiar pro meu lado! Eu tenho uma Picareta de Diamante e zero paciência!",
                "duracao": 210,
            },
        ],
    },
    4: {
        "nome_campeao": "GOLDEN FREDDY",
        "subtitulo": "O Pesadelo da Mordida de 87",
        "sprite": "assets/Personagens/Freddy - Fase 4.png",
        "cor_tema": (245, 190, 50),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "GOLDEN FREDDY",
                "freq": FREQ_AMEACA,
                "cor_borda": (245, 190, 50),
                "cor_badge": (65, 42, 12),
                "sprite_retrato": "assets/Personagens/Freddy - Fase 4.png",
                "texto": "[CAIXINHA DE MÚSICA DISTORCIDA] *O turno da meia-noite começou.os seus óculos vão ficar ótimos num endoesqueleto!*",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN EM PÂNICO!",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (255, 60, 60),
                "cor_badge": (50, 15, 20),
                "texto": "Desliga essa musiquinha macabra! Eu só vim buscar o pedido de calabresa pra festa!",
                "duracao": 210,
            },
        ],
    },
    5: {
        "nome_campeao": "BADNIK OVERCLOCK",
        "subtitulo": "Protótipo Supersônico do Eggman",
        "sprite": "assets/Personagens/Badnik - Fase 5.png",
        "cor_tema": (255, 95, 60),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "BADNIK OVERCLOCK",
                "freq": FREQ_AMEACA,
                "cor_borda": (255, 95, 60),
                "cor_badge": (70, 22, 16),
                "sprite_retrato": "assets/Personagens/Badnik - Fase 5.png",
                "texto": "[BIP-TURBO 9000] ALVO DETECTADO: FALSIFICADOR DO HAVAÍ. INICIANDO ATROPELAMENTO SUPERSÔNICO!",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Pode vir, torradeira sobre rodas! Meu tênis tá com mola da Green Hill!",
                "duracao": 210,
            },
        ],
    },
    6: {
        "nome_campeao": "GENERAL CHITAURI",
        "subtitulo": "Vanguarda Cósmica de Thanos",
        "sprite": "assets/Personagens/Chitauri - Fase 6.png",
        "cor_tema": (120, 180, 255),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "GENERAL CHITAURI",
                "freq": FREQ_AMEACA,
                "cor_borda": (120, 180, 255),
                "cor_badge": (22, 38, 78),
                "sprite_retrato": "assets/Personagens/Chitauri - Fase 6.png",
                "texto": "ENTREGUE A RELÍQUIA AO TITÃ LOUCO, TERRAQUEO! SEUS ÓCULOS NÃO SALVARÃO NOVA YORK!",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Eu tenho o lançador de teia do Miranha e o Dr. Estranho no rádio! Cai dentro, E.T.!",
                "duracao": 210,
            },
        ],
    },
    7: {
        "nome_campeao": "CEIFADOR SLASHER",
        "subtitulo": "Pesadelo Imortal do Acampamento",
        "sprite": "assets/Personagens/Slasher - Fase 7.png",
        "cor_tema": (235, 65, 65),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "CEIFADOR SLASHER",
                "freq": FREQ_AMEACA,
                "cor_borda": (235, 65, 65),
                "cor_badge": (65, 14, 18),
                "sprite_retrato": "assets/Personagens/Slasher - Fase 7.png",
                "texto": "[KI-KI-KI... MA-MA-MA...] *Ele afia o facão nas chamas da fogueira olhando fixamente para você.*",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN EM PÂNICO!",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (255, 60, 60),
                "cor_badge": (50, 15, 20),
                "texto": "Cara, nos filmes de terror o nerd de óculos nunca sobrevive! Ainda bem que eu sei dar Dash!",
                "duracao": 210,
            },
        ],
    },
    8: {
        "nome_campeao": "CAMPEÃO TYLER",
        "subtitulo": "Lenda Clandestina do Subsolo",
        "sprite": "assets/Personagens/Lutador - Fase 8.png",
        "cor_tema": (255, 145, 70),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "CAMPEÃO TYLER",
                "freq": FREQ_AMEACA,
                "cor_borda": (255, 145, 70),
                "cor_badge": (68, 32, 16),
                "sprite_retrato": "assets/Personagens/Lutador - Fase 8.png",
                "texto": "Você não é a sua carteira de motorista do Havaí, Fogell! Levanta a guarda e lute de verdade!",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Como assim eu não sou meu Fake ID?! Eu paguei caro pra falsificar esse troço!",
                "duracao": 210,
            },
        ],
    },
    9: {
        "nome_campeao": "SARGENTO PLÁSTICO",
        "subtitulo": "Comandante da Tropa Verde",
        "sprite": "assets/Personagens/Soldadinho - Fase 9.png",
        "cor_tema": (90, 220, 110),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "SARGENTO PLÁSTICO",
                "freq": FREQ_AMEACA,
                "cor_borda": (90, 220, 110),
                "cor_badge": (20, 58, 28),
                "sprite_retrato": "assets/Personagens/Soldadinho - Fase 9.png",
                "texto": "ATENÇÃO PELOTÃO! INTRUSO GIGANTE NO QUARTO DO ANDY! FOGO LIVRE ENTRE OS BLOCOS DE LEGO!",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Calma aí, soldadinho de 1,99! O Woody já tá do meu lado nessa missão!",
                "duracao": 210,
            },
        ],
    },
    10: {
        "nome_campeao": "MATRIARCA RAPTOR",
        "subtitulo": "A Predadora Alfa do Parque",
        "sprite": "assets/Personagens/Velociraptor - Fase 10.png",
        "cor_tema": (180, 230, 75),
        "falas": [
            {
                "emissor": "campeao",
                "nome": "MATRIARCA RAPTOR",
                "freq": FREQ_AMEACA,
                "cor_borda": (180, 230, 75),
                "cor_badge": (48, 62, 18),
                "sprite_retrato": "assets/Personagens/Velociraptor - Fase 10.png",
                "texto": "[RUGIDO JURÁSSICO CORTANTE] *A líder do bando testa a cerca elétrica e prepara o bote letal!*",
                "duracao": 210,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN EM PÂNICO!",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (255, 60, 60),
                "cor_badge": (50, 15, 20),
                "texto": "Clever girl coisa nenhuma! Se ela chegar perto eu jogo ela direto na cerca de 10.000 volts!",
                "duracao": 210,
            },
        ],
    },
    11: {
        "nome_campeao": "SHADOW McLOVIN",
        "subtitulo": "O Falsificador Supremo do Multiverso",
        "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png",
        "cor_tema": (190, 60, 255),
        "falas": [
            {
                "emissor": "shadow_mclovin",
                "nome": "SHADOW McLOVIN",
                "freq": FREQ_AMEACA,
                "cor_borda": (190, 60, 255),
                "cor_badge": (45, 12, 68),
                "sprite_retrato": "assets/Personagens/Clone Sombrio - Fase 11.png",
                "texto": "Olhe para você, Fogell. Neste multiverso só há espaço para UM McLovin de 25 anos... e a festa é minha!",
                "duracao": 230,
            },
            {
                "emissor": "mclovin",
                "nome": "McLOVIN: 25 ANOS",
                "freq": FREQ_ESTRANHO,
                "cor_borda": (241, 196, 15),
                "cor_badge": (20, 30, 50),
                "texto": "Você é só uma xerox borrada da minha carteira do Havaí! Passa esse último fragmento pra cá!",
                "duracao": 230,
            },
        ],
    },
}

# Barks dinâmicos de combate para a luta final contra Shadow McLovin (Fase 11)
BARKS_FASE_CHEFE: dict[str, dict] = {
    "quebra_escudo": {
        "emissor": "shadow_mclovin",
        "nome": "SHADOW McLOVIN",
        "freq": FREQ_AMEACA,
        "cor_borda": (255, 215, 0),
        "cor_badge": (60, 40, 10),
        "sprite_retrato": "assets/Personagens/Clone Sombrio - Fase 11.png",
        "texto": "Argh! Meus clones caíram e a barreira dimensional quebrou?! Não toque no meu colete!",
        "duracao": 200,
    },
    "furia_50": {
        "emissor": "shadow_mclovin",
        "nome": "SHADOW McLOVIN [FÚRIA]",
        "freq": FREQ_AMEACA,
        "cor_borda": (255, 50, 120),
        "cor_badge": (75, 10, 35),
        "sprite_retrato": "assets/Personagens/Clone Sombrio - Fase 11.png",
        "texto": "CHEGA DE BRINCADEIRA, FOGELL! Vou disparar Hadoukens astrais até rasgar seu RG!",
        "duracao": 220,
    },
}


class GerenciadorCodec:
    """
    Gerenciador da Transmissão de Rádio Multiversal (Codec).
    Apresenta mensagens em tempo real com retratos animados, digitação rápida
    e bipes de rádio chiptune, permitindo movimentação e combate desimpedidos.
    """

    def __init__(self) -> None:
        self.fila_mensagens: list[dict] = []
        self.mensagem_atual: dict | None = None
        self.timer_fala: int = 0
        self.timer_max: int = 240
        self.caracteres_revelados: float = 0.0
        self.velocidade_typewriter: float = 1.6  # caracteres por frame
        self.ativo: bool = False
        self.tick_interno: int = 0
        self._cache_retratos_30: dict[int, pygame.Surface] = {}
        self.ultimo_alerta_hp: int = -9999
        self.barks_disparados: set[str] = set()

    def resetar_barks(self) -> None:
        """Limpa o registro de barks únicos de combate ao iniciar uma nova fase."""
        self.barks_disparados.clear()

    def iniciar_conversa_dupla(self, fase_id: int) -> None:
        """Enfileira a troca de falas em 2 atos da dimensão (Dr. Estranho -> McLovin)."""
        self.resetar_barks()
        falas = CONVERSAS_DIMENSOES.get(fase_id, [])
        if not falas:
            return
        self.fila_mensagens = [dict(f) for f in falas]
        self._tocar_proxima_mensagem()

    def iniciar_confronto_campeao(self, fase_id: int) -> None:
        """Enfileira o diálogo de provocação pré-combate do Campeão Alfa (Horda 3) ou Chefe Final."""
        dados = CONFRONTOS_CAMPEOES.get(fase_id)
        if not dados:
            return
        falas = dados.get("falas", [])
        if not falas:
            return
        self.fila_mensagens = [dict(f) for f in falas]
        self._tocar_proxima_mensagem()

    def disparar_bark_chefe(self, chave: str) -> bool:
        """Dispara uma provocação dinâmica de fase de chefe (uma única vez por chave na luta)."""
        if chave in self.barks_disparados:
            return False
        msg_base = BARKS_FASE_CHEFE.get(chave)
        if not msg_base:
            return False
        self.barks_disparados.add(chave)
        self.adicionar_mensagem_urgente(dict(msg_base))
        return True

    def disparar_alerta_vida_baixa(self, vida_atual: int, tick_atual: int) -> bool:
        """Dispara dica de sobrevivência do Danilo quando HP < 30% (com cooldown de 30s)."""
        if tick_atual - self.ultimo_alerta_hp < 1800:  # 30 segundos
            return False
        self.ultimo_alerta_hp = tick_atual
        msg = {
            "emissor": "danilo",
            "nome": "DANILO [DEV]",
            "freq": FREQ_CRIADORES,
            "cor_borda": (255, 160, 80),
            "cor_badge": (25, 60, 40),
            "texto": "Alerta de emergência! Sua vida está crítica! Destrua caixotes ou urnas no cenário para achar comida e curar!",
            "duracao": 260,
        }
        self.adicionar_mensagem_urgente(msg)
        return True

    def disparar_chamada_manual(self) -> None:
        """Dispara uma curiosidade dos desenvolvedores ou conselho místico via tecla [C]."""
        if self.ativo and len(self.fila_mensagens) > 0:
            self.avancar_ou_fechar()
            return
        msg = dict(random.choice(CURIOSIDADES_MANUAIS))
        self.adicionar_mensagem_urgente(msg)

    def adicionar_mensagem_urgente(self, msg: dict) -> None:
        """Insere uma mensagem no topo da fila e a executa imediatamente."""
        self.fila_mensagens.insert(0, msg)
        self._tocar_proxima_mensagem()

    def _tocar_proxima_mensagem(self) -> None:
        """Avança para a próxima mensagem da fila."""
        if not self.fila_mensagens:
            self.mensagem_atual = None
            self.ativo = False
            self.timer_fala = 0
            return

        self.mensagem_atual = self.fila_mensagens.pop(0)
        self.timer_max = self.mensagem_atual.get("duracao", 240)
        self.timer_fala = self.timer_max
        self.caracteres_revelados = 0.0
        self.ativo = True

    def avancar_ou_fechar(self) -> None:
        """
        Interação do jogador (tecla [ESPAÇO] ou [E]):
        Se o texto ainda não terminou de digitar, completa o texto instantaneamente.
        Se já terminou, avança para a próxima fala da dupla ou encerra.
        """
        if not self.ativo or not self.mensagem_atual:
            return

        texto_total = len(self.mensagem_atual.get("texto", ""))
        if self.caracteres_revelados < texto_total - 2:
            self.caracteres_revelados = float(texto_total)
        else:
            self._tocar_proxima_mensagem()

    def atualizar(self, dt: float = 1.0) -> None:
        """Atualiza a digitação de texto, temporizador e transições de fala."""
        self.tick_interno += 1
        if not self.ativo or not self.mensagem_atual:
            return

        texto_total = len(self.mensagem_atual.get("texto", ""))
        if self.caracteres_revelados < texto_total:
            self.caracteres_revelados = min(float(texto_total), self.caracteres_revelados + self.velocidade_typewriter * dt)

        self.timer_fala -= 1
        if self.timer_fala <= 0:
            self._tocar_proxima_mensagem()

    def obter_rect(self) -> pygame.Rect:
        """Retorna o retângulo delimitador do toast periférico do Codec (640x360)."""
        if not self.ativo or not self.mensagem_atual:
            return pygame.Rect(0, 0, 0, 0)
        return pygame.Rect(12, 286, 280, 46)

    def desenhar(self, surface: pygame.Surface, ui_contexto: any) -> None:
        """
        Renderiza o painel do Codec em pixel art como um Toast Periférico no canto inferior esquerdo (640x360).
        Fica posicionado em Rect(12, 286, 280, 46) no estilo Star Fox / Cyberpunk 2077,
        deixando a arena, o centro e o topo 100% livres para leitura de projéteis e esquiva.
        """
        if not self.ativo or not self.mensagem_atual:
            return

        # Fade-in suave (primeiros 10 frames) e fade-out (últimos 15 frames)
        if self.timer_fala > self.timer_max - 10:
            alfa = int(255 * ((self.timer_max - self.timer_fala) / 10.0))
        elif self.timer_fala < 15:
            alfa = int(255 * (self.timer_fala / 15.0))
        else:
            alfa = 255
        alfa = max(10, min(255, alfa))

        # Toast Periférico Lateral Inferior Esquerdo (sem colidir com combate nem barra de boss)
        caixa = self.obter_rect()
        cor_borda = self.mensagem_atual.get("cor_borda", (0, 220, 255))
        cor_badge = self.mensagem_atual.get("cor_badge", (20, 30, 50))
        nome_locutor = self.mensagem_atual.get("nome", "COMUNICADOR")
        freq_str = self.mensagem_atual.get("freq", FREQ_ESTRANHO)
        emissor = self.mensagem_atual.get("emissor", "dr_estranho")

        # Fundo Cyber-Glass de alta opacidade
        pygame.draw.rect(surface, (10, 14, 22), caixa, border_radius=3)
        pygame.draw.rect(surface, (18, 26, 40), caixa.inflate(-2, -2), border_radius=2)
        pygame.draw.rect(surface, cor_borda, caixa, 1, border_radius=3)

        # Cantos com parafusos de rádio 8-bit
        for cx, cy in [(caixa.x + 2, caixa.y + 2), (caixa.right - 4, caixa.y + 2), (caixa.x + 2, caixa.bottom - 4), (caixa.right - 4, caixa.bottom - 4)]:
            pygame.draw.rect(surface, (70, 95, 130), (cx, cy, 2, 2))

        # Retrato do personagem compacto (34x34)
        moldura_ret = pygame.Rect(caixa.x + 4, caixa.y + 5, 36, 36)
        pygame.draw.rect(surface, (12, 16, 26), moldura_ret, border_radius=2)
        pygame.draw.rect(surface, cor_borda, moldura_ret, 1, border_radius=2)

        retrato_surf = None
        sprite_ret_path = self.mensagem_atual.get("sprite_retrato")
        if emissor == "dr_estranho":
            retrato_surf = getattr(ui_contexto, "retrato_dr_estranho", None)
        elif emissor == "mclovin":
            retrato_surf = getattr(ui_contexto, "retrato_mclovin_panico", None) if "PÂNICO" in nome_locutor else getattr(ui_contexto, "retrato_mclovin", None)
        elif emissor == "danilo":
            retrato_surf = getattr(ui_contexto, "retrato_danilo", None)
        elif emissor == "gabriel":
            retrato_surf = getattr(ui_contexto, "retrato_gabriel", None)
        elif emissor == "joao":
            retrato_surf = getattr(ui_contexto, "retrato_joao", None)
        elif emissor == "shadow_mclovin" and getattr(ui_contexto, "retrato_shadow_mclovin", None) is not None:
            retrato_surf = getattr(ui_contexto, "retrato_shadow_mclovin", None)
        elif sprite_ret_path and hasattr(ui_contexto, "_obter_frames_walk_bestiario"):
            frames_c = ui_contexto._obter_frames_walk_bestiario(sprite_ret_path, altura=30)
            if frames_c:
                retrato_surf = frames_c[(self.tick_interno // 8) % len(frames_c)]

        if retrato_surf is not None:
            if retrato_surf.get_size() != (30, 30):
                ret_id = id(retrato_surf)
                if ret_id not in self._cache_retratos_30:
                    self._cache_retratos_30[ret_id] = pygame.transform.scale(retrato_surf, (30, 30))
                ret_desenho = self._cache_retratos_30[ret_id]
            else:
                ret_desenho = retrato_surf
            surface.blit(ret_desenho, (moldura_ret.x + 3, moldura_ret.y + 3))
        else:
            # Fallback de antena de rádio
            pygame.draw.circle(surface, cor_borda, moldura_ret.center, 7, 2)
            pygame.draw.line(surface, cor_borda, (moldura_ret.centerx, moldura_ret.centery), (moldura_ret.centerx, moldura_ret.centery - 10), 2)

        # Badge do Emissor no Topo com largura auto-ajustável
        larg_badge = max(90, min(140, ui_contexto.fonte_hud_bold.size(nome_locutor)[0] + 10))
        badge_rect = pygame.Rect(caixa.x + 44, caixa.y + 4, larg_badge, 12)
        pygame.draw.rect(surface, cor_badge, badge_rect, border_radius=2)
        pygame.draw.rect(surface, cor_borda, badge_rect, 1, border_radius=2)
        ui_contexto._texto(surface, nome_locutor, ui_contexto.fonte_hud_bold, (255, 255, 255), center=badge_rect.center, sombra=False)

        # Frequência de rádio oscilante
        freq_rect = pygame.Rect(caixa.right - 84, caixa.y + 4, 80, 12)
        pulso_sinal = (self.tick_interno // 12) % 4
        barras_sinal = "■" * (pulso_sinal + 1) + "□" * (3 - pulso_sinal)
        ui_contexto._texto(surface, f"{freq_str} {barras_sinal}", ui_contexto.fonte_pequena, (120, 210, 255), midright=(caixa.right - 6, freq_rect.centery), sombra=False)

        # Texto revelado com efeito typewriter
        texto_completo = self.mensagem_atual.get("texto", "")
        num_chars = int(self.caracteres_revelados)
        texto_visivel = texto_completo[:num_chars]

        area_texto = pygame.Rect(caixa.x + 44, caixa.y + 17, caixa.width - 48, 26)
        ui_contexto._texto_multilinha(
            surface,
            texto_visivel,
            ui_contexto.fonte_pequena,
            (235, 245, 255),
            area_texto,
            espacamento=1,
            sombra=True,
            antialias=True,
        )

        # Prompt de avanço [ESPAÇO] discreto no rodapé direito sem colidir com o texto
        if (self.tick_interno // 20) % 2 == 0:
            ui_contexto._texto(surface, ">> [ESPAÇO]", ui_contexto.fonte_pequena, (241, 196, 15), bottomright=(caixa.right - 4, caixa.bottom - 1), sombra=False)
