import pygame
import random
import time
from enemy import Enemy, spawnar_na_borda

TOP_HUD_HEIGHT = 50
SIDEBAR_WIDTH = 150
BOTTOM_BAR_HEIGHT = 70

DURACAO_RODADA = 40.0  # segundos pra sobreviver
KILLS_PARA_LIMPAR = 14  # ou zera a "barra de inimigos" derrotando esse tanto antes do tempo acabar
INTERVALO_SPAWN_INICIAL = 1.4

FRASES_FIM = {
    "retro": "McLovin engoliu a ultima moeda igual quem engole a propria mentira.",
    "jurassico": "Sobreviveu aos dinossauros. A parte dificil agora e o segurança da entrada.",
    "apocalipse": "Identidade validada por zumbis. Ainda falta convencer o caixa do mercado.",
    "veneno": "Escapou da teia. A proxima armadilha e o balconista desconfiado.",
}


class Projetil:
    """A 'Batata de Arremesso' citada no documento de design."""

    def __init__(self, x, y, direcao):
        self.x, self.y = x, y
        self.dx, self.dy = direcao.x, direcao.y
        self.velocidade = 480
        self.vivo = True

    def update(self, dt, bounds):
        self.x += self.dx * self.velocidade * dt
        self.y += self.dy * self.velocidade * dt
        min_x, min_y, max_x, max_y = bounds
        if self.x < min_x or self.x > max_x or self.y < min_y or self.y > max_y:
            self.vivo = False

    def rect(self):
        return pygame.Rect(self.x - 5, self.y - 5, 10, 10)

    def draw(self, surf):
        pygame.draw.ellipse(surf, (200, 150, 60), self.rect())


class Arena:
    def __init__(self, largura, altura, tema, numero_rodada):
        self.largura = largura
        self.altura = altura
        self.tema = tema
        self.numero_rodada = numero_rodada

        self.inicio = time.time()
        self.ultimo_spawn = 0.0
        self.intervalo_spawn = INTERVALO_SPAWN_INICIAL

        self.inimigos = []
        self.projeteis = []
        self.fragmentos_coletados = 0
        self.abates = 0

        self.finalizada = False
        self.venceu = False  # False = morreu, True = sobreviveu/limpou

    def bounds_jogador(self):
        return (20, TOP_HUD_HEIGHT + 20, self.largura - SIDEBAR_WIDTH - 20, self.altura - BOTTOM_BAR_HEIGHT - 20)

    def bounds_projetil(self):
        return (0, TOP_HUD_HEIGHT, self.largura - SIDEBAR_WIDTH, self.altura - BOTTOM_BAR_HEIGHT)

    def tempo_restante(self):
        decorrido = time.time() - self.inicio
        return max(0.0, DURACAO_RODADA - decorrido)

    def _tentar_spawn(self):
        agora = time.time()
        if agora - self.ultimo_spawn >= self.intervalo_spawn and len(self.inimigos) < 10:
            x, y = spawnar_na_borda(self.largura - SIDEBAR_WIDTH, self.altura - BOTTOM_BAR_HEIGHT, TOP_HUD_HEIGHT)
            self.inimigos.append(Enemy(x, y, self.tema))
            self.ultimo_spawn = agora
            # a rodada vai ficando mais intensa com o tempo, sem passar de um limite
            self.intervalo_spawn = max(0.5, self.intervalo_spawn * 0.96)

    def atirar(self, player):
        self.projeteis.append(Projetil(player.x, player.y, player.facing))

    def atirar_rajada(self, player):
        for offset in (-0.3, 0.0, 0.3):
            direcao = player.facing.rotate(offset * 57.3)
            self.projeteis.append(Projetil(player.x, player.y, direcao))

    def ataque_em_area(self, player, raio=140):
        for inimigo in self.inimigos:
            dist = ((inimigo.x - player.x) ** 2 + (inimigo.y - player.y) ** 2) ** 0.5
            if dist <= raio:
                inimigo.levar_dano(99)

    def update(self, dt, player):
        if self.finalizada:
            return

        self._tentar_spawn()

        for inimigo in self.inimigos:
            inimigo.mover_em_direcao(player.x, player.y, dt)

        for projetil in self.projeteis:
            projetil.update(dt, self.bounds_projetil())
        self.projeteis = [p for p in self.projeteis if p.vivo]

        # colisao projetil x inimigo
        for projetil in self.projeteis:
            for inimigo in self.inimigos:
                if inimigo.vivo and projetil.rect().colliderect(inimigo.rect()):
                    inimigo.levar_dano(1)
                    projetil.vivo = False
                    break
        self.projeteis = [p for p in self.projeteis if p.vivo]

        # colisao inimigo x jogador
        for inimigo in self.inimigos:
            if inimigo.vivo and inimigo.rect().colliderect(player.rect()):
                player.levar_dano(12 * dt)  # dano continuo enquanto encostado

        mortos = [i for i in self.inimigos if not i.vivo]
        self.abates += len(mortos)
        self.fragmentos_coletados += len(mortos)
        self.inimigos = [i for i in self.inimigos if i.vivo]

        if player.hp <= 0:
            self.finalizada = True
            self.venceu = False
        elif self.abates >= KILLS_PARA_LIMPAR or self.tempo_restante() <= 0:
            self.finalizada = True
            self.venceu = True

    def draw(self, surf, player, fonte, fonte_pequena, mascotes_coletados):
        surf.fill((25, 20, 20))

        # area jogavel
        area_rect = pygame.Rect(0, TOP_HUD_HEIGHT, self.largura - SIDEBAR_WIDTH, self.altura - BOTTOM_BAR_HEIGHT - TOP_HUD_HEIGHT)
        pygame.draw.rect(surf, (35, 30, 30), area_rect)

        for inimigo in self.inimigos:
            inimigo.draw(surf)
        for projetil in self.projeteis:
            projetil.draw(surf)
        player.draw(surf)

        self._draw_topo(surf, fonte, fonte_pequena, player)
        self._draw_sidebar(surf, fonte_pequena, mascotes_coletados)
        self._draw_barra_habilidades(surf, fonte_pequena, player)

    def _draw_topo(self, surf, fonte, fonte_pequena, player):
        pygame.draw.rect(surf, (15, 15, 20), pygame.Rect(0, 0, self.largura, TOP_HUD_HEIGHT))
        rodada_txt = fonte.render(f"Rodada {self.numero_rodada} - {self.tema.upper()}", True, (240, 240, 240))
        surf.blit(rodada_txt, (16, 14))

        # barra de vida do jogador
        barra_fundo = pygame.Rect(16, 34, 160, 10)
        pygame.draw.rect(surf, (60, 20, 20), barra_fundo, border_radius=4)
        largura_vida = int(160 * (player.hp / player.max_hp))
        pygame.draw.rect(surf, (200, 60, 60), pygame.Rect(16, 34, largura_vida, 10), border_radius=4)

        tempo_txt = fonte_pequena.render(f"Tempo: {int(self.tempo_restante())}s", True, (220, 220, 220))
        surf.blit(tempo_txt, (self.largura - SIDEBAR_WIDTH - 210, 16))

        score_txt = fonte_pequena.render(
            f"Fragmentos: {self.fragmentos_coletados}  Abates: {self.abates}/{KILLS_PARA_LIMPAR}",
            True, (220, 220, 220))
        surf.blit(score_txt, (self.largura - SIDEBAR_WIDTH - 210, 32))

    def _draw_sidebar(self, surf, fonte_pequena, mascotes_coletados):
        x0 = self.largura - SIDEBAR_WIDTH
        pygame.draw.rect(surf, (18, 18, 24), pygame.Rect(x0, 0, SIDEBAR_WIDTH, self.altura))
        titulo = fonte_pequena.render("INVENTARIO", True, (200, 200, 200))
        surf.blit(titulo, (x0 + 14, 60))

        temas = ["retro", "jurassico", "apocalipse", "veneno"]
        for i, tema in enumerate(temas):
            slot = pygame.Rect(x0 + 20, 90 + i * 70, 90, 55)
            preenchido = tema in mascotes_coletados
            cor_borda = (240, 210, 90) if preenchido else (70, 70, 80)
            pygame.draw.rect(surf, (30, 30, 38), slot, border_radius=6)
            pygame.draw.rect(surf, cor_borda, slot, width=2, border_radius=6)
            label = fonte_pequena.render(tema[:6], True, cor_borda)
            surf.blit(label, (slot.x + 8, slot.y + slot.height / 2 - 8))

    def _draw_barra_habilidades(self, surf, fonte_pequena, player):
        y0 = self.altura - BOTTOM_BAR_HEIGHT
        pygame.draw.rect(surf, (15, 15, 20), pygame.Rect(0, y0, self.largura - SIDEBAR_WIDTH, BOTTOM_BAR_HEIGHT))

        habilidades = [
            ("ESPACO: Batata", None),
            ("Q: Rajada", "rajada"),
            ("E: Escudo", "escudo"),
        ]
        largura_botao = 170
        for i, (label, chave) in enumerate(habilidades):
            botao = pygame.Rect(20 + i * (largura_botao + 12), y0 + 12, largura_botao, BOTTOM_BAR_HEIGHT - 24)
            pronto = True if chave is None else player.cooldown_pronto(chave)
            cor = (70, 130, 90) if pronto else (70, 70, 70)
            pygame.draw.rect(surf, cor, botao, border_radius=8)
            texto = fonte_pequena.render(label, True, (240, 240, 240))
            surf.blit(texto, (botao.x + 10, botao.y + botao.height / 2 - 8))
