"""
Módulo de Efeitos Visuais & Game Feel para McLovin: Multiverso 8-Bit.
Gerencia partículas 8-bit, números de dano flutuantes e screenshake suave
na resolução lógica interna de 320x180.
"""

from __future__ import annotations
import math
import random
import pygame


class Particula:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        cor: tuple[int, int, int],
        tamanho: int = 2,
        tempo_vida: int = 15,
        gravidade: float = 0.05,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.vx = float(vx)
        self.vy = float(vy)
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
        tam = self.tamanho if self.tempo_vida > self.vida_max // 2 else max(1, self.tamanho - 1)
        rect = pygame.Rect(round(self.x) - tam // 2, round(self.y) - tam // 2, tam, tam)
        pygame.draw.rect(surface, self.cor, rect)


class NumeroDano:
    def __init__(
        self,
        x: float,
        y: float,
        valor: int,
        cor: tuple[int, int, int] = (255, 230, 80),
        tempo_vida: int = 24,
    ) -> None:
        self.x = float(x)
        self.y = float(y)
        self.valor = valor
        self.cor = cor
        self.tempo_vida = tempo_vida
        self.vida_max = tempo_vida
        self.vy = -0.55  # Sobe suavemente
        self.ativa = True

    def atualizar(self) -> None:
        if not self.ativa:
            return
        self.y += self.vy
        self.tempo_vida -= 1
        if self.tempo_vida <= 0:
            self.ativa = False

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        if not self.ativa:
            return
        texto = f"{self.valor}"
        # Sombra 8-bit
        sombra = fonte.render(texto, False, (10, 10, 15))
        surface.blit(sombra, (round(self.x) + 1, round(self.y) + 1))
        # Texto principal
        img = fonte.render(texto, False, self.cor)
        surface.blit(img, (round(self.x), round(self.y)))


class GerenciadorScreenshake:
    def __init__(self) -> None:
        self.intensidade: float = 0.0
        self.duracao: int = 0
        self.offset_x: int = 0
        self.offset_y: int = 0

    def tremer(self, intensidade: float = 2.0, duracao: int = 5) -> None:
        """Inicia screenshake suave (intensidade em pixels, duração em frames)."""
        self.intensidade = max(self.intensidade, intensidade)
        self.duracao = max(self.duracao, duracao)

    def atualizar(self) -> None:
        if self.duracao > 0:
            self.duracao -= 1
            # Gera deslocamento aleatório suave de até 'intensidade' pixels
            dx = round((random.random() * 2.0 - 1.0) * self.intensidade)
            dy = round((random.random() * 2.0 - 1.0) * self.intensidade)
            self.offset_x = dx
            self.offset_y = dy
            self.intensidade = max(0.0, self.intensidade * 0.8)
        else:
            self.offset_x = 0
            self.offset_y = 0
            self.intensidade = 0.0


class GerenciadorEfeitos:
    def __init__(self) -> None:
        self.particulas: list[Particula] = []
        self.numeros_dano: list[NumeroDano] = []
        self.screenshake = GerenciadorScreenshake()

    def criar_faíscas_impacto(
        self,
        x: float,
        y: float,
        qtd: int = 5,
        cor_base: tuple[int, int, int] = (255, 215, 60),
    ) -> None:
        """Gera faíscas ao golpear inimigos."""
        for _ in range(qtd):
            angulo = random.uniform(0, 2 * math.pi)
            vel = random.uniform(0.6, 1.8)
            vx = math.cos(angulo) * vel
            vy = math.sin(angulo) * vel - 0.4
            variacao_cor = (
                min(255, cor_base[0] + random.randint(-20, 20)),
                min(255, max(0, cor_base[1] + random.randint(-30, 20))),
                min(255, max(0, cor_base[2] + random.randint(-40, 20))),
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

    def adicionar_numero_dano(
        self,
        x: float,
        y: float,
        valor: int,
        cor: tuple[int, int, int] = (255, 220, 80),
    ) -> None:
        # Leve dispersão horizontal para números não se sobreporem
        px = x + random.uniform(-4, 4) - 4
        py = y - 4
        self.numeros_dano.append(NumeroDano(px, py, valor, cor=cor))

    def atualizar(self) -> None:
        self.screenshake.atualizar()
        for p in self.particulas:
            p.atualizar()
        self.particulas = [p for p in self.particulas if p.ativa]

        for nd in self.numeros_dano:
            nd.atualizar()
        self.numeros_dano = [nd for nd in self.numeros_dano if nd.ativa]

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        for p in self.particulas:
            p.desenhar(surface)
        for nd in self.numeros_dano:
            nd.desenhar(surface, fonte)
