"""
Módulo de Efeitos Visuais & Game Feel para McLovin: Multiverso 8-Bit.
Gerencia partículas 8-bit, números de dano flutuantes e screenshake suave
na resolução lógica interna de 320x180.
"""

from __future__ import annotations
import math
import random
from typing import Any
import pygame

MAX_PEGADAS = 48

# Caches de renderização a 60 FPS
_CACHE_DETRITOS_SURF: dict[tuple[str, tuple[int, int, int], int], pygame.Surface] = {}
_SOMBRA_DROP_CACHE: pygame.Surface | None = None
_CACHE_HALO_LUZ: dict[tuple[int, tuple[int, int, int], int], pygame.Surface] = {}
_CACHE_SOMBRA_PROJ: dict[tuple[int, int], pygame.Surface] = {}


def _obter_sombra_drop_cache() -> pygame.Surface:
    global _SOMBRA_DROP_CACHE
    if _SOMBRA_DROP_CACHE is None:
        _SOMBRA_DROP_CACHE = pygame.Surface((12, 4), pygame.SRCALPHA)
        pygame.draw.ellipse(_SOMBRA_DROP_CACHE, (0, 0, 0, 90), (0, 0, 12, 4))
    return _SOMBRA_DROP_CACHE


def obter_sombra_projetil(largura: int = 8, altura: int = 4) -> pygame.Surface:
    """Retorna superfície elíptica cacheada para sombra de projétil no piso (zero-alloc)."""
    chave = (max(4, int(largura)), max(2, int(altura)))
    surf = _CACHE_SOMBRA_PROJ.get(chave)
    if surf is None:
        if len(_CACHE_SOMBRA_PROJ) >= 32:
            _CACHE_SOMBRA_PROJ.clear()
        surf = pygame.Surface(chave, pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 0, 0, 85), (0, 0, chave[0], chave[1]))
        _CACHE_SOMBRA_PROJ[chave] = surf
    return surf


def obter_halo_luz(raio: int, cor: tuple[int, int, int], alpha_max: int = 55) -> pygame.Surface:
    """Gera e cacheia um halo radial em camadas para composição aditiva BLEND_RGBA_ADD."""
    r_clamp = max(4, min(64, int(raio)))
    a_clamp = max(8, min(255, int(alpha_max)))
    c_rgb = tuple(max(0, min(255, int(round(c)))) for c in cor[:3])
    chave = (r_clamp, c_rgb, a_clamp)
    surf = _CACHE_HALO_LUZ.get(chave)
    if surf is None:
        if len(_CACHE_HALO_LUZ) >= 128:
            _CACHE_HALO_LUZ.clear()
        diam = r_clamp * 2
        surf = pygame.Surface((diam, diam), pygame.SRCALPHA)
        pygame.draw.circle(surf, (*c_rgb, max(4, a_clamp // 3)), (r_clamp, r_clamp), r_clamp)
        r_med = max(2, int(r_clamp * 0.65))
        pygame.draw.circle(surf, (*c_rgb, max(8, (a_clamp * 2) // 3)), (r_clamp, r_clamp), r_med)
        r_int = max(2, int(r_clamp * 0.35))
        pygame.draw.circle(surf, (*c_rgb, a_clamp), (r_clamp, r_clamp), r_int)
        _CACHE_HALO_LUZ[chave] = surf
    return surf


def desenhar_halo_luz(
    surface: pygame.Surface | None,
    x: int,
    y: int,
    raio: int,
    cor: tuple[int, int, int],
    alpha_max: int = 55,
) -> None:
    """Blita halo luminoso cacheado usando BLEND_RGBA_ADD sem alocar Surface por frame."""
    if surface is None or raio <= 0:
        return
    halo = obter_halo_luz(raio, cor, alpha_max=alpha_max)
    surface.blit(
        halo,
        (int(x) - halo.get_width() // 2, int(y) - halo.get_height() // 2),
        special_flags=pygame.BLEND_RGBA_ADD,
    )


class Particula:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        cor: tuple[int, int, int] | tuple[int, int, int, int],
        tamanho: int = 2,
        tempo_vida: int = 15,
        gravidade: float = 0.05,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        # Garante que a cor seja estritamente inteiros no intervalo válido [0, 255]
        if isinstance(cor, (tuple, list)):
            self.cor = tuple(max(0, min(255, int(round(c)))) for c in cor[:4])
        else:
            self.cor = cor
        self.tamanho = tamanho
        self.tempo_vida = tempo_vida
        self.vida_max = tempo_vida
        self.gravidade = gravidade
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravidade
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        if self.tamanho >= 3:
            if self.tempo_vida > (self.vida_max * 2) // 3:
                tam = self.tamanho
            elif self.tempo_vida > self.vida_max // 3:
                tam = max(1, self.tamanho - 1)
            else:
                tam = max(1, self.tamanho - 2)
        else:
            tam = self.tamanho if self.tempo_vida > self.vida_max // 2 else max(1, self.tamanho - 1)
        rect = pygame.Rect(round(self.x) - tam // 2, round(self.y) - tam // 2, tam, tam)
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        pygame.draw.rect(surface, cor_valida, rect)


class DetritoFisico:
    """
    Partícula física temática ('Juice') de inimigos derrotados.
    Possui impulso inicial, gravidade suave, repique amortecido no solo virtual,
    rotação e fade out gradual por transparência alfa em ~2 segundos.
    """
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        tipo_detrito: str,
        cor: tuple[int, int, int],
        tempo_vida: int = 110,
        gravidade: float = 0.16,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.chao_y = float(y + random.uniform(8.0, 18.0))
        self.vx = float(vx)
        self.vy = float(vy)
        self.tipo = tipo_detrito
        self.cor = cor
        self.tempo_vida = tempo_vida
        self.vida_max = tempo_vida
        self.gravidade = gravidade
        self.repiques = 0
        self.max_repiques = 2
        self.angulo = random.uniform(0.0, 360.0)
        self.v_rotacao = random.uniform(-10.0, 10.0)
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravidade
        self.angulo += self.v_rotacao

        # Colisão com o solo virtual
        if self.y >= self.chao_y and self.vy > 0:
            if self.repiques < self.max_repiques:
                self.y = self.chao_y
                self.vy = -self.vy * 0.42
                self.vx *= 0.65
                self.v_rotacao *= 0.5
                self.repiques += 1
            else:
                self.y = self.chao_y
                self.vy = 0.0
                self.vx *= 0.82
                self.v_rotacao = 0.0

        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return

        if self.tempo_vida >= 30:
            alpha = 255
        else:
            raw_alpha = max(0, min(255, int(255 * (self.tempo_vida / 30.0))))
            alpha = (raw_alpha // 32) * 32

        px = round(self.x)
        py = round(self.y)

        t = self.tipo.lower()
        c = (int(self.cor[0]), int(self.cor[1]), int(self.cor[2]))
        chave = (t, c, alpha)

        global _CACHE_DETRITOS_SURF
        surf = _CACHE_DETRITOS_SURF.get(chave)
        if surf is None:
            if len(_CACHE_DETRITOS_SURF) >= 256:
                _CACHE_DETRITOS_SURF.clear()
            surf = pygame.Surface((8, 8), pygame.SRCALPHA)
            if t == "lego":
                # Bloco de lego 5x4 com 2 pinos superiores
                cor_alfa = (*c[:3], alpha)
                cor_pino = (min(255, c[0] + 40), min(255, c[1] + 40), min(255, c[2] + 40), alpha)
                pygame.draw.rect(surf, cor_alfa, (1, 3, 6, 4))
                pygame.draw.rect(surf, cor_pino, (2, 1, 2, 2))
                pygame.draw.rect(surf, cor_pino, (4, 1, 2, 2))
            elif t == "engrenagem":
                # Cruz de metal 5x5 com centro amarelo
                cor_alfa = (*c[:3], alpha)
                pygame.draw.rect(surf, cor_alfa, (3, 1, 2, 6))
                pygame.draw.rect(surf, cor_alfa, (1, 3, 6, 2))
                pygame.draw.rect(surf, (255, 230, 80, alpha), (3, 3, 2, 2))
            elif t == "esporo":
                # Cluster globular de fungo 5x5
                pygame.draw.circle(surf, (*c[:3], alpha), (4, 4), 3)
                pygame.draw.circle(surf, (40, 60, 20, alpha), (3, 3), 1)
            elif t == "gelo":
                # Losango / cristal rúnico de gelo 5x5
                cor_alfa = (*c[:3], alpha)
                pts = [(4, 1), (7, 4), (4, 7), (1, 4)]
                pygame.draw.polygon(surf, cor_alfa, pts)
                pygame.draw.circle(surf, (255, 255, 255, alpha), (4, 4), 1)
            elif t == "cubo":
                # Cubo estilo Minecraft 4x4 com borda escura
                pygame.draw.rect(surf, (*c[:3], alpha), (2, 2, 4, 4))
                pygame.draw.rect(surf, (30, 30, 30, min(180, alpha)), (2, 2, 4, 4), 1)
            elif t == "anel":
                # Micro-anel dourado
                pygame.draw.circle(surf, (255, 215, 0, alpha), (4, 4), 3, 1)
            elif t == "plasma":
                # Centelha cósmica brilhante 4x4
                pygame.draw.rect(surf, (*c[:3], alpha), (2, 2, 4, 4))
                pygame.draw.rect(surf, (255, 255, 255, alpha), (3, 3, 2, 2))
            elif t == "madeira":
                # Lasca de madeira retangular 6x2
                pygame.draw.rect(surf, (*c[:3], alpha), (1, 3, 6, 2))
            elif t in ("osso", "ambar"):
                # Dente / garra ou pedra de âmbar
                cor_alfa = (*c[:3], alpha)
                pts = [(2, 2), (6, 3), (4, 6)]
                pygame.draw.polygon(surf, cor_alfa, pts)
            elif t == "papelao":
                # Pedaço de caixa de papelão com faixa bege
                pygame.draw.rect(surf, (170, 130, 80, alpha), (1, 2, 6, 4))
                pygame.draw.line(surf, (210, 190, 150, alpha), (2, 4), (5, 4))
            else:
                # Padrão: fragmento angular
                pygame.draw.rect(surf, (*c[:3], alpha), (2, 2, 4, 4))
            _CACHE_DETRITOS_SURF[chave] = surf

        surface.blit(surf, (px - 4, py - 4))


class NumeroDano:
    def __init__(
        self,
        x: float,
        y: float,
        valor: int,
        cor: tuple[int, int, int] = (255, 230, 80),
        tempo_vida: int = 28,
        texto: str | None = None,
        critico: bool = False,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.valor = valor
        self.texto_custom = texto
        self.critico = critico
        if isinstance(cor, (tuple, list)):
            self.cor = tuple(max(0, min(255, int(round(c)))) for c in cor[:4])
        else:
            self.cor = cor
        self.tempo_vida = tempo_vida
        self.vida_max = tempo_vida
        # Arco parabólico dinâmico 8-bit com dispersão horizontal e gravidade
        self.vx = random.uniform(-0.55, 0.55)
        if critico:
            self.cor = (255, 225, 40)
            self.tempo_vida = tempo_vida + 8
            self.vida_max = self.tempo_vida
            self.vx = random.uniform(-0.85, 0.85)
            self.vy = random.uniform(-1.85, -1.35)
            self.gravidade = 0.055
        else:
            self.vy = random.uniform(-1.25, -0.75)
        self.gravidade = 0.045
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.x += self.vx
        self.y += self.vy
        self.vy += self.gravidade
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        if not self.ativa:
            return
        texto = self.texto_custom if self.texto_custom is not None else f"{self.valor}"
        if getattr(self, "critico", False) and not self.texto_custom:
            texto = f"!{self.valor}!"
        # Sombra 8-bit
        sombra = fonte.render(texto, False, (10, 10, 15))
        surface.blit(sombra, (round(self.x) + 1, round(self.y) + 1))
        # Texto principal
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        img = fonte.render(texto, False, cor_valida)
        surface.blit(img, (round(self.x), round(self.y)))


class GerenciadorScreenshake:
    """
    Gerenciador de Screenshake por Trauma Quadrático (skill game-feel):
    - O trauma acumula entre 0.0 e 1.0 (clamped).
    - O deslocamento efetivo é proporcional a trauma^2 (pequenos impactos mal vibram,
      grandes impactos causam pancadas vigorosas com amortecimento orgânico).
    - Usa oscilações senoidais/cossenoidais combinadas para evitar zumbido estático.
    - Mantém compatibilidade total com tremer(intensidade, duracao).
    """
    def __init__(self) -> None:
        self.trauma: float = 0.0
        self.decaimento: float = 0.05
        self.tempo: float = 0.0
        self.intensidade: float = 0.0
        self.duracao: int = 0
        self.offset_x: int = 0
        self.offset_y: int = 0

    def adicionar_trauma(self, valor: float) -> None:
        """Adiciona trauma (0.0 a 1.0) acumulativo."""
        self.trauma = max(0.0, min(1.0, self.trauma + max(0.0, valor)))

    def tremer(self, intensidade: float = 2.0, duracao: int = 5) -> None:
        """Compatibilidade retroativa: converte intensidade em trauma."""
        self.intensidade = max(self.intensidade, intensidade)
        self.duracao = max(self.duracao, duracao)
        trauma_equiv = min(1.0, intensidade / 5.0)
        self.adicionar_trauma(trauma_equiv)

    def atualizar(self) -> None:
        if self.trauma > 0.001:
            self.tempo += 1.0
            shake = self.trauma * self.trauma  # Relação quadrática do game-feel
            max_offset = 7.0  # Em 640x360, 7px é nítido e vigoroso sem enjoar
            self.offset_x = round(max_offset * shake * math.sin(self.tempo * 1.7))
            self.offset_y = round(max_offset * shake * math.cos(self.tempo * 2.3))
            self.trauma = max(0.0, self.trauma - self.decaimento)
        else:
            self.offset_x = 0
            self.offset_y = 0
            self.trauma = 0.0
            self.tempo = 0.0

        if self.duracao > 0:
            self.duracao -= 1
            self.intensidade = max(0.0, self.intensidade * 0.8)
        else:
            self.intensidade = 0.0


class Afterimage:
    """Rastro translúcido de entidade em alta velocidade (ghosting 8-bit)."""
    def __init__(
        self,
        surface: pygame.Surface,
        pos_midbottom: tuple[int, int],
        alpha_inicial: int = 150,
        decaimento: int = 12,
        cor_tint: tuple[int, int, int] | None = None,
    ) -> None:
        self.surface = surface.copy()
        if cor_tint is not None:
            tint_overlay = pygame.Surface(self.surface.get_size(), pygame.SRCALPHA)
            tint_overlay.fill((*cor_tint, 255))
            self.surface.blit(tint_overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        self.pos_midbottom = pos_midbottom
        self.alpha_atual = float(alpha_inicial)
        self.taxa_decaimento = alpha_inicial / max(1, decaimento)
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.alpha_atual -= self.taxa_decaimento
        if self.alpha_atual <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa or self.alpha_atual <= 0:
            return
        img = self.surface.copy()
        img.set_alpha(max(0, min(255, int(self.alpha_atual))))
        rect = img.get_rect(midbottom=self.pos_midbottom)
        surface.blit(img, rect)


class GerenciadorAfterimages:
    """Gerencia a fila e ciclo de vida de rastros de ghosting."""
    def __init__(self) -> None:
        self.afterimages: list[Afterimage] = []

    def adicionar(
        self,
        surface: pygame.Surface,
        pos_midbottom: tuple[int, int],
        alpha: int = 140,
        decaimento: int = 10,
        cor_tint: tuple[int, int, int] | None = None,
    ) -> None:
        self.afterimages.append(
            Afterimage(surface, pos_midbottom, alpha_inicial=alpha, decaimento=decaimento, cor_tint=cor_tint)
        )

    def atualizar(self) -> None:
        for a in self.afterimages:
            a.atualizar()
        self.afterimages = [a for a in self.afterimages if a.ativa]

    def desenhar(self, surface: pygame.Surface) -> None:
        for a in self.afterimages:
            a.desenhar(surface)

    def limpar(self) -> None:
        self.afterimages.clear()


class CamadaIluminacao:
    """
    Camada de iluminação 8-bit com máscara de escuridão e furos circulares de luz
    com gradientes radiais suaves para dimensões sombrias (FNAF e Slasher).
    """
    def __init__(self, largura: int = 320, altura: int = 180) -> None:
        self.largura = largura
        self.altura = altura
        self.mascara = pygame.Surface((largura, altura), pygame.SRCALPHA)
        self._cache_focos: dict[int, pygame.Surface] = {}

    def _obter_foco_luz(self, raio: int) -> pygame.Surface:
        """Gera ou obtém do cache um gradiente radial suave para furos de luz."""
        raio = max(6, raio)
        if raio in self._cache_focos:
            return self._cache_focos[raio]

        tam = raio * 2
        foco = pygame.Surface((tam, tam), pygame.SRCALPHA)
        passos = min(14, raio // 2)
        for i in range(passos, 0, -1):
            r = int(raio * (i / passos))
            alfa = int(255 * (1.0 - (i - 1) / passos))
            pygame.draw.circle(foco, (0, 0, 0, alfa), (raio, raio), r)

        self._cache_focos[raio] = foco
        return foco

    def desenhar(
        self,
        surface: pygame.Surface,
        pos_player: tuple[int, int] | None,
        raio_player: int = 44,
        luzes_adicionais: list[dict] | None = None,
        cor_escuridao: tuple[int, int, int, int] = (10, 12, 22, 230),
    ) -> None:
        """Aplica a escuridão ambiente e projeta os focos de luz."""
        if self.mascara.get_size() != surface.get_size():
            self.largura, self.altura = surface.get_size()
            self.mascara = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        self.mascara.fill(cor_escuridao)

        if pos_player is not None and raio_player > 0:
            foco = self._obter_foco_luz(raio_player)
            rect = foco.get_rect(center=pos_player)
            self.mascara.blit(foco, rect, special_flags=pygame.BLEND_RGBA_SUB)

        if luzes_adicionais:
            for l in luzes_adicionais:
                pos = l.get("pos", (160, 90))
                raio = l.get("raio", 24)
                foco = self._obter_foco_luz(raio)
                rect = foco.get_rect(center=pos)
                self.mascara.blit(foco, rect, special_flags=pygame.BLEND_RGBA_SUB)

        surface.blit(self.mascara, (0, 0))


class ItemDrop:
    """Item dropado em combate (Cerveja, Energético ou Escudo) com física flutuante 8-bit."""
    def __init__(self, x: float, y: float, tipo: str) -> None:
        self.x = float(x)
        self.y = float(y)
        self.tipo = tipo  # 'cerveja', 'energetico', 'escudo'
        self.tempo_vida = 420  # ~7 segundos a 60 FPS
        self.ativo = True
        self.fase_flutuacao = random.uniform(0, 2 * math.pi)
        self.rect = pygame.Rect(0, 0, 14, 14)
        self.rect.center = (round(x), round(y))
        caminho_sprite = f"assets/sprites/drop_{tipo}.png"
        from recursos import carregar_sprite
        self.sprite = carregar_sprite(caminho_sprite, 16)

    def atualizar(self) -> None:
        if not self.ativo:
            return
        self.fase_flutuacao += 0.08
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativo = False
            return
        # Oscilação vertical senoidal suave
        offset_y = math.sin(self.fase_flutuacao) * 2.5
        self.rect.centery = round(self.y + offset_y)
        self.rect.centerx = round(self.x)

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativo:
            return
        # Pisca nos últimos 60 frames antes de sumir
        if self.tempo_vida < 60 and (self.tempo_vida // 4) % 2 == 0:
            return
        # Sombra no chão
        surface.blit(_obter_sombra_drop_cache(), (self.rect.centerx - 6, round(self.y) + 7))

        if self.sprite:
            surface.blit(self.sprite, self.sprite.get_rect(center=self.rect.center))
        else:
            cor = (255, 200, 40) if self.tipo == "cerveja" else (0, 220, 255) if self.tipo == "energetico" else (255, 230, 80)
            pygame.draw.rect(surface, cor, self.rect)


class Pegada:
    """Marca sutil de pegada ou rastro deixado pelo jogador no chão da arena."""

    def __init__(
        self,
        x: float,
        y: float,
        tipo: str = "poeira",
        lado: int = 1,
        cor: tuple[int, int, int] | None = None,
        formato: str | None = None,
    ) -> None:
        self.x: float = 0.0
        self.y: float = 0.0
        self.tipo: str = tipo
        self.formato: str = "retangulo"
        self.cor: tuple[int, int, int] = (80, 80, 75)
        self.largura: int = 2
        self.altura: int = 1
        self.tempo_vida: int = 25
        self.vida_max: int = 25
        self.ativa: bool = True
        self.configurar(x, y, cor=cor, formato=formato, tipo=tipo, lado=lado)

    def configurar(
        self,
        x: float,
        y: float,
        cor: tuple[int, int, int] | None = None,
        formato: str | None = None,
        tipo: str = "poeira",
        lado: int = 1,
    ) -> None:
        """Reinicializa o slot de pegada in-place para uso em ring-buffer zero-alloc."""
        self.x = float(x + lado * 2)
        self.y = float(y)
        self.tipo = tipo
        self.ativa = True

        if tipo == "neve":
            # God of War: pegada na neve nórdica
            self.cor = (215, 228, 242)
            self.largura = 3
            self.altura = 2
            self.tempo_vida = 140
        elif tipo == "lama":
            # Slasher / Jurassic: terra e lama úmida
            self.cor = (38, 28, 20)
            self.largura = 3
            self.altura = 2
            self.tempo_vida = 50
        elif tipo == "grama":
            # Minecraft: fragmento de grama pisada
            self.cor = (45, 115, 35)
            self.largura = 2
            self.altura = 2
            self.tempo_vida = 35
        elif tipo == "tatame":
            # Street Fighter: leve pó amarelado de tatame
            self.cor = (180, 160, 110)
            self.largura = 2
            self.altura = 1
            self.tempo_vida = 30
        else:
            # Poeira padrão de solo / asfalto
            self.cor = (80, 80, 75)
            self.largura = 2
            self.altura = 1
            self.tempo_vida = 25

        if cor is not None:
            self.cor = (
                max(0, min(255, int(cor[0]))),
                max(0, min(255, int(cor[1]))),
                max(0, min(255, int(cor[2]))),
            )
        self.formato = formato if formato is not None else "retangulo"
        self.vida_max = self.tempo_vida

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        px = int(self.x)
        py = int(self.y)
        fmt = self.formato
        if fmt in ("circular", "pata", "redonda"):
            pygame.draw.circle(surface, self.cor, (px, py), max(1, self.largura // 2))
        elif fmt in ("garra", "dino"):
            pygame.draw.line(surface, self.cor, (px, py), (px + 2, py + 1))
            pygame.draw.line(surface, self.cor, (px, py + 2), (px + 2, py + 2))
        elif fmt in ("bloco", "quadrada"):
            tam = max(2, self.largura)
            pygame.draw.rect(surface, self.cor, (px, py, tam, tam))
        else:
            pygame.draw.rect(surface, self.cor, (px, py, self.largura, self.altura))


class MarcaChao:
    """Marca tática temporária de batalha no piso da arena (zero alocação de Surface)."""

    def __init__(
        self,
        x: float,
        y: float,
        tipo: str = "rachadura",
        nx: float = 1.0,
        ny: float = 0.0,
        raio: int = 12,
        tempo_vida: int = 360,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.tipo = tipo if tipo in ("cratera", "rachadura", "escoriacao") else "rachadura"
        mag = math.hypot(nx, ny)
        self.nx = (nx / mag) if mag > 1e-4 else 1.0
        self.ny = (ny / mag) if mag > 1e-4 else 0.0
        self.raio = max(6, int(raio))
        self.tempo_vida = max(1, int(tempo_vida))
        self.vida_max = self.tempo_vida
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa or self.tempo_vida <= 0:
            return
        fator = 1.0 if self.tempo_vida >= 90 else (self.tempo_vida / 90.0)
        cx, cy = round(self.x), round(self.y)
        c_escura = tuple(max(12, int(round(44 - 28 * fator))) for _ in range(3))
        c_media = tuple(max(18, int(round(44 - 16 * fator))) for _ in range(3))
        c_borda = tuple(min(120, int(round(44 + 34 * fator))) for _ in range(3))

        if self.tipo == "cratera":
            rx, ry = self.raio, max(4, int(self.raio * 0.6))
            pygame.draw.ellipse(surface, c_escura, (cx - rx, cy - ry, rx * 2, ry * 2))
            pygame.draw.ellipse(surface, c_borda, (cx - rx, cy - ry, rx * 2, ry * 2), 1)
            pygame.draw.ellipse(surface, c_media, (cx - max(3, rx // 2), cy - max(2, ry // 2), max(6, rx), max(4, ry)))
            for sx, sy in ((1, 1), (-1, 1), (1, -1), (-1, -1)):
                pygame.draw.line(surface, c_escura, (cx, cy), (cx + sx * (rx - 1), cy + sy * (ry - 1)), 1)
        elif self.tipo == "escoriacao":
            px, py = -self.ny, self.nx
            for d in (-3, 0, 3):
                ox, oy = cx + px * d, cy + py * d
                ex, ey = ox + self.nx * self.raio, oy + self.ny * (self.raio * 0.65)
                pygame.draw.line(surface, c_escura, (round(ox), round(oy)), (round(ex), round(ey)), 2 if d == 0 else 1)
        else:
            pontas = ((1.0, 0.2), (-0.9, 0.3), (0.3, -0.7), (-0.4, -0.6), (0.5, 0.7))
            for dx, dy in pontas:
                ex = round(cx + dx * self.raio)
                ey = round(cy + dy * (self.raio * 0.65))
                pygame.draw.line(surface, c_escura, (cx, cy), (ex, ey), 1)
            pygame.draw.circle(surface, c_media, (cx, cy), 3)


class OndaChoque:
    """Onda de choque circular expansiva vetorial com fade suave (zero alocação por frame)."""
    def __init__(
        self,
        x: float,
        y: float,
        raio_max: float = 75.0,
        velocidade: float = 2.4,
        largura_anel: int = 2,
        cor: tuple[int, int, int] = (0, 230, 255),
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.raio_atual = 2.0
        self.raio_max = raio_max
        self.velocidade = velocidade
        self.largura_anel = largura_anel
        self.cor = cor
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.raio_atual += self.velocidade
        if self.raio_atual >= self.raio_max:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        progresso = max(0.0, min(1.0, self.raio_atual / max(1.0, self.raio_max)))
        fator = max(0.15, 1.0 - progresso)
        r_int = max(2, int(round(self.raio_atual)))
        cx, cy = round(self.x), round(self.y)
        cor_anel = tuple(max(0, min(255, int(round(c * fator)))) for c in self.cor[:3])
        pygame.draw.circle(surface, cor_anel, (cx, cy), r_int, self.largura_anel)
        if r_int > 2 and progresso < 0.65:
            br = max(40, min(255, int(round(255 * fator))))
            pygame.draw.circle(surface, (br, br, br), (cx, cy), max(1, r_int - 1), 1)


class ArcoCorte:
    """Rastro vetorial de golpe (Smear Frame estilo Dead Cells / Hades), sem alocar Surface por frame."""
    def __init__(
        self,
        x: float,
        y: float,
        dir_x: float,
        dir_y: float,
        raio: float = 24.0,
        cor: tuple[int, int, int] = (255, 235, 120),
        espessura: int = 2,
        duracao: int = 5,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        mag = math.hypot(dir_x, dir_y)
        self.dir_x = (dir_x / mag) if mag > 1e-4 else 1.0
        self.dir_y = (dir_y / mag) if mag > 1e-4 else 0.0
        self.raio = float(raio)
        self.cor = cor
        self.espessura = max(1, int(espessura))
        self.duracao = max(1, int(duracao))
        self.timer = self.duracao
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.timer -= 1
        if self.timer <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa or self.timer <= 0:
            return
        t = 1.0 - (self.timer / float(self.duracao))
        ang_base = math.atan2(self.dir_y, self.dir_x)
        abertura = 1.15 - 0.35 * t
        r_ext = self.raio * (0.92 + 0.14 * t)
        r_int = max(4.0, r_ext - 4.0)
        ox = self.x + self.dir_x * 6.0
        oy = self.y + self.dir_y * 6.0

        pts_ext = []
        pts_int = []
        passos = 6
        for i in range(passos + 1):
            ang = ang_base - abertura + (2.0 * abertura * i / passos)
            pts_ext.append((round(ox + math.cos(ang) * r_ext), round(oy + math.sin(ang) * r_ext)))
            pts_int.append((round(ox + math.cos(ang) * r_int), round(oy + math.sin(ang) * r_int)))

        cor_v = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:3])
        pygame.draw.lines(surface, cor_v, False, pts_ext, self.espessura)
        if self.timer > self.duracao // 2:
            pygame.draw.lines(surface, (255, 255, 255), False, pts_int, 1)


class PoeiraFrenagem:
    """Partícula vetorial de poeira de frenagem/desaceleração (zero alocação de Surface)."""
    __slots__ = ("x", "y", "vx", "vy", "cor", "raio", "tempo_vida", "vida_max", "ativa")

    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        cor: tuple[int, int, int] = (190, 185, 175),
        raio: float = 2.5,
        tempo_vida: int = 16,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.cor = tuple(max(0, min(255, int(round(c)))) for c in cor[:3])
        self.raio = max(1.0, float(raio))
        self.tempo_vida = max(1, int(tempo_vida))
        self.vida_max = self.tempo_vida
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.x += self.vx
        self.y += self.vy
        self.vx *= 0.88
        self.vy *= 0.88
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa or self.tempo_vida <= 0:
            return
        progresso = self.tempo_vida / float(self.vida_max)
        raio_atual = max(1, int(round(self.raio * (0.4 + 0.6 * progresso))))
        fator_cor = 0.45 + 0.55 * progresso
        cor_atual = (
            max(0, min(255, int(round(self.cor[0] * fator_cor)))),
            max(0, min(255, int(round(self.cor[1] * fator_cor)))),
            max(0, min(255, int(round(self.cor[2] * fator_cor)))),
        )
        pygame.draw.circle(surface, cor_atual, (round(self.x), round(self.y)), raio_atual)


class GerenciadorEfeitos:
    def __init__(self) -> None:
        self.particulas: list[Particula] = []
        self.detritos: list[DetritoFisico] = []
        self.numeros_dano: list[NumeroDano] = []
        self.drops: list[ItemDrop] = []
        self._pegadas_pool: list[Pegada] = [Pegada(0, 0) for _ in range(MAX_PEGADAS)]
        for _p in self._pegadas_pool:
            _p.ativa = False
        self._pegadas_cursor: int = 0
        self.marcas_chao: list[MarcaChao] = []
        self.lado_passo: int = 1
        self.screenshake = GerenciadorScreenshake()
        self.hitstop_frames: int = 0
        self.afterimages = GerenciadorAfterimages()
        self.camada_iluminacao = CamadaIluminacao()
        self.clima = SistemaClima()
        self.portais_spawn: list[PortalSpawnInimigo] = []
        self.ondas_choque: list[OndaChoque] = []
        self.arcos_corte: list[ArcoCorte] = []
        self.poeira_frenagem: list[PoeiraFrenagem] = []
        self.flash_ko_alpha: float = 0.0
        self.transicao = TransicaoRetro()

    def iniciar_transicao(
        self,
        direcao: str = "abrir",
        modo: str = "iris",
        centro: tuple[int, int] | None = None,
        velocidade: float = 0.055,
    ) -> None:
        """Inicia transição retrô (íris ou fade) entre telas ou fases."""
        self.transicao.iniciar(direcao=direcao, modo=modo, centro=centro, velocidade=velocidade)

    def aplicar_hitstop(self, frames: int = 3) -> None:
        """Aplica micro-freeze de impacto (hitstop) em frames lógicos."""
        self.hitstop_frames = max(self.hitstop_frames, frames)

    def hitstop_ativo(self) -> bool:
        """Retorna True se houver congelamento de hitstop ativo."""
        return self.hitstop_frames > 0

    def atualizar_hitstop(self) -> None:
        """Consome 1 frame do contador de hitstop se ativo."""
        if self.hitstop_frames > 0:
            self.hitstop_frames -= 1

    def resetar_hitstop(self) -> None:
        """Zera qualquer hitstop pendente."""
        self.hitstop_frames = 0

    def adicionar_trauma(self, valor: float) -> None:
        """Injeta trauma no screenshake (0.0 a 1.0)."""
        self.screenshake.adicionar_trauma(valor)

    def criar_faiscas_impacto(
        self,
        x: float,
        y: float,
        qtd: int = 5,
        cor_base: tuple[int, int, int] = (255, 215, 60),
        dir_x: float = 0.0,
        dir_y: float = 0.0,
    ) -> None:
        """Gera faíscas ao golpear inimigos com bias direcional de impacto."""
        for _ in range(qtd):
            if dir_x != 0.0 or dir_y != 0.0:
                ang_base = math.atan2(dir_y, dir_x)
                angulo = ang_base + random.uniform(-0.85, 0.85)
                vel = random.uniform(1.2, 2.6)
            else:
                angulo = random.uniform(0, 2 * math.pi)
                vel = random.uniform(0.6, 1.8)
            vx = math.cos(angulo) * vel
            vy = math.sin(angulo) * vel - 0.4
            variacao_cor = (
                max(0, min(255, cor_base[0] + random.randint(-20, 20))),
                max(0, min(255, cor_base[1] + random.randint(-30, 20))),
                max(0, min(255, cor_base[2] + random.randint(-40, 20))),
            )
            self.particulas.append(
                Particula(
                    x,
                    y,
                    vx,
                    vy,
                    cor=variacao_cor,
                    tamanho=random.choice([1, 2]),
                    tempo_vida=random.randint(10, 18),
                    gravidade=0.08,
                )
            )

    # Alias de compatibilidade para código legado com acentuação
    criar_faíscas_impacto = criar_faiscas_impacto

    def criar_estilhacos_bloco(self, x: float, y: float, w: int, h: int, qtd: int = 8) -> None:
        """Gera lascas de pedra marrom/cinza ao quebrar blocos."""
        for _ in range(qtd):
            px = x + random.uniform(2, max(2, w - 2))
            py = y + random.uniform(2, max(2, h - 2))
            vx = random.uniform(-1.2, 1.2)
            vy = random.uniform(-1.5, -0.2)
            cor = random.choice([(140, 110, 80), (100, 80, 55), (160, 140, 110)])
            self.particulas.append(
                Particula(
                    px,
                    py,
                    vx,
                    vy,
                    cor=cor,
                    tamanho=2,
                    tempo_vida=random.randint(14, 22),
                    gravidade=0.12,
                )
            )

    def criar_efeito_arma(self, x: float, y: float, dir_x: float, dir_y: float, tipo_arma: str) -> None:
        """Gera partículas visuais temáticas na ponta do golpe conforme a arma ativa."""
        if tipo_arma == "lamina_caos":
            # Chamas incandescentes e brasas da Lâmina do Caos
            for _ in range(7):
                espalhamento = random.uniform(-0.5, 0.5)
                vx = dir_x * random.uniform(1.2, 2.5) + espalhamento
                vy = dir_y * random.uniform(1.2, 2.5) + espalhamento - 0.3
                cor_fogo = random.choice([(255, 120, 20), (255, 60, 10), (255, 200, 40), (255, 230, 90)])
                self.particulas.append(
                    Particula(x, y, vx, vy, cor=cor_fogo, tamanho=random.choice([2, 3]), tempo_vida=random.randint(12, 18), gravidade=0.04)
                )
        elif tipo_arma == "faca":
            # Corte prateado afiado e rápido
            for _ in range(5):
                vx = dir_x * random.uniform(1.8, 3.0) + random.uniform(-0.3, 0.3)
                vy = dir_y * random.uniform(1.8, 3.0) + random.uniform(-0.3, 0.3)
                cor_aco = random.choice([(240, 245, 255), (190, 210, 235), (255, 255, 255)])
                self.particulas.append(
                    Particula(x, y, vx, vy, cor=cor_aco, tamanho=1, tempo_vida=random.randint(8, 14), gravidade=0.02)
                )
        elif tipo_arma == "picareta":
            # Faíscas de diamante e cristais azuis
            for _ in range(6):
                espalhamento = random.uniform(-0.8, 0.8)
                vx = dir_x * random.uniform(1.0, 2.0) + espalhamento
                vy = dir_y * random.uniform(1.0, 2.0) + espalhamento - 0.4
                cor_diamante = random.choice([(0, 230, 255), (100, 240, 255), (220, 250, 255)])
                self.particulas.append(
                    Particula(x, y, vx, vy, cor=cor_diamante, tamanho=2, tempo_vida=random.randint(10, 16), gravidade=0.08)
                )
        elif tipo_arma == "teia":
            # Teias adesivas de aranha (teias que desaceleram e somem)
            for _ in range(6):
                espalhamento = random.uniform(-0.6, 0.6)
                vx = dir_x * random.uniform(1.2, 2.2) + espalhamento
                vy = dir_y * random.uniform(1.2, 2.2) + espalhamento - 0.2
                cor_teia = random.choice([(230, 240, 255), (180, 215, 245), (255, 255, 255)])
                self.particulas.append(
                    Particula(x, y, vx, vy, cor=cor_teia, tamanho=random.choice([2, 3]), tempo_vida=random.randint(12, 18), gravidade=0.03)
                )
        elif tipo_arma == "finalizador":
            # Impacto estelar do 3º golpe de combo (Smash / Finisher)
            self.criar_onda_choque(x, y, raio_max=18.0, cor=(255, 215, 60), duracao=6)
            for _ in range(10):
                ang = random.uniform(0, 2 * math.pi)
                vel = random.uniform(1.6, 3.4)
                cor_estrela = random.choice([(255, 220, 50), (255, 245, 140), (255, 140, 40), (255, 255, 255)])
                self.particulas.append(
                    Particula(x, y, math.cos(ang) * vel, math.sin(ang) * vel, cor=cor_estrela, tamanho=random.choice([2, 3]), tempo_vida=random.randint(12, 18), gravidade=0.04)
                )

    def criar_brilho_perfect_dash(self, x: float, y: float) -> None:
        """Efeito de carrilhão cósmico estelar ao executar uma Esquiva Perfeita (Perfect Dash)."""
        for _ in range(14):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(1.2, 2.6)
            vx = math.cos(ang) * vel
            vy = math.sin(ang) * vel
            cor = random.choice([(0, 240, 255), (255, 235, 80), (120, 255, 220), (255, 255, 255)])
            self.particulas.append(
                Particula(x, y, vx, vy, cor=cor, tamanho=random.choice([2, 3]), tempo_vida=random.randint(14, 22), gravidade=0.01)
            )

    def criar_brilho_deflect(self, x: float, y: float, qtd: int = 12) -> None:
        """Gera centelhas elétricas ciano e brancas brilhantes ao rebater projétil no ar."""
        self.criar_onda_choque(x, y, raio_max=18.0, cor=(0, 240, 255), duracao=8)
        for _ in range(qtd):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(1.8, 3.8)
            cor = random.choice([(0, 240, 255), (140, 255, 255), (255, 255, 255), (0, 180, 255)])
            self.particulas.append(
                Particula(
                    x,
                    y,
                    math.cos(ang) * vel,
                    math.sin(ang) * vel,
                    cor=cor,
                    tamanho=random.choice([2, 3]),
                    tempo_vida=random.randint(10, 18),
                    gravidade=0.02,
                )
            )

    def criar_poeira_wall_splat(self, x: float, y: float, normal_x: float, normal_y: float, qtd: int = 14) -> None:
        """Gera cone de poeira e estilhaços ao projetar inimigo contra parede sólida."""
        self.criar_onda_choque(x, y, raio_max=22.0, cor=(210, 210, 220), duracao=10)
        for _ in range(qtd):
            espalhamento = random.uniform(-0.8, 0.8)
            vx = normal_x * random.uniform(1.2, 3.0) + (-normal_y * espalhamento)
            vy = normal_y * random.uniform(1.2, 3.0) + (normal_x * espalhamento)
            cor = random.choice([(200, 200, 210), (150, 150, 160), (230, 230, 240), (110, 110, 120)])
            self.particulas.append(
                Particula(
                    x + random.uniform(-4, 4),
                    y + random.uniform(-4, 4),
                    vx,
                    vy,
                    cor=cor,
                    tamanho=random.choice([2, 3]),
                    tempo_vida=random.randint(14, 24),
                    gravidade=0.08,
                )
            )

    def criar_explosao_creeper(self, x: float, y: float, raio: float = 55.0) -> None:
        """Explosão 8-bit com fumaça escura, faíscas verdes de pólvora e onda de choque."""
        r_float = float(raio)
        self.criar_onda_choque(x, y, raio_max=r_float, cor=(100, 255, 120), duracao=14)
        for _ in range(20):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(0.8, 3.2)
            vx = math.cos(ang) * vel
            vy = math.sin(ang) * vel
            cor = random.choice([(60, 180, 75), (40, 40, 40), (80, 80, 90), (140, 220, 100), (240, 240, 240)])
            self.particulas.append(
                Particula(x, y, vx, vy, cor=cor, tamanho=random.choice([2, 3, 4]), tempo_vida=random.randint(16, 26), gravidade=0.05)
            )

    def criar_efeito_mola(self, x: float, y: float) -> None:
        """Impulso vertical elástico de mola do Sonic com faíscas vermelhas e brancas."""
        for _ in range(10):
            vx = random.uniform(-1.2, 1.2)
            vy = random.uniform(-2.8, -1.0)
            cor = random.choice([(235, 45, 45), (255, 255, 255), (255, 215, 0)])
            self.particulas.append(
                Particula(x, y, vx, vy, cor=cor, tamanho=random.choice([2, 3]), tempo_vida=random.randint(12, 20), gravidade=0.10)
            )

    def criar_quebra_blocos_lego(self, x: float, y: float) -> None:
        """Blocos de montar coloridos de Toy Story quebrando em cubinhos primários."""
        cores_lego = [(230, 40, 40), (40, 110, 230), (245, 210, 30), (45, 180, 70)]
        for _ in range(12):
            vx = random.uniform(-1.8, 1.8)
            vy = random.uniform(-2.2, -0.4)
            cor = random.choice(cores_lego)
            self.particulas.append(
                Particula(x, y, vx, vy, cor=cor, tamanho=random.choice([2, 3]), tempo_vida=random.randint(15, 24), gravidade=0.12)
            )

    def criar_poeira_passos(self, x: float, y: float) -> None:
        """Pequena partícula sutil ao caminhar."""
        if random.random() < 0.25:
            vx = random.uniform(-0.3, 0.3)
            vy = random.uniform(-0.1, 0.1)
            self.particulas.append(
                Particula(
                    x + random.uniform(-2, 2),
                    y,
                    vx,
                    vy,
                    cor=(90, 95, 105),
                    tamanho=1,
                    tempo_vida=8,
                    gravidade=-0.01,
                )
            )

    def criar_poeira_frenagem(
        self,
        x: float,
        y: float,
        dir_x: float = 0.0,
        dir_y: float = 0.0,
        qtd: int = 4,
        cor: tuple[int, int, int] = (190, 185, 175),
    ) -> None:
        """Gera partículas vetoriais zero-alloc de poeira ao frear ou mudar de direção."""
        mag = math.hypot(dir_x, dir_y)
        nx = (dir_x / mag) if mag > 1e-4 else 0.0
        ny = (dir_y / mag) if mag > 1e-4 else 0.0
        for _ in range(max(1, qtd)):
            if mag > 1e-4:
                espalhamento = random.uniform(-0.55, 0.55)
                vx = nx * random.uniform(0.5, 1.3) + (-ny * espalhamento)
                vy = ny * random.uniform(0.3, 0.9) + (nx * espalhamento) - 0.15
            else:
                ang = random.uniform(0, 2 * math.pi)
                vel = random.uniform(0.4, 1.1)
                vx = math.cos(ang) * vel
                vy = math.sin(ang) * vel - 0.15
            self.poeira_frenagem.append(
                PoeiraFrenagem(
                    x + random.uniform(-3.0, 3.0),
                    y + random.uniform(-1.5, 1.5),
                    vx,
                    vy,
                    cor=cor,
                    raio=random.uniform(2.0, 3.2),
                    tempo_vida=random.randint(12, 18),
                )
            )

    def criar_detritos_morte(
        self,
        x: float,
        y: float,
        tipo: str = "infectado",
        qtd: int = 4,
    ) -> None:
        """
        Gera pedaços físicos temáticos ('Juice') que saltam, repicam e decaem
        suavemente conforme o universo/inimigo derrotado.
        """
        t = tipo.lower()
        if t in ("caixa_treino", "saco_treino"):
            tipo_detrito = "papelao"
            cores = [(180, 140, 90), (150, 110, 70), (210, 190, 140)]
        elif t in ("infectado",):
            tipo_detrito = "esporo"
            cores = [(90, 150, 50), (140, 180, 60), (70, 100, 30)]
        elif t in ("draugr", "guerreiro_nordico"):
            tipo_detrito = "gelo"
            cores = [(160, 230, 255), (100, 180, 240), (220, 245, 255)]
        elif t in ("creeper", "zumbi", "esqueleto"):
            tipo_detrito = "cubo"
            cores = [(80, 180, 50), (220, 40, 40), (120, 120, 130)]
        elif t in ("freddy_animatronico", "bonnie", "chica", "foxy"):
            tipo_detrito = "engrenagem"
            cores = [(140, 145, 155), (180, 185, 195), (240, 200, 50)]
        elif t in ("motobug", "buzz_bomber", "crabmeat", "robo_pilhas"):
            tipo_detrito = "anel"
            cores = [(255, 215, 0), (255, 180, 30), (180, 190, 200)]
        elif t in ("chitauri", "chitauri_blindado", "drone_ultron"):
            tipo_detrito = "plasma"
            cores = [(180, 60, 250), (0, 230, 255), (230, 120, 255)]
        elif t in ("psicopata_mascarado", "assassino_implacavel", "stalker_noturno"):
            tipo_detrito = "madeira"
            cores = [(120, 70, 40), (160, 90, 50), (180, 30, 30)]
        elif t in ("soldado_plastico", "brinquedo_mutante"):
            tipo_detrito = "lego"
            cores = [(230, 40, 40), (40, 120, 240), (250, 210, 30), (40, 180, 60)]
        elif t in ("velociraptor", "dilofossauro", "carnotauro_alfa", "carnotauro_jovem"):
            tipo_detrito = "ambar" if random.random() < 0.5 else "osso"
            cores = [(240, 160, 30), (255, 200, 60), (240, 235, 220)]
        else:
            tipo_detrito = "plasma"
            cores = [(180, 80, 220), (255, 60, 120), (0, 230, 255)]

        for _ in range(qtd):
            px = x + random.uniform(-4.0, 4.0)
            py = y + random.uniform(-4.0, 4.0)
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(1.2, 2.8)
            vx = math.cos(ang) * vel
            vy = -abs(math.sin(ang) * vel) - 0.8  # Salto ascendente inicial
            cor = random.choice(cores)
            self.detritos.append(
                DetritoFisico(
                    px,
                    py,
                    vx,
                    vy,
                    tipo_detrito=tipo_detrito,
                    cor=cor,
                    tempo_vida=random.randint(90, 120),
                    gravidade=0.18,
                )
            )

    def criar_dissipacao_inimigo(
        self,
        x: float,
        y: float,
        tipo: str = "infectado",
        w: int = 12,
        h: int = 14,
    ) -> None:
        """
        Gera explosão sutil de cinzas/fumaça/brasas pixel art temática ao derrotar um inimigo
        acompanhada de detritos físicos temáticos ('Juice').
        """
        self.criar_detritos_morte(x, y, tipo=tipo, qtd=random.randint(3, 5))
        qtd = random.randint(14, 18)
        t = tipo.lower()
        if t == "shadow_mclovin":
            paleta = [
                (40, 25, 50),     # fumaça profunda escura
                (75, 40, 95),     # roxo abissal
                (120, 60, 140),   # púrpura etéreo
                (170, 80, 190),   # violeta vibrante
                (220, 40, 80),    # centelha carmesim
                (255, 60, 100),   # brasa carmesim brilhante
                (180, 180, 190),  # cinza cinzelado
            ]
        elif t in ("infectado",):
            # Fase 1 TLOU: esporos, bile fúngica e sangue infectado
            paleta = [(70, 110, 40), (140, 180, 50), (180, 40, 40), (100, 30, 30), (160, 150, 110)]
        elif t in ("draugr", "guerreiro_nordico"):
            # Fase 2 GoW: gelo ártico, geada nórdica e cinzas geladas
            paleta = [(140, 220, 255), (190, 245, 255), (80, 140, 210), (40, 80, 150), (220, 240, 255)]
        elif t in ("creeper", "zumbi", "esqueleto"):
            # Fase 3 Minecraft: blocos verdes, faíscas de pólvora/redstone e pó de ossos
            paleta = [(90, 190, 60), (45, 120, 35), (235, 45, 45), (220, 220, 220), (55, 55, 60)]
        elif t in ("freddy_animatronico", "bonnie", "chica", "foxy"):
            # Fase 4 FNAF: faíscas elétricas de curto-circuito, engrenagens e óleo
            paleta = [(140, 140, 150), (255, 230, 70), (0, 230, 255), (60, 55, 70), (255, 160, 40)]
        elif t in ("motobug", "buzz_bomber", "crabmeat"):
            # Fase 5 Sonic: micro-explosões de badniks, metal cinza e estilhaços amarelos
            paleta = [(255, 180, 30), (255, 70, 40), (180, 190, 205), (255, 240, 80), (50, 50, 60)]
        elif t in ("chitauri", "chitauri_blindado", "drone_ultron"):
            # Fase 6 Avengers: plasma cósmico alienígena, violeta e energia ciano
            paleta = [(170, 60, 245), (220, 110, 255), (0, 240, 255), (60, 30, 95), (255, 255, 255)]
        elif t in ("psicopata_mascarado", "assassino_implacavel", "stalker_noturno"):
            # Fase 7 Slasher: respingos densos carmesim e névoa sombria de horror
            paleta = [(190, 20, 30), (120, 10, 20), (240, 50, 50), (35, 30, 40), (70, 15, 25)]
        elif t in ("lutador_clandestino", "pugilista_pesado"):
            # Fase 8 Clube da Luta: suor, ataduras rasgadas, couro e sangue de ringue
            paleta = [(220, 170, 130), (150, 95, 50), (220, 60, 50), (80, 50, 30), (255, 230, 180)]
        elif t in ("soldado_plastico", "brinquedo_mutante", "robo_pilhas"):
            # Fase 9 Toy Story: lascas de plástico verde de brinquedo e confetes alegres
            paleta = [(40, 170, 50), (100, 220, 110), (255, 215, 0), (255, 70, 70), (0, 160, 255)]
        elif t in ("velociraptor", "dilofossauro", "carnotauro_jovem"):
            # Fase 10 Jurassic Park: poeira âmbar fóssil, dentes/ossos e folhagem jurássica
            paleta = [(220, 150, 40), (245, 230, 200), (60, 150, 50), (160, 90, 30), (110, 60, 20)]
        else:
            paleta = [
                (140, 140, 145),
                (180, 180, 190),
                (210, 210, 215),
                (55, 50, 60),
                (90, 85, 100),
                (110, 105, 120),
                (255, 140, 30),
                (255, 180, 50),
                (255, 210, 80),
            ]

        for _ in range(qtd):
            px = x + random.uniform(-w * 0.4, w * 0.4)
            py = y + random.uniform(-h * 0.4, h * 0.4)
            vx = random.uniform(-1.2, 1.2)
            vy = random.uniform(-1.0, 0.4)
            cor = random.choice(paleta)
            tamanho = random.choice([2, 3])
            tempo_vida = random.randint(18, 26)
            self.particulas.append(
                Particula(
                    px,
                    py,
                    vx,
                    vy,
                    cor=cor,
                    tamanho=tamanho,
                    tempo_vida=tempo_vida,
                    gravidade=-0.04,
                )
            )

    def adicionar_numero_dano(
        self,
        x: float,
        y: float,
        valor: int,
        cor: tuple[int, int, int] = (255, 220, 80),
        texto: str | None = None,
        critico: bool = False,
    ) -> None:
        px = x + random.uniform(-4, 4) - 4
        py = y - 4
        self.numeros_dano.append(NumeroDano(px, py, valor, cor=cor, texto=texto, critico=critico))

    def criar_portal_spawn(self, x: float, y: float, duracao: int = 24) -> None:
        """Invoca uma fenda dimensional 8-bit onde o inimigo materializa."""
        self.portais_spawn.append(PortalSpawnInimigo(x, y, duracao=duracao))

    def criar_arco_corte(
        self,
        x: float,
        y: float,
        dir_x: float,
        dir_y: float,
        raio: float = 24.0,
        cor: tuple[int, int, int] = (255, 235, 120),
        espessura: int = 2,
    ) -> None:
        """Registra um arco de corte vetorial leve para o rastro de golpe do jogador."""
        self.arcos_corte.append(ArcoCorte(x, y, dir_x, dir_y, raio=raio, cor=cor, espessura=espessura))

    def criar_drop(self, x: float, y: float, tipo: str) -> None:
        """Cria um drop de combate na posição indicada."""
        self.drops.append(ItemDrop(x, y, tipo))

    def limpar_drops(self) -> None:
        """Limpa todos os drops ativos ao reiniciar ou trocar de dimensão."""
        self.drops.clear()

    @property
    def pegadas(self) -> list[Pegada]:
        """Retorna as pegadas atualmente ativas no ring-buffer fixo."""
        return [p for p in self._pegadas_pool if p.ativa]

    def adicionar_pegada(
        self,
        x: float,
        y: float,
        cor: tuple[int, int, int] | None = None,
        formato: str | None = None,
        tipo: str = "poeira",
    ) -> None:
        """Adiciona uma marca de pegada no ring-buffer fixo alternando pé esquerdo e direito."""
        self.lado_passo = -self.lado_passo
        slot = self._pegadas_pool[self._pegadas_cursor]
        slot.configurar(x, y, cor=cor, formato=formato, tipo=tipo, lado=self.lado_passo)
        self._pegadas_cursor = (self._pegadas_cursor + 1) % MAX_PEGADAS

    def limpar_pegadas(self) -> None:
        """Descarta marcas de passos e batalha no piso na transição de fases."""
        for peg in self._pegadas_pool:
            peg.ativa = False
        self._pegadas_cursor = 0
        self.marcas_chao.clear()

    def registrar_marca_chao(
        self,
        x: float,
        y: float,
        tipo: str = "rachadura",
        nx: float = 1.0,
        ny: float = 0.0,
        raio: int = 12,
    ) -> None:
        """Registra marca de batalha no piso respeitando ring-buffer máximo de 24 itens."""
        if len(self.marcas_chao) >= 24:
            self.marcas_chao.pop(0)
        self.marcas_chao.append(MarcaChao(x, y, tipo=tipo, nx=nx, ny=ny, raio=raio))

    def criar_onda_choque(
        self,
        x: float,
        y: float,
        raio_max: float = 75.0,
        velocidade: float = 2.4,
        largura_anel: int = 2,
        cor: tuple[int, int, int] = (0, 230, 255),
        duracao: int | None = None,
        **kwargs: Any,
    ) -> None:
        """Dispara uma onda de choque expansiva circular em 360 graus com cálculo resiliente de velocidade."""
        r_max = float(raio_max)
        if duracao is not None and duracao > 0:
            velocidade = max(0.5, r_max / float(duracao))
        self.ondas_choque.append(
            OndaChoque(x, y, raio_max=r_max, velocidade=velocidade, largura_anel=largura_anel, cor=cor)
        )

    def disparar_flash_ko(self, alpha_inicial: float = 230.0) -> None:
        """Ativa flash de tela dramático estilo K.O. de jogo de luta/arcade."""
        self.flash_ko_alpha = float(alpha_inicial)

    def criar_faiscas_portal_estranho(self, cx: float, cy: float, raio: float = 22.0, qtd: int = 3) -> None:
        """Dispara centelhas místicas giratórias e incandescentes nas bordas do Portal do Dr. Estranho."""
        cores_faisca = [
            (255, 140, 20),
            (255, 190, 40),
            (255, 230, 80),
            (255, 255, 160),
            (240, 90, 10),
        ]
        for _ in range(qtd):
            ang = random.uniform(0, 2 * math.pi)
            dist = raio + random.uniform(-2.5, 3.5)
            px = cx + math.cos(ang) * dist
            py = cy + math.sin(ang) * dist
            # Velocidade tangencial e levemente ejetada para fora
            v_tang = ang + math.pi / 2.0 + random.uniform(-0.3, 0.3)
            vel_mag = random.uniform(1.2, 2.5)
            vx = math.cos(v_tang) * vel_mag + math.cos(ang) * 0.4
            vy = math.sin(v_tang) * vel_mag + math.sin(ang) * 0.4 - 0.2
            cor = random.choice(cores_faisca)
            self.particulas.append(
                Particula(px, py, vx, vy, cor, tamanho=random.randint(1, 2), tempo_vida=random.randint(8, 16), gravidade=0.02)
            )

    def criar_choque_cerca(self, x: float, y: float, qtd: int = 6) -> None:
        """Gera fagulhas elétricas azuis e brancas de alta voltagem ao tocar nas cercas do Jurassic Park."""
        cores_eletricas = [
            (100, 210, 255),
            (180, 240, 255),
            (255, 255, 255),
            (80, 160, 255),
        ]
        for _ in range(qtd):
            ang = random.uniform(0, 2 * math.pi)
            vel = random.uniform(1.5, 3.2)
            vx = math.cos(ang) * vel
            vy = math.sin(ang) * vel
            cor = random.choice(cores_eletricas)
            self.particulas.append(
                Particula(x, y, vx, vy, cor, tamanho=random.randint(1, 2), tempo_vida=random.randint(6, 12), gravidade=0.01)
            )

    def criar_brasas_fogueira(self, x: float, y: float, qtd: int = 2) -> None:
        """Gera brasas incandescentes subindo suavemente da fogueira na Fase de Halloween."""
        for _ in range(qtd):
            px = x + random.uniform(-6, 6)
            py = y + random.uniform(-3, 3)
            vx = random.uniform(-0.4, 0.4)
            vy = random.uniform(-1.2, -0.5)
            cor = random.choice([(255, 120, 20), (255, 180, 40), (240, 60, 20)])
            self.particulas.append(
                Particula(px, py, vx, vy, cor, tamanho=random.randint(1, 2), tempo_vida=random.randint(14, 26), gravidade=-0.02)
            )

    def limpar_boss_efeitos(self) -> None:
        """Limpa ondas de choque, marcas de piso, flashes e detritos ao reiniciar ou transicionar."""
        self.ondas_choque.clear()
        self.arcos_corte.clear()
        self.detritos.clear()
        self.marcas_chao.clear()
        self.flash_ko_alpha = 0.0

    def atualizar(self) -> None:
        self.screenshake.atualizar()
        self.afterimages.atualizar()
        for p in self.particulas:
            p.atualizar()
        self.particulas = [p for p in self.particulas if p.ativa]

        for det in self.detritos:
            det.atualizar()
        self.detritos = [det for det in self.detritos if det.ativa]

        for pt in self.portais_spawn:
            pt.atualizar()
        self.portais_spawn = [pt for pt in self.portais_spawn if pt.ativo]

        for oc in self.ondas_choque:
            oc.atualizar()
        self.ondas_choque = [oc for oc in self.ondas_choque if oc.ativa]

        for ac in self.arcos_corte:
            ac.atualizar()
        self.arcos_corte = [ac for ac in self.arcos_corte if ac.ativa]

        for pf in self.poeira_frenagem:
            pf.atualizar()
        self.poeira_frenagem = [pf for pf in self.poeira_frenagem if pf.ativa]

        if self.flash_ko_alpha > 0:
            self.flash_ko_alpha = max(0.0, self.flash_ko_alpha - 10.0)

        for d in self.drops:
            d.atualizar()
        self.drops = [d for d in self.drops if d.ativo]

        for peg in self._pegadas_pool:
            if peg.ativa:
                peg.atualizar()

        for mc in self.marcas_chao:
            mc.atualizar()
        self.marcas_chao = [mc for mc in self.marcas_chao if mc.ativa]

        for nd in self.numeros_dano:
            nd.atualizar()
        self.numeros_dano = [nd for nd in self.numeros_dano if nd.ativa]
        self.clima.atualizar()
        self.transicao.atualizar()

    def desenhar_pegadas(self, surface: pygame.Surface) -> None:
        """Desenha marcas táticas de combate e terreno no chão (abaixo dos personagens)."""
        for mc in self.marcas_chao:
            mc.desenhar(surface)
        for peg in self._pegadas_pool:
            if peg.ativa:
                peg.desenhar(surface)

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        self.clima.desenhar(surface)
        for pt in self.portais_spawn:
            pt.desenhar(surface)
        self.afterimages.desenhar(surface)
        for d in self.drops:
            d.desenhar(surface)
        for oc in self.ondas_choque:
            oc.desenhar(surface)
        for ac in self.arcos_corte:
            ac.desenhar(surface)
        for det in self.detritos:
            det.desenhar(surface)
        for pf in self.poeira_frenagem:
            pf.desenhar(surface)
        for p in self.particulas:
            p.desenhar(surface)
        for nd in self.numeros_dano:
            nd.desenhar(surface, fonte)
        if self.flash_ko_alpha > 0:
            flash_surf = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            flash_surf.fill((255, 255, 255, int(min(255, self.flash_ko_alpha))))
            surface.blit(flash_surf, (0, 0))
        self.transicao.desenhar(surface)


class PortalSpawnInimigo:
    """Efeito retrô de vórtice dimensional por onde os inimigos entram na cena."""
    def __init__(self, x: float, y: float, duracao: int = 24) -> None:
        self.x = float(x)
        self.y = float(y)
        self.duracao = duracao
        self.timer = duracao
        self.ativo = True

    def atualizar(self) -> None:
        if self.timer > 0:
            self.timer -= 1
        else:
            self.ativo = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativo:
            return
        prog = 1.0 - (self.timer / max(1, self.duracao))
        w_fenda = max(2, int(4 + 8 * math.sin(prog * math.pi)))
        h_fenda = max(4, int(8 + 18 * math.sin(prog * math.pi)))
        cor_portal = (0, 230, 255) if (self.timer // 3) % 2 == 0 else (255, 80, 240)
        ret_portal = pygame.Rect(round(self.x - w_fenda // 2), round(self.y - h_fenda // 2), w_fenda, h_fenda)
        pygame.draw.ellipse(surface, cor_portal, ret_portal)
        if w_fenda > 4 and h_fenda > 8:
            ret_centro = pygame.Rect(round(self.x - w_fenda // 4), round(self.y - h_fenda // 4), max(2, w_fenda // 2), max(4, h_fenda // 2))
            pygame.draw.ellipse(surface, (255, 255, 255), ret_centro)


class ProjetilInimigo:
    """Projétil disparado por inimigos atiradores ou pelo chefe."""
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        dano: int = 15,
        cor: tuple[int, int, int] = (255, 60, 60),
        raio: int = 3,
        tempo_vida: int = 120,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.dano = dano
        if isinstance(cor, (tuple, list)):
            self.cor = tuple(max(0, min(255, int(round(c)))) for c in cor[:4])
        else:
            self.cor = cor
        self.raio = raio
        self.tempo_vida = tempo_vida
        self.ativo = True
        self.refletido: bool = False
        self.rect = pygame.Rect(round(x) - raio, round(y) - raio, raio * 2, raio * 2)

    def refletir(self, novo_vx: float, novo_vy: float, multiplicador_dano: float = 2.5) -> None:
        """
        Reverte o projétil contra os inimigos:
        - Inverte a facção (refletido = True).
        - Aumenta a velocidade em 1.4x.
        - Multiplica o dano por 2.5x.
        - Muda a coloração para ciano elétrico (0, 240, 255).
        """
        self.refletido = True
        self.vx = float(novo_vx) * 1.4
        self.vy = float(novo_vy) * 1.4
        self.dano = round(self.dano * multiplicador_dano)
        self.cor = (0, 240, 255)
        self.raio = max(self.raio, 4)
        self.tempo_vida = max(self.tempo_vida, 140)

    def atualizar(self, paredes: list[pygame.Rect]) -> None:
        if not self.ativo:
            return
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativo = False
            return

        for p in paredes:
            if self.rect.colliderect(p):
                self.ativo = False
                break

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativo:
            return
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        cx, cy = round(self.x), round(self.y)

        # Sombra 2.5D projetada no piso abaixo do projétil em voo
        sombra = obter_sombra_projetil(max(6, self.raio * 2 + 2), max(3, self.raio + 1))
        surface.blit(sombra, (cx - sombra.get_width() // 2, cy + self.raio + 4))

        # Cauda direcional de cometa oposta ao vetor de deslocamento
        mag = math.hypot(self.vx, self.vy)
        if mag > 0.05:
            nx, ny = self.vx / mag, self.vy / mag
            t1x, t1y = round(self.x - nx * (self.raio + 3.5)), round(self.y - ny * (self.raio + 3.5))
            t2x, t2y = round(self.x - nx * (self.raio + 7.0)), round(self.y - ny * (self.raio + 7.0))
            cor_cauda = tuple(max(0, c // 2) for c in cor_valida[:3]) if isinstance(cor_valida, tuple) else (180, 60, 60)
            pygame.draw.line(surface, cor_cauda, (cx, cy), (t2x, t2y), max(1, self.raio - 1))
            pygame.draw.circle(surface, cor_valida[:3] if isinstance(cor_valida, tuple) else (255, 80, 80), (t1x, t1y), max(1, self.raio - 1))

        # Halo aditivo luminoso cacheado
        cor_rgb = cor_valida[:3] if isinstance(cor_valida, tuple) else (255, 80, 80)
        desenhar_halo_luz(surface, cx, cy, self.raio + 5, cor_rgb, alpha_max=55)

        if self.refletido:
            # Aura externa luminosa ciano de projétil rebatido pelo jogador
            pygame.draw.circle(surface, (0, 200, 255), (cx, cy), self.raio + 2, 1)
        pygame.draw.circle(surface, cor_valida, (cx, cy), self.raio)
        pygame.draw.circle(surface, (255, 255, 255), (cx, cy), max(1, self.raio - 2))


class CardFase:
    """Card retrô translúcido que surge nos primeiros 120 frames da fase anunciando a dimensão."""
    def __init__(self, id_fase: int, nome_fase: str) -> None:
        self.id_fase = id_fase
        self.nome_fase = nome_fase
        self.timer = 120  # ~2 segundos a 60 FPS

    def atualizar(self) -> None:
        if self.timer > 0:
            self.timer -= 1

    @property
    def ativo(self) -> bool:
        return self.timer > 0

    def desenhar(self, surface: pygame.Surface, fonte_pequena: pygame.font.Font, fonte_bold: pygame.font.Font) -> None:
        if not self.ativo:
            return
        # Animação de entrada e saída por opacidade ou deslocamento
        alpha = min(220, self.timer * 4) if self.timer < 55 else min(220, (120 - self.timer) * 8)
        if alpha <= 0:
            return

        w, h = (280, 32) if surface.get_width() >= 640 else (180, 24)
        x = (surface.get_width() - w) // 2
        y = 32 if surface.get_height() >= 360 else 22

        painel = pygame.Surface((w, h), pygame.SRCALPHA)
        painel.fill((10, 14, 22, int(alpha)))
        pygame.draw.rect(painel, (0, 230, 255, int(alpha)), (0, 0, w, h), 1)
        surface.blit(painel, (x, y))

        # Textos do card
        txt_dim = f"DIMENSÃO {self.id_fase:02d}"
        txt_nome = self.nome_fase.upper()

        s_dim = fonte_pequena.render(txt_dim, False, (0, 230, 255))
        s_nome = fonte_bold.render(txt_nome, False, (255, 255, 255))

        surface.blit(s_dim, (x + (w - s_dim.get_width()) // 2, y + 3))
        surface.blit(s_nome, (x + (w - s_nome.get_width()) // 2, y + 14))


class FendaDimensional:
    """Efeito de transição e corte multiversal cósmico com vórtice e distorção 8-bit."""
    def __init__(self) -> None:
        self.ativa = False
        self.progresso = 0
        self.duracao = 32  # frames (~0.53s)

    def iniciar(self) -> None:
        self.ativa = True
        self.progresso = 0

    def atualizar(self) -> None:
        if self.ativa:
            self.progresso += 1
            if self.progresso >= self.duracao:
                self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        t = self.progresso / float(self.duracao)
        envelope = math.sin(t * math.pi)  # 0.0 -> 1.0 -> 0.0

        sw, sh = surface.get_size()
        fenda = pygame.Surface((sw, sh), pygame.SRCALPHA)
        cx, cy = sw // 2, sh // 2

        # 1. Anéis concêntricos do vórtice cósmico (expansão e contração de íris)
        r_max = int(min(cx, cy) * 0.75 * envelope)
        if r_max > 4:
            alfa_anel = max(10, min(180, int(190 * envelope)))
            # Anel externo violeta
            pygame.draw.circle(fenda, (170, 50, 230, alfa_anel // 2), (cx, cy), r_max, max(1, int(4 * envelope)))
            # Anel médio ciano neon
            r_med = int(r_max * 0.65)
            if r_med > 2:
                pygame.draw.circle(fenda, (0, 240, 255, alfa_anel), (cx, cy), r_med, max(1, int(3 * envelope)))
            # Anel interno dourado
            r_int = int(r_max * 0.35)
            if r_int > 1:
                pygame.draw.circle(fenda, (255, 230, 80, min(255, alfa_anel + 40)), (cx, cy), r_int, max(1, int(2 * envelope)))

        # 2. Braços espirais de hiperespaço girando em torno da singularidade
        rot = t * 6.8
        num_bracos = 6
        passos_braco = 5
        alfa_centelha = max(20, min(255, int(230 * envelope)))
        for b in range(num_bracos):
            ang_base = rot + b * (math.pi * 2.0 / num_bracos)
            for p in range(1, passos_braco + 1):
                dist = p * ((min(sw, sh) * 0.1) * envelope)
                ang_curva = ang_base + p * 0.38
                px = round(cx + math.cos(ang_curva) * dist)
                py = round(cy + math.sin(ang_curva) * dist)
                if 0 <= px < sw and 0 <= py < sh:
                    cor_p = (0, 240, 255, alfa_centelha) if p % 2 == 0 else (255, 220, 100, alfa_centelha)
                    fenda.set_at((px, py), cor_p)
                    if p >= 3:
                        fenda.set_at((min(sw - 1, px + 1), py), cor_p)

        # 3. Feixe horizontal de abertura multiversal (fenda laser)
        largura_corte = max(4, min(sw, int(sw * (1.0 - abs(t - 0.5) * 1.6))))
        espessura = max(2, int(20 * envelope))
        alfa_feixe = max(0, min(220, int(230 * envelope)))
        alfa_centro = max(0, min(255, int(255 * envelope)))
        cor_feixe = (0, 230, 255, alfa_feixe)
        cor_centro = (255, 255, 255, alfa_centro)

        pygame.draw.rect(
            fenda,
            cor_feixe,
            (cx - largura_corte // 2, cy - espessura // 2, largura_corte, espessura),
        )
        pygame.draw.rect(
            fenda,
            cor_centro,
            (cx - largura_corte // 2, cy - max(1, espessura // 4), largura_corte, max(2, espessura // 2)),
        )

        # 4. Flash da singularidade central no ápice da dobra espacial
        if 0.35 <= t <= 0.65:
            tam_flash = int(14 * envelope)
            if tam_flash > 0:
                pygame.draw.rect(fenda, (255, 255, 255, 240), (cx - tam_flash, cy - 1, tam_flash * 2, 3))
                pygame.draw.rect(fenda, (255, 255, 255, 240), (cx - 1, cy - tam_flash, 3, tam_flash * 2))
                pygame.draw.circle(fenda, (255, 255, 220, 255), (cx, cy), max(2, tam_flash // 2))

        surface.blit(fenda, (0, 0))


class ParticulaClima:
    """Partícula procedural individual para atmosfera e clima das dimensões."""
    def __init__(self, x: float, y: float, tipo: str) -> None:
        self.x = float(x)
        self.y = float(y)
        self.tipo = tipo
        self.fase_seno = random.uniform(0, 2 * math.pi)
        if tipo == "esporos":
            self.vx = random.uniform(-0.15, 0.15)
            self.vy = random.uniform(-0.35, -0.15)
            self.cor = random.choice([(140, 190, 80), (180, 220, 100), (90, 150, 70)])
            self.tam = 1
        elif tipo == "neve":
            self.vx = random.uniform(-0.3, 0.3)
            self.vy = random.uniform(0.4, 0.9)
            self.cor = (230, 240, 255)
            self.tam = random.choice([1, 2])
        elif tipo == "redstone":
            self.vx = random.uniform(-0.2, 0.2)
            self.vy = random.uniform(-0.4, -0.1)
            self.cor = random.choice([(220, 50, 40), (255, 80, 70), (120, 120, 130)])
            self.tam = 1
        elif tipo == "estatica":
            self.vx = random.uniform(-2.5, 2.5)
            self.vy = random.uniform(-0.15, 0.15)
            self.cor = random.choice([(180, 200, 220), (110, 130, 160), (220, 240, 255)])
            self.tam = 2
        elif tipo == "vento":
            self.vx = random.uniform(2.5, 4.5)
            self.vy = random.uniform(-0.1, 0.1)
            self.cor = (200, 240, 255)
            self.tam = random.choice([3, 5])
        elif tipo == "chitauri":
            self.vx = random.uniform(-0.3, 0.3)
            self.vy = random.uniform(-0.5, -0.2)
            self.cor = random.choice([(180, 80, 255), (0, 220, 255), (255, 140, 255)])
            self.tam = random.choice([1, 2])
        elif tipo == "chuva_slasher":
            self.vx = 0.9
            self.vy = random.uniform(3.2, 4.8)
            self.cor = (130, 160, 210)
            self.tam = random.choice([3, 5])
        elif tipo == "fumaca":
            self.vx = random.uniform(-0.2, 0.2)
            self.vy = random.uniform(-0.35, -0.12)
            self.cor = random.choice([(60, 55, 65), (80, 75, 85), (105, 100, 110)])
            self.tam = random.choice([2, 3])
        elif tipo == "brinquedos":
            self.vx = random.uniform(-0.3, 0.3)
            self.vy = random.uniform(0.3, 0.65)
            self.cor = random.choice([(255, 215, 0), (255, 80, 80), (60, 200, 255), (80, 220, 80)])
            self.tam = random.choice([1, 2])
        elif tipo in ("chuva", "selva"):
            self.vx = 0.5
            self.vy = random.uniform(2.8, 4.2)
            self.cor = (150, 195, 230)
            self.tam = random.choice([2, 4])
        elif tipo == "cosmico":
            self.vx = random.uniform(-0.4, 0.4)
            self.vy = random.uniform(-0.6, -0.2)
            self.cor = random.choice([(200, 60, 255), (0, 230, 255), (255, 70, 120), (255, 215, 80)])
            self.tam = random.choice([1, 2])
        else:
            self.vx = random.uniform(-0.2, 0.2)
            self.vy = random.uniform(-0.25, 0.25)
            self.cor = (160, 160, 170)
            self.tam = 1

    def atualizar(self) -> None:
        self.fase_seno += 0.05
        max_w, max_h = 640, 360
        if self.tipo in ("esporos", "redstone", "chitauri", "fumaca"):
            self.x += self.vx + math.sin(self.fase_seno) * 0.25
            self.y += self.vy
            if self.y < -5:
                self.y = max_h + 5
                self.x = random.uniform(0, max_w)
        elif self.tipo == "neve":
            self.x += self.vx + math.sin(self.fase_seno) * 0.3
            self.y += self.vy
            if self.y > max_h + 5:
                self.y = -5
                self.x = random.uniform(0, max_w)
        elif self.tipo == "estatica":
            self.x += self.vx
            self.y += self.vy
            if self.x < 0 or self.x > max_w or self.y < 0 or self.y > max_h:
                self.x = random.uniform(0, max_w)
                self.y = random.uniform(0, max_h)
        elif self.tipo == "vento":
            self.x += self.vx
            self.y += self.vy
            if self.x > max_w + 10:
                self.x = -20
                self.y = random.uniform(0, max_h)
        elif self.tipo in ("chuva", "chuva_slasher", "selva"):
            self.x += self.vx
            self.y += self.vy
            if self.y > max_h + 5 or self.x > max_w + 5:
                self.y = random.uniform(-20, -5)
                self.x = random.uniform(-20, max_w - 10)
        elif self.tipo == "brinquedos":
            self.x += self.vx + math.sin(self.fase_seno) * 0.4
            self.y += self.vy
            if self.y > max_h + 5:
                self.y = -5
                self.x = random.uniform(0, max_w)
        elif self.tipo == "cosmico":
            self.x += self.vx + math.sin(self.fase_seno) * 0.35
            self.y += self.vy
            if self.y < -5:
                self.y = max_h + 5
                self.x = random.uniform(0, max_w)
        else:
            self.x += self.vx
            self.y += self.vy
            if self.y < 0 or self.y > max_h or self.x < 0 or self.x > max_w:
                self.x = random.uniform(0, max_w)
                self.y = random.uniform(0, max_h)

    def desenhar(self, surface: pygame.Surface) -> None:
        rx = round(self.x)
        ry = round(self.y)
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        if self.tipo in ("chuva", "chuva_slasher", "selva"):
            pygame.draw.line(surface, cor_valida, (rx, ry), (rx - 1, ry - self.tam), 1)
        elif self.tipo in ("vento", "estatica"):
            pygame.draw.line(surface, cor_valida, (rx, ry), (rx - self.tam, ry), 1)
        else:
            pygame.draw.rect(surface, cor_valida, (rx, ry, self.tam, self.tam))


class SistemaClima:
    """Gerencia partículas ambientais imersivas para 100% das 11 dimensões."""
    def __init__(self) -> None:
        self.tipo_atual: str = "nenhum"
        self.particulas: list[ParticulaClima] = []
        self.relampago_timer: int = 0
        self._surf_relampago: pygame.Surface = pygame.Surface((640, 360), pygame.SRCALPHA)

    @property
    def tipo_clima(self) -> str:
        return self.tipo_atual

    def configurar_para_fase(self, id_fase: int, largura: int = 640, altura: int = 360) -> None:
        mapa_fase = {
            1: ("esporos", 36),        # The Last of Us
            2: ("neve", 40),           # God of War
            3: ("redstone", 30),       # Minecraft
            4: ("estatica", 28),       # Five Nights at Freddy's
            5: ("vento", 24),          # Sonic
            6: ("chitauri", 32),       # Vingadores
            7: ("chuva_slasher", 50),  # Pânico / Halloween
            8: ("fumaca", 30),         # Clube da Luta
            9: ("brinquedos", 32),     # Toy Story
            10: ("chuva", 50),         # Jurassic Park (chuva tropical com relâmpago)
            11: ("cosmico", 42),       # Final Boss / Multiverso
        }
        config = mapa_fase.get(id_fase)
        if config:
            tipo, qtd = config
            self.tipo_atual = tipo
            self.particulas = [ParticulaClima(random.uniform(0, largura), random.uniform(0, altura), tipo) for _ in range(qtd)]
        else:
            self.tipo_atual = "nenhum"
            self.particulas.clear()

    def atualizar(self) -> None:
        if self.tipo_atual == "nenhum":
            return
        for p in self.particulas:
            p.atualizar()
        # Efeito de relâmpago nas tempestades de slasher e jurássico
        if self.tipo_atual in ("chuva", "chuva_slasher", "selva"):
            if self.relampago_timer > 0:
                self.relampago_timer -= 1
            elif random.random() < 0.0035:
                self.relampago_timer = 2

    def desenhar(self, surface: pygame.Surface) -> None:
        if self.tipo_atual == "nenhum":
            return
        for p in self.particulas:
            p.desenhar(surface)
        if self.relampago_timer > 0:
            tam = surface.get_size()
            if self._surf_relampago.get_size() != tam:
                self._surf_relampago = pygame.Surface(tam, pygame.SRCALPHA)
            self._surf_relampago.fill((255, 255, 255, 60))
            surface.blit(self._surf_relampago, (0, 0))


class TransicaoRetro:
    """
    Sistema de transição de tela clássico estilo 8-bit / 16-bit (Game Boy / NES):
    - Modo 'iris': Círculo fechando ou abrindo focado no protagonista (ou centro da tela).
    - Modo 'fade': Esmaecimento suave em preto.
    """
    def __init__(self) -> None:
        self.ativa: bool = False
        self.modo: str = "iris"
        self.direcao: str = "abrir"
        self.progresso: float = 1.0
        self.velocidade: float = 0.05
        self.centro: tuple[int, int] = (320, 180)
        self._surf_mascara: pygame.Surface = pygame.Surface((640, 360), pygame.SRCALPHA)

    def iniciar(
        self,
        direcao: str = "abrir",
        modo: str = "iris",
        centro: tuple[int, int] | None = None,
        velocidade: float = 0.055,
    ) -> None:
        self.ativa = True
        self.direcao = direcao
        self.modo = modo
        self.centro = (int(centro[0]), int(centro[1])) if centro is not None else (320, 180)
        self.velocidade = max(0.01, velocidade)
        self.progresso = 0.0

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.progresso += self.velocidade
        if self.progresso >= 1.0:
            self.progresso = 1.0
            if self.direcao == "abrir":
                self.ativa = False

    def desenhar(self, surface: pygame.Surface) -> None:
        if not self.ativa:
            return
        w, h = surface.get_size()
        if self._surf_mascara.get_size() != (w, h):
            self._surf_mascara = pygame.Surface((w, h), pygame.SRCALPHA)

        if self.modo == "iris":
            cx, cy = self.centro
            raio_max = math.hypot(max(cx, w - cx), max(cy, h - cy))
            if self.direcao == "abrir":
                raio = raio_max * min(1.0, max(0.0, self.progresso))
            else:
                raio = raio_max * (1.0 - min(1.0, max(0.0, self.progresso)))

            self._surf_mascara.fill((0, 0, 0, 255))
            if raio > 0:
                pygame.draw.circle(self._surf_mascara, (0, 0, 0, 0), (cx, cy), round(raio))
            surface.blit(self._surf_mascara, (0, 0))
        elif self.modo == "fade":
            alpha = int(255 * (1.0 - self.progresso if self.direcao == "abrir" else self.progresso))
            if alpha > 0:
                self._surf_mascara.fill((0, 0, 0, min(255, max(0, alpha))))
                surface.blit(self._surf_mascara, (0, 0))


