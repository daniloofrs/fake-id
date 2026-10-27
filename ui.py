"""
Módulo de Interface do Usuário (UI) para McLovin: Multiverso 8-Bit.
Projetado para renderização estrita na resolução lógica de 320x180 pixels.
Todo texto é renderizado SEM antialias para manter o visual de pixel art
quando a tela é ampliada em escala inteira (6x em Full HD).
"""

from __future__ import annotations

import math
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
    11: "assets/Personagens/Shadow McLovin - Fase 11.png",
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
        self._overlay_surf: pygame.Surface = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        self._cache_molduras: dict[tuple[int, int], pygame.Surface] = {}
        self._cache_sprites_museu: dict[str, pygame.Surface] = {}
        try:
            from recursos import _carregar_imagem, carregar_sprite
            img_d = _carregar_imagem("assets/Personagens/Danilo.png", alpha=True)
            self.sprite_danilo = pygame.transform.scale_by(img_d, 2.0) if img_d else None
            self.retrato_danilo = _carregar_imagem("assets/Personagens/Danilo_Portrait.png", alpha=True)
            if self.retrato_danilo and self.retrato_danilo.get_size() not in ((30, 30), (64, 64)):
                self.retrato_danilo = pygame.transform.smoothscale(self.retrato_danilo, (64, 64))

            img_g = _carregar_imagem("assets/Personagens/Gabriel.png", alpha=True)
            self.sprite_gabriel = pygame.transform.scale_by(img_g, 2.0) if img_g else None
            self.retrato_gabriel = _carregar_imagem("assets/Personagens/Gabriel_Portrait.png", alpha=True)
            if self.retrato_gabriel and self.retrato_gabriel.get_size() not in ((30, 30), (64, 64)):
                self.retrato_gabriel = pygame.transform.smoothscale(self.retrato_gabriel, (64, 64))

            img_j = _carregar_imagem("assets/Personagens/Joao.png", alpha=True)
            self.sprite_joao = pygame.transform.scale_by(img_j, 2.0) if img_j else None
            self.retrato_joao = _carregar_imagem("assets/Personagens/Joao_Portrait.png", alpha=True)
            if self.retrato_joao and self.retrato_joao.get_size() not in ((30, 30), (64, 64)):
                self.retrato_joao = pygame.transform.smoothscale(self.retrato_joao, (64, 64))

            self.sprite_mclovin_final = _carregar_imagem("assets/Personagens/McLovin_Final.png", alpha=True)
            if self.sprite_mclovin_final:
                self.sprite_mclovin_final = pygame.transform.scale_by(self.sprite_mclovin_final, 1.8)
            self.retrato_mclovin = _carregar_imagem("assets/Personagens/McLovin_Portrait.png", alpha=True)
            if self.retrato_mclovin and self.retrato_mclovin.get_size() != (30, 30):
                self.retrato_mclovin = pygame.transform.scale(self.retrato_mclovin, (30, 30))
            self.retrato_mclovin_panico = _carregar_imagem("assets/Personagens/McLovin_Portrait_Panico.png", alpha=True)
            if self.retrato_mclovin_panico and self.retrato_mclovin_panico.get_size() not in ((30, 30), (64, 64)):
                self.retrato_mclovin_panico = pygame.transform.smoothscale(self.retrato_mclovin_panico, (64, 64))
            self.retrato_shadow_mclovin = _carregar_imagem("assets/Personagens/Shadow_McLovin_Portrait.png", alpha=True)
            if self.retrato_shadow_mclovin and self.retrato_shadow_mclovin.get_size() not in ((30, 30), (64, 64)):
                self.retrato_shadow_mclovin = pygame.transform.smoothscale(self.retrato_shadow_mclovin, (64, 64))

            self.sprite_dr_estranho_final = _carregar_imagem("assets/Personagens/Dr_Estranho_Final.png", alpha=True)
            if self.sprite_dr_estranho_final:
                self.sprite_dr_estranho_final = pygame.transform.scale_by(self.sprite_dr_estranho_final, 1.8)
            self.retrato_dr_estranho = _carregar_imagem("assets/Personagens/Dr_Estranho_Portrait.png", alpha=True)
            if self.retrato_dr_estranho and self.retrato_dr_estranho.get_size() != (30, 30):
                self.retrato_dr_estranho = pygame.transform.scale(self.retrato_dr_estranho, (30, 30))

            img_portal = _carregar_imagem("assets/efeitos/portal_dr_estranho.png", alpha=True)
            if img_portal:
                self.sprite_portal_estranho = pygame.transform.scale(img_portal, (86, 86))

            self.sprite_mclovin_derrotado = _carregar_imagem("assets/Personagens/mclovin_derrotado.png", alpha=True)
            self.sprite_mclovin_vitorioso = carregar_sprite("assets/Personagens/mclovin_vitorioso.png", altura=54, contorno=False)
        except Exception:
            pass

    def definir_modo_daltonico(self, modo: str) -> None:
        """Ajusta as cores primárias do jogo para o modo de daltonismo informado."""
        self.modo_daltonico = modo.lower() if modo.lower() in PALETAS_DALTONISMO else "padrao"
        pal = PALETAS_DALTONISMO[self.modo_daltonico]
        self.cor_verde = pal["verde"]
        self.cor_amarelo = pal["amarelo"]
        self.cor_vermelho = pal["vermelho"]
        self.cor_ciano = pal["ciano"]

    # ------------------------------------------------------------------ utilitários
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

        # Sombra de elevação sutil
        if habilitado:
            sombra_rect = pygame.Rect(b_rect.x, b_rect.y + 2, b_rect.width, b_rect.height)
            s_surf = pygame.Surface((sombra_rect.width, sombra_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(s_surf, (0, 0, 0, 75 if selecionado else 40), s_surf.get_rect(), border_radius=5)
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

        # 2. Sombra projetada de elevação
        sombra_card = pygame.Rect(rect.x + 2, rect.y + 3, rect.width, rect.height)
        s_surf = pygame.Surface((sombra_card.width, sombra_card.height), pygame.SRCALPHA)
        pygame.draw.rect(s_surf, (0, 0, 0, 85), s_surf.get_rect(), border_radius=6)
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

        # 5. Selo Holográfico D'água do Estado do Havaí (Marca D'água)
        selo_cx = rect.centerx + 20
        selo_cy = rect.y + 115
        selo_surf = pygame.Surface((44, 44), pygame.SRCALPHA)
        pygame.draw.circle(selo_surf, (55, 80, 125, 45), (22, 22), 20, 1)
        pygame.draw.circle(selo_surf, (55, 80, 125, 35), (22, 22), 16, 1)
        pygame.draw.circle(selo_surf, (55, 80, 125, 25), (22, 22), 10)
        surface.blit(selo_surf, (selo_cx - 22, selo_cy - 22))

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
            sheen_surf = pygame.Surface((14, rect.height), pygame.SRCALPHA)
            for lx in range(14):
                alfa_l = int(95 * math.sin((lx / 13.0) * math.pi))
                pygame.draw.line(sheen_surf, (220, 245, 255, alfa_l), (lx, 0), (lx, rect.height))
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
        rosto = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.rect(rosto, (25, 28, 38), (0, 0, 12, 12))

        vida = max(0, int(getattr(player, "vida", 100)))
        vida_max = max(1, int(getattr(player, "vida_max", 100)))
        proporcao = vida / vida_max
        em_acerto = getattr(player, "timer_rosto_anim", 0) > 0

        # Base da pele (tom de McLovin)
        tom_pele = (245, 212, 178)
        if proporcao < 0.30:
            tom_pele = (225, 195, 175)
        pygame.draw.rect(rosto, tom_pele, (1, 1, 10, 10))

        # Cabelo castanho cacheado
        cor_cabelo = (65, 42, 26)
        pygame.draw.rect(rosto, cor_cabelo, (1, 1, 10, 2))
        rosto.set_at((2, 3), cor_cabelo)
        rosto.set_at((9, 3), cor_cabelo)
        rosto.set_at((5, 3), cor_cabelo)

        cor_armacao = (20, 20, 25)
        cor_lente = (220, 240, 255)

        if em_acerto:
            # Estado Smirk / Piscadela triunfante ao golpear
            pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3), 1)
            rosto.set_at((3, 5), cor_armacao)
            pygame.draw.rect(rosto, cor_armacao, (6, 4, 4, 3))
            pygame.draw.rect(rosto, cor_lente, (7, 5, 2, 1))
            rosto.set_at((5, 5), cor_armacao)
            rosto.set_at((4, 9), (160, 60, 60))
            rosto.set_at((5, 9), (160, 60, 60))
            rosto.set_at((6, 8), (160, 60, 60))
        elif proporcao >= 0.70:
            # Estado Confiante
            pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3))
            rosto.set_at((3, 5), cor_lente)
            pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
            rosto.set_at((7, 5), cor_lente)
            rosto.set_at((5, 5), cor_armacao)
            rosto.set_at((4, 9), (170, 70, 70))
            rosto.set_at((5, 9), (170, 70, 70))
            rosto.set_at((6, 9), (170, 70, 70))
        elif proporcao >= 0.30:
            # Estado Tenso com gota de suor
            pygame.draw.rect(rosto, cor_armacao, (2, 4, 3, 3))
            rosto.set_at((3, 5), cor_lente)
            pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
            rosto.set_at((7, 5), cor_lente)
            rosto.set_at((5, 5), cor_armacao)
            pygame.draw.line(rosto, (150, 60, 60), (4, 9), (7, 9))
            rosto.set_at((10, 4), (0, 200, 255))
            rosto.set_at((10, 5), (0, 150, 255))
        else:
            # Estado Pânico Crítico com óculos tortos e boca aberta
            pygame.draw.rect(rosto, cor_armacao, (2, 5, 3, 3))
            rosto.set_at((3, 6), (255, 255, 255))
            pygame.draw.rect(rosto, cor_armacao, (6, 4, 3, 3))
            rosto.set_at((7, 5), (255, 255, 255))
            rosto.set_at((5, 4), cor_armacao)
            pygame.draw.rect(rosto, (140, 30, 30), (4, 8, 4, 2))
            rosto.set_at((5, 8), (240, 240, 240))
            rosto.set_at((1, 4), (0, 220, 255))
            rosto.set_at((10, 3), (0, 220, 255))

        surface.blit(pygame.transform.scale_by(rosto, 2), (x, y))
        pygame.draw.rect(surface, (70, 80, 105), (x, y, 24, 24), 1)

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
        surf_hud = pygame.Surface((LARGURA, 46), pygame.SRCALPHA)
        cor_placa_bg = (12, 16, 26, 225)
        cor_borda_metal = (55, 72, 100)

        # -------------------------------------------------------------------------
        # ILHA 1: Perfil e Vida do McLovin (x=6, y=3, w=206, h=30, border_radius=6)
        # -------------------------------------------------------------------------
        r_ilha_esq = pygame.Rect(6, 3, 206, 30)
        pygame.draw.rect(surf_hud, cor_placa_bg, r_ilha_esq, border_radius=6)
        pygame.draw.rect(surf_hud, cor_borda_metal, r_ilha_esq, width=1, border_radius=6)

        # Retrato do McLovin emoldurado com raio concentrico (inner r=4 + padding 2 = outer r=6)
        rx, ry, rw, rh = 10, 6, 24, 24
        pygame.draw.rect(surf_hud, (8, 12, 18), (rx, ry, rw, rh), border_radius=4)
        self._desenhar_retrato_mclovin(surf_hud, player, x=rx, y=ry)
        pygame.draw.rect(surf_hud, (0, 210, 255), (rx, ry, rw, rh), width=1, border_radius=4)

        # Dados numericos e nome
        vida = max(0, int(getattr(player, "vida", 0)))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        vida_ghost = max(float(vida), float(getattr(player, "vida_ghost", vida)))
        prop_vida = max(0.0, min(1.0, vida / vida_max))
        prop_ghost = max(0.0, min(1.0, vida_ghost / vida_max))
        cor_vida = self.cor_verde if prop_vida > 0.5 else self.cor_amarelo if prop_vida > 0.25 else self.cor_vermelho

        self._texto(surf_hud, "McLOVIN", self.fonte_pequena, AMARELO, topleft=(38, 5))
        self._texto(surf_hud, f"HP {vida}/{vida_max}", self.fonte_pequena, (240, 245, 255), topright=(206, 5))

        # Calha da Barra de Vida com Ghost Bar de Decaimento Suave
        r_calha = pygame.Rect(38, 19, 168, 9)
        pygame.draw.rect(surf_hud, (18, 22, 32), r_calha, border_radius=3)
        pygame.draw.rect(surf_hud, (42, 54, 76), r_calha, width=1, border_radius=3)

        # 1. Camada Fantasma (Ghost Bar - Ambar/Laranja de decaimento suave)
        w_ghost = round((r_calha.width - 2) * prop_ghost)
        if w_ghost > 0:
            pygame.draw.rect(surf_hud, (230, 126, 34), (r_calha.x + 1, r_calha.y + 1, w_ghost, r_calha.height - 2), border_radius=2)

        # 2. Camada de Vida Ativa (Verde/Amarelo/Vermelho)
        w_vida = round((r_calha.width - 2) * prop_vida)
        if w_vida > 0:
            pygame.draw.rect(surf_hud, cor_vida, (r_calha.x + 1, r_calha.y + 1, w_vida, r_calha.height - 2), border_radius=2)
            pygame.draw.line(surf_hud, (255, 255, 255, 120), (r_calha.x + 1, r_calha.y + 1), (r_calha.x + w_vida, r_calha.y + 1))

        # -------------------------------------------------------------------------
        # ILHA 2: Cartucho Dimensional e Universo (Centralizada, w=206, h=30, r=6)
        # -------------------------------------------------------------------------
        mod_cen_w = 206
        mod_cen_x = (LARGURA - mod_cen_w) // 2
        r_ilha_cen = pygame.Rect(mod_cen_x, 3, mod_cen_w, 30)
        dados_tema = CORES_TEMAS_FASES.get(id_fase, {"nome": nome_fase.upper(), "cor": (0, 230, 255)})
        cor_tema = dados_tema.get("cor", (0, 230, 255))

        pygame.draw.rect(surf_hud, (10, 14, 22, 230), r_ilha_cen, border_radius=6)
        pygame.draw.rect(surf_hud, cor_tema, r_ilha_cen, width=1, border_radius=6)

        if id_fase == 99:
            self._texto(surf_hud, "[DESAFIO COSMICO]", self.fonte_pequena, AMARELO, center=(r_ilha_cen.centerx, 10))
            self._texto(surf_hud, "MARATONA MULTIVERSAL", self.fonte_hud_bold, CIANO, center=(r_ilha_cen.centerx, 22))
        else:
            tag_dim = f"[DIMENSAO {id_fase:02d}]"
            nome_exibir = dados_tema.get("nome", nome_fase.upper())
            if not nome_exibir:
                nome_exibir = f"FASE {id_fase}"
            self._texto(surf_hud, tag_dim, self.fonte_pequena, AMARELO, center=(r_ilha_cen.centerx, 10))
            self._texto(surf_hud, nome_exibir, self.fonte_hud_bold, BRANCO, center=(r_ilha_cen.centerx, 22))

        # -------------------------------------------------------------------------
        # ILHA 3: Hordas e Objetivos Multiversais (x=428, y=3, w=206, h=30, r=6)
        # -------------------------------------------------------------------------
        mod_dir_w = 206
        mod_dir_x = LARGURA - mod_dir_w - 6
        r_ilha_dir = pygame.Rect(mod_dir_x, 3, mod_dir_w, 30)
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
            self._texto(surf_hud, txt_ini, self.fonte_pequena, (245, 110, 100), topleft=(mod_dir_x + 8, 18))
            frag_val = getattr(player, "fragmentos", 0)
            self._texto(surf_hud, f"Frag {frag_val}/10", self.fonte_pequena, CIANO, topright=(mod_dir_x + mod_dir_w - 8, 18))

        surface.blit(surf_hud, (0, 0))

        # -------------------------------------------------------------------------
        # BADGES DE STATUS FLUTUANTES ([ESC], [+VEL], [P-DASH])
        # -------------------------------------------------------------------------
        badges: list[tuple[str, tuple[int, int, int]]] = []
        if getattr(player, "escudo_ativo", False):
            badges.append(("[ESCUDO]", (255, 215, 0)))
        if getattr(player, "boost_vel_timer", 0) > 0:
            badges.append(("[+VEL]", (0, 240, 255)))
        if getattr(player, "perfect_dash_timer", 0) > 0:
            badges.append(("[P-DASH]", (130, 255, 255)))

        if badges:
            cur_bx = 8
            for txt_b, cor_b in badges:
                tam_w = self.fonte_pequena.size(txt_b)[0] + 8
                r_b = pygame.Rect(cur_bx, 36, tam_w, 14)
                pygame.draw.rect(surface, (14, 18, 28), r_b, border_radius=4)
                pygame.draw.rect(surface, cor_b, r_b, width=1, border_radius=4)
                self._texto(surface, txt_b, self.fonte_pequena, cor_b, center=r_b.center, sombra=False)
                cur_bx += tam_w + 4

        # -------------------------------------------------------------------------
        # CRONOMETRO DE SPEEDRUN
        # -------------------------------------------------------------------------
        if tempo_speedrun:
            pos_y_timer = 54 if badges else 36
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

            pygame.draw.rect(surface, cor_combo, r_combo, width=1, border_radius=6)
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
            for ini in inimigos:
                if not getattr(ini, "ativo", False):
                    continue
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

        # 2. Grade cibernética retrô na base (perspectiva de horizonte)
        for gy in range(260, ALTURA, 10):
            opac = min(90, (gy - 250) * 8)
            cor_linha = (18 + opac // 4, 26 + opac // 3, 50 + opac // 2)
            pygame.draw.line(surface, cor_linha, (0, gy), (LARGURA, gy), 1)

        # 3. Moldura externa de arcade com cantos de neon
        pygame.draw.rect(surface, (30, 44, 72), (6, 6, LARGURA - 12, ALTURA - 12), 1)
        for cx, cy in [(6, 6), (LARGURA - 10, 6), (6, ALTURA - 10), (LARGURA - 10, ALTURA - 10)]:
            pygame.draw.rect(surface, CIANO, (cx, cy, 4, 4))
            pygame.draw.rect(surface, BRANCO, (cx + 1, cy + 1, 2, 2))

        # 4. Título Principal estilizado ("Fake ID")
        flutua = 1 if (tick // 24) % 2 else 0
        y_logo = 26 + flutua

        self._texto(surface, "FAKE ID", self.fonte_titulo, (6, 8, 14), center=(LARGURA // 2 + 1, y_logo + 2), sombra=False)
        self._texto(surface, "FAKE ID", self.fonte_titulo, AMARELO, center=(LARGURA // 2, y_logo + 1), sombra=False)

        # Badge comemorativa no canto direito
        badge = pygame.Rect(LARGURA - 92, 10, 80, 16)
        pygame.draw.rect(surface, (180, 30, 45), badge)
        pygame.draw.rect(surface, (255, 180, 180), badge, 1)
        self._texto(surface, "DOC. 616", self.fonte_hud_bold, BRANCO, center=badge.center, sombra=False)

        # ------------------------------------------------------------------
        # 5. Ilustração Autêntica da Carteira Falsa do Havaí (Hawaii Fake ID)
        # ------------------------------------------------------------------
        id_rect = pygame.Rect(44, 54, 150, 240)
        self._desenhar_moldura_pixel_art(surface, id_rect, cor_primaria=(241, 196, 15), cor_fundo=(22, 28, 46), cor_sombra=(6, 8, 14), borda_pixel=2)

        # Cabeçalho: Faixa de arco-íris oficial estilizada do Havaí
        y_cb = id_rect.y + 3
        w_cb = id_rect.width - 6
        pygame.draw.rect(surface, (220, 50, 50), (id_rect.x + 3, y_cb, w_cb, 3))
        pygame.draw.rect(surface, (245, 200, 30), (id_rect.x + 3, y_cb + 3, w_cb, 3))
        pygame.draw.rect(surface, (30, 90, 180), (id_rect.x + 3, y_cb + 6, w_cb, 14))

        self._texto(surface, "HAWAII", self.fonte_hud_bold, BRANCO, center=(id_rect.centerx, y_cb + 12), sombra=False)

        # Foto / Retrato do McLovin centralizado
        foto_rect = pygame.Rect(id_rect.centerx - 26, id_rect.y + 26, 52, 58)
        pygame.draw.rect(surface, (14, 18, 30), foto_rect)
        pygame.draw.rect(surface, (100, 140, 190), foto_rect, 1)

        # Animação suave de respiração do sprite
        if player and getattr(player, "sprite", None):
            spr = player.sprite
            bob = 1 if (tick // 28) % 2 else 0
            spr_pos = (foto_rect.centerx - spr.get_width() // 2, foto_rect.bottom - spr.get_height() - 2 + bob)
            surface.blit(spr, spr_pos)
        elif getattr(self, "retrato_mclovin", None) is not None:
            surface.blit(self.retrato_mclovin, (foto_rect.centerx - 15, foto_rect.centery - 15))
        else:
            pygame.draw.circle(surface, AMARELO, (foto_rect.centerx, foto_rect.y + 16), 10)
            pygame.draw.rect(surface, AMARELO, (foto_rect.centerx - 14, foto_rect.y + 28, 28, 26))

        # Campos de texto da carteira organizados verticalmente (sem vazamento)
        self._texto(surface, "McLOVIN", self.fonte_hud_bold, AMARELO, center=(id_rect.centerx, id_rect.y + 96), sombra=False)
        self._texto(surface, "06/03/81", self.fonte_hud_bold, (230, 240, 255), center=(id_rect.centerx, id_rect.y + 116), sombra=False)
        self._texto(surface, "SEX: M", self.fonte_hud_bold, (190, 215, 245), center=(id_rect.centerx, id_rect.y + 134), sombra=False)

        # Faixa inferior de autenticidade (Organ Donor)
        pygame.draw.rect(surface, (20, 26, 42), (id_rect.x + 8, id_rect.y + 152, id_rect.width - 16, 20))
        pygame.draw.rect(surface, (45, 60, 90), (id_rect.x + 8, id_rect.y + 152, id_rect.width - 16, 20), 1)
        pygame.draw.rect(surface, (230, 50, 70), (id_rect.x + 14, id_rect.y + 158, 8, 8))
        self._texto(surface, "DONOR: YES", self.fonte_hud_bold, (255, 220, 220), center=(id_rect.centerx + 6, id_rect.y + 162), sombra=False)

        # Código de barras 8-bit na base da carteira
        for bx in range(id_rect.x + 10, id_rect.right - 10, 4):
            tam_b = 14 if (bx // 4) % 2 == 0 else 9
            pygame.draw.line(surface, BRANCO if (bx // 4) % 3 != 0 else (120, 130, 150),
                             (bx, id_rect.bottom - 24), (bx, id_rect.bottom - 24 + tam_b))

        # Efeito de Brilho Holográfico (Sheen) periódico que cruza a carteira
        periodo_sheen = 160
        fase_sheen = tick % periodo_sheen
        if fase_sheen < 40:
            sheen_prog = fase_sheen / 40.0
            sheen_x = id_rect.x - 14 + int(sheen_prog * (id_rect.width + 30))
            sheen_surf = pygame.Surface((12, id_rect.height - 2), pygame.SRCALPHA)
            for lx in range(12):
                alfa_l = int(120 * math.sin((lx / 11.0) * math.pi))
                pygame.draw.line(sheen_surf, (220, 245, 255, alfa_l), (lx, 0), (lx, id_rect.height - 2))
            surface.blit(sheen_surf, (sheen_x, id_rect.y + 1), special_flags=pygame.BLEND_RGBA_ADD)

        # ------------------------------------------------------------------
        # 6. Painel de Opções do Menu Retrô Pixelizado 8-bit
        # ------------------------------------------------------------------
        painel_menu = pygame.Rect(214, 54, 382, 240)
        self._desenhar_moldura_pixel_art(surface, painel_menu, cor_primaria=(0, 220, 255), cor_fundo=(14, 18, 30), cor_sombra=(6, 8, 14), borda_pixel=2)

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

        y_base = 68
        espaco_opcoes = 20

        for idx, (nome, habilitada) in enumerate(opcoes):
            y_item = y_base + idx * espaco_opcoes
            selecionado = (idx == opcao_selecionada)
            btn_rect = pygame.Rect(painel_menu.x + 14, y_item - 9, painel_menu.width - 28, 18)
            self._desenhar_botao_pixel_art(
                surface,
                btn_rect,
                nome,
                selecionado=selecionado,
                habilitado=habilitada,
                tick=tick,
                fonte=self.fonte_hud_bold,
                mostrar_cursor=True,
            )

        # Status do progresso salvo no rodapé do painel
        badge_save = pygame.Rect(painel_menu.x + 10, painel_menu.bottom - 24, painel_menu.width - 20, 18)
        pygame.draw.rect(surface, (10, 14, 24), badge_save)
        pygame.draw.rect(surface, (25, 40, 65), badge_save, 1)

        if tem_save and dados_save:
            fase_salva = dados_save.get("fase_atual", 1)
            frags = dados_save.get("player", {}).get("fragmentos", 0)
            txt_prog = idiomas.t("menu_dimensao_progresso", fase=fase_salva, frags=frags)
            self._texto(surface, txt_prog, self.fonte_hud_bold, VERDE, center=badge_save.center)
        else:
            self._texto(surface, idiomas.t("menu_sem_permadeath"),
                        self.fonte_hud_bold, (135, 160, 190), center=badge_save.center)

        # ------------------------------------------------------------------
        # 7. Rodapé de Instruções e Controles
        # ------------------------------------------------------------------
        self._texto(surface, idiomas.t("menu_rodape"),
                    self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_selecao_fases(
        self,
        surface: pygame.Surface,
        maior_fase_desbloqueada: int,
        fase_selecionada: int,
        tick: int = 0,
    ) -> None:
        """Tela de seleção de fases em grade elegante 8-bit."""
        surface.fill((12, 15, 24))
        pygame.draw.rect(surface, (0, 230, 255), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        self._texto(surface, "SELEÇÃO DE DIMENSÕES", self.fonte_grande, CIANO, center=(LARGURA // 2, 24))
        self._texto(surface, "Escolha uma dimensão desbloqueada", self.fonte_hud, CINZA, center=(LARGURA // 2, 42))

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

        # Grade em 2 colunas amplas para resolução 640x360
        col1_x = 44
        col2_x = 336
        y_ini = 64
        h_item = 42

        for f in range(1, 12):
            col = col1_x if f <= 6 else col2_x
            row = (f - 1) if f <= 6 else (f - 7)
            y_item = y_ini + row * h_item

            desbloqueada = f <= maior_fase_desbloqueada
            selecionada = (f == fase_selecionada)

            caixa = pygame.Rect(col, y_item, 260, 36)
            if selecionada:
                pygame.draw.rect(surface, (30, 70, 110), caixa)
                pygame.draw.rect(surface, AMARELO, caixa, 1)
            else:
                pygame.draw.rect(surface, (18, 22, 34), caixa)
                pygame.draw.rect(surface, (40, 50, 70), caixa, 1)

            if desbloqueada:
                cor_txt = BRANCO if selecionada else (200, 205, 215)
                texto = f"{f:02d}. {nomes_fases.get(f, '')}"
            else:
                cor_txt = (80, 85, 95)
                texto = f"{f:02d}. [Bloqueada]"

            self._texto(surface, texto, self.fonte_hud_bold, cor_txt, midleft=(caixa.x + 12, caixa.centery))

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
    ) -> None:
        """Tela de configurações com suporte a abas, áudio e acessibilidade."""
        surface.fill((12, 14, 22))
        pygame.draw.rect(surface, (45, 65, 100), (4, 4, LARGURA - 8, ALTURA - 8), 1)

        # Cabeçalho Superior
        self._texto(surface, "CONFIGURAÇÕES" if idioma == "pt" else "SETTINGS",
                    self.fonte_grande, AMARELO, center=(LARGURA // 2, 24))

        # Abas
        abas = ["JOGO", "ÁUDIO", "ACESSIBILIDADE"] if idioma == "pt" else ["GAMEPLAY", "AUDIO", "ACCESSIBILITY"]
        pos_x_abas = [44, 214, 384]
        larguras_abas = [150, 150, 212]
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

        # Montagem dos itens conforme a aba ativa
        if aba_config == 0:
            # Aba JOGO
            txt_crt = ("OFF" if filtro_crt == "desligado" else "SMOOTH" if filtro_crt == "suave" else "ARCADE TUBE") if idioma == "en" else \
                      ("DESLIGADO" if filtro_crt == "desligado" else "SUAVE" if filtro_crt == "suave" else "ARCADE TUBÃO")
            txt_clima = ("ON" if clima_ativo else "OFF") if idioma == "en" else ("LIGADO" if clima_ativo else "DESLIGADO")
            itens = [
                ("SCREENSHAKE" if idioma == "en" else "TREMOR DE TELA",
                 ("ON" if screenshake_ativo else "OFF") if idioma == "en" else ("LIGADO" if screenshake_ativo else "DESLIGADO")),
                ("GAMEPAD RUMBLE" if idioma == "en" else "VIBRAÇÃO GAMEPAD",
                 ("ON" if vibracao_ativa else "OFF") if idioma == "en" else ("LIGADO" if vibracao_ativa else "DESLIGADO")),
                ("SPEEDRUN TIMER" if idioma == "en" else "CRONÔMETRO SPEEDRUN",
                 ("ON" if speedrun_ativo else "OFF") if idioma == "en" else ("LIGADO" if speedrun_ativo else "DESLIGADO")),
                ("RETRO CRT FILTER" if idioma == "en" else "FILTRO RETRÔ CRT", txt_crt),
                ("DYNAMIC WEATHER" if idioma == "en" else "CLIMA DINÂMICO", txt_clima),
                ("FULLSCREEN" if idioma == "en" else "TELA CHEIA", "F11"),
                ("BACK" if idioma == "en" else "VOLTAR", ""),
            ]
        elif aba_config == 1:
            # Aba ÁUDIO
            itens = [
                ("MASTER VOLUME" if idioma == "en" else "VOLUME GERAL", f"{round(volume_geral * 100)}%"),
                ("MUSIC VOLUME" if idioma == "en" else "VOLUME MÚSICA", f"{round(volume_bgm * 100)}%"),
                ("SFX VOLUME" if idioma == "en" else "VOLUME EFEITOS", f"{round(volume_sfx * 100)}%"),
                ("BACK" if idioma == "en" else "VOLTAR", ""),
            ]
        else:
            # Aba ACESSIBILIDADE
            txt_idioma = "PORTUGUÊS" if idioma == "pt" else "ENGLISH"
            txt_assist = ("OFF" if assist_mode == "desligado" else "-25% DMG" if assist_mode == "leve" else "-50% DMG") if idioma == "en" else \
                         ("DESLIGADO" if assist_mode == "desligado" else "-25% DANO" if assist_mode == "leve" else "-50% DANO")
            itens = [
                ("LANGUAGE" if idioma == "en" else "IDIOMA (LANGUAGE)", txt_idioma),
                ("COLORBLIND" if idioma == "en" else "MODO DALTÔNICO", modo_daltonico.upper()),
                ("ASSIST MODE" if idioma == "en" else "ASSISTÊNCIA", txt_assist),
                ("BACK" if idioma == "en" else "VOLTAR", ""),
            ]

        y_base = 84
        espaco_itens = 28

        for idx, (titulo, val) in enumerate(itens):
            y = y_base + idx * espaco_itens
            sel = (idx == opcao_config)
            cor = BRANCO if sel else (180, 190, 210)
            if sel:
                self._texto(surface, "►", self.fonte_hud_bold, CIANO, midright=(54, y))
            self._texto(surface, titulo, self.fonte_hud_bold, cor, midleft=(64, y))
            if val:
                cor_val = VERDE if val in ("LIGADO", "ON", "100%", "75%") else (220, 100, 100) if val in ("DESLIGADO", "OFF", "0%") else CIANO
                self._texto(surface, val, self.fonte_hud_bold, cor_val, midright=(576, y))

        # Rodapé
        rodape_str = "Q/E: Abas   W/S: Mover   ESPAÇO: Alternar   ESC: Voltar" if idioma == "pt" else "Q/E: Tabs   W/S: Move   SPACE: Toggle   ESC: Back"
        self._texto(surface, rodape_str, self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_codice(
        self,
        surface: pygame.Surface,
        aba_atual: int,
        indice_selecionado: int,
        maior_fase_desbloqueada: int,
        tick: int = 0,
    ) -> None:
        """Renderiza a enciclopédia interativa do Códice Multiversal com abas e fichas."""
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
                # Pedestal Holográfico da Criatura
                pedestal = pygame.Rect(p_dir.right - 58, p_dir.y + 6, 52, 54)
                pygame.draw.rect(surface, (10, 16, 28), pedestal)
                pygame.draw.rect(surface, (0, 200, 255), pedestal, 1)

                # Base luminosa
                pygame.draw.ellipse(surface, (0, 180, 255), (pedestal.centerx - 18, pedestal.bottom - 7, 36, 6))
                pygame.draw.ellipse(surface, (200, 245, 255), (pedestal.centerx - 8, pedestal.bottom - 6, 16, 3))

                # Scanlines holográficas animadas
                scan_y = pedestal.y + int((tick * 1.5) % pedestal.height)
                pygame.draw.line(surface, (0, 240, 255), (pedestal.x + 2, scan_y), (pedestal.right - 2, scan_y))

                # Sprite do inimigo ampliado com flutuação (idle bobbing)
                caminho_sprite = MAPA_SPRITES_BESTIARIO.get(item_atual.fase_minima)
                if caminho_sprite:
                    try:
                        import recursos
                        sp = recursos.carregar_sprite(caminho_sprite, altura=34)
                        if sp:
                            dy = int(math.sin(tick * 0.12) * 2)
                            surface.blit(sp, (pedestal.centerx - sp.get_width() // 2, pedestal.centery - sp.get_height() // 2 + dy - 2))
                    except Exception:
                        pass

                self._texto(surface, item_atual.nome, self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))
                self._texto(surface, f"Universo: {item_atual.universo}", self.fonte_hud, CIANO, topleft=(p_dir.x + 6, p_dir.y + 18))
                self._texto(surface, f"Vida: ~{item_atual.vida_aprox}  |  Dano: ~{item_atual.dano_aprox}", self.fonte_hud_bold, (255, 120, 60), topleft=(p_dir.x + 6, p_dir.y + 30))
                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 50), (p_dir.right - 6, p_dir.y + 50))
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 54, p_dir.width - 12, 68)
                self._texto_multilinha(surface, item_atual.descricao, self.fonte_hud, (215, 225, 240), r_desc, espacamento=2)

            elif aba_atual == 1:
                # Pedestal Holográfico do Vórtice Dimensional
                pedestal = pygame.Rect(p_dir.right - 58, p_dir.y + 6, 52, 54)
                pygame.draw.rect(surface, (10, 16, 28), pedestal)
                pygame.draw.rect(surface, (0, 200, 255), pedestal, 1)

                # Base luminosa
                pygame.draw.ellipse(surface, (0, 180, 255), (pedestal.centerx - 18, pedestal.bottom - 7, 36, 6))

                # Vórtice dimensional giratório
                cx, cy = pedestal.centerx, pedestal.centery - 2
                for r_vortice, c_vortice in ((10, (0, 220, 255)), (7, AMARELO), (4, BRANCO)):
                    ang = math.radians(tick * 4 + r_vortice * 30)
                    px = cx + math.cos(ang) * (r_vortice * 0.4)
                    py = cy + math.sin(ang) * (r_vortice * 0.4)
                    pygame.draw.circle(surface, c_vortice, (int(px), int(py)), r_vortice, 1)

                self._texto(surface, f"{item_atual.numero:02d}. {item_atual.nome}", self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))
                self._texto(surface, f"Origem: {item_atual.universo}", self.fonte_hud, CIANO, topleft=(p_dir.x + 6, p_dir.y + 18))
                self._texto(surface, f"Perigo: {item_atual.perigo_principal}", self.fonte_hud, (255, 140, 60), topleft=(p_dir.x + 6, p_dir.y + 30))
                self._texto(surface, f"Frag: {item_atual.fragmento}", self.fonte_hud_bold, VERDE, topleft=(p_dir.x + 6, p_dir.y + 42))
                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 54), (p_dir.right - 6, p_dir.y + 54))
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 58, p_dir.width - 12, 64)
                self._texto_multilinha(surface, item_atual.lore, self.fonte_hud, (215, 225, 240), r_desc, espacamento=2)

            else:
                # Pedestal Holográfico de Mascote ou Artefato
                pedestal = pygame.Rect(p_dir.right - 58, p_dir.y + 6, 52, 54)
                pygame.draw.rect(surface, (10, 16, 28), pedestal)
                pygame.draw.rect(surface, (0, 200, 255), pedestal, 1)
                pygame.draw.ellipse(surface, (0, 180, 255), (pedestal.centerx - 18, pedestal.bottom - 7, 36, 6))

                # Renderização animada de Mascote ou Arma
                cx, cy = pedestal.centerx, pedestal.centery - 2
                dy = int(math.sin(tick * 0.12) * 2)
                if "Mascote" in item_atual.nome:
                    cores_m = MASCOTES_CORES.get(item_atual.nome, ((255, 215, 0), (255, 255, 255)))
                    cor_p, cor_d = cores_m[0], cores_m[1]
                    # Núcleo do mascote com detalhe
                    r_masc = pygame.Rect(cx - 5, cy - 5 + dy, 10, 10)
                    pygame.draw.rect(surface, cor_p, r_masc)
                    pygame.draw.rect(surface, (20, 20, 20), r_masc, 1)
                    pygame.draw.rect(surface, cor_d, (r_masc.x + 3, r_masc.y + 3, 4, 3))
                    # Mini órbita
                    ang_m = tick * 0.08
                    orb_x = cx + math.cos(ang_m) * 12
                    orb_y = cy + dy + math.sin(ang_m) * 5
                    pygame.draw.circle(surface, (255, 255, 255), (int(orb_x), int(orb_y)), 2)
                else:
                    # Ícone 8-bit de arma mítica com faíscas
                    pygame.draw.line(surface, (255, 215, 0), (cx - 7, cy + 7 + dy), (cx + 7, cy - 7 + dy), 3)
                    pygame.draw.rect(surface, (200, 50, 50), (cx - 4, cy + 4 + dy, 3, 3))
                    if (tick // 10) % 2 == 0:
                        pygame.draw.circle(surface, (0, 230, 255), (cx + 8, cy - 8 + dy), 2)

                self._texto(surface, item_atual.nome, self.fonte_hud_bold, AMARELO, topleft=(p_dir.x + 6, p_dir.y + 6))
                self._texto(surface, f"Tipo: {item_atual.categoria} ({item_atual.origem})", self.fonte_hud, CIANO, topleft=(p_dir.x + 6, p_dir.y + 18))
                r_passiva = pygame.Rect(p_dir.x + 6, p_dir.y + 29, p_dir.width - 54, 22)
                self._texto_multilinha(surface, f"Efeito: {item_atual.efeito_passivo}", self.fonte_hud_bold, VERDE, r_passiva, espacamento=1)
                pygame.draw.line(surface, (45, 60, 90), (p_dir.x + 6, p_dir.y + 52), (p_dir.right - 6, p_dir.y + 52))
                r_desc = pygame.Rect(p_dir.x + 6, p_dir.y + 56, p_dir.width - 12, 66)
                self._texto_multilinha(surface, item_atual.lore, self.fonte_hud, (215, 225, 240), r_desc, espacamento=2)

        # Rodapé de Instruções
        self._texto(surface, "Q/E: Abas   W/S: Navegar   ESC: Voltar",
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
        h_box = 60
        w_box = 270

        for idx, conq in enumerate(catalogo):
            col_x = col1_x if idx % 2 == 0 else col2_x
            row = idx // 2
            y_box = y_ini + row * (h_box + 8)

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
                rect_desc = pygame.Rect(r_box.x + 10, r_box.y + 25, r_box.width - 20, 30)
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
                rect_desc = pygame.Rect(r_box.x + 10, r_box.y + 25, r_box.width - 20, 30)
                self._texto_multilinha(surface, "Requisito confidencial do multiverso.", self.fonte_pequena, (80, 90, 105), rect_desc, espacamento=2)

        # Rodapé
        self._texto(surface, "Setas/WASD: Selecionar   ESC: Voltar ao Menu",
                    self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 342))

    def desenhar_vitoria(
        self,
        surface: pygame.Surface,
        id_fase: int,
        nome_fase: str,
        recompensa: dict,
        recompensa_aplicada: bool = True,
        dados_rank: dict | None = None,
        tick: int = 0,
    ) -> None:
        """
        Tela de vitória uniforme (simétrica à de Game Over):
        - Modal compacto 240x154 com borda dupla esmeralda/dourada e rebites nos cantos;
        - Scanlines CRT retrô a cada 4px e vinheta esmeralda profunda;
        - Faixa de cabeçalho estilizada com título pulsante 'VITÓRIA!' e selo de Rank;
        - Arte do McLovin Vitorioso (Nano Banana) celebrando com o Fragmento Cósmico;
        - Layout harmonizado de estatísticas (Tempo, Pontos, Dano, Recompensas);
        - Botões padronizados no rodapé: [ENTER] PRÓXIMA FASE / CENA FINAL e [ESC] MENU.
        """
        # 1. Overlay escuro e vinheta com tom verde esmeralda profundo
        self._overlay(surface, (6, 26, 16, 205))

        # Scanlines sutis de estática retrô
        for sy in range(0, ALTURA, 4):
            pygame.draw.line(surface, (0, 0, 0), (0, sy), (LARGURA, sy), 1)

        # 2. Painel central com borda dupla (380x200 centralizado para 640x360)
        w, h = 380, 200
        x = (LARGURA - w) // 2
        y = (ALTURA - h) // 2
        painel = pygame.Rect(x, y, w, h)

        pygame.draw.rect(surface, (10, 18, 14), painel)
        pygame.draw.rect(surface, (25, 140, 80), painel, 2)
        pygame.draw.rect(surface, (70, 230, 140), painel, 1)

        # Cantos decorativos dourados
        for cx, cy in [(x, y), (x + w - 4, y), (x, y + h - 4), (x + w - 4, y + h - 4)]:
            pygame.draw.rect(surface, (245, 200, 35), (cx, cy, 4, 4))
            pygame.draw.rect(surface, (255, 255, 220), (cx + 1, cy + 1, 2, 2))

        # Faixa superior de cabeçalho
        faixa = pygame.Rect(x + 2, y + 2, w - 4, 22)
        pygame.draw.rect(surface, (14, 28, 20), faixa)
        pygame.draw.line(surface, (30, 100, 60), (x + 2, y + 24), (x + w - 2, y + 24), 1)

        # Título pulsante
        pulso = 200 + int(55 * math.sin(tick * 0.15))
        cor_titulo = (max(50, pulso // 4), 255, max(80, pulso // 3))
        titulo_texto = "FASE CONCLUÍDA!" if id_fase == 11 else "VITÓRIA!"
        self._texto(surface, titulo_texto, self.fonte_grande, cor_titulo, center=(LARGURA // 2, y + 12))

        # Selo de Rank no cabeçalho (canto direito)
        if dados_rank:
            rank_str = str(dados_rank.get("rank", "A"))
            cor_rank = (255, 215, 0) if rank_str == "S" else VERDE if rank_str == "A" else AMARELO if rank_str == "B" else VERMELHO
            selo = pygame.Rect(painel.right - 38, y + 3, 32, 17)
            pygame.draw.rect(surface, (10, 16, 26), selo)
            pygame.draw.rect(surface, cor_rank, selo, 1)
            self._texto(surface, f"[{rank_str}]", self.fonte_hud_bold, cor_rank, center=selo.center, sombra=False)

        # 3. Arte do McLovin Vitorioso (Nano Banana) à esquerda
        mc_x = x + 44
        mc_y = y + 102

        # Sombra suave no chão
        sombra = pygame.Surface((28, 6), pygame.SRCALPHA)
        pygame.draw.ellipse(sombra, (0, 0, 0, 120), sombra.get_rect())
        surface.blit(sombra, (mc_x - 14, mc_y + 18))

        # Feixe místico de luz descendo do topo
        feixe = pygame.Surface((32, 55), pygame.SRCALPHA)
        pygame.draw.polygon(feixe, (0, 240, 255, 30), [(10, 0), (22, 0), (32, 55), (0, 55)])
        surface.blit(feixe, (mc_x - 16, mc_y - 32))

        if getattr(self, "sprite_mclovin_vitorioso", None) is not None:
            spr = self.sprite_mclovin_vitorioso
            r_spr = spr.get_rect(center=(mc_x, mc_y - 2))
            surface.blit(spr, r_spr)
        else:
            # Fallback 8-bit geométrico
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

            # Fragmento pulsante
            pulso_frag = 1.0 + 0.15 * math.sin(tick * 0.25)
            fx, fy = mc_x, mc_y - 16
            pts_frag = [
                (fx, fy - 6 * pulso_frag),
                (fx + 5 * pulso_frag, fy),
                (fx, fy + 6 * pulso_frag),
                (fx - 5 * pulso_frag, fy),
            ]
            pygame.draw.polygon(surface, (0, 240, 255), pts_frag)
            pygame.draw.polygon(surface, BRANCO, [(fx, fy - 3), (fx + 2, fy), (fx, fy + 3), (fx - 2, fy)])

        # Faíscas douradas orbitando
        for ang in (0, 90, 180, 270):
            rad = math.radians(ang + tick * 4)
            dist_f = 14 + 3 * math.sin(tick * 0.3)
            surface.set_at((round(mc_x + 6 + math.cos(rad) * dist_f), round(mc_y - 18 + math.sin(rad) * dist_f)), AMARELO)

        # 4. Dados da Run e Recompensas (coluna da direita com respiro 380px)
        cx_info = x + 230
        y_info = y + 36

        txt_dim = f"DIMENSÃO {id_fase:02d}: {nome_fase.upper()}"
        self._texto(surface, txt_dim, self.fonte_hud_bold, (240, 210, 110), center=(cx_info, y_info))

        if dados_rank:
            t_str = dados_rank.get("tempo_formatado", "00:00.00")
            pts = dados_rank.get("pontos", 0)
            dano = dados_rank.get("dano_sofrido", 0)
            bonus_tag = " *NO-DMG*" if dados_rank.get("no_damage") else ""
            txt_m = f"Tempo: {t_str} | Dano: {dano}{bonus_tag}"
            self._texto(surface, txt_m, self.fonte_pequena, (190, 230, 255), center=(cx_info, y_info + 16))
            self._texto(surface, f"Pontos Conquistados: {pts}", self.fonte_pequena, CIANO, center=(cx_info, y_info + 30))
        else:
            self._texto(surface, "Fragmento Recuperado com Sucesso!", self.fonte_pequena, (190, 230, 255), center=(cx_info, y_info + 20))

        # Divisória sutil na coluna direita
        pygame.draw.line(surface, (25, 60, 40), (x + 90, y_info + 45), (x + w - 16, y_info + 45), 1)

        # Recompensa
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

            self._texto(surface, "RECOMPENSA OBTIDA:", self.fonte_pequena, AMARELO, center=(cx_info, y_info + 56))
            txt_attr = ", ".join(partes_attr)
            txt_esp = ", ".join(partes_esp)

            if txt_attr and txt_esp:
                self._texto(surface, txt_attr, self.fonte_hud_bold, BRANCO, center=(cx_info, y_info + 70))
                self._texto(surface, txt_esp, self.fonte_pequena, CIANO, center=(cx_info, y_info + 84))
            elif txt_attr:
                self._texto(surface, txt_attr, self.fonte_hud_bold, BRANCO, center=(cx_info, y_info + 74))
            elif txt_esp:
                self._texto(surface, txt_esp, self.fonte_hud_bold, CIANO, center=(cx_info, y_info + 74))
            else:
                self._texto(surface, "Nenhuma", self.fonte_hud_bold, BRANCO, center=(cx_info, y_info + 74))
        else:
            self._texto(surface, "Recompensa já obtida nesta dimensão.", self.fonte_pequena, (160, 180, 170), center=(cx_info, y_info + 64))

        # 5. Botões de Ação no Rodapé (amplos e centralizados)
        btn_proxima = pygame.Rect(x + 20, y + h - 28, 170, 20)
        btn_menu = pygame.Rect(x + 215, y + h - 28, 145, 20)

        # Botão Próxima Fase com pulso esmeralda brilhante
        b_pulso = 180 + int(70 * math.sin(tick * 0.18))
        pygame.draw.rect(surface, (16, 45, 26), btn_proxima)
        pygame.draw.rect(surface, (30, b_pulso, 90), btn_proxima, 1)
        txt_btn = "[ENTER] CENA FINAL" if id_fase == 11 else "[ENTER] PROXIMA FASE"
        self._texto(surface, txt_btn, self.fonte_hud_bold, (255, 235, 120), center=btn_proxima.center)

        # Botão Menu
        pygame.draw.rect(surface, (18, 22, 28), btn_menu)
        pygame.draw.rect(surface, (50, 75, 80), btn_menu, 1)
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

        self._texto(surface, "SCORECARD MULTIVERSAL", self.fonte_grande, AMARELO, center=(LARGURA // 2, 16))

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

        self._texto(surface, f"RANK FINAL: {rf}", self.fonte_grande, cor_rf, midleft=(painel_rank.x + 16, painel_rank.centery))
        self._texto(surface, f"TEMPO TOTAL: {tt}   |   PTS: {pt}", self.fonte_hud_bold, BRANCO, midright=(painel_rank.right - 16, painel_rank.centery))

        self._texto(surface, "[ENTER / ESPAÇO] Continuar", self.fonte_hud_bold, (130, 150, 180), center=(LARGURA // 2, 334))

    def desenhar_game_over(
        self,
        surface: pygame.Surface,
        fase_id: int = 1,
        fase_nome: str = "",
        inimigos_derrotados: int = 0,
        tick: int = 0,
    ) -> None:
        """Tela de Game Over refinada com arte 8-bit do McLovin derrotado e detalhes da run."""
        # 1. Overlay dramático com vinheta carmesim
        self._overlay(surface, (36, 4, 8, 205))

        # Scanlines sutis de estática retrô
        for sy in range(0, ALTURA, 4):
            pygame.draw.line(surface, (0, 0, 0), (0, sy), (LARGURA, sy), 1)

        # 2. Painel central com borda dupla (380x200 centralizado para 640x360)
        w, h = 380, 200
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

        # 4. Dados e mensagem da run com respiro vertical
        y_info = y + 96
        txt_dim = f"DIMENSÃO {fase_id:02d}: {fase_nome.upper()}" if fase_nome else f"DIMENSÃO {fase_id:02d}"
        self._texto(surface, txt_dim, self.fonte_hud_bold, (240, 210, 110), center=(LARGURA // 2, y_info))

        txt_stats = f"Inimigos Eliminados: {inimigos_derrotados}  |  Fragmentos Dimensionalmente Salvos"
        self._texto(surface, txt_stats, self.fonte_pequena, (200, 210, 230), center=(LARGURA // 2, y_info + 16))

        self._texto(surface, idiomas.t("game_over_atributos"), self.fonte_pequena, (180, 150, 160), center=(LARGURA // 2, y_info + 32))

        # 5. Botões de ação destacados
        btn_reiniciar = pygame.Rect(x + 20, y + h - 28, 170, 20)
        btn_menu = pygame.Rect(x + 215, y + h - 28, 145, 20)

        # Botão Reiniciar com iluminação pulsante
        b_pulso = 180 + int(70 * math.sin(tick * 0.18))
        pygame.draw.rect(surface, (45, 18, 25), btn_reiniciar)
        pygame.draw.rect(surface, (b_pulso, 40, 50), btn_reiniciar, 1)
        self._texto(surface, "[ENTER/R] REINICIAR", self.fonte_hud_bold, (255, 230, 120), center=btn_reiniciar.center)

        # Botão Menu
        pygame.draw.rect(surface, (20, 22, 30), btn_menu)
        pygame.draw.rect(surface, (60, 70, 90), btn_menu, 1)
        self._texto(surface, "[ESC] MENU", self.fonte_hud_bold, (180, 190, 210), center=btn_menu.center)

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
        """Menu de pausa retrô 8-bit com status da dimensão e Ficha Oficial do McLovin (Hawaii ID)."""
        self._overlay(surface, (6, 10, 18, 185))

        if player is not None:
            # Layout enriquecido em 2 colunas para 640x360
            w_esq, h_esq = 250, 246
            x_esq = 44
            y_esq = 52
            painel = pygame.Rect(x_esq, y_esq, w_esq, h_esq)

            # Coluna Direita: Ficha Havaiana do McLovin
            w_dir, h_dir = 280, 246
            x_dir = 316
            y_dir = 52
            card_id = pygame.Rect(x_dir, y_dir, w_dir, h_dir)

            # Sombra e corpo da Ficha Havaiana Retrô Pixel Art
            self._desenhar_moldura_pixel_art(surface, card_id, cor_primaria=(241, 196, 15), cor_fundo=(20, 26, 44), cor_sombra=(6, 8, 14), borda_pixel=2)

            # Faixa colorida do Havaí
            y_arc = card_id.y + 3
            w_arc = card_id.width - 6
            pygame.draw.rect(surface, (220, 50, 50), (card_id.x + 3, y_arc, w_arc, 3))
            pygame.draw.rect(surface, (245, 200, 30), (card_id.x + 3, y_arc + 3, w_arc, 3))
            pygame.draw.rect(surface, (30, 90, 180), (card_id.x + 3, y_arc + 6, w_arc, 16))
            self._texto(surface, "HAWAII DRIVER LICENSE", self.fonte_hud_bold, BRANCO, center=(card_id.centerx, y_arc + 14), sombra=False)

            # Foto do McLovin
            foto_rect = pygame.Rect(card_id.x + 12, card_id.y + 30, 52, 60)
            pygame.draw.rect(surface, (12, 16, 28), foto_rect)
            pygame.draw.rect(surface, (100, 140, 190), foto_rect, 1)
            if getattr(player, "sprite", None):
                spr = player.sprite
                surface.blit(spr, (foto_rect.centerx - spr.get_width() // 2, foto_rect.bottom - spr.get_height() - 2))
            elif getattr(self, "retrato_mclovin", None) is not None:
                surface.blit(self.retrato_mclovin, (foto_rect.centerx - 15, foto_rect.centery - 15))

            # Dados Pessoais
            dx_info = foto_rect.right + 10
            self._texto(surface, "McLOVIN", self.fonte_media, AMARELO, topleft=(dx_info, card_id.y + 30))
            self._texto(surface, "DOB: 06/03/1981", self.fonte_hud_bold, (230, 240, 255), topleft=(dx_info, card_id.y + 47))
            self._texto(surface, "HONOLULU, HI", self.fonte_pequena, (180, 210, 240), topleft=(dx_info, card_id.y + 61))
            self._texto(surface, "EXP: 06/03/2008", self.fonte_pequena, (160, 190, 220), topleft=(dx_info, card_id.y + 74))

            # Divisória de Atributos
            pygame.draw.line(surface, (40, 60, 95), (card_id.x + 10, card_id.y + 96), (card_id.right - 10, card_id.y + 96), 1)
            self._texto(surface, "- ATRIBUTOS MULTIVERSAIS -", self.fonte_pequena, CIANO, center=(card_id.centerx, card_id.y + 104))

            # Grid de Atributos 8-bit
            stats = [
                ("HP MAX", f"{getattr(player, 'vida', 0)}/{getattr(player, 'vida_max', 0)}"),
                ("ATAQUE", f"{getattr(player, 'ataque', 10)}"),
                ("VELOCIDADE", f"{getattr(player, 'vel', 1.0):.1f}"),
                ("FRAGMENTOS", f"{getattr(player, 'fragmentos', 0)}/10"),
            ]
            for idx_s, (nome_s, val_s) in enumerate(stats):
                sx = card_id.x + 14 if idx_s % 2 == 0 else card_id.x + 145
                sy = card_id.y + 116 + (idx_s // 2) * 16
                self._texto(surface, f"{nome_s}:", self.fonte_pequena, (170, 190, 215), topleft=(sx, sy))
                self._texto(surface, val_s, self.fonte_hud_bold, AMARELO, topleft=(sx + 72, sy - 1))

            # Equipamentos & Mascotes
            pygame.draw.line(surface, (40, 60, 95), (card_id.x + 10, card_id.y + 154), (card_id.right - 10, card_id.y + 154), 1)
            itens = getattr(player, "itens", [])
            txt_itens = ", ".join(itens[:3]) if itens else "Punhos Limpos"
            if len(itens) > 3:
                txt_itens += f" (+{len(itens) - 3})"
            self._texto(surface, "ARSENAL:", self.fonte_pequena, (170, 190, 215), topleft=(card_id.x + 14, card_id.y + 160))
            self._texto(surface, txt_itens, self.fonte_pequena, (255, 230, 110), topleft=(card_id.x + 72, card_id.y + 160))

            # Mascotes Ativos
            mascotes = getattr(player, "mascotes", [])
            txt_masc = ", ".join(mascotes[:2]) if mascotes else "Nenhum"
            self._texto(surface, "SUPORTE:", self.fonte_pequena, (170, 190, 215), topleft=(card_id.x + 14, card_id.y + 176))
            self._texto(surface, txt_masc, self.fonte_pequena, (120, 240, 255), topleft=(card_id.x + 72, card_id.y + 176))

            # Código de barras estilizado e citação cômica
            y_bar = card_id.bottom - 27
            for bx_i in range(card_id.x + 14, card_id.right - 14, 4):
                if (bx_i * 7) % 3 != 0:
                    pygame.draw.line(surface, (180, 210, 240), (bx_i, y_bar), (bx_i, y_bar + 12), 2)
            self._texto(surface, '"It was either that or Muhammad!"', self.fonte_pequena, (110, 140, 175), center=(card_id.centerx, card_id.bottom - 7), sombra=False)
        else:
            w_esq, h_esq = 250, 220
            x_esq = (LARGURA - w_esq) // 2
            y_esq = (ALTURA - h_esq) // 2
            painel = pygame.Rect(x_esq, y_esq, w_esq, h_esq)

        # Fundo sólido retrô pixel art do painel
        self._desenhar_moldura_pixel_art(surface, painel, cor_primaria=(0, 220, 255), cor_fundo=(12, 16, 26), cor_sombra=(6, 8, 14), borda_pixel=2)

        # Faixa superior de cabeçalho
        faixa_cabecalho = pygame.Rect(painel.x + 3, painel.y + 3, painel.width - 6, 22)
        pygame.draw.rect(surface, (18, 28, 48), faixa_cabecalho)
        pygame.draw.line(surface, (35, 60, 95), (painel.x + 3, painel.y + 25), (painel.right - 3, painel.y + 25), 1)
        self._texto(surface, "|| JOGO PAUSADO ||", self.fonte_media, AMARELO, center=(painel.centerx, painel.y + 14))

        # Identificação da fase atual
        txt_fase = f"DIMENSÃO {fase_id:02d}: {fase_nome.upper()}" if fase_nome else f"DIMENSÃO {fase_id:02d}"
        self._texto(surface, txt_fase, self.fonte_hud_bold, BRANCO, center=(painel.centerx, painel.y + 36))

        # Status rápido da fase (Inimigos restantes e estado da barreira)
        pygame.draw.line(surface, (30, 45, 70), (painel.x + 12, painel.y + 50), (painel.right - 12, painel.y + 50), 1)
        txt_inim = f"Inimigos: {inimigos_derrotados}/{total_inimigos}"
        self._texto(surface, txt_inim, self.fonte_pequena, (200, 215, 235), topleft=(painel.x + 14, painel.y + 56))

        if fragmento_bloqueado:
            self._texto(surface, "Portal: SELADO", self.fonte_pequena, (255, 90, 90), topright=(painel.right - 14, painel.y + 56))
        else:
            self._texto(surface, "Portal: ABERTO!", self.fonte_pequena, (60, 240, 140), topright=(painel.right - 14, painel.y + 56))

        pygame.draw.line(surface, (30, 45, 70), (painel.x + 12, painel.y + 72), (painel.right - 12, painel.y + 72), 1)

        # Botões de opção selecionáveis com botões chanfrados pixel art 8-bit
        opcoes = ["CONTINUAR", "REINICIAR FASE", "MENU PRINCIPAL"]
        y_base = painel.y + 84
        for i, texto in enumerate(opcoes):
            by = y_base + i * 26
            bx = painel.x + 16
            bw = painel.width - 32
            bh = 22
            btn_rect = pygame.Rect(bx, by, bw, bh)
            self._desenhar_botao_pixel_art(
                surface,
                btn_rect,
                texto,
                selecionado=(i == opcao_sel),
                habilitado=True,
                tick=tick,
                fonte=self.fonte_hud_bold,
                mostrar_cursor=True,
            )

        # Linha divisória e guia de atalhos e comandos no rodapé
        pygame.draw.line(surface, (25, 45, 75), (painel.x + 12, painel.bottom - 32), (painel.right - 12, painel.bottom - 32), 1)
        self._texto(surface, "WASD: Mover • J: Atacar • F11: Tela Cheia", self.fonte_pequena, (130, 155, 185), center=(painel.centerx, painel.bottom - 16))

    def desenhar_boss_hud(self, surface: pygame.Surface, boss: Any) -> None:
        """Barra de vida do Chefe Final (Shadow McLovin) no rodapé."""
        if not getattr(boss, "ativo", True):
            return
        largura_barra = 240
        altura_barra = 10
        x = (LARGURA - largura_barra) // 2 + 16
        y = ALTURA - 18
        if getattr(self, "retrato_shadow_mclovin", None) is not None:
            mold_b = pygame.Rect(x - 38, y - 16, 32, 32)
            pygame.draw.rect(surface, (18, 10, 28), mold_b)
            pygame.draw.rect(surface, (180, 50, 255), mold_b, 1)
            ret_b = pygame.transform.smoothscale(self.retrato_shadow_mclovin, (28, 28)) if self.retrato_shadow_mclovin.get_size() != (28, 28) else self.retrato_shadow_mclovin
            surface.blit(ret_b, (mold_b.x + 2, mold_b.y + 2))




        vida = max(0, int(getattr(boss, "vida", 0)))
        vida_max = max(1, int(getattr(boss, "vida_max", 1)))
        proporcao = min(1.0, max(0.0, vida / vida_max))

        # Fundo e preenchimento roxo/carmesim ou dourado/vulnerável
        enfraquecido = getattr(boss, "timer_enfraquecido", 0) > 0
        escudo_ativo = getattr(boss, "escudo_boss_ativo", False)
        cor_fill = (255, 215, 0) if enfraquecido else (148, 0, 211)
        cor_linha = (255, 255, 160) if enfraquecido else (218, 112, 214)

        pygame.draw.rect(surface, (30, 10, 30), (x, y, largura_barra, altura_barra))
        preenchido = round(largura_barra * proporcao)
        if preenchido > 0:
            pygame.draw.rect(surface, cor_fill, (x, y, preenchido, altura_barra))
            pygame.draw.line(surface, cor_linha, (x, y), (x + preenchido, y))
        pygame.draw.rect(surface, (255, 255, 255), (x, y, largura_barra, altura_barra), 1)

        nome = getattr(boss, "tipo", "CHEFE").replace("_", " ").upper()
        if escudo_ativo:
            texto_status = " [BARREIRA ATIVA]"
            cor_txt = (0, 230, 255)
        elif enfraquecido:
            texto_status = " [ENFRAQUECIDO! ATAQUE AGORA!]"
            cor_txt = (255, 235, 60)
        else:
            texto_status = ""
            cor_txt = (240, 200, 255)

        self._texto(surface, f"{nome} - {vida}/{vida_max}{texto_status}", self.fonte_pequena, cor_txt,
                    bottomleft=(x, y - 2))

    def desenhar_cena_final(self, surface: pygame.Surface, fala: dict, indice: int, total: int, tick: int) -> None:
        """
        Cena Final com alto nível de detalhe 8-bit:
        Sala de desenvolvimento da universidade com monitores com código rolando,
        café dos criadores (Gabriel, Danilo, João), McLovin estupefato, Doutor Estranho
        e caixa de diálogo com quebra de linha automática (word-wrap) impecável.
        """
        surface.fill((14, 16, 26))

        # 1. Parede do laboratório/estúdio universitário com iluminação ambiente suave
        pygame.draw.rect(surface, (26, 30, 44), (0, 0, LARGURA, 180))
        # Rodapé de acabamento da parede
        pygame.draw.rect(surface, (42, 36, 32), (0, 176, LARGURA, 4))
        pygame.draw.line(surface, (60, 50, 44), (0, 176), (LARGURA, 176), 1)

        # Posters Retrô na parede esquerda do estúdio
        # Poster 1: Superbad Arcade 1981
        p1_rect = pygame.Rect(12, 22, 42, 58)
        pygame.draw.rect(surface, (18, 22, 34), p1_rect)
        pygame.draw.rect(surface, (255, 215, 0), p1_rect, 1)
        pygame.draw.rect(surface, (40, 70, 130), p1_rect.inflate(-4, -4))
        self._texto(surface, "SUPER", self.fonte_pequena, AMARELO, center=(p1_rect.centerx, p1_rect.y + 12))
        self._texto(surface, "BAD", self.fonte_pequena, BRANCO, center=(p1_rect.centerx, p1_rect.y + 24))
        self._texto(surface, "'81", self.fonte_pequena, CIANO, center=(p1_rect.centerx, p1_rect.y + 36))
        pygame.draw.rect(surface, (241, 196, 15), (p1_rect.x + 8, p1_rect.bottom - 12, 26, 6))

        # Poster 2: Multiverse Indie RPG (lado a lado na parede esquerda)
        p2_rect = pygame.Rect(60, 22, 42, 58)
        pygame.draw.rect(surface, (18, 22, 34), p2_rect)
        pygame.draw.rect(surface, (0, 220, 255), p2_rect, 1)
        pygame.draw.rect(surface, (60, 25, 80), p2_rect.inflate(-4, -4))
        self._texto(surface, "FAKE", self.fonte_pequena, (255, 120, 120), center=(p2_rect.centerx, p2_rect.y + 12))
        self._texto(surface, "ID", self.fonte_pequena, AMARELO, center=(p2_rect.centerx, p2_rect.y + 24))
        self._texto(surface, "16-BIT", self.fonte_pequena, CIANO, center=(p2_rect.centerx, p2_rect.y + 36))
        pygame.draw.circle(surface, (0, 230, 255), (p2_rect.centerx, p2_rect.bottom - 10), 3)

        # 2. Quadro branco de planejamento com anotações, nós do multiverso e post-its
        quadro = pygame.Rect(114, 10, 416, 52)
        pygame.draw.rect(surface, (222, 226, 232), quadro)
        pygame.draw.rect(surface, (110, 120, 135), quadro, 1)
        # Calha de alumínio com apagador e marcadores coloridos
        pygame.draw.rect(surface, (140, 150, 165), (quadro.x + 110, quadro.bottom - 3, 100, 4))
        pygame.draw.rect(surface, (45, 75, 180), (quadro.x + 124, quadro.bottom - 4, 16, 4))
        pygame.draw.rect(surface, (210, 35, 35), (quadro.x + 148, quadro.bottom - 4, 14, 3))
        pygame.draw.rect(surface, (35, 160, 60), (quadro.x + 170, quadro.bottom - 4, 14, 3))
        pygame.draw.rect(surface, (40, 40, 45), (quadro.x + 190, quadro.bottom - 4, 14, 3))  # Apagador

        # Título e status do projeto acadêmico na lousa
        self._texto(surface, "UNIESP - CIENCIA DA COMPUTACAO 2026", self.fonte_hud_bold, (25, 40, 75),
                    topleft=(quadro.x + 22, quadro.y + 6), sombra=False)
        self._texto(surface, "SISTEMAS OPERACIONAIS - PROF. RAVEL VASCONCELOS", self.fonte_hud_bold, (35, 120, 55),
                    topleft=(quadro.x + 22, quadro.y + 20), sombra=False)

        # Micro diagrama dos 11 nós do multiverso desenhados no quadro
        for no_i in range(11):
            nx = quadro.x + 24 + no_i * 28
            ny = quadro.y + 39
            pygame.draw.circle(surface, (45, 95, 180), (nx, ny), 3)
            if no_i < 10:
                pygame.draw.line(surface, (130, 160, 205), (nx + 3, ny), (nx + 25, ny), 1)

        # Post-its coloridos no canto do quadro
        pygame.draw.rect(surface, (255, 235, 80), (quadro.x + 6, quadro.y + 8, 11, 11))   # Amarelo
        pygame.draw.rect(surface, (255, 140, 180), (quadro.x + 6, quadro.y + 22, 11, 11))  # Rosa

        # Selo Carimbo de Aprovação Acadêmica no canto do quadro: NOTA 10!
        carimbo_rect = pygame.Rect(quadro.right - 62, quadro.y + 8, 56, 32)
        pygame.draw.rect(surface, (200, 35, 45), carimbo_rect, border_radius=4)
        pygame.draw.rect(surface, (255, 215, 0), carimbo_rect, 1, border_radius=4)
        self._texto(surface, "NOTA 10", self.fonte_hud_bold, AMARELO, center=(carimbo_rect.centerx, carimbo_rect.y + 10), sombra=False)
        self._texto(surface, "[APROVADO]", self.fonte_hud, BRANCO, center=(carimbo_rect.centerx, carimbo_rect.y + 22), sombra=False)

        # 3. Piso de madeira nobre texturizado e tapete gamer dos desenvolvedores
        pygame.draw.rect(surface, (48, 42, 38), (0, 180, LARGURA, ALTURA - 180))
        pygame.draw.line(surface, (65, 58, 52), (0, 180), (LARGURA, 180), 2)
        # Linhas de tábuas de assoalho
        for fx in range(0, LARGURA, 32):
            cor_tabua = (40, 35, 32) if (fx // 32) % 2 == 0 else (44, 38, 35)
            pygame.draw.line(surface, cor_tabua, (fx, 180), (fx, ALTURA), 1)
        for fy in range(180, ALTURA, 28):
            pygame.draw.line(surface, (36, 32, 28), (0, fy), (LARGURA, fy), 1)

        # Tapete Retrô Central sob as bancadas de desenvolvimento
        tapete = pygame.Rect(110, 150, 420, 52)
        pygame.draw.rect(surface, (28, 34, 52), tapete)
        pygame.draw.rect(surface, (0, 180, 220), tapete, 1)
        for tx in range(tapete.x + 8, tapete.right - 8, 24):
            pygame.draw.line(surface, (36, 44, 68), (tx, tapete.y), (tx + 12, tapete.bottom), 1)

        # Cabos de força e rede pretos correndo no rodapé
        pygame.draw.lines(surface, (18, 20, 25), False, [(80, 178), (220, 178), (220, 172), (320, 172), (460, 172), (560, 178)], 2)
        pygame.draw.lines(surface, (0, 160, 200), False, [(160, 179), (340, 179), (480, 179)], 1)  # Cabo de fibra ciano

        # Contexto do locutor atual para reações e micro-animações
        locutor_atual = fala.get("locutor", "")
        texto_atual = fala.get("texto", "")
        loc_low = locutor_atual.lower()
        falando_danilo = "danilo" in loc_low
        falando_gabriel = "gabriel" in loc_low
        falando_joao = ("joão" in loc_low) or ("joao" in loc_low)
        falando_mclovin = "mclovin" in loc_low
        falando_estranho = ("estranho" in loc_low) or ("strange" in loc_low) or ("doutor" in loc_low)
        despedida_portal = (indice >= total - 3)

        # ------------------------------------------------------------------
        # PORTAL MÍSTICO DO DOUTOR ESTRANHO (Fundo Cósmico à Direita)
        # ------------------------------------------------------------------
        portal_cx = 580
        portal_cy = 82
        # Halo de brilho cósmico no fundo da parede
        brilho_portal_raio = 44 + int(math.sin(tick * 0.15) * 4)
        pygame.draw.circle(surface, (60, 25, 10), (portal_cx, portal_cy), brilho_portal_raio)
        pygame.draw.ellipse(surface, (75, 35, 12), (portal_cx - 36, 172, 72, 8))  # Reflexo no rodapé

        if getattr(self, "sprite_portal_estranho", None) is not None:
            ang_portal = (tick * 2.2) % 360
            img_rot_portal = pygame.transform.rotate(self.sprite_portal_estranho, ang_portal)
            rect_portal = img_rot_portal.get_rect(center=(portal_cx, portal_cy))
            surface.blit(img_rot_portal, rect_portal)
        else:
            # Fallback procedural místico se não houver arquivo
            pygame.draw.circle(surface, (20, 10, 40), (portal_cx, portal_cy), 36)
            pygame.draw.circle(surface, (255, 140, 20), (portal_cx, portal_cy), 36, 4)
            pygame.draw.circle(surface, (255, 220, 80), (portal_cx, portal_cy), 33, 2)

        # Centelhas e faíscas incandescentes giratórias orbitando o portal
        for i_faisca in range(16):
            ang_f = (tick * 0.08 + i_faisca * (math.tau / 16))
            raio_f = 38 + 5 * math.sin(tick * 0.2 + i_faisca * 1.5)
            fx = portal_cx + int(math.cos(ang_f) * raio_f)
            fy = portal_cy + int(math.sin(ang_f) * raio_f)
            cor_f = (255, 235, 100) if i_faisca % 2 == 0 else (255, 140, 40)
            pygame.draw.circle(surface, cor_f, (fx, fy), 2 if i_faisca % 3 == 0 else 1)

        # ------------------------------------------------------------------
        # PIZZA DO SANCTUM SANCTORUM (Gag Cômica: Mesa de Apoio com Fatias Quentes)
        # ------------------------------------------------------------------
        px_mesa = 524
        py_mesa = 158
        # Sombra e mesinha redonda de apoio
        pygame.draw.ellipse(surface, (18, 14, 12), (px_mesa - 16, py_mesa + 20, 32, 6))
        pygame.draw.rect(surface, (45, 34, 26), (px_mesa - 2, py_mesa - 2, 4, 22))
        pygame.draw.ellipse(surface, (58, 44, 34), (px_mesa - 18, py_mesa - 8, 36, 14))
        pygame.draw.ellipse(surface, (72, 54, 42), (px_mesa - 16, py_mesa - 7, 32, 10))

        # Caixa de Pizza Quadrada Aberta
        caixa_p_rect = pygame.Rect(px_mesa - 14, py_mesa - 16, 28, 18)
        pygame.draw.rect(surface, (215, 175, 130), caixa_p_rect)
        pygame.draw.rect(surface, (170, 130, 90), caixa_p_rect, 1)
        # Tampa dobrada para trás
        pygame.draw.polygon(surface, (190, 150, 105), [
            (caixa_p_rect.x, caixa_p_rect.y),
            (caixa_p_rect.right, caixa_p_rect.y),
            (caixa_p_rect.right - 3, caixa_p_rect.y - 10),
            (caixa_p_rect.x - 3, caixa_p_rect.y - 10),
        ])
        # Disco de Pizza com Massa e Queijo Derretido
        pygame.draw.ellipse(surface, (245, 195, 60), (px_mesa - 11, py_mesa - 14, 22, 13))
        # Rodelas de Pepperoni
        pep_pts = [(-6, -2), (0, -3), (5, -1), (-3, 2), (3, 2)]
        for dx_p, dy_p in pep_pts:
            pygame.draw.circle(surface, (190, 35, 30), (px_mesa + dx_p, py_mesa - 9 + dy_p), 2)
        # Cortes das fatias
        pygame.draw.line(surface, (160, 110, 40), (px_mesa - 10, py_mesa - 8), (px_mesa + 10, py_mesa - 8), 1)
        pygame.draw.line(surface, (160, 110, 40), (px_mesa, py_mesa - 13), (px_mesa, py_mesa - 3), 1)

        # Fumaça / Vapor de Queijo Quente subindo em espiral
        for i_fum in range(3):
            fum_ox = int(math.sin((tick + i_fum * 24) * 0.12) * 3)
            fum_oy = ((tick * 1 + i_fum * 10) % 22)
            pygame.draw.circle(surface, (240, 240, 248), (px_mesa - 6 + i_fum * 6 + fum_ox, py_mesa - 18 - fum_oy), 1 + (i_fum % 2))

        # Latinha de refrigerante ao lado da caixa
        pygame.draw.rect(surface, (215, 35, 35), (px_mesa + 16, py_mesa - 10, 6, 12))
        pygame.draw.rect(surface, (225, 225, 235), (px_mesa + 16, py_mesa - 11, 6, 2))

        # Efeito de micro-feitiço térmico se o Dr. Estranho estiver falando sobre a pizza
        if falando_estranho and ("pizza" in texto_atual.lower() or "sanctum" in texto_atual.lower()):
            pygame.draw.line(surface, (255, 180, 50), (568, 146), (px_mesa + 4, py_mesa - 10), 1)
            pygame.draw.circle(surface, (255, 220, 80), (px_mesa + 4, py_mesa - 10), 3)

        # ------------------------------------------------------------------
        # 4. TRÊS ESTAÇÕES DE TRABALHO DOS CRIADORES (Gabriel, Danilo, João)
        # ------------------------------------------------------------------
        devs_info = [
            ("GABRIEL", (45, 115, 215), 180),
            ("DANILO", (220, 110, 45), 320),
            ("JOÃO", (50, 175, 90), 460),
        ]

        for nome, cor_camisa, cx in devs_info:
            # 4.1 Cadeira Gamer com encosto ergonômico esportivo
            pygame.draw.rect(surface, (18, 22, 32), (cx - 18, 88, 36, 44))
            pygame.draw.rect(surface, (28, 34, 48), (cx - 16, 90, 32, 40))
            pygame.draw.rect(surface, cor_camisa, (cx - 14, 92, 28, 28), 1)
            pygame.draw.rect(surface, (38, 44, 60), (cx - 10, 91, 20, 6))

            # 4.2 Mesa de desenvolvimento chanfrada
            pygame.draw.rect(surface, (68, 50, 38), (cx - 40, 126, 80, 42))
            pygame.draw.rect(surface, (42, 32, 24), (cx - 40, 126, 80, 42), 1)
            pygame.draw.rect(surface, (54, 40, 30), (cx + 20, 136, 18, 30))
            pygame.draw.rect(surface, (210, 215, 225), (cx + 27, 150, 4, 2))

            # Gabinete gamer com cooler LED RGB pulsante
            pygame.draw.rect(surface, (22, 25, 34), (cx - 38, 140, 16, 26))
            cor_led = (0, 230, 255) if (tick // 15 + cx) % 3 == 0 else ((255, 60, 120) if (tick // 15 + cx) % 3 == 1 else (60, 240, 80))
            pygame.draw.rect(surface, cor_led, (cx - 35, 144, 3, 3))
            pygame.draw.rect(surface, (0, 210, 240), (cx - 35, 152, 10, 2))
            # Halo de iluminação RGB projetado no assoalho sob o gabinete
            pygame.draw.ellipse(surface, (cor_led[0] // 5, cor_led[1] // 5, cor_led[2] // 5), (cx - 44, 166, 28, 6))

            # 4.3 Monitores Vivos Customizados por Criador
            mon_rect = pygame.Rect(cx - 38, 98, 32, 28)
            pygame.draw.rect(surface, (35, 40, 52), mon_rect)
            pygame.draw.rect(surface, (10, 16, 28), mon_rect.inflate(-4, -4))
            pygame.draw.rect(surface, (70, 85, 115), mon_rect, 1)
            pygame.draw.rect(surface, (30, 35, 45), (cx - 24, 126, 8, 3))

            if nome == "GABRIEL":
                # Monitor do Gabriel: Jogo Fake ID em miniatura rodando!
                # Chão verde e McLovin pixel art azul andando e socando
                pygame.draw.rect(surface, (16, 24, 46), (mon_rect.x + 2, mon_rect.y + 2, mon_rect.width - 4, mon_rect.height - 4))
                pygame.draw.rect(surface, (34, 130, 48), (mon_rect.x + 2, mon_rect.bottom - 7, mon_rect.width - 4, 5))
                mc_mini_x = mon_rect.x + 4 + ((tick // 6) % 16)
                pygame.draw.rect(surface, (36, 112, 130), (mc_mini_x, mon_rect.bottom - 13, 4, 6))      # Corpo McLovin
                pygame.draw.rect(surface, (240, 205, 175), (mc_mini_x + 1, mon_rect.bottom - 15, 2, 2))  # Cabeça
                # Inimigozinho vermelho no canto
                pygame.draw.rect(surface, (215, 45, 45), (mon_rect.right - 8, mon_rect.bottom - 12, 4, 5))
                # Mini HUD superior
                pygame.draw.rect(surface, (50, 240, 80), (mon_rect.x + 3, mon_rect.y + 3, 10, 2))
                # Acessório da mesa: garrafa térmica ciano
                pygame.draw.rect(surface, (0, 210, 255), (cx + 8, 124, 6, 10))
                pygame.draw.rect(surface, (45, 115, 215), (cx - 4, 127, 6, 7))

            elif nome == "DANILO":
                # Monitor do Danilo: Terminal retrô com 190 testes OK e 60 FPS
                pygame.draw.rect(surface, (8, 12, 16), (mon_rect.x + 2, mon_rect.y + 2, mon_rect.width - 4, mon_rect.height - 4))
                pygame.draw.line(surface, (50, 255, 120), (mon_rect.x + 4, mon_rect.y + 5), (mon_rect.x + 24, mon_rect.y + 5), 1)
                pygame.draw.line(surface, (0, 240, 255), (mon_rect.x + 4, mon_rect.y + 10), (mon_rect.x + 26, mon_rect.y + 10), 1)
                pygame.draw.line(surface, (50, 255, 120), (mon_rect.x + 4, mon_rect.y + 15), (mon_rect.x + 22, mon_rect.y + 15), 1)
                # Cursor verde piscante
                if (tick // 14) % 2 == 0:
                    pygame.draw.rect(surface, (50, 255, 120), (mon_rect.x + 4, mon_rect.y + 19, 4, 2))
                # Caneca de café com fumaça aromática
                pygame.draw.rect(surface, (215, 160, 95), (cx + 6, 128, 12, 5))
                pygame.draw.rect(surface, (180, 40, 40), (cx + 8, 129, 8, 2))
                fum_caf = ((tick * 1) % 18)
                fum_c_x = cx + 12 + int(math.sin(tick * 0.16) * 2)
                pygame.draw.circle(surface, (230, 230, 240), (fum_c_x, 124 - fum_caf), 1)

            else:
                # Monitor do João: Kanban do Multiverso 100% concluído
                pygame.draw.rect(surface, (22, 18, 40), (mon_rect.x + 2, mon_rect.y + 2, mon_rect.width - 4, mon_rect.height - 4))
                pygame.draw.rect(surface, (255, 215, 0), (mon_rect.x + 4, mon_rect.y + 5, 22, 3))
                for si in range(3):
                    pygame.draw.circle(surface, (255, 230, 70), (mon_rect.x + 7 + si * 8, mon_rect.y + 12), 2)
                pygame.draw.line(surface, (80, 240, 120), (mon_rect.x + 4, mon_rect.y + 18), (mon_rect.x + 24, mon_rect.y + 18), 1)
                # Caderno de anotações
                pygame.draw.rect(surface, (45, 175, 85), (cx - 4, 127, 6, 7))
                pygame.draw.rect(surface, (255, 230, 70), (cx + 8, 128, 8, 5))

            # Teclado mecânico e mouse
            pygame.draw.rect(surface, (32, 36, 48), (cx - 14, 128, 28, 6))
            pygame.draw.rect(surface, (20, 22, 30), (cx + 16, 128, 8, 5))

            # Plaquinha neon com nome do criador
            badge_nome = pygame.Rect(cx - 24, 68, 48, 13)
            pygame.draw.rect(surface, (14, 18, 28), badge_nome)
            # Se for o locutor ativo, badge brilha com borda dupla
            esta_falando_esse_dev = (
                (nome == "DANILO" and falando_danilo) or
                (nome == "GABRIEL" and falando_gabriel) or
                (nome == "JOÃO" and falando_joao)
            )
            borda_dev = AMARELO if esta_falando_esse_dev else cor_camisa
            pygame.draw.rect(surface, borda_dev, badge_nome, 2 if esta_falando_esse_dev else 1)
            self._texto(surface, nome, self.fonte_hud_bold, (255, 255, 255) if esta_falando_esse_dev else (220, 225, 235), center=badge_nome.center)

            # Setinha indicadora flutuante se este dev for o locutor ativo
            if esta_falando_esse_dev:
                seta_y = 62 + int(math.sin(tick * 0.25) * 2)
                pygame.draw.polygon(surface, AMARELO, [(cx, seta_y + 4), (cx - 4, seta_y), (cx + 4, seta_y)])

            # 4.4 Desenvolvedores NA FRENTE DA MESA (com sombra e gesticulação)
            y_dev = 154
            # Spotlight no chão se for o locutor ativo
            if esta_falando_esse_dev:
                pygame.draw.ellipse(surface, cor_camisa, (cx - 18, 192, 36, 10))
                pygame.draw.ellipse(surface, (255, 240, 180), (cx - 14, 193, 28, 7), 1)
            else:
                pygame.draw.ellipse(surface, (18, 14, 12), (cx - 14, 194, 28, 7))

            # Renderização do Sprite do Dev
            sprite_renderizado = None
            if nome == "DANILO":
                sprite_renderizado = getattr(self, "sprite_danilo", None)
            elif nome == "GABRIEL":
                sprite_renderizado = getattr(self, "sprite_gabriel", None)
            elif nome == "JOÃO":
                sprite_renderizado = getattr(self, "sprite_joao", None)

            if sprite_renderizado is not None:
                surface.blit(sprite_renderizado, (cx - sprite_renderizado.get_width() // 2, y_dev))
            else:
                pygame.draw.rect(surface, cor_camisa, (cx - 10, y_dev + 14, 20, 26))
                pygame.draw.rect(surface, (240, 205, 175), (cx - 8, y_dev + 2, 16, 14))
                pygame.draw.rect(surface, (50, 35, 25), (cx - 9, y_dev, 18, 6))

            # GESTOS DINÂMICOS
            if nome == "DANILO" and (falando_danilo or despedida_portal):
                # Danilo brinda erguendo a caneca de café no ar!
                pygame.draw.rect(surface, (215, 160, 95), (cx + 12, y_dev + 12, 8, 8))
                pygame.draw.rect(surface, (180, 40, 40), (cx + 13, y_dev + 13, 6, 3))
                pygame.draw.circle(surface, (240, 240, 250), (cx + 16, y_dev + 8 - ((tick * 1) % 8)), 1)
            elif nome == "GABRIEL" and (falando_gabriel or despedida_portal):
                # Gabriel acena com a mão dando tchau
                br_ox = int((tick // 8) % 2) * 2
                pygame.draw.circle(surface, (240, 205, 175), (cx + 14 + br_ox, y_dev + 10), 3)
            elif nome == "JOÃO" and (falando_joao or despedida_portal):
                # João segura a prancheta de nota 10 dando joinha
                pygame.draw.rect(surface, (255, 230, 80), (cx - 16, y_dev + 14, 6, 8))
                pygame.draw.circle(surface, (240, 205, 175), (cx - 13, y_dev + 12), 2)

        # ------------------------------------------------------------------
        # MCLOVIN (À Esquerda ou Sendo Sugado no Portal na Despedida)
        # ------------------------------------------------------------------
        cx_mc = 60
        if despedida_portal:
            # McLovin flutuando e sendo puxado para dentro do portal cósmico!
            sug_x = portal_cx - 20 + int(math.sin(tick * 0.3) * 6)
            sug_y = portal_cy + 10 + int(math.cos(tick * 0.3) * 5)
            # Poeira cósmica onde McLovin estava no chão à esquerda
            pygame.draw.ellipse(surface, (70, 50, 25), (cx_mc - 16, 194, 32, 6))
            pygame.draw.circle(surface, (255, 215, 80), (cx_mc, 188 - ((tick * 2) % 20)), 2)

            # Sprite do McLovin flutuando no portal em partículas
            if getattr(self, "sprite_mclovin_final", None) is not None:
                mc_peq = pygame.transform.scale_by(self.sprite_mclovin_final, 0.75)
                surface.blit(mc_peq, (sug_x - mc_peq.get_width() // 2, sug_y - mc_peq.get_height() // 2))
            else:
                pygame.draw.rect(surface, (36, 112, 130), (sug_x - 8, sug_y - 12, 16, 24))
            self._texto(surface, "ADEUS!", self.fonte_hud_bold, AMARELO, center=(sug_x, sug_y - 24))
        else:
            # McLovin em pé no laboratório estupefato
            tremor_mc = int(math.sin(tick * 0.8) * 1.5) if falando_mclovin else 0
            # Spotlight no chão se for o locutor
            if falando_mclovin:
                pygame.draw.ellipse(surface, AMARELO, (cx_mc - 20, 192, 40, 10))
                pygame.draw.ellipse(surface, (255, 255, 200), (cx_mc - 16, 193, 32, 7), 1)
                # Setinha amarela flutuante
                seta_mc_y = 104 + int(math.sin(tick * 0.25) * 2)
                pygame.draw.polygon(surface, AMARELO, [(cx_mc, seta_mc_y + 4), (cx_mc - 4, seta_mc_y), (cx_mc + 4, seta_mc_y)])
            else:
                pygame.draw.ellipse(surface, (18, 14, 12), (cx_mc - 16, 194, 32, 7))

            if getattr(self, "sprite_mclovin_final", None) is not None:
                surface.blit(self.sprite_mclovin_final, (cx_mc - self.sprite_mclovin_final.get_width() // 2 + tremor_mc, 134))
            else:
                pygame.draw.rect(surface, (36, 112, 130), (48 + tremor_mc, 150, 24, 38))
                pygame.draw.rect(surface, (240, 210, 175), (50 + tremor_mc, 132, 20, 20))
                pygame.draw.rect(surface, (60, 40, 25), (49 + tremor_mc, 128, 22, 8))
                pygame.draw.rect(surface, AMARELO, (70 + tremor_mc, 156, 10, 14))

            # Balão cômico retrô se McLovin estiver pedindo armas de fogo/pistola
            if falando_mclovin and ("pistola" in texto_atual.lower() or "arma" in texto_atual.lower() or "software" in texto_atual.lower()):
                balao_x = cx_mc + 16
                balao_y = 114
                pygame.draw.rect(surface, (245, 245, 250), (balao_x - 8, balao_y - 8, 20, 14), border_radius=3)
                pygame.draw.rect(surface, (20, 20, 25), (balao_x - 8, balao_y - 8, 20, 14), 1, border_radius=3)
                self._texto(surface, "!?", self.fonte_hud_bold, (215, 30, 30), center=(balao_x + 2, balao_y - 1), sombra=False)

            self._texto(surface, "McLovin", self.fonte_hud_bold, AMARELO, center=(cx_mc, 118))

        # ------------------------------------------------------------------
        # DOUTOR ESTRANHO (À Direita, Mago Supremo e Guardião)
        # ------------------------------------------------------------------
        cx_doc = 580
        # Spotlight no chão se for o locutor ativo
        if falando_estranho:
            pygame.draw.ellipse(surface, (255, 110, 110), (cx_doc - 20, 192, 40, 10))
            pygame.draw.ellipse(surface, (255, 200, 200), (cx_doc - 16, 193, 32, 7), 1)
            seta_doc_y = 104 + int(math.sin(tick * 0.25) * 2)
            pygame.draw.polygon(surface, (255, 110, 110), [(cx_doc, seta_doc_y + 4), (cx_doc - 4, seta_doc_y), (cx_doc + 4, seta_doc_y)])
        else:
            pygame.draw.ellipse(surface, (18, 14, 12), (cx_doc - 16, 194, 32, 7))

        if getattr(self, "sprite_dr_estranho_final", None) is not None:
            surface.blit(self.sprite_dr_estranho_final, (cx_doc - self.sprite_dr_estranho_final.get_width() // 2, 134))
        else:
            pygame.draw.rect(surface, (190, 35, 35), (566, 142, 28, 46))
            pygame.draw.rect(surface, (30, 45, 95), (570, 150, 20, 34))
            pygame.draw.rect(surface, (240, 210, 175), (571, 132, 18, 20))
            pygame.draw.rect(surface, (35, 35, 45), (570, 128, 20, 8))

        # Olho de Agamotto pulsante no peito do Dr. Estranho
        cor_olho = (40, 255, 160) if (tick // 10) % 2 == 0 else (0, 210, 240)
        pygame.draw.circle(surface, cor_olho, (cx_doc - 1, 156), 4 if falando_estranho else 3)
        self._texto(surface, "Dr. Estranho", self.fonte_hud_bold, (255, 120, 120), center=(cx_doc, 118))

        # ------------------------------------------------------------------
        # 5. EFEITO COMEMORATIVO DE CONFETES E FESTA MULTIVERSAL
        # ------------------------------------------------------------------
        cores_confete = [(255, 215, 0), (0, 230, 255), (255, 80, 140), (80, 240, 100), (255, 255, 255)]
        for i_conf in range(28):
            conf_x = (i_conf * 23 + (tick * (1 + i_conf % 2)) + int(math.sin(tick * 0.1 + i_conf) * 5)) % LARGURA
            conf_y = (i_conf * 15 + (tick * 2)) % 220
            cor_conf = cores_confete[i_conf % len(cores_confete)]
            surface.set_at((conf_x, conf_y), cor_conf)
            surface.set_at((conf_x + 1, conf_y), cor_conf)

        # ------------------------------------------------------------------
        # Caixa de Diálogo Aprimorada com suporte completo a Word-Wrap
        # ------------------------------------------------------------------
        caixa = pygame.Rect(20, 246, LARGURA - 40, 96)
        # Sombra da caixa
        pygame.draw.rect(surface, (5, 6, 10), caixa.move(2, 2))
        self._moldura(surface, caixa, CIANO)

        locutor = fala.get("locutor", "")
        texto = fala.get("texto", "")
        cor_locutor = fala.get("cor", AMARELO)

        # Badge do locutor
        larg_badge = max(60, len(locutor) * 8 + 16)
        badge_loc = pygame.Rect(caixa.x + 10, caixa.y + 6, min(160, larg_badge), 16)
        pygame.draw.rect(surface, (18, 24, 38), badge_loc)
        pygame.draw.rect(surface, cor_locutor, badge_loc, 1)
        self._texto(surface, locutor.upper(), self.fonte_hud_bold, cor_locutor, center=badge_loc.center)

        # Se algum dos personagens for o locutor, exibe o retrato com moldura temática retrô 8-bit
        loc_low = locutor.lower()
        retrato_atual = None
        cor_moldura_ret = (255, 160, 80)
        if loc_low == "danilo" and getattr(self, "retrato_danilo", None) is not None:
            retrato_atual = self.retrato_danilo
            cor_moldura_ret = (255, 160, 80)
        elif loc_low == "gabriel" and getattr(self, "retrato_gabriel", None) is not None:
            retrato_atual = self.retrato_gabriel
            cor_moldura_ret = (45, 115, 215)
        elif loc_low in ("joão", "joao") and getattr(self, "retrato_joao", None) is not None:
            retrato_atual = self.retrato_joao
            cor_moldura_ret = (50, 175, 90)
        elif "shadow" in loc_low and getattr(self, "retrato_shadow_mclovin", None) is not None:
            retrato_atual = self.retrato_shadow_mclovin
            cor_moldura_ret = (160, 32, 240)
        elif "mclovin" in loc_low and getattr(self, "retrato_mclovin", None) is not None:
            retrato_atual = self.retrato_mclovin
            cor_moldura_ret = (241, 196, 15)
        elif ("estranho" in loc_low or "strange" in loc_low or "doutor" in loc_low) and getattr(self, "retrato_dr_estranho", None) is not None:
            retrato_atual = self.retrato_dr_estranho
            cor_moldura_ret = (255, 110, 110)

        if retrato_atual is not None:
            mold_ret = pygame.Rect(caixa.x + 10, caixa.y + 22, 68, 68)
            self._desenhar_moldura_pixel_art(surface, mold_ret, cor_primaria=cor_moldura_ret, cor_fundo=(14, 18, 30), cor_sombra=(6, 8, 14), borda_pixel=2)
            rw, rh = retrato_atual.get_size()
            if rw == 30 and rh == 30:
                ret_scaled = pygame.transform.scale_by(retrato_atual, 2.0)
            elif rw != 64 or rh != 64:
                ret_scaled = pygame.transform.smoothscale(retrato_atual, (64, 64))
            else:
                ret_scaled = retrato_atual
            surface.blit(ret_scaled, (mold_ret.x + 2, mold_ret.y + 2))
            rect_texto = pygame.Rect(caixa.x + 88, caixa.y + 24, caixa.width - 100, 64)
        else:
            rect_texto = pygame.Rect(caixa.x + 14, caixa.y + 26, caixa.width - 28, 58)

        # Texto com quebra de linha automática (word-wrap garantido)
        self._texto_multilinha(
            surface,
            texto,
            self.fonte_hud,
            BRANCO,
            rect_texto,
            espacamento=3,
            sombra=True,
            antialias=True,
        )

        # Indicador piscante de avanço
        if (tick // 22) % 2 == 0:
            prompt_txt = f"ESPAÇO / ENTER  [{indice + 1}/{total}]"
            self._texto(surface, prompt_txt, self.fonte_hud_bold, (140, 190, 220),
                        bottomright=(caixa.right - 10, caixa.bottom - 6))

    # ------------------------------------------------------------------ Expansões Arcade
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
            # Quadro 1: A Intervenção do Doutor Estranho
            self._texto(surface, "ATO 2: A IRA DO DOUTOR ESTRANHO", self.fonte_grande, (255, 140, 40), center=(LARGURA // 2, 34), sombra=False)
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
            # Quadro 2: O Rasgo no Tecido da Realidade
            self._texto(surface, "ATO 3: A RUPTURA DO MULTIVERSO!", self.fonte_grande, (255, 60, 60), center=(LARGURA // 2, 34), sombra=False)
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
            # Quadro 3: A Convocação e Queda no Multiverso
            self._texto(surface, "ATO 4: A JORNADA PARA VOLTAR PARA CASA", self.fonte_grande, CIANO, center=(LARGURA // 2, 34), sombra=False)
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
                ("sfx_golpe", "SFX: Golpe de Combate"),
                ("sfx_dash", "SFX: Esquiva (Dash Rápido)"),
                ("sfx_fragmento", "SFX: Fragmento Dimensional"),
                ("sfx_impacto", "SFX: Impacto / Dano Inimigo"),
                ("sfx_bonus", "SFX: Bônus de Combate"),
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
                prefixo = "▶ " if tocando_este else ("> " if sel else "  ")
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
                {"nome": "Shadow McLovin", "dim": "Street Fighter (Boss Final)", "sprite": "assets/Personagens/Shadow McLovin - Fase 11.png", "desc": "Nêmese definitiva do multiverso. Clone sombrio corrompido que domina projeções astrais, ondas de Hadouken e golpes devastadores."},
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

            # Carrega e exibe a imagem real do personagem com escala pixel-perfect
            spr = None
            img_caminho = info.get("sprite")
            if img_caminho:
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

            float_y = int(math.sin(tick * 0.09) * 4)
            if spr is not None:
                # Sombra dinâmica projetada no pedestal
                w_sombra = max(16, spr.get_width() - 10)
                pygame.draw.ellipse(surface, (12, 18, 30), (cx - w_sombra // 2, cy + 40, w_sombra, 12))
                surface.blit(spr, (cx - spr.get_width() // 2, cy - spr.get_height() // 2 + float_y))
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

    def desenhar_creditos(self, surface: pygame.Surface, tick: int = 0) -> None:
        """
        Tela de Créditos & Agradecimentos 8-bit com acabamento arcade:
        Homenagem à equipe de desenvolvimento acadêmico, professores e jogadores.
        """
        surface.fill((10, 14, 22))

        # Moldura estética arcade externa
        pygame.draw.rect(surface, (25, 45, 75), (4, 4, LARGURA - 8, ALTURA - 8), 1)
        pygame.draw.rect(surface, CIANO, (6, 6, LARGURA - 12, ALTURA - 12), 1)

        # Cantoneiras douradas
        for cx, cy in [(4, 4), (LARGURA - 7, 4), (4, ALTURA - 7), (LARGURA - 7, ALTURA - 7)]:
            pygame.draw.rect(surface, AMARELO, (cx, cy, 3, 3))

        # Cabeçalho com pulso dourado
        pulso = 210 + int(45 * math.sin(tick * 0.1))
        cor_tit = (pulso, pulso, min(255, pulso + 20))
        self._texto(surface, "CRÉDITOS & AGRADECIMENTOS", self.fonte_grande, cor_tit, center=(LARGURA // 2, 22))
        self._texto(surface, "FAKE ID  •  PROJETO ACADÊMICO", self.fonte_hud_bold, CIANO, center=(LARGURA // 2, 38))

        # Painel central translúcido
        painel = pygame.Rect(44, 56, LARGURA - 88, 260)
        pygame.draw.rect(surface, (14, 18, 30), painel)
        pygame.draw.rect(surface, (30, 48, 76), painel, 1)

        itens = [
            ("DIREÇÃO & GAME DESIGN", "Danilo Marques • Gabriel Costa • João Marcelo"),
            ("INSTITUIÇÃO & DISCIPLINA", "UNIESP — Ciência da Computação 2026"),
            ("DOCÊNCIA & ORIENTAÇÃO", "Prof. Ravel Vasconcelos (Sistemas Operacionais)"),
            ("PROGRAMAÇÃO & ENGINE", "Python 3.12 • Pygame-ce 2.5 (60 FPS)"),
            ("ARTE RETRÔ & RESOLUÇÃO", "Pixel Art 8-Bit • Resolução Lógica 640x360"),
            ("AGRADECIMENTOS ESPECIAIS", "Colegas de Turma, Familiares e Comunidade Open-Source"),
        ]

        # Retratos dos 3 Criadores no painel de créditos
        criadores_creditos = [
            ("GABRIEL", getattr(self, "retrato_gabriel", None), (45, 115, 215), (100, 190, 255)),
            ("DANILO", getattr(self, "retrato_danilo", None), (255, 160, 80), (255, 180, 100)),
            ("JOÃO", getattr(self, "retrato_joao", None), (50, 175, 90), (120, 230, 130)),
        ]

        y_criad = painel.y + 16
        for nome_c, ret_c, cor_m, cor_txt in criadores_creditos:
            mold_c = pygame.Rect(painel.x + 18, y_criad, 46, 46)
            pygame.draw.rect(surface, (14, 20, 32), mold_c)
            pygame.draw.rect(surface, cor_m, mold_c, 1)
            if ret_c is not None:
                ret_scaled = pygame.transform.scale(ret_c, (42, 42)) if ret_c.get_size() != (42, 42) else ret_c
                surface.blit(ret_scaled, (mold_c.x + 2, mold_c.y + 2))
            self._texto(surface, nome_c, self.fonte_hud_bold, cor_txt, center=(mold_c.centerx, mold_c.bottom + 8))
            y_criad += 76

        y_item = painel.y + 14
        centro_conteudo_x = (painel.x + 80 + painel.right) // 2
        for categoria, nome in itens:
            self._texto(surface, categoria, self.fonte_hud_bold, AMARELO, center=(centro_conteudo_x, y_item))
            self._texto(surface, nome, self.fonte_hud, BRANCO, center=(centro_conteudo_x, y_item + 14))
            y_item += 38

        # Mensagem final comemorativa
        msg_final = "* OBRIGADO POR JOGAR E VALIDAR O FAKE ID! *"
        self._texto(surface, msg_final, self.fonte_hud_bold, (60, 240, 140), center=(centro_conteudo_x, painel.bottom - 16))

        # Rodapé com instruções
        self._texto(surface, "[ENTER / ESPAÇO / ESC] Voltar ao Menu Principal", self.fonte_hud_bold, (140, 160, 190), center=(LARGURA // 2, 334))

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
        topo_luz = 0
        raio_cone = 90
        # Fio da lâmpada
        pygame.draw.line(surface, (50, 50, 60), (cx_luz, 0), (cx_luz, 60), 2)
        # Soquete e abajur verde clássico de biblioteca/escritório
        pygame.draw.polygon(surface, (30, 80, 50), [(cx_luz - 14, 70), (cx_luz + 14, 70), (cx_luz, 60)])
        pygame.draw.circle(surface, (255, 240, 160), (cx_luz, 72), 4)

        # Cone de luz suave semitransparente sobre a escrivaninha
        pulso_luz = int(math.sin(tick * 0.05) * 6)
        cor_luz = (255, 235, 170, 28 + pulso_luz)
        self._overlay_surf.fill((0, 0, 0, 0))
        pygame.draw.polygon(self._overlay_surf, cor_luz, [(cx_luz, 72), (cx_luz - raio_cone, 204), (cx_luz + raio_cone, 204)])
        surface.blit(self._overlay_surf, (0, 0))

        # 3. Escrivaninha de Madeira com a Máquina de Escrever (Resident Evil)
        mesa_rect = pygame.Rect(cx_luz - 55, 148, 110, 52)
        pygame.draw.rect(surface, (55, 38, 26), mesa_rect)
        pygame.draw.rect(surface, (38, 25, 16), mesa_rect, 2)
        # Gaveta e pés da mesa
        pygame.draw.rect(surface, (45, 30, 20), (mesa_rect.x + 8, mesa_rect.y + 12, 94, 18))
        pygame.draw.rect(surface, (200, 180, 100), (mesa_rect.centerx - 6, mesa_rect.y + 19, 12, 3))  # Puxador latão
        pygame.draw.rect(surface, (30, 20, 14), (mesa_rect.x + 6, mesa_rect.bottom, 8, 24))
        pygame.draw.rect(surface, (30, 20, 14), (mesa_rect.right - 14, mesa_rect.bottom, 8, 24))

        # Máquina de Escrever (Typewriter retrô)
        tw_x = cx_luz - 18
        tw_y = mesa_rect.y - 14
        pygame.draw.rect(surface, (40, 44, 52), (tw_x, tw_y, 36, 16))
        pygame.draw.rect(surface, (25, 28, 34), (tw_x + 2, tw_y + 4, 32, 10))
        # Rolo de papel e folha branca com texto datilografado
        pygame.draw.rect(surface, (18, 20, 24), (tw_x - 4, tw_y - 2, 44, 4))
        pygame.draw.rect(surface, (240, 240, 235), (tw_x + 8, tw_y - 8, 20, 8))
        pygame.draw.line(surface, (80, 80, 90), (tw_x + 10, tw_y - 5), (tw_x + 26, tw_y - 5), 1)

        # Fita de tinta (Ink Ribbon) ao lado
        pygame.draw.circle(surface, (20, 20, 24), (tw_x + 44, tw_y + 8), 5)
        pygame.draw.circle(surface, (180, 40, 40), (tw_x + 44, tw_y + 8), 2)

        # 4. Rádio Retrô chiando na estante (Silent Hill)
        estante = pygame.Rect(48, 110, 48, 88)
        pygame.draw.rect(surface, (42, 32, 24), estante)
        pygame.draw.rect(surface, (26, 18, 12), estante, 1)
        # Aparelho de rádio
        rad_rect = pygame.Rect(estante.x + 6, estante.y + 12, 36, 22)
        pygame.draw.rect(surface, (60, 45, 35), rad_rect)
        pygame.draw.rect(surface, (25, 20, 15), rad_rect, 1)
        # Dial e alto-falante
        pygame.draw.circle(surface, (20, 20, 20), (rad_rect.x + 10, rad_rect.y + 11), 6)
        pygame.draw.rect(surface, (0, 220, 255) if (tick // 18) % 2 == 0 else (0, 150, 180), (rad_rect.x + 20, rad_rect.y + 6, 12, 6))
        # Antena
        pygame.draw.line(surface, (160, 170, 180), (rad_rect.right - 4, rad_rect.y), (rad_rect.right + 2, rad_rect.y - 12), 1)

        # 5. Baú Dimensional no Canto (Item Box de Resident Evil)
        bau_rect = pygame.Rect(cx_luz + 85, 170, 44, 30)
        pygame.draw.rect(surface, (50, 55, 65), bau_rect)
        pygame.draw.rect(surface, (241, 196, 15), bau_rect, 1)
        pygame.draw.rect(surface, (30, 34, 42), (bau_rect.x + 2, bau_rect.y + 2, bau_rect.width - 4, 8))
        pygame.draw.circle(surface, (241, 196, 15), (bau_rect.centerx, bau_rect.y + 12), 3)

        # 5.1 Máquina de Café Expresso Cósmica na mesa
        cafe_x, cafe_y = mesa_rect.x + 14, mesa_rect.y - 12
        pygame.draw.rect(surface, (180, 50, 50), (cafe_x, cafe_y, 16, 14))
        pygame.draw.rect(surface, (40, 40, 50), (cafe_x, cafe_y, 16, 14), 1)
        pygame.draw.rect(surface, (255, 230, 200), (cafe_x + 4, cafe_y + 8, 8, 4))
        # Vapor/Fumacinha do café quente subindo
        fum_dy = int((tick * 0.8) % 12)
        pygame.draw.line(surface, (220, 230, 255), (cafe_x + 7, cafe_y - 2 - fum_dy), (cafe_x + 9, cafe_y - 5 - fum_dy), 1)

        # 5.2 Doutor Estranho de braços cruzados ao lado da estante
        doc_x, doc_y = 108, 148
        pygame.draw.ellipse(surface, (0, 0, 0, 110), (doc_x - 12, doc_y + 36, 24, 7))
        # Capa de Levitação vermelha
        pygame.draw.polygon(surface, (180, 30, 30), [(doc_x - 10, doc_y + 10), (doc_x + 10, doc_y + 10), (doc_x + 12, doc_y + 36), (doc_x - 12, doc_y + 36)])
        # Túnica azul do mago supremo
        pygame.draw.rect(surface, (30, 70, 140), (doc_x - 6, doc_y + 12, 12, 22))
        # Olho de Agamotto no peito
        pygame.draw.circle(surface, (255, 215, 0), (doc_x, doc_y + 16), 2)
        # Cabeça / Cabelo grisalho icônico
        pygame.draw.rect(surface, (235, 200, 170), (doc_x - 5, doc_y, 10, 10))
        pygame.draw.rect(surface, (40, 40, 40), (doc_x - 5, doc_y - 3, 10, 4))
        pygame.draw.rect(surface, (200, 200, 210), (doc_x - 6, doc_y - 1, 2, 4))  # Mecha grisalha
        pygame.draw.rect(surface, (200, 200, 210), (doc_x + 4, doc_y - 1, 2, 4))

        # Balão de fala do Doutor Estranho
        if fala_estranho:
            balao_w = min(280, len(fala_estranho) * 6 + 24)
            balao_h = 36
            bx = max(10, min(LARGURA - balao_w - 10, doc_x - balao_w // 2))
            by = doc_y - balao_h - 10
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
