"""
codice.py — Banco de Dados e Lore do Códice Multiversal do McLovin.
Projeto: McLovin: Multiverso 8-Bit.
Inclui suporte bilíngue PT-BR / EN-US para todas as fichas e descrições.
"""

from dataclasses import dataclass
import idiomas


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
    nome_en: str = ""
    universo_en: str = ""
    descricao_en: str = ""
    comentario_mclovin_en: str = ""


@dataclass
class EntradaDimensao:
    numero: int
    nome: str
    universo: str
    perigo_principal: str
    fragmento: str
    lore: str
    nome_en: str = ""
    universo_en: str = ""
    perigo_principal_en: str = ""
    fragmento_en: str = ""
    lore_en: str = ""


@dataclass
class EntradaItemMascote:
    nome: str
    categoria: str  # "Arma Mítica" ou "Mascote de Suporte"
    origem: str
    efeito_passivo: str
    fase_origem: int
    lore: str
    nome_en: str = ""
    categoria_en: str = ""
    origem_en: str = ""
    efeito_passivo_en: str = ""
    lore_en: str = ""


def obter_texto_localizado(entrada: object, campo: str, idioma: str | None = None) -> str:
    """Retorna o campo textual da ficha no idioma ativo ('pt' ou 'en') com fallback para PT-BR."""
    lang = (idioma or idiomas.obter_idioma_atual()).lower()
    if lang == "en":
        valor_en = getattr(entrada, f"{campo}_en", "")
        if isinstance(valor_en, str) and valor_en.strip():
            return valor_en
    valor_pt = getattr(entrada, campo, "")
    return valor_pt if isinstance(valor_pt, str) else str(valor_pt)


def obter_ficha_localizada(entrada: object, idioma: str | None = None) -> dict[str, str]:
    """Retorna um dicionário com todos os campos textuais da ficha já traduzidos."""
    if isinstance(entrada, EntradaInimigo):
        campos = ("nome", "universo", "descricao", "comentario_mclovin")
    elif isinstance(entrada, EntradaDimensao):
        campos = ("nome", "universo", "perigo_principal", "fragmento", "lore")
    elif isinstance(entrada, EntradaItemMascote):
        campos = ("nome", "categoria", "origem", "efeito_passivo", "lore")
    else:
        campos = ("nome",)
    return {campo: obter_texto_localizado(entrada, campo, idioma) for campo in campos}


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
        nome_en="Cordyceps Infected",
        universo_en="The Last of Us",
        descricao_en="Victim of fungal spores with bloodlust. Does not accept a Hawaii ID under any circumstances.",
        comentario_mclovin_en="Dude, that mushroom on his head looks like the forgotten lasagna in Seth's fridge!",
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
        nome_en="Norse Warrior",
        universo_en="God of War",
        descricao_en="Muscular barbarian from Midgard. Shouts orders in archaic Norse and has colossal durability.",
        comentario_mclovin_en="If Kratos shows up behind this axe-wielding skeleton, I'm pretending to be an ice statue!",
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
        nome_en="Unstable Creeper",
        universo_en="Minecraft",
        descricao_en="Silent green entity that hates architects and Hawaii teens. Sneaks up close and causes mayhem.",
        comentario_mclovin_en="Why does it go 'tssss' when it gets close?! Stay away from my laminated wallet, you blocky bush!",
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
        nome_en="Freddy & Co.",
        universo_en="Five Nights at Freddy's",
        descricao_en="Metallic animatronics abandoned in a decaying pizzeria. They strike in the dark guided by eerie laughs.",
        comentario_mclovin_en="A bear in a top hat and bow tie... Still dresses better than me in my ID photo!",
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
        nome_en="Low-Battery Badnik",
        universo_en="Sonic the Hedgehog",
        descricao_en="Mechanical automaton built by Dr. Eggman with cheap gears and hyper-speed dashes.",
        comentario_mclovin_en="This turbo ladybug runs almost as fast as Officers Slater and Michaels' cruiser!",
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
        nome_en="Chitauri Trooper",
        universo_en="Avengers",
        descricao_en="Cosmic shock trooper loyal to the Mad Titan. Fires energy plasma bolts in tight formation.",
        comentario_mclovin_en="Golden alien armor and a laser rifle? I'll bat it all back Honolulu baseball style!",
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
        nome_en="Hockey Mask Killer",
        universo_en="Retro Slasher",
        descricao_en="Immortal killer who walks slowly in the dark yet seems to teleport the moment you blink.",
        comentario_mclovin_en="Horror movie rule #1: never run into the dark cabin! Rule #2: protect the vest!",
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
        nome_en="Underground Brawler",
        universo_en="Fight Club",
        descricao_en="Shirtless underground fighter. Breaks the first two rules of the club whenever he spots McLovin.",
        comentario_mclovin_en="I tried explaining I'm an organ donor in Hawaii, but he took it way too literally!",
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
        nome_en="Green Plastic Trooper",
        universo_en="Toy Story",
        descricao_en="Ultra-disciplined toy squad. Holds perimeter watch and fires tiny precision darts.",
        comentario_mclovin_en="How does he walk so fast with both feet glued to a green plastic base?!",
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
        nome_en="Alpha Velociraptor",
        universo_en="Jurassic Park",
        descricao_en="Jurassic predator of unsettling intelligence. Opens doors, leaps walls, and hunts in fast packs.",
        comentario_mclovin_en="Clever girl my foot! This prehistoric lizard nearly tore my wallet pocket!",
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
        nome_en="Shadow McLovin",
        universo_en="Street Fighter (Stage 11)",
        descricao_en="Fogell's dark antithesis. Holds a flawless fake ID, masters the Hadouken, and wants to rule the Multiverse.",
        comentario_mclovin_en="He has my haircut, my glasses, and shoots purple Hadoukens?! There is only ONE McLovin in this multiverse!",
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
        nome_en="Quarantine Zone",
        universo_en="The Last of Us",
        perigo_principal_en="Fungal Spore Clouds",
        fragmento_en="Fragment 1 (Hawaiian Plastic)",
        lore_en="Urban ruins overtaken by vegetation and toxic fungi. Where Fogell began his quest for his ID.",
    ),
    EntradaDimensao(
        numero=2,
        nome="Reino Nórdico de Midgard",
        universo="God of War",
        perigo_principal="Guerreiros Brutos e Machados",
        fragmento="Fragmento 2 (Lâmina em Miniatura)",
        lore="Florestas congeladas e templos esquecidos de deuses zangados. McLovin sobreviveu fingindo ser um guerreiro grego.",
        nome_en="Norse Realm of Midgard",
        universo_en="God of War",
        perigo_principal_en="Brute Warriors & Axes",
        fragmento_en="Fragment 2 (Miniature Blade)",
        lore_en="Frozen forests and forgotten temples of angry gods. McLovin survived by pretending to be a Greek warrior.",
    ),
    EntradaDimensao(
        numero=3,
        nome="Mina Cúbica",
        universo="Minecraft",
        perigo_principal="Lava Vulcânica e Paredes Destrutíveis",
        fragmento="Fragmento 3 (Diamante Bruto)",
        lore="Mundo formado por blocos geométricos perfeitos. Paredes rachadas guardam segredos mineráveis.",
        nome_en="Cubic Mine",
        universo_en="Minecraft",
        perigo_principal_en="Volcanic Lava & Breakable Walls",
        fragmento_en="Fragment 3 (Raw Diamond)",
        lore_en="World built of perfect geometric blocks. Cracked walls hide mineable secrets.",
    ),
    EntradaDimensao(
        numero=4,
        nome="Pizzaria da Meia-Noite",
        universo="Five Nights at Freddy's",
        perigo_principal="Escuridão Tenebrosa e Fiação Exposta",
        fragmento="Fragmento 4 (Fita VHS Gravada)",
        lore="Restaurante fechado nos anos 80. Lanternas fracas revelam olhos metálicos piscando entre as mesas.",
        nome_en="Midnight Pizzeria",
        universo_en="Five Nights at Freddy's",
        perigo_principal_en="Pitch Darkness & Exposed Wiring",
        fragmento_en="Fragment 4 (Recorded VHS Tape)",
        lore_en="Restaurant shut down in the 80s. Dim flashlights reveal metallic eyes blinking between tables.",
    ),
    EntradaDimensao(
        numero=5,
        nome="Colina Verdejante",
        universo="Sonic the Hedgehog",
        perigo_principal="Molas de Alto Impulso e Choque",
        fragmento="Fragmento 5 (Anel Dourado)",
        lore="Planícies hipervelozes com loops e molas mecânicas que arremessam qualquer um pelos ares.",
        nome_en="Green Hill",
        universo_en="Sonic the Hedgehog",
        perigo_principal_en="High-Bounce Springs & Shock",
        fragmento_en="Fragment 5 (Golden Ring)",
        lore_en="Hyper-speed plains with loops and mechanical springs that launch anyone skyward.",
    ),
    EntradaDimensao(
        numero=6,
        nome="Campo de Batalha de Wakanda",
        universo="Vingadores",
        perigo_principal="Projéteis de Plasma Cósmico",
        fragmento="Fragmento 6 (Fragmento do Infinito)",
        lore="Planície cósmica onde exércitos alienígenas disputam o destino do cosmo. McLovin pegou carona na teia.",
        nome_en="Wakanda Battlefield",
        universo_en="Avengers",
        perigo_principal_en="Cosmic Plasma Projectiles",
        fragmento_en="Fragment 6 (Infinity Shard)",
        lore_en="Cosmic plain where alien armies clash for the fate of the cosmos. McLovin hitched a ride on a web.",
    ),
    EntradaDimensao(
        numero=7,
        nome="Acampamento Sangrento",
        universo="Slasher Retrô",
        perigo_principal="Escuridão Total e Armadilhas",
        fragmento="Fragmento 7 (Máscara Rachada)",
        lore="Lago sombrio cercado de cabanas decadentes onde jovens dos anos 80 nunca deveriam acampar.",
        nome_en="Bloody Camp",
        universo_en="Retro Slasher",
        perigo_principal_en="Total Darkness & Traps",
        fragmento_en="Fragment 7 (Cracked Mask)",
        lore_en="Dark lake surrounded by decaying cabins where 80s teens should never have camped.",
    ),
    EntradaDimensao(
        numero=8,
        nome="Porão do Bar Subterrâneo",
        universo="Clube da Luta",
        perigo_principal="Pugilistas Agressivos",
        fragmento="Fragmento 8 (Sabão Artesanal)",
        lore="Porão escuro e úmido onde homens de negócios descarregam suas frustrações na base do punho.",
        nome_en="Underground Bar Basement",
        universo_en="Fight Club",
        perigo_principal_en="Aggressive Brawlers",
        fragmento_en="Fragment 8 (Artisan Soap)",
        lore_en="Dark, damp basement where office workers vent their frustrations with bare fists.",
    ),
    EntradaDimensao(
        numero=9,
        nome="Quarto do Garoto",
        universo="Toy Story",
        perigo_principal="Patrulhas Militares de Plástico",
        fragmento="Fragmento 9 (Estrela de Xerife)",
        lore="Quarto gigante onde brinquedos ganham vida própria e montam operações militares táticas.",
        nome_en="The Kid's Bedroom",
        universo_en="Toy Story",
        perigo_principal_en="Plastic Military Patrols",
        fragmento_en="Fragment 9 (Sheriff Star)",
        lore_en="Giant bedroom where toys come alive and run tactical military operations.",
    ),
    EntradaDimensao(
        numero=10,
        nome="Parque dos Dinossauros",
        universo="Jurassic Park",
        perigo_principal="Cercas Elétricas e Raptors",
        fragmento="Fragmento 10 (Âmbar com Mosquito)",
        lore="Ilha tropical com cercas de alta voltagem rompidas e predadores pré-históricos à solta.",
        nome_en="Dinosaur Park",
        universo_en="Jurassic Park",
        perigo_principal_en="Electric Fences & Raptors",
        fragmento_en="Fragment 10 (Mosquito Amber)",
        lore_en="Tropical island with breached high-voltage fences and prehistoric predators on the loose.",
    ),
    EntradaDimensao(
        numero=11,
        nome="Torneio do Multiverso",
        universo="Street Fighter",
        perigo_principal="Shadow McLovin e Hadoukens",
        fragmento="Fragmento Final (A Identidade Perfeita)",
        lore="A arena cósmica definitiva. Aqui Fogell confronta seu maior medo: uma versão dele mesmo que é realmente descolada.",
        nome_en="Multiverse Tournament",
        universo_en="Street Fighter",
        perigo_principal_en="Shadow McLovin & Hadoukens",
        fragmento_en="Final Fragment (The Perfect ID)",
        lore_en="The ultimate cosmic arena. Here Fogell faces his greatest fear: a version of himself who is actually cool.",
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
        nome_en="Blade of Chaos",
        categoria_en="Mythic Weapon",
        origem_en="God of War (Stage 2)",
        efeito_passivo_en="Boosts strike damage from 10 to 20 and emits incandescent sparks.",
        lore_en="Chains forged in underworld flames. Fogell nearly sliced his own fingers off the first time he swung it.",
    ),
    EntradaItemMascote(
        nome="Picareta de Diamante",
        categoria="Arma Mítica",
        origem="Minecraft (Fase 3)",
        efeito_passivo="Permite destruir blocos e obstáculos de cenário rachados com um golpe.",
        fase_origem=3,
        lore="Ferramenta lendária dos mineradores cúbicos. Quebra rochas sólidas sem perder o fio.",
        nome_en="Diamond Pickaxe",
        categoria_en="Mythic Weapon",
        origem_en="Minecraft (Stage 3)",
        efeito_passivo_en="Shatters cracked blocks and stage obstacles in a single strike.",
        lore_en="Legendary tool of cubic miners. Breaks solid rock without ever dulling its edge.",
    ),
    EntradaItemMascote(
        nome="Teia do Homem-Aranha",
        categoria="Arma Mítica",
        origem="Vingadores (Fase 6)",
        efeito_passivo="Tecla E / Botão B: Puxa o jogador instantaneamente para pontos de teia.",
        fase_origem=6,
        lore="Fluido sintetizado nos laboratórios de Nova York. Excelente para fugir de seguranças e policiais.",
        nome_en="Spider-Man's Web",
        categoria_en="Mythic Weapon",
        origem_en="Avengers (Stage 6)",
        efeito_passivo_en="Key E / Button B: Pulls the player instantly toward web anchor points.",
        lore_en="Fluid synthesized in New York labs. Great for escaping mall cops and patrol officers.",
    ),
    EntradaItemMascote(
        nome="Mascote do Freddy",
        categoria="Mascote de Suporte",
        origem="Five Nights at Freddy's (Fase 4)",
        efeito_passivo="Orbita o jogador e dispara micro-lasers sonoros automáticos à distância.",
        fase_origem=4,
        lore="Miniatura animatrônica com olhos brilhantes. Faz barulhos mecânicos estranhos durante a noite.",
        nome_en="Freddy Pet",
        categoria_en="Support Pet",
        origem_en="Five Nights at Freddy's (Stage 4)",
        efeito_passivo_en="Orbits the player and fires automatic ranged sonic micro-lasers.",
        lore_en="Miniature animatronic with glowing eyes. Makes eerie mechanical noises at night.",
    ),
    EntradaItemMascote(
        nome="Mascote do Tails",
        categoria="Mascote de Suporte",
        origem="Sonic the Hedgehog (Fase 5)",
        efeito_passivo="Voa com caudas giratórias e dispara esferas de energia cinética contra inimigos.",
        fase_origem=5,
        lore="Raposinha de duas caudas especialista em engenharia e salvamento de adolescentes perdidos.",
        nome_en="Tails Pet",
        categoria_en="Support Pet",
        origem_en="Sonic the Hedgehog (Stage 5)",
        efeito_passivo_en="Flies with spinning tails and fires kinetic energy spheres at enemies.",
        lore_en="Two-tailed fox specializing in engineering and rescuing lost teenagers.",
    ),
    EntradaItemMascote(
        nome="Mascote do Woody",
        categoria="Mascote de Suporte",
        origem="Toy Story (Fase 9)",
        efeito_passivo="Xerife em miniatura que dispara tiros certeiros e protege o perímetro do jogador.",
        fase_origem=9,
        lore="Tem uma cobra na bota e um senso inflexível de lealdade a quem tiver o melhor documento.",
        nome_en="Woody Pet",
        categoria_en="Support Pet",
        origem_en="Toy Story (Stage 9)",
        efeito_passivo_en="Miniature sheriff who fires accurate shots and guards the player's perimeter.",
        lore_en="Has a snake in his boot and an unyielding sense of loyalty to whoever has the best ID.",
    ),
    EntradaItemMascote(
        nome="Mascote Mini Dino",
        categoria="Mascote de Suporte",
        origem="Jurassic Park (Fase 10)",
        efeito_passivo="Mini carnívoro voraz que atira projéteis dentados a cada 90 frames.",
        fase_origem=10,
        lore="Filhote de velociraptor recém-saído do ovo que adotou o McLovin como sua figura paterna.",
        nome_en="Mini Dino Pet",
        categoria_en="Support Pet",
        origem_en="Jurassic Park (Stage 10)",
        efeito_passivo_en="Voracious mini carnivore that fires toothed projectiles every 90 frames.",
        lore_en="Freshly hatched velociraptor who adopted McLovin as his father figure.",
    ),
]
