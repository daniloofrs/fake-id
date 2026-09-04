import pygame
import time

PLAYER_SIZE = 26
PLAYER_SPEED = 260  # pixels/segundo
PLAYER_MAX_HP = 100

# cooldowns em segundos
COOLDOWN_ESCUDO = 8.0
DURACAO_ESCUDO = 2.0
COOLDOWN_AREA = 10.0
COOLDOWN_RAJADA = 5.0


class Player:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.hp = PLAYER_MAX_HP
        self.max_hp = PLAYER_MAX_HP
        self.facing = pygame.Vector2(0, -1)  # direção do último movimento (usada pra mirar a batata)
        self.speed_bonus = 1.0  # aumentado por mascotes

        self.invulneravel_ate = 0.0
        self.cooldowns = {"escudo": 0.0, "area": 0.0, "rajada": 0.0}

    def esta_invulneravel(self):
        return time.time() < self.invulneravel_ate

    def mover(self, dt, keys, bounds):
        direcao = pygame.Vector2(0, 0)
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            direcao.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            direcao.y += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            direcao.x -= 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            direcao.x += 1

        if direcao.length_squared() > 0:
            direcao = direcao.normalize()
            self.facing = direcao
            self.x += direcao.x * PLAYER_SPEED * self.speed_bonus * dt
            self.y += direcao.y * PLAYER_SPEED * self.speed_bonus * dt

        min_x, min_y, max_x, max_y = bounds
        self.x = max(min_x, min(max_x, self.x))
        self.y = max(min_y, min(max_y, self.y))

    def rect(self):
        return pygame.Rect(self.x - PLAYER_SIZE / 2, self.y - PLAYER_SIZE / 2, PLAYER_SIZE, PLAYER_SIZE)

    def levar_dano(self, dano):
        if self.esta_invulneravel():
            return
        self.hp -= dano
        if self.hp < 0:
            self.hp = 0

    def cooldown_pronto(self, nome):
        return time.time() >= self.cooldowns.get(nome, 0.0)

    def usar_escudo(self):
        if not self.cooldown_pronto("escudo"):
            return False
        self.invulneravel_ate = time.time() + DURACAO_ESCUDO
        self.cooldowns["escudo"] = time.time() + COOLDOWN_ESCUDO
        return True

    def marcar_cooldown_area(self):
        self.cooldowns["area"] = time.time() + COOLDOWN_AREA

    def marcar_cooldown_rajada(self):
        self.cooldowns["rajada"] = time.time() + COOLDOWN_RAJADA

    def draw(self, surf, cor=(240, 210, 90)):
        cor_desenho = (255, 255, 255) if self.esta_invulneravel() else cor
        pygame.draw.rect(surf, cor_desenho, self.rect(), border_radius=6)
        # indicador de direção (pra onde a batata vai)
        ponta = pygame.Vector2(self.x, self.y) + self.facing * 20
        pygame.draw.line(surf, (30, 30, 30), (self.x, self.y), ponta, 3)
