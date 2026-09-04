import pygame
import random

# Por tema: cor, tamanho, velocidade, vida, nome (pra manter o "sabor" das 4 rotas
# sem implementar 4 IAs diferentes de verdade - todas perseguem o jogador,
# só muda o "peso" de cada uma)
TEMAS = {
    "retro": {"cor": (255, 210, 0), "tamanho": 22, "velocidade": 130, "hp": 1, "nome": "Fantasminha"},
    "jurassico": {"cor": (60, 160, 60), "tamanho": 34, "velocidade": 90, "hp": 2, "nome": "T-Rex Filhote"},
    "apocalipse": {"cor": (120, 90, 70), "tamanho": 24, "velocidade": 110, "hp": 1, "nome": "Infectado"},
    "veneno": {"cor": (150, 40, 200), "tamanho": 20, "velocidade": 170, "hp": 1, "nome": "Aranha"},
}


class Enemy:
    def __init__(self, x, y, tema):
        cfg = TEMAS[tema]
        self.x = x
        self.y = y
        self.tema = tema
        self.cor = cfg["cor"]
        self.tamanho = cfg["tamanho"]
        self.velocidade = cfg["velocidade"]
        self.hp = cfg["hp"]
        self.vivo = True

    def mover_em_direcao(self, alvo_x, alvo_y, dt):
        dx, dy = alvo_x - self.x, alvo_y - self.y
        dist = (dx ** 2 + dy ** 2) ** 0.5
        if dist > 1:
            self.x += (dx / dist) * self.velocidade * dt
            self.y += (dy / dist) * self.velocidade * dt

    def rect(self):
        return pygame.Rect(self.x - self.tamanho / 2, self.y - self.tamanho / 2, self.tamanho, self.tamanho)

    def levar_dano(self, dano=1):
        self.hp -= dano
        if self.hp <= 0:
            self.vivo = False

    def draw(self, surf):
        pygame.draw.rect(surf, self.cor, self.rect(), border_radius=4)


def spawnar_na_borda(largura, altura, margem_topo):
    """Escolhe um ponto aleatório numa das 4 bordas da arena pra nascer o inimigo."""
    lado = random.choice(["topo", "baixo", "esquerda", "direita"])
    if lado == "topo":
        return random.uniform(0, largura), margem_topo + 10
    if lado == "baixo":
        return random.uniform(0, largura), altura - 10
    if lado == "esquerda":
        return 10, random.uniform(margem_topo, altura)
    return largura - 10, random.uniform(margem_topo, altura)
