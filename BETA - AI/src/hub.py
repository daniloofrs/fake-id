import pygame

LARGURA_BRACO = 90  # espessura dos "braços" da cruz

ROTAS = {
    "cima": {"tema": "retro", "label": "RETRO (Pac-Man / Coringa)", "cor": (255, 210, 0)},
    "direita": {"tema": "jurassico", "label": "JURASSICA (T-Rex)", "cor": (60, 160, 60)},
    "baixo": {"tema": "apocalipse", "label": "POS-APOCALIPSE (Last of Us)", "cor": (120, 90, 70)},
    "esquerda": {"tema": "veneno", "label": "VENENO / TEIA", "cor": (150, 40, 200)},
}


class Hub:
    """Tela da encruzilhada. O jogador anda pelo centro em cruz e encosta
    num dos 4 braços pra selecionar a rota; confirma com ESPACO."""

    def __init__(self, largura, altura, mascotes_coletados):
        self.largura = largura
        self.altura = altura
        self.cx = largura / 2
        self.cy = altura / 2
        self.px = self.cx
        self.py = self.cy
        self.mascotes = mascotes_coletados  # set com temas já resgatados
        self.rota_selecionada = None

    def _dentro_da_cruz(self, x, y):
        vertical = abs(x - self.cx) <= LARGURA_BRACO / 2
        horizontal = abs(y - self.cy) <= LARGURA_BRACO / 2
        return vertical or horizontal

    def _zona_do_braco(self, x, y):
        if abs(x - self.cx) <= LARGURA_BRACO / 2 and y < self.cy - LARGURA_BRACO / 2:
            return "cima"
        if abs(x - self.cx) <= LARGURA_BRACO / 2 and y > self.cy + LARGURA_BRACO / 2:
            return "baixo"
        if abs(y - self.cy) <= LARGURA_BRACO / 2 and x < self.cx - LARGURA_BRACO / 2:
            return "esquerda"
        if abs(y - self.cy) <= LARGURA_BRACO / 2 and x > self.cx + LARGURA_BRACO / 2:
            return "direita"
        return None

    def update(self, dt, keys):
        vel = 220
        novo_x, novo_y = self.px, self.py
        if keys[pygame.K_w] or keys[pygame.K_UP]:
            novo_y -= vel * dt
        if keys[pygame.K_s] or keys[pygame.K_DOWN]:
            novo_y += vel * dt
        if keys[pygame.K_a] or keys[pygame.K_LEFT]:
            novo_x -= vel * dt
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]:
            novo_x += vel * dt

        if self._dentro_da_cruz(novo_x, novo_y):
            self.px, self.py = novo_x, novo_y

        self.rota_selecionada = self._zona_do_braco(self.px, self.py)

    def draw(self, surf, fonte, fonte_pequena):
        surf.fill((18, 18, 24))
        cx, cy = self.cx, self.cy
        braco_v = pygame.Rect(cx - LARGURA_BRACO / 2, 0, LARGURA_BRACO, self.altura)
        braco_h = pygame.Rect(0, cy - LARGURA_BRACO / 2, self.largura, LARGURA_BRACO)
        pygame.draw.rect(surf, (45, 45, 60), braco_v)
        pygame.draw.rect(surf, (45, 45, 60), braco_h)

        for direcao, info in ROTAS.items():
            destaque = (self.rota_selecionada == direcao)
            cor = info["cor"] if destaque else tuple(c // 2 for c in info["cor"])
            if direcao == "cima":
                pos = (cx, 40)
            elif direcao == "baixo":
                pos = (cx, self.altura - 40)
            elif direcao == "esquerda":
                pos = (60, cy)
            else:
                pos = (self.largura - 60, cy)

            marca = "[MASCOTE OK] " if info["tema"] in self.mascotes else ""
            texto = fonte_pequena.render(marca + info["label"], True, cor)
            rect_texto = texto.get_rect(center=pos)
            surf.blit(texto, rect_texto)

        pygame.draw.rect(surf, (240, 210, 90), pygame.Rect(self.px - 13, self.py - 13, 26, 26), border_radius=6)

        titulo = fonte.render("FAKE ID - escolha sua rota (WASD) e confirme com ESPACO", True, (230, 230, 230))
        surf.blit(titulo, (20, 20))

        if self.rota_selecionada:
            dica = fonte_pequena.render("ESPACO para entrar", True, (255, 255, 255))
            surf.blit(dica, (cx - dica.get_width() / 2, cy + LARGURA_BRACO / 2 + 30
                              if self.rota_selecionada == "baixo" else cy - LARGURA_BRACO / 2 - 50))
