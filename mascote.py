"""
Sistema de Mascotes para McLovin: Multiverso 8-Bit.
Mascotes dão suporte passivo (bônus ou ataque automático fraco).
Máximo de 4 mascotes ativos simultaneamente.
"""

from __future__ import annotations
import math
import pygame

MASCOTES_CONFIG = {
    "Mascote do Freddy": {
        "cor": (139, 69, 19),      # Marrom Freddy
        "cor_detalhe": (0, 0, 0),  # Cartola preta
        "tipo": "ataque_distancia",
        "sprite": "assets/sprites/pet_freddy.png",
    },
    "Mascote do Tails": {
        "cor": (255, 165, 0),      # Laranja Tails
        "cor_detalhe": (255, 255, 255),
        "tipo": "velocidade",
        "sprite": "assets/sprites/pet_tails.png",
    },
    "Mascote do Woody": {
        "cor": (218, 165, 32),     # Amarelo/Dourado xerife
        "cor_detalhe": (178, 34, 34), # Lenço vermelho
        "tipo": "cura",
        "sprite": "assets/sprites/pet_woody.png",
    },
    "Mascote de Dinossauro": {
        "cor": (34, 139, 34),      # Verde Dino
        "cor_detalhe": (0, 100, 0),
        "tipo": "mordida",
        "sprite": "assets/sprites/pet_dino.png",
    },
}


class ProjetilMascote:
    def __init__(self, x: float, y: float, vx: float, vy: float, dano: int = 8):
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
        self.dano = dano
        self.ativo = True
        self.tempo_vida = 60  # frames de duração (~1 segundo)
        self.rect = pygame.Rect(round(x) - 4, round(y) - 4, 8, 8)

    def atualizar(self, paredes: list[pygame.Rect]) -> None:
        if not self.ativo:
            return
        self.x += self.vx
        self.y += self.vy
        self.rect.center = (round(self.x), round(self.y))
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativo = False

        for p in paredes:
            if self.rect.colliderect(p):
                self.ativo = False
                break

    def desenhar(self, surface: pygame.Surface) -> None:
        if self.ativo:
            cx, cy = round(self.x), round(self.y)
            try:
                from efeitos import desenhar_halo_luz, obter_sombra_projetil

                sombra = obter_sombra_projetil(8, 4)
                surface.blit(sombra, (cx - sombra.get_width() // 2, cy + 7))

                mag = math.hypot(self.vx, self.vy)
                if mag > 0.05:
                    nx, ny = self.vx / mag, self.vy / mag
                    tx, ty = round(self.x - nx * 7.5), round(self.y - ny * 7.5)
                    pygame.draw.line(surface, (215, 160, 25), (cx, cy), (tx, ty), 2)
                    pygame.draw.circle(surface, (255, 225, 90), (round(self.x - nx * 4.0), round(self.y - ny * 4.0)), 2)

                desenhar_halo_luz(surface, cx, cy, 8, (255, 200, 40), alpha_max=50)
            except Exception:
                pass
            pygame.draw.rect(surface, (255, 215, 0), self.rect)
            pygame.draw.rect(surface, (255, 255, 255), self.rect.inflate(-4, -4))


class Mascote:
    _sombra_padrao: pygame.Surface | None = None

    @classmethod
    def _obter_sombra_cache(cls) -> pygame.Surface:
        if cls._sombra_padrao is None:
            cls._sombra_padrao = pygame.Surface((16, 6), pygame.SRCALPHA)
            pygame.draw.ellipse(cls._sombra_padrao, (0, 0, 0, 95), (0, 0, 16, 6))
        return cls._sombra_padrao

    def __init__(self, nome: str, x: float = 0, y: float = 0):
        self.nome = nome
        self.config = MASCOTES_CONFIG.get(nome, {
            "cor": (150, 150, 150),
            "cor_detalhe": (200, 200, 200),
            "tipo": "generico"
        })
        self.x = float(x)
        self.y = float(y)
        self.timer_acao = 0
        self.raio_orbita = 32.0
        self.angulo = 0.0
        self.sprite = None
        caminho_sprite = self.config.get("sprite")
        if caminho_sprite:
            try:
                from recursos import carregar_sprite
                self.sprite = carregar_sprite(caminho_sprite, altura=24, contorno=True)
            except Exception:
                self.sprite = None

    def atualizar(self, alvo_x: float, alvo_y: float, indice: int, total: int, inimigos: list, player, paredes: list[pygame.Rect]) -> list[ProjetilMascote]:
        novos_projeteis: list[ProjetilMascote] = []

        # Posicionamento em órbita suave atrás do jogador
        self.angulo += 0.04
        offset_angulo = (2 * math.pi / max(1, total)) * indice + self.angulo
        destino_x = alvo_x + math.cos(offset_angulo) * self.raio_orbita
        destino_y = alvo_y + math.sin(offset_angulo) * self.raio_orbita

        # Interpolação suave para acompanhar o jogador
        self.x += (destino_x - self.x) * 0.15
        self.y += (destino_y - self.y) * 0.15

        self.timer_acao += 1
        tipo = self.config["tipo"]

        # 1. Freddy: Disparo periódico de notas/projéteis em direção ao inimigo mais próximo
        if tipo == "ataque_distancia" and self.timer_acao >= 90:
            self.timer_acao = 0
            inimigo_proximo = self._obter_inimigo_proximo(inimigos, raio_max=240)
            if inimigo_proximo:
                dx = inimigo_proximo.rect.centerx - self.x
                dy = inimigo_proximo.rect.centery - self.y
                dist = math.hypot(dx, dy)
                if dist > 0:
                    vel_proj = 5.0
                    vx = (dx / dist) * vel_proj
                    vy = (dy / dist) * vel_proj
                    novos_projeteis.append(ProjetilMascote(self.x, self.y, vx, vy, dano=8))
                    try:
                        from audio import get_audio
                        get_audio().tocar("pet_freddy")
                    except Exception:
                        pass

        # 2. Tails: Esfera de energia cinética, aceleração de recarga de dash e propulsão
        elif tipo == "velocidade":
            if getattr(player, "dash_cooldown", 0) > 0 and self.timer_acao % 3 == 0:
                try:
                    player.dash_cooldown = max(0, player.dash_cooldown - 1)
                except Exception:
                    pass

            if self.timer_acao >= 75:
                self.timer_acao = 0
                inimigo_proximo = self._obter_inimigo_proximo(inimigos, raio_max=220)
                if inimigo_proximo:
                    dx = inimigo_proximo.rect.centerx - self.x
                    dy = inimigo_proximo.rect.centery - self.y
                    dist = math.hypot(dx, dy)
                    if dist > 0:
                        vel_proj = 6.2
                        vx = (dx / dist) * vel_proj
                        vy = (dy / dist) * vel_proj
                        novos_projeteis.append(ProjetilMascote(self.x, self.y, vx, vy, dano=7))
                if getattr(player, "andando", False) or getattr(player, "movendo", False):
                    try:
                        from audio import get_audio
                        get_audio().tocar("pet_tails")
                    except Exception:
                        pass

        # 3. Woody: Regeneração passiva periódica (1 HP a cada 180 frames / 3s)
        elif tipo == "cura" and self.timer_acao >= 150:
            self.timer_acao = 0
            if player.vida < player.vida_max:
                player.vida = min(player.vida_max, player.vida + 3)
                try:
                    from audio import get_audio
                    get_audio().tocar("pet_woody")
                except Exception:
                    pass

        # 4. Dinossauro: Mordida curta em inimigos muito próximos (raio 64 px) a cada 90 frames
        elif tipo == "mordida" and self.timer_acao >= 90:
            self.timer_acao = 0
            inimigo_proximo = self._obter_inimigo_proximo(inimigos, raio_max=64)
            if inimigo_proximo:
                inimigo_proximo.tomar_dano(12, (inimigo_proximo.rect.centerx - self.x, inimigo_proximo.rect.centery - self.y), paredes)
                try:
                    from audio import get_audio
                    get_audio().tocar("pet_dino")
                except Exception:
                    pass

        return novos_projeteis

    def _obter_inimigo_proximo(self, inimigos: list, raio_max: float):
        melhor = None
        menor_dist = raio_max
        for ini in inimigos:
            if not getattr(ini, "ativo", True):
                continue
            dist = math.hypot(ini.rect.centerx - self.x, ini.rect.centery - self.y)
            if dist < menor_dist:
                menor_dist = dist
                melhor = ini
        return melhor

    def disparar_sincronizado(self, inimigos: list, player=None) -> ProjetilMascote | None:
        """
        Dispara imediatamente uma salva coordenada e fortalecida em direção ao inimigo mais próximo,
        acionada durante a ativação do Supremo ou Esquiva Perfeita do jogador.
        """
        alvo = self._obter_inimigo_proximo(inimigos, raio_max=380.0)
        if alvo is None:
            return None
        dx = alvo.rect.centerx - self.x
        dy = alvo.rect.centery - self.y
        dist = math.hypot(dx, dy)
        if dist <= 0:
            return None
        vel_proj = 6.5
        vx = (dx / dist) * vel_proj
        vy = (dy / dist) * vel_proj
        return ProjetilMascote(self.x, self.y, vx, vy, dano=14)

    @property
    def rect(self) -> pygame.Rect:
        """Retângulo espacial para ordenação de profundidade 2.5D (Y-sorting)."""
        return pygame.Rect(round(self.x) - 8, round(self.y) - 10, 16, 20)

    def desenhar(self, surface: pygame.Surface) -> None:
        # Sombra suave projetada no solo logo abaixo do mascote (efeito 2.5D)
        sombra = self._obter_sombra_cache()
        surface.blit(sombra, (round(self.x) - 8, round(self.y) + 10))

        if self.sprite is not None:
            r_sp = self.sprite.get_rect(center=(round(self.x), round(self.y)))
            surface.blit(self.sprite, r_sp)
        else:
            rect = pygame.Rect(round(self.x) - 6, round(self.y) - 6, 12, 12)
            pygame.draw.rect(surface, self.config["cor"], rect)
            pygame.draw.rect(surface, (0, 0, 0), rect, 1)
            # Detalhe central (olho ou acessório)
            pygame.draw.rect(surface, self.config["cor_detalhe"], (rect.x + 4, rect.y + 2, 4, 4))

