"""
props.py — Sistema de Objetos Destrutíveis e Snacks de Cura para McLovin: Multiverso 8-Bit.

Implementa cenários vivos e reativos segundo os padrões Hallmark:
- 11 Props temáticos exclusivos (1 para cada dimensão).
- Física de estilhaços pixel art ao quebrar.
- Drops de Snacks de cura retrô temáticos ou pontos de Hall da Fama.
"""

from __future__ import annotations
import math
import os
import random
from typing import Any
import pygame

_CACHE_SOMBRA_ELIPSE: dict[tuple[int, int, int], pygame.Surface] = {}
_CACHE_SPRITE_PROP: dict[tuple[str, int, int], pygame.Surface | None] = {}
_CACHE_SPRITE_SNACK: dict[str, pygame.Surface | None] = {}


def _obter_sprite_prop(tipo: str, tamanho: tuple[int, int] = (24, 24)) -> pygame.Surface | None:
    """Carrega e cacheia o sprite pixel-art 24x24 do prop destrutível em modo zero-alloc."""
    chave = (str(tipo), max(8, int(tamanho[0])), max(8, int(tamanho[1])))
    if chave in _CACHE_SPRITE_PROP:
        return _CACHE_SPRITE_PROP[chave]
    surf: pygame.Surface | None = None
    try:
        import recursos
        caminho = recursos.caminho_absoluto(f"assets/sprites/prop_{tipo}.png")
        if os.path.isfile(caminho):
            img = pygame.image.load(caminho)
            if pygame.display.get_surface():
                img = img.convert_alpha()
            if img.get_size() != (chave[1], chave[2]):
                img = pygame.transform.scale(img, (chave[1], chave[2]))
            surf = img
    except Exception:
        surf = None
    _CACHE_SPRITE_PROP[chave] = surf
    return surf


def _obter_sprite_snack(tipo: str) -> pygame.Surface | None:
    """Carrega e cacheia o sprite pixel-art 16x16 do snack de cura em modo zero-alloc."""
    chave = str(tipo)
    if chave in _CACHE_SPRITE_SNACK:
        return _CACHE_SPRITE_SNACK[chave]
    surf: pygame.Surface | None = None
    try:
        import recursos
        caminho = recursos.caminho_absoluto(f"assets/sprites/snack_{tipo}.png")
        if os.path.isfile(caminho):
            img = pygame.image.load(caminho)
            if pygame.display.get_surface():
                img = img.convert_alpha()
            if img.get_size() != (16, 16):
                img = pygame.transform.scale(img, (16, 16))
            surf = img
    except Exception:
        surf = None
    _CACHE_SPRITE_SNACK[chave] = surf
    return surf


def _obter_sombra_elipse(largura: int, altura: int, alpha: int) -> pygame.Surface:
    """Retorna superfície de sombra elíptica em cache para renderização sem alocações por frame."""
    chave = (max(4, int(largura)), max(2, int(altura)), max(10, min(255, int(alpha))))
    surf = _CACHE_SOMBRA_ELIPSE.get(chave)
    if surf is None:
        if len(_CACHE_SOMBRA_ELIPSE) >= 128:
            _CACHE_SOMBRA_ELIPSE.clear()
        surf = pygame.Surface((chave[0], chave[1]), pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 0, 0, chave[2]), surf.get_rect())
        _CACHE_SOMBRA_ELIPSE[chave] = surf
    return surf

# ----------------------------------------------------------------------
# Banco de Dados dos Props e Snacks por Dimensão
# ----------------------------------------------------------------------
DADOS_PROPS_DIMENSAO: dict[int, dict[str, Any]] = {
    1: {
        "nome": "Caixote de Suprimentos TLOU",
        "tipo": "caixote_tlou",
        "cor_base": (95, 78, 56),
        "cor_borda": (55, 42, 28),
        "cor_detalhe": (145, 120, 80),
        "cor_estilhaco": [(110, 88, 62), (85, 68, 48), (145, 120, 80), (220, 190, 60)],
        "snack_nome": "Ração Militar",
        "snack_cura": 10,
        "snack_cor": (210, 160, 90),
        "snack_tipo": "racao",
    },
    2: {
        "nome": "Urna Grega de Cerâmica GoW",
        "tipo": "urna_gow",
        "cor_base": (175, 90, 48),
        "cor_borda": (95, 45, 20),
        "cor_detalhe": (245, 195, 55),
        "cor_estilhaco": [(185, 95, 52), (140, 70, 35), (245, 200, 60), (255, 230, 120)],
        "snack_nome": "Néctar do Olimpo",
        "snack_cura": 10,
        "snack_cor": (255, 215, 0),
        "snack_tipo": "nectar",
    },
    3: {
        "nome": "Bloco de Minério Minecraft",
        "tipo": "minerio_minecraft",
        "cor_base": (115, 115, 115),
        "cor_borda": (60, 60, 60),
        "cor_detalhe": (0, 230, 240),
        "cor_estilhaco": [(125, 125, 125), (80, 80, 80), (0, 240, 255), (210, 255, 255)],
        "snack_nome": "Fatia de Melancia",
        "snack_cura": 10,
        "snack_cor": (230, 45, 65),
        "snack_tipo": "melancia",
    },
    4: {
        "nome": "Caixa de Pizza Freddy Fazbear",
        "tipo": "pizza_fnaf",
        "cor_base": (185, 45, 45),
        "cor_borda": (100, 20, 20),
        "cor_detalhe": (245, 225, 175),
        "cor_estilhaco": [(195, 50, 50), (240, 220, 160), (255, 200, 40), (70, 20, 20)],
        "snack_nome": "Fatia de Pizza Fazbear",
        "snack_cura": 10,
        "snack_cor": (255, 195, 45),
        "snack_tipo": "pizza",
    },
    5: {
        "nome": "Monitor de Item Sonic",
        "tipo": "monitor_sonic",
        "cor_base": (45, 55, 75),
        "cor_borda": (20, 25, 38),
        "cor_detalhe": (0, 210, 255),
        "cor_estilhaco": [(50, 65, 90), (0, 220, 255), (240, 250, 255), (255, 215, 0)],
        "snack_nome": "Anel Dourado",
        "snack_cura": 8,
        "snack_cor": (255, 225, 20),
        "snack_tipo": "anel",
    },
    6: {
        "nome": "Terminal Tecnológico SHIELD",
        "tipo": "terminal_shield",
        "cor_base": (35, 48, 65),
        "cor_borda": (15, 22, 32),
        "cor_detalhe": (40, 230, 130),
        "cor_estilhaco": [(45, 60, 80), (50, 240, 140), (0, 200, 255), (180, 200, 220)],
        "snack_nome": "Energético Stark",
        "snack_cura": 10,
        "snack_cor": (0, 235, 255),
        "snack_tipo": "refri",
    },
    7: {
        "nome": "Abóbora Iluminada de Halloween",
        "tipo": "abobora_slasher",
        "cor_base": (235, 105, 25),
        "cor_borda": (130, 50, 12),
        "cor_detalhe": (255, 235, 90),
        "cor_estilhaco": [(245, 115, 30), (255, 235, 90), (145, 60, 15), (75, 160, 45)],
        "snack_nome": "Doce de Halloween",
        "snack_cura": 10,
        "snack_cor": (255, 145, 25),
        "snack_tipo": "doce",
    },
    8: {
        "nome": "Caixa de Sabão Clube da Luta",
        "tipo": "sabao_fightclub",
        "cor_base": (90, 72, 60),
        "cor_borda": (48, 38, 30),
        "cor_detalhe": (255, 140, 190),
        "cor_estilhaco": [(95, 75, 62), (255, 145, 195), (255, 200, 225), (45, 35, 28)],
        "snack_nome": "Café Amargo do Clube",
        "snack_cura": 10,
        "snack_cor": (135, 80, 45),
        "snack_tipo": "cafe",
    },
    9: {
        "nome": "Bloco de Madeira ABC Toy Story",
        "tipo": "bloco_toystory",
        "cor_base": (220, 65, 65),
        "cor_borda": (120, 30, 30),
        "cor_detalhe": (255, 235, 85),
        "cor_estilhaco": [(230, 75, 75), (255, 235, 90), (60, 140, 230), (255, 255, 255)],
        "snack_nome": "Biscoito do Andy",
        "snack_cura": 10,
        "snack_cor": (225, 185, 125),
        "snack_tipo": "biscoito",
    },
    10: {
        "nome": "Canister Criogênico InGen",
        "tipo": "canister_jurassic",
        "cor_base": (55, 75, 95),
        "cor_borda": (25, 38, 52),
        "cor_detalhe": (255, 215, 0),
        "cor_estilhaco": [(65, 85, 110), (255, 220, 30), (0, 240, 255), (190, 210, 230)],
        "snack_nome": "Suco Tropical InGen",
        "snack_cura": 10,
        "snack_cor": (85, 235, 105),
        "snack_tipo": "suco",
    },
    11: {
        "nome": "Barril de Madeira Street Fighter",
        "tipo": "barril_sf",
        "cor_base": (125, 85, 50),
        "cor_borda": (65, 42, 22),
        "cor_detalhe": (175, 175, 185),
        "cor_estilhaco": [(135, 90, 55), (95, 60, 35), (180, 180, 190), (240, 180, 60)],
        "snack_nome": "Hambúrguer McLovin",
        "snack_cura": 12,
        "snack_cor": (245, 185, 65),
        "snack_tipo": "burger",
    },
}


class ParticulaEstilhaco:
    """Partícula de escombro/estilhaço gerada ao quebrar um prop."""

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        cor: tuple[int, int, int],
        tamanho: int = 3,
        tempo_vida: int = 24,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.cor = cor
        self.tamanho = tamanho
        self.tempo_vida = tempo_vida
        self.vida_max = tempo_vida
        self.gravidade = 0.22
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravidade
        self.vx *= 0.94
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        tam = max(1, self.tamanho if self.tempo_vida > self.vida_max // 2 else self.tamanho - 1)
        pygame.draw.rect(surface, self.cor, (round(self.x), round(self.y), tam, tam))


class SnackCura:
    """Item comestível ou relíquia de cura solta ao destruir um prop."""

    def __init__(
        self,
        x: float,
        y: float,
        nome: str,
        cura: int,
        cor: tuple[int, int, int],
        tipo: str = "burger",
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.nome = nome
        self.cura = cura
        self.cor = cor
        self.tipo = tipo
        self.rect = pygame.Rect(round(x - 9), round(y - 9), 18, 18)
        self.tempo_vida = 450  # ~7.5 segundos a 60 FPS
        self.coletado = False

    def atualizar(self) -> None:
        if self.coletado:
            return
        self.tempo_vida -= 1

    @property
    def expirado(self) -> bool:
        return self.tempo_vida <= 0 or self.coletado

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if self.coletado or self.tempo_vida <= 0:
            return

        # Pisca nos últimos 80 frames antes de sumir
        if self.tempo_vida < 80 and (self.tempo_vida // 6) % 2 == 0:
            return

        # Flutuação suave (bobbing)
        dy = int(math.sin(tick * 0.12) * 2.5)
        cx = round(self.x)
        cy = round(self.y) + dy
        self.rect.center = (cx, cy)

        # Sombra fixa no chão (cache único sem realocações) e halo aditivo de energia
        raio_aureola = 9
        sombra = _obter_sombra_elipse(raio_aureola * 2, 8, 90)
        surface.blit(sombra, (cx - raio_aureola, round(self.y) + 8))
        try:
            from efeitos import desenhar_halo_luz
            desenhar_halo_luz(surface, cx, cy, 12, self.cor[:3], alpha_max=48)
        except Exception:
            pass

        # Sprite pixel art dedicado do snack (com fallback vetorial por tipo)
        sprite_snack = _obter_sprite_snack(self.tipo)
        if sprite_snack is not None:
            surface.blit(sprite_snack, (cx - sprite_snack.get_width() // 2, cy - sprite_snack.get_height() // 2))
        elif self.tipo == "pizza":
            # Fatia triangular de pizza
            pts = [(cx - 6, cy + 5), (cx + 6, cy + 5), (cx, cy - 6)]
            pygame.draw.polygon(surface, (255, 205, 50), pts)
            pygame.draw.line(surface, (180, 85, 30), (cx - 6, cy + 5), (cx + 6, cy + 5), 2)
            pygame.draw.circle(surface, (200, 35, 35), (cx - 2, cy + 1), 2)
            pygame.draw.circle(surface, (200, 35, 35), (cx + 2, cy + 3), 1)

        elif self.tipo == "anel":
            # Anel giratório do Sonic
            larg_anel = max(2, int(abs(math.cos(tick * 0.14)) * 6) + 2)
            r_anel = pygame.Rect(cx - larg_anel, cy - 6, larg_anel * 2, 12)
            pygame.draw.ellipse(surface, (255, 225, 0), r_anel, 2)
            pygame.draw.ellipse(surface, (255, 255, 200), r_anel.inflate(-2, -2), 1)

        elif self.tipo == "melancia":
            # Fatia de melancia de Minecraft (cúbica/triangular)
            pygame.draw.rect(surface, (50, 160, 60), (cx - 6, cy + 2, 12, 4))
            pygame.draw.rect(surface, (235, 45, 65), (cx - 5, cy - 4, 10, 6))
            pygame.draw.rect(surface, (20, 20, 20), (cx - 2, cy - 1, 1, 2))
            pygame.draw.rect(surface, (20, 20, 20), (cx + 2, cy - 1, 1, 2))

        elif self.tipo in ("nectar", "suco", "refri"):
            # Frasco/Lata energética
            pygame.draw.rect(surface, self.cor, (cx - 4, cy - 5, 8, 10))
            pygame.draw.rect(surface, (255, 255, 255), (cx - 2, cy - 4, 2, 8))
            pygame.draw.rect(surface, (40, 40, 50), (cx - 4, cy - 5, 8, 10), 1)
            pygame.draw.rect(surface, (200, 200, 210), (cx - 2, cy - 7, 4, 2))

        elif self.tipo == "racao":
            pygame.draw.rect(surface, (94, 112, 64), (cx - 6, cy - 4, 12, 8))
            pygame.draw.rect(surface, (228, 188, 52), (cx - 3, cy, 6, 2))
            pygame.draw.rect(surface, (40, 45, 30), (cx - 6, cy - 4, 12, 8), 1)

        elif self.tipo == "doce":
            pygame.draw.ellipse(surface, (255, 130, 25), (cx - 4, cy - 3, 8, 6))
            pygame.draw.polygon(surface, (255, 200, 50), [(cx - 7, cy - 3), (cx - 4, cy), (cx - 7, cy + 3)])
            pygame.draw.polygon(surface, (255, 200, 50), [(cx + 7, cy - 3), (cx + 4, cy), (cx + 7, cy + 3)])

        elif self.tipo == "cafe":
            pygame.draw.rect(surface, (215, 215, 228), (cx - 4, cy - 3, 7, 8))
            pygame.draw.rect(surface, (92, 52, 28), (cx - 3, cy - 3, 5, 2))
            pygame.draw.rect(surface, (185, 185, 205), (cx + 3, cy - 1, 2, 4), 1)

        elif self.tipo == "biscoito":
            pygame.draw.circle(surface, (218, 168, 98), (cx, cy), 5)
            pygame.draw.rect(surface, (72, 42, 24), (cx - 2, cy - 2, 2, 2))
            pygame.draw.rect(surface, (72, 42, 24), (cx + 1, cy + 1, 2, 2))

        else:
            # Hambúrguer clássico retrô
            pygame.draw.ellipse(surface, (230, 160, 60), (cx - 6, cy - 5, 12, 5))  # Pão cima
            pygame.draw.rect(surface, (80, 180, 50), (cx - 6, cy - 1, 12, 2))      # Alface
            pygame.draw.rect(surface, (110, 50, 30), (cx - 6, cy + 1, 12, 3))      # Carne
            pygame.draw.rect(surface, (240, 180, 40), (cx - 5, cy + 2, 10, 1))     # Queijo
            pygame.draw.ellipse(surface, (210, 140, 50), (cx - 6, cy + 3, 12, 4))  # Pão baixo

        # Brilho de faísca mística orbital
        ang = tick * 0.15
        fx = cx + math.cos(ang) * 9
        fy = cy + math.sin(ang) * 9
        pygame.draw.circle(surface, (255, 255, 255), (round(fx), round(fy)), 1)


class PropDestrutivel:
    """Objeto interativo do cenário que quebra ao ser atacado pelo jogador."""

    def __init__(
        self,
        x: int,
        y: int,
        fase: int = 1,
        largura: int = 24,
        altura: int = 24,
        drop_garantido: bool = False,
    ) -> None:
        self.x = int(x)
        self.y = int(y)
        self.fase = int(fase)
        self.largura = largura
        self.altura = altura
        self.rect = pygame.Rect(x - largura // 2, y - altura // 2, largura, altura)
        self.destruido = False
        self.drop_garantido = drop_garantido
        self.shake_timer = 0
        self.shake_offset = 0

        # Recupera dados visuais e temáticos
        self.info = DADOS_PROPS_DIMENSAO.get(fase, DADOS_PROPS_DIMENSAO[1])
        self.nome = self.info["nome"]
        self.tipo = self.info["tipo"]

    def acertar(self) -> tuple[list[ParticulaEstilhaco], SnackCura | None]:
        """Aplica dano ao prop, gerando estilhaços e chance de drop de cura."""
        if self.destruido:
            return [], None

        self.destruido = True
        particulas: list[ParticulaEstilhaco] = []
        cores = self.info.get("cor_estilhaco", [(150, 150, 150)])

        # Emite 10 a 14 estilhaços em cone/explosão omnidirecional
        for _ in range(12):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(1.4, 3.8)
            vx = math.cos(ang) * vel
            vy = math.sin(ang) * vel - random.uniform(1.0, 2.5)  # Impulso para cima
            cor = random.choice(cores)
            particulas.append(
                ParticulaEstilhaco(
                    x=self.rect.centerx + random.uniform(-4, 4),
                    y=self.rect.centery + random.uniform(-4, 4),
                    vx=vx,
                    vy=vy,
                    cor=cor,
                    tamanho=random.choice([2, 3, 4]),
                    tempo_vida=random.randint(20, 32),
                )
            )

        # Chance de drop de snack (40% de chance normal, ou 100% se for drop garantido)
        snack = None
        if self.drop_garantido or random.random() < 0.40:
            snack = SnackCura(
                x=self.rect.centerx,
                y=self.rect.centery,
                nome=self.info["snack_nome"],
                cura=self.info["snack_cura"],
                cor=self.info["snack_cor"],
                tipo=self.info["snack_tipo"],
            )

        return particulas, snack

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        """Renderiza o prop com acabamento artesanal 8-bit conforme sua dimensão."""
        if self.destruido:
            return

        r = self.rect
        c_base = self.info["cor_base"]
        c_borda = self.info["cor_borda"]
        c_det = self.info["cor_detalhe"]

        # Sombra no chão (cacheada)
        sombra = _obter_sombra_elipse(r.width + 4, 8, 110)
        surface.blit(sombra, (r.x - 2, r.bottom - 4))

        # Sprite pixel art dedicado do prop (com fallback vetorial por tipo)
        sprite_prop = _obter_sprite_prop(self.tipo, (r.width, r.height))
        if sprite_prop is not None:
            surface.blit(sprite_prop, r.topleft)
            if self.tipo in ("monitor_sonic", "abobora_slasher", "terminal_shield", "canister_jurassic"):
                try:
                    from efeitos import desenhar_halo_luz
                    cor_halo = (255, 165, 45) if self.tipo == "abobora_slasher" else c_det[:3]
                    desenhar_halo_luz(surface, r.centerx, r.centery, 16, cor_halo, alpha_max=45)
                except Exception:
                    pass
            return

        if self.tipo == "caixote_tlou":
            # Caixote de suprimentos militar
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            # Travessas diagonais de reforço
            pygame.draw.line(surface, c_borda, (r.left + 2, r.top + 2), (r.right - 3, r.bottom - 3), 2)
            pygame.draw.line(surface, c_borda, (r.right - 3, r.top + 2), (r.left + 2, r.bottom - 3), 2)
            # Faixa amarela de suprimento militar
            pygame.draw.rect(surface, (230, 190, 45), (r.left + 4, r.centery - 2, r.width - 8, 4))
            pygame.draw.rect(surface, (30, 30, 30), (r.left + 6, r.centery - 1, 2, 2))

        elif self.tipo == "urna_gow":
            # Urna grega de cerâmica dourada
            cx, cy = r.centerx, r.centery
            pygame.draw.polygon(surface, c_base, [
                (cx - 7, r.top + 2), (cx + 7, r.top + 2),
                (cx + 10, cy), (cx + 7, r.bottom - 2),
                (cx - 7, r.bottom - 2), (cx - 10, cy)
            ])
            pygame.draw.polygon(surface, c_borda, [
                (cx - 7, r.top + 2), (cx + 7, r.top + 2),
                (cx + 10, cy), (cx + 7, r.bottom - 2),
                (cx - 7, r.bottom - 2), (cx - 10, cy)
            ], 2)
            # Grega / Runas douradas
            pygame.draw.line(surface, c_det, (cx - 6, cy - 2), (cx + 6, cy - 2), 2)
            pygame.draw.line(surface, (255, 235, 120), (cx - 3, cy), (cx + 3, cy), 1)

        elif self.tipo == "minerio_minecraft":
            # Bloco cúbico com veios reluzentes de diamante
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            # Veios de diamante
            for px, py in [(r.x + 4, r.y + 5), (r.x + 12, r.y + 4), (r.x + 8, r.y + 11),
                           (r.x + 14, r.y + 13), (r.x + 5, r.y + 15)]:
                pygame.draw.rect(surface, c_det, (px, py, 3, 3))
                pygame.draw.rect(surface, (255, 255, 255), (px + 1, py + 1, 1, 1))

        elif self.tipo == "pizza_fnaf":
            # Caixa empilhada de pizza Freddy Fazbear
            pygame.draw.rect(surface, (230, 230, 240), r)
            pygame.draw.rect(surface, c_borda, r, 2)
            # Tampa vermelha xadrez
            pygame.draw.rect(surface, c_base, (r.x + 2, r.y + 2, r.width - 4, 8))
            pygame.draw.line(surface, (255, 255, 255), (r.x + 2, r.y + 6), (r.right - 3, r.y + 6), 1)
            # Logo simplificada de urso
            pygame.draw.circle(surface, (70, 45, 25), (r.centerx, r.centery + 3), 4)

        elif self.tipo == "monitor_sonic":
            # Monitor clássico de item retrô
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            # Tela interna azul brilhante com estática retrô
            r_tela = pygame.Rect(r.x + 3, r.y + 3, r.width - 6, r.height - 8)
            pygame.draw.rect(surface, (15, 30, 55), r_tela)
            # Anel / Ícone pulsante na tela
            pygame.draw.circle(surface, c_det, r_tela.center, 4, 1)
            if (tick // 12) % 2 == 0:
                pygame.draw.circle(surface, (255, 255, 255), r_tela.center, 2)
            try:
                from efeitos import desenhar_halo_luz
                desenhar_halo_luz(surface, r_tela.centerx, r_tela.centery, 16, c_det[:3], alpha_max=45)
            except Exception:
                pass

        elif self.tipo == "abobora_slasher":
            # Abóbora Jack-o'-lantern entalhada e iluminada
            pygame.draw.ellipse(surface, c_base, r)
            pygame.draw.ellipse(surface, c_borda, r, 2)
            # Talo verde no topo
            pygame.draw.rect(surface, (50, 140, 40), (r.centerx - 2, r.top - 2, 4, 3))
            # Olhos e boca iluminados de fogo
            pygame.draw.polygon(surface, c_det, [(r.x + 6, r.y + 7), (r.x + 9, r.y + 7), (r.x + 7, r.y + 10)])
            pygame.draw.polygon(surface, c_det, [(r.right - 9, r.y + 7), (r.right - 6, r.y + 7), (r.right - 8, r.y + 10)])
            pygame.draw.polygon(surface, c_det, [
                (r.x + 7, r.y + 14), (r.x + 9, r.y + 16), (r.x + 11, r.y + 14),
                (r.x + 13, r.y + 16), (r.x + 15, r.y + 14)
            ])
            try:
                from efeitos import desenhar_halo_luz
                desenhar_halo_luz(surface, r.centerx, r.centery, 18, (255, 165, 45), alpha_max=50)
            except Exception:
                pass

        elif self.tipo == "barril_sf":
            # Barril clássico do Street Fighter
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            # Aros metálicos
            pygame.draw.line(surface, c_det, (r.left, r.y + 5), (r.right - 1, r.y + 5), 2)
            pygame.draw.line(surface, c_det, (r.left, r.bottom - 6), (r.right - 1, r.bottom - 6), 2)
            # Tábuas de madeira verticais
            pygame.draw.line(surface, c_borda, (r.left + 7, r.top), (r.left + 7, r.bottom), 1)
            pygame.draw.line(surface, c_borda, (r.right - 8, r.top), (r.right - 8, r.bottom), 1)

        elif self.tipo == "sabao_fightclub":
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            pygame.draw.rect(surface, (248, 136, 186), (r.x + 5, r.y + 8, r.width - 10, 7), border_radius=2)

        elif self.tipo == "bloco_toystory":
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, (244, 234, 202), r.inflate(-6, -6))
            pygame.draw.rect(surface, (52, 118, 212), r.inflate(-6, -6), 1)

        elif self.tipo == "canister_jurassic":
            pygame.draw.rect(surface, c_base, (r.x + 4, r.y, r.width - 8, r.height))
            pygame.draw.rect(surface, (24, 196, 224), (r.x + 6, r.y + 5, r.width - 12, r.height - 12))
            pygame.draw.rect(surface, c_det, (r.x + 5, r.bottom - 7, r.width - 10, 3))
            pygame.draw.rect(surface, c_borda, (r.x + 4, r.y, r.width - 8, r.height), 1)

        else:
            # Prop tecnológico / bloco estilizado padrão
            pygame.draw.rect(surface, c_base, r)
            pygame.draw.rect(surface, c_borda, r, 2)
            pygame.draw.rect(surface, c_det, r.inflate(-8, -8), 1)
            pygame.draw.line(surface, (255, 255, 255), (r.x + 3, r.y + 3), (r.right - 4, r.y + 3), 1)
            if self.tipo == "terminal_shield":
                try:
                    from efeitos import desenhar_halo_luz
                    desenhar_halo_luz(surface, r.centerx, r.centery, 16, c_det[:3], alpha_max=45)
                except Exception:
                    pass


class GimmickInterativo(pygame.sprite.Sprite):
    """Classe base polimórfica para elementos táticos e interativos da arena."""

    def __init__(
        self,
        x: float,
        y: float,
        largura: int = 32,
        altura: int = 32,
        fase: int = 1,
        tempo_recarga: float = 2.0,
        nome: str = "Gimmick Base",
    ) -> None:
        super().__init__()
        self.x = float(x)
        self.y = float(y)
        self.largura = int(largura)
        self.altura = int(altura)
        self.fase = int(fase)
        self.tempo_recarga = float(tempo_recarga)
        self.timer_recarga = 0.0
        self.rect = pygame.Rect(
            round(self.x - self.largura / 2),
            round(self.y - self.altura / 2),
            self.largura,
            self.altura,
        )
        self.nome = nome
        self.ativo = True
        self.destruido = False
        self.vx = 0.0
        self.vy = 0.0
        self.atrito = 0.90

    @property
    def pronto(self) -> bool:
        return self.timer_recarga <= 0.0 and self.ativo and not self.destruido

    def empurrar(self, vetor: tuple[float, float], forca: float = 6.0) -> None:
        mag = math.hypot(vetor[0], vetor[1])
        if mag > 0.001:
            self.vx += (vetor[0] / mag) * forca
            self.vy += (vetor[1] / mag) * forca

    def _pos_entidade(self, ent: Any) -> tuple[float, float]:
        """Retorna (x, y) de forma resiliente tanto para Enemy, Player ou objetos genéricos."""
        if hasattr(ent, "pos_x") and hasattr(ent, "pos_y"):
            return float(ent.pos_x), float(ent.pos_y)
        if hasattr(ent, "rect") and ent.rect is not None:
            return float(ent.rect.centerx), float(ent.rect.centery)
        return float(getattr(ent, "x", 0.0)), float(getattr(ent, "y", 0.0))

    def _mover_entidade(self, ent: Any, delta_x: float, delta_y: float) -> None:
        """Desloca a entidade sincronizando pos_x/pos_y, x/y e rect.center."""
        if hasattr(ent, "pos_x"):
            ent.pos_x += delta_x
        if hasattr(ent, "pos_y"):
            ent.pos_y += delta_y
        if hasattr(ent, "x"):
            ent.x += delta_x
        if hasattr(ent, "y"):
            ent.y += delta_y
        if hasattr(ent, "rect") and ent.rect is not None:
            px, py = self._pos_entidade(ent)
            ent.rect.center = (round(px), round(py))

    def _aplicar_dano_inimigo(
        self,
        ini: Any,
        dano: int,
        knockback_vetor: tuple[float, float] = (0.0, 0.0),
        paredes: list[pygame.Rect] | None = None,
        stun_ticks: int = 0,
        golpe_pesado: bool = False,
    ) -> None:
        """Aplica dano de forma compatível com Enemy e define stun_timer/tempo_hit/stagger_timer."""
        if hasattr(ini, "tomar_dano"):
            try:
                ini.tomar_dano(
                    dano,
                    knockback_vetor=knockback_vetor,
                    paredes=paredes or [],
                    golpe_pesado=golpe_pesado,
                )
            except TypeError:
                try:
                    ini.tomar_dano(dano)
                except Exception:
                    pass

        if stun_ticks > 0:
            if hasattr(ini, "stun_timer"):
                ini.stun_timer = max(getattr(ini, "stun_timer", 0), stun_ticks)
            if hasattr(ini, "tempo_hit"):
                ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), min(stun_ticks, 10))
            if hasattr(ini, "stagger_timer"):
                ini.stagger_timer = max(getattr(ini, "stagger_timer", 0), stun_ticks)

    def ao_atingir(
        self,
        dano: int = 10,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        self.timer_recarga = self.tempo_recarga
        self.empurrar(vetor, forca=4.0)
        return True

    def ao_colidir_jogador(
        self,
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        pass

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        if self.timer_recarga > 0:
            self.timer_recarga = max(0.0, self.timer_recarga - dt)

        if abs(self.vx) > 0.05 or abs(self.vy) > 0.05:
            self.x += self.vx
            self.y += self.vy
            self.vx *= self.atrito
            self.vy *= self.atrito
            self.rect.center = (round(self.x), round(self.y))
            if paredes:
                for p in paredes:
                    if self.rect.colliderect(p):
                        self.vx = -self.vx * 0.5
                        self.vy = -self.vy * 0.5
                        break

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if self.destruido or not surface:
            return
        cor = (240, 200, 60) if self.pronto else (100, 100, 110)
        pygame.draw.rect(surface, cor, self.rect, 2)


class GimmickEsporosTLOU(GimmickInterativo):
    """Fase 1: Bolsa fúngica de esporos com nuvem corrosiva de área."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=32, altura=32, fase=1, tempo_recarga=3.0, nome="Bolsa de Esporos TLOU")
        self.raio_nuvem = 65.0
        self.nuvem_ativa = False
        self.timer_nuvem = 0.0
        self.dano_por_segundo = 45.0
        self._surf_nuvem: pygame.Surface | None = None
        try:
            diam = round(self.raio_nuvem * 2)
            self._surf_nuvem = pygame.Surface((diam, diam), pygame.SRCALPHA)
            pygame.draw.circle(
                self._surf_nuvem,
                (100, 220, 80, 55),
                (round(self.raio_nuvem), round(self.raio_nuvem)),
                round(self.raio_nuvem),
            )
        except Exception:
            self._surf_nuvem = None

    def ao_atingir(
        self,
        dano: int = 10,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.nuvem_ativa = True
        self.timer_nuvem = 2.0
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(100, 200, 80), raio_max=self.raio_nuvem)
        if audio and hasattr(audio, "tocar"):
            audio.tocar("fenda")
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.nuvem_ativa:
            self.timer_nuvem -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dist = math.hypot(ex - self.x, ey - self.y)
                    if dist <= self.raio_nuvem:
                        dano = int(self.dano_por_segundo * dt) or 3
                        self._aplicar_dano_inimigo(ini, dano, stun_ticks=25)
            if self.timer_nuvem <= 0.0:
                self.nuvem_ativa = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_base = (70, 110, 45) if self.pronto else (60, 60, 60)
        cor_esporo = (140, 230, 90) if self.pronto else (80, 90, 80)
        pygame.draw.ellipse(surface, cor_base, self.rect)
        pygame.draw.ellipse(surface, cor_esporo, self.rect, 2)
        r_nod = 4 + int(math.sin(tick * 0.15) * 2) if self.pronto else 3
        pygame.draw.circle(surface, cor_esporo, self.rect.center, max(2, r_nod))
        if self.nuvem_ativa:
            if self._surf_nuvem:
                surface.blit(self._surf_nuvem, (round(self.x - self.raio_nuvem), round(self.y - self.raio_nuvem)))
            else:
                s = pygame.Surface((round(self.raio_nuvem * 2), round(self.raio_nuvem * 2)), pygame.SRCALPHA)
                pygame.draw.circle(s, (100, 220, 80, 55), (round(self.raio_nuvem), round(self.raio_nuvem)), round(self.raio_nuvem))
                surface.blit(s, (round(self.x - self.raio_nuvem), round(self.y - self.raio_nuvem)))


class GimmickRunaMidgard(GimmickInterativo):
    """Fase 2: Totem rúnico com pulso criogênico de desaceleração e congelamento."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=32, altura=32, fase=2, tempo_recarga=3.5, nome="Totem Rúnico Midgard")
        self.raio_pulso = 72.0
        self.pulso_ativo = False
        self.timer_pulso = 0.0

    def ao_atingir(
        self,
        dano: int = 15,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.pulso_ativo = True
        self.timer_pulso = 1.5
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(140, 220, 255), raio_max=self.raio_pulso)
        if audio and hasattr(audio, "tocar"):
            audio.tocar("critico")
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.pulso_ativo:
            self.timer_pulso -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dist = math.hypot(ex - self.x, ey - self.y)
                    if dist <= self.raio_pulso:
                        ini.congelado = True
                        self._aplicar_dano_inimigo(ini, 8, stun_ticks=60)
            if self.timer_pulso <= 0.0:
                self.pulso_ativo = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_rocha = (80, 95, 110)
        cor_runa = (140, 220, 255) if self.pronto else (80, 110, 130)
        pygame.draw.rect(surface, cor_rocha, self.rect)
        pygame.draw.rect(surface, cor_runa, self.rect, 2)
        cx, cy = self.rect.centerx, self.rect.centery
        pygame.draw.line(surface, cor_runa, (cx, cy - 8), (cx, cy + 8), 2)
        pygame.draw.line(surface, cor_runa, (cx - 6, cy - 2), (cx + 6, cy + 2), 2)
        pygame.draw.line(surface, cor_runa, (cx - 6, cy + 2), (cx + 6, cy - 2), 2)


class GimmickBlocoTNT(GimmickInterativo):
    """Fase 3: Bloco de TNT empurrável com pavio curto e detonação de 76px."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=30, altura=30, fase=3, tempo_recarga=4.0, nome="Bloco de TNT")
        self.raio_explosao = 76.0
        self.pavio_aceso = False
        self.timer_pavio = 0.6
        self.detonado = False

    def ao_atingir(
        self,
        dano: int = 1,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto and not self.pavio_aceso:
            return False
        self.empurrar(vetor, forca=7.0)
        if not self.pavio_aceso:
            self.pavio_aceso = True
            self.timer_pavio = 0.6
            if audio and hasattr(audio, "tocar"):
                audio.tocar("quebrar_bloco")
        return True

    def ao_colidir_jogador(
        self,
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        if jogador:
            px, py = self._pos_entidade(jogador)
            dx = self.x - px
            dy = self.y - py
            self.empurrar((dx, dy), forca=8.0)
            if not self.pavio_aceso:
                self.pavio_aceso = True
                self.timer_pavio = 0.6

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.pavio_aceso and not self.detonado:
            self.timer_pavio -= dt
            if self.timer_pavio <= 0.0:
                self.detonado = True
                self.timer_recarga = self.tempo_recarga
                if inimigos:
                    for ini in inimigos:
                        ex, ey = self._pos_entidade(ini)
                        dx = ex - self.x
                        dy = ey - self.y
                        dist = math.hypot(dx, dy)
                        if dist <= self.raio_explosao:
                            kx = (dx / dist) if dist > 0.001 else 1.0
                            ky = (dy / dist) if dist > 0.001 else 0.0
                            self._aplicar_dano_inimigo(
                                ini,
                                65,
                                knockback_vetor=(kx * 12.0, ky * 12.0),
                                paredes=paredes,
                                stun_ticks=40,
                                golpe_pesado=True,
                            )
                if efeitos and hasattr(efeitos, "criar_onda_choque"):
                    efeitos.criar_onda_choque(self.x, self.y, cor=(255, 120, 30), raio_max=self.raio_explosao)
                if audio and hasattr(audio, "tocar"):
                    audio.tocar("explosao")
        elif self.detonado:
            if self.timer_recarga <= 0.0:
                self.detonado = False
                self.pavio_aceso = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface or (self.detonado and self.timer_recarga > 0.5):
            return
        cor_fundo = (210, 45, 30) if not self.pavio_aceso or (tick // 4) % 2 == 0 else (255, 255, 255)
        pygame.draw.rect(surface, cor_fundo, self.rect)
        pygame.draw.rect(surface, (40, 20, 20), self.rect, 2)
        faixa = pygame.Rect(self.rect.x, self.rect.y + 10, self.rect.width, 10)
        pygame.draw.rect(surface, (230, 230, 230), faixa)
        if self.pavio_aceso:
            pygame.draw.line(surface, (255, 230, 80), (self.rect.centerx, self.rect.top), (self.rect.centerx + 4, self.rect.top - 6), 2)
            pygame.draw.circle(surface, (255, 100, 20), (self.rect.centerx + 4, self.rect.top - 6), 3)


class GimmickFliperamaFNAF(GimmickInterativo):
    """Fase 4: Gabinete Fazbear em curto com atração magnética e arco elétrico em cadeia."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=32, altura=36, fase=4, tempo_recarga=3.5, nome="Fliperama Fazbear")
        self.arco_ativo = False
        self.timer_arco = 0.0
        self.raio_magnetico = 90.0

    def ao_atingir(
        self,
        dano: int = 5,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.arco_ativo = True
        self.timer_arco = 1.2
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(255, 230, 90), raio_max=self.raio_magnetico)
        if audio and hasattr(audio, "tocar"):
            audio.tocar("critico")
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.arco_ativo:
            self.timer_arco -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dx = self.x - ex
                    dy = self.y - ey
                    dist = math.hypot(dx, dy)
                    if 0.1 < dist <= self.raio_magnetico:
                        puxao = 4.0
                        self._mover_entidade(ini, (dx / dist) * puxao, (dy / dist) * puxao)
                        dano = int(35 * dt) or 2
                        self._aplicar_dano_inimigo(ini, dano, stun_ticks=20)
            if self.timer_arco <= 0.0:
                self.arco_ativo = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_cab = (45, 30, 60)
        cor_tela = (255, 230, 90) if self.arco_ativo or (tick // 8) % 2 == 0 else (90, 60, 110)
        pygame.draw.rect(surface, cor_cab, self.rect)
        pygame.draw.rect(surface, (180, 140, 220), self.rect, 2)
        r_tela = pygame.Rect(self.rect.x + 4, self.rect.y + 4, self.rect.width - 8, 14)
        pygame.draw.rect(surface, cor_tela, r_tela)
        if self.arco_ativo:
            for _ in range(3):
                ox = random.randint(-20, 20)
                oy = random.randint(-20, 20)
                pygame.draw.line(surface, (255, 255, 180), self.rect.center, (self.rect.centerx + ox, self.rect.centery + oy), 1)


class GimmickMolaRetro(GimmickInterativo):
    """Fase 5: Mola de impulso direcional supersônica com invulnerabilidade temporária."""

    def __init__(self, x: float, y: float, direcao: tuple[float, float] = (1.0, 0.0)) -> None:
        super().__init__(x, y, largura=30, altura=24, fase=5, tempo_recarga=1.0, nome="Mola Vermelha")
        self.direcao = direcao
        self.compressao = 0.0

    def ao_colidir_jogador(
        self,
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        if not self.pronto:
            return
        if jogador:
            mag = math.hypot(self.direcao[0], self.direcao[1]) or 1.0
            dir_norm = (self.direcao[0] / mag, self.direcao[1] / mag)
            forca_mola = 16.0
            if hasattr(jogador, "kb_vx"):
                jogador.kb_vx = dir_norm[0] * forca_mola
            if hasattr(jogador, "kb_vy"):
                jogador.kb_vy = dir_norm[1] * forca_mola
            if hasattr(jogador, "vx"):
                jogador.vx = dir_norm[0] * 12.0
            if hasattr(jogador, "vy"):
                jogador.vy = dir_norm[1] * 12.0
            if hasattr(jogador, "invulneravel_timer"):
                jogador.invulneravel_timer = max(getattr(jogador, "invulneravel_timer", 0), 30)
            self.compressao = 0.3
            self.timer_recarga = self.tempo_recarga
            if audio and hasattr(audio, "tocar"):
                audio.tocar("mola")
            if efeitos and hasattr(efeitos, "criar_onda_choque"):
                efeitos.criar_onda_choque(self.x, self.y, cor=(255, 60, 60), raio_max=35.0)

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.compressao > 0:
            self.compressao = max(0.0, self.compressao - dt)
        if jogador and hasattr(jogador, "rect") and self.rect.colliderect(jogador.rect):
            self.ao_colidir_jogador(jogador, efeitos, audio)

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_base = (60, 60, 70)
        cor_mola = (230, 40, 40) if self.pronto else (130, 50, 50)
        h_atual = self.rect.height if self.compressao <= 0 else self.rect.height // 2
        r_desenho = pygame.Rect(self.rect.x, self.rect.bottom - h_atual, self.rect.width, h_atual)
        pygame.draw.rect(surface, cor_base, (self.rect.x, self.rect.bottom - 4, self.rect.width, 4))
        pygame.draw.ellipse(surface, cor_mola, r_desenho)
        pygame.draw.ellipse(surface, (255, 200, 200), r_desenho, 2)


class GimmickReatorStark(GimmickInterativo):
    """Fase 6: Núcleo Arc com pulso repulsor omnidirecional."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=34, altura=34, fase=6, tempo_recarga=3.0, nome="Reator Arc Stark")
        self.pulso_ativo = False
        self.timer_pulso = 0.0
        self.raio_repulsor = 85.0

    def ao_atingir(
        self,
        dano: int = 10,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.pulso_ativo = True
        self.timer_pulso = 0.8
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(100, 240, 255), raio_max=self.raio_repulsor)
        if audio and hasattr(audio, "tocar"):
            audio.tocar("fenda")
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.pulso_ativo:
            self.timer_pulso -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dx = ex - self.x
                    dy = ey - self.y
                    dist = math.hypot(dx, dy)
                    if 0.1 < dist <= self.raio_repulsor:
                        empurrao = 8.0
                        self._mover_entidade(ini, (dx / dist) * empurrao, (dy / dist) * empurrao)
                        self._aplicar_dano_inimigo(
                            ini,
                            18,
                            knockback_vetor=(dx / dist * 6.0, dy / dist * 6.0),
                            paredes=paredes,
                            stun_ticks=30,
                        )
            if self.timer_pulso <= 0.0:
                self.pulso_ativo = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_anel = (80, 180, 230) if self.pronto else (70, 90, 100)
        cor_centro = (220, 250, 255) if self.pronto else (120, 140, 150)
        pygame.draw.circle(surface, (30, 45, 60), self.rect.center, self.largura // 2)
        pygame.draw.circle(surface, cor_anel, self.rect.center, self.largura // 2, 2)
        pygame.draw.circle(surface, cor_centro, self.rect.center, 5)


class GimmickArmadilhaSlasher(GimmickInterativo):
    """Fase 7: Armadilha mecânica de urso de solo que prende e imobiliza."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=26, altura=26, fase=7, tempo_recarga=4.0, nome="Armadilha de Urso")
        self.armada = True
        self.dano_fechamento = 35

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.armada and inimigos:
            for ini in inimigos:
                ex, ey = self._pos_entidade(ini)
                dist = math.hypot(ex - self.x, ey - self.y)
                if dist <= 20.0:
                    self.armada = False
                    self.timer_recarga = self.tempo_recarga
                    ini.preso_timer = 65
                    self._aplicar_dano_inimigo(ini, self.dano_fechamento, stun_ticks=65)
                    if audio and hasattr(audio, "tocar"):
                        audio.tocar("critico")
                    if efeitos and hasattr(efeitos, "criar_onda_choque"):
                        efeitos.criar_onda_choque(self.x, self.y, cor=(180, 40, 30), raio_max=28.0)
                    break
        elif not self.armada and self.timer_recarga <= 0.0:
            self.armada = True

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_dente = (190, 60, 50) if self.armada else (90, 80, 80)
        pygame.draw.circle(surface, (45, 45, 45), self.rect.center, 10, 2)
        cx, cy = self.rect.centerx, self.rect.centery
        if self.armada:
            pygame.draw.line(surface, cor_dente, (cx - 8, cy - 6), (cx + 8, cy - 6), 2)
            pygame.draw.line(surface, cor_dente, (cx - 8, cy + 6), (cx + 8, cy + 6), 2)
        else:
            pygame.draw.line(surface, cor_dente, (cx - 4, cy), (cx + 4, cy), 3)


class GimmickTamborQuimico(GimmickInterativo):
    """Fase 8: Tambor de lixívia cáustica com poça corrosiva de armadura."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=28, altura=36, fase=8, tempo_recarga=3.5, nome="Tambor de Lixívia")
        self.poca_ativa = False
        self.timer_poca = 0.0
        self.raio_poca = 60.0
        self._surf_poca: pygame.Surface | None = None
        try:
            diam = round(self.raio_poca * 2)
            self._surf_poca = pygame.Surface((diam, diam), pygame.SRCALPHA)
            pygame.draw.circle(
                self._surf_poca,
                (255, 100, 180, 70),
                (round(self.raio_poca), round(self.raio_poca)),
                round(self.raio_poca),
            )
        except Exception:
            self._surf_poca = None

    def ao_atingir(
        self,
        dano: int = 20,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.poca_ativa = True
        self.timer_poca = 2.0
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(255, 120, 180), raio_max=self.raio_poca)
        if audio and hasattr(audio, "tocar"):
            audio.tocar("fenda")
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.poca_ativa:
            self.timer_poca -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dist = math.hypot(ex - self.x, ey - self.y)
                    if dist <= self.raio_poca:
                        ini.armadura_reduzida = True
                        if hasattr(ini, "timer_enfraquecido"):
                            ini.timer_enfraquecido = max(getattr(ini, "timer_enfraquecido", 0), 90)
                        dano = int(30 * dt) or 3
                        self._aplicar_dano_inimigo(ini, dano)
            if self.timer_poca <= 0.0:
                self.poca_ativa = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_tambor = (180, 50, 120) if self.pronto else (90, 60, 70)
        pygame.draw.rect(surface, cor_tambor, self.rect)
        pygame.draw.rect(surface, (255, 160, 200), self.rect, 2)
        if self.poca_ativa:
            if self._surf_poca:
                surface.blit(self._surf_poca, (round(self.x - self.raio_poca), round(self.y - self.raio_poca)))
            else:
                s = pygame.Surface((round(self.raio_poca * 2), round(self.raio_poca * 2)), pygame.SRCALPHA)
                pygame.draw.circle(s, (255, 100, 180, 70), (round(self.raio_poca), round(self.raio_poca)), round(self.raio_poca))
                surface.blit(s, (round(self.x - self.raio_poca), round(self.y - self.raio_poca)))


class GimmickBlocoLego(GimmickInterativo):
    """Fase 9: Barricada de blocos Lego que estilhaça em armadilhas de solo."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=36, altura=24, fase=9, tempo_recarga=4.0, nome="Blocos Lego")
        self.estilhacos: list[tuple[float, float]] = []

    def ao_atingir(
        self,
        dano: int = 30,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        self.destruido = True
        self.timer_recarga = self.tempo_recarga
        self.estilhacos = [(self.x + random.randint(-25, 25), self.y + random.randint(-20, 20)) for _ in range(8)]
        if audio and hasattr(audio, "tocar"):
            audio.tocar("quebrar_bloco")
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(240, 60, 60), raio_max=45.0)
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.destruido:
            if inimigos:
                for px, py in self.estilhacos:
                    for ini in inimigos:
                        ex, ey = self._pos_entidade(ini)
                        dist = math.hypot(ex - px, ey - py)
                        if dist <= 20.0:
                            self._aplicar_dano_inimigo(ini, 12, stun_ticks=20)
            if self.timer_recarga <= 0.0:
                self.destruido = False
                self.estilhacos.clear()

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        if not self.destruido:
            pygame.draw.rect(surface, (230, 40, 40), self.rect)
            pygame.draw.rect(surface, (255, 200, 50), self.rect, 2)
            for i in range(3):
                px = self.rect.x + 6 + i * 11
                pygame.draw.rect(surface, (255, 80, 80), (px, self.rect.y - 3, 6, 3))
        else:
            for px, py in self.estilhacos:
                pygame.draw.rect(surface, (240, 50, 50), (round(px - 2), round(py - 2), 4, 4))


class GimmickBobinaInGen(GimmickInterativo):
    """Fase 10: Cerca e bobina elétrica com eletrocussão sequencial em cadeia."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=32, altura=40, fase=10, tempo_recarga=3.0, nome="Bobina InGen")
        self.eletrizada = False
        self.timer_choque = 0.0
        self.raio_arco = 80.0

    def ao_atingir(
        self,
        dano: int = 10,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.eletrizada = True
        self.timer_choque = 1.2
        if audio and hasattr(audio, "tocar"):
            audio.tocar("critico")
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(255, 240, 100), raio_max=self.raio_arco)
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.eletrizada:
            self.timer_choque -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dist = math.hypot(ex - self.x, ey - self.y)
                    if dist <= self.raio_arco:
                        dano = int(40 * dt) or 4
                        self._aplicar_dano_inimigo(ini, dano, stun_ticks=30)
            if self.timer_choque <= 0.0:
                self.eletrizada = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_bobina = (90, 100, 115)
        cor_energia = (255, 240, 90) if self.eletrizada or (tick // 6) % 2 == 0 else (120, 140, 160)
        pygame.draw.rect(surface, cor_bobina, self.rect)
        pygame.draw.rect(surface, cor_energia, self.rect, 2)
        cy = self.rect.y + 6
        while cy < self.rect.bottom - 6:
            pygame.draw.line(surface, cor_energia, (self.rect.left + 4, cy), (self.rect.right - 4, cy), 2)
            cy += 8


class GimmickGongoDojo(GimmickInterativo):
    """Fase 11: Gongo sagrado com onda sonora dourada que afasta e abate clones."""

    def __init__(self, x: float, y: float) -> None:
        super().__init__(x, y, largura=42, altura=42, fase=11, tempo_recarga=4.0, nome="Gongo do Dojo SF")
        self.onda_ativa = False
        self.timer_onda = 0.0
        self.raio_onda = 100.0

    def ao_atingir(
        self,
        dano: int = 15,
        vetor: tuple[float, float] = (0.0, 0.0),
        jogador: Any = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> bool:
        if not self.pronto:
            return False
        super().ao_atingir(dano, vetor, jogador, efeitos, audio)
        self.onda_ativa = True
        self.timer_onda = 1.0
        if audio and hasattr(audio, "tocar"):
            audio.tocar("critico")
        if efeitos and hasattr(efeitos, "criar_onda_choque"):
            efeitos.criar_onda_choque(self.x, self.y, cor=(255, 215, 0), raio_max=self.raio_onda)
        return True

    def atualizar(
        self,
        dt: float,
        jogador: Any = None,
        inimigos: list[Any] = None,
        paredes: list[pygame.Rect] = None,
        efeitos: Any = None,
        audio: Any = None,
    ) -> None:
        super().atualizar(dt, jogador, inimigos, paredes, efeitos, audio)
        if self.onda_ativa:
            self.timer_onda -= dt
            if inimigos:
                for ini in inimigos:
                    ex, ey = self._pos_entidade(ini)
                    dx = ex - self.x
                    dy = ey - self.y
                    dist = math.hypot(dx, dy)
                    if 0.1 < dist <= self.raio_onda:
                        empurrao = 10.0
                        self._mover_entidade(ini, (dx / dist) * empurrao, (dy / dist) * empurrao)
                        self._aplicar_dano_inimigo(
                            ini,
                            25,
                            knockback_vetor=(dx / dist * 10.0, dy / dist * 10.0),
                            paredes=paredes,
                            stun_ticks=45,
                            golpe_pesado=True,
                        )
            if self.timer_onda <= 0.0:
                self.onda_ativa = False

    def desenhar(self, surface: pygame.Surface, tick: int = 0) -> None:
        if not surface:
            return
        cor_ouro = (255, 215, 0) if self.pronto else (150, 130, 40)
        pygame.draw.rect(surface, (140, 30, 30), self.rect, 3)
        pygame.draw.circle(surface, cor_ouro, self.rect.center, self.largura // 2 - 4)
        pygame.draw.circle(surface, (80, 30, 10), self.rect.center, 5)


def criar_gimmicks_fase(fase: int, limites_arena: pygame.Rect) -> list[GimmickInterativo]:
    """Fábrica polimórfica que instancia os gimmicks correspondentes de cada fase."""
    cx = float(limites_arena.centerx)
    cy = float(limites_arena.centery)

    mapa_classes = {
        1: [GimmickEsporosTLOU(cx - 90, cy),
            GimmickEsporosTLOU(cx + 90, cy)],
        2: [GimmickRunaMidgard(cx, cy - 60)],
        3: [GimmickBlocoTNT(cx - 70, cy),
            GimmickBlocoTNT(cx + 70, cy)],
        4: [GimmickFliperamaFNAF(cx, cy)],
        5: [GimmickMolaRetro(cx - 100, cy + 40, direcao=(1, -1)),
            GimmickMolaRetro(cx + 100, cy - 40, direcao=(-1, 1))],
        6: [GimmickReatorStark(cx, cy)],
        7: [GimmickArmadilhaSlasher(cx - 60, cy + 40),
            GimmickArmadilhaSlasher(cx + 60, cy - 40)],
        8: [GimmickTamborQuimico(cx, cy - 50)],
        9: [GimmickBlocoLego(cx - 80, cy),
            GimmickBlocoLego(cx + 80, cy)],
        10: [GimmickBobinaInGen(cx, cy)],
        11: [GimmickGongoDojo(cx, cy - 70)],
    }
    return mapa_classes.get(fase, [GimmickInterativo(cx, cy, 32, 32, fase=fase)])
