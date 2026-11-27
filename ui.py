"""
Módulo de Interface do Usuário (UI) para McLovin: Multiverso 8-Bit.
Projetado para renderização estrita na resolução lógica de 320x180 pixels.
Todo texto é renderizado SEM antialias para manter o visual de pixel art
quando a tela é ampliada em escala inteira (6x em Full HD).
"""

from __future__ import annotations

import math
import os
import random
from typing import Any
import pygame
import recursos
import idiomas

LARGURA = 640
ALTURA = 360

BRANCO = (255, 255, 255)
SOMBRA = (8, 8, 12)
AMARELO = (241, 196, 15)
CIANO = (0, 230, 255)
VERDE = (46, 204, 113)
VERMELHO = (231, 76, 60)
CINZA = (150, 158, 170)

PALETAS_DALTONISMO: dict[str, dict[str, tuple[int, int, int]]] = {
    "padrao": {
        "verde": (46, 204, 113),
        "amarelo": (241, 196, 15),
        "vermelho": (231, 76, 60),
        "ciano": (0, 230, 255),
    },
    "protanopia": {
        "verde": (64, 176, 166),
        "amarelo": (245, 230, 110),
        "vermelho": (213, 94, 0),
        "ciano": (0, 210, 255),
    },
    "deuteranopia": {
        "verde": (0, 158, 115),
        "amarelo": (240, 228, 66),
        "vermelho": (204, 121, 167),
        "ciano": (86, 180, 233),
    },
    "tritanopia": {
        "verde": (0, 150, 136),
        "amarelo": (255, 179, 0),
        "vermelho": (216, 27, 96),
        "ciano": (30, 136, 229),
    },
}

FALAS_MCLOVIN_FASES: dict[int, str] = {
    1: "Cadê a festa de formatura?! Esses zumbis cheiram pior que o armário do Evan!",
    2: "Nórdico barbudo gigante?! Acho que prefiro ficar sem nenhuma garota do que enfrentar o Kratos...",
    3: "Por que tudo aqui é quadrado?! Se um bicho verde explodir meu RG eu mato um!",
    4: "Eu só queria uma pizza e duas cervejas... Quem chamou esses animatronics?!",
    5: "Caramba, tô correndo mais rápido que quando a polícia bateu na festa!",
    6: "Alienígenas em Nova York?! O sentido aranha e as teias do homem aranha seriam muito útils aqui!",
    7: "Máscara branca e faca de cozinha?! Porque logo num mundo cheio de assassinos slashers?!",
    8: "A primeira regra é não falar do clube... A segunda é... Nunca fale sobre o clube da l... ",
    9: "Eu virei um boneco de plástico?! Espero que o Andy não apareça por aqui!",
    10: "MEU DEUS, DINOSSAUROS??? Eu só queria ir para uma festa com meus amigos!",
    11: "Atravessei onze dimensões por essa carteira... Minhas madrugadas de Street Fighter valerão a pena.",
}

MAPA_DETALHES_ARSENAL: dict[str, tuple[str, str]] = {
    "Lâmina do Caos": (
        "CORTE INCANDESCENTE • DANO 2x",
        "Golpe expandido (56px) com dano 20 e faíscas de fogo em área.",
    ),
    "Picareta de Diamante": (
        "MINERAÇÃO DEMOLIDORA • GOLPE PESADO",
        "Golpe pesado determinístico que quebra blocos e repele alvos.",
    ),
    "Teia do Homem-Aranha": (
        "TRAÇÃO CINÉTICA • ÂNCORA DE TEIA",
        "Disparo de filamentos adesivos para locomoção e fuga rápida.",
    ),
    "Mascote do Freddy": (
        "ORBE SONORO • DISPARO PERIÓDICO",
        "Orbita a 32px e dispara micro-lasers sonoros automáticos.",
    ),
    "Mascote do Tails": (
        "ENERGIA CINÉTICA • PROPULSÃO AÉREA",
        "Dispara esferas cinéticas velozes e amplia velocidade do jogador.",
    ),
    "Mascote do Woody": (
        "TIRO DE PRECISÃO • GUARDA DE PERÍMETRO",
        "Disparos certeiros de revólver mantendo o perímetro seguro.",
    ),
    "Mascote Mini Dino": (
        "MORDIDA FEROZ • PROJÉTEIS DENTADOS",
        "Dispara dentes perfurantes de raptor a cada 90 frames.",
    ),
    "Mascote de Dinossauro": (
        "MORDIDA FEROZ • PROJÉTEIS DENTADOS",
        "Dispara dentes perfurantes de raptor a cada 90 frames.",
    ),
}

FALAS_MCLOVIN_ARSENAL: dict[str, str] = {
    "Lâmina do Caos": "Correntes com fogo grego?! Seth disse que se eu segurar isso de ressaca vou cortar a canela. Mas parece irado!",
    "Picareta de Diamante": "Minei bloco num porão escuro por quatro horas. Se a polícia de Honolulu perguntar, sou geólogo formado!",
    "Teia do Homem-Aranha": "Lancei teia pra fugir e grudei no teto do posto. Fiquei pendurado feito um morcego por duas horas.",
    "Mascote do Freddy": "Esse urso mecânico fica me encarando no escuro... Certeza de que ele quer minha carteira emprestada!",
    "Mascote do Tails": "Raposa que voa com duas caudas e me defende?! Se o Evan visse, diria que botaram algo no meu suco!",
    "Mascote do Woody": "Ele grita 'Tem uma cobra na minha bota!' quando vem monstro. Eu te entendo perfeitamente, xerife!",
    "Mascote Mini Dino": "Ele é nanico, mas morde mutante feito picanha. McLovin agora é pai de velociraptor de estimação!",
    "Mascote de Dinossauro": "Ele é nanico, mas morde mutante feito picanha. McLovin agora é pai de velociraptor de estimação!",
}

MAPA_SPRITES_BESTIARIO: dict[int, str] = {
    1: "assets/Personagens/Infectado - Fase 1.png",
    2: "assets/Personagens/Draugr - Fase 2.png",
    3: "assets/Personagens/Creeper - Fase 3.png",
    4: "assets/Personagens/Freddy - Fase 4.png",
    5: "assets/Personagens/Badnik - Fase 5.png",
    6: "assets/Personagens/Chitauri - Fase 6.png",
    7: "assets/Personagens/Slasher - Fase 7.png",
    8: "assets/Personagens/Lutador - Fase 8.png",
    9: "assets/Personagens/Soldadinho - Fase 9.png",
    10: "assets/Personagens/Velociraptor - Fase 10.png",
    11: "assets/Personagens/Clone Sombrio - Fase 11.png",
}

MAPA_PREVIEWS_FASES: dict[int, str] = {
    1: "assets/fases/FASE-1-TLOU.jpg",
    2: "assets/fases/FASE-2-GOW.jpg",
    3: "assets/fases/FASE-3-MINECRAFT.jpg",
    4: "assets/fases/fase-4-FNAF.jpg",
    5: "assets/fases/FASE-5-SONIC.jpg",
    6: "assets/fases/FASE-6-VINGADORES.jpg",
    7: "assets/fases/FASE-7-SLASHER.jpg",
    8: "assets/fases/FASE-8-CLUBE-LUTA.jpg",
    9: "assets/fases/FASE-9-TOY-STORY.jpg",
    10: "assets/fases/FASE-10-JURASSIC.jpg",
    11: "assets/fases/FASE-11-STREET.jpg",
}

MAPA_GIMMICKS_FASES: dict[int, tuple[str, str]] = {
    1: ("Bolsa de Esporos TLOU", "Nuvem ácida corrosiva AoE e stagger contínuo"),
    2: ("Totem Rúnico Midgard", "Pulso criogênico de desaceleração e congelamento"),
    3: ("Bloco de TNT Dinâmico", "Empurrão com Wall Splat e detonação em área"),
    4: ("Fliperama Fazbear", "Atração magnética e arco elétrico em cadeia"),
    5: ("Molas Retrô de Impulso", "Arremesso supersônico com invulnerabilidade"),
    6: ("Reator Arc Stark", "Pulso repulsor omnidirecional de alta energia"),
    7: ("Armadilha Mecânica Slasher", "Prende, imobiliza e aplica dano crítico"),
    8: ("Tambor de Lixívia Cáustica", "Poça ácida que corrói a armadura inimiga"),
    9: ("Barricada de Blocos Lego", "Estilhaça em minas perfurantes de solo"),
    10: ("Bobina Elétrica InGen", "Eletrocussão em arco contínuo de alta voltagem"),
    11: ("Gongo Sagrado do Dojo", "Onda sônica dourada que repele e atordoa o Clone"),
}

CORES_TEMAS_FASES: dict[int, dict[str, Any]] = {
    1: {'nome': 'THE LAST OF US', 'cor': (118, 156, 58), 'tag': 'ZONA DE QUARENTENA'},
    2: {'nome': 'GOD OF WAR', 'cor': (231, 76, 60), 'tag': 'REINO NÓRDICO'},
    3: {'nome': 'MINECRAFT', 'cor': (0, 210, 211), 'tag': 'MINA CÚBICA'},
    4: {'nome': 'FIVE NIGHTS AT FREDDY\'S', 'cor': (155, 89, 182), 'tag': 'PIZZARIA ABANDONADA'},
    5: {'nome': 'SONIC THE HEDGEHOG', 'cor': (52, 152, 219), 'tag': 'COLINA VERDEJANTE'},
    6: {'nome': 'VINGADORES', 'cor': (41, 128, 185), 'tag': 'BATALHA DE WAKANDA'},
    7: {'nome': 'HALLOWEEN / SLASHER', 'cor': (192, 57, 43), 'tag': 'ACAMPAMENTO SANGRENTO'},
    8: {'nome': 'CLUBE DA LUTA', 'cor': (127, 140, 141), 'tag': 'PORÃO SUBTERRÂNEO'},
    9: {'nome': 'TOY STORY', 'cor': (243, 156, 18), 'tag': 'QUARTO DOS BRINQUEDOS'},
    10: {'nome': 'JURASSIC PARK', 'cor': (39, 174, 96), 'tag': 'PARQUE DOS DINOSSAUROS'},
    11: {'nome': 'STREET FIGHTER', 'cor': (241, 196, 15), 'tag': 'TORNEIO MULTIVERSAL'},
    99: {'nome': 'MARATONA MULTIVERSAL', 'cor': (0, 230, 255), 'tag': 'DESAFIO CÓSMICO'},
}

MASCOTES_CORES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "Mascote do Freddy": ((139, 69, 19), (0, 0, 0)),
    "Mascote do Tails": ((255, 165, 0), (255, 255, 255)),
    "Mascote do Woody": ((218, 165, 32), (178, 34, 34)),
    "Mascote de Dinossauro": ((34, 139, 34), (0, 100, 0)),
}



def _fonte(nomes: str, tamanho: int, negrito: bool = False) -> pygame.font.Font:
    """Carrega fonte nítida com fallback robusto entre sistemas operacionais."""
    if not pygame.font.get_init():
        pygame.font.init()
    for n in [nome.strip() for nome in nomes.split(",")]:
        try:
            if pygame.font.match_font(n):
                return pygame.font.SysFont(n, tamanho, bold=negrito)
        except Exception:
            pass
    fonte = pygame.font.Font(None, tamanho + 3)
    fonte.set_bold(negrito)
    return fonte


class UI:
    def __init__(self) -> None:
        """
        Inicializa fontes calibradas para máxima legibilidade na resolução 640x360:
        - fonte_hud: números e siglas do HUD com largura fixa e alta definição
        - fonte_pequena: textos secundários, cards e opções
        - fonte_media: subtítulos, nomes de locutores e cabeçalhos
        - fonte_grande: títulos de telas e vitória
        - fonte_titulo: logo retrô de abertura
        """
        self.fonte_hud = _fonte("segoeui,trebuchetms,consolas,arial", 11, True)
        self.fonte_hud_bold = _fonte("segoeui,trebuchetms,consolas,arial", 11, True)
        self.fonte_pequena = _fonte("segoeui,trebuchetms,verdana,arial", 10, True)
        self.fonte_media = _fonte("segoeui,trebuchetms,verdana,arial", 14, True)
        self.fonte_grande = _fonte("segoeui,trebuchetms,verdana,arial", 18, True)
        self.fonte_titulo = _fonte("segoeui,trebuchetms,verdana,arial", 24, True)

        # Modo de entrada ativo para auto-glifo ("kb", "xbox", "ps")
        self.dispositivo_input: str = "kb"

        # Paleta de acessibilidade para daltônicos
        self.modo_daltonico: str = "padrao"
        self.cor_verde: tuple[int, int, int] = VERDE
        self.cor_amarelo: tuple[int, int, int] = AMARELO
        self.cor_vermelho: tuple[int, int, int] = VERMELHO
        self.cor_ciano: tuple[int, int, int] = CIANO

        # Assets customizados dos Criadores (Danilo, Gabriel, João), McLovin e Doutor Estranho
        self.sprite_danilo: pygame.Surface | None = None
        self.retrato_danilo: pygame.Surface | None = None
        self.sprite_gabriel: pygame.Surface | None = None
        self.retrato_gabriel: pygame.Surface | None = None
        self.sprite_joao: pygame.Surface | None = None
        self.retrato_joao: pygame.Surface | None = None
        self.sprite_mclovin_final: pygame.Surface | None = None
        self.retrato_mclovin: pygame.Surface | None = None
        self.sprite_dr_estranho_final: pygame.Surface | None = None
        self.retrato_dr_estranho: pygame.Surface | None = None
        self.retrato_mclovin_panico: pygame.Surface | None = None
        self.retrato_shadow_mclovin: pygame.Surface | None = None
        self.sprite_portal_estranho: pygame.Surface | None = None
        self.sprite_mclovin_derrotado: pygame.Surface | None = None
        self.bg_cena_uniesp: pygame.Surface | None = None
        self.bg_cena_vacuo: pygame.Surface | None = None
        self.bg_safe_room: pygame.Surface | None = None
        self.bgs_abertura: dict[int, pygame.Surface] = {}
        self._retrato_mclovin_32: pygame.Surface | None = None
        self._retrato_shadow_32: pygame.Surface | None = None
        self._retrato_shadow_28: pygame.Surface | None = None
        self._retrato_dr_estranho_sr: pygame.Surface | None = None
        self._retratos_creditos_42: dict[int, pygame.Surface] = {}
        self.logo_fake_id: pygame.Surface | None = None
        self._sombra_logo_fake_id: pygame.Surface | None = None
        self.logo_pausa: pygame.Surface | None = None
        self.simbolo_vitoria: pygame.Surface | None = None
        self.simbolo_hud_supremo: pygame.Surface | None = None
        self._overlay_surf: pygame.Surface = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        self._surf_fade_abertura: pygame.Surface = pygame.Surface((LARGURA, ALTURA))
        self._surf_fade_abertura.fill((4, 6, 12))
        self._surf_veu_abertura: pygame.Surface = pygame.Surface((LARGURA, ALTURA))
        self._surf_veu_abertura.fill((6, 10, 20))
        self._surf_veu_abertura.set_alpha(95)
        self._surf_vs_banner: pygame.Surface = pygame.Surface((436, 54), pygame.SRCALPHA)
        self._cache_chip_evento: dict[tuple[int, int], pygame.Surface] = {}
        self._surf_vinheta_critica: pygame.Surface | None = None
        self._cursor_menu_y: float = 126.0
        self._ultimo_combo_hud: int = 0
        self._timer_pop_combo_hud: int = 0
        self._surf_hud_barra: pygame.Surface = pygame.Surface((LARGURA, 46), pygame.SRCALPHA)
        self._surf_prompt_diegetico: pygame.Surface = pygame.Surface((220, 24), pygame.SRCALPHA)
        self._surf_hud_dojo: pygame.Surface = pygame.Surface((188, 76), pygame.SRCALPHA)
        self._cache_sombras_ui: dict[tuple[int, int, int, int], pygame.Surface] = {}
        self._cache_retrato_mclovin: dict[str, pygame.Surface] = {}
        self._retrato_mclovin_panico_24: pygame.Surface | None = None
        self._retrato_mclovin_panico_src: pygame.Surface | None = None
        self._cache_carimbo_gameover: dict[tuple[str, str], pygame.Surface] = {}
        self._surf_selo_hawai: pygame.Surface | None = None
        self._cache_sheen_card: dict[int, pygame.Surface] = {}
        self._cache_molduras: dict[tuple[int, int], pygame.Surface] = {}
        self._cache_sprites_museu: dict[str, pygame.Surface] = {}
        self._cache_walk_bestiario: dict[tuple[str, int], list[pygame.Surface]] = {}
        self._cache_attack_bestiario: dict[tuple[str, int], list[pygame.Surface]] = {}
        self._cache_previews_fases: dict[tuple[int, int, int], pygame.Surface | None] = {}
        self._cache_previews_arsenal: dict[str, pygame.Surface | None] = {}
        self._surf_vidro_cena_final: pygame.Surface = pygame.Surface((LARGURA - 40, 96), pygame.SRCALPHA)
        self._surf_flash_cena_final: pygame.Surface = pygame.Surface((LARGURA, ALTURA))
        self._surf_flash_cena_final.fill((215, 250, 255))
        self._sprite_mclovin_final_portal: pygame.Surface | None = None
        self._retrato_narrador_crest: pygame.Surface | None = None
        self._cache_retratos_cena_final_64: dict[int, pygame.Surface] = {}
        self._sprites_mascotes_cena_final: dict[str, pygame.Surface] = {}
        self._cache_portal_estranho_rot: dict[int, pygame.Surface] = {}
        try:
            from recursos import _carregar_imagem, carregar_sprite
            img_d = _carregar_imagem("assets/Personagens/Danilo.png", alpha=True)
            self.sprite_danilo = (
                pygame.transform.scale_by(img_d, 2.0)
                if img_d and img_d.get_height() < 36
                else img_d
            )
            self.retrato_danilo = _carregar_imagem("assets/Personagens/Danilo_Portrait.png", alpha=True)
            if self.retrato_danilo and self.retrato_danilo.get_size() not in ((30, 30), (64, 64)):
                self.retrato_danilo = pygame.transform.smoothscale(self.retrato_danilo, (64, 64))

            img_g = _carregar_imagem("assets/Personagens/Gabriel.png", alpha=True)
            self.sprite_gabriel = (
                pygame.transform.scale_by(img_g, 2.0)
                if img_g and img_g.get_height() < 36
                else img_g
            )
            self.retrato_gabriel = _carregar_imagem("assets/Personagens/Gabriel_Portrait.png", alpha=True)
            if self.retrato_gabriel and self.retrato_gabriel.get_size() not in ((30, 30), (64, 64)):
                self.retrato_gabriel = pygame.transform.smoothscale(self.retrato_gabriel, (64, 64))

            img_j = _carregar_imagem("assets/Personagens/Joao.png", alpha=True)
            self.sprite_joao = (
                pygame.transform.scale_by(img_j, 2.0)
                if img_j and img_j.get_height() < 36
                else img_j
            )
            self.retrato_joao = _carregar_imagem("assets/Personagens/Joao_Portrait.png", alpha=True)
            if self.retrato_joao and self.retrato_joao.get_size() not in ((30, 30), (64, 64)):
                self.retrato_joao = pygame.transform.smoothscale(self.retrato_joao, (64, 64))

            self.sprite_mclovin_final = _carregar_imagem("assets/Personagens/McLovin_Final.png", alpha=True)
            if self.sprite_mclovin_final:
                self.sprite_mclovin_final = pygame.transform.scale_by(self.sprite_mclovin_final, 1.5)
                self._sprite_mclovin_final_portal = pygame.transform.scale_by(self.sprite_mclovin_final, 0.72)
            self.retrato_mclovin = _carregar_imagem("assets/Personagens/McLovin_Portrait.png", alpha=True)
            if self.retrato_mclovin and self.retrato_mclovin.get_size() != (30, 30):
                self.retrato_mclovin = pygame.transform.scale(self.retrato_mclovin, (30, 30))
            caminho_panico = (
                "assets/ui/McLovin_Portrait_Panico.png"
                if os.path.exists("assets/ui/McLovin_Portrait_Panico.png")
                else "assets/Personagens/McLovin_Portrait_Panico.png"
            )
            self.retrato_mclovin_panico = _carregar_imagem(caminho_panico, alpha=True)
            if self.retrato_mclovin_panico:
                if self.retrato_mclovin_panico.get_size() not in ((30, 30), (64, 64)):
                    self.retrato_mclovin_panico = pygame.transform.smoothscale(self.retrato_mclovin_panico, (64, 64))
                self._retrato_mclovin_panico_src = self.retrato_mclovin_panico
                self._retrato_mclovin_panico_24 = pygame.transform.smoothscale(self.retrato_mclovin_panico, (24, 24))
            self.retrato_shadow_mclovin = _carregar_imagem("assets/Personagens/Shadow_McLovin_Portrait.png", alpha=True)
            if self.retrato_shadow_mclovin and self.retrato_shadow_mclovin.get_size() not in ((30, 30), (64, 64)):
                self.retrato_shadow_mclovin = pygame.transform.smoothscale(self.retrato_shadow_mclovin, (64, 64))

            self.sprite_dr_estranho_final = _carregar_imagem("assets/Personagens/Dr_Estranho_Final.png", alpha=True)
            if self.sprite_dr_estranho_final:
                self.sprite_dr_estranho_final = pygame.transform.scale_by(self.sprite_dr_estranho_final, 1.5)
            self.retrato_dr_estranho = _carregar_imagem("assets/Personagens/Dr_Estranho_Portrait.png", alpha=True)
            if self.retrato_dr_estranho and self.retrato_dr_estranho.get_size() != (30, 30):
                self.retrato_dr_estranho = pygame.transform.scale(self.retrato_dr_estranho, (30, 30))

            img_portal = _carregar_imagem("assets/efeitos/portal_dr_estranho.png", alpha=True)
            if img_portal:
                self.sprite_portal_estranho = pygame.transform.scale(img_portal, (86, 86))
                for ang_step in range(0, 360, 15):
                    self._cache_portal_estranho_rot[ang_step] = pygame.transform.rotate(
                        self.sprite_portal_estranho, ang_step
                    )

            self.sprite_mclovin_derrotado = _carregar_imagem("assets/Personagens/mclovin_derrotado.png", alpha=True)
            self.sprite_mclovin_vitorioso = carregar_sprite("assets/Personagens/mclovin_vitorioso.png", altura=54, contorno=False)
            self.bg_cena_uniesp = recursos.carregar_fundo_cena_final_uniesp()
            self.bg_cena_vacuo = recursos.carregar_fundo_cena_final_vacuo()
            self.bg_safe_room = recursos.carregar_fundo_safe_room()
            for ato_idx in (1, 2, 3):
                bg_ato = recursos.carregar_fundo_abertura(ato_idx)
                if bg_ato is not None:
                    self.bgs_abertura[ato_idx] = bg_ato
            self._retrato_dr_estranho_sr = carregar_sprite("assets/Personagens/Dr_Estranho_SafeRoom.png", altura=120, contorno=False)
            if self._retrato_dr_estranho_sr is None:
                self._retrato_dr_estranho_sr = carregar_sprite("assets/Personagens/Dr_Estranho_Final.png", altura=120, contorno=False)
            if self.retrato_mclovin is not None:
                self._retrato_mclovin_32 = pygame.transform.scale(self.retrato_mclovin, (32, 32))
            if self.retrato_shadow_mclovin is not None:
                self._retrato_shadow_32 = pygame.transform.scale(self.retrato_shadow_mclovin, (32, 32))
                self._retrato_shadow_28 = pygame.transform.smoothscale(self.retrato_shadow_mclovin, (28, 28))
            for ret_cr in (self.retrato_gabriel, self.retrato_danilo, self.retrato_joao):
                if ret_cr is not None:
                    self._retratos_creditos_42[id(ret_cr)] = (
                        ret_cr if ret_cr.get_size() == (42, 42) else pygame.transform.scale(ret_cr, (42, 42))
                    )
            for ret_cf in (
                self.retrato_gabriel,
                self.retrato_danilo,
                self.retrato_joao,
                self.retrato_mclovin,
                self.retrato_mclovin_panico,
                self.retrato_shadow_mclovin,
                self.retrato_dr_estranho,
            ):
                if ret_cf is not None:
                    rw, rh = ret_cf.get_size()
                    if rw == 30 and rh == 30:
                        self._cache_retratos_cena_final_64[id(ret_cf)] = pygame.transform.scale_by(ret_cf, 2.0)
                    elif rw != 64 or rh != 64:
                        self._cache_retratos_cena_final_64[id(ret_cf)] = pygame.transform.smoothscale(ret_cf, (64, 64))
                    else:
                        self._cache_retratos_cena_final_64[id(ret_cf)] = ret_cf
            for m_nome, m_arq in (
                ("Mascote do Freddy", "assets/sprites/pet_freddy.png"),
                ("Mascote do Tails", "assets/sprites/pet_tails.png"),
                ("Mascote do Woody", "assets/sprites/pet_woody.png"),
                ("Mascote de Dinossauro", "assets/sprites/pet_dino.png"),
            ):
                sp_m = carregar_sprite(m_arq, altura=20, contorno=True)
                if sp_m is not None:
                    self._sprites_mascotes_cena_final[m_nome] = sp_m
            self.logo_fake_id = recursos.carregar_logo_fake_id((156, 48))
            self.logo_pausa = recursos.carregar_logo_lockup_compacto((76, 21))
            self.simbolo_vitoria = recursos.carregar_simbolo_fake_id((34, 34))
            self.simbolo_hud_supremo = recursos.carregar_simbolo_fake_id((12, 12))
            # Emblema estavel 64x64 para o Narrador (evita salto de layout da caixa de dialogo)
            crest = pygame.Surface((64, 64), pygame.SRCALPHA)
            crest.fill((12, 18, 34, 240))
            pygame.draw.rect(crest, (0, 215, 245, 190), (2, 2, 60, 60), 1, border_radius=4)
            pygame.draw.circle(crest, (28, 44, 78, 220), (32, 26), 19)
            if self.simbolo_vitoria is not None:
                crest.blit(self.simbolo_vitoria, self.simbolo_vitoria.get_rect(center=(32, 26)))
            else:
                pygame.draw.rect(crest, (255, 215, 60), (20, 18, 24, 15), 2, border_radius=2)
            txt_doc = self.fonte_pequena.render("DOC. 616", False, (255, 215, 80))
            crest.blit(txt_doc, txt_doc.get_rect(center=(32, 54)))
            self._retrato_narrador_crest = crest
        except Exception:
            pass

        self.tema_menu: str = "hollow_knight"
        self.estilo_hud: str = "minimalista"
        self._inicializar_atmosfera_hollow_knight()

    def definir_modo_daltonico(self, modo: str) -> None:
        """Ajusta as cores primárias do jogo para o modo de daltonismo informado."""
        self.modo_daltonico = modo.lower() if modo.lower() in PALETAS_DALTONISMO else "padrao"
        pal = PALETAS_DALTONISMO[self.modo_daltonico]
        self.cor_verde = pal["verde"]
        self.cor_amarelo = pal["amarelo"]
        self.cor_vermelho = pal["vermelho"]
        self.cor_ciano = pal["ciano"]

    def _inicializar_atmosfera_hollow_knight(self) -> None:
        """
        Pré-renderiza e armazena em cache os componentes da atmosfera gótica de Hollow Knight:
        - Vinheta profunda de bordas e cantos escurecidos;
        - Feixes volumétricos de luz (god-rays translúcidos);
        - Lista de 24 partículas de esporos com parâmetros determinísticos de drift.
        """
        # 1. Superfície de vinheta profunda
        self._surf_vinheta_hk = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        for r_v in range(130, 0, -15):
            alpha_v = int((1.0 - (r_v / 130.0)) * 140)
            pygame.draw.circle(self._surf_vinheta_hk, (0, 0, 0, alpha_v), (0, 0), r_v)
            pygame.draw.circle(self._surf_vinheta_hk, (0, 0, 0, alpha_v), (LARGURA, 0), r_v)
            pygame.draw.circle(self._surf_vinheta_hk, (0, 0, 0, alpha_v), (0, ALTURA), r_v)
            pygame.draw.circle(self._surf_vinheta_hk, (0, 0, 0, alpha_v), (LARGURA, ALTURA), r_v)

        for y_top in range(24):
            a_top = int(120 * (1.0 - y_top / 24.0))
            pygame.draw.line(self._surf_vinheta_hk, (0, 0, 0, a_top), (0, y_top), (LARGURA, y_top))
        for y_bot in range(ALTURA - 28, ALTURA):
            a_bot = int(140 * ((y_bot - (ALTURA - 28)) / 28.0))
            pygame.draw.line(self._surf_vinheta_hk, (0, 0, 0, a_bot), (0, y_bot), (LARGURA, y_bot))

        # 2. Superfície de god-rays volumétricos
        self._surf_godrays_hk = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        feixes = [
            [(160, 0), (220, 0), (190, ALTURA), (120, ALTURA), 14],
            [(260, 0), (330, 0), (340, ALTURA), (250, ALTURA), 18],
            [(380, 0), (450, 0), (470, ALTURA), (390, ALTURA), 16],
            [(490, 0), (550, 0), (590, ALTURA), (510, ALTURA), 12],
        ]
        for x1, x2, x3, x4, alpha_base in feixes:
            cor_feixe = (215, 235, 255, alpha_base)
            pygame.draw.polygon(self._surf_godrays_hk, cor_feixe, [x1, x2, x3, x4])

        # 3. Conjunto fixo e determinístico de 24 partículas de esporos/poeira flutuante
        self._esporos_hk: list[dict] = []
        for i in range(24):
            self._esporos_hk.append({
                "x": float((i * 27 + 13) % LARGURA),
                "y": float((i * 15 + 7) % ALTURA),
                "vel_y": 0.25 + (i % 4) * 0.12,
                "amp_x": 4.0 + (i % 3) * 2.5,
                "freq_x": 0.02 + (i % 5) * 0.008,
                "fase": float(i * 1.3),
                "raio": 1 if i % 3 != 0 else (2 if i % 2 == 0 else 3),
                "alpha": 90 if i % 4 == 0 else (140 if i % 2 == 0 else 190),
                "cor_base": (210, 230, 255) if i % 3 == 0 else (140, 160, 190),
            })

        # 4. Cache pré-renderizado de superfícies de esporos com alfa para evitar alocações a 60 FPS
        self._surf_esporos_cache: dict[int, pygame.Surface] = {}
        for r in (2, 3):
            surf_p = pygame.Surface((r * 2 + 2, r * 2 + 2), pygame.SRCALPHA)
            pygame.draw.circle(surf_p, (255, 255, 255, 255), (r + 1, r + 1), r)
            self._surf_esporos_cache[r] = surf_p

    def _desenhar_fundo_hollow_knight(self, surface: pygame.Surface, tick: int) -> None:
        """
        Renderiza o cenário atmosférico profundo de Hollow Knight:
        - Fundo azul-ardósia escuro com gradiente vertical;
        - Feixes volumétricos de luz com respiração de transparência;
        - Partículas de esporos e poeira flutuando organicamente com física senoidal;
        - Vinheta escura acentuada nas bordas e cantos.
        """
        surface.fill((8, 11, 18))
        for gy in range(0, ALTURA, 8):
            interp = gy / float(ALTURA)
            cor_linha = (
                int(12 * (1.0 - interp) + 4 * interp),
                int(16 * (1.0 - interp) + 6 * interp),
                int(26 * (1.0 - interp) + 12 * interp),
            )
            pygame.draw.rect(surface, cor_linha, (0, gy, LARGURA, 8))

        surface.blit(self._surf_godrays_hk, (0, 0))

        for esp in self._esporos_hk:
            esp["y"] -= esp["vel_y"]
            if esp["y"] < -5:
                esp["y"] = ALTURA + 5
                esp["x"] = (esp["x"] + 83) % LARGURA

            ox = math.sin(tick * esp["freq_x"] + esp["fase"]) * esp["amp_x"]
            px = round(esp["x"] + ox) % LARGURA
            py = round(esp["y"])

            pulso_a = int(esp["alpha"] * (0.8 + 0.2 * math.sin(tick * 0.05 + esp["fase"])))
            raio = esp["raio"]
            if 0 <= px < LARGURA and 0 <= py < ALTURA:
                if raio <= 1:
                    cor_p = (
                        min(255, esp["cor_base"][0]),
                        min(255, esp["cor_base"][1]),
                        min(255, esp["cor_base"][2]),
                    )
                    surface.set_at((px, py), cor_p)
                else:
                    surf_cached = getattr(self, "_surf_esporos_cache", {}).get(raio)
                    if surf_cached:
                        s_part = surf_cached.copy()
                        s_part.fill((*esp["cor_base"], min(255, pulso_a)), special_flags=pygame.BLEND_RGBA_MULT)
                        surface.blit(s_part, (px - raio - 1, py - raio - 1))
                    else:
                        s_part = pygame.Surface((raio * 2 + 2, raio * 2 + 2), pygame.SRCALPHA)
                        pygame.draw.circle(s_part, (*esp["cor_base"], min(255, pulso_a)), (raio + 1, raio + 1), raio)
                        surface.blit(s_part, (px - raio - 1, py - raio - 1))

        surface.blit(self._surf_vinheta_hk, (0, 0))

    def _desenhar_arabesco_superior_hk(self, surface: pygame.Surface, cx: int, cy: int, tick: int = 0) -> None:
        """
        Desenha a filigrana ornamental superior em estilo gótico/celestial:
        Linhas curvas simétricas com espirais, nós e volutas características de Hollow Knight.
        """
        cor_fil = (235, 242, 255)
        cor_glow = (180, 210, 245)

        pontos_esq = [
            (cx - 150, cy + 4),
            (cx - 130, cy + 1),
            (cx - 100, cy - 2),
            (cx - 60, cy - 3),
            (cx - 25, cy - 1),
            (cx - 8, cy + 2),
        ]
        pontos_dir = [
            (cx + 8, cy + 2),
            (cx + 25, cy - 1),
            (cx + 60, cy - 3),
            (cx + 100, cy - 2),
            (cx + 130, cy + 1),
            (cx + 150, cy + 4),
        ]
        pygame.draw.lines(surface, cor_fil, False, pontos_esq, 1)
        pygame.draw.lines(surface, cor_fil, False, pontos_dir, 1)

        for sinal, x_ext in [(-1, cx - 150), (1, cx + 150)]:
            pygame.draw.circle(surface, cor_fil, (x_ext, cy + 5), 2)
            pygame.draw.arc(surface, cor_fil, (x_ext - 6, cy - 2, 12, 12), 0.5, 4.5, 1)

        for sinal in (-1, 1):
            px1 = cx + sinal * 75
            px2 = cx + sinal * 35
            pygame.draw.circle(surface, cor_fil, (px1, cy - 3), 2)
            pygame.draw.circle(surface, cor_glow, (px2, cy - 2), 1)
            pygame.draw.arc(surface, cor_fil, (px1 - 8, cy - 7, 16, 8), 0.2, 3.0, 1)

        pts_coroa = [(cx - 4, cy - 1), (cx, cy - 6), (cx + 4, cy - 1)]
        pygame.draw.lines(surface, cor_fil, False, pts_coroa, 1)
        pygame.draw.circle(surface, cor_fil, (cx, cy - 7), 2)

    def _desenhar_brasao_inferior_hk(self, surface: pygame.Surface, cx: int, cy: int, tick: int = 0) -> None:
        """
        Desenha o grande brasão ornamental inferior de Hollow Knight:
        Asas expansivas de filigrana, arabescos curvos e emblema central estilizado.
        """
        cor_fil = (240, 246, 255)
        cor_dim = (160, 185, 220)

        pts_asa_esq = [
            (cx - 165, cy - 4),
            (cx - 140, cy - 2),
            (cx - 105, cy + 3),
            (cx - 70, cy + 1),
            (cx - 35, cy + 5),
            (cx - 14, cy + 2),
        ]
        pts_asa_dir = [
            (cx + 14, cy + 2),
            (cx + 35, cy + 5),
            (cx + 70, cy + 1),
            (cx + 105, cy + 3),
            (cx + 140, cy - 2),
            (cx + 165, cy - 4),
        ]
        pygame.draw.lines(surface, cor_fil, False, pts_asa_esq, 1)
        pygame.draw.lines(surface, cor_fil, False, pts_asa_dir, 1)

        sub_esq = [
            (cx - 135, cy + 2),
            (cx - 95, cy + 8),
            (cx - 55, cy + 9),
            (cx - 20, cy + 12),
        ]
        sub_dir = [
            (cx + 20, cy + 12),
            (cx + 55, cy + 9),
            (cx + 95, cy + 8),
            (cx + 135, cy + 2),
        ]
        pygame.draw.lines(surface, cor_dim, False, sub_esq, 1)
        pygame.draw.lines(surface, cor_dim, False, sub_dir, 1)

        for sinal, x_ponta in [(-1, cx - 165), (1, cx + 165)]:
            pygame.draw.circle(surface, cor_fil, (x_ponta, cy - 4), 2)
            pygame.draw.arc(surface, cor_fil, (x_ponta - 4, cy - 9, 10, 10), 1.0, 5.2, 1)

        r_emblema = pygame.Rect(cx - 11, cy - 4, 22, 22)
        pygame.draw.ellipse(surface, (12, 16, 26), r_emblema)
        pygame.draw.ellipse(surface, cor_fil, r_emblema, 1)

        pygame.draw.line(surface, cor_fil, (cx - 8, cy + 2), (cx + 8, cy + 2), 1)
        pygame.draw.line(surface, cor_fil, (cx - 9, cy + 7), (cx + 9, cy + 7), 1)
        pygame.draw.line(surface, cor_dim, (cx - 7, cy + 12), (cx + 7, cy + 12), 1)

        pts_pingente = [
            (cx - 6, cy + 17),
            (cx, cy + 25),
            (cx + 6, cy + 17),
        ]
        pygame.draw.polygon(surface, (12, 16, 26), pts_pingente)
        pygame.draw.lines(surface, cor_fil, False, pts_pingente, 1)
        pygame.draw.circle(surface, cor_fil, (cx, cy + 26), 2)

    def _desenhar_cabecalho_hollow_knight(self, surface: pygame.Surface, tick: int) -> int:
        """
        Desenha o cabeçalho completo estilo Hollow Knight:
        - Filigrana superior ornamental;
        - Logotipo com aura de glow luminescente;
        - Brasão ornamental inferior com monograma central.
        Retorna o Y onde as opções do menu devem iniciar.
        """
        cx = LARGURA // 2
        cy_logo = 50

        # 1. Filigrana ornamental superior
        self._desenhar_arabesco_superior_hk(surface, cx, 16, tick)

        # 2. Logotipo Central com Halo de Glow
        if getattr(self, "logo_fake_id", None) is not None:
            rect_logo = self.logo_fake_id.get_rect(center=(cx, cy_logo))
            surface.blit(self.logo_fake_id, rect_logo)
        else:
            self._texto(surface, "FAKE ID", self.fonte_titulo, (240, 245, 255), center=(cx, cy_logo))

        # 3. Brasão ornamental inferior
        self._desenhar_brasao_inferior_hk(surface, cx, 84, tick)

        return 114

    def _desenhar_marcador_hollow_knight(self, surface: pygame.Surface, x: int, y: int, direcao: int, tick: int) -> None:
        """
        Desenha o marcador procedural de diamante e asas laterais em estilo Hollow Knight.
        direcao = -1 para o marcador à esquerda, 1 para o marcador à direita.
        """
        ox = int(math.sin(tick * 0.10) * 2.0) * direcao
        cx = x + ox
        cy = y

        cor_diamante = (255, 255, 255)
        cor_linha = (210, 230, 255)

        # Diamante central
        pts_diamante = [
            (cx - 3, cy),
            (cx, cy - 4),
            (cx + 3, cy),
            (cx, cy + 4),
        ]
        pygame.draw.polygon(surface, cor_diamante, pts_diamante)
        pygame.draw.polygon(surface, (180, 210, 250), pts_diamante, 1)

        # Asa / cauda horizontal ornamental
        tail_start = cx - 4 if direcao == -1 else cx + 4
        tail_end = cx - 14 if direcao == -1 else cx + 14
        pygame.draw.line(surface, cor_linha, (tail_start, cy), (tail_end, cy), 1)

        # Asas pontiagudas decorativas
        mid_x = cx - 9 if direcao == -1 else cx + 9
        fin_x = cx - 13 if direcao == -1 else cx + 13
        pygame.draw.line(surface, cor_linha, (mid_x, cy), (fin_x, cy - 3), 1)
        pygame.draw.line(surface, cor_linha, (mid_x, cy), (fin_x, cy + 3), 1)

    def _desenhar_menu_hollow_knight(
        self,
        surface: pygame.Surface,
        tick: int,
        opcao_selecionada: int,
        tem_save: bool = False,
        dados_save: dict | None = None,
    ) -> None:
        """
        Renderiza a lista vertical centralizada de opções do menu em estética Hollow Knight:
        - Alinhamento central estrito (X = 320);
        - Espaçamento arejado e limpo;
        - Marcadores de diamante e asas nas laterais da opção selecionada;
        - Tipografia luminosa suave.
        """
        import idiomas

        opcoes = [
            (idiomas.t("menu_novo_jogo"), True),
            (idiomas.t("menu_continuar"), tem_save),
            (idiomas.t("menu_selecao_fases"), tem_save),
            (idiomas.t("menu_codice"), True),
            (idiomas.t("menu_conquistas"), True),
            (idiomas.t("menu_sala_retro"), True),
            (idiomas.t("menu_configuracoes"), True),
            (idiomas.t("menu_creditos"), True),
            (idiomas.t("menu_sair"), True),
        ]

        cx = LARGURA // 2
        y_base = 126
        espaco_y = 20
        alvo_y = float(y_base + max(0, min(len(opcoes) - 1, opcao_selecionada)) * espaco_y)
        cursor_atual = float(getattr(self, "_cursor_menu_y", alvo_y))
        if abs(alvo_y - cursor_atual) < 0.4:
            self._cursor_menu_y = alvo_y
        else:
            self._cursor_menu_y = cursor_atual + (alvo_y - cursor_atual) * 0.38
        cursor_y = round(self._cursor_menu_y)

        if 0 <= opcao_selecionada < len(opcoes):
            nome_sel, hab_sel = opcoes[opcao_selecionada]
            if hab_sel:
                largura_sel = self.fonte_hud_bold.size(nome_sel)[0]
                offset_marcador = largura_sel // 2 + 16
                self._desenhar_marcador_hollow_knight(surface, cx - offset_marcador, cursor_y, direcao=-1, tick=tick)
                self._desenhar_marcador_hollow_knight(surface, cx + offset_marcador, cursor_y, direcao=1, tick=tick)

        for idx, (nome, habilitada) in enumerate(opcoes):
            cy = y_base + idx * espaco_y
            sel = (idx == opcao_selecionada)

            if not habilitada:
                cor_texto = (70, 80, 95)
                self._texto(surface, nome, self.fonte_hud_bold, cor_texto, center=(cx, cy), sombra=True)
            elif sel:
                # Opção ativa: branco luminoso brilhante com halo
                cor_texto = (255, 255, 255)
                self._texto(surface, nome, self.fonte_hud_bold, (180, 215, 255), center=(cx, cy + 1), sombra=False)
                self._texto(surface, nome, self.fonte_hud_bold, cor_texto, center=(cx, cy), sombra=False)
            else:
                # Opção inativa: prata suave com respiro
                cor_texto = (168, 182, 202)
                self._texto(surface, nome, self.fonte_hud_bold, cor_texto, center=(cx, cy), sombra=True)

    def _desenhar_detalhes_rodape_hollow_knight(
        self,
        surface: pygame.Surface,
        tick: int,
        tem_save: bool = False,
        dados_save: dict | None = None,
    ) -> None:
        """
        Desenha os detalhes de rodapé da estética Hollow Knight:
        - Canto inferior esquerdo: 4 charms circulares ornamentais e versão v1.5.0;
        - Canto inferior direito: selo circular do desenvolvedor (F•ID / Danilo F.);
        - Centro inferior: legenda de controles sutil e atmosférica.
        """
        import idiomas

        y_rodape = ALTURA - 22

        # 1. Quatro charms circulares ornamentais (Hawaii Palm, Sonic Ring, Freddy Hat, Cosmic Crystal)
        charms = [
            ((46, 204, 113), (20, 90, 50)),      # Hawaii Palm (Esmeralda)
            ((241, 196, 15), (120, 95, 10)),     # Sonic Ring (Ouro)
            ((231, 76, 60), (110, 30, 30)),      # Freddy Hat (Rubi / Carmesim)
            ((52, 152, 219), (25, 70, 110)),     # Cosmic Crystal (Safira / Ciano)
        ]

        x_charm_base = 24
        y_charm = y_rodape - 8
        raio_charm = 6

        for i, (cor_prim, cor_sec) in enumerate(charms):
            cx = x_charm_base + i * 16
            pygame.draw.circle(surface, (12, 16, 24), (cx, y_charm), raio_charm + 1)
            pygame.draw.circle(surface, cor_prim, (cx, y_charm), raio_charm)
            pygame.draw.circle(surface, cor_sec, (cx, y_charm), raio_charm - 2)
            surface.set_at((cx, y_charm), (240, 245, 255))

        # Texto da versão v1.5.0
        self._texto(surface, "1.5.0", self.fonte_pequena, (110, 125, 145), topleft=(x_charm_base, y_rodape))

        # Resumo de progresso sutil (se houver save)
        if tem_save and dados_save:
            fase = dados_save.get("fase_atual", 1)
            player_d = dados_save.get("player", {})
            frags = player_d.get("fragmentos", 0) if isinstance(player_d, dict) else 0
            txt_dim = f"DIM. {fase:02d} | F-ID {frags}/11"
            self._texto(surface, txt_dim, self.fonte_pequena, (85, 100, 120), topleft=(x_charm_base + 82, y_rodape))

        # 2. Selo do Desenvolvedor no canto inferior direito estilo Team Cherry
        x_selo = LARGURA - 46
        y_selo = y_rodape - 8
        pygame.draw.circle(surface, (18, 22, 32), (x_selo, y_selo), 10)
        pygame.draw.circle(surface, (180, 195, 215), (x_selo, y_selo), 9, 1)
        pygame.draw.circle(surface, (220, 230, 245), (x_selo, y_selo), 3)
        # Asas de filigrana laterais do selo
        pygame.draw.lines(surface, (140, 160, 185), False, [(x_selo - 12, y_selo - 2), (x_selo - 10, y_selo), (x_selo - 12, y_selo + 2)], 1)
        pygame.draw.lines(surface, (140, 160, 185), False, [(x_selo + 12, y_selo - 2), (x_selo + 10, y_selo), (x_selo + 12, y_selo + 2)], 1)

        self._texto(surface, "danilo f.", self.fonte_pequena, (155, 170, 190), center=(x_selo, y_rodape + 2))

        # 3. Legenda discreta de controles
        msg_ctrl = idiomas.t("menu_rodape")
        self._texto(surface, msg_ctrl, self.fonte_pequena, (70, 80, 95), center=(LARGURA // 2, y_rodape + 2))

    def _obter_frames_walk_bestiario(
        self,
        caminho_sprite: str | None,
        altura: int = 38,
    ) -> list[pygame.Surface] | None:
        """
        Carrega e cacheia os 4 quadros de caminhada do Nano Banana para o Bestiário/Museu.
        Se frames dedicados não existirem, constrói 4 quadros procedurais a partir do sprite base.
        """
        if not caminho_sprite:
            return None
        chave = (caminho_sprite, altura)
        if chave in self._cache_walk_bestiario:
            return self._cache_walk_bestiario[chave]

        frames = recursos.carregar_frames_walk_inimigo(caminho_sprite, altura=altura, max_frames=4)
        if frames and len(frames) >= 4:
            self._cache_walk_bestiario[chave] = frames
            return frames

        # Fallback para sprite estático transformado em 4 quadros de caminhada procedural
        base = recursos.carregar_sprite(caminho_sprite, altura=altura)
        if base is not None:
            w, h = base.get_size()
            q0 = pygame.transform.scale(base, (max(4, w + 1), max(4, h - 1)))
            q1 = base.copy()
            q2 = pygame.transform.scale(base, (max(4, w - 1), max(4, h + 1)))
            q3 = base.copy()
            frames_fb = [q0, q1, q2, q3]
            self._cache_walk_bestiario[chave] = frames_fb
            return frames_fb

        return None

    def _obter_frames_attack_bestiario(
        self,
        caminho_sprite: str | None,
        altura: int = 38,
    ) -> list[pygame.Surface] | None:
        """
        Carrega e cacheia os 4 quadros de ataque do Nano Banana para o Bestiário/Museu.
        Se frames dedicados não existirem, recorre aos frames procedurais de ataque.
        """
        if not caminho_sprite:
            return None
        chave = (caminho_sprite, altura)
        if hasattr(self, "_cache_attack_bestiario") and chave in self._cache_attack_bestiario:
            return self._cache_attack_bestiario[chave]

        frames = recursos.carregar_frames_attack_inimigo(caminho_sprite, altura=altura, max_frames=4)
        if frames and len(frames) >= 2:
            if not hasattr(self, "_cache_attack_bestiario"):
                self._cache_attack_bestiario = {}
            self._cache_attack_bestiario[chave] = frames
            return frames

        # Fallback procedural
        base = recursos.carregar_sprite(caminho_sprite, altura=altura)
        if base is not None:
            from animacao import gerar_frames_ataque
            frames_fb = gerar_frames_ataque(base)
            if not hasattr(self, "_cache_attack_bestiario"):
                self._cache_attack_bestiario = {}
            self._cache_attack_bestiario[chave] = frames_fb
            return frames_fb

        return None

    def _obter_preview_fase(
        self,
        numero_fase: int,
        largura: int = 86,
        altura: int = 48,
    ) -> pygame.Surface | None:
        """Carrega e armazena em cache o thumbnail 16:9 em alta fidelidade da dimensão para o Códice."""
        chave = (numero_fase, largura, altura)
        if not hasattr(self, "_cache_previews_fases"):
            self._cache_previews_fases = {}
        if chave in self._cache_previews_fases:
            return self._cache_previews_fases[chave]

        caminho = MAPA_PREVIEWS_FASES.get(numero_fase)
        if not caminho:
            self._cache_previews_fases[chave] = None
            return None

        try:
            from recursos import _carregar_imagem
            img = _carregar_imagem(caminho, alpha=False)
            if img:
                scaled = pygame.transform.smoothscale(img, (largura, altura))
                self._cache_previews_fases[chave] = scaled
                return scaled
        except Exception:
            pass

        self._cache_previews_fases[chave] = None
        return None

    def _obter_preview_arsenal(self, nome: str) -> pygame.Surface | None:
        """Retorna o sprite pixel art de alta fidelidade da arma ou mascote para o pedestal do Códice."""
        if not hasattr(self, "_cache_previews_arsenal"):
            self._cache_previews_arsenal = {}
        if nome in self._cache_previews_arsenal:
            return self._cache_previews_arsenal[nome]

        from recursos import carregar_sprite

        sp: pygame.Surface | None = None
        try:
            if "Freddy" in nome:
                sp = carregar_sprite("assets/sprites/pet_freddy.png", altura=34)
            elif "Tails" in nome:
                sp = carregar_sprite("assets/sprites/pet_tails.png", altura=34)
            elif "Woody" in nome:
                sp = carregar_sprite("assets/sprites/pet_woody.png", altura=34)
            elif "Dino" in nome or "Dinossauro" in nome:
                sp = carregar_sprite("assets/sprites/pet_dino.png", altura=34)
            elif "Lâmina" in nome or "Lamina" in nome:
                # Lâmina do Caos 28x28
                surf = pygame.Surface((28, 28), pygame.SRCALPHA)
                pygame.draw.circle(surf, (160, 160, 175), (4, 24), 3, 1)
                pygame.draw.circle(surf, (130, 130, 145), (7, 21), 3, 1)
                pygame.draw.circle(surf, (160, 160, 175), (10, 18), 3, 1)
                pygame.draw.line(surf, (90, 50, 30), (10, 18), (14, 14), 2)
                pygame.draw.rect(surf, (215, 175, 45), (12, 12, 5, 5))
                surf.set_at((14, 14), (200, 20, 20))
                pts_lamina = [(15, 12), (22, 6), (26, 4), (25, 9), (22, 14), (17, 16)]
                pygame.draw.polygon(surf, (80, 85, 95), pts_lamina)
                pts_fogo = [(22, 5), (27, 3), (26, 8), (23, 13)]
                pygame.draw.lines(surf, (255, 100, 0), False, pts_fogo, 2)
                pygame.draw.lines(surf, (255, 220, 50), False, pts_fogo, 1)
                surf.set_at((19, 10), (255, 235, 90))
                surf.set_at((21, 9), (255, 170, 30))
                sp = surf
            elif "Picareta" in nome:
                # Picareta de Diamante 28x28
                surf = pygame.Surface((28, 28), pygame.SRCALPHA)
                for i in range(4, 18):
                    surf.set_at((i, 26 - i), (130, 85, 40))
                    surf.set_at((i + 1, 26 - i), (160, 110, 55))
                    surf.set_at((i, 25 - i), (100, 65, 30))
                pts_cabeca = [
                    (13, 8), (15, 6), (18, 5), (21, 5), (24, 7), (26, 10),
                    (25, 12), (23, 11), (20, 9), (17, 10), (14, 12), (12, 11)
                ]
                for pt in pts_cabeca:
                    pygame.draw.rect(surf, (0, 225, 235), (pt[0], pt[1], 2, 2))
                for pt in [(18, 5), (21, 5), (24, 7)]:
                    surf.set_at(pt, (230, 255, 255))
                sp = surf
            elif "Teia" in nome:
                # Disparador Stark / Teia 28x28
                surf = pygame.Surface((28, 28), pygame.SRCALPHA)
                pygame.draw.rect(surf, (180, 30, 35), (6, 12, 16, 12), border_radius=3)
                pygame.draw.rect(surf, (220, 180, 50), (6, 12, 16, 12), 1, border_radius=3)
                pygame.draw.circle(surf, (70, 75, 85), (14, 16), 4)
                pygame.draw.circle(surf, (0, 230, 255), (14, 16), 2)
                pygame.draw.line(surf, (220, 240, 255), (14, 14), (20, 4), 1)
                pygame.draw.line(surf, (220, 240, 255), (14, 14), (25, 7), 1)
                pygame.draw.line(surf, (220, 240, 255), (14, 14), (26, 12), 1)
                pygame.draw.line(surf, (180, 220, 255), (18, 6), (23, 9), 1)
                pygame.draw.line(surf, (180, 220, 255), (21, 8), (24, 13), 1)
                surf.set_at((21, 4), (0, 240, 255))
                surf.set_at((26, 6), (255, 255, 255))
                sp = surf
        except Exception:
            sp = None

        self._cache_previews_arsenal[nome] = sp
        return sp

    # ------------------------------------------------------------------ utilitários
    def _t_seguro(
        self,
        chave: str,
        fallback_pt: str,
        fallback_en: str | None = None,
        idioma: str | None = None,
        **kwargs: Any,
    ) -> str:
        """Consulta segura ao módulo idiomas com fallback garantido para PT/EN."""
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        if lang not in ("pt", "en"):
            lang = "pt"
        texto = None
        try:
            mapa = getattr(idiomas, "TEXTOS", {})
            if isinstance(mapa, dict):
                texto = mapa.get(lang, {}).get(chave)
            if texto is None and idioma is None:
                cand = idiomas.t(chave, **kwargs)
                if cand != chave:
                    return cand
        except Exception:
            texto = None

        if texto is None:
            texto = fallback_en if (lang == "en" and fallback_en is not None) else fallback_pt
        if kwargs:
            try:
                return texto.format(**kwargs)
            except Exception:
                return texto
        return texto

    def _texto(
        self,
        surface: pygame.Surface,
        texto: str,
        fonte: pygame.font.Font,
        cor: tuple[int, int, int],
        sombra: bool = True,
        antialias: bool = True,
        cor_sombra: tuple[int, int, int] = (6, 8, 14),
        **posicao: Any,
    ) -> pygame.Rect:
        """Renderiza texto com alta legibilidade e antialias suave na resolução lógica."""
        img = fonte.render(texto, antialias, cor)
        rect = img.get_rect(**posicao)
        if sombra:
            img_sombra = fonte.render(texto, antialias, cor_sombra)
            surface.blit(img_sombra, rect.move(1, 1))
        surface.blit(img, rect)
        return rect

    def _texto_multilinha(
        self,
        surface: pygame.Surface,
        texto: str,
        fonte: pygame.font.Font,
        cor: tuple[int, int, int],
        rect_limite: pygame.Rect,
        espacamento: int = 2,
        sombra: bool = True,
        antialias: bool = False,
    ) -> list[pygame.Rect]:
        """
        Renderiza texto com quebra de linha automática (word-wrap)
        dentro de 'rect_limite', garantindo legibilidade completa sem cortes.
        """
        palavras = texto.split(" ")
        linhas: list[str] = []
        linha_atual = ""

        for palavra in palavras:
            teste = f"{linha_atual} {palavra}".strip() if linha_atual else palavra
            largura, _ = fonte.size(teste)
            if largura <= rect_limite.width:
                linha_atual = teste
            else:
                if linha_atual:
                    linhas.append(linha_atual)
                linha_atual = palavra
        if linha_atual:
            linhas.append(linha_atual)

        rects = []
        y_atual = rect_limite.y
        altura_linha = fonte.get_linesize() + espacamento

        for linha in linhas:
            if y_atual + altura_linha > rect_limite.bottom + 12:
                break
            r = self._texto(
                surface,
                linha,
                fonte,
                cor,
                sombra=sombra,
                antialias=antialias,
                topleft=(rect_limite.x, y_atual),
            )
            rects.append(r)
            y_atual += altura_linha

        return rects

    def _overlay(self, surface: pygame.Surface, cor_rgba: tuple[int, int, int, int]) -> None:
        self._overlay_surf.fill(cor_rgba)
        surface.blit(self._overlay_surf, (0, 0))

    def _moldura(self, surface: pygame.Surface, rect: pygame.Rect, cor: tuple[int, int, int]) -> None:
        """Moldura dupla estilo 8-bit com cantos recortados e fundo em cache."""
        tam = (rect.width, rect.height)
        if tam not in self._cache_molduras:
            p = pygame.Surface(tam, pygame.SRCALPHA)
            p.fill((10, 10, 16, 200))
            self._cache_molduras[tam] = p
        surface.blit(self._cache_molduras[tam], rect)
        pygame.draw.rect(surface, cor, rect, 1)
        pygame.draw.rect(surface, SOMBRA, rect.inflate(-4, -4), 1)
        for canto in (rect.topleft, (rect.right - 1, rect.top), (rect.left, rect.bottom - 1),
                      (rect.right - 1, rect.bottom - 1)):
            surface.set_at(canto, SOMBRA)

    def _desenhar_moldura_pixel_art(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        cor_primaria: tuple[int, int, int] = CIANO,
        cor_fundo: tuple[int, int, int] = (14, 18, 30),
        cor_sombra: tuple[int, int, int] = (6, 8, 14),
        borda_pixel: int = 2,
    ) -> None:
        """Moldura retrô 8-bit com chanfros angulados em steps de pixel autênticos."""
        pygame.draw.rect(surface, cor_fundo, rect)
        pygame.draw.rect(surface, cor_sombra, rect, borda_pixel)
        # Chanfros de canto arcade nos 4 vértices
        for dx, dy in [(0, 0), (rect.width - 3, 0), (0, rect.height - 3), (rect.width - 3, rect.height - 3)]:
            pygame.draw.rect(surface, cor_sombra, (rect.x + dx, rect.y + dy, 3, 3))
        # Borda interna neon/retro
        inner = rect.inflate(-borda_pixel * 2, -borda_pixel * 2)
        pygame.draw.rect(surface, cor_primaria, inner, 1)
        # Cantos pontilhados pixel-art
        for px, py in [(inner.left + 2, inner.top + 2), (inner.right - 3, inner.top + 2), (inner.left + 2, inner.bottom - 3), (inner.right - 3, inner.bottom - 3)]:
            pygame.draw.rect(surface, BRANCO, (px, py, 2, 2))

    def _desenhar_icone_pixel_art(
        self,
        surface: pygame.Surface,
        tipo: str,
        cx: int,
        cy: int,
        cor: tuple[int, int, int] = BRANCO,
    ) -> None:
        """Renderiza micro-ícones pixel art 10x10 para os botões do menu."""
        if tipo in ("espada", "novo_jogo"):
            # Espada diagonal
            for i in range(6):
                surface.set_at((cx - 3 + i, cy + 3 - i), cor)
                surface.set_at((cx - 2 + i, cy + 3 - i), cor)
            surface.set_at((cx - 4, cy + 4), (180, 190, 205))
            surface.set_at((cx - 2, cy + 4), cor)
            surface.set_at((cx - 4, cy + 2), cor)
        elif tipo in ("disquete", "continuar"):
            # Mini disquete de save
            pygame.draw.rect(surface, cor, (cx - 4, cy - 4, 9, 9), 1)
            pygame.draw.rect(surface, (140, 160, 190), (cx - 2, cy - 4, 5, 4))
            pygame.draw.rect(surface, cor, (cx - 3, cy + 1, 7, 3))
        elif tipo in ("mapa", "fases", "selecao_fases"):
            # Três ilhas / nós conectados
            pygame.draw.rect(surface, cor, (cx - 4, cy - 3, 3, 3))
            pygame.draw.rect(surface, cor, (cx + 1, cy - 3, 3, 3))
            pygame.draw.rect(surface, cor, (cx - 1, cy + 1, 3, 3))
            pygame.draw.line(surface, (100, 130, 170), (cx - 2, cy - 2), (cx, cy + 2))
            pygame.draw.line(surface, (100, 130, 170), (cx + 2, cy - 2), (cx, cy + 2))
        elif tipo in ("livro", "codice"):
            # Livro aberto
            pygame.draw.rect(surface, cor, (cx - 5, cy - 4, 4, 8), 1)
            pygame.draw.rect(surface, cor, (cx + 1, cy - 4, 4, 8), 1)
            pygame.draw.line(surface, (180, 200, 230), (cx, cy - 4), (cx, cy + 4))
        elif tipo in ("trofeu", "conquistas"):
            # Cálice de troféu
            pygame.draw.rect(surface, cor, (cx - 3, cy - 4, 7, 5))
            pygame.draw.line(surface, cor, (cx, cy + 1), (cx, cy + 3))
            pygame.draw.rect(surface, cor, (cx - 3, cy + 3, 7, 2))
            surface.set_at((cx - 4, cy - 3), cor)
            surface.set_at((cx + 4, cy - 3), cor)
        elif tipo in ("arcade", "sala_retro"):
            # Mini gabinete / joystick
            pygame.draw.rect(surface, cor, (cx - 4, cy - 4, 8, 8), 1)
            surface.set_at((cx - 1, cy - 2), (240, 80, 80))
            pygame.draw.line(surface, cor, (cx - 1, cy - 1), (cx - 1, cy))
            pygame.draw.rect(surface, (80, 220, 240), (cx + 1, cy - 1, 2, 2))
        elif tipo in ("engrenagem", "configuracoes"):
            # Engrenagem
            pygame.draw.rect(surface, cor, (cx - 3, cy - 3, 6, 6), 1)
            for dx, dy in [(0, -4), (0, 3), (-4, 0), (3, 0)]:
                surface.set_at((cx + dx, cy + dy), cor)
        elif tipo in ("creditos", "pergaminho"):
            # Crachá / documento com linhas
            pygame.draw.rect(surface, cor, (cx - 4, cy - 4, 8, 9), 1)
            pygame.draw.line(surface, cor, (cx - 2, cy - 2), (cx + 2, cy - 2))
            pygame.draw.line(surface, cor, (cx - 2, cy), (cx + 2, cy))
            pygame.draw.line(surface, cor, (cx - 2, cy + 2), (cx + 1, cy + 2))
        elif tipo in ("sair", "porta"):
            # Porta com seta de saída
            pygame.draw.rect(surface, cor, (cx - 4, cy - 4, 5, 9), 1)
            pygame.draw.line(surface, (240, 90, 90), (cx - 1, cy), (cx + 4, cy))
            surface.set_at((cx + 3, cy - 1), (240, 90, 90))
            surface.set_at((cx + 3, cy + 1), (240, 90, 90))
        elif tipo in ("reiniciar", "reload"):
            # Seta circular
            pygame.draw.circle(surface, cor, (cx, cy), 4, 1)
            surface.set_at((cx + 3, cy - 2), cor)
            surface.set_at((cx + 3, cy), (10, 14, 24))
        else:
            # Ponto de marcador padrão
            pygame.draw.rect(surface, cor, (cx - 2, cy - 2, 4, 4))

    def _obter_sombra_arredondada(self, w: int, h: int, alpha: int, radius: int) -> pygame.Surface:
        """Retorna superfície de sombra arredondada em cache (zero-alloc pós-warmup)."""
        chave = (max(2, int(w)), max(2, int(h)), max(4, min(255, int(alpha))), max(0, int(radius)))
        cache = getattr(self, "_cache_sombras_ui", None)
        if cache is None:
            cache = {}
            self._cache_sombras_ui = cache
        surf = cache.get(chave)
        if surf is None:
            if len(cache) >= 64:
                cache.clear()
            surf = pygame.Surface((chave[0], chave[1]), pygame.SRCALPHA)
            pygame.draw.rect(surf, (0, 0, 0, chave[2]), surf.get_rect(), border_radius=chave[3])
            cache[chave] = surf
        return surf

    def _desenhar_botao_cyber_glass(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        texto: str,
        selecionado: bool = False,
        habilitado: bool = True,
        icone: str | None = None,
        tick: int = 0,
        fonte: pygame.font.Font | None = None,
        mostrar_cursor: bool = True,
    ) -> None:
        """
        Botão de cápsula translúcida estilo Arcade Cyber-Glass (better-ui):
        - Cantos arredondados concêntricos (r=5).
        - Deslocamento tátil de 3px para a direita quando selecionado.
        - Pílula lateral luminosa neon âmbar no item ativo.
        - Micro-ícone temático pixel art à esquerda.
        """
        fonte_usar = fonte or self.fonte_hud_bold
        dx = 3 if (selecionado and habilitado) else 0
        b_rect = pygame.Rect(rect.x + dx, rect.y, rect.width - dx, rect.height)

        if not habilitado:
            c_fundo = (12, 16, 24)
            c_borda = (24, 32, 46)
            c_texto = (80, 92, 110)
            c_icone = (65, 75, 90)
        elif selecionado:
            c_fundo = (24, 46, 84)
            c_borda = (90, 160, 245)
            c_texto = BRANCO
            c_icone = AMARELO
        else:
            c_fundo = (14, 20, 34)
            c_borda = (32, 46, 70)
            c_texto = (195, 212, 235)
            c_icone = (130, 160, 200)

        # Sombra de elevação sutil (cacheada)
        if habilitado:
            sombra_rect = pygame.Rect(b_rect.x, b_rect.y + 2, b_rect.width, b_rect.height)
            s_surf = self._obter_sombra_arredondada(sombra_rect.width, sombra_rect.height, 75 if selecionado else 40, 5)
            surface.blit(s_surf, sombra_rect.topleft)

        # Corpo e borda arredondada concêntrica (better-ui)
        pygame.draw.rect(surface, c_fundo, b_rect, border_radius=5)
        pygame.draw.rect(surface, c_borda, b_rect, 1, border_radius=5)

        # Pílula luminosa neon e indicador animado no item selecionado
        if selecionado and habilitado:
            # Barra vertical neon âmbar / ouro à esquerda
            pilula_neon = pygame.Rect(b_rect.x + 2, b_rect.y + 3, 3, b_rect.height - 6)
            pygame.draw.rect(surface, AMARELO, pilula_neon, border_radius=2)
            # Brilho sutil no topo do botão
            pygame.draw.line(surface, (140, 200, 255), (b_rect.x + 8, b_rect.y + 1), (b_rect.right - 8, b_rect.y + 1), 1)

            if mostrar_cursor:
                # Seta dourada animada com micro-pulso
                osc = 1 if (tick // 14) % 2 == 0 else 0
                x_seta = b_rect.x + 9 + osc
                y_seta = b_rect.centery
                pts_seta = [(x_seta, y_seta - 3), (x_seta + 4, y_seta), (x_seta, y_seta + 3)]
                pygame.draw.polygon(surface, AMARELO, pts_seta)

        # Desenho do micro-ícone pixel art se fornecido
        x_icone = b_rect.x + (22 if (selecionado and mostrar_cursor) else 14)
        if icone:
            self._desenhar_icone_pixel_art(surface, icone, x_icone, b_rect.centery, c_icone)
            x_texto = x_icone + 14
        else:
            x_texto = b_rect.x + (20 if (selecionado and mostrar_cursor) else 14)

        # Renderização do texto com alinhamento óptico
        self._texto(surface, texto, fonte_usar, c_texto, midleft=(x_texto, b_rect.centery), sombra=True)

    def _desenhar_cartao_fake_id(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        player: Any = None,
        tick: int = 0,
        modo_detalhado: bool = False,
    ) -> None:
        """
        Cédula de Identificação do Havaí (Fake ID do McLovin) em alta fidelidade:
        - Cantos arredondados físicos de cartão de crédito (r=6).
        - Cabeçalho arco-íris oficial tricolor integrado suavemente.
        - Chip EMV inteligente dourado e selo de segurança circular do Estado do Havaí.
        - Foto 3x4 do McLovin em moldura rebaixada metálica.
        - Faixa de Organ Donor, código de barras e quote icônica.
        - Feixe reflexivo holográfico (sheen) com clipping estrito (zero vazamentos).
        - Dock de apoio com iluminação neon sutil.
        """
        # 1. Dock / Suporte de neon onde o cartão repousa
        y_dock = rect.bottom - 4
        dock_rect = pygame.Rect(rect.x - 3, y_dock, rect.width + 6, 8)
        pygame.draw.rect(surface, (10, 14, 24), dock_rect, border_radius=3)
        pygame.draw.rect(surface, (25, 38, 60), dock_rect, 1, border_radius=3)
        # Linha de brilho neon no dock
        pygame.draw.line(surface, (60, 130, 225), (rect.x + 2, y_dock + 1), (rect.right - 2, y_dock + 1), 1)

        # 2. Sombra projetada de elevação (cacheada)
        sombra_card = pygame.Rect(rect.x + 2, rect.y + 3, rect.width, rect.height)
        s_surf = self._obter_sombra_arredondada(sombra_card.width, sombra_card.height, 85, 6)
        surface.blit(s_surf, sombra_card.topleft)

        # 3. Corpo do Cartão em plástico laminado
        cor_plastico = (22, 28, 46)
        pygame.draw.rect(surface, cor_plastico, rect, border_radius=6)
        # Borda laminada externa
        pygame.draw.rect(surface, (65, 95, 145), rect, 1, border_radius=6)

        # 4. Cabeçalho Oficial do Havaí com Faixa Arco-íris Integrada
        # Clipping para manter o arco-íris e o brilho dentro dos limites do cartão
        orig_clip = surface.get_clip()
        surface.set_clip(rect)

        y_top = rect.y
        w_top = rect.width
        # Faixas sutis do arco-íris
        pygame.draw.rect(surface, (215, 55, 65), (rect.x, y_top + 1, w_top, 3))
        pygame.draw.rect(surface, (245, 195, 35), (rect.x, y_top + 4, w_top, 3))
        pygame.draw.rect(surface, (35, 105, 205), (rect.x, y_top + 7, w_top, 16))

        # Texto do cabeçalho
        self._texto(surface, "HAWAII", self.fonte_hud_bold, BRANCO, center=(rect.centerx, y_top + 13), sombra=False)
        self._texto(surface, "DRIVER LICENSE", self.fonte_pequena, (200, 230, 255), center=(rect.centerx, y_top + 20), sombra=False)

        # 5. Selo Holográfico D'água do Estado do Havaí (cacheado)
        selo_cx = rect.centerx + 20
        selo_cy = rect.y + 115
        if getattr(self, "_surf_selo_hawai", None) is None:
            selo_surf = pygame.Surface((44, 44), pygame.SRCALPHA)
            pygame.draw.circle(selo_surf, (55, 80, 125, 45), (22, 22), 20, 1)
            pygame.draw.circle(selo_surf, (55, 80, 125, 35), (22, 22), 16, 1)
            pygame.draw.circle(selo_surf, (55, 80, 125, 25), (22, 22), 10)
            self._surf_selo_hawai = selo_surf
        surface.blit(self._surf_selo_hawai, (selo_cx - 22, selo_cy - 22))

        # 6. Moldura 3x4 da Foto do McLovin
        foto_rect = pygame.Rect(rect.x + 10, rect.y + 28, 48, 54)
        pygame.draw.rect(surface, (14, 18, 30), foto_rect, border_radius=3)
        pygame.draw.rect(surface, (85, 120, 175), foto_rect, 1, border_radius=3)

        # Retrato com sutil animação de respiração
        if player and getattr(player, "sprite", None):
            spr = player.sprite
            bob = 1 if (tick // 28) % 2 else 0
            spr_pos = (foto_rect.centerx - spr.get_width() // 2, foto_rect.bottom - spr.get_height() - 2 + bob)
            surface.blit(spr, spr_pos)
        elif getattr(self, "retrato_mclovin", None) is not None:
            surface.blit(self.retrato_mclovin, (foto_rect.centerx - 15, foto_rect.centery - 15))
        else:
            pygame.draw.circle(surface, AMARELO, (foto_rect.centerx, foto_rect.y + 16), 9)
            pygame.draw.rect(surface, AMARELO, (foto_rect.centerx - 12, foto_rect.y + 26, 24, 24), border_radius=2)

        # Cantinhos de metal na foto
        for mx, my in [(foto_rect.left, foto_rect.top), (foto_rect.right - 2, foto_rect.top),
                       (foto_rect.left, foto_rect.bottom - 2), (foto_rect.right - 2, foto_rect.bottom - 2)]:
            pygame.draw.rect(surface, (170, 195, 235), (mx, my, 2, 2))

        # 7. Chip de Segurança EMV Dourado
        chip_rect = pygame.Rect(rect.right - 34, rect.y + 28, 22, 16)
        pygame.draw.rect(surface, (212, 175, 55), chip_rect, border_radius=2)
        pygame.draw.rect(surface, (145, 115, 30), chip_rect, 1, border_radius=2)
        pygame.draw.line(surface, (145, 115, 30), (chip_rect.left + 7, chip_rect.top), (chip_rect.left + 7, chip_rect.bottom - 1))
        pygame.draw.line(surface, (145, 115, 30), (chip_rect.right - 7, chip_rect.top), (chip_rect.right - 7, chip_rect.bottom - 1))
        pygame.draw.line(surface, (145, 115, 30), (chip_rect.left, chip_rect.centery), (chip_rect.right - 1, chip_rect.centery))

        # 8. Campos de Texto Principais (Tipografia DMV)
        dx_txt = foto_rect.right + 7
        self._texto(surface, "4a LIC: 01-47-87441", self.fonte_pequena, (130, 160, 200), topleft=(dx_txt, rect.y + 46))
        self._texto(surface, "McLOVIN", self.fonte_hud_bold, AMARELO, topleft=(dx_txt, rect.y + 57))
        self._texto(surface, "HONOLULU, HI", self.fonte_pequena, (180, 205, 235), topleft=(dx_txt, rect.y + 70))

        # 9. Dados Complementares em Grid
        y_grid = rect.y + 88
        pygame.draw.line(surface, (35, 48, 75), (rect.x + 8, y_grid), (rect.right - 8, y_grid), 1)

        self._texto(surface, "3 DOB: 06/03/1981", self.fonte_pequena, (220, 235, 255), topleft=(rect.x + 10, y_grid + 5))
        self._texto(surface, "4b EXP: 06/03/2008", self.fonte_pequena, (160, 185, 215), topleft=(rect.x + 10, y_grid + 18))
        self._texto(surface, "15 SEX: M", self.fonte_pequena, (175, 200, 230), topleft=(rect.x + 10, y_grid + 31))
        self._texto(surface, "16 HGT: 5-10", self.fonte_pequena, (175, 200, 230), topleft=(rect.x + 76, y_grid + 31))

        # 10. Tag Organ Donor
        donor_rect = pygame.Rect(rect.x + 10, y_grid + 46, rect.width - 20, 18)
        pygame.draw.rect(surface, (26, 20, 30), donor_rect, border_radius=3)
        pygame.draw.rect(surface, (120, 45, 60), donor_rect, 1, border_radius=3)
        # Coração pixel art
        cx_cor = donor_rect.x + 10
        cy_cor = donor_rect.centery
        pygame.draw.rect(surface, (235, 55, 75), (cx_cor - 3, cy_cor - 2, 2, 3))
        pygame.draw.rect(surface, (235, 55, 75), (cx_cor + 1, cy_cor - 2, 2, 3))
        pygame.draw.rect(surface, (235, 55, 75), (cx_cor - 2, cy_cor - 1, 4, 3))
        surface.set_at((cx_cor, cy_cor + 2), (235, 55, 75))
        self._texto(surface, "ORGAN DONOR: YES", self.fonte_pequena, (255, 210, 220), center=(donor_rect.centerx + 8, donor_rect.centery))

        # 11. Código de Barras Autêntico
        y_bar = rect.bottom - 24
        for bx in range(rect.x + 12, rect.right - 12, 3):
            tam_b = 11 if (bx // 3) % 2 == 0 else 7
            cor_b = BRANCO if (bx // 3) % 4 != 0 else (100, 125, 160)
            pygame.draw.line(surface, cor_b, (bx, y_bar), (bx, y_bar + tam_b), 1)

        # Citação Cômica
        self._texto(surface, '"It was either that or Muhammad!"', self.fonte_pequena, (115, 145, 180), center=(rect.centerx, rect.bottom - 6), sombra=False)

        # 12. Efeito de Brilho Holográfico (Sheen) com Recorte Estrito (SEM VAZAMENTOS)
        periodo_sheen = 160
        fase_sheen = tick % periodo_sheen
        if fase_sheen < 40:
            sheen_prog = fase_sheen / 40.0
            sheen_x = rect.x - 16 + int(sheen_prog * (rect.width + 32))
            cache_sheen = getattr(self, "_cache_sheen_card", None)
            if cache_sheen is None:
                cache_sheen = {}
                self._cache_sheen_card = cache_sheen
            sheen_surf = cache_sheen.get(rect.height)
            if sheen_surf is None:
                if len(cache_sheen) >= 16:
                    cache_sheen.clear()
                sheen_surf = pygame.Surface((14, rect.height), pygame.SRCALPHA)
                for lx in range(14):
                    alfa_l = int(95 * math.sin((lx / 13.0) * math.pi))
                    pygame.draw.line(sheen_surf, (220, 245, 255, alfa_l), (lx, 0), (lx, rect.height))
                cache_sheen[rect.height] = sheen_surf
            surface.blit(sheen_surf, (sheen_x, rect.y), special_flags=pygame.BLEND_RGBA_ADD)

        # Restaura o recorte original da surface com segurança
        surface.set_clip(orig_clip)

    def _desenhar_botao_pixel_art(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        texto: str,
        selecionado: bool = False,
        habilitado: bool = True,
        tick: int = 0,
        fonte: pygame.font.Font | None = None,
        mostrar_cursor: bool = True,
    ) -> None:
        """Renderiza um botão com relevo 3D chanfrado 8-bit autêntico (estilo arcade coin-op)."""
        fonte_usar = fonte or self.fonte_hud_bold
        if not habilitado:
            c_fundo = (18, 22, 32)
            c_borda_luz = (30, 36, 50)
            c_borda_sombra = (10, 12, 18)
            c_texto = (85, 95, 115)
        elif selecionado:
            c_fundo = (18, 55, 95)
            c_borda_luz = (120, 240, 255)
            c_borda_sombra = (6, 25, 50)
            c_texto = BRANCO
        else:
            c_fundo = (16, 22, 36)
            c_borda_luz = (45, 65, 95)
            c_borda_sombra = (8, 12, 20)
            c_texto = (195, 210, 230)

        # Preenchimento do corpo
        pygame.draw.rect(surface, c_fundo, rect)

        # Relevo chanfrado 8-bit (bisel)
        pygame.draw.line(surface, c_borda_luz, (rect.left, rect.top), (rect.right - 1, rect.top), 1)
        pygame.draw.line(surface, c_borda_luz, (rect.left, rect.top), (rect.left, rect.bottom - 1), 1)
        pygame.draw.line(surface, c_borda_sombra, (rect.left + 1, rect.bottom - 1), (rect.right - 1, rect.bottom - 1), 1)
        pygame.draw.line(surface, c_borda_sombra, (rect.right - 1, rect.top + 1), (rect.right - 1, rect.bottom - 1), 1)

        # Se selecionado, borda neon pulsante e cantos em degrau
        if selecionado and habilitado:
            cor_neon = CIANO if (tick // 10) % 2 == 0 else AMARELO
            pygame.draw.rect(surface, cor_neon, rect, 1)
            surface.set_at((rect.left, rect.top), BRANCO)
            surface.set_at((rect.right - 1, rect.top), BRANCO)
            surface.set_at((rect.left, rect.bottom - 1), BRANCO)
            surface.set_at((rect.right - 1, rect.bottom - 1), BRANCO)

            if mostrar_cursor:
                blink = (tick // 14) % 2 == 0
                if blink:
                    self._texto(surface, "►", self.fonte_hud_bold, AMARELO, midleft=(rect.left + 6, rect.centery), sombra=False)

        x_txt = rect.centerx + (8 if (selecionado and mostrar_cursor) else 0)
        self._texto(surface, texto, fonte_usar, c_texto, center=(x_txt, rect.centery), sombra=True)

    def _desenhar_retrato_mclovin(
        self,
        surface: pygame.Surface,
        player: Any,
        x: int,
        y: int,
    ) -> None:
        """
        Retrato 12x12 px do McLovin no HUD com reações dinâmicas (Doomguy 8-bit):
        - timer_rosto_anim > 0: Smirk / piscadela triunfante com óculos ajeitados.
        - HP >= 70%: Confiante, óculos alinhados e postura relaxada.
        - 30% <= HP < 70%: Tenso com gota de suor na têmpora.
        - HP < 30%: Pânico com óculos tortos/desalinhados e boca aberta.
        """
        vida = max(0, int(getattr(player, "vida", 100)))
        vida_max = max(1, int(getattr(player, "vida_max", 100)))
        proporcao = vida / vida_max
        em_acerto = getattr(player, "timer_rosto_anim", 0) > 0
        if proporcao <= 0.30:
            retrato_panico = getattr(self, "retrato_mclovin_panico", None)
            if retrato_panico is not None:
                if getattr(self, "_retrato_mclovin_panico_src", None) is not retrato_panico or getattr(self, "_retrato_mclovin_panico_24", None) is None:
                    self._retrato_mclovin_panico_src = retrato_panico
                    self._retrato_mclovin_panico_24 = (
                        retrato_panico
                        if retrato_panico.get_size() == (24, 24)
                        else pygame.transform.smoothscale(retrato_panico, (24, 24))
                    )
                surface.blit(self._retrato_mclovin_panico_24, (x, y))
                pygame.draw.rect(surface, (255, 65, 65), (x, y, 24, 24), 1)
                return
        chave_r = "panico" if proporcao <= 0.30 else ("smirk" if em_acerto else ("ok" if proporcao >= 0.70 else "tenso"))
        cache_r = getattr(self, "_cache_retrato_mclovin", None)
        if cache_r is None:
            cache_r = {}
            self._cache_retrato_mclovin = cache_r
        rosto_escalado = cache_r.get(chave_r)
        if rosto_escalado is None:
            rosto = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.rect(rosto, (25, 28, 38), (0, 0, 12, 12))

            tom_pele = (225, 195, 175) if chave_r == "panico" else (245, 212, 178)
            pygame.draw.rect(rosto, tom_pele, (1, 1, 10, 10))

            cor_cabelo = (65, 42, 26)
            pygame.draw.rect(rosto, cor_cabelo, (1, 1, 10, 2))
            rosto.set_at((2, 3), cor_cabelo)
            rosto.set_at((9, 3), cor_cabelo)
            rosto.set_at((5, 3), cor_cabelo)

            cor_armacao = (20, 20, 25)
            cor_lente = (220, 240, 255)

            if chave_r == "smirk":
                pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3), 1)
                rosto.set_at((3, 5), cor_armacao)
                pygame.draw.rect(rosto, cor_armacao, (6, 4, 4, 3))
                pygame.draw.rect(rosto, cor_lente, (7, 5, 2, 1))
                rosto.set_at((5, 5), cor_armacao)
                rosto.set_at((4, 9), (160, 60, 60))
                rosto.set_at((5, 9), (160, 60, 60))
                rosto.set_at((6, 8), (160, 60, 60))
            elif chave_r == "ok":
                pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3))
                rosto.set_at((3, 5), cor_lente)
                pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
                rosto.set_at((7, 5), cor_lente)
                rosto.set_at((5, 5), cor_armacao)
                rosto.set_at((4, 9), (170, 70, 70))
                rosto.set_at((5, 9), (170, 70, 70))
                rosto.set_at((6, 9), (170, 70, 70))
            elif chave_r == "tenso":
                pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3))
                rosto.set_at((3, 5), cor_lente)
                pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
                rosto.set_at((7, 5), cor_lente)
                rosto.set_at((5, 5), cor_armacao)
                pygame.draw.line(rosto, (150, 60, 60), (4, 9), (7, 9))
                rosto.set_at((10, 4), (0, 200, 255))
                rosto.set_at((10, 5), (0, 150, 255))
            else:
                pygame.draw.rect(rosto, cor_armacao, (2, 5, 3, 3))
                rosto.set_at((3, 6), (255, 255, 255))
                pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
                rosto.set_at((7, 5), (255, 255, 255))
                rosto.set_at((5, 4), cor_armacao)
                pygame.draw.rect(rosto, (140, 30, 30), (4, 8, 4, 2))
                rosto.set_at((5, 8), (240, 240, 240))
                rosto.set_at((1, 4), (0, 220, 255))
                rosto.set_at((10, 3), (0, 220, 255))

            rosto_escalado = pygame.transform.scale_by(rosto, 2)
            cache_r[chave_r] = rosto_escalado

        surface.blit(rosto_escalado, (x, y))
        pygame.draw.rect(surface, (70, 80, 105), (x, y, 24, 24), 1)

    # ------------------------------------------------------------------ SUB-MÓDULOS HUD CYBER-GLASS
    def _desenhar_gauge_dash(
        self,
        surface: pygame.Surface,
        player: Any,
        x: int,
        y: int,
        w: int = 168,
        h: int = 4,
    ) -> None:
        """Desenha o medidor Cyber-Glass de recarga da esquiva/dash com brilho ciano neon."""
        r_calha = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, (14, 18, 28), r_calha, border_radius=2)
        pygame.draw.rect(surface, (36, 48, 68), r_calha, width=1, border_radius=2)

        d_cd = getattr(player, "dash_cooldown", 0)
        d_cd_max = max(1, getattr(player, "dash_cooldown_max", 30))

        if d_cd == 0:
            # Dash 100% pronto e carregado
            pygame.draw.rect(surface, (0, 240, 255), (r_calha.x + 1, r_calha.y + 1, r_calha.width - 2, r_calha.height - 2), border_radius=1)
            pygame.draw.line(surface, (220, 255, 255), (r_calha.x + 1, r_calha.y + 1), (r_calha.right - 2, r_calha.y + 1))
        else:
            # Recarga suave progressiva
            prop = max(0.0, min(1.0, 1.0 - (d_cd / d_cd_max)))
            w_rec = round((r_calha.width - 2) * prop)
            if w_rec > 0:
                pygame.draw.rect(surface, (0, 140, 190), (r_calha.x + 1, r_calha.y + 1, w_rec, r_calha.height - 2), border_radius=1)

    def _desenhar_slot_arma_cyber_glass(
        self,
        surface: pygame.Surface,
        player: Any,
        x: int,
        y: int,
    ) -> int:
        """
        Desenha o slot Cyber-Glass da arma empunhada com feedback visual de cooldown.
        Retorna a largura total ocupada pelo componente para fluxo de layout.
        """
        tipo = ""
        if hasattr(player, "obter_tipo_arma"):
            tipo = player.obter_tipo_arma()

        nomes_armas = {
            "fake_id": ("FAKE ID", (255, 215, 0)),
            "lamina": ("LAMINA", (255, 120, 40)),
            "picareta": ("PICARETA", (0, 220, 255)),
            "teia": ("TEIA", (255, 80, 80)),
            "faca": ("FACA", (230, 60, 60)),
        }
        nome_txt, cor_arma = nomes_armas.get(tipo, ("SOCO", (170, 190, 215)))
        w_slot = 72
        h_slot = 14
        r_slot = pygame.Rect(x, y, w_slot, h_slot)

        # Fundo Cyber-Glass translúcido
        pygame.draw.rect(surface, (12, 16, 26, 225), r_slot, border_radius=4)
        cd_atk = getattr(player, "cooldown_ataque", 0)
        borda_cor = (255, 165, 0) if cd_atk > 0 else cor_arma
        pygame.draw.rect(surface, borda_cor, r_slot, width=1, border_radius=4)

        txt_exibir = f"[{nome_txt}]"
        self._texto(surface, txt_exibir, self.fonte_pequena, borda_cor, center=r_slot.center, sombra=False)
        return w_slot

    def _desenhar_badge_mascote_cyber_glass(
        self,
        surface: pygame.Surface,
        player: Any,
        x: int,
        y: int,
    ) -> int:
        """
        Desenha o chip Cyber-Glass do mascote de suporte ativo.
        Retorna a largura ocupada (ou 0 se o jogador não tiver mascote).
        """
        mascotes = getattr(player, "mascotes", [])
        if not mascotes:
            return 0

        ultimo_pet = str(mascotes[-1])
        if "Freddy" in ultimo_pet:
            nome_pet, cor_pet = "FREDDY", (180, 110, 50)
        elif "Tails" in ultimo_pet:
            nome_pet, cor_pet = "TAILS", (255, 165, 0)
        elif "Woody" in ultimo_pet:
            nome_pet, cor_pet = "WOODY", (255, 215, 0)
        elif "Dino" in ultimo_pet:
            nome_pet, cor_pet = "MINI DINO", (80, 230, 100)
        else:
            nome_pet, cor_pet = "PET", (0, 240, 255)

        txt_pet = f"[PET: {nome_pet}]"
        tam_w = self.fonte_pequena.size(txt_pet)[0] + 10
        w_chip = max(68, tam_w)
        h_chip = 14
        r_chip = pygame.Rect(x, y, w_chip, h_chip)

        pygame.draw.rect(surface, (12, 16, 26, 225), r_chip, border_radius=4)
        pygame.draw.rect(surface, cor_pet, r_chip, width=1, border_radius=4)
        self._texto(surface, txt_pet, self.fonte_pequena, cor_pet, center=r_chip.center, sombra=False)
        return w_chip

    # ------------------------------------------------------------------ HUD
    def desenhar_hud(
        self,
        surface: pygame.Surface,
        player: Any,
        id_fase: int,
        nome_fase: str,
        inimigos_derrotados: int = 0,
        inimigos_total: int = 0,
        tempo_speedrun: str | None = None,
        combo: int = 0,
        combo_timer: int = 0,
        combo_max_timer: int = 150,
        combo_rank: str = "",
        inimigos: list[Any] | None = None,
        fragmento_pos: tuple[float, float] | None = None,
        horda_atual: int = 1,
        total_hordas: int = 3,
    ) -> None:
        """Roteia a renderização do HUD conforme estilo configurado (minimalista ou clássico)."""
        if combo > getattr(self, "_ultimo_combo_hud", 0):
            self._timer_pop_combo_hud = 8
        elif getattr(self, "_timer_pop_combo_hud", 0) > 0:
            self._timer_pop_combo_hud -= 1
        self._ultimo_combo_hud = combo

        if getattr(self, "estilo_hud", "minimalista") == "minimalista":
            self._desenhar_hud_minimalista(
                surface, player, id_fase, nome_fase, inimigos_derrotados,
                inimigos_total, tempo_speedrun, combo, combo_timer,
                combo_max_timer, combo_rank, inimigos, fragmento_pos,
                horda_atual, total_hordas,
            )
        else:
            self._desenhar_hud_classico(
                surface, player, id_fase, nome_fase, inimigos_derrotados,
                inimigos_total, tempo_speedrun, combo, combo_timer,
                combo_max_timer, combo_rank, inimigos, fragmento_pos,
                horda_atual, total_hordas,
            )

    def _desenhar_hud_minimalista(
        self,
        surface: pygame.Surface,
        player: Any,
        id_fase: int,
        nome_fase: str,
        inimigos_derrotados: int = 0,
        inimigos_total: int = 0,
        tempo_speedrun: str | None = None,
        combo: int = 0,
        combo_timer: int = 0,
        combo_max_timer: int = 150,
        combo_rank: str = "",
        inimigos: list[Any] | None = None,
        fragmento_pos: tuple[float, float] | None = None,
        horda_atual: int = 1,
        total_hordas: int = 3,
    ) -> None:
        """
        HUD Minimalista e Periférico de alta legibilidade (Foco e Despoluição Visual):
        - Canto Superior Esquerdo: Retrato, vida e dash compactos (y <= 32).
        - Canto Superior Direito: Horda e Kills compactos sem molduras maciças.
        - Centro da Tela: 100% LIMPO e DESOBSTRUÍDO durante a batalha.
        - Radar de borda inteligente: Exibido apenas se sobrarem <= 2 inimigos vivos na arena.
        """
        # -------------------------------------------------------------------------
        # CANTO SUPERIOR ESQUERDO: Perfil, Vida e Dash Compactos
        # -------------------------------------------------------------------------
        hit_flash = int(getattr(player, "hit_flash_timer", 0))
        jx = (-2 if (hit_flash // 2) % 2 == 0 else 2) if hit_flash > 0 else 0
        cor_borda_hp = (255, 65, 65) if hit_flash > 0 else (45, 60, 85)
        cor_moldura_ret = (255, 65, 65) if hit_flash > 0 else (0, 210, 255)

        rx, ry, rw, rh = 8 + jx, 5, 22, 22
        pygame.draw.rect(surface, (10, 14, 24), (rx - 1, ry - 1, rw + 2, rh + 2), border_radius=4)
        self._desenhar_retrato_mclovin(surface, player, x=rx, y=ry)
        pygame.draw.rect(surface, cor_moldura_ret, (rx - 1, ry - 1, rw + 2, rh + 2), width=1, border_radius=4)

        vida = max(0, int(getattr(player, "vida", 0)))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        vida_ghost = max(float(vida), float(getattr(player, "vida_ghost", vida)))
        prop_vida = max(0.0, min(1.0, vida / vida_max))
        prop_ghost = max(0.0, min(1.0, vida_ghost / vida_max))
        cor_vida = self.cor_verde if prop_vida > 0.5 else self.cor_amarelo if prop_vida > 0.25 else self.cor_vermelho

        # Barra de Vida Minimalista
        larg_barra = 120
        alt_barra = 7
        bx, by = 34 + jx, 5
        r_calha = pygame.Rect(bx, by, larg_barra, alt_barra)
        pygame.draw.rect(surface, (12, 16, 26, 220), r_calha, border_radius=3)
        pygame.draw.rect(surface, cor_borda_hp, r_calha, width=1, border_radius=3)

        w_ghost = round((larg_barra - 2) * prop_ghost)
        if w_ghost > 0:
            pygame.draw.rect(surface, (230, 126, 34), (bx + 1, by + 1, w_ghost, alt_barra - 2), border_radius=2)
        w_vida = round((larg_barra - 2) * prop_vida)
        if w_vida > 0:
            pygame.draw.rect(surface, cor_vida, (bx + 1, by + 1, w_vida, alt_barra - 2), border_radius=2)
            pygame.draw.line(surface, (255, 255, 255, 120), (bx + 1, by + 1), (bx + w_vida, by + 1))

        # Texto numérico compacto ao lado da barra
        self._texto(surface, f"{vida}/{vida_max}", self.fonte_pequena, (240, 245, 255), topleft=(bx + larg_barra + 6, by - 1))

        # Medidor de Dash Minimalista (linha fina neon)
        dash_timer = getattr(player, "dash_cooldown", getattr(player, "dash_cooldown_timer", 0))
        dash_max = getattr(player, "dash_cooldown_max", 35)
        prop_dash = 1.0 if dash_max <= 0 else max(0.0, min(1.0, 1.0 - (dash_timer / dash_max)))
        r_dash = pygame.Rect(bx, by + alt_barra + 2, larg_barra, 3)
        pygame.draw.rect(surface, (14, 18, 28, 200), r_dash, border_radius=1)
        w_dash = round(larg_barra * prop_dash)
        if w_dash > 0:
            cor_dash = (0, 230, 255) if prop_dash >= 1.0 else (0, 140, 180)
            pygame.draw.rect(surface, cor_dash, (bx, by + alt_barra + 2, w_dash, 3), border_radius=1)

        # Sub-linha compacta: Arma Ativa, Habilidade Fake-ID e Supremo
        pos_y_sub = by + alt_barra + 7
        cur_x = bx

        # -------------------------------------------------------------------------
        # ACTION PILLS COMPACTAS (Arma, Habilidade Fake-ID e Supremo)
        # -------------------------------------------------------------------------
        # 1. Micro-slot de Arma
        tipo_arma = ""
        if hasattr(player, "obter_tipo_arma"):
            tipo_arma = player.obter_tipo_arma()
        nomes_armas = {
            "fake_id": ("ID", (255, 215, 0)),
            "lamina": ("LÂM", (255, 120, 40)),
            "picareta": ("PIC", (0, 220, 255)),
            "teia": ("TEIA", (255, 80, 80)),
            "faca": ("FACA", (230, 60, 60)),
        }
        nome_txt, cor_arma = nomes_armas.get(tipo_arma, ("SOCO", (170, 190, 215)))
        w_slot = self.fonte_pequena.size(f"[{nome_txt}]")[0] + 4
        r_slot = pygame.Rect(cur_x, pos_y_sub, w_slot, 12)
        pygame.draw.rect(surface, (10, 14, 24, 200), r_slot, border_radius=3)
        pygame.draw.rect(surface, cor_arma, r_slot, width=1, border_radius=3)
        self._texto(surface, f"[{nome_txt}]", self.fonte_pequena, cor_arma, center=r_slot.center, sombra=False)
        cur_x += w_slot + 3

        # 2. Habilidade Fake-ID de Honolulu (Atordoamento Cômico)
        txt_fid, pronto_fake_id = self._obter_rotulo_fake_id(player)
        cor_fid = (255, 215, 0) if pronto_fake_id else (140, 150, 170)
        w_fid = self.fonte_pequena.size(txt_fid)[0] + 4
        r_fid = pygame.Rect(cur_x, pos_y_sub, w_fid, 12)
        pygame.draw.rect(surface, (10, 14, 24, 200), r_fid, border_radius=3)
        pygame.draw.rect(surface, cor_fid, r_fid, width=1, border_radius=3)
        self._texto(surface, txt_fid, self.fonte_pequena, cor_fid, center=r_fid.center, sombra=False)
        cur_x += w_fid + 3

        # 3. Chip de Energia do Supremo (se houver energia acumulada)
        energia_sup = float(getattr(player, "energia_supremo", 0.0))
        if getattr(player, "fase_atual", 1) != 0 and energia_sup > 0.0:
            pronto_sup = energia_sup >= 100.0
            txt_sup = f"[{self.rotulo_acao('supremo')}: OK]" if pronto_sup else f"[{int(energia_sup)}%]"
            cor_sup = ((255, 255, 255) if (pygame.time.get_ticks() // 150) % 2 == 0 else (255, 215, 0)) if pronto_sup else (0, 225, 255)
            w_sup = self.fonte_pequena.size(txt_sup)[0] + 4
            r_sup = pygame.Rect(cur_x, pos_y_sub, w_sup, 12)
            if pronto_sup:
                try:
                    from efeitos import desenhar_halo_luz
                    desenhar_halo_luz(surface, r_sup.centerx, r_sup.centery, 18, (255, 215, 0), alpha_max=45)
                except Exception:
                    pass
            pygame.draw.rect(surface, (10, 14, 24, 200), r_sup, border_radius=3)
            pygame.draw.rect(surface, cor_sup, r_sup, width=1, border_radius=3)
            self._texto(surface, txt_sup, self.fonte_pequena, cor_sup, center=r_sup.center, sombra=False)
            cur_x += w_sup + 3

        # 4. Chip de Mascote Ativo
        mascotes = getattr(player, "mascotes", [])
        if mascotes:
            ultimo_pet = str(mascotes[-1])
            nome_p = "PET"
            if "Freddy" in ultimo_pet: nome_p = "FREDDY"
            elif "Tails" in ultimo_pet: nome_p = "TAILS"
            elif "Woody" in ultimo_pet: nome_p = "WOODY"
            elif "Dino" in ultimo_pet: nome_p = "DINO"
            w_p = self.fonte_pequena.size(f"[{nome_p}]")[0] + 6
            r_pet = pygame.Rect(cur_x, pos_y_sub, w_p, 12)
            pygame.draw.rect(surface, (10, 14, 24, 200), r_pet, border_radius=3)
            pygame.draw.rect(surface, (80, 230, 140), r_pet, width=1, border_radius=3)
            self._texto(surface, f"[{nome_p}]", self.fonte_pequena, (80, 230, 140), center=r_pet.center, sombra=False)

        # -------------------------------------------------------------------------
        # CANTO SUPERIOR DIREITO: Horda e Kills Compactos
        # -------------------------------------------------------------------------
        if id_fase == 99:
            txt_dir = f"ONDA {inimigos_derrotados + 1} • SOBREVIVÊNCIA"
        else:
            txt_dir = f"HORDA {horda_atual}/{total_hordas} • {inimigos_derrotados}/{inimigos_total} KILLS"
        
        w_dir = self.fonte_hud_bold.size(txt_dir)[0] + 12
        r_dir = pygame.Rect(LARGURA - w_dir - 8, 5, w_dir, 16)
        pygame.draw.rect(surface, (10, 14, 24, 200), r_dir, border_radius=4)
        pygame.draw.rect(surface, (55, 75, 105), r_dir, width=1, border_radius=4)
        self._texto(surface, txt_dir, self.fonte_hud_bold, (240, 245, 255), center=r_dir.center, sombra=False)

        frag_val = getattr(player, "fragmentos", 0)
        if frag_val > 0 and id_fase != 99:
            txt_frag = f"FRAG {frag_val}/10"
            w_f = self.fonte_pequena.size(txt_frag)[0] + 8
            # Ancorado à esquerda do bloco de hordas no topo (y=7), deixando y=24 100% livre para Eventos
            r_frag = pygame.Rect(LARGURA - w_dir - w_f - 14, 7, w_f, 12)
            pygame.draw.rect(surface, (10, 14, 24, 200), r_frag, border_radius=3)
            pygame.draw.rect(surface, CIANO, r_frag, width=1, border_radius=3)
            self._texto(surface, txt_frag, self.fonte_pequena, CIANO, center=r_frag.center, sombra=False)

        # Cronômetro Speedrun (se ativo)
        if tempo_speedrun is not None:
            self._texto(surface, tempo_speedrun, self.fonte_pequena, (200, 220, 255), topright=(LARGURA - 8, 38))

        # Combo compacto (apenas quando combo >= 3 para não poluir a tela)
        if combo >= 3 and combo_timer > 0:
            txt_c = f"x{combo} {combo_rank or 'COMBO'}"
            w_c = self.fonte_pequena.size(txt_c)[0] + 10
            r_c = pygame.Rect(LARGURA - w_c - 8, 52 if tempo_speedrun else 38, w_c, 14)
            em_pop = getattr(self, "_timer_pop_combo_hud", 0) > 0
            if em_pop:
                r_c = r_c.inflate(4, 2)
            pygame.draw.rect(surface, (10, 14, 24, 210), r_c, border_radius=3)
            pygame.draw.rect(surface, (255, 255, 255) if em_pop else (255, 215, 0), r_c, width=1, border_radius=3)
            self._texto(surface, txt_c, self.fonte_pequena, (255, 215, 0), center=r_c.center, sombra=False)

        # -------------------------------------------------------------------------
        # RADAR DE BORDA LIMPO (Apenas para último 1 ou 2 inimigos restantes!)
        # -------------------------------------------------------------------------
        px = getattr(player, "x", float(LARGURA // 2))
        py = getattr(player, "y", float(ALTURA // 2))

        if fragmento_pos is not None:
            fx, fy = fragmento_pos
            f_dist = math.hypot(fx - px, fy - py)
            if f_dist > 85.0:
                ang_f = math.atan2(fy - py, fx - px)
                bx = max(14.0, min(float(LARGURA - 14), px + math.cos(ang_f) * 230.0))
                by = max(42.0, min(float(ALTURA - 14), py + math.sin(ang_f) * 140.0))
                rx_f, ry_f = round(bx), round(by)
                pygame.draw.circle(surface, (255, 215, 0), (rx_f, ry_f), 5)
                pygame.draw.circle(surface, (255, 255, 255), (rx_f, ry_f), 2)

        # Despoluição: Só exibe radar nas bordas se restarem <= 2 inimigos vivos
        if inimigos:
            vivos = [ini for ini in inimigos if getattr(ini, "ativo", False)]
            if len(vivos) <= 2 or id_fase == 99:
                for ini in vivos:
                    ix = float(getattr(ini, "pos_x", ini.rect.centerx))
                    iy = float(getattr(ini, "pos_y", ini.rect.centery))
                    fora = (ix < 10 or ix > LARGURA - 10 or iy < 36 or iy > ALTURA - 10)
                    if fora or math.hypot(ix - px, iy - py) > 230.0:
                        ang_i = math.atan2(iy - py, ix - px)
                        bx = max(12.0, min(float(LARGURA - 12), px + math.cos(ang_i) * 240.0))
                        by = max(42.0, min(float(ALTURA - 12), py + math.sin(ang_i) * 145.0))
                        cos_a, sin_a = math.cos(ang_i), math.sin(ang_i)
                        p1 = (round(bx + cos_a * 6), round(by + sin_a * 6))
                        p2 = (round(bx - sin_a * 4 - cos_a * 3), round(by + cos_a * 4 - sin_a * 3))
                        p3 = (round(bx + sin_a * 4 - cos_a * 3), round(by - cos_a * 4 - sin_a * 3))
                        pygame.draw.polygon(surface, (255, 45, 45), [p1, p2, p3])
                        pygame.draw.polygon(surface, (255, 220, 220), [p1, p2, p3], 1)

    def _desenhar_hud_classico(
        self,
        surface: pygame.Surface,
        player: Any,
        id_fase: int,
        nome_fase: str,
        inimigos_derrotados: int = 0,
        inimigos_total: int = 0,
        tempo_speedrun: str | None = None,
        combo: int = 0,
        combo_timer: int = 0,
        combo_max_timer: int = 150,
        combo_rank: str = "",
        inimigos: list[Any] | None = None,
        fragmento_pos: tuple[float, float] | None = None,
        horda_atual: int = 1,
        total_hordas: int = 3,
    ) -> None:
        """
        Desenha o HUD superior no estilo Tres Ilhas Arcade (Neo-Retro 16-Bit)
        polido segundo a skill better-ui (raios concentricos, sombras e alinhamento optico):
        - Ilha Esquerda (Perfil e Vida): Placa arredondada (r=6), visor do McLovin (r=4),
          Ghost Bar de decaimento suave (r=3), barra ativa (r=2) e badges de status.
        - Ilha Central (Cartucho Dimensional): Placa arredondada (r=6) com destaque luminoso
          na cor tematica da dimensao, tag [DIMENSAO XX] e nome da fase.
        - Ilha Direita (Hordas e Reliquias): Placa arredondada (r=6) com LEDs de neon para hordas,
          contador de inimigos e fragmentos cosmicos.
        - Modulos auxiliares: Combo Style Rank e Cronometro com bordas arredondadas.
        - Radar de borda para inimigos e fragmentos.
        """
        surf_hud = getattr(self, "_surf_hud_barra", None)
        if surf_hud is None:
            surf_hud = pygame.Surface((LARGURA, 46), pygame.SRCALPHA)
            self._surf_hud_barra = surf_hud
        surf_hud.fill((0, 0, 0, 0))
        cor_placa_bg = (12, 16, 26, 225)
        cor_borda_metal = (55, 72, 100)
        hit_flash = int(getattr(player, "hit_flash_timer", 0))
        jx = (-2 if (hit_flash // 2) % 2 == 0 else 2) if hit_flash > 0 else 0
        cor_borda_ilha = (255, 65, 65) if hit_flash > 0 else cor_borda_metal
        cor_moldura_ret = (255, 65, 65) if hit_flash > 0 else (0, 210, 255)

        # -------------------------------------------------------------------------
        # ILHA 1: Perfil, Vida e Dash do McLovin (x=6, y=3, w=206, h=33, border_radius=6)
        # -------------------------------------------------------------------------
        r_ilha_esq = pygame.Rect(6 + jx, 3, 206, 33)
        pygame.draw.rect(surf_hud, cor_placa_bg, r_ilha_esq, border_radius=6)
        pygame.draw.rect(surf_hud, cor_borda_ilha, r_ilha_esq, width=1, border_radius=6)

        # Retrato do McLovin emoldurado com raio concentrico (inner r=4 + padding 2 = outer r=6)
        rx, ry, rw, rh = 10 + jx, 5, 24, 24
        pygame.draw.rect(surf_hud, (8, 12, 18), (rx, ry, rw, rh), border_radius=4)
        self._desenhar_retrato_mclovin(surf_hud, player, x=rx, y=ry)
        pygame.draw.rect(surf_hud, cor_moldura_ret, (rx, ry, rw, rh), width=1, border_radius=4)

        # Dados numericos e nome
        vida = max(0, int(getattr(player, "vida", 0)))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        vida_ghost = max(float(vida), float(getattr(player, "vida_ghost", vida)))
        prop_vida = max(0.0, min(1.0, vida / vida_max))
        prop_ghost = max(0.0, min(1.0, vida_ghost / vida_max))
        cor_vida = self.cor_verde if prop_vida > 0.5 else self.cor_amarelo if prop_vida > 0.25 else self.cor_vermelho

        self._texto(surf_hud, "McLOVIN", self.fonte_pequena, AMARELO, topleft=(38 + jx, 4))
        self._texto(surf_hud, f"HP {vida}/{vida_max}", self.fonte_pequena, (240, 245, 255), topright=(206 + jx, 4))

        # Calha da Barra de Vida com Ghost Bar de Decaimento Suave
        r_calha = pygame.Rect(38 + jx, 16, 168, 7)
        pygame.draw.rect(surf_hud, (18, 22, 32), r_calha, border_radius=3)
        pygame.draw.rect(surf_hud, (255, 65, 65) if hit_flash > 0 else (42, 54, 76), r_calha, width=1, border_radius=3)

        # 1. Camada Fantasma (Ghost Bar - Ambar/Laranja de decaimento suave)
        w_ghost = round((r_calha.width - 2) * prop_ghost)
        if w_ghost > 0:
            pygame.draw.rect(surf_hud, (230, 126, 34), (r_calha.x + 1, r_calha.y + 1, w_ghost, r_calha.height - 2), border_radius=2)

        # 2. Camada de Vida Ativa (Verde/Amarelo/Vermelho)
        w_vida = round((r_calha.width - 2) * prop_vida)
        if w_vida > 0:
            pygame.draw.rect(surf_hud, cor_vida, (r_calha.x + 1, r_calha.y + 1, w_vida, r_calha.height - 2), border_radius=2)
            pygame.draw.line(surf_hud, (255, 255, 255, 120), (r_calha.x + 1, r_calha.y + 1), (r_calha.x + w_vida, r_calha.y + 1))

        # 3. Medidor de Dash / Esquiva Cyber-Glass
        self._desenhar_gauge_dash(surf_hud, player, x=38 + jx, y=25, w=168, h=4)

        # -------------------------------------------------------------------------
        # ILHA 2: Cartucho Dimensional e Universo (Centralizada, w=206, h=33, r=6)
        # -------------------------------------------------------------------------
        mod_cen_w = 206
        mod_cen_x = (LARGURA - mod_cen_w) // 2
        r_ilha_cen = pygame.Rect(mod_cen_x, 3, mod_cen_w, 33)
        dados_tema = CORES_TEMAS_FASES.get(id_fase, {"nome": nome_fase.upper(), "cor": (0, 230, 255)})
        cor_tema = dados_tema.get("cor", (0, 230, 255))

        pygame.draw.rect(surf_hud, (10, 14, 22, 230), r_ilha_cen, border_radius=6)
        pygame.draw.rect(surf_hud, cor_tema, r_ilha_cen, width=1, border_radius=6)

        if id_fase == 99:
            self._texto(surf_hud, "[DESAFIO COSMICO]", self.fonte_pequena, AMARELO, center=(r_ilha_cen.centerx, 11))
            self._texto(surf_hud, "MARATONA MULTIVERSAL", self.fonte_hud_bold, CIANO, center=(r_ilha_cen.centerx, 23))
        else:
            tag_dim = f"[DIMENSAO {id_fase:02d}]"
            nome_exibir = dados_tema.get("nome", nome_fase.upper())
            if not nome_exibir:
                nome_exibir = f"FASE {id_fase}"
            self._texto(surf_hud, tag_dim, self.fonte_pequena, AMARELO, center=(r_ilha_cen.centerx, 11))
            self._texto(surf_hud, nome_exibir, self.fonte_hud_bold, BRANCO, center=(r_ilha_cen.centerx, 23))

        # -------------------------------------------------------------------------
        # ILHA 3: Hordas e Objetivos Multiversais (x=428, y=3, w=206, h=33, r=6)
        # -------------------------------------------------------------------------
        mod_dir_w = 206
        mod_dir_x = LARGURA - mod_dir_w - 6
        r_ilha_dir = pygame.Rect(mod_dir_x, 3, mod_dir_w, 33)
        pygame.draw.rect(surf_hud, cor_placa_bg, r_ilha_dir, border_radius=6)
        pygame.draw.rect(surf_hud, cor_borda_metal, r_ilha_dir, width=1, border_radius=6)

        if id_fase == 99:
            total_ondas = inimigos_total if inimigos_total > 0 else 20
            self._texto(surf_hud, f"ONDA {inimigos_derrotados + 1}/{total_ondas}", self.fonte_hud_bold, AMARELO, center=(r_ilha_dir.centerx, 11))
            self._texto(surf_hud, "SOBREVIVENCIA", self.fonte_pequena, CIANO, center=(r_ilha_dir.centerx, 23))
        else:
            self._texto(surf_hud, "HORDA", self.fonte_pequena, (180, 195, 215), topleft=(mod_dir_x + 8, 5))
            for h in range(1, total_hordas + 1):
                lx = mod_dir_x + 58 + (h - 1) * 14
                r_led = pygame.Rect(lx, 6, 10, 8)
                cor_led = (0, 230, 255) if h <= horda_atual else (25, 34, 48)
                borda_led = (200, 245, 255) if h <= horda_atual else (48, 62, 85)
                pygame.draw.rect(surf_hud, cor_led, r_led, border_radius=2)
                pygame.draw.rect(surf_hud, borda_led, r_led, width=1, border_radius=2)

            txt_ini = f"Kills {inimigos_derrotados}/{inimigos_total}" if inimigos_total > 0 else f"Kills {inimigos_derrotados}"
            self._texto(surf_hud, txt_ini, self.fonte_pequena, (245, 110, 100), topleft=(mod_dir_x + 8, 19))
            frag_val = getattr(player, "fragmentos", 0)
            self._texto(surf_hud, f"Frag {frag_val}/10", self.fonte_pequena, CIANO, topright=(mod_dir_x + mod_dir_w - 8, 19))

        surface.blit(surf_hud, (0, 0))

        # -------------------------------------------------------------------------
        # SUB-ROW CYBER-GLASS: SLOT DE ARMA, CHIP DE MASCOTE E STATUS FLUTUANTES
        # -------------------------------------------------------------------------
        cur_bx = 8
        pos_y_sub = 38

        # 1. Slot de Arma Ativa Cyber-Glass
        w_arma = self._desenhar_slot_arma_cyber_glass(surface, player, cur_bx, pos_y_sub)
        cur_bx += w_arma + 4

        # 1.5 Chip de Energia do Supremo ("Autoridade Havaiana")
        energia_sup = float(getattr(player, "energia_supremo", 0.0))
        if getattr(player, "fase_atual", 1) != 0 and energia_sup > 0.0:
            pronto = energia_sup >= 100.0
            txt_sup = "[SUPREMO: Q]" if pronto else f"[HYPE {int(energia_sup)}%]"
            cor_sup = ((255, 255, 255) if (pygame.time.get_ticks() // 150) % 2 == 0 else (255, 215, 0)) if pronto else (0, 225, 255)
            tem_simbolo = pronto and getattr(self, "simbolo_hud_supremo", None) is not None
            tam_texto = self.fonte_pequena.size(txt_sup)[0]
            larg_total = tam_texto + (24 if tem_simbolo else 10)
            r_sup = pygame.Rect(cur_bx, pos_y_sub, max(78 if tem_simbolo else 66, larg_total), 14)
            if pronto:
                try:
                    from efeitos import desenhar_halo_luz
                    desenhar_halo_luz(surface, r_sup.centerx, r_sup.centery, 18, (255, 215, 0), alpha_max=45)
                except Exception:
                    pass
            pygame.draw.rect(surface, (12, 16, 26, 225), r_sup, border_radius=4)
            pygame.draw.rect(surface, cor_sup, r_sup, width=1, border_radius=4)

            if tem_simbolo:
                surface.blit(self.simbolo_hud_supremo, (r_sup.x + 3, r_sup.y + 1))
                self._texto(surface, txt_sup, self.fonte_pequena, cor_sup, topleft=(r_sup.x + 18, r_sup.y + 1), sombra=False)
            else:
                self._texto(surface, txt_sup, self.fonte_pequena, cor_sup, center=r_sup.center, sombra=False)
            cur_bx += r_sup.width + 4

        # 2. Chip de Mascote Ativo Cyber-Glass
        w_pet = self._desenhar_badge_mascote_cyber_glass(surface, player, cur_bx, pos_y_sub)
        if w_pet > 0:
            cur_bx += w_pet + 4

        # 3. Badges de Status Flutuantes ([ESCUDO], [+VEL], [P-DASH])
        badges: list[tuple[str, tuple[int, int, int]]] = []
        if getattr(player, "escudo_ativo", False):
            badges.append(("[ESCUDO]", (255, 215, 0)))
        if getattr(player, "boost_vel_timer", 0) > 0:
            badges.append(("[+VEL]", (0, 240, 255)))
        if getattr(player, "perfect_dash_timer", 0) > 0:
            badges.append(("[P-DASH]", (130, 255, 255)))

        if badges:
            for txt_b, cor_b in badges:
                tam_w = self.fonte_pequena.size(txt_b)[0] + 8
                r_b = pygame.Rect(cur_bx, pos_y_sub, tam_w, 14)
                pygame.draw.rect(surface, (14, 18, 28), r_b, border_radius=4)
                pygame.draw.rect(surface, cor_b, r_b, width=1, border_radius=4)
                self._texto(surface, txt_b, self.fonte_pequena, cor_b, center=r_b.center, sombra=False)
                cur_bx += tam_w + 4

        # -------------------------------------------------------------------------
        # CRONOMETRO DE SPEEDRUN
        # -------------------------------------------------------------------------
        if tempo_speedrun:
            pos_y_timer = 56
            r_timer = pygame.Rect(8, pos_y_timer, 84, 16)
            pygame.draw.rect(surface, (10, 14, 24, 220), r_timer, border_radius=5)
            pygame.draw.rect(surface, (45, 65, 95), r_timer, width=1, border_radius=5)
            self._texto(surface, tempo_speedrun, self.fonte_pequena, AMARELO, center=r_timer.center, sombra=False)

        # -------------------------------------------------------------------------
        # COMBO STYLE RANK DINAMICO
        # -------------------------------------------------------------------------
        if combo >= 2 and combo_timer > 0:
            pct_combo = max(0.0, min(1.0, combo_timer / max(1, combo_max_timer)))
            w_c, h_c = 154, 28
            r_combo = pygame.Rect(LARGURA - w_c - 8, 36, w_c, h_c)
            em_pop = getattr(self, "_timer_pop_combo_hud", 0) > 0
            if em_pop:
                r_combo = r_combo.inflate(4, 2)
            pygame.draw.rect(surface, (12, 14, 22, 230), r_combo, border_radius=6)

            if combo >= 15:
                cor_combo = (255, 215, 0)
                txt_rank = "NOTA 10 DO RAVEL!"
                sub_acad = "LENDARIO UNIESP"
            elif combo >= 12:
                cor_combo = (0, 235, 255)
                txt_rank = "McLOVIN!"
                sub_acad = "CRANIO DA TURMA"
            elif combo >= 8:
                cor_combo = (255, 65, 65)
                txt_rank = "SUPERBAD!"
                sub_acad = "VETERANO"
            elif combo >= 5:
                cor_combo = (255, 165, 30)
                txt_rank = "RADICAL!"
                sub_acad = "MONITOR"
            else:
                cor_combo = (60, 230, 110)
                txt_rank = "NICE!"
                sub_acad = "CALOURO"
            if combo_rank:
                txt_rank = combo_rank

            pygame.draw.rect(surface, (255, 255, 255) if em_pop else cor_combo, r_combo, width=1, border_radius=6)
            w_bar = round((w_c - 6) * pct_combo)
            if w_bar > 0:
                pygame.draw.rect(surface, cor_combo, (r_combo.x + 3, r_combo.bottom - 4, w_bar, 2), border_radius=1)

            self._texto(surface, f"x{combo} {txt_rank}", self.fonte_pequena, cor_combo, center=(r_combo.centerx, r_combo.y + 8))
            self._texto(surface, f"• {sub_acad} •", self.fonte_pequena, (220, 230, 245), center=(r_combo.centerx, r_combo.y + 19), sombra=False)

        # -------------------------------------------------------------------------
        # RADAR DE BORDA DE TELA
        # -------------------------------------------------------------------------
        px = getattr(player, "x", float(LARGURA // 2))
        py = getattr(player, "y", float(ALTURA // 2))

        if fragmento_pos is not None:
            fx, fy = fragmento_pos
            f_dist = math.hypot(fx - px, fy - py)
            if f_dist > 85.0:
                ang_f = math.atan2(fy - py, fx - px)
                bx = max(14.0, min(float(LARGURA - 14), px + math.cos(ang_f) * 230.0))
                by = max(42.0, min(float(ALTURA - 14), py + math.sin(ang_f) * 140.0))
                rx, ry = round(bx), round(by)
                pygame.draw.circle(surface, (255, 215, 0), (rx, ry), 5)
                pygame.draw.circle(surface, (255, 255, 255), (rx, ry), 2)

        if inimigos:
            vivos_c = [ini for ini in inimigos if getattr(ini, "ativo", False)]
            if len(vivos_c) <= 2 or id_fase == 99:
                for ini in vivos_c:
                    ix = float(getattr(ini, "pos_x", ini.rect.centerx))
                    iy = float(getattr(ini, "pos_y", ini.rect.centery))
                    fora = (ix < 10 or ix > LARGURA - 10 or iy < 36 or iy > ALTURA - 10)
                    if fora or math.hypot(ix - px, iy - py) > 230.0:
                        ang_i = math.atan2(iy - py, ix - px)
                        bx = max(12.0, min(float(LARGURA - 12), px + math.cos(ang_i) * 240.0))
                        by = max(42.0, min(float(ALTURA - 12), py + math.sin(ang_i) * 145.0))
                        cos_a, sin_a = math.cos(ang_i), math.sin(ang_i)
                        p1 = (round(bx + cos_a * 6), round(by + sin_a * 6))
                        p2 = (round(bx - sin_a * 4 - cos_a * 3), round(by + cos_a * 4 - sin_a * 3))
                        p3 = (round(bx + sin_a * 4 - cos_a * 3), round(by - cos_a * 4 - sin_a * 3))
                        pygame.draw.polygon(surface, (255, 45, 45), [p1, p2, p3])
                        pygame.draw.polygon(surface, (255, 220, 220), [p1, p2, p3], 1)

    def desenhar_balao_mclovin(
        self,
        surface: pygame.Surface,
        texto: str,
        timer_restante: int,
        timer_max: int = 220,
        fase: int | None = None,
        tick: int = 0,
    ) -> None:
        """
        Balão cômico de reação do McLovin (Superbad) ao ingressar em cada dimensão.
        Renderizado de forma não-bloqueante na base da tela (320x180).
        """
        if timer_restante <= 0 or not texto:
            return

        # Efeito de fade-in (primeiros 15 frames) e fade-out (últimos 25 frames)
        if timer_restante > timer_max - 15:
            fator_fade = (timer_max - timer_restante) / 15.0
        elif timer_restante < 25:
            fator_fade = timer_restante / 25.0
        else:
            fator_fade = 1.0

        alfa = max(10, min(235, int(230 * max(0.0, min(1.0, fator_fade)))))

        # Caixa de diálogo posicionada na base da tela para resolução 640x360
        caixa = pygame.Rect(20, ALTURA - 70, LARGURA - 40, 58)

        # Fundo 100% sólido e opaco (elimina qualquer transparência e vazamento do chão)
        pygame.draw.rect(surface, (10, 14, 24), caixa)

        # Moldura neon retro com cantos chanfrados 8-bit
        cor_borda = (0, 220, 255) if (tick // 18) % 2 == 0 else (60, 240, 255)
        pygame.draw.rect(surface, cor_borda, caixa, 1)
        pygame.draw.rect(surface, (5, 8, 14), caixa.inflate(-2, -2), 1)

        # Retrato temático do McLovin na lateral esquerda da caixa
        offset_texto_x = 12
        eh_panico = (fase in (4, 7, 10)) or any(p in texto for p in ("animatronics", "slashers", "DINOSSAUROS"))
        retrato_escolhido = self.retrato_mclovin_panico if (eh_panico and getattr(self, "retrato_mclovin_panico", None) is not None) else getattr(self, "retrato_mclovin", None)
        if retrato_escolhido is not None:
            mold_ret = pygame.Rect(caixa.x + 8, caixa.y + 10, 38, 38)
            pygame.draw.rect(surface, (14, 18, 30), mold_ret)
            pygame.draw.rect(surface, (241, 196, 15), mold_ret, 1)
            pygame.draw.rect(surface, (255, 60, 60) if eh_panico else (241, 196, 15), mold_ret, 1)
            ret_blit = pygame.transform.smoothscale(retrato_escolhido, (30, 30)) if retrato_escolhido.get_size() != (30, 30) else retrato_escolhido
            surface.blit(ret_blit, (mold_ret.x + 4, mold_ret.y + 4))
            offset_texto_x = 54

        # Badge do locutor estilo Superbad posicionado sobre a borda superior
        largura_badge = 140
        badge = pygame.Rect(caixa.x + 12, caixa.y - 9, largura_badge, 15)
        pygame.draw.rect(surface, (15, 22, 38), badge)
        pygame.draw.rect(surface, AMARELO, badge, 1)
        pygame.draw.rect(surface, (255, 60, 60) if eh_panico else AMARELO, badge, 1)
        self._texto(surface, "McLOVIN EM PÂNICO!" if eh_panico else "McLOVIN: 25 ANOS", self.fonte_hud_bold, (255, 80, 80) if eh_panico else AMARELO, center=badge.center, sombra=False, antialias=True)

        # Texto multilinha com quebra segura de palavras
        rect_texto = pygame.Rect(caixa.x + offset_texto_x, caixa.y + 8, caixa.width - offset_texto_x - 16, 32)
        self._texto_multilinha(
            surface,
            texto,
            self.fonte_pequena,
            BRANCO,
            rect_texto,
            espacamento=2,
            sombra=True,
            antialias=True,
        )

        # Prompt interativo piscante de avanço para a luta
        if (tick // 18) % 2 == 0:
            prompt_texto = "[ ESPAÇO / ENTER ] Lutar >>"
            self._texto(
                surface,
                prompt_texto,
                self.fonte_hud,
                (255, 220, 70),
                sombra=True,
                antialias=True,
                bottomright=(caixa.right - 10, caixa.bottom - 4),
            )

    def desenhar_banner_horda(
        self,
        surface: pygame.Surface,
        texto_horda: str,
        subtexto: str = "",
        timer: int = 0,
        duracao_total: int = 90,
    ) -> None:
        """
        Banner retrô de transição de horda dimensional centralizado com estilo arcade.
        Exibe avisos como 'HORDA 2 / 3', 'HORDA FINAL 3 / 3' com moldura pulsante.
        """
        if timer <= 0 or not texto_horda:
            return

        # Animação suave de entrada e saída
        if timer < 20:
            alfa = int(255 * (timer / 20.0))
        elif timer > duracao_total - 15:
            alfa = int(255 * ((duracao_total - timer) / 15.0))
        else:
            alfa = 255
        alfa = max(20, min(255, alfa))

        largura_b = 380
        altura_b = 48
        surf_banner = pygame.Surface((largura_b, altura_b), pygame.SRCALPHA)
        surf_banner.fill((10, 12, 22, min(230, alfa)))

        cor_borda = (255, 215, 0) if ("FINAL" in texto_horda.upper() or "3 / 3" in texto_horda) else (0, 230, 255)
        pygame.draw.rect(surf_banner, (*cor_borda, alfa), (0, 0, largura_b, altura_b), 2)
        pygame.draw.rect(surf_banner, (255, 255, 255, min(140, alfa)), (2, 2, largura_b - 4, altura_b - 4), 1)

        bx = (LARGURA - largura_b) // 2
        by = 135
        surface.blit(surf_banner, (bx, by))

        # Texto da horda e subtexto
        self._texto(surface, texto_horda, self.fonte_titulo, cor_borda, center=(LARGURA // 2, by + 16), sombra=True)
        if subtexto:
            self._texto(surface, subtexto, self.fonte_hud_bold, (240, 245, 255), center=(LARGURA // 2, by + 34), sombra=True)

    # ------------------------------------------------------------------ telas
    def desenhar_menu(
        self,
        surface: pygame.Surface,
        fundo: pygame.Surface | None = None,
        tick: int = 0,
        player: Any = None,
        opcao_selecionada: int = 0,
        tem_save: bool = False,
        dados_save: dict | None = None,
    ) -> None:
        """
        Tela inicial premium com estética retrô 8-bit, espaço multiversal estrelado,
        logo arcade em relevo, carteira falsa havaiana do McLovin ultra detalhada
        com brilho holográfico e menu com navegação arcade destacada.
        """
        if getattr(self, "tema_menu", "hollow_knight") == "hollow_knight":
            self._desenhar_fundo_hollow_knight(surface, tick)
            self._desenhar_cabecalho_hollow_knight(surface, tick)
            self._desenhar_menu_hollow_knight(
                surface, tick, opcao_selecionada, tem_save=tem_save, dados_save=dados_save
            )
            self._desenhar_detalhes_rodape_hollow_knight(
                surface, tick, tem_save=tem_save, dados_save=dados_save
            )
            return

        surface.fill((8, 10, 18))

        # 1. Campo de estrelas com 3 planos de parallax e brilho pulsante
        for i in range(48):
            camada_est = 3 if i % 4 == 0 else (2 if i % 2 == 0 else 1)
            sx = (i * 29 + (tick // (5 // camada_est)) * (1 if i % 3 != 0 else -1)) % LARGURA
            sy = (i * 19 + (tick // (7 // camada_est))) % (ALTURA - 16)
            pulso = 130 + int(95 * math.sin((tick + i * 11) * 0.07))
            if camada_est == 3:
                cor_est = (pulso, min(255, pulso + 40), 255)
            elif camada_est == 2:
                cor_est = (pulso - 20, pulso, pulso)
            else:
                cor_est = (max(40, pulso - 60), max(40, pulso - 60), pulso - 20)
            surface.set_at((sx, sy), cor_est)

        # 2. Fenda Dimensional Viva no fundo + Grade cibernética 3D com perspectiva
        cores_fenda = [
            (0, 210, 255),
            (80, 240, 150),
            (180, 120, 255),
            (255, 200, 50),
            (255, 140, 60),
            (240, 90, 180),
            (100, 200, 255),
            (255, 215, 0),
            (235, 80, 80),
        ]
        cor_fenda = cores_fenda[opcao_selecionada % len(cores_fenda)]
        cx_fenda, cy_fenda = 118, 175
        for r_anel in (84, 72, 60):
            ang_f = tick * 0.04 + r_anel * 0.1
            ox = int(math.cos(ang_f) * 3)
            oy = int(math.sin(ang_f) * 3)
            cor_anel = (cor_fenda[0] // 5, cor_fenda[1] // 5, cor_fenda[2] // 5)
            pygame.draw.circle(surface, cor_anel, (cx_fenda + ox, cy_fenda + oy), r_anel, 1)

        # Grade horizontal animada
        offset_grid = (tick // 3) % 10
        for gy in range(270 + offset_grid, ALTURA, 10):
            opac = min(80, (gy - 260) * 8)
            cor_linha = (16 + opac // 4, 24 + opac // 3, 48 + opac // 2)
            pygame.draw.line(surface, cor_linha, (0, gy), (LARGURA, gy), 1)
        # Raios de perspectiva 3D convergindo no horizonte
        vx_horizonte, vy_horizonte = LARGURA // 2, 265
        for rx_base in range(-160, LARGURA + 161, 80):
            pygame.draw.line(surface, (20, 32, 58), (vx_horizonte, vy_horizonte), (rx_base, ALTURA), 1)

        # 3. Logotipo Principal Oficial estilo Superbad ("FAKE ID: MULTIVERSE ADVENTURE")
        flutua = 1 if (tick // 24) % 2 else 0
        y_logo = 26 + flutua
        x_logo = LARGURA // 2

        if getattr(self, "logo_fake_id", None) is not None:
            rect_logo = self.logo_fake_id.get_rect(center=(x_logo, y_logo))
            # Sombra suave sob o logo
            sombra_surf = getattr(self, "_sombra_logo_fake_id", None)
            if sombra_surf is None or sombra_surf.get_size() != self.logo_fake_id.get_size():
                sombra_surf = pygame.Surface(self.logo_fake_id.get_size(), pygame.SRCALPHA)
                for sx in range(self.logo_fake_id.get_width()):
                    for sy in range(self.logo_fake_id.get_height()):
                        _, _, _, a = self.logo_fake_id.get_at((sx, sy))
                        if a > 40:
                            sombra_surf.set_at((sx, sy), (0, 0, 0, int(a * 0.75)))
                self._sombra_logo_fake_id = sombra_surf
            surface.blit(sombra_surf, (rect_logo.x + 2, rect_logo.y + 2))
            surface.blit(self.logo_fake_id, rect_logo)
        else:
            # Fallback procedural retrô
            for offset_s in (3, 2):
                self._texto(surface, "FAKE ID", self.fonte_titulo, (4, 6, 12), center=(x_logo + offset_s, y_logo + offset_s), sombra=False)
            self._texto(surface, "FAKE ID", self.fonte_titulo, (180, 110, 10), center=(x_logo + 1, y_logo + 1), sombra=False)
            self._texto(surface, "FAKE ID", self.fonte_titulo, (255, 215, 0), center=(x_logo, y_logo), sombra=False)
            self._texto(surface, "• MULTIVERSE ADVENTURE •", self.fonte_pequena, (140, 180, 230), center=(x_logo, y_logo + 16), sombra=True)

        # Badge "DOC. 616" metálica arredondada no topo direito
        badge = pygame.Rect(LARGURA - 96, 12, 84, 18)
        pygame.draw.rect(surface, (140, 24, 38), badge, border_radius=4)
        pygame.draw.rect(surface, (230, 90, 105), badge, 1, border_radius=4)
        self._texto(surface, "DOC. 616", self.fonte_pequena, (255, 230, 230), center=badge.center, sombra=False)

        # ------------------------------------------------------------------
        # 4. Carteira Falsa do Havaí (Hawaii Fake ID) em Dock Físico Neon + Orbe Mascote
        # ------------------------------------------------------------------
        id_rect = pygame.Rect(44, 54, 150, 242)
        self._desenhar_cartao_fake_id(surface, id_rect, player=player, tick=tick, modo_detalhado=False)

        # Mini Orbe / Mascote Cósmico orbitando o topo da carteira
        ang_orb = tick * 0.08
        mx_orb = id_rect.right - 14 + int(math.cos(ang_orb) * 6)
        my_orb = id_rect.y + 12 + int(math.sin(ang_orb * 1.5) * 3)
        pygame.draw.circle(surface, cor_fenda, (mx_orb, my_orb), 4)
        pygame.draw.circle(surface, BRANCO, (mx_orb - 1, my_orb - 1), 1)

        # ------------------------------------------------------------------
        # 5. Painel de Opções do Menu Cyber-Glass
        # ------------------------------------------------------------------
        painel_menu = pygame.Rect(214, 54, 382, 242)
        # Sombra de elevação do painel
        s_menu = pygame.Surface((painel_menu.width, painel_menu.height), pygame.SRCALPHA)
        pygame.draw.rect(s_menu, (0, 0, 0, 85), s_menu.get_rect(), border_radius=8)
        surface.blit(s_menu, (painel_menu.x + 2, painel_menu.y + 3))

        # Corpo translúcido e borda concêntrica (better-ui)
        pygame.draw.rect(surface, (12, 17, 30), painel_menu, border_radius=8)
        pygame.draw.rect(surface, (36, 52, 80), painel_menu, 1, border_radius=8)

        opcoes = [
            (idiomas.t("menu_novo_jogo"), True, "novo_jogo"),
            (idiomas.t("menu_continuar"), tem_save, "continuar"),
            (idiomas.t("menu_selecao_fases"), tem_save, "selecao_fases"),
            (idiomas.t("menu_codice"), True, "codice"),
            (idiomas.t("menu_conquistas"), True, "conquistas"),
            (idiomas.t("menu_sala_retro"), True, "sala_retro"),
            (idiomas.t("menu_configuracoes"), True, "configuracoes"),
            (idiomas.t("menu_creditos"), True, "creditos"),
            (idiomas.t("menu_sair"), True, "sair"),
        ]

        y_base = 67
        espaco_opcoes = 21

        for idx, (nome, habilitada, icone_id) in enumerate(opcoes):
            y_item = y_base + idx * espaco_opcoes
            selecionado = (idx == opcao_selecionada)
            btn_rect = pygame.Rect(painel_menu.x + 12, y_item - 9, painel_menu.width - 24, 19)
            self._desenhar_botao_cyber_glass(
                surface,
                btn_rect,
                nome,
                selecionado=selecionado,
                habilitado=habilitada,
                icone=icone_id,
                tick=tick,
                fonte=self.fonte_hud_bold,
                mostrar_cursor=True,
            )

        # Status do progresso salvo no rodapé do painel (Memory Card Retrô)
        badge_save = pygame.Rect(painel_menu.x + 12, painel_menu.bottom - 24, painel_menu.width - 24, 18)
        pygame.draw.rect(surface, (10, 14, 24), badge_save, border_radius=4)
        pygame.draw.rect(surface, (28, 42, 68), badge_save, 1, border_radius=4)
        # Mini LED do memory card
        cor_led = (60, 240, 120) if tem_save else (120, 140, 165)
        pygame.draw.rect(surface, cor_led, (badge_save.x + 6, badge_save.centery - 2, 4, 4), border_radius=1)

        if tem_save and dados_save:
            fase_salva = dados_save.get("fase_atual", 1)
            frags = dados_save.get("player", {}).get("fragmentos", 0)
            txt_prog = idiomas.t("menu_dimensao_progresso", fase=fase_salva, frags=frags)
            self._texto(surface, txt_prog, self.fonte_pequena, (180, 255, 195), midleft=(badge_save.x + 16, badge_save.centery))
        else:
            self._texto(surface, idiomas.t("menu_sem_permadeath"),
                        self.fonte_pequena, (135, 160, 190), midleft=(badge_save.x + 16, badge_save.centery))

        # ------------------------------------------------------------------
        # 6. Barra de Descrição Contextual (CCGS Live UI) + Rodapé de Controles
        # ------------------------------------------------------------------
        barra_dica = pygame.Rect(44, 302, 552, 20)
        pygame.draw.rect(surface, (10, 15, 26), barra_dica, border_radius=4)
        pygame.draw.rect(surface, (32, 48, 76), barra_dica, 1, border_radius=4)
        chave_dica = f"menu_dica_{opcao_selecionada % 9}"
        self._texto(surface, idiomas.t(chave_dica), self.fonte_pequena, self.cor_ciano, center=barra_dica.center)

        self._texto(surface, idiomas.t("menu_rodape"),
                    self.fonte_pequena, (130, 150, 180), center=(LARGURA // 2, 338))

    def desenhar_selecao_fases(
        self,
        surface: pygame.Surface,
        maior_fase_desbloqueada: int,
        fase_selecionada: int,
        tick: int = 0,
        ranks_salvos: dict | None = None,
    ) -> None:
        """Tela de seleção de fases com grade arcade à esquerda e dossiê 16:9 da dimensão à direita."""
        surface.fill((12, 15, 24))
        pygame.draw.rect(surface, (0, 230, 255), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        self._texto(surface, "SELEÇÃO DE DIMENSÕES", self.fonte_grande, CIANO, center=(LARGURA // 2, 22))
        self._texto(surface, "Escolha uma dimensão desbloqueada", self.fonte_hud, CINZA, center=(LARGURA // 2, 39))

        nomes_fases = {
            1: "The Last of Us",
            2: "God of War",
            3: "Minecraft",
            4: "Five Nights at Freddy´s",
            5: "Sonic",
            6: "Vingadores",
            7: "Slasher",
            8: "Clube da Luta",
            9: "Toy Story",
            10: "Jurassic Park",
            11: "Street Fighter (Boss)",
        }
        resumos_recompensas = {
            1: "+20 HP Máx • +10% Resistência",
            2: "Lâmina do Caos • +10 Ataque",
            3: "Picareta Diamante • +15% Resistência",
            4: "Mascote do Freddy (Orbe Sonoro)",
            5: "Mascote do Tails • +0.5 Velocidade",
            6: "Teia Homem-Aranha • +10 Ataque",
            7: "Faca do Slasher • +0.3 Velocidade",
            8: "Fúria Clandestina • +15 Ataque",
            9: "Mascote do Woody • +30 HP Máx",
            10: "Mascote Mini Dino • +15% Resist.",
            11: "Confronto Final • Libertar Terra-616",
        }

        # Grade compacta em 2 colunas à esquerda (Fases 1..6 e 7..11)
        col1_x = 24
        col2_x = 186
        y_ini = 62
        h_item = 41
        w_caixa = 152

        for f in range(1, 12):
            col = col1_x if f <= 6 else col2_x
            row = (f - 1) if f <= 6 else (f - 7)
            y_item = y_ini + row * h_item

            desbloqueada = f <= maior_fase_desbloqueada
            selecionada = (f == fase_selecionada)

            caixa = pygame.Rect(col, y_item, w_caixa, 35)
            if selecionada:
                pygame.draw.rect(surface, (30, 70, 110), caixa, border_radius=3)
                pygame.draw.rect(surface, AMARELO, caixa, 1, border_radius=3)
            else:
                pygame.draw.rect(surface, (18, 22, 34), caixa, border_radius=3)
                pygame.draw.rect(surface, (40, 50, 70), caixa, 1, border_radius=3)

            if desbloqueada:
                cor_txt = BRANCO if selecionada else (200, 205, 215)
                nome_curto = nomes_fases.get(f, "")
                if len(nome_curto) > 15:
                    nome_curto = nome_curto[:14] + "…"
                texto = f"{f:02d}. {nome_curto}"
            else:
                cor_txt = (80, 85, 95)
                texto = f"{f:02d}. [Bloqueada]"

            self._texto(surface, texto, self.fonte_pequena, cor_txt, midleft=(caixa.x + 8, caixa.centery))

        # Painel Direito: Dossiê Cyber-Glass da Dimensão Selecionada
        painel = pygame.Rect(352, 62, 264, 246)
        pygame.draw.rect(surface, (14, 19, 32), painel, border_radius=4)
        pygame.draw.rect(surface, CIANO, painel, 1, border_radius=4)

        sel_clamped = max(1, min(11, int(fase_selecionada)))
        desbloq_sel = sel_clamped <= maior_fase_desbloqueada
        nome_sel = nomes_fases.get(sel_clamped, f"Fase {sel_clamped}")

        self._texto(
            surface,
            f"DIMENSÃO {sel_clamped:02d}",
            self.fonte_hud_bold,
            AMARELO if desbloq_sel else (130, 140, 160),
            center=(painel.centerx, painel.y + 14),
        )
        self._texto(
            surface,
            nome_sel.upper() if desbloq_sel else "[ DIMENSÃO BLOQUEADA ]",
            self.fonte_hud_bold,
            BRANCO if desbloq_sel else (110, 118, 134),
            center=(painel.centerx, painel.y + 30),
        )

        # Monitor CRT 16:9 com preview real da arena
        mon_rect = pygame.Rect(painel.centerx - 82, painel.y + 42, 164, 92)
        pygame.draw.rect(surface, (8, 12, 20), mon_rect.inflate(4, 4), border_radius=3)
        pygame.draw.rect(surface, CIANO if desbloq_sel else (60, 70, 90), mon_rect.inflate(4, 4), 1, border_radius=3)

        preview_surf = self._obter_preview_fase(sel_clamped, largura=164, altura=92)
        if preview_surf is not None and desbloq_sel:
            surface.blit(preview_surf, mon_rect.topleft)
            pygame.draw.line(surface, (140, 235, 255), (mon_rect.left + 2, mon_rect.top + 1), (mon_rect.right - 3, mon_rect.top + 1), 1)
        else:
            pygame.draw.rect(surface, (18, 22, 34), mon_rect)
            self._texto(
                surface,
                "ACESSO BLOQUEADO" if not desbloq_sel else "ARENA MULTIVERSAL",
                self.fonte_pequena,
                (120, 135, 160),
                center=mon_rect.center,
            )

        # Melhor Rank e Tempo salvos (aceita chaves str do save JSON ou int em memória)
        reg_rank = (ranks_salvos.get(str(sel_clamped)) or ranks_salvos.get(sel_clamped)) if isinstance(ranks_salvos, dict) else None
        if isinstance(reg_rank, dict) and desbloq_sel:
            letra_r = str(reg_rank.get("rank", "C")).upper()
            pts_r = int(reg_rank.get("pontos", 0))
            tempo_r = str(reg_rank.get("tempo_formatado", reg_rank.get("tempo", "--:--")))
            cor_r = AMARELO if letra_r == "S" else (CIANO if letra_r == "A" else (VERDE if letra_r == "B" else BRANCO))
            txt_rank = f"MELHOR RANK: {letra_r}  •  {pts_r} PTS  ({tempo_r})"
        elif desbloq_sel:
            cor_r = (160, 178, 204)
            txt_rank = "MELHOR RANK: PENDENTE"
        else:
            cor_r = (110, 118, 134)
            txt_rank = "CONCLUA A FASE ANTERIOR"

        box_rank = pygame.Rect(painel.x + 12, painel.y + 146, painel.width - 24, 28)
        pygame.draw.rect(surface, (20, 28, 46), box_rank, border_radius=3)
        pygame.draw.rect(surface, cor_r if desbloq_sel else (55, 65, 85), box_rank, 1, border_radius=3)
        self._texto(surface, txt_rank, self.fonte_pequena, cor_r, center=box_rank.center, sombra=False)

        # Card de Espólio / Recompensa da Dimensão
        self._texto(surface, "RECOMPENSA DA DIMENSÃO", self.fonte_pequena, (140, 175, 215), center=(painel.centerx, painel.y + 190), sombra=False)
        box_rec = pygame.Rect(painel.x + 12, painel.y + 200, painel.width - 24, 34)
        pygame.draw.rect(surface, (18, 24, 38), box_rec, border_radius=3)
        pygame.draw.rect(surface, (55, 85, 130), box_rec, 1, border_radius=3)
        txt_rec = resumos_recompensas.get(sel_clamped, "Fragmento Dimensional") if desbloq_sel else "Informação Confidencial"
        self._texto(surface, txt_rec, self.fonte_pequena, AMARELO if desbloq_sel else (110, 118, 134), center=box_rec.center, sombra=False)

        self._texto(surface, "Setas/WASD: Selecionar   ENTER: Iniciar   ESC: Voltar ao Menu",
                    self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_configuracoes(
        self,
        surface: pygame.Surface,
        screenshake_ativo: bool,
        vibracao_ativa: bool = True,
        speedrun_ativo: bool = False,
        opcao_config: int = 0,
        aba_config: int = 0,
        volume_geral: float = 1.0,
        volume_bgm: float = 1.0,
        volume_sfx: float = 1.0,
        idioma: str = "pt",
        modo_daltonico: str = "padrao",
        assist_mode: str = "desligado",
        filtro_crt: str = "desligado",
        clima_ativo: bool = True,
        tick: int = 0,
        tema_menu: str | None = None,
        estilo_hud: str | None = None,
        notificacoes_combate: str | None = None,
        tela_cheia: bool = True,
        mapeamento_controles: dict[str, str] | None = None,
        acao_aguardando_tecla: str | None = None,
    ) -> None:
        """Tela de configurações com suporte a 4 abas (Jogo, Áudio, Acessibilidade e Controles)."""
        surface.fill((12, 14, 22))
        pygame.draw.rect(surface, (45, 65, 100), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        # Cabeçalho Superior
        titulo_cfg = self._t_seguro("cfg_titulo", "CONFIGURAÇÕES", "SETTINGS", idioma=idioma)
        self._texto(surface, titulo_cfg, self.fonte_grande, AMARELO, center=(LARGURA // 2, 24))

        # 4 Abas
        abas = (
            [
                self._t_seguro("cfg_aba_jogo", "JOGO", "GAMEPLAY", idioma=idioma),
                self._t_seguro("cfg_aba_audio", "ÁUDIO", "AUDIO", idioma=idioma),
                self._t_seguro("cfg_aba_acess", "ACESSIBILIDADE", "ACCESSIBILITY", idioma=idioma),
                self._t_seguro("cfg_aba_controles", "CONTROLES", "CONTROLS", idioma=idioma),
            ]
        )
        pos_x_abas = [28, 156, 284, 478]
        larguras_abas = [120, 120, 186, 134]
        y_aba = 50

        for i, nome_aba in enumerate(abas):
            sel_aba = (i == aba_config)
            r_aba = pygame.Rect(pos_x_abas[i], y_aba, larguras_abas[i], 22)
            if sel_aba:
                pygame.draw.rect(surface, (25, 65, 110), r_aba)
                pygame.draw.rect(surface, AMARELO, r_aba, 1)
                cor_txt_aba = BRANCO
            else:
                pygame.draw.rect(surface, (15, 20, 32), r_aba)
                pygame.draw.rect(surface, (40, 50, 70), r_aba, 1)
                cor_txt_aba = (130, 140, 160)
            self._texto(surface, nome_aba, self.fonte_hud_bold, cor_txt_aba, center=r_aba.center)

        txt_ligado = self._t_seguro("cfg_ligado", "LIGADO", "ON", idioma=idioma)
        txt_desligado = self._t_seguro("cfg_desligado", "DESLIGADO", "OFF", idioma=idioma)
        txt_voltar = self._t_seguro("cfg_voltar", "VOLTAR", "BACK", idioma=idioma)

        # Montagem dos itens conforme a aba ativa
        if aba_config == 0:
            # Aba JOGO
            if filtro_crt == "desligado":
                txt_crt = self._t_seguro("cfg_crt_desligado", "DESLIGADO", "OFF", idioma=idioma)
            elif filtro_crt == "suave":
                txt_crt = self._t_seguro("cfg_crt_suave", "SUAVE", "SMOOTH", idioma=idioma)
            else:
                txt_crt = self._t_seguro("cfg_crt_arcade", "ARCADE TUBÃO", "ARCADE TUBE", idioma=idioma)
            txt_clima = txt_ligado if clima_ativo else txt_desligado
            tema_atual = tema_menu if tema_menu is not None else getattr(self, "tema_menu", "hollow_knight")
            txt_tema = "HOLLOW KNIGHT" if tema_atual == "hollow_knight" else "CYBER-GLASS"
            hud_atual = estilo_hud if estilo_hud is not None else getattr(self, "estilo_hud", "minimalista")
            txt_hud = ("MINIMALIST" if hud_atual == "minimalista" else "CLASSIC") if idioma == "en" else \
                      ("MINIMALISTA" if hud_atual == "minimalista" else "CLÁSSICO")
            notif_atual = notificacoes_combate if notificacoes_combate is not None else getattr(self, "notificacoes_combate", "cinematica")
            txt_notif = ("CINEMATIC" if notif_atual == "cinematica" else "COMBAT FOCUS") if idioma == "en" else \
                        ("CINEMÁTICA" if notif_atual == "cinematica" else "FOCO EM COMBATE")
            itens = [
                (self._t_seguro("cfg_screenshake", "TREMOR DE TELA", "SCREENSHAKE", idioma=idioma),
                 txt_ligado if screenshake_ativo else txt_desligado),
                (self._t_seguro("cfg_vibracao", "VIBRAÇÃO GAMEPAD", "GAMEPAD RUMBLE", idioma=idioma),
                 txt_ligado if vibracao_ativa else txt_desligado),
                (self._t_seguro("cfg_speedrun", "CRONÔMETRO SPEEDRUN", "SPEEDRUN TIMER", idioma=idioma),
                 txt_ligado if speedrun_ativo else txt_desligado),
                (self._t_seguro("cfg_crt", "FILTRO RETRÔ CRT", "RETRO CRT FILTER", idioma=idioma), txt_crt),
                (self._t_seguro("cfg_clima", "CLIMA DINÂMICO", "DYNAMIC WEATHER", idioma=idioma), txt_clima),
                ("MENU THEME" if idioma == "en" else "TEMA DO MENU", txt_tema),
                ("HUD STYLE" if idioma == "en" else "ESTILO DO HUD", txt_hud),
                ("COMBAT ALERTS" if idioma == "en" else "NOTIFICAÇÕES DE COMBATE", txt_notif),
                (self._t_seguro("cfg_tela_cheia", "TELA CHEIA", "FULLSCREEN", idioma=idioma),
                 f"{txt_ligado} (F11)" if tela_cheia else f"{txt_desligado} (F11)"),
                (txt_voltar, ""),
            ]
        elif aba_config == 1:
            # Aba ÁUDIO
            itens = [
                (self._t_seguro("cfg_vol_geral", "VOLUME GERAL", "MASTER VOLUME", idioma=idioma), f"{round(volume_geral * 100)}%"),
                (self._t_seguro("cfg_vol_bgm", "VOLUME MÚSICA", "MUSIC VOLUME", idioma=idioma), f"{round(volume_bgm * 100)}%"),
                (self._t_seguro("cfg_vol_sfx", "VOLUME EFEITOS", "SFX VOLUME", idioma=idioma), f"{round(volume_sfx * 100)}%"),
                (txt_voltar, ""),
            ]
        elif aba_config == 2:
            # Aba ACESSIBILIDADE
            txt_idioma = "PORTUGUÊS" if idioma == "pt" else "ENGLISH"
            if assist_mode == "desligado":
                txt_assist = self._t_seguro("cfg_assist_desligado", "DESLIGADO", "OFF", idioma=idioma)
            elif assist_mode == "leve":
                txt_assist = self._t_seguro("cfg_assist_leve", "-25% DANO", "-25% DAMAGE", idioma=idioma)
            else:
                txt_assist = self._t_seguro("cfg_assist_max", "-50% DANO", "-50% DAMAGE", idioma=idioma)
            itens = [
                (self._t_seguro("cfg_idioma", "IDIOMA / LANGUAGE", "LANGUAGE / IDIOMA", idioma=idioma), txt_idioma),
                (self._t_seguro("cfg_daltonico", "PALETA DALTONISMO", "COLORBLIND MODE", idioma=idioma), modo_daltonico.upper()),
                (self._t_seguro("cfg_assist", "ASSIST MODE", "ASSIST MODE", idioma=idioma), txt_assist),
                (txt_voltar, ""),
            ]
        else:
            # Aba CONTROLES (aba_config == 3)
            mapa_ctrl = mapeamento_controles if isinstance(mapeamento_controles, dict) else {}
            acoes_controles = [
                ("atacar", "ATACAR", "ATTACK"),
                ("dash", "ESQUIVA (DASH)", "DASH"),
                ("supremo", "GOLPE SUPREMO", "ULTIMATE"),
                ("arma", "TROCAR ARMA", "SWITCH WEAPON"),
                ("fake_id", "FAKE ID (ESPECIAL)", "FAKE ID (SPECIAL)"),
                ("teia", "TEIA DO ARANHA", "SPIDER WEB"),
            ]
            itens = []
            for acao_id, rot_pt, rot_en in acoes_controles:
                label = rot_en if idioma == "en" else rot_pt
                if acao_aguardando_tecla == acao_id:
                    val_tecla = "[PRESS KEY...]" if idioma == "en" else "[PRESSIONE TECLA...]"
                else:
                    raw = mapa_ctrl.get(acao_id)
                    val_str = str(raw).strip() if raw else self.rotulo_acao(acao_id)
                    val_tecla = f"[{val_str.upper()}]"
                itens.append((label, val_tecla))
            itens.append(("RESET DEFAULTS" if idioma == "en" else "RESTAURAR PADRÃO", ""))
            itens.append((txt_voltar, ""))

        y_base = 74 if aba_config == 0 else 84
        espaco_itens = 22 if aba_config == 0 else 28

        for idx, (titulo, val) in enumerate(itens):
            y = y_base + idx * espaco_itens
            sel = (idx == opcao_config)
            cor = BRANCO if sel else (180, 190, 210)
            if sel:
                self._texto(surface, "►", self.fonte_hud_bold, CIANO, midright=(54, y))
            self._texto(surface, titulo, self.fonte_hud_bold, cor, midleft=(64, y))
            if val:
                if "PRESS" in val or "PRESSIONE" in val:
                    cor_val = AMARELO if (tick // 10) % 2 == 0 else BRANCO
                elif val in (txt_ligado, "LIGADO", "ON", "100%", "75%"):
                    cor_val = VERDE
                elif val in (txt_desligado, "DESLIGADO", "OFF", "0%"):
                    cor_val = (220, 100, 100)
                else:
                    cor_val = CIANO
                self._texto(surface, val, self.fonte_hud_bold, cor_val, midright=(576, y))

        # Rodapé
        if aba_config == 3:
            rodape_str = (
                "Q/E: Tabs   W/S: Move   ENTER: Rebind   ESC: Back"
                if idioma == "en"
                else "Q/E: Abas   W/S: Mover   ENTER: Remapear   ESC: Voltar"
            )
        else:
            rodape_str = self._t_seguro(
                "cfg_rodape",
                "Q/E: Abas   W/S: Mover   ESPAÇO: Alternar   ESC: Voltar",
                "Q/E: Tabs   W/S: Move   SPACE: Toggle   ESC: Back",
                idioma=idioma,
            )
        self._texto(surface, rodape_str, self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_codice(
        self,
        surface: pygame.Surface,
        aba_atual: int,
        indice_selecionado: int,
        maior_fase_desbloqueada: int,
        tick: int = 0,
        modo_anim: int = 0,
    ) -> None:
        """Renderiza a enciclopédia interativa do Códice Multiversal com abas, ciclo walk 4Q e notas do McLovin."""
        import codice

        surface.fill((10, 13, 22))
        pygame.draw.rect(surface, (30, 48, 80), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        # Cabeçalho Superior
        self._texto(surface, "CÓDICE MULTIVERSAL", self.fonte_grande, CIANO, center=(LARGURA // 2, 22))

        # Abas de navegação
        nomes_abas = ["INIMIGOS", "DIMENSÕES", "ARSENAL & MASCOTES"]
        larguras_abas = [150, 150, 212]
        pos_x_abas = [44, 214, 384]
        y_aba = 44

        for i, nome_aba in enumerate(nomes_abas):
            sel_aba = (i == aba_atual)
            r_aba = pygame.Rect(pos_x_abas[i], y_aba, larguras_abas[i], 22)
            if sel_aba:
                pygame.draw.rect(surface, (25, 65, 110), r_aba)
                pygame.draw.rect(surface, AMARELO, r_aba, 1)
                cor_txt_aba = BRANCO
            else:
                pygame.draw.rect(surface, (15, 20, 32), r_aba)
                pygame.draw.rect(surface, (40, 50, 70), r_aba, 1)
                cor_txt_aba = (130, 140, 160)
            self._texto(surface, nome_aba, self.fonte_hud_bold, cor_txt_aba, center=r_aba.center)

        # Painel Esquerdo (Lista de Itens, x=44, y=72, w=220, h=246)
        p_esq = pygame.Rect(44, 72, 220, 246)
        pygame.draw.rect(surface, (14, 18, 28), p_esq)
        pygame.draw.rect(surface, (32, 45, 72), p_esq, 1)

        # Painel Direito (Ficha de Detalhes, x=280, y=72, w=316, h=246)
        p_dir = pygame.Rect(280, 72, 316, 246)
        pygame.draw.rect(surface, (14, 18, 28), p_dir)
        pygame.draw.rect(surface, (32, 45, 72), p_dir, 1)

        # Coleta a lista correspondente à aba
        if aba_atual == 0:
            lista_itens = codice.BESTIARIO
        elif aba_atual == 1:
            lista_itens = codice.DIMENSOES
        else:
            lista_itens = codice.ARSENAL_E_MASCOTES

        total_itens = len(lista_itens)
        indice_selecionado = max(0, min(total_itens - 1, indice_selecionado))

        # Renderização da lista no painel esquerdo (com scroll de 12 itens otimizado para 640x360)
        itens_visiveis = 12
        offset_scroll = max(0, min(indice_selecionado - (itens_visiveis // 2), max(0, total_itens - itens_visiveis)))
        h_linha = 19

        for i_vis in range(itens_visiveis):
            idx_real = offset_scroll + i_vis
            if idx_real >= total_itens:
                break

            item = lista_itens[idx_real]
            y_item = p_esq.y + 6 + i_vis * h_linha
            sel_item = (idx_real == indice_selecionado)

            # Checa se o item está desbloqueado com base no progresso
            if aba_atual == 0:
                desbloqueado = item.fase_minima <= maior_fase_desbloqueada
                nome_exibir = item.nome if desbloqueado else f"{idx_real + 1:02d}. [Bloqueado]"
            elif aba_atual == 1:
                desbloqueado = item.numero <= maior_fase_desbloqueada
                nome_exibir = f"{item.numero:02d}. {item.nome}" if desbloqueado else f"{item.numero:02d}. [Bloqueado]"
            else:
                desbloqueado = item.fase_origem <= maior_fase_desbloqueada
                nome_exibir = item.nome if desbloqueado else f"{idx_real + 1:02d}. [Bloqueado]"

            r_item = pygame.Rect(p_esq.x + 2, y_item, p_esq.width - 4, h_linha - 2)
            if sel_item:
                pygame.draw.rect(surface, (28, 70, 115), r_item)
                pygame.draw.rect(surface, CIANO, r_item, 1)
                cor_txt = BRANCO
            else:
                cor_txt = (200, 210, 225) if desbloqueado else (80, 90, 105)

            self._texto(surface, nome_exibir, self.fonte_hud, cor_txt, midleft=(r_item.x + 3, r_item.centery))

        # Renderização da Ficha de Detalhes no painel direito
        item_atual = lista_itens[indice_selecionado]
        if aba_atual == 0:
            item_desbloqueado = item_atual.fase_minima <= maior_fase_desbloqueada
            fase_requisito = item_atual.fase_minima
        elif aba_atual == 1:
            item_desbloqueado = item_atual.numero <= maior_fase_desbloqueada
            fase_requisito = item_atual.numero
        else:
            item_desbloqueado = item_atual.fase_origem <= maior_fase_desbloqueada
            fase_requisito = item_atual.fase_origem

        if not item_desbloqueado:
            # Estado bloqueado
            self._texto(surface, "[REGISTRO CODIFICADO]", self.fonte_hud_bold, (220, 70, 70),
                        center=(p_dir.centerx, p_dir.y + 35))
            txt_bloq = f"Alcance a Dimensão {fase_requisito:02d} na campanha principal para descriptografar os dados desta entrada multiversal."
            r_desc_b = pygame.Rect(p_dir.x + 10, p_dir.y + 55, p_dir.width - 20, 60)
            self._texto_multilinha(surface, txt_bloq, self.fonte_hud, (140, 150, 165), r_desc_b, espacamento=2)
        else:
            # Estado revelado detalhado com vitrine holográfica animada
            if aba_atual == 0:
                # Pedestal Holográfico Ampliado da Criatura (Ciclo 4 Quadros Nano Banana)
                pedestal = pygame.Rect(p_dir.right - 74, p_dir.y + 6, 68, 66)
                pygame.draw.rect(surface, (10, 16, 28), pedestal, border_radius=4)
                cor_borda_ped = (255, 165, 0) if modo_anim == 1 else ((255, 110, 110) if modo_anim == 3 else self.cor_ciano)
                pygame.draw.rect(surface, cor_borda_ped, pedestal, 1, border_radius=4)

                # Base luminosa tipo esteira holográfica
                pygame.draw.ellipse(surface, (0, 160, 225), (pedestal.centerx - 24, pedestal.bottom - 14, 48, 8))
                pygame.draw.ellipse(surface, (200, 245, 255), (pedestal.centerx - 12, pedestal.bottom - 12, 24, 4))
                if modo_anim == 0:
                    # Marcas de esteira em movimento sob os pés
                    for m_idx in range(4):
                        mx_t = pedestal.centerx - 18 + ((m_idx * 10 - (tick // 2)) % 36)
                        pygame.draw.line(surface, (120, 235, 255), (mx_t, pedestal.bottom - 10), (mx_t + 3, pedestal.bottom - 10), 1)

                # Scanlines holográficas animadas
                scan_y = pedestal.y + 2 + int((tick * 1.2) % (pedestal.height - 14))
                pygame.draw.line(surface, (0, 220, 255), (pedestal.x + 2, scan_y), (pedestal.right - 2, scan_y))

                # Ciclo de animação (Caminhada, Ataque 4Q, Idle Pose, Hit Flash)
                caminho_sprite = MAPA_SPRITES_BESTIARIO.get(item_atual.fase_minima)
                frames_walk = self._obter_frames_walk_bestiario(caminho_sprite, altura=38) if caminho_sprite else []
                frames_atk = self._obter_frames_attack_bestiario(caminho_sprite, altura=38) if caminho_sprite else []
                txt_badge_anim = "WALK 1/4"
                if modo_anim == 0 and frames_walk:
                    idx_f = (tick // 8) % len(frames_walk)
                    sp = frames_walk[idx_f]
                    dy = -1 if idx_f in (1, 3) else 0
                    surface.blit(sp, (pedestal.centerx - sp.get_width() // 2, pedestal.centery - sp.get_height() // 2 + dy - 5))
                    txt_badge_anim = f"WALK Q{idx_f + 1}/4"
                elif modo_anim == 1:
                    alvo_atk = frames_atk if frames_atk else frames_walk
                    if alvo_atk:
                        idx_f = (tick // 8) % len(alvo_atk)
                        sp = alvo_atk[idx_f]
                        dy = -1 if idx_f == 1 else 0
                        surface.blit(sp, (pedestal.centerx - sp.get_width() // 2, pedestal.centery - sp.get_height() // 2 + dy - 5))
                        txt_badge_anim = f"ATK Q{idx_f + 1}/4"
                elif modo_anim == 2:
                    if frames_walk:
                        sp = frames_walk[1 if len(frames_walk) > 1 else 0]
                        dy = int(math.sin(tick * 0.12) * 2)
                        surface.blit(sp, (pedestal.centerx - sp.get_width() // 2, pedestal.centery - sp.get_height() // 2 + dy - 5))
                        txt_badge_anim = "IDLE POSE"
                else:
                    if frames_walk:
                        idx_f = (tick // 6) % len(frames_walk)
                        sp_base = frames_walk[idx_f]
                        sp = sp_base.copy()
                        if (tick // 4) % 2 == 0:
                            sp.fill((190, 190, 190, 0), special_flags=pygame.BLEND_RGB_ADD)
                        shake_x = 1 if (tick // 2) % 2 == 0 else -1
                        surface.blit(sp, (pedestal.centerx - sp.get_width() // 2 + shake_x, pedestal.centery - sp.get_height() // 2 - 5))
                        # Faíscas de impacto
                        pygame.draw.circle(surface, AMARELO, (pedestal.centerx + shake_x * 10, pedestal.centery - 8), 2)
                        txt_badge_anim = "HIT FLASH!"

                # Mini badge do modo de animação na base do pedestal
                r_badge_anim = pygame.Rect(pedestal.x + 2, pedestal.bottom - 11, pedestal.width - 4, 9)
                pygame.draw.rect(surface, (16, 26, 44), r_badge_anim)
                self._texto(surface, txt_badge_anim, self.fonte_pequena, AMARELO if modo_anim != 2 else (255, 130, 130), center=r_badge_anim.center, sombra=False)

                # Cabeçalho e Barras Visuais de Atributos (CCGS Stat Bars)
                self._texto(surface, item_atual.nome, self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))
                self._texto(surface, f"Orig: {item_atual.universo}", self.fonte_pequena, self.cor_ciano, topleft=(p_dir.x + 6, p_dir.y + 19))

                vel_val = getattr(item_atual, "velocidade_aprox", 0.85)
                barras_stats = [
                    ("HP", min(1.0, item_atual.vida_aprox / 120.0), f"{item_atual.vida_aprox}", self.cor_verde),
                    ("ATK", min(1.0, item_atual.dano_aprox / 24.0), f"{item_atual.dano_aprox}", self.cor_vermelho),
                    ("VEL", min(1.0, vel_val / 1.35), f"{vel_val:.2f}", self.cor_ciano),
                ]
                for idx_b, (rotulo_b, razao_b, val_str, cor_b) in enumerate(barras_stats):
                    yb = p_dir.y + 32 + idx_b * 13
                    self._texto(surface, rotulo_b, self.fonte_pequena, (190, 205, 225), topleft=(p_dir.x + 6, yb))
                    r_fundo_b = pygame.Rect(p_dir.x + 34, yb + 1, 136, 7)
                    pygame.draw.rect(surface, (22, 30, 46), r_fundo_b, border_radius=2)
                    larg_preench = max(4, int(r_fundo_b.width * max(0.05, razao_b)))
                    pygame.draw.rect(surface, cor_b, (r_fundo_b.x, r_fundo_b.y, larg_preench, r_fundo_b.height), border_radius=2)
                    pygame.draw.rect(surface, (48, 64, 92), r_fundo_b, 1, border_radius=2)
                    self._texto(surface, val_str, self.fonte_pequena, BRANCO, topleft=(r_fundo_b.right + 5, yb))

                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 74), (p_dir.right - 6, p_dir.y + 74))
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 78, p_dir.width - 12, 104)
                self._texto_multilinha(surface, item_atual.descricao, self.fonte_hud, (215, 225, 240), r_desc, espacamento=2)

                # Cartão de Comentário do McLovin (Lore & Humor Superbad)
                comentario_mc = getattr(item_atual, "comentario_mclovin", "")
                if comentario_mc:
                    r_nota = pygame.Rect(p_dir.x + 6, p_dir.bottom - 58, p_dir.width - 12, 52)
                    pygame.draw.rect(surface, (18, 24, 40), r_nota, border_radius=4)
                    pygame.draw.rect(surface, (241, 196, 15), r_nota, 1, border_radius=4)
                    x_texto_nota = r_nota.x + 6
                    if getattr(self, "retrato_mclovin", None) is not None:
                        mini_ret = getattr(self, "_mini_retrato_codice", None)
                        if mini_ret is None:
                            mini_ret = pygame.transform.scale(self.retrato_mclovin, (32, 32))
                            self._mini_retrato_codice = mini_ret
                        surface.blit(mini_ret, (r_nota.x + 5, r_nota.y + 10))
                        pygame.draw.rect(surface, AMARELO, (r_nota.x + 5, r_nota.y + 10, 32, 32), 1)
                        x_texto_nota = r_nota.x + 42
                    self._texto(surface, idiomas.t("codice_nota_mclovin"), self.fonte_pequena, AMARELO, topleft=(x_texto_nota, r_nota.y + 3))
                    r_txt_mc = pygame.Rect(x_texto_nota, r_nota.y + 14, r_nota.right - x_texto_nota - 4, 35)
                    self._texto_multilinha(surface, comentario_mc, self.fonte_pequena, (235, 240, 250), r_txt_mc, espacamento=1)

            elif aba_atual == 1:
                # Monitor Holográfico de Pré-visualização da Dimensão (16:9 em alta fidelidade)
                r_preview = pygame.Rect(p_dir.right - 92, p_dir.y + 6, 86, 48)
                pygame.draw.rect(surface, (12, 16, 26), r_preview.inflate(4, 4), border_radius=2)
                pygame.draw.rect(surface, (0, 200, 255), r_preview.inflate(4, 4), 1, border_radius=2)

                preview_surf = self._obter_preview_fase(item_atual.numero, r_preview.width, r_preview.height)
                if preview_surf:
                    surface.blit(preview_surf, r_preview.topleft)
                    # Scanline sutil CRT
                    scan_y = r_preview.y + int((tick * 0.9) % r_preview.height)
                    pygame.draw.line(surface, (180, 240, 255), (r_preview.left, scan_y), (r_preview.right - 1, scan_y), 1)
                    # Badge com LED indicador no canto
                    r_badge = pygame.Rect(r_preview.left + 2, r_preview.bottom - 9, 38, 7)
                    pygame.draw.rect(surface, (10, 15, 24), r_badge)
                    dot_cor = (80, 255, 80) if (tick // 15) % 2 == 0 else (30, 100, 30)
                    pygame.draw.circle(surface, dot_cor, (r_badge.left + 4, r_badge.centery), 2)
                    self._texto(surface, f"DIM-{item_atual.numero:02d}", self.fonte_pequena, (200, 230, 255), midleft=(r_badge.left + 8, r_badge.centery), sombra=False)
                else:
                    # Fallback com vórtice dimensional caso a imagem não exista
                    pygame.draw.rect(surface, (10, 16, 28), r_preview)
                    cx, cy = r_preview.centerx, r_preview.centery
                    for r_vortice, c_vortice in ((10, (0, 220, 255)), (7, AMARELO), (4, BRANCO)):
                        ang = math.radians(tick * 4 + r_vortice * 30)
                        px = cx + math.cos(ang) * (r_vortice * 0.4)
                        py = cy + math.sin(ang) * (r_vortice * 0.4)
                        pygame.draw.circle(surface, c_vortice, (int(px), int(py)), r_vortice, 1)

                self._texto(surface, f"{item_atual.numero:02d}. {item_atual.nome}", self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))
                self._texto(surface, f"Origem: {item_atual.universo}", self.fonte_hud, CIANO, topleft=(p_dir.x + 6, p_dir.y + 18))
                self._texto(surface, f"Perigo: {item_atual.perigo_principal}", self.fonte_hud, (255, 140, 60), topleft=(p_dir.x + 6, p_dir.y + 30))
                self._texto(surface, f"Frag: {item_atual.fragmento}", self.fonte_hud_bold, VERDE, topleft=(p_dir.x + 6, p_dir.y + 42))
                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 57), (p_dir.right - 6, p_dir.y + 57))
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 61, p_dir.width - 12, 44)
                self._texto_multilinha(surface, item_atual.lore, self.fonte_hud, (215, 225, 240), r_desc, espacamento=2)

                # Cartão de Mecânica Tática / Gimmick da Dimensão
                nome_g, desc_g = MAPA_GIMMICKS_FASES.get(item_atual.numero, ("Elemento Interativo", "Mecânica tática da arena"))
                r_gimmick = pygame.Rect(p_dir.x + 6, p_dir.y + 112, p_dir.width - 12, 44)
                pygame.draw.rect(surface, (16, 22, 36), r_gimmick, border_radius=3)
                pygame.draw.rect(surface, (0, 180, 220), r_gimmick, 1, border_radius=3)
                self._texto(surface, f"MECÂNICA TÁTICA: {nome_g}", self.fonte_pequena, CIANO, topleft=(r_gimmick.x + 6, r_gimmick.y + 4))
                r_desc_g = pygame.Rect(r_gimmick.x + 6, r_gimmick.y + 17, r_gimmick.width - 12, 24)
                self._texto_multilinha(surface, desc_g, self.fonte_pequena, (200, 215, 235), r_desc_g, espacamento=1)

                # Cartão de Comentário do McLovin (Lore & Humor Superbad)
                comentario_mc = FALAS_MCLOVIN_FASES.get(item_atual.numero, "")
                if comentario_mc:
                    r_nota = pygame.Rect(p_dir.x + 6, p_dir.bottom - 58, p_dir.width - 12, 52)
                    pygame.draw.rect(surface, (18, 24, 40), r_nota, border_radius=4)
                    pygame.draw.rect(surface, (241, 196, 15), r_nota, 1, border_radius=4)
                    x_texto_nota = r_nota.x + 6
                    if getattr(self, "retrato_mclovin", None) is not None:
                        mini_ret = getattr(self, "_mini_retrato_codice", None)
                        if mini_ret is None:
                            mini_ret = pygame.transform.scale(self.retrato_mclovin, (32, 32))
                            self._mini_retrato_codice = mini_ret
                        surface.blit(mini_ret, (r_nota.x + 5, r_nota.y + 10))
                        pygame.draw.rect(surface, AMARELO, (r_nota.x + 5, r_nota.y + 10, 32, 32), 1)
                        x_texto_nota = r_nota.x + 42
                    self._texto(surface, idiomas.t("codice_nota_mclovin"), self.fonte_pequena, AMARELO, topleft=(x_texto_nota, r_nota.y + 3))
                    r_txt_mc = pygame.Rect(x_texto_nota, r_nota.y + 14, r_nota.right - x_texto_nota - 4, 35)
                    self._texto_multilinha(surface, comentario_mc, self.fonte_pequena, (235, 240, 250), r_txt_mc, espacamento=1)

            else:
                # Pedestal Holográfico de Mascote ou Artefato (Top-Right: 74x48)
                r_ped = pygame.Rect(p_dir.right - 80, p_dir.y + 6, 74, 48)
                pygame.draw.rect(surface, (12, 18, 30), r_ped, border_radius=3)
                cor_borda = (255, 200, 40) if "Arma" in item_atual.categoria else (0, 210, 255)
                pygame.draw.rect(surface, cor_borda, r_ped, 1, border_radius=3)

                # Base luminosa do pedestal
                pygame.draw.ellipse(surface, (0, 160, 225), (r_ped.centerx - 20, r_ped.bottom - 7, 40, 5))
                pygame.draw.ellipse(surface, (180, 240, 255), (r_ped.centerx - 10, r_ped.bottom - 6, 20, 3))

                # Efeito de levitação suave
                dy = int(math.sin(tick * 0.12) * 2)

                # Renderização com sprite pixel art de alta fidelidade da arma ou mascote
                preview_sp = self._obter_preview_arsenal(item_atual.nome)
                if preview_sp:
                    sp_rect = preview_sp.get_rect(center=(r_ped.centerx, r_ped.centery - 3 + dy))
                    surface.blit(preview_sp, sp_rect)
                    if "Arma" in item_atual.categoria:
                        cor_spark = (255, 220, 60) if (tick // 8) % 2 == 0 else (0, 230, 255)
                        pygame.draw.circle(surface, cor_spark, (sp_rect.right - 2, sp_rect.top + 2), 1)

                # Scanline holográfica sutil no pedestal
                scan_y = r_ped.y + int((tick * 1.0) % (r_ped.height - 8))
                pygame.draw.line(surface, (140, 230, 255), (r_ped.left + 2, scan_y), (r_ped.right - 2, scan_y), 1)

                # Badge no canto superior esquerdo do pedestal
                tag_tipo = "MÍTICO" if "Arma" in item_atual.categoria else "PET"
                r_badge = pygame.Rect(r_ped.left + 2, r_ped.top + 2, 34, 8)
                pygame.draw.rect(surface, (10, 15, 26), r_badge)
                cor_led = (255, 200, 40) if "Arma" in item_atual.categoria else (0, 240, 255)
                pygame.draw.circle(surface, cor_led, (r_badge.left + 3, r_badge.centery), 1)
                self._texto(surface, tag_tipo, self.fonte_pequena, (200, 225, 245), midleft=(r_badge.left + 7, r_badge.centery), sombra=False)

                # Cabeçalho Esquerdo (Nome, Categoria/Origem, Efeito Passivo)
                self._texto(surface, item_atual.nome, self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))

                txt_sub = f"{item_atual.categoria} • {item_atual.origem}"
                r_sub = pygame.Rect(p_dir.x + 6, p_dir.y + 19, p_dir.width - 88, 12)
                self._texto(surface, txt_sub, self.fonte_pequena, CIANO, topleft=(r_sub.x, r_sub.y))

                r_passiva = pygame.Rect(p_dir.x + 6, p_dir.y + 31, p_dir.width - 88, 22)
                self._texto_multilinha(surface, f"Efeito: {item_atual.efeito_passivo}", self.fonte_pequena, VERDE, r_passiva, espacamento=1)

                # Linha divisória
                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 58), (p_dir.right - 6, p_dir.y + 58))

                # Lore / Descrição narrativa
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 63, p_dir.width - 12, 34)
                self._texto_multilinha(surface, item_atual.lore, self.fonte_pequena, (215, 225, 240), r_desc, espacamento=1)

                # Cartão de Propriedades Táticas
                info_t = MAPA_DETALHES_ARSENAL.get(item_atual.nome, ("PROPRIEDADES ESPECIAIS", "Efeito avançado em combate multiversal."))
                r_tatico = pygame.Rect(p_dir.x + 6, p_dir.y + 102, p_dir.width - 12, 44)
                pygame.draw.rect(surface, (16, 22, 36), r_tatico, border_radius=3)
                pygame.draw.rect(surface, (0, 180, 220), r_tatico, 1, border_radius=3)
                self._texto(surface, f"MECÂNICA: {info_t[0]}", self.fonte_pequena, CIANO, topleft=(r_tatico.x + 6, r_tatico.y + 4))
                r_desc_t = pygame.Rect(r_tatico.x + 6, r_tatico.y + 17, r_tatico.width - 12, 24)
                self._texto_multilinha(surface, info_t[1], self.fonte_pequena, (200, 215, 235), r_desc_t, espacamento=1)

                # Cartão de Comentário do McLovin (Rodapé)
                fala_mc = FALAS_MCLOVIN_ARSENAL.get(item_atual.nome, "")
                if fala_mc:
                    r_nota = pygame.Rect(p_dir.x + 6, p_dir.bottom - 62, p_dir.width - 12, 58)
                    pygame.draw.rect(surface, (18, 24, 40), r_nota, border_radius=4)
                    pygame.draw.rect(surface, (241, 196, 15), r_nota, 1, border_radius=4)
                    x_texto_nota = r_nota.x + 6
                    if getattr(self, "retrato_mclovin", None) is not None:
                        mini_ret = getattr(self, "_mini_retrato_codice", None)
                        if mini_ret is None:
                            mini_ret = pygame.transform.scale(self.retrato_mclovin, (32, 32))
                            self._mini_retrato_codice = mini_ret
                        surface.blit(mini_ret, (r_nota.x + 5, r_nota.y + 13))
                        pygame.draw.rect(surface, AMARELO, (r_nota.x + 5, r_nota.y + 13, 32, 32), 1)
                        x_texto_nota = r_nota.x + 42
                    self._texto(surface, idiomas.t("codice_nota_mclovin"), self.fonte_pequena, AMARELO, topleft=(x_texto_nota, r_nota.y + 3))
                    r_txt_mc = pygame.Rect(x_texto_nota, r_nota.y + 15, r_nota.right - x_texto_nota - 4, 38)
                    self._texto_multilinha(surface, fala_mc, self.fonte_pequena, (235, 240, 250), r_txt_mc, espacamento=1)

        # Rodapé de Instruções
        txt_rodape_codice = idiomas.t("codice_rodape_bestiario") if aba_atual == 0 else "Q/E: Abas   W/S: Navegar   ESC: Voltar"
        self._texto(surface, txt_rodape_codice,
                    self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_conquistas(
        self,
        surface: pygame.Surface,
        conquistas_desbloqueadas: list[str] | set[str],
        indice_selecionado: int = 0,
        tick: int = 0,
    ) -> None:
        """Galeria 8-Bit de Troféus e Conquistas do McLovin com medalhas e progresso."""
        import conquistas

        surface.fill((10, 13, 22))
        pygame.draw.rect(surface, (45, 65, 100), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        desbloqueadas_set = set(conquistas_desbloqueadas)
        catalogo = list(conquistas.CATALOGO_CONQUISTAS.values())
        total_conquistas = len(catalogo)
        qtd_desbloqueadas = sum(1 for c in catalogo if c.id in desbloqueadas_set)
        porcentagem = int((qtd_desbloqueadas / max(1, total_conquistas)) * 100)

        # Cabeçalho Superior
        self._texto(surface, "GALERIA DE CONQUISTAS 8-BIT", self.fonte_grande, AMARELO, center=(LARGURA // 2, 22))
        subtitulo = f"DESBLOQUEADAS: {qtd_desbloqueadas}/{total_conquistas} ({porcentagem}%)"
        self._texto(surface, subtitulo, self.fonte_hud_bold, CIANO, center=(LARGURA // 2, 40))

        # Grade de Conquistas (2 colunas x 4 linhas = 8 conquistas perfeitamente centralizadas)
        col1_x = 38
        col2_x = 332
        y_ini = 54
        h_box = 48 if total_conquistas > 8 else 60
        gap_y = 5 if total_conquistas > 8 else 8
        w_box = 270

        for idx, conq in enumerate(catalogo):
            col_x = col1_x if idx % 2 == 0 else col2_x
            row = idx // 2
            y_box = y_ini + row * (h_box + gap_y)

            r_box = pygame.Rect(col_x, y_box, w_box, h_box)
            sel = (idx == indice_selecionado)
            desbloqueada = conq.id in desbloqueadas_set

            # Cor temática da borda e medalha
            if conq.grau == "ouro":
                cor_med = (255, 215, 0)
                cor_fita = (200, 40, 40)
                tag_grau = "OURO"
            elif conq.grau == "prata":
                cor_med = (210, 225, 245)
                cor_fita = (40, 110, 200)
                tag_grau = "PRATA"
            else:
                cor_med = (215, 140, 70)
                cor_fita = (40, 160, 80)
                tag_grau = "BRONZE"

            if sel:
                pygame.draw.rect(surface, (25, 45, 80), r_box)
                pygame.draw.rect(surface, (0, 220, 255) if desbloqueada else (120, 140, 170), r_box, 1)
            else:
                pygame.draw.rect(surface, (14, 18, 28), r_box)
                pygame.draw.rect(surface, (35, 45, 68), r_box, 1)

            # Cabeçalho do Card: Medalha, Título e Badges de Grau / Status
            cx_med = r_box.x + 16
            cy_med = r_box.y + 14
            if desbloqueada:
                # Fita e círculo metálico da medalha
                pygame.draw.polygon(surface, cor_fita, [(cx_med - 5, cy_med - 8), (cx_med, cy_med - 3), (cx_med + 5, cy_med - 8)])
                pygame.draw.circle(surface, cor_med, (cx_med, cy_med), 7)
                pygame.draw.circle(surface, (255, 255, 255), (cx_med - 2, cy_med - 2), 2)  # Ponto de brilho metálico

                # Título da conquista
                self._texto(surface, conq.titulo, self.fonte_hud_bold, BRANCO if sel else (235, 240, 250),
                            topleft=(r_box.x + 28, r_box.y + 7))
                # Badges de Grau e Desbloqueio à direita
                self._texto(surface, f"[{tag_grau}] [OK]", self.fonte_pequena, cor_med, topright=(r_box.right - 8, r_box.y + 8))

                # Descrição completa multilinha com largura total de respiro
                alt_desc = 24 if total_conquistas > 8 else 30
                rect_desc = pygame.Rect(r_box.x + 10, r_box.y + 25, r_box.width - 20, alt_desc)
                self._texto_multilinha(surface, conq.descricao, self.fonte_pequena, (160, 180, 205), rect_desc, espacamento=2)
            else:
                # Medalha bloqueada
                pygame.draw.circle(surface, (45, 50, 65), (cx_med, cy_med), 7)
                pygame.draw.circle(surface, (25, 30, 40), (cx_med, cy_med), 5)

                # Título confidencial
                self._texto(surface, "??? (Bloqueada)", self.fonte_hud_bold, (110, 120, 135),
                            topleft=(r_box.x + 28, r_box.y + 7))
                self._texto(surface, "[BLOQ]", self.fonte_pequena, (85, 90, 105), topright=(r_box.right - 8, r_box.y + 8))

                # Descrição bloqueada
                alt_desc = 24 if total_conquistas > 8 else 30
                rect_desc = pygame.Rect(r_box.x + 10, r_box.y + 25, r_box.width - 20, alt_desc)
                self._texto_multilinha(surface, "Requisito confidencial do multiverso.", self.fonte_pequena, (80, 90, 105), rect_desc, espacamento=2)

        # Rodapé
        self._texto(surface, "Setas/WASD: Selecionar   ESC: Voltar ao Menu",
                    self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 342))

    def _desenhar_selo_rank_monumental(
        self,
        surface: pygame.Surface,
        x: int,
        y: int,
        rank_str: str,
        tick: int = 0,
    ) -> None:
        """Desenha o selo monumental de Rank arcade 16-bit com chanfro e acabamento nobre."""
        w, h = 58, 52
        r_selo = pygame.Rect(x, y, w, h)

        if rank_str == "S":
            cor_bg = (32, 26, 12)
            cor_borda = (255, 215, 0)
            cor_letra = (255, 240, 140)
            sub_txt = "LENDARIO"
        elif rank_str == "A":
            cor_bg = (12, 30, 20)
            cor_borda = (40, 240, 140)
            cor_letra = (160, 255, 200)
            sub_txt = "EXCELENTE"
        elif rank_str == "B":
            cor_bg = (28, 22, 12)
            cor_borda = (240, 160, 40)
            cor_letra = (255, 210, 130)
            sub_txt = "BOM"
        else:
            cor_bg = (16, 18, 26)
            cor_borda = (160, 180, 210)
            cor_letra = (220, 230, 245)
            sub_txt = "REGULAR"

        # Fundo e chanfro
        pygame.draw.rect(surface, cor_bg, r_selo, border_radius=6)
        pygame.draw.rect(surface, cor_borda, r_selo, width=2, border_radius=6)

        # Cantos com micro-rebites
        for px, py in [(x + 2, y + 2), (x + w - 4, y + 2), (x + 2, y + h - 4), (x + w - 4, y + h - 4)]:
            pygame.draw.rect(surface, cor_borda, (px, py, 2, 2))

        # Letra monumental
        self._texto(surface, rank_str, self.fonte_grande, cor_letra, center=(r_selo.centerx, r_selo.y + 18))
        # Sub-texto de rank
        self._texto(surface, sub_txt, self.fonte_pequena, cor_borda, center=(r_selo.centerx, r_selo.y + 39), sombra=False)

    def _desenhar_carimbo_fake_id(
        self,
        surface,
        x: int,
        y: int,
        cor_tema: tuple[int, int, int] = (0, 240, 255),
        tick: int = 0,
    ) -> None:
        import math
        diam = 56
        raio = 23
        cx, cy = diam // 2, diam // 2
        carimbo = pygame.Surface((diam, diam), pygame.SRCALPHA)

        r_c, g_c, b_c = cor_tema[:3]

        # Anel duplo de autenticacao
        pygame.draw.circle(carimbo, (r_c, g_c, b_c, 190), (cx, cy), raio, 2)
        pygame.draw.circle(carimbo, (r_c, g_c, b_c, 110), (cx, cy), raio - 3, 1)

        # Micro-marcas radiais
        for i in range(12):
            ang = math.radians(i * 30)
            p1 = (cx + math.cos(ang) * (raio - 2), cy + math.sin(ang) * (raio - 2))
            p2 = (cx + math.cos(ang) * raio, cy + math.sin(ang) * raio)
            pygame.draw.line(carimbo, (r_c, g_c, b_c, 160), p1, p2, 1)

        # Simbolo oficial centralizado
        if getattr(self, "simbolo_vitoria", None) is not None:
            simb = self.simbolo_vitoria
            if simb.get_size() != (20, 20):
                simb = pygame.transform.smoothscale(simb, (20, 20))
            carimbo.blit(simb, simb.get_rect(center=(cx, cy)))
        else:
            pygame.draw.rect(carimbo, (r_c, g_c, b_c, 200), (cx - 7, cy - 7, 14, 14), 1)

        # Textos de autenticacao
        txt_topo = self.fonte_pequena.render("DOC. 616", True, (r_c, g_c, b_c))
        txt_topo.set_alpha(220)
        carimbo.blit(txt_topo, txt_topo.get_rect(center=(cx, cy - 12)))

        txt_sub = self.fonte_pequena.render("APPROVED", True, (255, 215, 0))
        txt_sub.set_alpha(230)
        carimbo.blit(txt_sub, txt_sub.get_rect(center=(cx, cy + 12)))

        # Rotacao estetica de carimbo consular (-11 graus)
        rot = pygame.transform.rotate(carimbo, -11)
        surface.blit(rot, rot.get_rect(center=(x, y)))

    def desenhar_vitoria(
        self,
        surface: pygame.Surface,
        id_fase: int,
        nome_fase: str,
        recompensa: dict,
        recompensa_aplicada: bool = True,
        dados_rank: dict | None = None,
        tick: int = 0,
        telemetria_campanha: dict | None = None,
        historico_ranks: dict | None = None,
    ) -> None:
        """
        Tela de Intermissão Arcade STAGE CLEAR (Neo-Retro 16-Bit):
        - Modal Cyber-Glass amplo 460x246 com moldura dupla neon e scanlines retrô;
        - Faixa de cabeçalho vibrante com 'STAGE CLEAR!' pulsante;
        - Arte do McLovin Vitorioso em feixe de luz vertical;
        - Selo Monumental de Rank (S/A/B/C) com micro-rebites e título de honra;
        - Breakdown de Performance (Tempo vs Par Time, Dano, Bônus No-Damage, Score);
        - Card de Recompensa Canônica permanente unificado (README.md);
        - Botões concêntricos no rodapé: [ESPAÇO/ENTER] e [ESC].
        """
        # 1. Overlay escuro e vinheta com tom verde esmeralda profundo
        self._overlay(surface, (6, 26, 16, 215))

        # Scanlines sutis de estática retrô
        for sy in range(0, ALTURA, 4):
            pygame.draw.line(surface, (0, 0, 0), (0, sy), (LARGURA, sy), 1)

        # 2. Painel central Cyber-Glass (460x246 centralizado para 640x360)
        w, h = 460, 246
        x = (LARGURA - w) // 2
        y = (ALTURA - h) // 2
        painel = pygame.Rect(x, y, w, h)

        # Fundo fumê profundo
        pygame.draw.rect(surface, (10, 16, 22), painel, border_radius=8)
        pygame.draw.rect(surface, (25, 120, 80), painel, width=2, border_radius=8)
        pygame.draw.rect(surface, (60, 220, 150), painel, width=1, border_radius=8)

        # Cantos decorativos dourados
        for cx, cy in [(x + 2, y + 2), (x + w - 6, y + 2), (x + 2, y + h - 6), (x + w - 6, y + h - 6)]:
            pygame.draw.rect(surface, (245, 200, 35), (cx, cy, 4, 4))
            pygame.draw.rect(surface, (255, 255, 220), (cx + 1, cy + 1, 2, 2))

        # Faixa superior de cabeçalho
        faixa = pygame.Rect(x + 2, y + 2, w - 4, 26)
        pygame.draw.rect(surface, (14, 28, 24), faixa, border_top_left_radius=7, border_top_right_radius=7)
        pygame.draw.line(surface, (40, 140, 90), (x + 2, y + 28), (x + w - 2, y + 28), 1)

        # Título pulsante
        pulso = 200 + int(55 * math.sin(tick * 0.15))
        cor_titulo = (max(60, pulso // 4), 255, max(90, pulso // 3))
        sub_banner = "CENA FINAL DOS CRIADORES" if id_fase == 11 else f"DIMENSÃO {id_fase:02d} CONCLUÍDA"
        self._texto(surface, f"STAGE CLEAR: {sub_banner}", self.fonte_hud_bold, cor_titulo, center=(LARGURA // 2, y + 14))

        # 3. Coluna Esquerda: McLovin Vitorioso & Selo de Rank Monumental
        mc_x = x + 62
        mc_y = y + 130

        # Sombra suave no chão
        sombra = pygame.Surface((36, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 130), sombra.get_rect())
        surface.blit(sombra, (mc_x - 18, mc_y + 18))

        # Feixe místico de luz descendo do topo
        feixe = pygame.Surface((44, 75), pygame.SRCALPHA)
        pygame.draw.polygon(feixe, (0, 240, 255, 32), [(14, 0), (30, 0), (44, 75), (0, 75)])
        surface.blit(feixe, (mc_x - 22, mc_y - 42))

        if getattr(self, "sprite_mclovin_vitorioso", None) is not None:
            spr = self.sprite_mclovin_vitorioso
            r_spr = spr.get_rect(center=(mc_x, mc_y - 4))
            surface.blit(spr, r_spr)
        else:
            # Fallback 8-bit
            pygame.draw.rect(surface, (35, 45, 60), (mc_x - 5, mc_y + 12, 10, 12))
            pygame.draw.rect(surface, (36, 112, 130), (mc_x - 6, mc_y + 2, 12, 11))
            pygame.draw.rect(surface, (240, 210, 175), (mc_x - 5, mc_y - 8, 10, 10))
            pygame.draw.rect(surface, (60, 40, 25), (mc_x - 5, mc_y - 10, 10, 4))
            pygame.draw.rect(surface, (20, 20, 20), (mc_x - 4, mc_y - 5, 3, 2))
            pygame.draw.rect(surface, (20, 20, 20), (mc_x + 1, mc_y - 5, 3, 2))
            pygame.draw.rect(surface, (36, 112, 130), (mc_x - 8, mc_y - 7, 3, 11))
            pygame.draw.rect(surface, (36, 112, 130), (mc_x + 5, mc_y - 7, 3, 11))
            pygame.draw.rect(surface, (240, 210, 175), (mc_x - 8, mc_y - 10, 3, 3))
            pygame.draw.rect(surface, (240, 210, 175), (mc_x + 5, mc_y - 10, 3, 3))

            pulso_frag = 1.0 + 0.15 * math.sin(tick * 0.25)
            fx, fy = mc_x, mc_y - 18
            pts_frag = [
                (fx, fy - 7 * pulso_frag),
                (fx + 6 * pulso_frag, fy),
                (fx, fy + 7 * pulso_frag),
                (fx - 6 * pulso_frag, fy),
            ]
            pygame.draw.polygon(surface, (0, 240, 255), pts_frag)
            pygame.draw.polygon(surface, BRANCO, [(fx, fy - 3), (fx + 2, fy), (fx, fy + 3), (fx - 2, fy)])

        # Faíscas orbitando
        for ang in (0, 72, 144, 216, 288):
            rad = math.radians(ang + tick * 3.5)
            dist_f = 16 + 3 * math.sin(tick * 0.25)
            surface.set_at((round(mc_x + math.cos(rad) * dist_f), round(mc_y - 20 + math.sin(rad) * dist_f)), AMARELO)

        # Selo de Rank Monumental abaixo do herói
        rank_val = "A"
        if dados_rank:
            rank_val = str(dados_rank.get("rank", "A"))
        self._desenhar_selo_rank_monumental(surface, x + 35, y + 155, rank_val, tick=tick)

        # 4. Coluna Direita: Métricas de Desempenho e Card de Recompensa
        cx_direita = x + 120
        w_direita = w - 132

        # 4.1 Cabeçalho da Dimensão
        self._texto(surface, nome_fase.upper(), self.fonte_grande, (240, 220, 120), topleft=(cx_direita + 4, y + 36))

        # Carimbo Holografico Oficial F-ID no canto superior direito do painel
        cor_carimbo = (40, 240, 140) if dados_rank and str(dados_rank.get("rank")) in ("S", "A") else (0, 240, 255)
        self._desenhar_carimbo_fake_id(surface, painel.right - 44, y + 42, cor_tema=cor_carimbo, tick=tick)

        # 4.2 Métricas de Desempenho (Card Cyber-Glass 1)
        r_stats = pygame.Rect(cx_direita, y + 60, w_direita - 12, 54)
        pygame.draw.rect(surface, (14, 20, 30), r_stats, border_radius=6)
        pygame.draw.rect(surface, (35, 52, 75), r_stats, width=1, border_radius=6)

        t_str = dados_rank.get("tempo_formatado", "--:--") if dados_rank else "--:--"
        dano_val = dados_rank.get("dano_sofrido", 0) if dados_rank else 0
        pts_val = dados_rank.get("pontos", 0) if dados_rank else 0
        no_dmg = dados_rank.get("no_damage", False) if dados_rank else (dano_val == 0)

        # Linha 1 de Stats: Tempo e Dano
        self._texto(surface, f"TEMPO: {t_str}", self.fonte_hud_bold, BRANCO, topleft=(r_stats.x + 8, r_stats.y + 8))
        if no_dmg:
            self._texto(surface, "DANO: 0 HP [NO-DMG +3000pts]", self.fonte_hud_bold, (255, 215, 0), topleft=(r_stats.x + 120, r_stats.y + 8))
        else:
            self._texto(surface, f"DANO SOFRIDO: {dano_val} HP", self.fonte_pequena, (245, 120, 110), topleft=(r_stats.x + 120, r_stats.y + 8))

        # Linha 2 de Stats: Pontuação Arcade
        self._texto(surface, f"SCORE: {pts_val:,}".replace(",", "."), self.fonte_hud_bold, CIANO, topleft=(r_stats.x + 8, r_stats.y + 30))
        if dados_rank and dados_rank.get("abate_completo"):
            self._texto(surface, "[ALL CLEAR: +1500pts]", self.fonte_pequena, (80, 240, 150), topleft=(r_stats.x + 150, r_stats.y + 30))

        # 4.3 Card de Recompensa Canônica Permanente ou Telemetria Final (Card Cyber-Glass 2)
        r_recompensa = pygame.Rect(cx_direita, y + 120, w_direita - 12, 78)
        pygame.draw.rect(surface, (12, 22, 28), r_recompensa, border_radius=6)
        pygame.draw.rect(surface, (30, 80, 70), r_recompensa, width=1, border_radius=6)

        if id_fase == 11 and telemetria_campanha is not None:
            import rankings
            res_global = rankings.calcular_rank_geral(historico_ranks) if historico_ranks else None
            rank_global = res_global["rank_final"] if res_global else (str(dados_rank.get("rank", "A")) if dados_rank else "A")
            cor_rg = (255, 215, 0) if rank_global == "S" else (VERDE if rank_global == "A" else AMARELO)
            self._texto(surface, "RELATÓRIO MESTRE DA CAMPANHA:", self.fonte_pequena, AMARELO, topleft=(r_recompensa.x + 8, r_recompensa.y + 6))
            self._texto(surface, f"RANK GLOBAL: [{rank_global}]", self.fonte_pequena, cor_rg, topright=(r_recompensa.right - 8, r_recompensa.y + 6))

            combo_max = int(telemetria_campanha.get("combo_maximo", 0))
            dash_strikes = int(telemetria_campanha.get("dash_strikes", 0))
            perfect_dashes = int(telemetria_campanha.get("perfect_dashes", 0))
            deflects = int(telemetria_campanha.get("deflects", 0))
            wall_splats = int(telemetria_campanha.get("wall_splats", 0))
            self._texto(
                surface,
                f"COMBO MÁX: {combo_max}x  •  DASH-STRIKES: {dash_strikes}",
                self.fonte_pequena,
                BRANCO,
                topleft=(r_recompensa.x + 8, r_recompensa.y + 20),
            )
            self._texto(
                surface,
                f"PERFECT DASH: {perfect_dashes}  •  DEFLECT: {deflects}  •  SPLAT: {wall_splats}",
                self.fonte_pequena,
                CIANO,
                topleft=(r_recompensa.x + 8, r_recompensa.y + 33),
            )
            if res_global:
                t_tot = res_global.get("tempo_total_formatado", "--:--")
                n_f = res_global.get("fases_concluidas", 0)
                self._texto(
                    surface,
                    f"TEMPO RUN: {t_tot}  •  DIMENSÕES: {n_f}/11",
                    self.fonte_pequena,
                    (185, 220, 240),
                    topleft=(r_recompensa.x + 8, r_recompensa.y + 46),
                )
            self._texto(surface, "[PORTAL PARA A CENA FINAL DOS CRIADORES]", self.fonte_pequena, (255, 215, 0), topleft=(r_recompensa.x + 8, r_recompensa.y + 60))
        else:
            self._texto(surface, "RECOMPENSA CANÔNICA PERMANENTE:", self.fonte_pequena, AMARELO, topleft=(r_recompensa.x + 8, r_recompensa.y + 6))

            if recompensa_aplicada:
                partes_attr = []
                for chave, valor in recompensa.get("atributos", {}).items():
                    if chave == "vida_max":
                        partes_attr.append(f"+{valor} HP")
                    elif chave == "resistencia":
                        partes_attr.append(f"+{round(valor * 100)}% Res")
                    elif chave == "ataque":
                        partes_attr.append(f"+{valor} Atq")
                    elif chave == "vel":
                        partes_attr.append(f"+{valor} Vel")
                partes_esp = [str(i) for i in recompensa.get("itens", [])] + [str(m) for m in recompensa.get("mascotes", [])]

                txt_attr = ", ".join(partes_attr)
                txt_esp = ", ".join(partes_esp)

                if txt_attr and txt_esp:
                    self._texto(surface, txt_attr, self.fonte_hud_bold, BRANCO, topleft=(r_recompensa.x + 8, r_recompensa.y + 24))
                    self._texto(surface, txt_esp, self.fonte_hud_bold, (0, 240, 255), topleft=(r_recompensa.x + 8, r_recompensa.y + 40))
                elif txt_attr:
                    self._texto(surface, txt_attr, self.fonte_hud_bold, BRANCO, topleft=(r_recompensa.x + 8, r_recompensa.y + 28))
                elif txt_esp:
                    self._texto(surface, txt_esp, self.fonte_hud_bold, (0, 240, 255), topleft=(r_recompensa.x + 8, r_recompensa.y + 28))
                else:
                    self._texto(surface, "Desbloqueio multiversal conquistado!", self.fonte_hud_bold, BRANCO, topleft=(r_recompensa.x + 8, r_recompensa.y + 28))

                # Notificação de Portal especial
                if id_fase == 5:
                    self._texto(surface, "[PORTAL PARA A SALA SEGURA RETRO ABERTO]", self.fonte_pequena, (255, 215, 0), topleft=(r_recompensa.x + 8, r_recompensa.y + 58))
                elif id_fase == 11:
                    self._texto(surface, "[PORTAL PARA A CENA FINAL DOS CRIADORES]", self.fonte_pequena, (255, 215, 0), topleft=(r_recompensa.x + 8, r_recompensa.y + 58))
            else:
                self._texto(surface, "Recompensa canônica já desbloqueada.", self.fonte_pequena, (150, 175, 170), topleft=(r_recompensa.x + 8, r_recompensa.y + 32))

        # 5. Botões de Ação no Rodapé (amplos, concêntricos e táteis)
        btn_proxima = pygame.Rect(x + 24, y + h - 34, 260, 22)
        btn_menu = pygame.Rect(x + 296, y + h - 34, 140, 22)

        # Botão Próxima Fase com pulso esmeralda
        b_pulso = 180 + int(70 * math.sin(tick * 0.18))
        pygame.draw.rect(surface, (14, 42, 28), btn_proxima, border_radius=4)
        pygame.draw.rect(surface, (30, b_pulso, 90), btn_proxima, width=1, border_radius=4)

        if id_fase == 11:
            txt_btn = "[ESPAÇO/ENTER] CENA FINAL"
        elif id_fase == 5:
            txt_btn = "[ESPAÇO/ENTER] SALA SEGURA"
        else:
            txt_btn = "[ESPAÇO/ENTER] PRÓXIMA FASE"
        self._texto(surface, txt_btn, self.fonte_hud_bold, (255, 240, 130), center=btn_proxima.center)

        # Botão Menu
        pygame.draw.rect(surface, (18, 22, 28), btn_menu, border_radius=4)
        pygame.draw.rect(surface, (50, 75, 80), btn_menu, width=1, border_radius=4)
        self._texto(surface, "[ESC] MENU", self.fonte_hud_bold, (180, 210, 200), center=btn_menu.center)

    def desenhar_scorecard(
        self,
        surface: pygame.Surface,
        historico_fases: dict,
        rank_geral: dict,
        tick: int = 0,
    ) -> None:
        """Scorecard geral com o tempo e rank de cada dimensão e avaliação final."""
        surface.fill((10, 14, 24))
        pygame.draw.rect(surface, (45, 65, 100), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        self._texto(
            surface,
            self._t_seguro("scorecard_titulo", "SCORECARD MULTIVERSAL", "MULTIVERSE SCORECARD"),
            self.fonte_grande,
            AMARELO,
            center=(LARGURA // 2, 16),
        )

        # Duas colunas amplas para as 11 fases (640x360)
        y_ini = 54
        for f in range(1, 12):
            col_x = 44 if f <= 6 else 336
            row = (f - 1) if f <= 6 else (f - 7)
            y_item = y_ini + row * 32

            d_fase = historico_fases.get(f, {})
            r_str = d_fase.get("rank", "-")
            t_str = d_fase.get("tempo_formatado", "--:--.--")
            cor_r = (255, 215, 0) if r_str == "S" else VERDE if r_str == "A" else AMARELO if r_str == "B" else (160, 175, 195)

            card_fase = pygame.Rect(col_x, y_item, 260, 26)
            pygame.draw.rect(surface, (14, 20, 32), card_fase)
            pygame.draw.rect(surface, (30, 48, 76), card_fase, 1)

            self._texto(surface, f"DIMENSÃO {f:02d}", self.fonte_hud_bold, (190, 210, 235), midleft=(card_fase.x + 10, card_fase.centery))
            self._texto(surface, f"[{r_str}]", self.fonte_hud_bold, cor_r, center=(card_fase.x + 145, card_fase.centery))
            self._texto(surface, t_str, self.fonte_hud, BRANCO, midright=(card_fase.right - 10, card_fase.centery))

        # Painel inferior com o Rank Final ampliado
        painel_rank = pygame.Rect(44, 258, 552, 40)
        pygame.draw.rect(surface, (16, 24, 42), painel_rank)
        pygame.draw.rect(surface, (0, 210, 240), painel_rank, 2)

        rf = rank_geral.get("rank_final", "A")
        cor_rf = (255, 215, 0) if rf == "S" else VERDE if rf == "A" else AMARELO
        tt = rank_geral.get("tempo_total_formatado", "00:00.00")
        pt = rank_geral.get("pontos_total", 0)

        lbl_rf = self._t_seguro("scorecard_rank_final", "RANK FINAL", "FINAL RANK")
        lbl_tt = self._t_seguro("scorecard_tempo_total", "TEMPO", "TIME")
        lbl_pts = self._t_seguro("scorecard_pontos", "PTS", "PTS")
        self._texto(surface, f"{lbl_rf}: {rf}", self.fonte_grande, cor_rf, midleft=(painel_rank.x + 16, painel_rank.centery))
        self._texto(surface, f"{lbl_tt}: {tt}   |   {lbl_pts}: {pt}", self.fonte_hud_bold, BRANCO, midright=(painel_rank.right - 16, painel_rank.centery))

        self._texto(
            surface,
            self._t_seguro("scorecard_continuar", "[ENTER / ESPAÇO] Continuar", "[ENTER / SPACE] Continue"),
            self.fonte_hud_bold,
            (130, 150, 180),
            center=(LARGURA // 2, 334),
        )

    _FRASES_GAMEOVER_DIMENSAO: dict[int, tuple[str, str]] = {
        1: ("Esporos não aceitam identidade falsa do Havaí.", "Spores don't accept fake Hawaii IDs."),
        2: ("Nem o Kratos tankou essa sem RG válido.", "Even Kratos couldn't tank that without valid ID."),
        3: ("Creeper pediu documento e explodiu na fila.", "Creeper asked for ID and blew up in line."),
        4: ("O segurança Freddy barrou você na portaria.", "Bouncer Freddy stopped you at the door."),
        5: ("Rápido demais para o Sonic, lento demais para o bar.", "Too fast for Sonic, too young for the bar."),
        6: ("Wakanda verificou o CEP de Honolulu: deu ruim.", "Wakanda checked the Honolulu ZIP: denied."),
        7: ("Jason não caiu no papo de 25 anos.", "Jason didn't buy the 25-year-old story."),
        8: ("Primeira regra do porão: sem menor de 21.", "First rule of the basement: nobody under 21."),
        9: ("Até os soldadinhos de plástico pediram CPF.", "Even the plastic soldiers asked for a passport."),
        10: ("Velociraptor farejou a falsificação a 100 metros.", "Velociraptor smelled the fake ID from 100 yards."),
        11: ("Shadow McLovin confiscou sua carteira no Hadouken.", "Shadow McLovin confiscated your ID mid-Hadouken."),
    }

    def _obter_carimbo_gameover(self, idioma: str = "pt") -> pygame.Surface:
        """Retorna surface pré-renderizada e rotacionada do carimbo vermelho de Game Over."""
        chave = ("en" if idioma == "en" else "pt", "stamp")
        cache = getattr(self, "_cache_carimbo_gameover", None)
        if cache is None:
            cache = {}
            self._cache_carimbo_gameover = cache
        surf_cached = cache.get(chave)
        if surf_cached is not None:
            return surf_cached

        texto = "CONFISCATED ID — UNDER 21" if idioma == "en" else "IDENTIDADE CONFISCADA — MENOR DE 21"
        tw, th = self.fonte_pequena.size(texto)
        pad_x, pad_y = 8, 5
        bw, bh = tw + pad_x * 2, th + pad_y * 2
        base = pygame.Surface((bw, bh), pygame.SRCALPHA)
        pygame.draw.rect(base, (90, 10, 18, 195), (0, 0, bw, bh), border_radius=3)
        pygame.draw.rect(base, (235, 45, 55, 240), (0, 0, bw, bh), width=2, border_radius=3)
        pygame.draw.rect(base, (255, 130, 130, 210), (3, 3, bw - 6, bh - 6), width=1, border_radius=2)
        self._texto(base, texto, self.fonte_pequena, (255, 110, 115), center=(bw // 2, bh // 2), sombra=False)
        rot = pygame.transform.rotate(base, -8)
        cache[chave] = rot
        return rot

    def desenhar_gameover(
        self,
        surface: pygame.Surface,
        fase_id: int = 1,
        fase_nome: str = "",
        inimigos_derrotados: int = 0,
        tick: int = 0,
        idioma: str = "pt",
        frase_comica: str | None = None,
    ) -> None:
        """Alias compatível para desenhar_game_over."""
        self.desenhar_game_over(
            surface,
            fase_id=fase_id,
            fase_nome=fase_nome,
            inimigos_derrotados=inimigos_derrotados,
            tick=tick,
            idioma=idioma,
            frase_comica=frase_comica,
        )

    def desenhar_game_over(
        self,
        surface: pygame.Surface,
        fase_id: int = 1,
        fase_nome: str = "",
        inimigos_derrotados: int = 0,
        tick: int = 0,
        idioma: str = "pt",
        frase_comica: str | None = None,
    ) -> None:
        """Tela de Game Over refinada com carimbo animado, frase cômica e recomeço rápido."""
        # 1. Overlay dramático com vinheta carmesim
        self._overlay(surface, (36, 4, 8, 205))

        # Scanlines sutis de estática retrô
        for sy in range(0, ALTURA, 4):
            pygame.draw.line(surface, (0, 0, 0), (0, sy), (LARGURA, sy), 1)

        # 2. Painel central com borda dupla (400x214 centralizado para 640x360)
        w, h = 400, 214
        x = (LARGURA - w) // 2
        y = (ALTURA - h) // 2
        painel = pygame.Rect(x, y, w, h)

        pygame.draw.rect(surface, (14, 12, 18), painel)
        pygame.draw.rect(surface, (180, 32, 42), painel, 2)
        pygame.draw.rect(surface, (255, 90, 100), painel, 1)

        # Cantos decorativos
        for cx, cy in [(x, y), (x + w - 4, y), (x, y + h - 4), (x + w - 4, y + h - 4)]:
            pygame.draw.rect(surface, (255, 60, 70), (cx, cy, 4, 4))
            pygame.draw.rect(surface, (255, 230, 230), (cx + 1, cy + 1, 2, 2))

        # Faixa superior de cabeçalho
        faixa = pygame.Rect(x + 2, y + 2, w - 4, 22)
        pygame.draw.rect(surface, (28, 12, 18), faixa)
        pygame.draw.line(surface, (120, 25, 35), (x + 2, y + 24), (x + w - 2, y + 24), 1)

        # Título pulsante com localização
        pulso = 200 + int(55 * math.sin(tick * 0.15))
        cor_titulo = (255, max(40, pulso // 4), max(40, pulso // 4))
        self._texto(surface, idiomas.t("game_over_titulo"), self.fonte_grande, cor_titulo, center=(LARGURA // 2, y + 12))

        # 3. Ilustração do McLovin Derrotado gerada pelo Nano Banana
        if getattr(self, "sprite_mclovin_derrotado", None) is not None:
            spr = self.sprite_mclovin_derrotado
            surface.blit(spr, (LARGURA // 2 - spr.get_width() // 2, y + 28))
        else:
            lapide = pygame.Rect(LARGURA // 2 - 28, y + 30, 56, 46)
            pygame.draw.rect(surface, (70, 70, 80), lapide)
            pygame.draw.rect(surface, (120, 120, 130), lapide, 1)
            self._texto(surface, "R.I.P.", self.fonte_hud_bold, (230, 230, 230), center=(lapide.centerx, lapide.y + 14))
            self._texto(surface, "McLOVIN", self.fonte_hud, AMARELO, center=(lapide.centerx, lapide.y + 30))

        # Carimbo vermelho animado ("IDENTIDADE CONFISCADA — MENOR DE 21")
        carimbo = self._obter_carimbo_gameover(idioma)
        if tick < 10:
            escala_c = max(1.0, 1.45 - 0.045 * tick)
            cw = max(1, round(carimbo.get_width() * escala_c))
            ch = max(1, round(carimbo.get_height() * escala_c))
            carimbo_draw = pygame.transform.smoothscale(carimbo, (cw, ch))
        else:
            carimbo_draw = carimbo
        carimbo_rect = carimbo_draw.get_rect(center=(x + w - 98, y + 58))
        surface.blit(carimbo_draw, carimbo_rect.topleft)

        # 4. Dados e mensagem da run com respiro vertical
        y_info = y + 94
        txt_dim = f"DIMENSÃO {fase_id:02d}: {fase_nome.upper()}" if fase_nome else f"DIMENSÃO {fase_id:02d}"
        self._texto(surface, txt_dim, self.fonte_hud_bold, (240, 210, 110), center=(LARGURA // 2, y_info))

        txt_stats = (
            f"Enemies Defeated: {inimigos_derrotados}  |  Fragments Saved"
            if idioma == "en"
            else f"Inimigos Eliminados: {inimigos_derrotados}  |  Fragmentos Dimensionalmente Salvos"
        )
        self._texto(surface, txt_stats, self.fonte_pequena, (200, 210, 230), center=(LARGURA // 2, y_info + 16))

        if frase_comica is None:
            par_frases = self._FRASES_GAMEOVER_DIMENSAO.get(
                fase_id,
                ("Identidade falsa rejeitada pelo multiverso.", "Fake ID rejected by the multiverse."),
            )
            frase_ctx = par_frases[1] if idioma == "en" else par_frases[0]
        else:
            frase_ctx = frase_comica
        self._texto(surface, f'"{frase_ctx}"', self.fonte_pequena, (255, 190, 120), center=(LARGURA // 2, y_info + 32))

        self._texto(surface, idiomas.t("game_over_atributos"), self.fonte_pequena, (180, 150, 160), center=(LARGURA // 2, y_info + 48))

        # 5. Botões de ação destacados com auto-glifo
        btn_reiniciar = pygame.Rect(x + 18, y + h - 28, 212, 20)
        btn_menu = pygame.Rect(x + 244, y + h - 28, 138, 20)

        # Botão Reiniciar com iluminação pulsante e dica instant retry
        b_pulso = 180 + int(70 * math.sin(tick * 0.18))
        pygame.draw.rect(surface, (45, 18, 25), btn_reiniciar)
        pygame.draw.rect(surface, (b_pulso, 40, 50), btn_reiniciar, 1)
        rot_retry = self.rotulo_acao("reiniciar")
        txt_retry = f"[{rot_retry}] QUICK RETRY" if idioma == "en" else f"[{rot_retry}] RECOMEÇAR RÁPIDO"
        self._texto(surface, txt_retry, self.fonte_hud_bold, (255, 230, 120), center=btn_reiniciar.center)

        # Botão Menu
        pygame.draw.rect(surface, (20, 22, 30), btn_menu)
        pygame.draw.rect(surface, (60, 70, 90), btn_menu, 1)
        rot_menu = self.rotulo_acao("voltar")
        self._texto(surface, f"[{rot_menu}] MENU", self.fonte_hud_bold, (180, 190, 210), center=btn_menu.center)

    def desenhar_pausa(
        self,
        surface: pygame.Surface,
        opcao_sel: int = 0,
        fase_id: int = 1,
        fase_nome: str = "",
        inimigos_derrotados: int = 0,
        total_inimigos: int = 15,
        fragmento_bloqueado: bool = False,
        tick: int = 0,
        player: Any = None,
    ) -> None:
        """
        Menu de pausa estilo Arcade Cyber-Glass Minimalista Compacto (better-ui):
        - Modal centralizado flutuante translúcido (280x244) sobre a arena de jogo.
        - Borda e cabeçalho temático iluminado pela cor da dimensão atual.
        - Chips modernos com LED para contagem de inimigos e status do portal.
        - Botões de ação cyber-glass com cantos arredondados, micro-ícones e feedback tátil.
        - Rodapé limpo de navegação e atalhos.
        """
        # 1. Escurecimento translúcido suave sobre a cena de gameplay
        self._overlay(surface, (6, 10, 18, 175))

        # 2. Dimensões e posicionamento do modal centralizado
        w_modal, h_modal = 280, 244
        x_modal = (LARGURA - w_modal) // 2
        y_modal = (ALTURA - h_modal) // 2
        modal_rect = pygame.Rect(x_modal, y_modal, w_modal, h_modal)

        # 3. Sombra de elevação escura projetada
        s_modal = pygame.Surface((w_modal, h_modal), pygame.SRCALPHA)
        pygame.draw.rect(s_modal, (0, 0, 0, 110), s_modal.get_rect(), border_radius=8)
        surface.blit(s_modal, (x_modal + 3, y_modal + 4))

        # 4. Fundo de vidro escuro translúcido e borda concêntrica (better-ui)
        pygame.draw.rect(surface, (12, 17, 30), modal_rect, border_radius=8)
        # Identificação de cor temática da fase atual
        tema = CORES_TEMAS_FASES.get(fase_id, {})
        cor_tema = tema.get("cor", (0, 220, 255))
        pygame.draw.rect(surface, (36, 52, 82), modal_rect, 1, border_radius=8)

        # 5. Faixa de Cabeçalho Integrada
        faixa_cabecalho = pygame.Rect(x_modal + 2, y_modal + 2, w_modal - 4, 38)
        pygame.draw.rect(surface, (16, 24, 42), faixa_cabecalho, border_top_left_radius=7, border_top_right_radius=7)
        pygame.draw.line(surface, cor_tema, (x_modal + 6, faixa_cabecalho.bottom), (modal_rect.right - 6, faixa_cabecalho.bottom), 1)

        # Logotipo Oficial Compacto no cabeçalho ou fallback procedural
        if getattr(self, "logo_pausa", None) is not None:
            r_lp = self.logo_pausa.get_rect(center=(modal_rect.centerx, y_modal + 14))
            surface.blit(self.logo_pausa, r_lp)
        else:
            self._texto(surface, "|| JOGO PAUSADO ||", self.fonte_media, AMARELO, center=(modal_rect.centerx, y_modal + 12))

        nome_exibir = fase_nome.upper() if fase_nome else tema.get("nome", f"FASE {fase_id:02d}")
        txt_dimensao = f"DIMENSÃO {fase_id:02d}: {nome_exibir}"
        self._texto(surface, txt_dimensao, self.fonte_pequena, cor_tema, center=(modal_rect.centerx, y_modal + 28), sombra=False)

        # 6. Chips Modernos de Status da Missão
        y_chips = y_modal + 46
        w_chip = 120
        h_chip = 20

        # Chip Esquerdo: Inimigos Derrotados
        chip_inim = pygame.Rect(x_modal + 16, y_chips, w_chip, h_chip)
        pygame.draw.rect(surface, (16, 22, 36), chip_inim, border_radius=4)
        pygame.draw.rect(surface, (32, 46, 72), chip_inim, 1, border_radius=4)
        # Mini ícone de espada/alvo
        self._desenhar_icone_pixel_art(surface, "espada", chip_inim.x + 8, chip_inim.centery, (190, 210, 240))
        txt_inim = f"Inimigos: {inimigos_derrotados}/{total_inimigos}"
        self._texto(surface, txt_inim, self.fonte_pequena, (215, 230, 250), midleft=(chip_inim.x + 18, chip_inim.centery))

        # Chip Direito: Estado do Portal Cósmico
        chip_portal = pygame.Rect(modal_rect.right - 16 - w_chip, y_chips, w_chip, h_chip)
        pygame.draw.rect(surface, (16, 22, 36), chip_portal, border_radius=4)
        if fragmento_bloqueado:
            pygame.draw.rect(surface, (95, 30, 42), chip_portal, 1, border_radius=4)
            # LED Vermelho Selado
            pygame.draw.rect(surface, (245, 65, 75), (chip_portal.x + 6, chip_portal.centery - 2, 4, 4), border_radius=1)
            self._texto(surface, "Portal: SELADO", self.fonte_pequena, (255, 140, 150), midleft=(chip_portal.x + 16, chip_portal.centery))
        else:
            pygame.draw.rect(surface, (32, 85, 55), chip_portal, 1, border_radius=4)
            # LED Verde Esmeralda Aberto (com pulso suave)
            cor_led = (60, 255, 140) if (tick // 16) % 2 == 0 else (40, 200, 110)
            pygame.draw.rect(surface, cor_led, (chip_portal.x + 6, chip_portal.centery - 2, 4, 4), border_radius=1)
            self._texto(surface, "Portal: ABERTO!", self.fonte_pequena, (160, 255, 190), midleft=(chip_portal.x + 16, chip_portal.centery))

        # 7. Botões de Ação Cyber-Glass
        opcoes = [
            ("CONTINUAR", "continuar"),
            ("REINICIAR FASE", "reiniciar"),
            ("MENU PRINCIPAL", "sair"),
        ]
        y_botoes = y_modal + 74
        for i, (texto_btn, icone_btn) in enumerate(opcoes):
            btn_rect = pygame.Rect(x_modal + 16, y_botoes + i * 28, w_modal - 32, 22)
            self._desenhar_botao_cyber_glass(
                surface,
                btn_rect,
                texto_btn,
                selecionado=(i == opcao_sel),
                habilitado=True,
                icone=icone_btn,
                tick=tick,
                fonte=self.fonte_hud_bold,
                mostrar_cursor=True,
            )

        # 8. Guia Compacto de Atalhos de Combate (better-ui)
        linha_combate_1 = "[ESPAÇO/J] Golpe • [SHIFT/K] Dash • [TAB] Arma"
        linha_combate_2 = "[E/F] Teia / Fake ID • [Q] Supremo"
        self._texto(
            surface,
            linha_combate_1,
            self.fonte_pequena,
            (170, 200, 235),
            center=(modal_rect.centerx, modal_rect.bottom - 74),
        )
        self._texto(
            surface,
            linha_combate_2,
            self.fonte_pequena,
            (170, 200, 235),
            center=(modal_rect.centerx, modal_rect.bottom - 56),
        )

        # 9. Rodapé com Instruções de Atalhos
        y_divisoria = modal_rect.bottom - 34
        pygame.draw.line(surface, (25, 38, 60), (x_modal + 12, y_divisoria), (modal_rect.right - 12, y_divisoria), 1)
        self._texto(
            surface,
            "[WASD] Navegar • [ENTER] Selecionar • [ESC] Voltar",
            self.fonte_pequena,
            (120, 145, 175),
            center=(modal_rect.centerx, modal_rect.bottom - 18),
        )

    _MAPA_GLIFOS_INPUT: dict[str, dict[str, str]] = {
        "kb": {
            "atacar": "J",
            "dash": "ESPAÇO",
            "supremo": "Q",
            "arma": "TAB",
            "fake_id": "E",
            "teia": "F",
            "pausa": "ESC",
            "reiniciar": "R",
            "confirmar": "ENTER",
            "voltar": "ESC",
        },
        "xbox": {
            "atacar": "X",
            "dash": "RT",
            "supremo": "Y",
            "arma": "RB",
            "fake_id": "LB",
            "teia": "B",
            "pausa": "Start",
            "reiniciar": "A",
            "confirmar": "A",
            "voltar": "B",
        },
        "ps": {
            "atacar": "Quad",
            "dash": "R2",
            "supremo": "Tri",
            "arma": "R1",
            "fake_id": "L1",
            "teia": "O",
            "pausa": "Options",
            "reiniciar": "X",
            "confirmar": "X",
            "voltar": "O",
        },
    }

    def rotulo_acao(self, acao: str) -> str:
        """Retorna o rótulo de botão/tecla para uma ação conforme self.dispositivo_input ('kb', 'xbox', 'ps')."""
        disp = str(getattr(self, "dispositivo_input", "kb") or "kb").strip().lower()
        mapa = self._MAPA_GLIFOS_INPUT.get(disp, self._MAPA_GLIFOS_INPUT["kb"])
        chave = str(acao or "").strip().lower()
        return mapa.get(chave, chave.upper())

    def _obter_rotulo_fake_id(self, player: Any) -> tuple[str, bool]:
        """Retorna o rótulo formatado da habilidade Fake-ID e flag indicando se está pronta ([E: ...] ou [F: ...])."""
        cd_fake_id = getattr(player, "cooldown_fake_id", 0)
        pronto_fake_id = cd_fake_id <= 0
        itens = getattr(player, "itens", []) or []
        tecla = self.rotulo_acao("teia" if "Teia do Homem-Aranha" in itens else "fake_id")
        status = "OK" if pronto_fake_id else f"{math.ceil(cd_fake_id / 60)}s"
        return f"[{tecla}: {status}]", pronto_fake_id

    def obter_largura_action_pills(self, player: Any) -> int:
        """Calcula a largura horizontal total ocupada pelas pílulas compactas de ação do jogador."""
        tipo_arma = player.obter_tipo_arma() if hasattr(player, "obter_tipo_arma") else ""
        nomes_armas = {
            "fake_id": "ID",
            "lamina": "LÂM",
            "picareta": "PIC",
            "teia": "TEIA",
            "faca": "FACA",
        }
        nome_txt = nomes_armas.get(tipo_arma, "SOCO")
        w_slot = self.fonte_pequena.size(f"[{nome_txt}]")[0] + 4

        txt_fid, _ = self._obter_rotulo_fake_id(player)
        w_fid = self.fonte_pequena.size(txt_fid)[0] + 4

        w_sup = 0
        energia_sup = float(getattr(player, "energia_supremo", 0.0))
        if getattr(player, "fase_atual", 1) != 0 and energia_sup > 0.0:
            pronto_sup = energia_sup >= 100.0
            txt_sup = f"[{self.rotulo_acao('supremo')}: OK]" if pronto_sup else f"[{int(energia_sup)}%]"
            w_sup = self.fonte_pequena.size(txt_sup)[0] + 4 + 3

        return w_slot + 3 + w_fid + w_sup

    def obter_rect_evento_arena(self, evento: dict | None, timer: int = 0) -> pygame.Rect:
        """Retorna o retângulo posicional do chip de Evento de Arena no canto superior direito."""
        if not evento or timer <= 0:
            return pygame.Rect(0, 0, 0, 0)
        nome_ev = str(evento.get("nome", "ANOMALIA"))
        txt_badge = f"[EVENTO: {nome_ev}]"
        larg_txt = self.fonte_pequena.size(txt_badge)[0]
        w_b = max(136, min(200, larg_txt + 16))
        h_b = 14
        bx = LARGURA - w_b - 8
        by = 24
        return pygame.Rect(bx, by, w_b, h_b)

    def desenhar_evento_arena_hud(
        self,
        surface: pygame.Surface,
        evento: dict | None,
        timer: int = 0,
        tick: int = 0,
    ) -> None:
        """
        Renderiza o chip Cyber-Glass de Evento / Anomalia Dimensional de Arena (CCGS /team-level + /team-ui).
        Exibido no canto superior direito abaixo do contador de Horda/Kills (640x360), fino e sem colisões.
        """
        if not evento or timer <= 0:
            return

        r_ev = self.obter_rect_evento_arena(evento, timer)
        bx, by, w_b, h_b = r_ev.x, r_ev.y, r_ev.width, r_ev.height

        nome_ev = str(evento.get("nome", "ANOMALIA DIMENSIONAL"))
        cor_ev = tuple(evento.get("cor", (0, 235, 255)))
        txt_badge = f"[EVENTO: {nome_ev}]"

        surf_b = self._cache_chip_evento.get((w_b, h_b))
        if surf_b is None:
            surf_b = pygame.Surface((w_b, h_b), pygame.SRCALPHA)
            self._cache_chip_evento[(w_b, h_b)] = surf_b
        else:
            surf_b.fill((0, 0, 0, 0))
        pygame.draw.rect(surf_b, (12, 16, 28, 225), (0, 0, w_b, h_b), border_radius=3)
        cor_borda = cor_ev if (tick // 10) % 2 == 0 else (255, 255, 255)
        pygame.draw.rect(surf_b, (*cor_borda[:3], 235), (0, 0, w_b, h_b), 1, border_radius=3)

        # Barra de progresso sutil na base do chip
        pct = max(0.0, min(1.0, timer / 480.0))
        w_prog = int((w_b - 4) * pct)
        if w_prog > 0:
            pygame.draw.rect(surf_b, (*cor_ev[:3], 190), (2, h_b - 2, w_prog, 2), border_radius=1)

        surface.blit(surf_b, (bx, by))
        # LED piscante de alerta tático
        led_cor = (255, 230, 80) if (tick // 8) % 2 == 0 else cor_ev
        pygame.draw.circle(surface, led_cor, (bx + 6, by + h_b // 2), 2)
        self._texto(
            surface,
            txt_badge,
            self.fonte_pequena,
            cor_ev,
            midleft=(bx + 12, by + h_b // 2),
            sombra=False,
        )

    def desenhar_vs_campeao(
        self,
        surface: pygame.Surface,
        boss: Any,
        fase_id: int = 1,
        timer: int = 0,
        duracao_total: int = 110,
        tick: int = 0,
    ) -> None:
        """
        Banner Arcade de Confronto Pré-Combate ('VS Splash Card' — CCGS /team-ui + /team-combat):
        Exibe McLovin vs Campeão Alfa da Horda 3 (ou Shadow McLovin na Fase 11) com retrato animado em 4 quadros.
        """
        if timer <= 0 or boss is None:
            return

        import codec
        dados_c = codec.CONFRONTOS_CAMPEOES.get(fase_id, {})
        cor_tema = dados_c.get("cor_tema", (255, 195, 40))
        nome_c = getattr(boss, "nome_campeao", "") or dados_c.get("nome_campeao", "CAMPEÃO ALFA")
        sub_c = getattr(boss, "subtitulo_campeao", "") or dados_c.get("subtitulo", "Ameaça Dimensional")
        sp_path = getattr(boss, "sprite_path", None) or dados_c.get("sprite")

        # Animação de slide/fade nos extremos do timer
        if timer > duracao_total - 12:
            prog_in = (duracao_total - timer) / 12.0
            alfa = int(245 * max(0.1, min(1.0, prog_in)))
        elif timer < 15:
            alfa = int(245 * max(0.1, min(1.0, timer / 15.0)))
        else:
            alfa = 245

        w_b, h_b = 436, 54
        bx = (LARGURA - w_b) // 2
        by = 92
        surf_vs = getattr(self, "_surf_vs_banner", None)
        if surf_vs is None or surf_vs.get_size() != (w_b, h_b):
            surf_vs = pygame.Surface((w_b, h_b), pygame.SRCALPHA)
            self._surf_vs_banner = surf_vs
        else:
            surf_vs.fill((0, 0, 0, 0))
        pygame.draw.rect(surf_vs, (10, 14, 24, alfa), (0, 0, w_b, h_b), border_radius=6)

        # Faixas diagonais de velocidade estilo Street Fighter / Scott Pilgrim
        for lx in range(-40, w_b + 40, 28):
            offset_l = (tick * 3) % 28
            x1 = lx + offset_l
            pygame.draw.line(surf_vs, (cor_tema[0] // 4, cor_tema[1] // 4, cor_tema[2] // 4, alfa // 2), (x1, 2), (x1 - 18, h_b - 2), 2)

        pygame.draw.rect(surf_vs, (*cor_tema, alfa), (0, 0, w_b, h_b), 2, border_radius=6)
        pygame.draw.rect(surf_vs, (255, 255, 255, min(130, alfa)), (2, 2, w_b - 4, h_b - 4), 1, border_radius=5)
        surface.blit(surf_vs, (bx, by))

        # Lado Esquerdo: McLovin
        mold_mc = pygame.Rect(bx + 8, by + 9, 36, 36)
        pygame.draw.rect(surface, (14, 20, 34), mold_mc, border_radius=4)
        pygame.draw.rect(surface, AMARELO, mold_mc, 1, border_radius=4)
        if getattr(self, "retrato_mclovin", None) is not None:
            ret_mc = getattr(self, "_retrato_mclovin_32", None)
            if ret_mc is None:
                ret_mc = pygame.transform.scale(self.retrato_mclovin, (32, 32))
                self._retrato_mclovin_32 = ret_mc
            surface.blit(ret_mc, (mold_mc.x + 2, mold_mc.y + 2))
        self._texto(surface, "McLOVIN", self.fonte_hud_bold, AMARELO, topleft=(mold_mc.right + 6, by + 11))
        self._texto(surface, "25 ANOS [HI]", self.fonte_pequena, self.cor_ciano, topleft=(mold_mc.right + 6, by + 26))

        # Centro: Emblema VS faiscante
        cx_vs = bx + 158
        cy_vs = by + h_b // 2
        r_vs = pygame.Rect(cx_vs - 16, cy_vs - 11, 32, 22)
        pygame.draw.rect(surface, (35, 18, 12), r_vs, border_radius=4)
        pygame.draw.rect(surface, AMARELO if (tick // 6) % 2 == 0 else BRANCO, r_vs, 1, border_radius=4)
        self._texto(surface, "VS", self.fonte_grande, AMARELO, center=r_vs.center)

        # Lado Direito: Retrato Animado 4Q do Campeão + Nome e Subtítulo
        mold_in = pygame.Rect(bx + w_b - 44, by + 9, 36, 36)
        pygame.draw.rect(surface, (16, 14, 28), mold_in, border_radius=4)
        pygame.draw.rect(surface, cor_tema, mold_in, 1, border_radius=4)

        desenhou_ret_ini = False
        if getattr(boss, "tipo", "") == "shadow_mclovin" and getattr(self, "retrato_shadow_mclovin", None) is not None:
            ret_sh = getattr(self, "_retrato_shadow_32", None)
            if ret_sh is None:
                ret_sh = pygame.transform.scale(self.retrato_shadow_mclovin, (32, 32))
                self._retrato_shadow_32 = ret_sh
            surface.blit(ret_sh, (mold_in.x + 2, mold_in.y + 2))
            desenhou_ret_ini = True
        elif sp_path:
            frames_vs = self._obter_frames_walk_bestiario(sp_path, altura=30)
            if frames_vs:
                sp_vs = frames_vs[(tick // 7) % len(frames_vs)]
                surface.blit(sp_vs, (mold_in.centerx - sp_vs.get_width() // 2, mold_in.centery - sp_vs.get_height() // 2))
                desenhou_ret_ini = True
        if not desenhou_ret_ini:
            self._texto(surface, "!", self.fonte_grande, cor_tema, center=mold_in.center)

        tag_topo = "[CHEFE FINAL MULTIVERSAL]" if fase_id == 11 else f"[HORDA 3/3 • CAMPEÃO DIMENSÃO {fase_id:02d}]"
        self._texto(surface, tag_topo, self.fonte_pequena, cor_tema, topright=(mold_in.left - 8, by + 6))
        self._texto(surface, nome_c, self.fonte_hud_bold, BRANCO, topright=(mold_in.left - 8, by + 19))
        self._texto(surface, sub_c, self.fonte_pequena, (205, 220, 240), topright=(mold_in.left - 8, by + 33))

    def desenhar_boss_hud(self, surface: pygame.Surface, boss: Any, tick: int = 0) -> None:
        """Barra de vida universal de Chefe Final (Shadow McLovin) e Campeões Alfa da Horda 3."""
        if not getattr(boss, "ativo", True):
            return
        eh_shadow = getattr(boss, "tipo", "") == "shadow_mclovin"
        largura_barra = 264
        altura_barra = 10
        x = (LARGURA - largura_barra) // 2 + 18
        y = ALTURA - 18

        enfraquecido = getattr(boss, "timer_enfraquecido", 0) > 0
        escudo_ativo = bool(getattr(boss, "escudo_boss_ativo", False) and getattr(boss, "escudo_ativo", True))
        vida = max(0, int(getattr(boss, "vida", 0)))
        vida_max = max(1, int(getattr(boss, "vida_max", 1)))
        vida_ghost = max(float(vida), float(getattr(boss, "vida_ghost", vida)))
        proporcao = min(1.0, max(0.0, vida / vida_max))
        prop_ghost = min(1.0, max(0.0, vida_ghost / vida_max))
        em_furia = eh_shadow and proporcao <= 0.5 and not escudo_ativo

        cor_borda_ret = (255, 215, 0) if enfraquecido else ((255, 60, 120) if em_furia else ((180, 50, 255) if eh_shadow else (255, 180, 40)))

        # Moldura de Retrato (32x32) com Walk Cycle 4Q ao vivo ou Retrato do Chefe
        mold_b = pygame.Rect(x - 38, y - 16, 32, 32)
        pygame.draw.rect(surface, (14, 12, 24), mold_b, border_radius=4)
        pygame.draw.rect(surface, cor_borda_ret, mold_b, 1, border_radius=4)

        if eh_shadow and getattr(self, "retrato_shadow_mclovin", None) is not None:
            ret_b = getattr(self, "_retrato_shadow_28", None)
            if ret_b is None:
                ret_b = pygame.transform.smoothscale(self.retrato_shadow_mclovin, (28, 28)) if self.retrato_shadow_mclovin.get_size() != (28, 28) else self.retrato_shadow_mclovin
                self._retrato_shadow_28 = ret_b
            surface.blit(ret_b, (mold_b.x + 2, mold_b.y + 2))
        else:
            sp_path = getattr(boss, "sprite_path", None)
            frames_b = self._obter_frames_walk_bestiario(sp_path, altura=26) if sp_path else []
            if frames_b:
                sp_b = frames_b[(tick // 8) % len(frames_b)]
                surface.blit(sp_b, (mold_b.centerx - sp_b.get_width() // 2, mold_b.centery - sp_b.get_height() // 2))

        if enfraquecido:
            cor_fill = (255, 215, 0)
            cor_linha = (255, 255, 180)
        elif eh_shadow:
            cor_fill = (235, 45, 110) if em_furia else (148, 0, 211)
            cor_linha = (255, 150, 190) if em_furia else (218, 112, 214)
        else:
            cor_fill = self.cor_vermelho if proporcao > 0.3 else (255, 140, 30)
            cor_linha = (255, 180, 160)

        # Calha + Ghost Bar + Vida Ativa
        r_calha = pygame.Rect(x, y, largura_barra, altura_barra)
        pygame.draw.rect(surface, (22, 10, 24), r_calha, border_radius=3)
        w_ghost = round((largura_barra - 2) * prop_ghost)
        if w_ghost > 0:
            pygame.draw.rect(surface, (235, 145, 45), (x + 1, y + 1, w_ghost, altura_barra - 2), border_radius=2)
        preenchido = round((largura_barra - 2) * proporcao)
        if preenchido > 0:
            pygame.draw.rect(surface, cor_fill, (x + 1, y + 1, preenchido, altura_barra - 2), border_radius=2)
            pygame.draw.line(surface, cor_linha, (x + 1, y + 1), (x + preenchido, y + 1))
        pygame.draw.rect(surface, (235, 240, 255), r_calha, 1, border_radius=3)

        nome = getattr(boss, "nome_campeao", "") or getattr(boss, "tipo", "CHEFE").replace("_", " ").upper()
        sub = getattr(boss, "subtitulo_campeao", "")
        if escudo_ativo:
            texto_status = " [BARREIRA ATIVA]"
            cor_txt = (0, 230, 255)
        elif enfraquecido:
            texto_status = " [ENFRAQUECIDO! ATAQUE AGORA!]"
            cor_txt = (255, 235, 60)
        elif em_furia:
            texto_status = " [FÚRIA 2ª FASE!]"
            cor_txt = (255, 110, 150)
        elif sub:
            texto_status = f" • {sub}"
            cor_txt = (255, 220, 120) if not eh_shadow else (240, 200, 255)
        else:
            texto_status = ""
            cor_txt = (240, 200, 255)

        self._texto(surface, f"{nome} ({vida}/{vida_max}){texto_status}", self.fonte_pequena, cor_txt,
                    bottomleft=(x, y - 2))

    def desenhar_cena_final(
        self,
        surface: pygame.Surface,
        fala: dict,
        indice: int,
        total: int,
        tick: int,
        chars_visiveis: int = -1,
        *,
        mascotes: list[str] | None = None,
        idioma: str | None = None,
        transicao_ato_timer: int = 0,
    ) -> None:
        """
        Cena Final Cinematografica em 3 Atos (640x360):
        Ato 1 (Falas 0..2): Vacuo Multiversal Cosmico, dissipacao de Shadow McLovin e recuperacao do Fake ID.
        Ato 2 (Falas 3..19): Sala dos Criadores na UNIESP (Ciencia da Computacao 2026) e despedida no portal.
        Ato 3 (Falas 20+): Retorno definitivo pelo portal e epilogo comemorativo.
        Zero alocacoes por frame apos inicializacao da UI.
        """
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        ato = 1 if indice <= 2 else (2 if indice <= 19 else 3)
        locutor_bruto = str(fala.get("locutor", ""))
        texto_atual = str(fala.get("texto", ""))
        cor_locutor = fala.get("cor", AMARELO)
        loc_low = locutor_bruto.lower()
        falando_danilo = "danilo" in loc_low
        falando_gabriel = "gabriel" in loc_low
        falando_joao = ("joão" in loc_low) or ("joao" in loc_low)
        falando_shadow = "shadow" in loc_low
        falando_mclovin = ("mclovin" in loc_low) and not falando_shadow
        falando_estranho = ("estranho" in loc_low) or ("strange" in loc_low) or ("doutor" in loc_low) or ("doctor" in loc_low)

        if falando_shadow:
            locutor_exibir = self._t_seguro("cena_final_loc_shadow", "Shadow McLovin", "Shadow McLovin", idioma=lang)
        elif falando_mclovin:
            locutor_exibir = self._t_seguro("cena_final_loc_mclovin", "McLovin", "McLovin", idioma=lang)
        elif falando_estranho:
            locutor_exibir = self._t_seguro("cena_final_loc_estranho", "Dr. Estranho", "Dr. Strange", idioma=lang)
        elif falando_danilo:
            locutor_exibir = self._t_seguro("cena_final_loc_danilo", "Danilo", "Danilo", idioma=lang)
        elif falando_gabriel:
            locutor_exibir = self._t_seguro("cena_final_loc_gabriel", "Gabriel", "Gabriel", idioma=lang)
        elif falando_joao:
            locutor_exibir = self._t_seguro("cena_final_loc_joao", "João", "João", idioma=lang)
        else:
            locutor_exibir = self._t_seguro("cena_final_loc_narrador", "Narrador", "Narrator", idioma=lang)

        lista_mascotes = (
            list(mascotes)
            if mascotes is not None
            else [
                "Mascote do Freddy",
                "Mascote do Tails",
                "Mascote do Woody",
                "Mascote de Dinossauro",
            ]
        )

        # ==================================================================
        # ATO 1: VACUO COSMICO MULTIVERSAL (Falas 0..2)
        # ==================================================================
        if ato == 1:
            tem_bg_vacuo = (getattr(self, "bg_cena_vacuo", None) is not None)
            if tem_bg_vacuo:
                surface.blit(self.bg_cena_vacuo, (0, 0))
            else:
                surface.fill((10, 10, 24))
                for i_est in range(40):
                    ex = (i_est * 47 + 13) % LARGURA
                    ey = (i_est * 31 + 7) % 180
                    brilho_e = 180 + int(math.sin(tick * 0.1 + i_est) * 60)
                    surface.set_at((ex, ey), (brilho_e, brilho_e, 255))
                for gy in range(180, ALTURA, 16):
                    pygame.draw.line(surface, (80, 20, 140), (0, gy), (LARGURA, gy), 1)
                for gx in range(-80, LARGURA + 80, 40):
                    dest_x = 320 + (gx - 320) * 2.2
                    pygame.draw.line(surface, (60, 20, 110), (gx, 180), (dest_x, ALTURA), 1)
                pygame.draw.line(surface, (0, 220, 255), (0, 180), (LARGURA, 180), 2)

            # Fenda cosmica central cicatrizando gradualmente (fenda vertical fina e luminosa)
            fenda_cx = 310
            fenda_cy = 96
            larg_fenda = max(2, 12 - indice * 4)
            cor_fenda = (180, 50, 255) if (tick // 10) % 2 == 0 else (0, 220, 255)
            pygame.draw.ellipse(surface, cor_fenda, (fenda_cx - larg_fenda, fenda_cy - 34, larg_fenda * 2, 68), 2)
            pygame.draw.ellipse(surface, (255, 255, 255), (fenda_cx - max(1, larg_fenda // 2), fenda_cy - 22, max(2, larg_fenda), 44))

            for i_p in range(12):
                ang_p = (tick * 0.07 + i_p * (math.tau / 12))
                raio_p = 14 + larg_fenda + int(math.sin(tick * 0.15 + i_p) * 5)
                px = fenda_cx + int(math.cos(ang_p) * raio_p)
                py = fenda_cy + int(math.sin(ang_p) * raio_p * 0.6)
                surface.set_at((px, py), (255, 220, 100) if i_p % 2 == 0 else (0, 240, 255))

            # Portal mistico integrado ao fundo (sem carimbar sprite_portal_estranho por cima do JPG)
            portal_cx, portal_cy = 505, 110
            if not tem_bg_vacuo and getattr(self, "_cache_portal_estranho_rot", None):
                ang_step = (int(tick * 2.2) // 15 * 15) % 360
                img_rot = self._cache_portal_estranho_rot.get(ang_step)
                if img_rot is not None:
                    surface.blit(img_rot, img_rot.get_rect(center=(portal_cx, portal_cy)))
            for i_sp in range(14):
                ang_sp = tick * 0.08 + i_sp * (math.tau / 14)
                r_sp = 34 + int(math.sin(tick * 0.16 + i_sp) * 4)
                spx = max(0, min(LARGURA - 1, portal_cx + int(math.cos(ang_sp) * r_sp)))
                spy = max(0, min(ALTURA - 1, portal_cy + int(math.sin(ang_sp) * r_sp * 0.85)))
                surface.set_at((spx, spy), (255, 225, 90) if i_sp % 2 == 0 else (0, 235, 255))

            # Beat visual de dissipacao do Shadow McLovin e recuperacao do Fake ID dourado (indice == 0)
            if indice == 0:
                sh_x = 278 + int(math.sin(tick * 0.6) * 2)
                for gl_i in range(4):
                    gy_gl = 152 + gl_i * 10
                    gw_gl = 18 - ((tick // 4 + gl_i * 3) % 10)
                    cor_gl = (175, 65, 245) if (tick // 5 + gl_i) % 2 == 0 else (0, 225, 255)
                    pygame.draw.line(surface, cor_gl, (sh_x - gw_gl // 2, gy_gl), (sh_x + gw_gl // 2, gy_gl), 2)
                card_x = 232 - min(42, tick // 3)
                card_y = 172 - int(abs(math.sin(tick * 0.12)) * 8)
                pygame.draw.rect(surface, (255, 215, 45), (card_x - 8, card_y - 5, 16, 10), border_radius=2)
                pygame.draw.rect(surface, (255, 250, 180), (card_x - 8, card_y - 5, 16, 10), 1, border_radius=2)
                pygame.draw.rect(surface, (45, 145, 225), (card_x - 6, card_y - 3, 4, 5))
                pygame.draw.line(surface, (40, 25, 10), (card_x, card_y - 2), (card_x + 5, card_y - 2), 1)
                pygame.draw.line(surface, (40, 25, 10), (card_x, card_y + 1), (card_x + 4, card_y + 1), 1)

            # Dr. Estranho ao lado do portal (pes no chao Y=196)
            cx_doc = 442
            y_doc = 148
            pygame.draw.ellipse(surface, (20, 10, 30), (cx_doc - 15, 193, 30, 6))
            if falando_estranho:
                pygame.draw.ellipse(surface, (255, 110, 110), (cx_doc - 17, 192, 34, 8), 1)
                seta_dy = y_doc - 20 + int(math.sin(tick * 0.25) * 2)
                pygame.draw.polygon(surface, (255, 110, 110), [(cx_doc, seta_dy + 4), (cx_doc - 4, seta_dy), (cx_doc + 4, seta_dy)])
            if getattr(self, "sprite_dr_estranho_final", None) is not None:
                surface.blit(self.sprite_dr_estranho_final, (cx_doc - self.sprite_dr_estranho_final.get_width() // 2, y_doc))
            else:
                pygame.draw.rect(surface, (190, 35, 35), (cx_doc - 11, y_doc + 8, 22, 38))
                pygame.draw.rect(surface, (240, 210, 175), (cx_doc - 7, y_doc - 2, 14, 12))
            cor_olho = (40, 255, 160) if (tick // 10) % 2 == 0 else (0, 210, 240)
            pygame.draw.circle(surface, cor_olho, (cx_doc - 1, y_doc + 18), 3)
            nome_doc = self._t_seguro("cena_final_loc_estranho", "Dr. Estranho", "Dr. Strange", idioma=lang)
            self._texto(surface, nome_doc, self.fonte_hud_bold, (255, 120, 120), center=(cx_doc, y_doc - 12))

            # McLovin a esquerda com o Fake ID recuperado (pes no chao Y=196)
            cx_mc = 160
            y_mc = 148 + int(math.sin(tick * 0.12) * 2)
            pygame.draw.ellipse(surface, (20, 10, 30), (cx_mc - 15, 193, 30, 6))
            if falando_mclovin:
                pygame.draw.ellipse(surface, AMARELO, (cx_mc - 17, 192, 34, 8), 1)
                seta_y = y_mc - 20 + int(math.sin(tick * 0.25) * 2)
                pygame.draw.polygon(surface, AMARELO, [(cx_mc, seta_y + 4), (cx_mc - 4, seta_y), (cx_mc + 4, seta_y)])
            if getattr(self, "sprite_mclovin_final", None) is not None:
                surface.blit(self.sprite_mclovin_final, (cx_mc - self.sprite_mclovin_final.get_width() // 2, y_mc))
            else:
                pygame.draw.rect(surface, (36, 112, 130), (cx_mc - 10, y_mc + 12, 20, 32))
                pygame.draw.rect(surface, (240, 210, 175), (cx_mc - 7, y_mc, 14, 12))
            if indice >= 1:
                pygame.draw.rect(surface, (255, 220, 60), (cx_mc + 10, y_mc + 24, 9, 6))
            self._texto(surface, "McLovin", self.fonte_hud_bold, AMARELO, center=(cx_mc, y_mc - 12))

        # ==================================================================
        # ATO 2: LABORATORIO DE CC DA UNIESP 2026 (Falas 3..19)
        # ==================================================================
        elif ato == 2:
            tem_bg_uniesp = (getattr(self, "bg_cena_uniesp", None) is not None)
            if tem_bg_uniesp:
                surface.blit(self.bg_cena_uniesp, (0, 0))
            else:
                # Fallback procedural completo apenas quando JPG estiver ausente
                surface.fill((14, 16, 26))
                pygame.draw.rect(surface, (26, 30, 44), (0, 0, LARGURA, 180))
                pygame.draw.rect(surface, (42, 36, 32), (0, 176, LARGURA, 4))
                quadro = pygame.Rect(114, 10, 416, 52)
                pygame.draw.rect(surface, (222, 226, 232), quadro)
                pygame.draw.rect(surface, (110, 120, 135), quadro, 1)
                self._texto(surface, "UNIESP - CIENCIA DA COMPUTACAO 2026", self.fonte_hud_bold, (25, 40, 75),
                            topleft=(quadro.x + 22, quadro.y + 6), sombra=False)
                self._texto(surface, "SISTEMAS OPERACIONAIS - PROF. RAVEL VASCONCELOS", self.fonte_hud_bold, (35, 120, 55),
                            topleft=(quadro.x + 22, quadro.y + 20), sombra=False)
                pygame.draw.rect(surface, (48, 42, 38), (0, 180, LARGURA, ALTURA - 180))
                tapete = pygame.Rect(110, 150, 420, 52)
                pygame.draw.rect(surface, (28, 34, 52), tapete)
                pygame.draw.rect(surface, (0, 180, 220), tapete, 1)

            # Pequenos props no chao ao lado do Dr. Estranho (sem cobrir lousa nem tapetes)
            px_mesa, py_mesa = 498, 200
            pygame.draw.ellipse(surface, (16, 12, 10), (px_mesa - 15, py_mesa + 3, 30, 6))
            pygame.draw.rect(surface, (215, 175, 130), (px_mesa - 12, py_mesa - 8, 24, 12))
            pygame.draw.rect(surface, (165, 125, 85), (px_mesa - 12, py_mesa - 8, 24, 12), 1)
            pygame.draw.ellipse(surface, (245, 195, 60), (px_mesa - 9, py_mesa - 6, 18, 8))
            for dx_p, dy_p in ((-4, -3), (0, -4), (4, -2), (-2, -1), (2, -1)):
                pygame.draw.circle(surface, (195, 40, 35), (px_mesa + dx_p, py_mesa + dy_p), 1)
            fum_p_y = (tick % 16)
            pygame.draw.circle(surface, (235, 240, 250), (px_mesa, py_mesa - 11 - fum_p_y), 2)
            # Caneca de cafe do Danilo no piso
            pygame.draw.rect(surface, (215, 160, 95), (334, 201, 7, 6))
            pygame.draw.rect(surface, (160, 110, 60), (341, 202, 2, 4), 1)
            pygame.draw.rect(surface, (90, 50, 25), (335, 202, 5, 2))
            pygame.draw.circle(surface, (230, 235, 245), (337, 197 - ((tick + 5) % 14)), 1)

            # Os 3 Criadores alinhados em escala 2x consistente (pes em Y=210, abaixo da lousa)
            devs_info = [
                ("GABRIEL", (100, 190, 255), 204, getattr(self, "sprite_gabriel", None), falando_gabriel),
                ("DANILO", (255, 160, 80), 316, getattr(self, "sprite_danilo", None), falando_danilo),
                ("JOÃO", (120, 230, 130), 426, getattr(self, "sprite_joao", None), falando_joao),
            ]
            y_dev = 166
            for nome_dev, cor_dev, cx_dev, spr_dev, falando_dev in devs_info:
                if falando_dev:
                    pygame.draw.ellipse(surface, cor_dev, (cx_dev - 16, 206, 32, 8), 1)
                    seta_dy = y_dev - 22 + int(math.sin(tick * 0.25) * 2)
                    pygame.draw.polygon(surface, AMARELO, [(cx_dev, seta_dy + 4), (cx_dev - 4, seta_dy), (cx_dev + 4, seta_dy)])
                else:
                    pygame.draw.ellipse(surface, (16, 14, 18), (cx_dev - 14, 207, 28, 6))

                if spr_dev is not None:
                    surface.blit(spr_dev, (cx_dev - spr_dev.get_width() // 2, y_dev))
                else:
                    pygame.draw.rect(surface, cor_dev, (cx_dev - 9, y_dev + 14, 18, 28))
                    pygame.draw.rect(surface, (240, 205, 175), (cx_dev - 7, y_dev + 2, 14, 12))

                if indice == 19:
                    m_ox = int((tick // 7 + cx_dev) % 2) * 2
                    pygame.draw.circle(surface, (240, 205, 175), (cx_dev + 11 + m_ox, y_dev + 10), 3)
                elif falando_dev:
                    if nome_dev == "DANILO":
                        pygame.draw.rect(surface, (215, 160, 95), (cx_dev + 11, y_dev + 12, 6, 6))
                    elif nome_dev == "GABRIEL":
                        br_ox = int((tick // 8) % 2) * 2
                        pygame.draw.circle(surface, (240, 205, 175), (cx_dev + 13 + br_ox, y_dev + 10), 3)
                    else:
                        pygame.draw.rect(surface, (255, 230, 80), (cx_dev - 14, y_dev + 14, 5, 7))

                cor_lbl = AMARELO if falando_dev else cor_dev
                pill_dev = pygame.Rect(cx_dev - 24, y_dev - 15, 48, 12)
                pygame.draw.rect(surface, (12, 16, 28), pill_dev, border_radius=3)
                pygame.draw.rect(surface, cor_lbl, pill_dev, 1, border_radius=3)
                self._texto(surface, nome_dev, self.fonte_pequena, cor_lbl, center=pill_dev.center, sombra=False)

            # Fenda de entrada na chegada ao Lab (indice == 3)
            if indice == 3:
                pygame.draw.ellipse(surface, (0, 225, 255), (56, 148, 36, 64), 2)
                pygame.draw.ellipse(surface, (255, 195, 75), (62, 154, 24, 52), 1)
                for i_ent in range(10):
                    ang_e = tick * 0.14 + i_ent * (math.tau / 10)
                    ex = 74 + int(math.cos(ang_e) * 22)
                    ey = 180 + int(math.sin(ang_e) * 32)
                    surface.set_at((ex, ey), (0, 240, 255) if i_ent % 2 == 0 else (255, 220, 90))

            # Mascotes desbloqueados acompanhando McLovin (visiveis a partir da fala 10 ou quando mencionados)
            if indice >= 10 and getattr(self, "_sprites_mascotes_cena_final", None):
                pulo_masc = 3 if indice in (10, 16) else 1
                pos_masc = [(38, 186), (62, 194), (124, 192), (146, 184)]
                for idx_m, m_chave in enumerate(lista_mascotes[:4]):
                    sp_m = self._sprites_mascotes_cena_final.get(m_chave)
                    if sp_m is not None:
                        mx, my = pos_masc[idx_m]
                        dy_m = int(math.sin(tick * 0.18 + idx_m * 1.4) * pulo_masc)
                        pygame.draw.ellipse(surface, (16, 14, 18), (mx - 8, my + 12, 16, 4))
                        surface.blit(sp_m, (mx - sp_m.get_width() // 2, my - sp_m.get_height() // 2 + dy_m))

            # Portal de partida no Lab na fala 19 ("Acho que ele nao gostou muito do nosso jogo...")
            if indice == 19:
                portal_cx, portal_cy = 556, 148
                if getattr(self, "_cache_portal_estranho_rot", None):
                    ang_step = (int(tick * 3.5) // 15 * 15) % 360
                    img_rot = self._cache_portal_estranho_rot.get(ang_step)
                    if img_rot is not None:
                        surface.blit(img_rot, img_rot.get_rect(center=(portal_cx, portal_cy)))
                for i_suc in range(18):
                    ang_suc = tick * 0.14 + i_suc * (math.tau / 18)
                    dist_suc = max(6, 48 - ((tick * 2 + i_suc * 4) % 48))
                    sx = max(0, min(LARGURA - 1, portal_cx + int(math.cos(ang_suc) * dist_suc)))
                    sy = max(0, min(ALTURA - 1, portal_cy + int(math.sin(ang_suc) * dist_suc * 0.75)))
                    surface.set_at((sx, sy), (255, 220, 80) if i_suc % 2 == 0 else (0, 230, 255))

                sug_mc_x = portal_cx - 26 + int(math.sin(tick * 0.25) * 6)
                sug_mc_y = portal_cy + 14 + int(math.cos(tick * 0.25) * 4)
                spr_peq = getattr(self, "_sprite_mclovin_final_portal", None) or getattr(self, "sprite_mclovin_final", None)
                if spr_peq is not None:
                    surface.blit(spr_peq, (sug_mc_x - spr_peq.get_width() // 2, sug_mc_y - spr_peq.get_height() // 2))
                else:
                    pygame.draw.rect(surface, (36, 112, 130), (sug_mc_x - 8, sug_mc_y - 12, 16, 24))
                txt_adeus = self._t_seguro("cena_final_adeus", "ADEUS!", "FAREWELL!", idioma=lang)
                self._texto(surface, txt_adeus, self.fonte_hud_bold, AMARELO, center=(sug_mc_x, sug_mc_y - 24))
            else:
                # McLovin a esquerda no Lab (pes em Y=206)
                cx_mc = 92
                y_mc = 158
                tremor_mc = int(math.sin(tick * 0.8) * 1.5) if falando_mclovin else 0
                pygame.draw.ellipse(surface, (16, 14, 18), (cx_mc - 15, 203, 30, 6))
                if falando_mclovin:
                    pygame.draw.ellipse(surface, AMARELO, (cx_mc - 17, 202, 34, 8), 1)
                    seta_mc_y = y_mc - 22 + int(math.sin(tick * 0.25) * 2)
                    pygame.draw.polygon(surface, AMARELO, [(cx_mc, seta_mc_y + 4), (cx_mc - 4, seta_mc_y), (cx_mc + 4, seta_mc_y)])
                if getattr(self, "sprite_mclovin_final", None) is not None:
                    surface.blit(self.sprite_mclovin_final, (cx_mc - self.sprite_mclovin_final.get_width() // 2 + tremor_mc, y_mc))
                else:
                    pygame.draw.rect(surface, (36, 112, 130), (cx_mc - 10 + tremor_mc, y_mc + 14, 20, 32))
                    pygame.draw.rect(surface, (240, 210, 175), (cx_mc - 7 + tremor_mc, y_mc, 14, 12))
                txt_low = texto_atual.lower()
                if falando_mclovin and any(k in txt_low for k in ("pistola", "arma", "software", "gun", "firearm", "pistol")):
                    bx, by = cx_mc + 16, y_mc - 4
                    pygame.draw.rect(surface, (245, 245, 250), (bx - 8, by - 8, 20, 14), border_radius=3)
                    pygame.draw.rect(surface, (20, 20, 25), (bx - 8, by - 8, 20, 14), 1, border_radius=3)
                    self._texto(surface, "!?", self.fonte_hud_bold, (215, 30, 30), center=(bx + 2, by - 1), sombra=False)
                self._texto(surface, "McLovin", self.fonte_pequena, AMARELO, center=(cx_mc, y_mc - 8))

                # Dr. Estranho a direita no Lab (pes em Y=206)
                cx_doc = 548
                y_doc = 158
                pygame.draw.ellipse(surface, (16, 14, 18), (cx_doc - 15, 203, 30, 6))
                if falando_estranho:
                    pygame.draw.ellipse(surface, (255, 110, 110), (cx_doc - 17, 202, 34, 8), 1)
                    seta_doc_y = y_doc - 22 + int(math.sin(tick * 0.25) * 2)
                    pygame.draw.polygon(surface, (255, 110, 110), [(cx_doc, seta_doc_y + 4), (cx_doc - 4, seta_doc_y), (cx_doc + 4, seta_doc_y)])
                if getattr(self, "sprite_dr_estranho_final", None) is not None:
                    surface.blit(self.sprite_dr_estranho_final, (cx_doc - self.sprite_dr_estranho_final.get_width() // 2, y_doc))
                else:
                    pygame.draw.rect(surface, (190, 35, 35), (cx_doc - 11, y_doc + 8, 22, 38))
                    pygame.draw.rect(surface, (240, 210, 175), (cx_doc - 7, y_doc - 2, 14, 12))
                cor_olho = (40, 255, 160) if (tick // 10) % 2 == 0 else (0, 210, 240)
                pygame.draw.circle(surface, cor_olho, (cx_doc - 1, y_doc + 18), 4 if falando_estranho else 3)
                nome_doc = self._t_seguro("cena_final_loc_estranho", "Dr. Estranho", "Dr. Strange", idioma=lang)
                self._texto(surface, nome_doc, self.fonte_pequena, (255, 120, 120), center=(cx_doc, y_doc - 8))

        # ==================================================================
        # ATO 3: EPILOGO DO RETORNO & CONFETES (Fala 20+)
        # ==================================================================
        else:
            tem_bg_vacuo = (getattr(self, "bg_cena_vacuo", None) is not None)
            if tem_bg_vacuo:
                surface.blit(self.bg_cena_vacuo, (0, 0))
            else:
                surface.fill((10, 12, 24))
                for gy in range(180, ALTURA, 16):
                    pygame.draw.line(surface, (80, 20, 140), (0, gy), (LARGURA, gy), 1)
                for gx in range(-80, LARGURA + 80, 40):
                    dest_x = 320 + (gx - 320) * 2.2
                    pygame.draw.line(surface, (60, 20, 110), (gx, 180), (dest_x, ALTURA), 1)
                pygame.draw.line(surface, (0, 220, 255), (0, 180), (LARGURA, 180), 2)

            # Portal fechando suavemente a direita
            portal_cx, portal_cy = 505, 110
            raio_fechando = max(6, 26 - min(18, (tick % 120) // 6))
            pygame.draw.circle(surface, (255, 175, 45), (portal_cx, portal_cy), raio_fechando, 2)
            pygame.draw.circle(surface, (0, 225, 255), (portal_cx, portal_cy), max(2, raio_fechando - 5), 1)

            # McLovin vitorioso rumo a BR-230 com seu Fake ID e mascotes comemorando
            cx_mc = 196
            y_mc = 148 + int(math.sin(tick * 0.16) * 2)
            pygame.draw.ellipse(surface, (18, 14, 24), (cx_mc - 15, 195, 30, 6))
            if getattr(self, "sprite_mclovin_final", None) is not None:
                surface.blit(self.sprite_mclovin_final, (cx_mc - self.sprite_mclovin_final.get_width() // 2, y_mc))
            pygame.draw.rect(surface, (255, 220, 60), (cx_mc + 11, y_mc + 20, 10, 7))
            self._texto(surface, "McLovin", self.fonte_hud_bold, AMARELO, center=(cx_mc, y_mc - 12))

            if getattr(self, "_sprites_mascotes_cena_final", None):
                for idx_m, m_chave in enumerate(lista_mascotes[:4]):
                    sp_m = self._sprites_mascotes_cena_final.get(m_chave)
                    if sp_m is not None:
                        mx = 70 + idx_m * 26
                        my = 180 + int(math.sin(tick * 0.22 + idx_m) * 3)
                        surface.blit(sp_m, (mx - sp_m.get_width() // 2, my - sp_m.get_height() // 2))

            # Criadores celebrando ao fundo
            devs_tchau = [
                ("GABRIEL", (45, 115, 215), 312, getattr(self, "sprite_gabriel", None)),
                ("DANILO", (220, 110, 45), 362, getattr(self, "sprite_danilo", None)),
                ("JOÃO", (50, 175, 90), 412, getattr(self, "sprite_joao", None)),
            ]
            for d_nome, d_cor, d_x, d_spr in devs_tchau:
                pygame.draw.ellipse(surface, (18, 14, 24), (d_x - 13, 194, 26, 6))
                if d_spr is not None:
                    surface.blit(d_spr, (d_x - d_spr.get_width() // 2, 152))
                else:
                    pygame.draw.rect(surface, d_cor, (d_x - 9, 164, 18, 26))
                m_ox = int((tick // 7 + d_x) % 2) * 2
                pygame.draw.circle(surface, (240, 205, 175), (d_x + 11 + m_ox, 160), 3)
                self._texto(surface, d_nome, self.fonte_pequena, d_cor, center=(d_x, 140))

            # Chuva festiva de confetes multiversais
            cores_confete = [(255, 215, 0), (0, 230, 255), (255, 80, 140), (80, 240, 100), (255, 255, 255)]
            for i_conf in range(36):
                conf_x = (i_conf * 21 + (tick * (1 + i_conf % 2))) % (LARGURA - 2)
                conf_y = (i_conf * 13 + (tick * 2)) % 220
                cor_conf = cores_confete[i_conf % len(cores_confete)]
                surface.set_at((conf_x, conf_y), cor_conf)
                surface.set_at((conf_x + 1, conf_y), cor_conf)

        # Flash suave de transicao de portal entre Atos (zero-alloc)
        if transicao_ato_timer > 0 and getattr(self, "_surf_flash_cena_final", None) is not None:
            alpha_f = max(0, min(220, int((transicao_ato_timer / 24.0) * 220)))
            self._surf_flash_cena_final.set_alpha(alpha_f)
            surface.blit(self._surf_flash_cena_final, (0, 0))

        # ==================================================================
        # CAIXA DE DIALOGO CYBER-GLASS (r=8) COM SUPORTE A TYPEWRITER
        # ==================================================================
        caixa = pygame.Rect(20, 246, LARGURA - 40, 96)

        surf_vidro = getattr(self, "_surf_vidro_cena_final", None)
        if surf_vidro is not None:
            surf_vidro.fill((0, 0, 0, 0))
            pygame.draw.rect(surf_vidro, (10, 14, 24, 230), (0, 0, caixa.width, caixa.height), border_radius=8)
            cor_borda = (cor_locutor[0], cor_locutor[1], cor_locutor[2], 175)
            pygame.draw.rect(surf_vidro, cor_borda, (0, 0, caixa.width, caixa.height), 2, border_radius=8)
            pygame.draw.line(surf_vidro, (255, 255, 255, 45), (12, 2), (caixa.width - 12, 2), 1)
            surface.blit(surf_vidro, (caixa.x, caixa.y))

        larg_badge = max(64, len(locutor_exibir) * 8 + 18)
        badge_loc = pygame.Rect(caixa.x + 12, caixa.y + 6, min(180, larg_badge), 15)
        pygame.draw.rect(surface, (16, 22, 34), badge_loc, border_radius=4)
        pygame.draw.rect(surface, cor_locutor, badge_loc, 1, border_radius=4)
        self._texto(surface, locutor_exibir.upper(), self.fonte_hud_bold, cor_locutor, center=badge_loc.center)

        retrato_atual = None
        cor_moldura_ret = (255, 160, 80)
        if falando_danilo and getattr(self, "retrato_danilo", None) is not None:
            retrato_atual = self.retrato_danilo
            cor_moldura_ret = (255, 160, 80)
        elif falando_gabriel and getattr(self, "retrato_gabriel", None) is not None:
            retrato_atual = self.retrato_gabriel
            cor_moldura_ret = (45, 115, 215)
        elif falando_joao and getattr(self, "retrato_joao", None) is not None:
            retrato_atual = self.retrato_joao
            cor_moldura_ret = (50, 175, 90)
        elif falando_shadow and getattr(self, "retrato_shadow_mclovin", None) is not None:
            retrato_atual = self.retrato_shadow_mclovin
            cor_moldura_ret = (160, 32, 240)
        elif falando_mclovin:
            txt_panico = texto_atual.lower()
            em_panico = (
                fala.get("emocao") == "panico"
                or any(k in txt_panico for k in ("explodido", "jason", "exploded", "sliced"))
            )
            if em_panico and getattr(self, "retrato_mclovin_panico", None) is not None:
                retrato_atual = self.retrato_mclovin_panico
            elif getattr(self, "retrato_mclovin", None) is not None:
                retrato_atual = self.retrato_mclovin
            cor_moldura_ret = (241, 196, 15)
        elif falando_estranho and getattr(self, "retrato_dr_estranho", None) is not None:
            retrato_atual = self.retrato_dr_estranho
            cor_moldura_ret = (255, 110, 110)
        elif getattr(self, "_retrato_narrador_crest", None) is not None:
            retrato_atual = self._retrato_narrador_crest
            cor_moldura_ret = (0, 215, 245)

        if retrato_atual is not None:
            mold_ret = pygame.Rect(caixa.x + 10, caixa.y + 23, 68, 66)
            self._desenhar_moldura_pixel_art(
                surface,
                mold_ret,
                cor_primaria=cor_moldura_ret,
                cor_fundo=(14, 18, 30),
                cor_sombra=(6, 8, 14),
                borda_pixel=2,
            )
            cache_ret = getattr(self, "_cache_retratos_cena_final_64", None)
            if cache_ret is None:
                cache_ret = {}
                self._cache_retratos_cena_final_64 = cache_ret
            ret_scaled = cache_ret.get(id(retrato_atual))
            if ret_scaled is None:
                rw, rh = retrato_atual.get_size()
                if rw == 30 and rh == 30:
                    ret_scaled = pygame.transform.scale_by(retrato_atual, 2.0)
                elif rw != 64 or rh != 64:
                    ret_scaled = pygame.transform.smoothscale(retrato_atual, (64, 64))
                else:
                    ret_scaled = retrato_atual
                cache_ret[id(retrato_atual)] = ret_scaled
            surface.blit(ret_scaled, (mold_ret.x + 2, mold_ret.y + 1))
            rect_texto = pygame.Rect(caixa.x + 88, caixa.y + 24, caixa.width - 100, 64)
        else:
            rect_texto = pygame.Rect(caixa.x + 88, caixa.y + 24, caixa.width - 100, 64)

        digitando = (0 <= chars_visiveis < len(texto_atual))
        if digitando:
            texto_exibir = texto_atual[:chars_visiveis]
            if (tick // 12) % 2 == 0:
                texto_exibir += "▌"
        else:
            texto_exibir = texto_atual

        self._texto_multilinha(
            surface,
            texto_exibir,
            self.fonte_hud,
            BRANCO,
            rect_texto,
            espacamento=3,
            sombra=True,
            antialias=True,
        )

        if (tick // 20) % 2 == 0 or not digitando:
            if digitando:
                base_prompt = self._t_seguro(
                    "cena_final_prompt_pular",
                    "[ESPAÇO] Completar  •  [ESC] Pular",
                    "[SPACE] Complete  •  [ESC] Skip",
                    idioma=lang,
                )
            else:
                base_prompt = self._t_seguro(
                    "cena_final_prompt_avancar",
                    "[ESPAÇO/ENTER] Avançar  •  [ESC] Pular",
                    "[SPACE/ENTER] Next  •  [ESC] Skip",
                    idioma=lang,
                )
            prompt_txt = f"{base_prompt}  [{indice + 1}/{total}]"
            self._texto(
                surface,
                prompt_txt,
                self.fonte_pequena,
                (140, 195, 225),
                bottomright=(caixa.right - 12, caixa.bottom - 5),
            )

    def desenhar_intro_cinematica(
        self,
        surface: pygame.Surface,
        quadro: int,
        tick: int = 0,
        frame_video: int = 1,
    ) -> None:
        """Cutscene cinematográfica retrô de abertura estilo NES."""
        surface.fill((8, 10, 16))
        pygame.draw.rect(surface, (25, 35, 55), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        # Painel central da cena ilustrada
        painel = pygame.Rect(40, 16, LARGURA - 80, 204)
        pygame.draw.rect(surface, (14, 18, 28), painel)
        pygame.draw.rect(surface, CIANO, painel, 1)

        if quadro == 0:
            # Quadro 0: A Identidade Proibida (com animação em vídeo do Ato 1)
            self._texto(surface, "ATO 1: A IDENTIDADE FALSA DO HAVAÍ", self.fonte_grande, AMARELO, center=(LARGURA // 2, 26), sombra=False)
            frame_surf = recursos.carregar_frame_video_intro(frame_video)
            if frame_surf is not None:
                w_vid, h_vid = 306, 172
                rect_vid = pygame.Rect((LARGURA - w_vid) // 2, 40, w_vid, h_vid)
                vid_escalado = pygame.transform.smoothscale(frame_surf, (w_vid, h_vid))
                surface.blit(vid_escalado, rect_vid.topleft)
                pygame.draw.rect(surface, (30, 190, 235), rect_vid.inflate(4, 4), 2)
                pygame.draw.rect(surface, AMARELO, rect_vid.inflate(2, 2), 1)
            else:
                w_doc = 320
                h_doc = 108
                doc = pygame.Rect((LARGURA - w_doc) // 2, 54, w_doc, h_doc)
                pygame.draw.rect(surface, (235, 238, 245), doc)
                pygame.draw.rect(surface, (30, 70, 140), doc, 2)
                pygame.draw.rect(surface, (40, 90, 180), (doc.x, doc.y, doc.width, 18))
                self._texto(surface, "HAWAII DRIVER LICENSE", self.fonte_hud_bold, BRANCO, center=(doc.centerx, doc.y + 9), sombra=False)
                foto = pygame.Rect(doc.x + 14, doc.y + 26, 40, 56)
                pygame.draw.rect(surface, (180, 205, 230), foto)
                pygame.draw.rect(surface, (30, 70, 140), foto, 1)
                pygame.draw.rect(surface, (36, 112, 130), (foto.x + 6, foto.y + 26, 28, 26))
                pygame.draw.circle(surface, (240, 210, 175), (foto.centerx, foto.y + 16), 10)
                pygame.draw.rect(surface, (50, 35, 25), (foto.centerx - 10, foto.y + 8, 20, 6))
                pygame.draw.rect(surface, (20, 20, 20), (foto.centerx - 7, foto.y + 15, 14, 5), 1)

                x_txt = doc.x + 64
                self._texto(surface, "NAME: McLOVIN", self.fonte_hud_bold, (20, 30, 50), topleft=(x_txt, doc.y + 26), sombra=False)
                self._texto(surface, "MAGO INTERDIMENSIONAL", self.fonte_hud_bold, (180, 30, 45), topleft=(x_txt, doc.y + 46), sombra=False)
                self._texto(surface, "UNIV: TERRA-616", self.fonte_hud_bold, (30, 70, 140), topleft=(x_txt, doc.y + 66), sombra=False)

                # Selo dourado "21"
                selo = pygame.Rect(doc.right - 36, doc.bottom - 26, 26, 18)
                pygame.draw.rect(surface, (245, 200, 35), selo)
                pygame.draw.rect(surface, (180, 140, 20), selo, 1)
                self._texto(surface, "21", self.fonte_hud_bold, (40, 30, 10), center=selo.center, sombra=False)

            texto_legenda = "Fogell cria uma identidade falsa para comprar bebidas na conveniência da BR-230 e ir para a festa da UNIESP em Intermares: McLovin, 21 anos. Para impressionar, ele afirma no documento ser um 'Doutor Especialista em Magia Interdimensional — Terra 616'!"

        elif quadro == 1:
            # Quadro 1: A Intervenção do Doutor Estranho (com animação em vídeo do Ato 2)
            self._texto(surface, "ATO 2: A IRA DO DOUTOR ESTRANHO", self.fonte_grande, (255, 140, 40), center=(LARGURA // 2, 26), sombra=False)
            frame_surf = recursos.carregar_frame_video_intro(frame_video, ato=2)
            if frame_surf is not None:
                w_vid, h_vid = 306, 172
                rect_vid = pygame.Rect((LARGURA - w_vid) // 2, 40, w_vid, h_vid)
                vid_escalado = pygame.transform.smoothscale(frame_surf, (w_vid, h_vid))
                surface.blit(vid_escalado, rect_vid.topleft)
                pygame.draw.rect(surface, (255, 140, 40), rect_vid.inflate(4, 4), 2)
                pygame.draw.rect(surface, AMARELO, rect_vid.inflate(2, 2), 1)
            else:
                cx, cy = LARGURA // 2, 116
                # Círculos místicos giratórios de fogo arcano (Olho de Agamotto)
                for ang in range(0, 360, 24):
                    rad = math.radians(ang + tick * 3)
                    r_arc = 42 + 4 * math.sin(tick * 0.1)
                    px = cx + math.cos(rad) * r_arc
                    py = cy + math.sin(rad) * r_arc
                    pygame.draw.rect(surface, (255, 160, 30), (px, py, 3, 3))
                pygame.draw.circle(surface, (255, 100, 20), (cx, cy), 28, 1)
                # Silhueta estilizada do Dr. Estranho
                pygame.draw.polygon(surface, (200, 30, 40), [(cx - 24, cy + 28), (cx + 24, cy + 28), (cx, cy - 10)]) # Capa de levitação
                pygame.draw.rect(surface, (30, 60, 140), (cx - 10, cy - 4, 20, 28)) # Túnica
                pygame.draw.circle(surface, (240, 210, 175), (cx, cy - 12), 8) # Cabeça
                pygame.draw.circle(surface, (0, 230, 255), (cx, cy + 6), 4) # Olho de Agamotto
            texto_legenda = "O documento profano chega às mãos do verdadeiro DOUTOR ESTRANHO! Indignado com a audácia do garoto, o Feiticeiro Supremo conjura magia arcana para anular a falsificação cósmica!"

        elif quadro == 2:
            # Quadro 2: O Rasgo no Tecido da Realidade (com animação em vídeo do Ato 3)
            self._texto(surface, "ATO 3: A RUPTURA DO MULTIVERSO!", self.fonte_grande, (255, 60, 60), center=(LARGURA // 2, 26), sombra=False)
            frame_surf = recursos.carregar_frame_video_intro(frame_video, ato=3)
            if frame_surf is not None:
                w_vid, h_vid = 306, 172
                rect_vid = pygame.Rect((LARGURA - w_vid) // 2, 40, w_vid, h_vid)
                vid_escalado = pygame.transform.smoothscale(frame_surf, (w_vid, h_vid))
                surface.blit(vid_escalado, rect_vid.topleft)
                pygame.draw.rect(surface, (255, 60, 60), rect_vid.inflate(4, 4), 2)
                pygame.draw.rect(surface, AMARELO, rect_vid.inflate(2, 2), 1)
            else:
                cx = LARGURA // 2
                w_fenda = int(24 + 14 * math.sin(tick * 0.25))
                pygame.draw.polygon(surface, (0, 230, 255), [(cx - w_fenda, 48), (cx + w_fenda, 48), (cx + 4, 184), (cx - 4, 184)])
                pygame.draw.polygon(surface, BRANCO, [(cx - w_fenda // 2, 54), (cx + w_fenda // 2, 54), (cx, 178)])
                for f_i in range(11):
                    rad_f = math.radians(f_i * 32.7 + tick * 2)
                    fx = cx + math.cos(rad_f) * (52 + (f_i * 4) % 24)
                    fy = 116 + math.sin(rad_f) * (28 + (f_i * 3) % 20)
                    pygame.draw.rect(surface, (0, 230, 255) if f_i % 2 == 0 else AMARELO, (fx, fy, 5, 5))
            texto_legenda = "DESASTRE! O feitiço arcano ricocheteia no documento e ROMPE O TECIDO DA REALIDADE! Onze universos pop colidem e os 11 Fragmentos de Energia são espalhados pelo caos dimensional!"

        else:
            # Quadro 3: A Convocação e Queda no Multiverso (com animação em vídeo do Ato 4)
            self._texto(surface, "ATO 4: A JORNADA PARA VOLTAR PARA CASA", self.fonte_grande, CIANO, center=(LARGURA // 2, 26), sombra=False)
            frame_surf = recursos.carregar_frame_video_intro(frame_video, ato=4)
            if frame_surf is not None:
                w_vid, h_vid = 306, 172
                rect_vid = pygame.Rect((LARGURA - w_vid) // 2, 40, w_vid, h_vid)
                vid_escalado = pygame.transform.smoothscale(frame_surf, (w_vid, h_vid))
                surface.blit(vid_escalado, rect_vid.topleft)
                pygame.draw.rect(surface, (30, 190, 235), rect_vid.inflate(4, 4), 2)
                pygame.draw.rect(surface, AMARELO, rect_vid.inflate(2, 2), 1)
            else:
                cx, cy = LARGURA // 2, 116
                # Vórtice de entrada para Dimensão 01 (verde The Last of Us)
                for r_esp in (14, 28, 42, 56):
                    pygame.draw.circle(surface, (46, 160, 70) if r_esp % 28 == 0 else (0, 230, 255), (cx, cy), r_esp, 1)
                pygame.draw.rect(surface, (36, 112, 130), (cx - 10, cy - 6, 20, 26))
                pygame.draw.circle(surface, (240, 210, 175), (cx, cy - 14), 8)
                self._texto(surface, "McLovin!", self.fonte_hud_bold, AMARELO, center=(cx, cy - 30), sombra=False)
            texto_legenda = "Dr. Estranho decreta: 'Você causou isso, garoto! Atravesse as 11 dimensões, derrote as ameaças e recupere todos os 11 Fragmentos se quiser voltar para casa!' Queda na Dimensão 01!"

        caixa_leg = pygame.Rect(40, 230, LARGURA - 80, 84)
        self._moldura(surface, caixa_leg, (60, 80, 120))
        self._texto_multilinha(surface, texto_legenda, self.fonte_hud, BRANCO, caixa_leg.inflate(-20, -12), espacamento=3)

        prompt = "[ESPAÇO / ENTER] Próximo   [ESC] Pular Prólogo" if quadro < 3 else "[ESPAÇO / ENTER] Iniciar Jornada!"
        cor_prompt = AMARELO if (tick // 18) % 2 == 0 else BRANCO
        self._texto(surface, prompt, self.fonte_hud_bold, cor_prompt, center=(LARGURA // 2, 334), sombra=False)

    def desenhar_hall_da_fama(
        self,
        surface: pygame.Surface,
        registros: list[dict],
        fase_sel: int,
        tick: int = 0,
    ) -> None:
        """Painel arcade de recordes locais com iniciais de 3 letras (Top 5)."""
        surface.fill((10, 12, 20))
        pygame.draw.rect(surface, (0, 230, 255), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        self._texto(surface, "HALL DA FAMA ARCADE", self.fonte_grande, AMARELO, center=(LARGURA // 2, 15))

        nomes_fases = {
            1: "The Last of Us", 2: "God of War", 3: "Minecraft", 4: "FNAF",
            5: "Sonic", 6: "Vingadores", 7: "Slasher", 8: "Clube da Luta",
            9: "Toy Story", 10: "Jurassic Park", 11: "Street Fighter (Boss)"
        }
        nome_dim = nomes_fases.get(fase_sel, f"Fase {fase_sel}")
        self._texto(surface, f"< DIMENSÃO {fase_sel:02d}: {nome_dim.upper()} >", self.fonte_hud_bold, CIANO, center=(LARGURA // 2, 28))

        y_ini = 54
        pygame.draw.rect(surface, (20, 28, 46), (24, y_ini, LARGURA - 48, 22))
        self._texto(surface, "POS", self.fonte_hud_bold, (140, 160, 190), center=(75, y_ini + 11))
        self._texto(surface, "TAG", self.fonte_hud_bold, (140, 160, 190), center=(165, y_ini + 11))
        self._texto(surface, "PONTOS", self.fonte_hud_bold, (140, 160, 190), center=(290, y_ini + 11))
        self._texto(surface, "TEMPO", self.fonte_hud_bold, (140, 160, 190), center=(430, y_ini + 11))
        self._texto(surface, "RANK", self.fonte_hud_bold, (140, 160, 190), center=(555, y_ini + 11))

        cores_podio = [(255, 215, 0), (210, 220, 235), (205, 127, 50), BRANCO, (180, 190, 200)]

        if registros:
            for i, reg in enumerate(registros[:5]):
                y = y_ini + 32 + i * 28
                cor = cores_podio[i] if i < len(cores_podio) else BRANCO
                tag = reg.get("tag", "AAA")
                pontos = reg.get("pontos", 0)
                tempo = reg.get("tempo", "--:--")
                rank = reg.get("rank", "C")

                bg_lin = (16, 22, 36) if i % 2 == 0 else (12, 16, 28)
                pygame.draw.rect(surface, bg_lin, (24, y - 10, LARGURA - 48, 24))

                self._texto(surface, f"{i+1}º", self.fonte_hud_bold, cor, center=(75, y + 2))
                self._texto(surface, tag, self.fonte_hud_bold, AMARELO if i == 0 else BRANCO, center=(165, y + 2))
                self._texto(surface, f"{pontos:04d} PTS", self.fonte_hud, cor, center=(290, y + 2))
                self._texto(surface, tempo, self.fonte_hud, (180, 220, 240), center=(430, y + 2))

                cor_rank = (0, 230, 255) if rank == "S" else (46, 204, 113) if rank == "A" else AMARELO if rank == "B" else (220, 80, 80)
                self._texto(surface, f"[{rank}]", self.fonte_hud_bold, cor_rank, center=(555, y + 2))
        else:
            self._texto(surface, "NENHUM RECORDE REGISTRADO NESSA DIMENSÃO", self.fonte_hud, (120, 130, 150), center=(LARGURA // 2, 150))
            self._texto(surface, "Jogue no modo Speedrun para registrar seu recorde!", self.fonte_hud, (100, 115, 140), center=(LARGURA // 2, 175))

        self._texto(surface, "Setas ESQ/DIR: Mudar Dimensão   ESC: Voltar ao Menu", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

    def desenhar_entrada_iniciais(
        self,
        surface: pygame.Surface,
        iniciais: list[str],
        cursor_pos: int,
        pontos: int,
        rank: str,
        tick: int = 0,
    ) -> None:
        """Modal retrô de fliperama para digitar 3 iniciais após novo recorde."""
        overlay = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        overlay.fill((5, 8, 15, 215))
        surface.blit(overlay, (0, 0))

        w_q, h_q = 440, 180
        x_q = (LARGURA - w_q) // 2
        y_q = (ALTURA - h_q) // 2
        quadro = pygame.Rect(x_q, y_q, w_q, h_q)
        pygame.draw.rect(surface, (14, 18, 30), quadro)
        pygame.draw.rect(surface, AMARELO, quadro, 2)

        self._texto(surface, "NOVO RECORDE ARCADE!", self.fonte_grande, AMARELO, center=(LARGURA // 2, y_q + 22))
        self._texto(surface, f"PONTUAÇÃO: {pontos} PTS   |   RANK: [{rank}]", self.fonte_hud_bold, CIANO, center=(LARGURA // 2, y_q + 42))
        self._texto(surface, "INSIRA SUAS INICIAIS (3 LETRAS):", self.fonte_hud, (200, 210, 230), center=(LARGURA // 2, y_q + 62))

        larg_bx = 34
        alt_bx = 38
        x_ini = LARGURA // 2 - 58
        for i in range(3):
            bx = pygame.Rect(x_ini + i * 42, y_q + 80, larg_bx, alt_bx)
            ativo = (i == cursor_pos)
            cor_borda = AMARELO if ativo else (60, 80, 110)
            cor_bg = (30, 45, 75) if ativo else (18, 22, 34)
            pygame.draw.rect(surface, cor_bg, bx)
            pygame.draw.rect(surface, cor_borda, bx, 2 if ativo else 1)

            letra = iniciais[i] if i < len(iniciais) else "A"
            self._texto(surface, letra, self.fonte_titulo, BRANCO, center=bx.center)

            if ativo and (tick // 14) % 2 == 0:
                self._texto(surface, "^", self.fonte_hud_bold, AMARELO, center=(bx.centerx, bx.top - 7))
                self._texto(surface, "v", self.fonte_hud_bold, AMARELO, center=(bx.centerx, bx.bottom + 7))

        self._texto(surface, "Cima/Baixo: Letra   ENTER: Confirmar   ESQ/DIR: Mover", self.fonte_hud_bold, (150, 170, 200), center=(LARGURA // 2, y_q + h_q - 18))

    def desenhar_sound_test_e_museu(
        self,
        surface: pygame.Surface,
        aba: int,
        item_sel: int,
        tocando: str | None,
        tick: int = 0,
    ) -> None:
        """Jukebox / Sound Test animado e Museu do Multiverso."""
        surface.fill((10, 12, 18))
        pygame.draw.rect(surface, (45, 65, 100), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        self._texto(surface, "SALA RETRÔ: SOUND TEST & MUSEU", self.fonte_grande, AMARELO, center=(LARGURA // 2, 22))

        abas = ["SOUND TEST", "MUSEU", "MARATONA ARCADE"]
        larguras_abas = [140, 110, 190]
        x_abas = [44, 196, 318]
        for idx, nome_aba in enumerate(abas):
            sel = (idx == aba)
            r_aba = pygame.Rect(x_abas[idx], 42, larguras_abas[idx], 22)
            pygame.draw.rect(surface, (25, 65, 110) if sel else (15, 20, 30), r_aba)
            pygame.draw.rect(surface, AMARELO if sel else (40, 50, 70), r_aba, 1)
            self._texto(surface, nome_aba, self.fonte_hud_bold, BRANCO if sel else (130, 140, 160), center=r_aba.center)

        if aba == 0:
            faixas = [
                ("menu", "01. Tema do Menu (Lofi Chiptune)"),
                ("fase_01", "02. The Last of Us (Contemplativo)"),
                ("fase_02", "03. God of War (Pulso Nórdico)"),
                ("fase_03", "04. Minecraft (Arpejos Zen)"),
                ("fase_04", "05. FNAF (Caixinha de Música)"),
                ("fase_05", "06. Sonic (Green Hill Alegre)"),
                ("fase_06", "07. Vingadores (Fanfarra Cósmica)"),
                ("fase_07", "08. Slasher (Suspense Halloween)"),
                ("fase_08", "09. Clube da Luta (Baixo Grunge)"),
                ("fase_09", "10. Toy Story (Marcha Lúdica)"),
                ("fase_10", "11. Jurassic Park (Selva Mística)"),
                ("fase_11", "12. Street Fighter (Arcade Boss)"),
                ("vitoria", "13. Fanfarra de Vitória Cósmica"),
                ("safe_room", "14. Safe Room (Santuário Calmo)"),
                ("sfx_golpe", "SFX: Golpe de Combate"),
                ("sfx_dash", "SFX: Esquiva (Dash Rápido)"),
                ("sfx_fragmento", "SFX: Fragmento Dimensional"),
                ("sfx_impacto", "SFX: Impacto / Dano Inimigo"),
                ("sfx_bonus", "SFX: Bônus de Combate"),
                ("sfx_boss_ko", "SFX: Nocaute do Chefe"),
                ("sfx_boss_colapso", "SFX: Colapso Dimensional"),
                ("sfx_inimigo_derrotado", "SFX: Inimigo Derrotado"),
                ("sfx_som_vitoria", "SFX: Vitória (Fase Concluída)"),
                ("sfx_som_derrota", "SFX: Derrota (Game Over 8-Bit)"),
            ]
            max_visiveis = 13
            inicio = max(0, min(item_sel - max_visiveis // 2, len(faixas) - max_visiveis))
            visiveis = faixas[inicio:inicio + max_visiveis]

            p_lista = pygame.Rect(44, 72, 330, 246)
            pygame.draw.rect(surface, (14, 18, 28), p_lista)
            pygame.draw.rect(surface, (32, 45, 72), p_lista, 1)

            y_base = 84
            for i, (chave, titulo) in enumerate(visiveis):
                idx_real = inicio + i
                y = y_base + i * 17
                sel = (idx_real == item_sel)
                tocando_este = (tocando == chave)
                cor = AMARELO if sel else ((0, 230, 255) if tocando_este else (180, 190, 210))
                prefixo = ">> " if tocando_este else ("> " if sel else "  ")
                self._texto(surface, f"{prefixo}{titulo}", self.fonte_hud, cor, midleft=(54, y))

            eq_rect = pygame.Rect(386, 72, 210, 246)
            pygame.draw.rect(surface, (14, 18, 28), eq_rect)
            pygame.draw.rect(surface, CIANO, eq_rect, 1)
            self._texto(surface, "EQUALIZADOR 8-BIT", self.fonte_hud_bold, CIANO, center=(eq_rect.centerx, eq_rect.y + 16))

            num_barras = 12
            w_barra = 10
            x_ini_barra = eq_rect.x + 18
            for b in range(num_barras):
                if tocando:
                    h_barra = int(12 + 130 * (0.5 + 0.5 * math.sin(tick * 0.25 + b * 0.9)))
                else:
                    h_barra = 8
                bx = x_ini_barra + b * 14
                by = eq_rect.bottom - 20 - h_barra
                cor_b = (46, 204, 113) if h_barra < 55 else AMARELO if h_barra < 95 else (235, 75, 75)
                pygame.draw.rect(surface, cor_b, (bx, by, w_barra, h_barra))

            self._texto(surface, "W/S: Escolher   ENTER: Tocar   ESPAÇO: Parar   Q/E: Aba   ESC: Voltar", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

        elif aba == 1:
            curiosidades = [
                {"nome": "McLovin (Fogell)", "dim": "Terra-616", "sprite": "assets/Personagens/Mclovin - Imagem Base.png", "desc": "Protagonista improvável. Seus óculos e documento cósmico distorcem a gravidade dimensional. Equipado com sua carteira de identidade de Honolulu."},
                {"nome": "Infectado Cordyceps", "dim": "The Last of Us", "sprite": "assets/Personagens/Infectado - Fase 1.png", "desc": "Primeiro desafio da campanha. Seus cliques sônicos ecolocalizam o jogador no escuro. Ágil em enxames e implacável no corpo a corpo."},
                {"nome": "Draugr Nórdico", "dim": "God of War", "sprite": "assets/Personagens/Draugr - Fase 2.png", "desc": "Guerreiro reanimado dos Nove Reinos de Midgard. Empunha machados rúnicos ancestrais e possui alta resiliência a impactos."},
                {"nome": "Creeper Cúbico", "dim": "Minecraft", "sprite": "assets/Personagens/Creeper - Fase 3.png", "desc": "Criatura furtiva verde de blocos cúbicos. Possui um fusível interno sibilante que se acende ao aproximar-se do jogador, detonando em área."},
                {"nome": "Freddy Fazbear", "dim": "Five Nights at Freddy's", "sprite": "assets/Personagens/Freddy - Fase 4.png", "desc": "Animatrônico lendário da pizzaria. Movimenta-se nas sombras entre mesas xadrez e o palco principal, surpreendendo com jumpscares mecânicos."},
                {"nome": "Badnik Moto Bug", "dim": "Sonic the Hedgehog", "sprite": "assets/Personagens/Badnik - Fase 5.png", "desc": "Unidade robótica veloz construída por Robotnik. Percorre Green Hill Zone em patrulhas aceleradas, exigindo esquivas no momento exato."},
                {"nome": "Soldado Chitauri", "dim": "Vingadores (MCU)", "sprite": "assets/Personagens/Chitauri - Fase 6.png", "desc": "Guerreiro alienígena invasor de Nova York. Equipado com rifles de plasma azul e armadura cibernética de guerra dimensional."},
                {"nome": "Slasher Mascarado", "dim": "Halloween & Sexta-Feira 13", "sprite": "assets/Personagens/Slasher - Fase 7.png", "desc": "Assassino implacável mascarado que espreita cabanas de madeira e fogueiras acesas na floresta escura da noite de Halloween."},
                {"nome": "Lutador Clandestino", "dim": "Clube da Luta", "sprite": "assets/Personagens/Lutador - Fase 8.png", "desc": "Combatente obstinado do porão industrial. Desfere ganchos e cruzados viscerais, desdenhando da dor pela filosofia de Tyler Durden."},
                {"nome": "Soldadinho Verde", "dim": "Toy Story", "sprite": "assets/Personagens/Soldadinho - Fase 9.png", "desc": "Tropa de plástico militar do quarto do Andy. Patrulham entre blocos de Lego coloridos e obedecem a rigorosas formações de combate."},
                {"nome": "Velociraptor Alfa", "dim": "Jurassic Park", "sprite": "assets/Personagens/Velociraptor - Fase 10.png", "desc": "Predador pré-histórico letal do parque jurássico. Extremamente veloz, cerca as vítimas contornando cercas de alta voltagem."},
                {"nome": "Shadow McLovin", "dim": "Street Fighter (Boss Final)", "sprite": "assets/Personagens/Clone Sombrio - Fase 11.png", "desc": "Nêmese definitiva do multiverso. Clone sombrio corrompido que domina projeções astrais, ondas de Hadouken e golpes devastadores."},
                {"nome": "Doutor Estranho", "dim": "Sanctum Sanctorum", "sprite": "assets/Personagens/Dr_Estranho_Final.png", "desc": "Mago Supremo e Guardião das Realidades. Abre fendas místicas incandescentes e comanda a restauração das linhas temporais."},
                {"nome": "Danilo (Lead Developer)", "dim": "Universidade 2026", "sprite": "assets/Personagens/Danilo_Portrait.png", "desc": "Arquiteto-chefe de Fake ID. Desenvolveu a engine 60 FPS, os sistemas de combate, menus arcade e a navegação dimensional das 11 realidades."},
                {"nome": "Gabriel (Game Designer)", "dim": "Universidade 2026", "sprite": "assets/Personagens/Gabriel_Portrait.png", "desc": "Co-criador e game designer. Idealizou as temáticas hilárias das fases, a progressão das relíquias e os mascotes de suporte cósmico."},
                {"nome": "João (Audio & Narrative)", "dim": "Universidade 2026", "sprite": "assets/Personagens/Joao_Portrait.png", "desc": "Co-criador e roteirista. Criou os diálogos memoráveis do McLovin e Dr. Estranho, além da atmosfera chiptune clássica das dimensões."},
            ]
            total_items = len(curiosidades)
            idx = item_sel % total_items
            info = curiosidades[idx]

            # Pedestal Retrô de Exposição
            pedestal = pygame.Rect(44, 72, 170, 246)
            self._desenhar_moldura_pixel_art(surface, pedestal, cor_primaria=(241, 196, 15), cor_fundo=(16, 22, 36), cor_sombra=(6, 8, 14), borda_pixel=2)

            # Iluminação ambiente de holograma / vitrine
            cx, cy = pedestal.centerx, pedestal.centery - 12
            pygame.draw.ellipse(surface, (25, 45, 75), (cx - 40, cy + 34, 80, 24))
            pygame.draw.ellipse(surface, (0, 210, 240), (cx - 32, cy + 38, 64, 16), 1)

            # Carrega e exibe a imagem real do personagem (com ciclo de caminhada 4Q para os 11 inimigos)
            spr = None
            img_caminho = info.get("sprite")
            eh_inimigo_animado = (1 <= idx <= 11)
            if img_caminho and eh_inimigo_animado:
                frames_museu = self._obter_frames_walk_bestiario(img_caminho, altura=74)
                if frames_museu:
                    idx_f_museu = (tick // 8) % len(frames_museu)
                    spr = frames_museu[idx_f_museu]
            if spr is None and img_caminho:
                if img_caminho not in self._cache_sprites_museu:
                    from recursos import _carregar_imagem, carregar_sprite
                    raw_img = _carregar_imagem(img_caminho, alpha=True)
                    if raw_img:
                        rw, rh = raw_img.get_size()
                        fator = min(110 / max(1, rw), 90 / max(1, rh))
                        if fator >= 2.0:
                            fator = float(int(fator))  # escala inteira pixel-perfect sem blur
                        nw = max(16, int(round(rw * fator)))
                        nh = max(16, int(round(rh * fator)))
                        self._cache_sprites_museu[img_caminho] = pygame.transform.scale(raw_img, (nw, nh))
                    else:
                        self._cache_sprites_museu[img_caminho] = None
                spr = self._cache_sprites_museu.get(img_caminho)

            float_y = (-2 if ((tick // 8) % 2 == 1) else 0) if eh_inimigo_animado else int(math.sin(tick * 0.09) * 4)
            if spr is not None:
                # Sombra dinâmica projetada no pedestal
                w_sombra = max(16, spr.get_width() - 10)
                pygame.draw.ellipse(surface, (12, 18, 30), (cx - w_sombra // 2, cy + 40, w_sombra, 12))
                surface.blit(spr, (cx - spr.get_width() // 2, cy - spr.get_height() // 2 + float_y))
                if eh_inimigo_animado:
                    q_atual = ((tick // 8) % 4) + 1
                    self._texto(surface, f"ANIM 4Q [{q_atual}/4]", self.fonte_pequena, self.cor_ciano, center=(pedestal.centerx, pedestal.bottom - 18))
            else:
                # Fallback estético
                pygame.draw.rect(surface, (40, 60, 90), (cx - 18, cy - 20 + float_y, 36, 48))
                self._texto(surface, "?", self.fonte_grande, AMARELO, center=(cx, cy + float_y))

            self._texto(surface, f"EXEMPLAR {idx+1}/{total_items}", self.fonte_hud_bold, AMARELO, center=(pedestal.centerx, pedestal.top + 16))

            # Ficha Técnica Retrô
            ficha = pygame.Rect(226, 72, 370, 246)
            self._desenhar_moldura_pixel_art(surface, ficha, cor_primaria=(0, 220, 255), cor_fundo=(14, 18, 30), cor_sombra=(6, 8, 14), borda_pixel=2)

            self._texto(surface, f"NOME: {info['nome']}", self.fonte_grande, BRANCO, topleft=(ficha.x + 16, ficha.y + 14))
            self._texto(surface, f"ORIGEM: {info['dim']}", self.fonte_hud_bold, CIANO, topleft=(ficha.x + 16, ficha.y + 40))
            pygame.draw.line(surface, (30, 50, 80), (ficha.x + 16, ficha.y + 60), (ficha.right - 16, ficha.y + 60), 1)

            desc_rect = pygame.Rect(ficha.x + 16, ficha.y + 70, ficha.width - 32, 145)
            self._texto_multilinha(surface, info['desc'], self.fonte_hud, (200, 215, 235), desc_rect, espacamento=4)

            self._texto(surface, "Setas ESQ/DIR: Mudar Item   Q/E: Alternar Aba   ESC: Voltar", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

        else:
            # Painel do Modo Arcade: Maratona Multiversal
            painel_maratona = pygame.Rect(44, 72, 552, 246)
            pygame.draw.rect(surface, (14, 18, 28), painel_maratona)
            pygame.draw.rect(surface, (255, 140, 20), painel_maratona, 1)

            self._texto(surface, "DESAFIO CONTÍNUO: MARATONA DOS 11 CAMPEÕES", self.fonte_grande, AMARELO, center=(painel_maratona.centerx, painel_maratona.y + 24))

            self._texto(surface, "Derrote os 11 campeões dimensionais em sequência ininterrupta!", self.fonte_hud, (200, 215, 235), center=(painel_maratona.centerx, painel_maratona.y + 58))
            self._texto(surface, "Cura reduzida (+15 HP) • Multiplicador de Combo • 1 Única Vida", self.fonte_hud_bold, (160, 180, 210), center=(painel_maratona.centerx, painel_maratona.y + 84))

            import save
            recordes = save.obter_leaderboard_arcade(99)
            if recordes:
                top = recordes[0]
                txt_rec = f"RECORDE ATUAL: {top.get('tag', 'AAA')} — {top.get('pontos', 0)} PTS ({top.get('tempo', '--:--')})"
                self._texto(surface, txt_rec, self.fonte_hud_bold, CIANO, center=(painel_maratona.centerx, painel_maratona.y + 124))
            else:
                self._texto(surface, "NENHUM RECORDE REGISTRADO AINDA! SEJA O PRIMEIRO!", self.fonte_hud_bold, (150, 165, 185), center=(painel_maratona.centerx, painel_maratona.y + 124))

            btn_play = pygame.Rect(painel_maratona.centerx - 140, painel_maratona.bottom - 46, 280, 28)
            cor_btn_bg = (50, 25, 5) if (tick // 15) % 2 == 0 else (30, 15, 5)
            pygame.draw.rect(surface, cor_btn_bg, btn_play)
            pygame.draw.rect(surface, AMARELO, btn_play, 1)
            cor_txt_btn = BRANCO if (tick // 15) % 2 == 0 else AMARELO
            self._texto(surface, "> PRESSIONE ENTER PARA INICIAR <", self.fonte_hud_bold, cor_txt_btn, center=btn_play.center)

            self._texto(surface, "Q/E: Alternar Aba   ENTER: Iniciar Maratona   ESC: Voltar ao Menu", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

    def desenhar_creditos(
        self,
        surface: pygame.Surface,
        tick: int = 0,
        *,
        dados_campanha: dict[str, Any] | None = None,
        idioma: str | None = None,
        pagina: int = 0,
    ) -> None:
        """
        Tela de Creditos, Resumo da Campanha & Scorecard Multiversal (8-bit arcade):
        Suporta 640x360 completo (2 paginas alternaveis via TAB / setas) e fallback seguro em 320x180.
        Zero alocacoes de Surface/scale/smoothscale no loop de renderizacao.
        """
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        w, h = surface.get_size()
        surface.fill((10, 14, 22))

        # Fallback seguro e compacto para superficies reduzidas (ex: 320x180 em testes legados)
        if w < LARGURA or h < ALTURA:
            pygame.draw.rect(surface, (25, 45, 75), (2, 2, w - 4, h - 4), 1)
            pygame.draw.rect(surface, CIANO, (4, 4, w - 8, h - 8), 1)
            titulo_c = self._t_seguro("creditos_titulo", "CRÉDITOS & AGRADECIMENTOS", "CREDITS & SPECIAL THANKS", idioma=lang)
            self._texto(surface, titulo_c, self.fonte_hud_bold, AMARELO, center=(w // 2, 18))
            self._texto(surface, "Danilo • Gabriel • João (UNIESP 2026)", self.fonte_pequena, BRANCO, center=(w // 2, h // 2 - 14))
            self._texto(surface, "Prof. Ravel Vasconcelos", self.fonte_pequena, CIANO, center=(w // 2, h // 2 + 4))
            msg_c = self._t_seguro("creditos_obrigado", "* OBRIGADO POR JOGAR! *", "* THANKS FOR PLAYING! *", idioma=lang)
            self._texto(surface, msg_c, self.fonte_pequena, (60, 240, 140), center=(w // 2, h - 22))
            return

        # Fundo estelar 8-bit animado (zero alocacao)
        for i_st in range(28):
            sx = (i_st * 53 + (tick // 4) * (1 + i_st % 2)) % (w - 12) + 6
            sy = (i_st * 37 + 19) % (h - 12) + 6
            br = 95 + int(85 * (0.5 + 0.5 * math.sin(tick * 0.08 + i_st)))
            surface.set_at((sx, sy), (br, br, min(255, br + 40)))

        # Moldura estetica arcade externa
        pygame.draw.rect(surface, (25, 45, 75), (4, 4, LARGURA - 8, ALTURA - 8), 1)
        pygame.draw.rect(surface, CIANO, (6, 6, LARGURA - 12, ALTURA - 12), 1)
        for cx, cy in [(4, 4), (LARGURA - 7, 4), (4, ALTURA - 7), (LARGURA - 7, ALTURA - 7)]:
            pygame.draw.rect(surface, AMARELO, (cx, cy, 3, 3))

        # Cabecalho com pulso dourado e abas 1/2
        pulso = 210 + int(45 * math.sin(tick * 0.1))
        cor_tit = (pulso, pulso, min(255, pulso + 20))
        titulo_txt = self._t_seguro("creditos_titulo", "CRÉDITOS & AGRADECIMENTOS", "CREDITS & SPECIAL THANKS", idioma=lang)
        sub_txt = self._t_seguro("creditos_subtitulo", "FAKE ID  •  PROJETO ACADÊMICO", "FAKE ID  •  ACADEMIC PROJECT", idioma=lang)
        self._texto(surface, titulo_txt, self.fonte_media, cor_tit, topleft=(22, 14))
        self._texto(surface, sub_txt, self.fonte_pequena, CIANO, topleft=(22, 34))

        pag_ativa = int(pagina) % 2
        aba_lbls = [
            self._t_seguro("creditos_aba_equipe", "1/2 CRÉDITOS", "1/2 CREDITS", idioma=lang),
            self._t_seguro("creditos_aba_scorecard", "2/2 SCORECARD", "2/2 SCORECARD", idioma=lang),
        ]
        for idx_aba, lbl_aba in enumerate(aba_lbls):
            sel_aba = (idx_aba == pag_ativa)
            r_aba = pygame.Rect(408 + idx_aba * 108, 16, 102, 22)
            pygame.draw.rect(surface, (24, 52, 90) if sel_aba else (14, 20, 32), r_aba, border_radius=4)
            pygame.draw.rect(surface, AMARELO if sel_aba else (42, 62, 92), r_aba, 1, border_radius=4)
            self._texto(surface, lbl_aba, self.fonte_pequena, AMARELO if sel_aba else (155, 175, 200), center=r_aba.center)

        painel = pygame.Rect(22, 52, LARGURA - 44, 276)
        pygame.draw.rect(surface, (14, 18, 30), painel, border_radius=6)
        pygame.draw.rect(surface, (34, 54, 86), painel, 1, border_radius=6)

        camp = dados_campanha if isinstance(dados_campanha, dict) else {}
        campanha_zerada = bool(camp.get("campanha_zerada", False))
        rank_geral = camp.get("rank_geral") if isinstance(camp.get("rank_geral"), dict) else {}
        historico_fases = camp.get("historico_fases") if isinstance(camp.get("historico_fases"), dict) else {}
        telemetria = camp.get("telemetria") if isinstance(camp.get("telemetria"), dict) else {}
        conq_qtd = int(camp.get("conquistas_qtd", 0))
        conq_total = int(camp.get("conquistas_total", 9))

        if pag_ativa == 0:
            # Coluna esquerda: Retratos dos 3 Criadores
            criadores_creditos = [
                ("GABRIEL", getattr(self, "retrato_gabriel", None), (45, 115, 215), (100, 190, 255)),
                ("DANILO", getattr(self, "retrato_danilo", None), (255, 160, 80), (255, 180, 100)),
                ("JOÃO", getattr(self, "retrato_joao", None), (50, 175, 90), (120, 230, 130)),
            ]
            destaque_idx = (tick // 90) % 3
            y_criad = painel.y + 14
            for idx_c, (nome_c, ret_c, cor_m, cor_txt) in enumerate(criadores_creditos):
                mold_c = pygame.Rect(painel.x + 18, y_criad, 46, 46)
                pygame.draw.rect(surface, (14, 20, 32), mold_c)
                borda_c = AMARELO if idx_c == destaque_idx else cor_m
                pygame.draw.rect(surface, borda_c, mold_c, 2 if idx_c == destaque_idx else 1)
                if ret_c is not None:
                    ret_scaled = getattr(self, "_retratos_creditos_42", {}).get(id(ret_c))
                    if ret_scaled is not None:
                        surface.blit(ret_scaled, (mold_c.x + 2, mold_c.y + 2))
                self._texto(surface, nome_c, self.fonte_pequena, cor_txt, center=(mold_c.centerx, mold_c.bottom + 9))
                y_criad += 72

            # Selo UNIESP abaixo dos retratos
            self._texto(surface, "UNIESP 2026", self.fonte_pequena, AMARELO, center=(painel.x + 41, painel.bottom - 34))
            if getattr(self, "simbolo_vitoria", None) is not None:
                surface.blit(self.simbolo_vitoria, self.simbolo_vitoria.get_rect(center=(painel.x + 41, painel.bottom - 16)))

            # Coluna direita: Categorias bilingues + Vitrine de Mascotes + Resumo Pos-Zerar
            x_col_dir = painel.x + 86
            w_col_dir = painel.right - x_col_dir - 14
            cx_dir = x_col_dir + w_col_dir // 2

            itens = [
                (
                    self._t_seguro("creditos_cat_direcao", "DIREÇÃO & GAME DESIGN", "DIRECTION & GAME DESIGN", idioma=lang),
                    self._t_seguro("creditos_val_direcao", "Danilo Marques • Gabriel Costa • João Marcelo", "Danilo Marques • Gabriel Costa • João Marcelo", idioma=lang),
                ),
                (
                    self._t_seguro("creditos_cat_instituicao", "INSTITUIÇÃO & DISCIPLINA", "INSTITUTION & COURSE", idioma=lang),
                    self._t_seguro("creditos_val_instituicao", "UNIESP — Ciência da Computação 2026", "UNIESP — Computer Science 2026", idioma=lang),
                ),
                (
                    self._t_seguro("creditos_cat_docencia", "DOCÊNCIA & ORIENTAÇÃO", "FACULTY & ADVISOR", idioma=lang),
                    self._t_seguro("creditos_val_docencia", "Prof. Ravel Vasconcelos (Sistemas Operacionais)", "Prof. Ravel Vasconcelos (Operating Systems)", idioma=lang),
                ),
                (
                    self._t_seguro("creditos_cat_engine", "PROGRAMAÇÃO & ENGINE", "PROGRAMMING & ENGINE", idioma=lang),
                    self._t_seguro("creditos_val_engine", "Python 3.12 • Pygame-CE 2.5 (60 FPS)", "Python 3.12 • Pygame-CE 2.5 (60 FPS)", idioma=lang),
                ),
                (
                    self._t_seguro("creditos_cat_arte", "ARTE RETRÔ & RESOLUÇÃO", "RETRO ART & RESOLUTION", idioma=lang),
                    self._t_seguro("creditos_val_arte", "Pixel Art 8-Bit • Resolução Lógica 640x360", "8-Bit Pixel Art • 640x360 Logical Canvas", idioma=lang),
                ),
                (
                    self._t_seguro("creditos_cat_agradecimentos", "AGRADECIMENTOS ESPECIAIS", "SPECIAL THANKS", idioma=lang),
                    self._t_seguro("creditos_val_agradecimentos", "Colegas de Turma, Familiares e Comunidade Open-Source", "Classmates, Families & the Open-Source Community", idioma=lang),
                ),
            ]

            y_item = painel.y + 10
            for categoria, nome in itens:
                self._texto(surface, categoria, self.fonte_pequena, AMARELO, center=(cx_dir, y_item))
                self._texto(surface, nome, self.fonte_hud, BRANCO, center=(cx_dir, y_item + 12))
                y_item += 29

            # Faixa de Mascotes & Dimensoes + Banner Pos-Zerar
            faixa_y = y_item + 4
            faixa_r = pygame.Rect(x_col_dir, faixa_y, w_col_dir, 48)
            pygame.draw.rect(surface, (18, 26, 44), faixa_r, border_radius=5)
            pygame.draw.rect(surface, (0, 175, 215), faixa_r, 1, border_radius=5)

            lbl_dim = self._t_seguro("creditos_dimensoes_badge", "11 DIMENSÕES", "11 DIMENSIONS", idioma=lang)
            lbl_masc = self._t_seguro("creditos_mascotes_badge", "4 MASCOTES • 4 RELÍQUIAS", "4 PETS • 4 RELICS", idioma=lang)
            self._texto(surface, f"{lbl_dim}  •  {lbl_masc}", self.fonte_pequena, CIANO, midleft=(faixa_r.x + 10, faixa_r.y + 13))

            # Desenha mini mascotes pre-cacheados entre o texto e o badge de Rank (sem colisao)
            if getattr(self, "_sprites_mascotes_cena_final", None):
                x_pet = faixa_r.x + 258
                for idx_p, m_nome in enumerate(("Mascote do Freddy", "Mascote do Tails", "Mascote do Woody", "Mascote de Dinossauro")):
                    sp_p = self._sprites_mascotes_cena_final.get(m_nome)
                    if sp_p is not None:
                        dy_p = int(math.sin(tick * 0.14 + idx_p * 1.2) * 2)
                        surface.blit(sp_p, (x_pet + idx_p * 24, faixa_r.y + 3 + dy_p))

            if campanha_zerada:
                rf = str(rank_geral.get("rank_final", "A"))
                pts_tot = int(rank_geral.get("pontos_total", 0))
                lbl_unlk = self._t_seguro("creditos_postgame_desbloqueado", "PÓS-ZERAR LIBERADO:", "POST-GAME UNLOCKED:", idioma=lang)
                lbl_itens = self._t_seguro("creditos_postgame_itens", "Extras do McLovin [X] • Maratona Arcade • Seleção Rank S", "McLovin Extras [X] • Arcade Marathon • Rank S Stage Select", idioma=lang)
                self._texto(surface, f"{lbl_unlk} {lbl_itens}", self.fonte_pequena, (80, 245, 145), midleft=(faixa_r.x + 10, faixa_r.y + 34))
                if rank_geral:
                    self._texto(surface, f"RANK [{rf}] • {pts_tot}", self.fonte_pequena, AMARELO, midright=(faixa_r.right - 10, faixa_r.y + 13))
            else:
                lbl_lock = self._t_seguro("creditos_postgame_bloqueado", "Derrote a Fase 11 para liberar os Extras do McLovin [X]", "Clear Stage 11 to unlock McLovin Extras [X]", idioma=lang)
                self._texto(surface, lbl_lock, self.fonte_pequena, (165, 185, 210), midleft=(faixa_r.x + 10, faixa_r.y + 34))

            msg_final = self._t_seguro("creditos_obrigado", "* OBRIGADO POR JOGAR E VALIDAR O FAKE ID! *", "* THANKS FOR PLAYING AND VALIDATING THE FAKE ID! *", idioma=lang)
            self._texto(surface, msg_final, self.fonte_hud_bold, (60, 240, 140), center=(cx_dir, painel.bottom - 14))

        else:
            # Pagina 1: Scorecard Multiversal + Telemetria + Pos-Zerar
            titulo_sc = self._t_seguro("scorecard_titulo", "SCORECARD MULTIVERSAL", "MULTIVERSE SCORECARD", idioma=lang)
            self._texto(surface, titulo_sc, self.fonte_hud_bold, AMARELO, center=(painel.centerx, painel.y + 14))

            y_ini = painel.y + 28
            for f in range(1, 12):
                col_x = painel.x + 18 if f <= 6 else painel.x + 306
                row = (f - 1) if f <= 6 else (f - 7)
                y_item = y_ini + row * 24

                d_fase = historico_fases.get(f) or historico_fases.get(str(f)) or {}
                if not isinstance(d_fase, dict):
                    d_fase = {}
                r_str = str(d_fase.get("rank", "-"))
                t_str = str(d_fase.get("tempo_formatado", "--:--.--"))
                cor_r = (255, 215, 0) if r_str == "S" else (VERDE if r_str == "A" else (AMARELO if r_str == "B" else (160, 175, 195)))

                card_f = pygame.Rect(col_x, y_item, 272, 20)
                pygame.draw.rect(surface, (18, 24, 38), card_f, border_radius=3)
                pygame.draw.rect(surface, (36, 56, 88), card_f, 1, border_radius=3)
                dim_lbl = f"DIM {f:02d}"
                self._texto(surface, dim_lbl, self.fonte_pequena, (190, 210, 235), midleft=(card_f.x + 8, card_f.centery))
                self._texto(surface, f"[{r_str}]", self.fonte_pequena, cor_r, center=(card_f.x + 132, card_f.centery))
                self._texto(surface, t_str, self.fonte_pequena, BRANCO, midright=(card_f.right - 8, card_f.centery))

            # Painel consolidado de Rank Final + Telemetria + Conquistas + Pos-Zerar
            painel_rank = pygame.Rect(painel.x + 18, painel.bottom - 94, painel.width - 36, 42)
            pygame.draw.rect(surface, (16, 26, 46), painel_rank, border_radius=5)
            pygame.draw.rect(surface, CIANO, painel_rank, 1, border_radius=5)

            rf = str(rank_geral.get("rank_final", "-")) if rank_geral else "-"
            cor_rf = (255, 215, 0) if rf == "S" else (VERDE if rf == "A" else AMARELO)
            tt = str(rank_geral.get("tempo_total_formatado", "--:--.--")) if rank_geral else "--:--.--"
            pt = int(rank_geral.get("pontos_total", 0)) if rank_geral else 0

            lbl_rf = self._t_seguro("scorecard_rank_final", "RANK FINAL", "FINAL RANK", idioma=lang)
            lbl_tt = self._t_seguro("scorecard_tempo_total", "TEMPO", "TIME", idioma=lang)
            lbl_pts = self._t_seguro("scorecard_pontos", "PTS", "PTS", idioma=lang)
            lbl_conq = self._t_seguro("creditos_conquistas", "CONQUISTAS: {qtd}/{total}", "ACHIEVEMENTS: {qtd}/{total}", idioma=lang, qtd=conq_qtd, total=conq_total)

            self._texto(surface, f"{lbl_rf}: {rf}", self.fonte_hud_bold, cor_rf, midleft=(painel_rank.x + 12, painel_rank.y + 13))
            self._texto(surface, f"{lbl_tt}: {tt}  •  {lbl_pts}: {pt}", self.fonte_pequena, BRANCO, midright=(painel_rank.right - 12, painel_rank.y + 13))

            c_max = int(telemetria.get("combo_maximo", 0))
            p_dash = int(telemetria.get("perfect_dashes", 0))
            dfl = int(telemetria.get("deflects", 0))
            spl = int(telemetria.get("wall_splats", 0))
            t_combo = self._t_seguro("creditos_combo_max", "COMBO MÁX: {val}x", "MAX COMBO: {val}x", idioma=lang, val=c_max)
            t_pd = self._t_seguro("creditos_perfect_dash", "PERF. DASH: {val}", "PERF. DASH: {val}", idioma=lang, val=p_dash)
            t_def = self._t_seguro("creditos_deflect", "DEFLECT: {val}", "DEFLECT: {val}", idioma=lang, val=dfl)
            t_spl = self._t_seguro("creditos_splat", "SPLAT: {val}", "SPLAT: {val}", idioma=lang, val=spl)
            self._texto(surface, f"{t_combo}  •  {t_pd}  •  {t_def}  •  {t_spl}", self.fonte_pequena, CIANO, midleft=(painel_rank.x + 12, painel_rank.y + 30))
            self._texto(surface, lbl_conq, self.fonte_pequena, AMARELO, midright=(painel_rank.right - 12, painel_rank.y + 30))

            # Faixa de Desbloqueio Pos-Zerar
            banner_pg = pygame.Rect(painel.x + 18, painel.bottom - 44, painel.width - 36, 32)
            pygame.draw.rect(surface, (14, 34, 26) if campanha_zerada else (18, 22, 34), banner_pg, border_radius=5)
            pygame.draw.rect(surface, (60, 230, 140) if campanha_zerada else (50, 70, 100), banner_pg, 1, border_radius=5)
            if campanha_zerada:
                lbl_unlk = self._t_seguro("creditos_postgame_desbloqueado", "PÓS-ZERAR LIBERADO:", "POST-GAME UNLOCKED:", idioma=lang)
                lbl_itens = self._t_seguro("creditos_postgame_itens", "Extras do McLovin [X] • Maratona Arcade • Seleção Rank S", "McLovin Extras [X] • Arcade Marathon • Rank S Stage Select", idioma=lang)
                self._texto(surface, f"{lbl_unlk} {lbl_itens}", self.fonte_pequena, (100, 250, 165), center=banner_pg.center)
            else:
                lbl_lock = self._t_seguro("creditos_postgame_bloqueado", "Derrote a Fase 11 para liberar os Extras do McLovin [X]", "Clear Stage 11 to unlock McLovin Extras [X]", idioma=lang)
                self._texto(surface, lbl_lock, self.fonte_pequena, (165, 185, 210), center=banner_pg.center)

        # Rodape com instrucoes
        rodape_cr = self._t_seguro("creditos_rodape", "[TAB / <- ->] Créditos/Scorecard   [ESPAÇO/ENTER/ESC] Menu", "[TAB / <- ->] Credits/Scorecard   [SPACE/ENTER/ESC] Menu", idioma=lang)
        self._texto(surface, rodape_cr, self.fonte_hud_bold, (140, 165, 195), center=(LARGURA // 2, 342))

    def desenhar_safe_room(
        self,
        surface: pygame.Surface,
        opcao_sel: int = 0,
        vida_atual: int = 100,
        vida_max: int = 100,
        salvo_recente: bool = False,
        msg_feedback: str = "",
        fala_estranho: str = "",
        tick: int = 0,
    ) -> None:
        """
        Renderiza a Safe Room Multiversal:
        Um refúgio seguro e atmosférico inspirado em Resident Evil, Silent Hill e Alan Wake.
        Contém máquina de escrever para salvar, rádio antigo, iluminação suave e descanso.
        """
        surface.fill((8, 10, 14))

        if getattr(self, "bg_safe_room", None) is not None:
            surface.blit(self.bg_safe_room, (0, 0))
            if (tick // 18) % 2 == 0:
                pygame.draw.circle(surface, (0, 235, 255), (222, 174), 2)
            doc_x, doc_y = 280, 176
            if getattr(self, "_retrato_dr_estranho_sr", None) is not None:
                sp_doc = self._retrato_dr_estranho_sr
                pygame.draw.ellipse(surface, (8, 10, 16), (doc_x - 22, doc_y + sp_doc.get_height() - 4, 44, 10))
                surface.blit(sp_doc, (doc_x - sp_doc.get_width() // 2, doc_y))
            else:
                pygame.draw.ellipse(surface, (0, 0, 0, 110), (doc_x - 12, doc_y + 36, 24, 7))
                pygame.draw.polygon(surface, (180, 30, 30), [(doc_x - 10, doc_y + 10), (doc_x + 10, doc_y + 10), (doc_x + 12, doc_y + 36), (doc_x - 12, doc_y + 36)])
                pygame.draw.rect(surface, (30, 70, 140), (doc_x - 6, doc_y + 12, 12, 22))
                pygame.draw.circle(surface, (255, 215, 0), (doc_x, doc_y + 16), 2)
                pygame.draw.rect(surface, (235, 200, 170), (doc_x - 5, doc_y, 10, 10))
                pygame.draw.rect(surface, (40, 40, 40), (doc_x - 5, doc_y - 3, 10, 4))
                pygame.draw.rect(surface, (200, 200, 210), (doc_x - 6, doc_y - 1, 2, 4))
                pygame.draw.rect(surface, (200, 200, 210), (doc_x + 4, doc_y - 1, 2, 4))
        else:
            # 1. Parede e iluminação ambiente de madeira nobre escura
            pygame.draw.rect(surface, (20, 24, 32), (0, 0, LARGURA, 200))
            # Rodapé e tábuas de madeira
            pygame.draw.rect(surface, (36, 28, 22), (0, 196, LARGURA, 8))
            pygame.draw.rect(surface, (26, 20, 16), (0, 204, LARGURA, ALTURA - 204))
            for tx in range(0, LARGURA, 32):
                cor_tab = (22, 18, 14) if (tx // 32) % 2 == 0 else (28, 22, 18)
                pygame.draw.line(surface, cor_tab, (tx, 204), (tx, ALTURA), 1)

            # 2. Facho de Luz da Lâmpada Pendente (Alan Wake / Resident Evil)
            cx_luz = 180
            raio_cone = 90
            pygame.draw.line(surface, (50, 50, 60), (cx_luz, 0), (cx_luz, 60), 2)
            pygame.draw.polygon(surface, (30, 80, 50), [(cx_luz - 14, 70), (cx_luz + 14, 70), (cx_luz, 60)])
            pygame.draw.circle(surface, (255, 240, 160), (cx_luz, 72), 4)

            pulso_luz = int(math.sin(tick * 0.05) * 6)
            cor_luz = (255, 235, 170, 28 + pulso_luz)
            self._overlay_surf.fill((0, 0, 0, 0))
            pygame.draw.polygon(self._overlay_surf, cor_luz, [(cx_luz, 72), (cx_luz - raio_cone, 204), (cx_luz + raio_cone, 204)])
            surface.blit(self._overlay_surf, (0, 0))

            # 3. Escrivaninha de Madeira com a Máquina de Escrever (Resident Evil)
            mesa_rect = pygame.Rect(cx_luz - 55, 148, 110, 52)
            pygame.draw.rect(surface, (55, 38, 26), mesa_rect)
            pygame.draw.rect(surface, (38, 25, 16), mesa_rect, 2)
            pygame.draw.rect(surface, (45, 30, 20), (mesa_rect.x + 8, mesa_rect.y + 12, 94, 18))
            pygame.draw.rect(surface, (200, 180, 100), (mesa_rect.centerx - 6, mesa_rect.y + 19, 12, 3))
            pygame.draw.rect(surface, (30, 20, 14), (mesa_rect.x + 6, mesa_rect.bottom, 8, 24))
            pygame.draw.rect(surface, (30, 20, 14), (mesa_rect.right - 14, mesa_rect.bottom, 8, 24))

            tw_x = cx_luz - 18
            tw_y = mesa_rect.y - 14
            pygame.draw.rect(surface, (40, 44, 52), (tw_x, tw_y, 36, 16))
            pygame.draw.rect(surface, (25, 28, 34), (tw_x + 2, tw_y + 4, 32, 10))
            pygame.draw.rect(surface, (18, 20, 24), (tw_x - 4, tw_y - 2, 44, 4))
            pygame.draw.rect(surface, (240, 240, 235), (tw_x + 8, tw_y - 8, 20, 8))
            pygame.draw.line(surface, (80, 80, 90), (tw_x + 10, tw_y - 5), (tw_x + 26, tw_y - 5), 1)
            pygame.draw.circle(surface, (20, 20, 24), (tw_x + 44, tw_y + 8), 5)
            pygame.draw.circle(surface, (180, 40, 40), (tw_x + 44, tw_y + 8), 2)

            # 4. Rádio Retrô chiando na estante (Silent Hill)
            estante = pygame.Rect(48, 110, 48, 88)
            pygame.draw.rect(surface, (42, 32, 24), estante)
            pygame.draw.rect(surface, (26, 18, 12), estante, 1)
            rad_rect = pygame.Rect(estante.x + 6, estante.y + 12, 36, 22)
            pygame.draw.rect(surface, (60, 45, 35), rad_rect)
            pygame.draw.rect(surface, (25, 20, 15), rad_rect, 1)
            pygame.draw.circle(surface, (20, 20, 20), (rad_rect.x + 10, rad_rect.y + 11), 6)
            pygame.draw.rect(surface, (0, 220, 255) if (tick // 18) % 2 == 0 else (0, 150, 180), (rad_rect.x + 20, rad_rect.y + 6, 12, 6))
            pygame.draw.line(surface, (160, 170, 180), (rad_rect.right - 4, rad_rect.y), (rad_rect.right + 2, rad_rect.y - 12), 1)

            # 5. Baú Dimensional no Canto
            bau_rect = pygame.Rect(cx_luz + 85, 170, 44, 30)
            pygame.draw.rect(surface, (50, 55, 65), bau_rect)
            pygame.draw.rect(surface, (241, 196, 15), bau_rect, 1)
            pygame.draw.rect(surface, (30, 34, 42), (bau_rect.x + 2, bau_rect.y + 2, bau_rect.width - 4, 8))
            pygame.draw.circle(surface, (241, 196, 15), (bau_rect.centerx, bau_rect.y + 12), 3)

            # 5.1 Máquina de Café Expresso
            cafe_x, cafe_y = mesa_rect.x + 14, mesa_rect.y - 12
            pygame.draw.rect(surface, (180, 50, 50), (cafe_x, cafe_y, 16, 14))
            pygame.draw.rect(surface, (40, 40, 50), (cafe_x, cafe_y, 16, 14), 1)
            pygame.draw.rect(surface, (255, 230, 200), (cafe_x + 4, cafe_y + 8, 8, 4))
            fum_dy = int((tick * 0.8) % 12)
            pygame.draw.line(surface, (220, 230, 255), (cafe_x + 7, cafe_y - 2 - fum_dy), (cafe_x + 9, cafe_y - 5 - fum_dy), 1)

            # 5.2 Doutor Estranho de braços cruzados ao lado da estante
            doc_x, doc_y = 108, 148
            if getattr(self, "_retrato_dr_estranho_sr", None) is not None:
                sp_doc = self._retrato_dr_estranho_sr
                surface.blit(sp_doc, (doc_x - sp_doc.get_width() // 2, doc_y - 6))
            else:
                pygame.draw.ellipse(surface, (0, 0, 0, 110), (doc_x - 12, doc_y + 36, 24, 7))
                pygame.draw.polygon(surface, (180, 30, 30), [(doc_x - 10, doc_y + 10), (doc_x + 10, doc_y + 10), (doc_x + 12, doc_y + 36), (doc_x - 12, doc_y + 36)])
                pygame.draw.rect(surface, (30, 70, 140), (doc_x - 6, doc_y + 12, 12, 22))
                pygame.draw.circle(surface, (255, 215, 0), (doc_x, doc_y + 16), 2)
                pygame.draw.rect(surface, (235, 200, 170), (doc_x - 5, doc_y, 10, 10))
                pygame.draw.rect(surface, (40, 40, 40), (doc_x - 5, doc_y - 3, 10, 4))
                pygame.draw.rect(surface, (200, 200, 210), (doc_x - 6, doc_y - 1, 2, 4))
                pygame.draw.rect(surface, (200, 200, 210), (doc_x + 4, doc_y - 1, 2, 4))

        # Balão de fala do Doutor Estranho (preservado à esquerda do painel de menu)
        if fala_estranho:
            balao_w = min(280, len(fala_estranho) * 6 + 24)
            balao_h = 36
            bx = max(10, min(318 - balao_w, doc_x - balao_w // 2))
            by = max(24, doc_y - balao_h - 14)
            r_balao = pygame.Rect(bx, by, balao_w, balao_h)
            pygame.draw.rect(surface, (14, 20, 32), r_balao)
            pygame.draw.rect(surface, (0, 220, 255), r_balao, 1)
            self._texto_multilinha(surface, fala_estranho, self.fonte_pequena, (230, 245, 255), r_balao.inflate(-10, -6), espacamento=2)

        # 6. Painel de Controle e Menu do Refúgio Seguro (Coluna Direita)
        painel = pygame.Rect(324, 18, 304, 298)
        self._desenhar_moldura_pixel_art(surface, painel, cor_primaria=(241, 196, 15), cor_fundo=(14, 18, 28), cor_sombra=(6, 8, 14), borda_pixel=2)

        # Cabeçalho da Safe Room
        self._texto(surface, "SALA DE DESCANSO", self.fonte_media, AMARELO, center=(painel.centerx, painel.y + 15))
        cor_hp = VERDE if vida_atual >= vida_max else AMARELO
        self._texto(surface, f"REFÚGIO MULTIVERSAL   |   SAÚDE: {vida_atual}/{vida_max} HP", self.fonte_hud_bold, cor_hp, center=(painel.centerx, painel.y + 32))
        self._texto(surface, '"A tensão se dissipa... Você está seguro aqui."', self.fonte_pequena, (150, 175, 205), center=(painel.centerx, painel.y + 46), sombra=False)
        pygame.draw.line(surface, (40, 55, 80), (painel.x + 14, painel.y + 55), (painel.right - 14, painel.y + 55), 1)

        # Opções interativas expandidas (Padrão Hallmark)
        opcoes = [
            ("1. CAFÉ EXPRESSO CÓSMICO", "Toma um gole reconfortante (+15 HP)"),
            ("2. MÁQUINA DE ESCREVER", "Registra o progresso na fita de tinta"),
            ("3. JUKEBOX MULTIVERSAL", "Sintoniza a trilha sonora das dimensões"),
            ("4. FALAR COM DR. ESTRANHO", "Conselhos e comentários do Mago Supremo"),
            ("5. ATRAVESSAR O PORTAL", "Avança para a Dimensão 06 (Vingadores)"),
        ]

        y_opt = painel.y + 61
        for idx_o, (titulo, subtitulo) in enumerate(opcoes):
            sel_o = (idx_o == opcao_sel)
            r_opt = pygame.Rect(painel.x + 10, y_opt, painel.width - 20, 32)

            if sel_o:
                pygame.draw.rect(surface, (30, 55, 95), r_opt)
                pygame.draw.rect(surface, AMARELO, r_opt, 1)
                blink = (tick // 14) % 2 == 0
                if blink:
                    self._texto(surface, "►", self.fonte_hud_bold, AMARELO, topleft=(r_opt.x + 6, r_opt.y + 8), sombra=False)
                self._texto(surface, titulo, self.fonte_hud_bold, BRANCO, topleft=(r_opt.x + 20, r_opt.y + 5))
                self._texto(surface, subtitulo, self.fonte_pequena, (255, 230, 120), topleft=(r_opt.x + 20, r_opt.y + 18))
            else:
                pygame.draw.rect(surface, (18, 22, 34), r_opt)
                pygame.draw.rect(surface, (35, 45, 65), r_opt, 1)
                self._texto(surface, titulo, self.fonte_hud_bold, (180, 190, 210), topleft=(r_opt.x + 14, r_opt.y + 5))
                self._texto(surface, subtitulo, self.fonte_pequena, (120, 135, 160), topleft=(r_opt.x + 14, r_opt.y + 18))

            y_opt += 36

        pygame.draw.line(surface, (40, 55, 80), (painel.x + 14, painel.y + 246), (painel.right - 14, painel.y + 246), 1)

        # Feedback de ação ou save
        if msg_feedback:
            self._texto(surface, msg_feedback, self.fonte_pequena, (80, 255, 140), center=(painel.centerx, painel.y + 266))
        elif salvo_recente:
            self._texto(surface, "* PROGRESSO REGISTRADO NA FITA DE TINTA! *", self.fonte_pequena, (80, 255, 140), center=(painel.centerx, painel.y + 266))
        else:
            self._texto(surface, "Refugie-se, tome café e prepare-se para a Dimensão 06.", self.fonte_pequena, (120, 145, 175), center=(painel.centerx, painel.y + 266))

        # Rodapé de controles
        self._texto(surface, "[W/S / SETAS] Navegar   [ENTER] Confirmar Ação", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

    def desenhar_efeito_slowmo(
        self,
        surface: pygame.Surface,
        slowmo_timer: int,
        slowmo_max: int = 22,
        texto: str = "",
        cor: tuple[int, int, int] = (255, 215, 40),
    ) -> None:
        """Renderiza tarjas cinemáticas widescreen e flash de impacto durante o Slow-Motion Finisher."""
        if slowmo_timer <= 0:
            return

        prog = max(0.0, min(1.0, slowmo_timer / max(1, slowmo_max)))
        altura_tarja = max(2, int(round(14 * math.sin(prog * math.pi))))

        # Tarjas widescreen cinemáticas (abaixo do HUD de 28px e na base da tela)
        pygame.draw.rect(surface, (6, 8, 14), (0, 28, LARGURA, altura_tarja))
        pygame.draw.rect(surface, (6, 8, 14), (0, ALTURA - altura_tarja, LARGURA, altura_tarja))
        pygame.draw.line(surface, cor, (0, 28 + altura_tarja), (LARGURA, 28 + altura_tarja), 1)
        pygame.draw.line(surface, cor, (0, ALTURA - altura_tarja), (LARGURA, ALTURA - altura_tarja), 1)

        # Flash sutil de impacto nos primeiros frames do golpe fatal
        if slowmo_timer >= slowmo_max - 4:
            self._overlay_surf.fill((*cor[:3], 38))
            surface.blit(self._overlay_surf, (0, 0))

        if texto:
            larg_b = max(140, len(texto) * 7 + 24)
            rx = (LARGURA - larg_b) // 2
            ry = ALTURA - altura_tarja - 22
            pygame.draw.rect(surface, (10, 14, 24), (rx, ry, larg_b, 18))
            pygame.draw.rect(surface, cor, (rx, ry, larg_b, 18), 1)
            self._texto(surface, texto, self.fonte_hud_bold, cor, center=(LARGURA // 2, ry + 9))

    def desenhar_overlay_attract_mode(
        self,
        surface: pygame.Surface,
        tick: int = 0,
    ) -> None:
        """Renderiza o letreiro retrô de fliperama anos 90 durante a demonstração automática (Attract Mode)."""
        # Faixa superior de demonstração arcade
        top_rect = pygame.Rect(LARGURA // 2 - 155, 34, 310, 22)
        self._desenhar_moldura_pixel_art(
            surface,
            top_rect,
            cor_primaria=AMARELO,
            cor_fundo=(12, 16, 28),
            cor_sombra=(4, 6, 12),
            borda_pixel=2,
        )
        self._texto(
            surface,
            "[ MODO DEMONSTRACAO ARCADE - UNIESP ]",
            self.fonte_hud_bold,
            AMARELO,
            center=top_rect.center,
        )

        # Faixa inferior piscante clássica "PRESS START / QUALQUER TECLA"
        if (tick // 18) % 2 == 0:
            bot_rect = pygame.Rect(LARGURA // 2 - 170, ALTURA - 34, 340, 22)
            self._desenhar_moldura_pixel_art(
                surface,
                bot_rect,
                cor_primaria=CIANO,
                cor_fundo=(10, 14, 24),
                cor_sombra=(4, 6, 12),
                borda_pixel=2,
            )
            self._texto(
                surface,
                "PRESSIONE QUALQUER TECLA PARA JOGAR",
                self.fonte_hud_bold,
                BRANCO,
                center=bot_rect.center,
            )

    def desenhar_vinheta_critica(
        self,
        surface: pygame.Surface,
        player: Any,
        tick: int = 0,
    ) -> None:
        """
        Renderiza pulso periférico carmesim quando HP do jogador está crítico (<= 30%),
        reutilizando uma única superfície cacheada (zero alocação de Surface por frame).
        """
        vida = int(getattr(player, "vida", 0))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        if vida <= 0 or vida > vida_max * 0.30:
            return

        w, h = surface.get_size()
        if self._surf_vinheta_critica is None or self._surf_vinheta_critica.get_size() != (w, h):
            v_surf = pygame.Surface((w, h), pygame.SRCALPHA)
            v_surf.fill((0, 0, 0, 0))
            camadas = 6
            for i in range(camadas):
                esp = (camadas - i) * 3
                alfa = max(12, 72 - i * 10)
                pygame.draw.rect(v_surf, (205, 18, 32, alfa), (i * 2, i * 2, w - i * 4, h - i * 4), esp)
            self._surf_vinheta_critica = v_surf

        pulso = 0.55 + 0.45 * math.sin(tick * 0.16)
        self._surf_vinheta_critica.set_alpha(max(80, min(255, int(255 * pulso))))
        surface.blit(self._surf_vinheta_critica, (0, 0))

    def desenhar_abertura_pre_menu(
        self,
        surface: pygame.Surface,
        tick: int = 0,
        timer: int = 0,
        duracao_total: int = 450,
        etapa: int = 0,
    ) -> None:
        """
        Renderiza a abertura cinematográfica/arcade pré-menu em 3 atos sem alocar
        pygame.Surface por frame após o warm-up.
        """
        etapa_segura = max(0, min(2, int(etapa)))
        cx = LARGURA // 2

        # Fundo 16-bit ilustrado por ato (Gemini Art Pack) ou gradiente cósmico fallback
        bg_ato = getattr(self, "bgs_abertura", {}).get(etapa_segura + 1)
        if bg_ato is not None:
            surface.blit(bg_ato, (0, 0))
            if getattr(self, "_surf_veu_abertura", None) is not None:
                surface.blit(self._surf_veu_abertura, (0, 0))
        else:
            surface.fill((7, 9, 17))
            for fa in range(0, ALTURA, 12):
                fator = fa / float(ALTURA)
                cor_faixa = (
                    int(10 * (1.0 - fator) + 5 * fator),
                    int(14 * (1.0 - fator) + 7 * fator),
                    int(26 * (1.0 - fator) + 15 * fator),
                )
                pygame.draw.rect(surface, cor_faixa, (0, fa, LARGURA, 12))

        if getattr(self, "_surf_godrays_hk", None) is not None:
            surface.blit(self._surf_godrays_hk, (0, 0))

        # Campo estelar determinístico em 2 camadas (zero alocação)
        for i in range(28):
            sx = (i * 53 + int(tick * (0.35 + (i % 3) * 0.2))) % LARGURA
            sy = 26 + ((i * 31 + (i % 5) * 19) % (ALTURA - 70))
            cor_s = (0, 230, 255) if i % 3 == 0 else ((241, 196, 15) if i % 4 == 0 else (180, 200, 230))
            tam_s = 2 if i % 5 == 0 else 1
            pygame.draw.rect(surface, cor_s, (sx, sy, tam_s, tam_s))

        # --- Ato Visual da Abertura ---
        if etapa_segura == 0:
            # Etapa 0: Selo Acadêmico UNIESP & Portal Multiversal
            cy_p = 136
            for i in range(16):
                ang = math.radians(i * 22.5 + tick * 2.2)
                r_arc = 54 + 5 * math.sin(tick * 0.1 + i)
                ax = round(cx + math.cos(ang) * r_arc)
                ay = round(cy_p + math.sin(ang) * r_arc)
                pygame.draw.rect(surface, (255, 175, 40) if i % 2 == 0 else CIANO, (ax - 1, ay - 1, 3, 3))

            if getattr(self, "sprite_portal_estranho", None) is not None:
                p_rect = self.sprite_portal_estranho.get_rect(center=(cx, cy_p))
                surface.blit(self.sprite_portal_estranho, p_rect)
            else:
                pygame.draw.circle(surface, (255, 145, 30), (cx, cy_p), 40, 2)
                pygame.draw.circle(surface, CIANO, (cx, cy_p), 31, 1)

            if getattr(self, "simbolo_vitoria", None) is not None:
                s_rect = self.simbolo_vitoria.get_rect(center=(cx, cy_p))
                surface.blit(self.simbolo_vitoria, s_rect)

            badge = pygame.Rect(cx - 156, 204, 312, 24)
            pygame.draw.rect(surface, (12, 18, 32), badge, border_radius=4)
            pygame.draw.rect(surface, AMARELO, badge, 1, border_radius=4)
            self._texto(
                surface,
                "UNIESP • SISTEMAS DE INFORMAÇÃO",
                self.fonte_hud_bold,
                AMARELO,
                center=badge.center,
            )
            self._texto(
                surface,
                "APRESENTA UMA PRODUÇÃO MULTIVERSE ARCADE",
                self.fonte_hud,
                (195, 225, 245),
                center=(cx, 248),
            )

        elif etapa_segura == 1:
            # Etapa 1: A Identidade Falsa do Havaí & 11 Dimensões em Colapso
            card = pygame.Rect(cx - 122, 74, 244, 124)
            for idx_d in range(11):
                ang_d = math.radians(idx_d * (360.0 / 11.0) + tick * 1.4)
                dx_d = round(cx + math.cos(ang_d) * 168)
                dy_d = round(136 + math.sin(ang_d) * 68)
                cor_orb = CIANO if idx_d % 2 == 0 else AMARELO
                pygame.draw.circle(surface, cor_orb, (dx_d, dy_d), 3)
                pygame.draw.circle(surface, BRANCO, (dx_d, dy_d), 1)

            pygame.draw.rect(surface, (228, 236, 248), card, border_radius=5)
            pygame.draw.rect(surface, (35, 105, 205), card, 2, border_radius=5)
            pygame.draw.rect(surface, (35, 105, 205), (card.x + 2, card.y + 4, card.width - 4, 20))
            self._texto(surface, "HAWAII  •  DRIVER LICENSE", self.fonte_hud_bold, BRANCO, center=(cx, card.y + 14), sombra=False)

            foto = pygame.Rect(card.x + 12, card.y + 34, 46, 56)
            pygame.draw.rect(surface, (18, 24, 38), foto, border_radius=3)
            pygame.draw.rect(surface, (70, 120, 195), foto, 1, border_radius=3)
            if getattr(self, "retrato_mclovin", None) is not None:
                r_ret = self.retrato_mclovin.get_rect(center=foto.center)
                surface.blit(self.retrato_mclovin, r_ret)
            else:
                pygame.draw.circle(surface, (240, 210, 175), (foto.centerx, foto.y + 20), 10)
                pygame.draw.rect(surface, (36, 112, 130), (foto.x + 8, foto.y + 32, 30, 20))

            if getattr(self, "_surf_selo_hawai", None) is None:
                selo_surf = pygame.Surface((44, 44), pygame.SRCALPHA)
                pygame.draw.circle(selo_surf, (55, 80, 125, 45), (22, 22), 20, 1)
                pygame.draw.circle(selo_surf, (55, 80, 125, 35), (22, 22), 16, 1)
                pygame.draw.circle(selo_surf, (55, 80, 125, 25), (22, 22), 10)
                self._surf_selo_hawai = selo_surf
            surface.blit(self._surf_selo_hawai, (card.right - 56, card.bottom - 52))

            x_info = card.x + 68
            self._texto(surface, "NAME: McLOVIN", self.fonte_hud_bold, (20, 32, 56), topleft=(x_info, card.y + 36), sombra=False)
            self._texto(surface, "AGE: 21 • HONOLULU", self.fonte_hud, (35, 75, 145), topleft=(x_info, card.y + 56), sombra=False)
            self._texto(surface, "MAGO TERRA-616", self.fonte_hud_bold, (185, 32, 48), topleft=(x_info, card.y + 76), sombra=False)

            selo_21 = pygame.Rect(card.right - 36, card.bottom - 26, 26, 18)
            pygame.draw.rect(surface, AMARELO, selo_21, border_radius=2)
            pygame.draw.rect(surface, (165, 120, 15), selo_21, 1, border_radius=2)
            self._texto(surface, "21", self.fonte_hud_bold, (35, 25, 10), center=selo_21.center, sombra=False)

            self._texto(
                surface,
                "1 IDENTIDADE FALSA DO HAVAÍ",
                self.fonte_grande,
                AMARELO,
                center=(cx, 224),
            )
            self._texto(
                surface,
                "11 DIMENSÕES EM COLAPSO NO MULTIVERSO",
                self.fonte_hud_bold,
                CIANO,
                center=(cx, 252),
            )

        else:
            # Etapa 2: Logo Oficial FAKE ID & Clímax Pré-Menu sobre a Fenda Cósmica
            if getattr(self, "logo_fake_id", None) is not None:
                r_logo = self.logo_fake_id.get_rect(center=(cx, 118))
                if getattr(self, "_sombra_logo_fake_id", None) is not None:
                    surface.blit(self._sombra_logo_fake_id, (r_logo.x + 2, r_logo.y + 3))
                surface.blit(self.logo_fake_id, r_logo)
            else:
                self._texto(surface, "FAKE ID", self.fonte_titulo, AMARELO, center=(cx, 118))

            self._texto(
                surface,
                "A RUPTURA DO MULTIVERSO",
                self.fonte_grande,
                (255, 225, 110),
                center=(cx, 178),
            )
            self._texto(
                surface,
                "HONOLULU  •  TERRA-616  •  11 DIMENSÕES",
                self.fonte_hud,
                (180, 215, 245),
                center=(cx, 206),
            )

            piscando = (tick // 16) % 2 == 0
            cor_pill = AMARELO if piscando else CIANO
            pill = pygame.Rect(cx - 156, 232, 312, 24)
            pygame.draw.rect(surface, (10, 16, 30), pill, border_radius=4)
            pygame.draw.rect(surface, cor_pill, pill, 1, border_radius=4)
            self._texto(
                surface,
                "PRESSIONE [ESPAÇO / ENTER] PARA CONTINUAR",
                self.fonte_hud_bold,
                BRANCO if piscando else CIANO,
                center=pill.center,
            )

        # Vinheta e tarjas cinematográficas superiores/inferiores
        if getattr(self, "_surf_vinheta_hk", None) is not None:
            surface.blit(self._surf_vinheta_hk, (0, 0))

        pygame.draw.rect(surface, (4, 6, 12), (0, 0, LARGURA, 20))
        pygame.draw.line(surface, (35, 65, 105), (0, 20), (LARGURA, 20), 1)

        pygame.draw.rect(surface, (4, 6, 12), (0, ALTURA - 38, LARGURA, 38))
        pygame.draw.line(surface, (35, 65, 105), (0, ALTURA - 38), (LARGURA, ALTURA - 38), 1)

        # Indicador de progresso das 3 etapas da abertura
        total_pills_w = 18 + 8 + 8 + 16
        x_pill = cx - total_pills_w // 2
        for idx_p in range(3):
            ativo = idx_p == etapa_segura
            pw = 18 if ativo else 8
            cor_p = AMARELO if ativo else (70, 95, 130)
            pygame.draw.rect(surface, cor_p, (x_pill, ALTURA - 29, pw, 4), border_radius=2)
            x_pill += pw + 8

        self._texto(
            surface,
            "[ESPAÇO / ENTER] Avançar   •   [ESC] Pular Intro",
            self.fonte_hud_bold,
            (175, 205, 235),
            center=(cx, ALTURA - 12),
        )

        # Transição suave de entrada/saída entre atos usando superfície pré-alocada
        dur_etapa = max(1, int(duracao_total) // 3)
        etapa_t = max(0, timer - etapa_segura * dur_etapa) % dur_etapa
        alfa_fade = 0
        if etapa_t < 14:
            alfa_fade = int(255 * (1.0 - etapa_t / 14.0))
        elif etapa_t > dur_etapa - 14:
            alfa_fade = int(255 * ((etapa_t - (dur_etapa - 14)) / 14.0))
        if alfa_fade > 0 and getattr(self, "_surf_fade_abertura", None) is not None:
            self._surf_fade_abertura.set_alpha(max(0, min(255, alfa_fade)))
            surface.blit(self._surf_fade_abertura, (0, 0))

    # ------------------------------------------------------------------ Sprint 3: Save Slots, Extras, Dojo & Diegetic Prompts
    @staticmethod
    def _formatar_tempo_slot(tempo_val: Any) -> str:
        """Formata segundos ou string já formatada para HH:MM:SS / MM:SS."""
        if isinstance(tempo_val, str) and tempo_val.strip():
            return tempo_val.strip()
        try:
            total_seg = max(0, int(float(tempo_val or 0)))
        except (TypeError, ValueError):
            total_seg = 0
        horas = total_seg // 3600
        minutos = (total_seg % 3600) // 60
        segundos = total_seg % 60
        if horas > 0:
            return f"{horas:02d}:{minutos:02d}:{segundos:02d}"
        return f"{minutos:02d}:{segundos:02d}"

    def desenhar_slots_save(
        self,
        surface: pygame.Surface,
        slots_info: list[dict[str, Any] | None] | tuple[dict[str, Any] | None, ...] | None,
        slot_selecionado: int = 0,
        tick: int = 0,
        idioma: str | None = None,
    ) -> None:
        """Modal '3 Carteiras de Identidade' (Save Slots) com %, tempo total, rank médio e mascotes."""
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        self._overlay(surface, (6, 10, 20, 225))
        pygame.draw.rect(surface, (36, 54, 88), (6, 6, LARGURA - 12, ALTURA - 12), 1, border_radius=6)

        titulo = self._t_seguro("slots_titulo", "3 CARTEIRAS DE IDENTIDADE", "3 FAKE ID SAVE SLOTS", idioma=lang)
        subtitulo = self._t_seguro(
            "slots_subtitulo",
            "SELECIONE UMA IDENTIDADE DO HAVAÍ",
            "SELECT A HAWAII DRIVER'S LICENSE",
            idioma=lang,
        )
        self._texto(surface, titulo, self.fonte_grande, AMARELO, center=(LARGURA // 2, 24))
        self._texto(surface, subtitulo, self.fonte_pequena, CIANO, center=(LARGURA // 2, 44))

        lista_slots = list(slots_info) if slots_info is not None else []
        while len(lista_slots) < 3:
            lista_slots.append(None)

        largura_card = 184
        altura_card = 216
        gap = 16
        x_inicial = (LARGURA - (largura_card * 3 + gap * 2)) // 2
        y_base = 70

        for idx in range(3):
            dados = lista_slots[idx] if isinstance(lista_slots[idx], dict) else {}
            selecionado = (idx == slot_selecionado)
            x = x_inicial + idx * (largura_card + gap)
            y = y_base - (4 if selecionado else 0)
            card = pygame.Rect(x, y, largura_card, altura_card)

            sombra = self._obter_sombra_arredondada(card.width, card.height, 110 if selecionado else 60, 7)
            surface.blit(sombra, (card.x + 2, card.y + 4))

            ocupado = bool(
                dados.get("ocupado")
                or dados.get("existe")
                or dados.get("tem_save")
                or (dados.get("progresso_pct", 0) or 0) > 0
                or (dados.get("fase_atual", 0) or 0) > 0
            )

            cor_fundo = (16, 26, 46) if selecionado else (12, 18, 32)
            cor_borda = AMARELO if selecionado else (42, 62, 96)
            pygame.draw.rect(surface, cor_fundo, card, border_radius=7)
            pygame.draw.rect(surface, cor_borda, card, 2 if selecionado else 1, border_radius=7)

            # Faixa estilo Carteira do Havaí
            faixa = pygame.Rect(card.x + 2, card.y + 2, card.width - 4, 24)
            pygame.draw.rect(surface, (24, 58, 98) if selecionado else (18, 32, 56), faixa, border_top_left_radius=6, border_top_right_radius=6)
            pygame.draw.line(surface, CIANO if selecionado else (50, 75, 115), (card.x + 4, faixa.bottom), (card.right - 4, faixa.bottom), 1)

            self._texto(surface, f"FAKE ID #{idx + 1}", self.fonte_hud_bold, AMARELO if selecionado else BRANCO, midleft=(card.x + 10, faixa.centery))

            if ocupado:
                pct_val = dados.get("progresso_pct", dados.get("porcentagem", dados.get("pct", 0)))
                try:
                    pct_num = max(0.0, min(100.0, float(pct_val or 0)))
                except (TypeError, ValueError):
                    pct_num = 0.0
                self._texto(surface, f"{pct_num:.0f}%", self.fonte_hud_bold, VERDE, midright=(card.right - 10, faixa.centery))

                # Barra de progresso do save
                barra_bg = pygame.Rect(card.x + 12, faixa.bottom + 12, card.width - 24, 6)
                pygame.draw.rect(surface, (22, 32, 52), barra_bg, border_radius=3)
                fill_w = int((barra_bg.width * pct_num) / 100.0)
                if fill_w > 0:
                    pygame.draw.rect(surface, CIANO, (barra_bg.x, barra_bg.y, fill_w, barra_bg.height), border_radius=3)

                tempo_str = self._formatar_tempo_slot(dados.get("tempo_total", dados.get("tempo", 0)))
                rank_medio = str(dados.get("rank_medio", dados.get("rank", "-")) or "-").upper()
                cor_rank = AMARELO if rank_medio == "S" else VERDE if rank_medio == "A" else CIANO if rank_medio == "B" else BRANCO

                mascotes_raw = dados.get("mascotes", [])
                if isinstance(mascotes_raw, (list, tuple, set)):
                    mascotes_lista = [str(m) for m in mascotes_raw if m]
                    mascotes_txt = ", ".join(mascotes_lista[:2]) + (f" +{len(mascotes_lista) - 2}" if len(mascotes_lista) > 2 else "")
                    if not mascotes_txt:
                        mascotes_txt = "0/4"
                else:
                    mascotes_txt = str(mascotes_raw or "0/4")

                lbl_tempo = "TIME" if lang == "en" else "TEMPO"
                lbl_rank = "AVG RANK" if lang == "en" else "RANK MÉDIO"
                lbl_masc = "MASCOTS" if lang == "en" else "MASCOTES"

                y_info = barra_bg.bottom + 20
                self._texto(surface, lbl_tempo, self.fonte_pequena, CINZA, topleft=(card.x + 12, y_info))
                self._texto(surface, tempo_str, self.fonte_hud_bold, BRANCO, topright=(card.right - 12, y_info - 1))

                y_info += 28
                self._texto(surface, lbl_rank, self.fonte_pequena, CINZA, topleft=(card.x + 12, y_info))
                self._texto(surface, rank_medio, self.fonte_media, cor_rank, topright=(card.right - 12, y_info - 3))

                y_info += 30
                self._texto(surface, lbl_masc, self.fonte_pequena, CINZA, topleft=(card.x + 12, y_info))
                self._texto(surface, mascotes_txt, self.fonte_pequena, AMARELO, topleft=(card.x + 12, y_info + 15))

                acao_txt = "[ENTER] CONTINUE" if lang == "en" else "[ENTER] CARREGAR"
                self._texto(surface, acao_txt, self.fonte_pequena, CIANO if selecionado else CINZA, center=(card.centerx, card.bottom - 16))
            else:
                vazio_lbl = "EMPTY" if lang == "en" else "VAZIO"
                self._texto(surface, vazio_lbl, self.fonte_pequena, CINZA, midright=(card.right - 10, faixa.centery))
                msg_vazio = "EMPTY FAKE ID" if lang == "en" else "CARTEIRA EM BRANCO"
                self._texto(surface, msg_vazio, self.fonte_hud_bold, (145, 160, 185), center=(card.centerx, card.centery - 8))
                novo_lbl = "[ENTER] NEW GAME" if lang == "en" else "[ENTER] NOVA CAMPANHA"
                self._texto(surface, novo_lbl, self.fonte_pequena, AMARELO if selecionado else CINZA, center=(card.centerx, card.centery + 18))

        rodape = (
            "[A/D] Select   [ENTER] Load   [DEL] Erase   [ESC] Back"
            if lang == "en"
            else "[A/D] Selecionar   [ENTER] Carregar   [DEL] Apagar   [ESC] Voltar"
        )
        self._texto(surface, rodape, self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_extras_mclovin(
        self,
        surface: pygame.Surface,
        extras: dict[str, bool] | list[Any] | None,
        selecionado: int = 0,
        desbloqueado: bool | dict[str, bool] | set[str] | list[str] = True,
        tick: int = 0,
        idioma: str | None = None,
    ) -> None:
        """Painel 'Extras do McLovin': Cabeção, Turbo 1.35x (trava Hall da Fama), Espelho e Festa em Honolulu."""
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        self._overlay(surface, (8, 10, 22, 228))
        pygame.draw.rect(surface, (45, 65, 100), (6, 6, LARGURA - 12, ALTURA - 12), 1, border_radius=6)

        titulo = "McLOVIN'S EXTRAS" if lang == "en" else "EXTRAS DO McLOVIN"
        self._texto(surface, titulo, self.fonte_grande, AMARELO, center=(LARGURA // 2, 24))

        # Normaliza estado de ativação dos 4 extras
        estado_extras: dict[str, bool] = {}
        if isinstance(extras, dict):
            for k, v in extras.items():
                estado_extras[str(k).strip().lower()] = bool(v)
        elif isinstance(extras, (list, tuple, set)):
            for item in extras:
                if isinstance(item, dict):
                    chave = str(item.get("id") or item.get("nome") or "").strip().lower()
                    if chave:
                        estado_extras[chave] = bool(item.get("ativo", False))
                else:
                    estado_extras[str(item).strip().lower()] = True

        definicoes = [
            (
                ("cabecao", "cabeção", "big_head"),
                "BIG HEAD" if lang == "en" else "Cabeção",
                "Enlarges McLovin's head in all dimensions." if lang == "en" else "Deixa a cabeça do McLovin gigante nas fases.",
                False,
            ),
            (
                ("turbo", "turbo_135", "turbo 1.35x"),
                "Turbo 1.35x",
                "1.35x game speed." if lang == "en" else "Velocidade de jogo acelerada em 1.35x.",
                True,
            ),
            (
                ("espelho", "mirror"),
                "MIRROR MODE" if lang == "en" else "Espelho",
                "Mirrors the arena horizontally." if lang == "en" else "Inverte horizontalmente toda a arena.",
                False,
            ),
            (
                ("honolulu", "festa_honolulu", "festa em honolulu", "festa"),
                "HONOLULU PARTY" if lang == "en" else "Festa em Honolulu",
                "Confetti and neon party glow." if lang == "en" else "Confetes festivos e clima neon de formatura.",
                False,
            ),
        ]

        y_ini = 64
        row_h = 52
        row_gap = 8

        for idx, (aliases, nome, desc, trava_hall) in enumerate(definicoes):
            y = y_ini + idx * (row_h + row_gap)
            rect = pygame.Rect(48, y, LARGURA - 96, row_h)
            sel = (idx == selecionado)

            if isinstance(desbloqueado, bool):
                item_desbloq = desbloqueado
            elif isinstance(desbloqueado, dict):
                item_desbloq = any(bool(desbloqueado.get(a, False)) for a in aliases)
            elif isinstance(desbloqueado, (set, list, tuple)):
                norm_set = {str(x).strip().lower() for x in desbloqueado}
                item_desbloq = any(a in norm_set for a in aliases)
            else:
                item_desbloq = bool(desbloqueado)

            ativo = any(estado_extras.get(a, False) for a in aliases)

            sombra = self._obter_sombra_arredondada(rect.width, rect.height, 80 if sel else 40, 6)
            surface.blit(sombra, (rect.x + 2, rect.y + 3))

            cor_bg = (20, 34, 60) if sel else (13, 20, 34)
            cor_bd = AMARELO if sel else (38, 56, 86)
            pygame.draw.rect(surface, cor_bg, rect, border_radius=6)
            pygame.draw.rect(surface, cor_bd, rect, 2 if sel else 1, border_radius=6)

            if sel:
                self._texto(surface, "►", self.fonte_hud_bold, CIANO, midleft=(rect.x + 10, rect.centery))

            x_txt = rect.x + 28
            self._texto(surface, nome, self.fonte_hud_bold, BRANCO if item_desbloq else CINZA, topleft=(x_txt, rect.y + 8))
            self._texto(surface, desc, self.fonte_pequena, (165, 180, 205) if item_desbloq else (100, 110, 125), topleft=(x_txt, rect.y + 27))

            if trava_hall:
                aviso_txt = "LOCKS HALL OF FAME" if lang == "en" else "TRAVA HALL DA FAMA"
                badge_w = self.fonte_pequena.size(aviso_txt)[0] + 12
                badge_r = pygame.Rect(rect.right - badge_w - 86, rect.y + 7, badge_w, 16)
                pygame.draw.rect(surface, (65, 22, 22), badge_r, border_radius=4)
                pygame.draw.rect(surface, VERMELHO, badge_r, 1, border_radius=4)
                self._texto(surface, aviso_txt, self.fonte_pequena, (255, 165, 150), center=badge_r.center, sombra=False)

            if not item_desbloq:
                pill_txt = "LOCKED" if lang == "en" else "BLOQUEADO"
                cor_pill = (160, 110, 110)
            elif ativo:
                pill_txt = "ON" if lang == "en" else "LIGADO"
                cor_pill = VERDE
            else:
                pill_txt = "OFF" if lang == "en" else "DESLIGADO"
                cor_pill = (140, 150, 170)

            pill_r = pygame.Rect(rect.right - 78, rect.centery - 10, 66, 20)
            pygame.draw.rect(surface, (10, 16, 28), pill_r, border_radius=4)
            pygame.draw.rect(surface, cor_pill, pill_r, 1, border_radius=4)
            self._texto(surface, pill_txt, self.fonte_pequena, cor_pill, center=pill_r.center, sombra=False)

        if desbloqueado is False:
            aviso_lock = (
                "BEAT THE CAMPAIGN ONCE TO UNLOCK EXTRAS"
                if lang == "en"
                else "ZERE A CAMPANHA PARA DESBLOQUEAR OS EXTRAS"
            )
            self._texto(surface, aviso_lock, self.fonte_pequena, AMARELO, center=(LARGURA // 2, 308))

        rodape = (
            "W/S: Select   SPACE/ENTER: Toggle   ESC: Back"
            if lang == "en"
            else "W/S: Selecionar   ESPAÇO/ENTER: Alternar   ESC: Voltar"
        )
        self._texto(surface, rodape, self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_prompt_diegetico(
        self,
        surface: pygame.Surface,
        x: int | float,
        y: int | float,
        texto: str,
        alpha: int = 255,
    ) -> None:
        """Renderiza prompt diegético 14px acima do McLovin com alpha suave e zero-alloc pós-warmup."""
        alpha_clamped = max(0, min(255, int(alpha)))
        if alpha_clamped <= 0 or not texto:
            return

        txt_str = str(texto)
        tw, th = self.fonte_pequena.size(txt_str)
        pw = max(24, tw + 14)
        ph = max(16, th + 6)

        buf = getattr(self, "_surf_prompt_diegetico", None)
        if buf is None or buf.get_width() < pw or buf.get_height() < ph:
            buf = pygame.Surface((max(pw, 220), max(ph, 24)), pygame.SRCALPHA)
            self._surf_prompt_diegetico = buf

        sub_rect = pygame.Rect(0, 0, pw, ph)
        buf.fill((0, 0, 0, 0))
        pygame.draw.rect(buf, (10, 16, 30, 220), sub_rect, border_radius=5)
        pygame.draw.rect(buf, (0, 230, 255, 255), sub_rect, 1, border_radius=5)
        self._texto(buf, txt_str, self.fonte_pequena, BRANCO, center=sub_rect.center, sombra=True)

        buf.set_alpha(alpha_clamped)
        dest_x = int(round(x)) - pw // 2
        dest_y = int(round(y)) - 14 - ph // 2
        surface.blit(buf, (dest_x, dest_y), area=sub_rect)

    def desenhar_hud_dojo(
        self,
        surface: pygame.Surface,
        ultimo_hit: int | float,
        dps: float,
        combo: int,
        arma_atual: str,
        tick: int = 0,
        idioma: str | None = None,
    ) -> None:
        """HUD compacto da arena de treino (Dojo 'Boneco Havaiano') com zero-alloc pós-warmup."""
        lang = (idioma or idiomas.obter_idioma_atual() or "pt").strip().lower()
        buf = getattr(self, "_surf_hud_dojo", None)
        if buf is None:
            buf = pygame.Surface((188, 76), pygame.SRCALPHA)
            self._surf_hud_dojo = buf

        buf.fill((0, 0, 0, 0))
        w, h = buf.get_size()
        painel = pygame.Rect(0, 0, w, h)
        pygame.draw.rect(buf, (10, 16, 28, 218), painel, border_radius=6)
        pygame.draw.rect(buf, (0, 210, 240, 230), painel, 1, border_radius=6)

        cabecalho = "DOJO • HAWAIIAN DUMMY" if lang == "en" else "DOJO • BONECO HAVAIANO"
        self._texto(buf, cabecalho, self.fonte_pequena, AMARELO, center=(w // 2, 11), sombra=False)
        pygame.draw.line(buf, (38, 62, 98), (8, 20), (w - 8, 20), 1)

        lbl_hit = "LAST HIT:" if lang == "en" else "ÚLTIMO HIT:"
        lbl_dps = "DPS:"
        lbl_combo = "COMBO:"
        lbl_arma = "WEAPON:" if lang == "en" else "ARMA:"

        try:
            hit_val = f"{float(ultimo_hit):.0f}"
        except (TypeError, ValueError):
            hit_val = str(ultimo_hit)
        try:
            dps_val = f"{float(dps):.1f}"
        except (TypeError, ValueError):
            dps_val = str(dps)

        self._texto(buf, lbl_hit, self.fonte_pequena, CINZA, topleft=(8, 24), sombra=False)
        self._texto(buf, hit_val, self.fonte_pequena, BRANCO, topright=(92, 24), sombra=False)

        self._texto(buf, lbl_dps, self.fonte_pequena, CINZA, topleft=(100, 24), sombra=False)
        self._texto(buf, dps_val, self.fonte_pequena, CIANO, topright=(w - 8, 24), sombra=False)

        self._texto(buf, lbl_combo, self.fonte_pequena, CINZA, topleft=(8, 40), sombra=False)
        self._texto(buf, f"{int(combo)}x", self.fonte_pequena, VERDE if int(combo) > 0 else BRANCO, topright=(92, 40), sombra=False)

        self._texto(buf, lbl_arma, self.fonte_pequena, CINZA, topleft=(8, 56), sombra=False)
        self._texto(buf, str(arma_atual or "-"), self.fonte_pequena, AMARELO, topright=(w - 8, 56), sombra=False)

        surface.blit(buf, (LARGURA - w - 8, 8))
