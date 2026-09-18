import pygame
import sys
import math
import os
import random

pygame.init()

# --- Configurações da Janela ---
LARGURA, ALTURA = 960, 540
TELA = pygame.display.set_mode((LARGURA, ALTURA))
pygame.display.set_caption("McLovin: Multiverso 8-Bit — Fase 1: The Last of Us")
CLOCK = pygame.time.Clock()
FPS = 60

# --- Resolução de Caminhos ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS_FASES = os.path.join(BASE_DIR, "assets", "Fases")
ASSETS_CHARS = os.path.join(BASE_DIR, "assets", "Personagens")

# --- Cores ---
BRANCO = (255, 255, 255)
PRETO = (0, 0, 0)
VERMELHO = (220, 20, 60)
VERDE = (46, 204, 113)
CINZA_ESCURO = (40, 40, 40)
AMARELO = (241, 196, 15)

# --- Função Utilitária de Escala Proporcional ---
def carregar_e_escalar(caminho, altura_alvo, alpha=True):
    img = pygame.image.load(caminho)
    img = img.convert_alpha() if alpha else img.convert()
    largura_orig, altura_orig = img.get_size()
    proporcao = altura_alvo / altura_orig
    nova_largura = int(largura_orig * proporcao)
    return pygame.transform.scale(img, (nova_largura, altura_alvo))

# --- Carregamento de Texturas ---
ALTURA_SPRITE = 64
fundo = pygame.image.load(os.path.join(ASSETS_FASES, "FASE-1-TLOU.jpg")).convert()
fundo = pygame.transform.scale(fundo, (LARGURA, ALTURA))

player_img_base = carregar_e_escalar(os.path.join(ASSETS_CHARS, "Mclovin - Imagem Base.png"), ALTURA_SPRITE)
inimigo_img_base = carregar_e_escalar(os.path.join(ASSETS_CHARS, "Infectado - Fase 1.png"), ALTURA_SPRITE)

# --- Fontes ---
fonte_hud = pygame.font.SysFont("arial", 18, bold=True)
fonte_titulo = pygame.font.SysFont("arial", 32, bold=True)

# --- Classes do Jogo ---

class Player:
    def __init__(self, x, y):
        self.image = player_img_base
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = 4
        self.vida_max = 100
        self.vida = self.vida_max
        self.olhando_direita = True
        
        # Sistema de Ataque (Soco/Golpe corpo a corpo)
        self.atacando = False
        self.tempo_ataque = 0
        self.cooldown_ataque = 0
        self.hitbox_ataque = pygame.Rect(0, 0, 0, 0)
        
        # Invulnerabilidade temporária após dano
        self.invulneravel_timer = 0

    def processar_input(self):
        teclas = pygame.key.get_pressed()
        dx, dy = 0, 0

        if teclas[pygame.K_w] or teclas[pygame.K_UP]:
            dy -= 1
        if teclas[pygame.K_s] or teclas[pygame.K_DOWN]:
            dy += 1
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            dx -= 1
            self.olhando_direita = False
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            dx += 1
            self.olhando_direita = True

        # Normaliza vetor diagonal
        if dx != 0 and dy != 0:
            dx *= 0.7071
            dy *= 0.7071

        self.rect.x += int(dx * self.vel)
        self.rect.y += int(dy * self.vel)
        self.rect.clamp_ip(TELA.get_rect())

        # Ataque com ESPAÇO
        if teclas[pygame.K_SPACE] and self.cooldown_ataque == 0 and not self.atacando:
            self.iniciar_ataque()

    def iniciar_ataque(self):
        self.atacando = True
        self.tempo_ataque = 12  # Duração em frames do golpe
        self.cooldown_ataque = 25

        # Cria hitbox à frente do personagem
        alcance = 40
        if self.olhando_direita:
            self.hitbox_ataque = pygame.Rect(self.rect.right, self.rect.centery - 20, alcance, 40)
        else:
            self.hitbox_ataque = pygame.Rect(self.rect.left - alcance, self.rect.centery - 20, alcance, 40)

    def atualizar(self):
        if self.atacando:
            self.tempo_ataque -= 1
            if self.tempo_ataque <= 0:
                self.atacando = False
                self.hitbox_ataque = pygame.Rect(0, 0, 0, 0)

        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        if self.invulneravel_timer > 0:
            self.invulneravel_timer -= 1

    def tomar_dano(self, qtd):
        if self.invulneravel_timer == 0:
            self.vida -= qtd
            self.invulneravel_timer = 40  # ~0.6s de invulnerabilidade

    def desenhar(self, superficie):
        # Piscar se estiver invulnerável
        if self.invulneravel_timer % 6 < 3:
            img = self.image if self.olhando_direita else pygame.transform.flip(self.image, True, False)
            superficie.blit(img, self.rect)

        # Efeito visual do soco/golpe
        if self.atacando:
            pygame.draw.rect(superficie, AMARELO, self.hitbox_ataque, 2)


class Infectado:
    def __init__(self, x, y):
        self.image = inimigo_img_base
        self.rect = self.image.get_rect(center=(x, y))
        self.vel = random.uniform(1.6, 2.3)
        self.vida = 30
        self.olhando_direita = True

    def atualizar(self, alvo_rect):
        vx = alvo_rect.centerx - self.rect.centerx
        vy = alvo_rect.centery - self.rect.centery
        dist = math.hypot(vx, vy)

        if dist > 0:
            self.rect.x += int((vx / dist) * self.vel)
            self.rect.y += int((vy / dist) * self.vel)

        self.olhando_direita = vx > 0

    def desenhar(self, superficie):
        img = self.image if self.olhando_direita else pygame.transform.flip(self.image, True, False)
        superficie.blit(img, self.rect)


# --- Controle da Fase 1 ---
def spawnar_infectado():
    # Spawna pelas bordas da arena
    lado = random.choice(["topo", "baixo", "esquerda", "direita"])
    if lado == "topo":
        return Infectado(random.randint(50, LARGURA - 50), -40)
    elif lado == "baixo":
        return Infectado(random.randint(50, LARGURA - 50), ALTURA + 40)
    elif lado == "esquerda":
        return Infectado(-40, random.randint(50, ALTURA - 50))
    else:
        return Infectado(LARGURA + 40, random.randint(50, ALTURA - 50))


def desenhar_hud(player, restantes):
    # Barra de vida
    pygame.draw.rect(TELA, CINZA_ESCURO, (20, 20, 200, 20), border_radius=4)
    largura_vida = max(0, int((player.vida / player.vida_max) * 200))
    pygame.draw.rect(TELA, VERMELHO, (20, 20, largura_vida, 20), border_radius=4)
    pygame.draw.rect(TELA, BRANCO, (20, 20, 200, 20), 2, border_radius=4)

    txt_vida = fonte_hud.render(f"HP: {max(0, player.vida)}/{player.vida_max}", True, BRANCO)
    TELA.blit(txt_vida, (230, 18))

    # Contador de Inimigos
    txt_meta = fonte_hud.render(f"Infectados restantes: {restantes}", True, AMARELO)
    TELA.blit(txt_meta, (LARGURA - 240, 20))


# --- Estado da Partida ---
player = Player(LARGURA // 2, ALTURA // 2)
inimigos = []

TOTAL_INIMIGOS_FASE = 12
inimigos_gerados = 0
inimigos_derrotados = 0
spawn_timer = 0

estado = "JOGANDO"  # "JOGANDO", "VITORIA", "GAMEOVER"

# --- Loop Principal ---
rodando = True
while rodando:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            rodando = False
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN and estado in ["GAMEOVER", "VITORIA"]:
            if event.key == pygame.K_r:  # Reiniciar
                player = Player(LARGURA // 2, ALTURA // 2)
                inimigos.clear()
                inimigos_gerados = 0
                inimigos_derrotados = 0
                estado = "JOGANDO"

    if estado == "JOGANDO":
        # 1. Gerenciamento de Spawns
        spawn_timer += 1
        if spawn_timer >= 90 and inimigos_gerados < TOTAL_INIMIGOS_FASE:
            inimigos.append(spawnar_infectado())
            inimigos_gerados += 1
            spawn_timer = 0

        # 2. Atualizações
        player.processar_input()
        player.atualizar()

        for ini in inimigos[:]:
            ini.atualizar(player.rect)

            # McLovin atinge o infectado
            if player.atacando and player.hitbox_ataque.colliderect(ini.rect):
                ini.vida -= 15
                # Recuo (Knockback) no inimigo
                ini.rect.x += 20 if player.olhando_direita else -20
                if ini.vida <= 0:
                    inimigos.remove(ini)
                    inimigos_derrotados += 1

            # Infectado atinge McLovin
            elif player.rect.colliderect(ini.rect):
                player.tomar_dano(15)

        # 3. Checagem de Fim de Jogo / Fase
        if player.vida <= 0:
            estado = "GAMEOVER"
        elif inimigos_derrotados >= TOTAL_INIMIGOS_FASE:
            estado = "VITORIA"

    # --- Renderização ---
    TELA.blit(fundo, (0, 0))

    for ini in inimigos:
        ini.desenhar(TELA)

    player.desenhar(TELA)
    desenhar_hud(player, TOTAL_INIMIGOS_FASE - inimigos_derrotados)

    # Telas de Encerramento
    if estado == "GAMEOVER":
        s = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        s.fill((0, 0, 0, 180))
        TELA.blit(s, (0, 0))
        txt = fonte_titulo.render("VOCÊ MORREU", True, VERMELHO)
        sub = fonte_hud.render("Pressione 'R' para tentar novamente", True, BRANCO)
        TELA.blit(txt, txt.get_rect(center=(LARGURA // 2, ALTURA // 2 - 20)))
        TELA.blit(sub, sub.get_rect(center=(LARGURA // 2, ALTURA // 2 + 30)))

    elif estado == "VITORIA":
        s = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        s.fill((0, 0, 0, 190))
        TELA.blit(s, (0, 0))
        txt = fonte_titulo.render("FASE 1 CONCLUÍDA!", True, VERDE)
        rec = fonte_hud.render("Recompensa desbloqueada: +Vida e Resistência", True, AMARELO)
        sub = fonte_hud.render("Pressione 'R' para jogar novamente", True, BRANCO)
        TELA.blit(txt, txt.get_rect(center=(LARGURA // 2, ALTURA // 2 - 30)))
        TELA.blit(rec, rec.get_rect(center=(LARGURA // 2, ALTURA // 2 + 10)))
        TELA.blit(sub, sub.get_rect(center=(LARGURA // 2, ALTURA // 2 + 50)))

    pygame.display.flip()
    CLOCK.tick(FPS)
