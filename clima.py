"""
clima.py — Sistema de Clima Dinâmico e Atmosfera Viva para Fake ID.
Gerencia partículas atmosféricas leves e efeitos visuais imersivos em resolução 640x360
para cada uma das 11 dimensões, com pool pré-alocado e zero impacto na taxa de 60 FPS.
"""

from __future__ import annotations
import math
import random
import pygame

LARGURA_LOGICA = 640
ALTURA_LOGICA = 360
MAX_PARTICULAS = 55


class ParticulaClima:
    """Partícula individual reutilizável para efeitos atmosféricos."""
    __slots__ = ("x", "y", "vx", "vy", "vida", "vida_max", "raio", "cor", "tipo", "fase_seno", "ativa")

    def __init__(self) -> None:
        self.x: float = 0.0
        self.y: float = 0.0
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.vida: int = 0
        self.vida_max: int = 100
        self.raio: int = 2
        self.cor: tuple[int, int, int] = (255, 255, 255)
        self.tipo: str = "esporo"
        self.fase_seno: float = 0.0
        self.ativa: bool = False


_GRADING_POR_DIMENSAO: dict[int, tuple[int, int, int, int]] = {
    1: (120, 160, 80, 18),   # The Last of Us: verde-oliva fúngico
    2: (180, 95, 45, 16),    # God of War: âmbar/fogo nórdico
    3: (80, 150, 140, 14),   # Minecraft: ciano-esverdeado mineral
    4: (25, 35, 75, 24),     # FNAF: azul noturno sombrio
    5: (60, 175, 230, 12),   # Sonic: azul-céu vibrante
    6: (110, 65, 185, 16),   # Vingadores: violeta cósmico
    7: (35, 50, 105, 26),    # Slasher: azul-frio lunar
    8: (155, 120, 75, 18),   # Clube da Luta: sépia industrial
    9: (235, 195, 95, 12),   # Toy Story: dourado quente
    10: (65, 130, 85, 18),   # Jurassic Park: verde-selva úmido
    11: (140, 55, 180, 18),  # Street Fighter / Multiverso: magenta arcano
}


class SistemaClima:
    """
    Controlador do clima atmosférico e iluminação por dimensão.
    Contém 11 perfis ambientais distintos adaptados às temáticas de Fake ID.
    """

    def __init__(self) -> None:
        self.dimensao_atual: int = 1
        self.habilitado: bool = True
        self.pool: list[ParticulaClima] = [ParticulaClima() for _ in range(MAX_PARTICULAS)]
        self.tick_interno: int = 0
        self.flicker_timer: int = 0
        self.relampago_timer: int = 0
        self.surf_overlay: pygame.Surface = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA), pygame.SRCALPHA)
        self._cache_grading: dict[int, pygame.Surface] = {}
        self.surf_grading: pygame.Surface = self.obter_surf_grading(self.dimensao_atual)

    def obter_surf_grading(self, fase: int) -> pygame.Surface:
        """Retorna superfície 640x360 de color grading pré-gerada e cacheada por dimensão."""
        dim = max(1, min(11, int(fase)))
        surf = self._cache_grading.get(dim)
        if surf is None:
            surf = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA), pygame.SRCALPHA)
            surf.fill(_GRADING_POR_DIMENSAO.get(dim, (0, 0, 0, 0)))
            self._cache_grading[dim] = surf
        return surf

    def iniciar_dimensao(self, dimensao_id: int) -> None:
        """Reinicia o sistema e popula o pool de acordo com a dimensão ativa."""
        self.dimensao_atual = max(1, min(11, dimensao_id))
        self.surf_grading = self.obter_surf_grading(self.dimensao_atual)
        self.flicker_timer = 0
        self.relampago_timer = 0
        self.tick_interno = 0

        # Reinicializa todas as partículas espalhadas pela tela
        for p in self.pool:
            self._resetar_particula(p, espalhar_tela=True)

    def _resetar_particula(self, p: ParticulaClima, espalhar_tela: bool = False) -> None:
        """Configura uma partícula de acordo com o perfil climático da dimensão."""
        dim = self.dimensao_atual
        p.ativa = True
        p.fase_seno = random.uniform(0.0, math.tau)
        p.vida_max = random.randint(80, 220)
        p.vida = random.randint(0, p.vida_max) if espalhar_tela else p.vida_max

        if espalhar_tela:
            p.x = random.uniform(0, LARGURA_LOGICA)
            p.y = random.uniform(0, ALTURA_LOGICA)
        else:
            # Posições de spawn baseadas na direção do clima
            if dim == 1:  # Esporos TLoU sobem suavemente
                p.x = random.uniform(0, LARGURA_LOGICA)
                p.y = ALTURA_LOGICA + random.uniform(2, 20)
            elif dim == 2:  # Brasas GoW sobem da base
                p.x = random.uniform(0, LARGURA_LOGICA)
                p.y = ALTURA_LOGICA + random.uniform(2, 10)
            elif dim == 5:  # Vento e folhas Sonic vêm da direita
                p.x = LARGURA_LOGICA + random.uniform(5, 30)
                p.y = random.uniform(0, ALTURA_LOGICA)
            elif dim == 10:  # Chuva Jurassic Park vem do topo
                p.x = random.uniform(-40, LARGURA_LOGICA)
                p.y = random.uniform(-25, -5)
            else:
                p.x = random.uniform(0, LARGURA_LOGICA)
                p.y = random.uniform(-10, ALTURA_LOGICA + 10)

        # Ajuste de velocidade e cores por dimensão
        if dim == 1:  # The Last of Us: Esporos fúngicos flutuantes
            p.tipo = "esporo"
            p.vx = random.uniform(-0.25, 0.25)
            p.vy = random.uniform(-0.35, -0.75)
            p.raio = random.choice([1, 2, 2, 3])
            p.cor = random.choice([(140, 185, 95), (175, 210, 120), (215, 225, 140)])
        elif dim == 2:  # God of War: Brasas e faíscas vulcânicas
            p.tipo = "brasa"
            p.vx = random.uniform(-0.4, 0.4)
            p.vy = random.uniform(-0.8, -1.8)
            p.raio = random.choice([1, 2, 2])
            p.cor = random.choice([(255, 90, 30), (255, 160, 40), (240, 50, 20)])
        elif dim == 3:  # Minecraft: Poeira cúbica e respingos
            p.tipo = "cubo"
            p.vx = random.uniform(-0.2, 0.2)
            p.vy = random.uniform(0.1, 0.4)
            p.raio = random.choice([2, 3])
            p.cor = random.choice([(130, 130, 140), (160, 150, 140), (255, 120, 20)])
        elif dim == 4:  # FNAF: Poeira estática noturna
            p.tipo = "estatica"
            p.vx = random.uniform(-0.15, 0.15)
            p.vy = random.uniform(-0.15, 0.15)
            p.raio = random.choice([1, 2])
            p.cor = random.choice([(100, 120, 140), (70, 90, 110), (160, 180, 200)])
        elif dim == 5:  # Sonic: Folhas e vento sônico
            p.tipo = "vento"
            p.vx = random.uniform(-3.5, -6.0)
            p.vy = random.uniform(-0.4, 0.4)
            p.raio = random.choice([2, 3])
            p.cor = random.choice([(80, 210, 70), (120, 235, 90), (220, 255, 240)])
        elif dim == 6:  # Vingadores: Fumaça de batalha e energia cósmica
            p.tipo = "energia"
            p.vx = random.uniform(-0.6, 0.6)
            p.vy = random.uniform(-0.5, -1.2)
            p.raio = random.choice([2, 3])
            p.cor = random.choice([(40, 180, 255), (140, 80, 255), (180, 220, 255)])
        elif dim == 7:  # Slasher: Névoa noturna rasteira
            p.tipo = "nevoa"
            p.vx = random.uniform(-0.35, -0.85)
            p.vy = random.uniform(-0.08, 0.08)
            p.raio = random.randint(3, 5)
            p.cor = random.choice([(60, 75, 115), (75, 90, 135), (45, 55, 90)])
            p.y = random.uniform(ALTURA_LOGICA * 0.45, ALTURA_LOGICA)
        elif dim == 8:  # Clube da Luta: Vapor e fumaça
            p.tipo = "vapor"
            p.vx = random.uniform(-0.3, 0.3)
            p.vy = random.uniform(-0.6, -1.3)
            p.raio = random.randint(2, 4)
            p.cor = random.choice([(140, 140, 150), (170, 170, 180), (110, 110, 120)])
        elif dim == 9:  # Toy Story: Poeira mágica dourada
            p.tipo = "magica"
            p.vx = random.uniform(-0.25, 0.25)
            p.vy = random.uniform(-0.15, 0.25)
            p.raio = random.choice([1, 2, 2, 3])
            p.cor = random.choice([(255, 225, 110), (255, 245, 180), (245, 195, 75)])
        elif dim == 10:  # Jurassic Park: Chuva tropical
            p.tipo = "chuva"
            p.vx = random.uniform(1.2, 1.8)
            p.vy = random.uniform(6.0, 8.5)
            p.raio = random.choice([1, 2])
            p.cor = random.choice([(140, 175, 225), (170, 205, 245), (110, 145, 195)])
        else:  # Street Fighter: Hadouken e centelhas místicas
            p.tipo = "hadouken"
            p.vx = random.uniform(-0.9, 0.9)
            p.vy = random.uniform(-0.8, -1.6)
            p.raio = random.choice([2, 3])
            p.cor = random.choice([(0, 230, 255), (255, 220, 60), (255, 90, 120)])

    def atualizar(self, dt: float = 1.0) -> None:
        """Atualiza a física das partículas de clima e eventos estocásticos."""
        if not self.habilitado:
            return

        self.tick_interno += 1
        dim = self.dimensao_atual

        # Evento estocástico: Flicker de FNAF (Fase 4)
        if dim == 4:
            if self.flicker_timer > 0:
                self.flicker_timer -= 1
            elif random.random() < 0.008:
                self.flicker_timer = random.randint(3, 7)

        # Evento estocástico: Relâmpago distante em Slasher (Fase 7)
        if dim == 7:
            if self.relampago_timer > 0:
                self.relampago_timer -= 1
            elif random.random() < 0.003:
                self.relampago_timer = random.randint(2, 5)

        for p in self.pool:
            if not p.ativa:
                self._resetar_particula(p)
                continue

            p.vida -= 1
            if p.vida <= 0:
                self._resetar_particula(p)
                continue

            # Movimento com oscilação orgânica
            if p.tipo == "esporo":
                p.x += p.vx + math.sin(self.tick_interno * 0.04 + p.fase_seno) * 0.35
                p.y += p.vy
            elif p.tipo == "brasa":
                p.x += p.vx + math.sin(self.tick_interno * 0.06 + p.fase_seno) * 0.4
                p.y += p.vy
            elif p.tipo == "chuva":
                p.x += p.vx
                p.y += p.vy
            elif p.tipo == "vento":
                p.x += p.vx
                p.y += p.vy + math.sin(self.tick_interno * 0.05 + p.fase_seno) * 0.3
            else:
                p.x += p.vx
                p.y += p.vy

            # Limites de tela para reciclagem
            if (p.x < -40 or p.x > LARGURA_LOGICA + 40 or
                p.y < -30 or p.y > ALTURA_LOGICA + 30):
                self._resetar_particula(p)

    def desenhar(self, surface: pygame.Surface) -> None:
        """Desenha todas as partículas climáticas e overlays atmosféricos sobre o cenário."""
        if not self.habilitado:
            return

        dim = self.dimensao_atual

        # 1. Desenho das partículas da pool
        for p in self.pool:
            if not p.ativa:
                continue

            progresso = p.vida / max(1, p.vida_max)
            # Efeito fade-in e fade-out suave
            alfa_fator = math.sin(progresso * math.pi)
            if alfa_fator <= 0.05:
                continue

            px, py = int(p.x), int(p.y)
            if not (0 <= px < LARGURA_LOGICA and 0 <= py < ALTURA_LOGICA):
                continue

            if p.tipo == "chuva":
                # Traço diagonal de chuva
                p2x = px - int(p.vx * 1.8)
                p2y = py - int(p.vy * 1.8)
                pygame.draw.line(surface, p.cor, (px, py), (p2x, p2y), 1)
            elif p.tipo == "cubo":
                # Partícula cúbica estilo Minecraft
                tam = max(1, p.raio)
                pygame.draw.rect(surface, p.cor, (px, py, tam, tam))
            elif p.tipo == "nevoa":
                # Névoa com círculos translúcidos
                tam = max(2, int(p.raio * 1.5))
                pygame.draw.circle(surface, p.cor, (px, py), tam)
            else:
                # Partículas circulares bioluminescentes / brasas
                pygame.draw.circle(surface, p.cor, (px, py), p.raio)
                if p.raio >= 2 and (dim == 1 or dim == 2 or dim == 6 or dim == 11):
                    # Ponto central brilhante de glow
                    pygame.draw.circle(surface, (255, 255, 255), (px, py), 1)

        # 2. Overlays atmosféricos contextuais
        if dim == 4 and self.flicker_timer > 0:
            # Flicker da lâmpada de FNAF: escurecimento estroboscópico sutil
            self.surf_overlay.fill((0, 0, 0, 65))
            surface.blit(self.surf_overlay, (0, 0))
        elif dim == 7 and self.relampago_timer > 0:
            # Relâmpago distante de Slasher: flash azul-elétrico suave
            self.surf_overlay.fill((160, 190, 255, 80))
            surface.blit(self.surf_overlay, (0, 0))

        # 3. Color grading temático cacheado por dimensão (zero-alloc)
        surface.blit(self.surf_grading, (0, 0))
