"""
codice.py — Banco de Dados e Lore do Códice Multiversal do McLovin.
Projeto: McLovin: Multiverso 8-Bit.
"""

from dataclasses import dataclass


@dataclass
class EntradaInimigo:
    tipo: str
    nome: str
    universo: str
    vida_aprox: int
    dano_aprox: int
    fase_minima: int
    descricao: str
    velocidade_aprox: float = 0.85
    bgm_tema: str = "fase_01"
    comentario_mclovin: str = ""


@dataclass
class EntradaDimensao:
    numero: int
    nome: str
    universo: str
    perigo_principal: str
    fragmento: str
    lore: str


@dataclass
class EntradaItemMascote:
    nome: str
    categoria: str  # "Arma Mítica" ou "Mascote de Suporte"
    origem: str
    efeito_passivo: str
    fase_origem: int
    lore: str


# Bestiário Completo dos Inimigos do Multiverso
BESTIARIO: list[EntradaInimigo] = [
    EntradaInimigo(
        tipo="infectado",
        nome="Infectado Cordyceps",
        universo="The Last of Us",
        vida_aprox=20,
        dano_aprox=10,
        fase_minima=1,
        descricao="Vítima de esporos fúngicos com sede de sangue. Não aceita documento de identidade do Havaí em hipótese alguma.",
        velocidade_aprox=0.80,
        bgm_tema="fase_01",
        comentario_mclovin="Cara, esse cogumelo na cabeça dele parece a lasanha esquecida na geladeira do Seth!",
    ),
    EntradaInimigo(
        tipo="guerreiro_nordico",
        nome="Guerreiro Nórdico",
        universo="God of War",
        vida_aprox=26,
        dano_aprox=14,
        fase_minima=2,
        descricao="Bárbaro musculoso de Midgard. Grita ordens em nórdico arcaico e possui resistência corporal colossal.",
        velocidade_aprox=0.80,
        bgm_tema="fase_02",
        comentario_mclovin="Se o Kratos aparecer atrás desse esqueleto com machado, eu finjo que sou estátua de gelo!",
    ),
    EntradaInimigo(
        tipo="creeper",
        nome="Creeper Instável",
        universo="Minecraft",
        vida_aprox=22,
        dano_aprox=18,
        fase_minima=3,
        descricao="Entidade verde silenciosa que odeia arquitetos e jovens do Havaí. Se aproxima furtivamente e causa estragos.",
        velocidade_aprox=0.85,
        bgm_tema="fase_03",
        comentario_mclovin="Por que ele faz 'tssss' quando chega perto?! Afasta da minha carteira plastificada, seu arbusto quadrado!",
    ),
    EntradaInimigo(
        tipo="freddy_animatronico",
        nome="Freddy & Companhia",
        universo="Five Nights at Freddy's",
        vida_aprox=36,
        dano_aprox=20,
        fase_minima=4,
        descricao="Animatrônicos metálicos abandonados em uma pizzaria decadente. Atacam no escuro guiados por risadas sinistras.",
        velocidade_aprox=0.75,
        bgm_tema="fase_04",
        comentario_mclovin="Um urso de cartola e gravata borboleta... Ainda se veste melhor que eu na foto do RG!",
    ),
    EntradaInimigo(
        tipo="robo_pilhas",
        nome="Badnik Pilha-Fraca",
        universo="Sonic the Hedgehog",
        vida_aprox=28,
        dano_aprox=15,
        fase_minima=5,
        descricao="Autômato mecânico criado pelo Dr. Eggman com engrenagens baratas e investidas hipervelozes.",
        velocidade_aprox=1.10,
        bgm_tema="fase_05",
        comentario_mclovin="Essa joaninha turbinada corre quase tão rápido quanto a viatura dos policiais Slater e Michaels!",
    ),
    EntradaInimigo(
        tipo="soldado_thanos",
        nome="Soldado Chitauri",
        universo="Vingadores",
        vida_aprox=34,
        dano_aprox=18,
        fase_minima=6,
        descricao="Tropa de choque cósmica leal ao Titã Louco. Dispara projéteis de plasma energético em formação cerrada.",
        velocidade_aprox=0.85,
        bgm_tema="fase_06",
        comentario_mclovin="Armadura dourada alienígena e rifle laser? Rebato tudo no estilo beisebol de Honolulu!",
    ),
    EntradaInimigo(
        tipo="slasher_assassino",
        nome="Mascara de Hóquei",
        universo="Slasher Retrô",
        vida_aprox=42,
        dano_aprox=24,
        fase_minima=7,
        descricao="Assassino imortal que caminha devagar na escuridão, mas parece se teletransportar quando você pisca.",
        velocidade_aprox=0.75,
        bgm_tema="fase_07",
        comentario_mclovin="Regra número 1 dos filmes de terror: nunca correr pra cabana escura! Regra 2: proteger o colete!",
    ),
    EntradaInimigo(
        tipo="lutador_clube",
        nome="Membro do Subsolo",
        universo="Clube da Luta",
        vida_aprox=38,
        dano_aprox=22,
        fase_minima=8,
        descricao="Pugilista clandestino sem camisa. Quebra as duas primeiras regras do clube sempre que vê o McLovin.",
        velocidade_aprox=0.90,
        bgm_tema="fase_08",
        comentario_mclovin="Eu tentei explicar que sou doador de órgãos no Havaí, mas ele levou isso literal demais!",
    ),
    EntradaInimigo(
        tipo="soldado_plastico",
        nome="Soldado Verde de Plástico",
        universo="Toy Story",
        vida_aprox=30,
        dano_aprox=16,
        fase_minima=9,
        descricao="Tropa de brinquedo ultra-disciplinada. Mantém vigilância perimetral e dispara pequenos dardos de precisão.",
        velocidade_aprox=0.85,
        bgm_tema="fase_09",
        comentario_mclovin="Como que ele anda tão rápido com os dois pés colados numa base de plástico verde?!",
    ),
    EntradaInimigo(
        tipo="velociraptor",
        nome="Velociraptor Alfa",
        universo="Jurassic Park",
        vida_aprox=44,
        dano_aprox=26,
        fase_minima=10,
        descricao="Predador jurássico de inteligência perturbadora. Abre portas, salta paredes e caça em bando veloz.",
        velocidade_aprox=1.15,
        bgm_tema="fase_10",
        comentario_mclovin="Clever girl coisa nenhuma! Esse calango pré-histórico quase rasgou meu bolso da carteira!",
    ),
    EntradaInimigo(
        tipo="shadow_mclovin",
        nome="Shadow McLovin",
        universo="Street Fighter (Fase 11)",
        vida_aprox=100,
        dano_aprox=30,
        fase_minima=11,
        descricao="A antítese sombria de Fogell. Possui uma identidade falsa perfeita, domina o Hadouken e quer reinar no Multiverso.",
        velocidade_aprox=1.05,
        bgm_tema="fase_11",
        comentario_mclovin="Ele tem meu corte de cabelo, meus óculos e solta Hadouken roxo?! Só existe UM McLovin neste multiverso!",
    ),
]


# Histórico das 11 Dimensões
DIMENSOES: list[EntradaDimensao] = [
    EntradaDimensao(
        numero=1,
        nome="Zona de Quarentena",
        universo="The Last of Us",
        perigo_principal="Nuvens de Esporos Fúngicos",
        fragmento="Fragmento 1 (Plástico Havaiano)",
        lore="Ruínas urbanas tomadas pela vegetação e fungos venenosos. Onde Fogell iniciou sua busca pela identidade.",
    ),
    EntradaDimensao(
        numero=2,
        nome="Reino Nórdico de Midgard",
        universo="God of War",
        perigo_principal="Guerreiros Brutos e Machados",
        fragmento="Fragmento 2 (Lâmina em Miniatura)",
        lore="Florestas congeladas e templos esquecidos de deuses zangados. McLovin sobreviveu fingindo ser um guerreiro grego.",
    ),
    EntradaDimensao(
        numero=3,
        nome="Mina Cúbica",
        universo="Minecraft",
        perigo_principal="Lava Vulcânica e Paredes Destrutíveis",
        fragmento="Fragmento 3 (Diamante Bruto)",
        lore="Mundo formado por blocos geométricos perfeitos. Paredes rachadas guardam segredos mineráveis.",
    ),
    EntradaDimensao(
        numero=4,
        nome="Pizzaria da Meia-Noite",
        universo="Five Nights at Freddy's",
        perigo_principal="Escuridão Tenebrosa e Fiação Exposta",
        fragmento="Fragmento 4 (Fita VHS Gravada)",
        lore="Restaurante fechado nos anos 80. Lanternas fracas revelam olhos metálicos piscando entre as mesas.",
    ),
    EntradaDimensao(
        numero=5,
        nome="Colina Verdejante",
        universo="Sonic the Hedgehog",
        perigo_principal="Molas de Alto Impulso e Choque",
        fragmento="Fragmento 5 (Anel Dourado)",
        lore="Planícies hipervelozes com loops e molas mecânicas que arremessam qualquer um pelos ares.",
    ),
    EntradaDimensao(
        numero=6,
        nome="Campo de Batalha de Wakanda",
        universo="Vingadores",
        perigo_principal="Projéteis de Plasma Cósmico",
        fragmento="Fragmento 6 (Fragmento do Infinito)",
        lore="Planície cósmica onde exércitos alienígenas disputam o destino do cosmo. McLovin pegou carona na teia.",
    ),
    EntradaDimensao(
        numero=7,
        nome="Acampamento Sangrento",
        universo="Slasher Retrô",
        perigo_principal="Escuridão Total e Armadilhas",
        fragmento="Fragmento 7 (Máscara Rachada)",
        lore="Lago sombrio cercado de cabanas decadentes onde jovens dos anos 80 nunca deveriam acampar.",
    ),
    EntradaDimensao(
        numero=8,
        nome="Porão do Bar Subterrâneo",
        universo="Clube da Luta",
        perigo_principal="Pugilistas Agressivos",
        fragmento="Fragmento 8 (Sabão Artesanal)",
        lore="Porão escuro e úmido onde homens de negócios descarregam suas frustrações na base do punho.",
    ),
    EntradaDimensao(
        numero=9,
        nome="Quarto do Garoto",
        universo="Toy Story",
        perigo_principal="Patrulhas Militares de Plástico",
        fragmento="Fragmento 9 (Estrela de Xerife)",
        lore="Quarto gigante onde brinquedos ganham vida própria e montam operações militares táticas.",
    ),
    EntradaDimensao(
        numero=10,
        nome="Parque dos Dinossauros",
        universo="Jurassic Park",
        perigo_principal="Cercas Elétricas e Raptors",
        fragmento="Fragmento 10 (Âmbar com Mosquito)",
        lore="Ilha tropical com cercas de alta voltagem rompidas e predadores pré-históricos à solta.",
    ),
    EntradaDimensao(
        numero=11,
        nome="Torneio do Multiverso",
        universo="Street Fighter",
        perigo_principal="Shadow McLovin e Hadoukens",
        fragmento="Fragmento Final (A Identidade Perfeita)",
        lore="A arena cósmica definitiva. Aqui Fogell confronta seu maior medo: uma versão dele mesmo que é realmente descolada.",
    ),
]


# Arsenal Mítico e Mascotes Passivos
ARSENAL_E_MASCOTES: list[EntradaItemMascote] = [
    EntradaItemMascote(
        nome="Lâmina do Caos",
        categoria="Arma Mítica",
        origem="God of War (Fase 2)",
        efeito_passivo="Aumenta dano do golpe de 10 para 20 e produz faíscas incandescentes.",
        fase_origem=2,
        lore="Correntes forjadas nas chamas do submundo. Fogell quase decepou os próprios dedos na primeira vez que usou.",
    ),
    EntradaItemMascote(
        nome="Picareta de Diamante",
        categoria="Arma Mítica",
        origem="Minecraft (Fase 3)",
        efeito_passivo="Permite destruir blocos e obstáculos de cenário rachados com um golpe.",
        fase_origem=3,
        lore="Ferramenta lendária dos mineradores cúbicos. Quebra rochas sólidas sem perder o fio.",
    ),
    EntradaItemMascote(
        nome="Teia do Homem-Aranha",
        categoria="Arma Mítica",
        origem="Vingadores (Fase 6)",
        efeito_passivo="Tecla E / Botão B: Puxa o jogador instantaneamente para pontos de teia.",
        fase_origem=6,
        lore="Fluido sintetizado nos laboratórios de Nova York. Excelente para fugir de seguranças e policiais.",
    ),
    EntradaItemMascote(
        nome="Mascote do Freddy",
        categoria="Mascote de Suporte",
        origem="Five Nights at Freddy's (Fase 4)",
        efeito_passivo="Orbita o jogador e dispara micro-lasers sonoros automáticos à distância.",
        fase_origem=4,
        lore="Miniatura animatrônica com olhos brilhantes. Faz barulhos mecânicos estranhos durante a noite.",
    ),
    EntradaItemMascote(
        nome="Mascote do Tails",
        categoria="Mascote de Suporte",
        origem="Sonic the Hedgehog (Fase 5)",
        efeito_passivo="Voa com caudas giratórias e dispara esferas de energia cinética contra inimigos.",
        fase_origem=5,
        lore="Raposinha de duas caudas especialista em engenharia e salvamento de adolescentes perdidos.",
    ),
    EntradaItemMascote(
        nome="Mascote do Woody",
        categoria="Mascote de Suporte",
        origem="Toy Story (Fase 9)",
        efeito_passivo="Xerife em miniatura que dispara tiros certeiros e protege o perímetro do jogador.",
        fase_origem=9,
        lore="Tem uma cobra na bota e um senso inflexível de lealdade a quem tiver o melhor documento.",
    ),
    EntradaItemMascote(
        nome="Mascote Mini Dino",
        categoria="Mascote de Suporte",
        origem="Jurassic Park (Fase 10)",
        efeito_passivo="Mini carnívoro voraz que atira projéteis dentados a cada 90 frames.",
        fase_origem=10,
        lore="Filhote de velociraptor recém-saído do ovo que adotou o McLovin como sua figura paterna.",
    ),
]
