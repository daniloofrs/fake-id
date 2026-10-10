"""
Módulo de Inimigos para o jogo McLovin: Multiverso 8-Bit.
Segue estritamente o contrato definido na Seção 4 de INTERFACES.md (v2).
"""

from __future__ import annotations

import math
import pygame

from recursos import carregar_sprite, silhueta

ALTURA_SPRITE = 22
DISTANCIA_SEPARACAO = 11.0
FORCA_SEPARACAO = 0.6
FORCA_KNOCKBACK = 8.0


class Enemy:
    def __init__(
        self,
        x: float,
        y: float,
        vida: int = 20,
        vel: float = 0.7,
        dano: int = 10,
        tipo: str = "infectado",
        sprite_path: str | None = None,
    ) -> None:
        """
        Inicializa um inimigo com rect 12x14 centrado em (x, y) e parâmetros de combate.
        'sprite_path' é opcional; sem ele (ou se o arquivo faltar) desenha um placeholder.
        """
        self.rect = pygame.Rect(0, 0, 12, 14)
        self.rect.center = (round(x), round(y))
        self.pos_x: float = float(self.rect.centerx)
        self.pos_y: float = float(self.rect.centery)

        self.vida_max: int = vida
        self.vida: int = vida
        self.vel: float = vel
        self.dano: int = dano
        self.tipo: str = tipo
        self.ativo: bool = True
        self.tempo_hit: int = 0
        self.olhando_direita: bool = True

        self.sprite: pygame.Surface | None = carregar_sprite(sprite_path, ALTURA_SPRITE)
        self._sprite_esq: pygame.Surface | None = (
            pygame.transform.flip(self.sprite, True, False) if self.sprite else None
        )
        self._anim_timer: int = 0
        self._sombra = pygame.Surface((12, 4), pygame.SRCALPHA)
        pygame.draw.ellipse(self._sombra, (0, 0, 0, 110), self._sombra.get_rect())

    def _mover_e_colidir(self, dx: float, dy: float, paredes: list[pygame.Rect]) -> None:
        """
        Desloca o inimigo resolvendo colisões com paredes separadamente nos eixos X e Y.
        """
        if dx != 0:
            self.pos_x += dx
            self.rect.centerx = round(self.pos_x)
            for p in paredes:
                if self.rect.colliderect(p):
                    if dx > 0:
                        self.rect.right = p.left
                    else:
                        self.rect.left = p.right
                    self.pos_x = float(self.rect.centerx)

        if dy != 0:
            self.pos_y += dy
            self.rect.centery = round(self.pos_y)
            for p in paredes:
                if self.rect.colliderect(p):
                    if dy > 0:
                        self.rect.bottom = p.top
                    else:
                        self.rect.top = p.bottom
                    self.pos_y = float(self.rect.centery)

    def atualizar(self, alvo_rect: pygame.Rect, paredes: list[pygame.Rect]) -> None:
        """
        Persegue alvo_rect.center com colisão nas paredes. Enquanto tempo_hit > 0
        o inimigo fica atordoado (parado) e o timer é decrementado.
        """
        if not self.ativo:
            return

        if self.tempo_hit > 0:
            self.tempo_hit -= 1
            return

        dx = alvo_rect.centerx - self.pos_x
        dy = alvo_rect.centery - self.pos_y
        dist = math.hypot(dx, dy)
        if dist > 0:
            if abs(dx) > 0.5:
                self.olhando_direita = dx > 0
            self._mover_e_colidir(dx / dist * self.vel, dy / dist * self.vel, paredes)
            self._anim_timer += 1

    def separar(self, outros: list["Enemy"], paredes: list[pygame.Rect]) -> None:
        """Empurra suavemente para longe de inimigos ativos muito próximos (evita empilhar)."""
        if not self.ativo:
            return
        empurrao_x = 0.0
        empurrao_y = 0.0
        for outro in outros:
            if outro is self or not outro.ativo:
                continue
            dx = self.pos_x - outro.pos_x
            dy = self.pos_y - outro.pos_y
            dist = math.hypot(dx, dy)
            if dist >= DISTANCIA_SEPARACAO:
                continue
            if dist == 0:
                # Exatamente sobrepostos: desempata de forma determinística
                dx, dy, dist = (1.0 if id(self) > id(outro) else -1.0), 0.0, 1.0
            intensidade = (DISTANCIA_SEPARACAO - dist) / DISTANCIA_SEPARACAO * FORCA_SEPARACAO
            empurrao_x += dx / dist * intensidade
            empurrao_y += dy / dist * intensidade
        if empurrao_x or empurrao_y:
            self._mover_e_colidir(empurrao_x, empurrao_y, paredes)

    def tomar_dano(self, qtd: int, knockback_vetor: tuple[float, float], paredes: list[pygame.Rect]) -> None:
        """
        Aplica dano ao inimigo, ativa o flash/atordoamento e aplica deslocamento de
        knockback com verificação de colisão com paredes.
        """
        self.vida = max(0, self.vida - qtd)
        self.tempo_hit = 6

        kx, ky = knockback_vetor
        dist = math.hypot(kx, ky)
        if dist > 0:
            self._mover_e_colidir(kx / dist * FORCA_KNOCKBACK, ky / dist * FORCA_KNOCKBACK, paredes)

        if self.vida <= 0:
            self.ativo = False

    def checar_colisao_jogador(self, player_rect: pygame.Rect) -> bool:
        """
        Retorna True se o inimigo estiver ativo e seu rect colidir com o jogador.
        """
        return bool(self.ativo and self.rect.colliderect(player_rect))

    def desenhar(self, surface: pygame.Surface) -> None:
        """
        Renderiza sombra, sprite (ou placeholder), silhueta branca durante tempo_hit
        e uma mini barra de vida quando ferido.
        """
        if not self.ativo:
            return

        surface.blit(self._sombra, self._sombra.get_rect(center=(self.rect.centerx, self.rect.bottom)))

        if self.sprite is not None:
            img = self.sprite if self.olhando_direita else self._sprite_esq
            if self.tempo_hit > 0:
                img = silhueta(img, (255, 255, 255))
            balanco = 1 if (self._anim_timer // 9) % 2 else 0
            destino = img.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 1 - balanco))
            surface.blit(img, destino)
            topo = destino.top
        else:
            self._desenhar_placeholder(surface)
            topo = self.rect.top

        if self.vida < self.vida_max:
            largura = 12
            barra = pygame.Rect(0, 0, largura, 2)
            barra.midbottom = (self.rect.centerx, topo - 1)
            pygame.draw.rect(surface, (40, 10, 10), barra)
            preenchido = max(1, round(largura * self.vida / self.vida_max))
            pygame.draw.rect(surface, (230, 60, 50), (barra.x, barra.y, preenchido, 2))

    def _desenhar_placeholder(self, surface: pygame.Surface) -> None:
        if self.tempo_hit > 0:
            pygame.draw.rect(surface, (255, 255, 255), self.rect)
            return

        # Shadow McLovin: versão sombria com olhos vermelhos brilhantes e aura escura
        if self.tipo == "shadow_mclovin":
            pygame.draw.rect(surface, (25, 20, 35), self.rect)
            pygame.draw.rect(surface, (75, 20, 110), self.rect, 1)
            # Olhos vermelhos brilhantes
            pygame.draw.rect(surface, (255, 30, 60), (self.rect.x + 2, self.rect.y + 3, 2, 2))
            pygame.draw.rect(surface, (255, 30, 60), (self.rect.right - 4, self.rect.y + 3, 2, 2))
            # Jaqueta rasgada sombria
            pygame.draw.rect(surface, (15, 10, 20), (self.rect.x + 1, self.rect.bottom - 4, self.rect.width - 2, 3))
            return

        pygame.draw.rect(surface, (145, 42, 42), self.rect)
        pygame.draw.rect(surface, (90, 25, 25), (self.rect.x, self.rect.bottom - 2, self.rect.width, 2))
        pygame.draw.rect(surface, (245, 215, 45), (self.rect.x + 2, self.rect.y + 3, 2, 2))
        pygame.draw.rect(surface, (245, 215, 45), (self.rect.right - 4, self.rect.y + 3, 2, 2))

