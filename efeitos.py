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
        if isinstance(cor, (tuple, list)):
            self.cor = tuple(max(0, min(255, int(round(c)))) for c in cor[:4])
        else:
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
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        img = fonte.render(texto, False, cor_valida)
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


class GerenciadorEfeitos:
    def __init__(self) -> None:
        self.particulas: list[Particula] = []
        self.numeros_dano: list[NumeroDano] = []
        self.screenshake = GerenciadorScreenshake()
        self.hitstop_frames: int = 0
        self.afterimages = GerenciadorAfterimages()
        self.camada_iluminacao = CamadaIluminacao()
        self.clima = SistemaClima()
        self.portais_spawn: list[PortalSpawnInimigo] = []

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

    def criar_dissipacao_inimigo(
        self,
        x: float,
        y: float,
        tipo: str = "infectado",
        w: int = 12,
        h: int = 14,
    ) -> None:
        """
        Gera explosão sutil de cinzas/fumaça/brasas pixel art ao derrotar um inimigo.
        Utiliza gravidade negativa (-0.04) para efeito de dispersão ascendente.
        """
        qtd = random.randint(14, 18)
        if tipo == "shadow_mclovin":
            paleta = [
                (40, 25, 50),     # fumaça profunda escura
                (75, 40, 95),     # roxo abissal
                (120, 60, 140),   # púrpura etéreo
                (170, 80, 190),   # violeta vibrante
                (220, 40, 80),    # centelha carmesim
                (255, 60, 100),   # brasa carmesim brilhante
                (180, 180, 190),  # cinza cinzelado
            ]
        else:
            paleta = [
                # Cinzas
                (140, 140, 145),
                (180, 180, 190),
                (210, 210, 215),
                # Fumaça escura
                (55, 50, 60),
                (90, 85, 100),
                (110, 105, 120),
                # Brasas alaranjadas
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
    ) -> None:
        # Leve dispersão horizontal para números não se sobreporem
        px = x + random.uniform(-4, 4) - 4
        py = y - 4
        self.numeros_dano.append(NumeroDano(px, py, valor, cor=cor))

    def criar_portal_spawn(self, x: float, y: float, duracao: int = 24) -> None:
        """Invoca uma fenda dimensional 8-bit onde o inimigo materializa."""
        self.portais_spawn.append(PortalSpawnInimigo(x, y, duracao=duracao))

    def atualizar(self) -> None:
        self.screenshake.atualizar()
        self.afterimages.atualizar()
        for p in self.particulas:
            p.atualizar()
        self.particulas = [p for p in self.particulas if p.ativa]

        for pt in self.portais_spawn:
            pt.atualizar()
        self.portais_spawn = [pt for pt in self.portais_spawn if pt.ativo]

        for nd in self.numeros_dano:
            nd.atualizar()
        self.numeros_dano = [nd for nd in self.numeros_dano if nd.ativa]
        self.clima.atualizar()

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        self.clima.desenhar(surface)
        for pt in self.portais_spawn:
            pt.desenhar(surface)
        self.afterimages.desenhar(surface)
        for p in self.particulas:
            p.desenhar(surface)
        for nd in self.numeros_dano:
            nd.desenhar(surface, fonte)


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
        self.rect = pygame.Rect(round(x) - raio, round(y) - raio, raio * 2, raio * 2)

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
        pygame.draw.circle(surface, cor_valida, (round(self.x), round(self.y)), self.raio)
        pygame.draw.circle(surface, (255, 255, 255), (round(self.x), round(self.y)), max(1, self.raio - 2))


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

        w, h = 180, 24
        x = (320 - w) // 2
        y = 145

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
        surface.blit(s_nome, (x + (w - s_nome.get_width()) // 2, y + 12))


class FendaDimensional:
    """Efeito de corte e distorção multiversal ciano ao avançar de dimensão."""
    def __init__(self) -> None:
        self.ativa = False
        self.progresso = 0
        self.duracao = 30  # frames (~0.5s)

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
        t = self.progresso / self.duracao
        largura_corte = int(320 * (1.0 - abs(t - 0.5) * 2))
        h_metade = 90

        fenda = pygame.Surface((320, 180), pygame.SRCALPHA)
        # Linha horizontal de energia cósmica
        y_centro = 90
        espessura = max(2, int(18 * math.sin(t * math.pi)))
        alfa_feixe = max(0, min(240, int(255 * math.sin(t * math.pi))))
        alfa_centro = max(0, min(255, int(255 * math.sin(t * math.pi))))
        cor_feixe = (0, 230, 255, alfa_feixe)
        cor_centro = (255, 255, 255, alfa_centro)

        pygame.draw.rect(fenda, cor_feixe, (160 - largura_corte // 2, y_centro - espessura // 2, largura_corte, espessura))
        pygame.draw.rect(fenda, cor_centro, (160 - largura_corte // 2, y_centro - espessura // 4, largura_corte, max(1, espessura // 2)))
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
        elif tipo == "brasas":
            self.vx = random.uniform(-0.25, 0.25)
            self.vy = random.uniform(-0.7, -0.3)
            self.cor = random.choice([(255, 120, 30), (255, 70, 20), (255, 200, 50)])
            self.tam = 1
        elif tipo == "vento":
            self.vx = random.uniform(2.5, 4.5)
            self.vy = random.uniform(-0.1, 0.1)
            self.cor = (200, 240, 255)
            self.tam = random.choice([3, 5])
        elif tipo == "chuva":
            self.vx = 0.8
            self.vy = random.uniform(2.8, 4.2)
            self.cor = (160, 200, 240)
            self.tam = random.choice([2, 4])
        elif tipo == "cosmico":
            self.vx = random.uniform(-0.4, 0.4)
            self.vy = random.uniform(-0.6, -0.2)
            self.cor = random.choice([(180, 60, 255), (0, 220, 255), (255, 215, 80)])
            self.tam = random.choice([1, 2])
        else:
            self.vx = random.uniform(-0.2, 0.2)
            self.vy = random.uniform(-0.25, 0.25)
            self.cor = (160, 160, 170)
            self.tam = 1

    def atualizar(self) -> None:
        self.fase_seno += 0.05
        if self.tipo == "esporos":
            self.x += self.vx + math.sin(self.fase_seno) * 0.25
            self.y += self.vy
            if self.y < -5:
                self.y = 185
                self.x = random.uniform(0, 320)
        elif self.tipo == "neve":
            self.x += self.vx + math.sin(self.fase_seno) * 0.3
            self.y += self.vy
            if self.y > 185:
                self.y = -5
                self.x = random.uniform(0, 320)
        elif self.tipo == "brasas":
            self.x += self.vx + math.sin(self.fase_seno) * 0.2
            self.y += self.vy
            if self.y < -5:
                self.y = 185
                self.x = random.uniform(0, 320)
        elif self.tipo == "vento":
            self.x += self.vx
            self.y += self.vy
            if self.x > 330:
                self.x = -20
                self.y = random.uniform(0, 180)
        elif self.tipo == "chuva":
            self.x += self.vx
            self.y += self.vy
            if self.y > 185 or self.x > 325:
                self.y = random.uniform(-20, -5)
                self.x = random.uniform(-20, 310)
        elif self.tipo == "cosmico":
            self.x += self.vx + math.sin(self.fase_seno) * 0.35
            self.y += self.vy
            if self.y < -5:
                self.y = 185
                self.x = random.uniform(0, 320)
        else:
            self.x += self.vx
            self.y += self.vy
            if self.y < 0 or self.y > 180 or self.x < 0 or self.x > 320:
                self.x = random.uniform(0, 320)
                self.y = random.uniform(0, 180)

    def desenhar(self, surface: pygame.Surface) -> None:
        rx = round(self.x)
        ry = round(self.y)
        cor_valida = tuple(max(0, min(255, int(round(c)))) for c in self.cor[:4]) if isinstance(self.cor, (tuple, list)) else self.cor
        if self.tipo == "chuva":
            pygame.draw.line(surface, cor_valida, (rx, ry), (rx - 1, ry - self.tam), 1)
        elif self.tipo == "vento":
            pygame.draw.line(surface, cor_valida, (rx, ry), (rx - self.tam, ry), 1)
        else:
            pygame.draw.rect(surface, cor_valida, (rx, ry, self.tam, self.tam))


class SistemaClima:
    """Gerencia partículas ambientais imersivas para as 11 dimensões."""
    def __init__(self) -> None:
        self.tipo_atual: str = "nenhum"
        self.particulas: list[ParticulaClima] = []
        self.relampago_timer: int = 0

    @property
    def tipo_clima(self) -> str:
        return self.tipo_atual

    def configurar_para_fase(self, id_fase: int) -> None:
        mapa_fase = {
            1: ("esporos", 28),     # The Last of Us
            2: ("neve", 24),        # God of War
            3: ("poeira", 18),      # Minecraft
            5: ("vento", 16),       # Sonic
            10: ("chuva", 38),      # Jurassic Park
            11: ("cosmico", 30),    # Final Boss
        }
        config = mapa_fase.get(id_fase)
        if config:
            tipo, qtd = config
            self.tipo_atual = tipo
            self.particulas = [ParticulaClima(random.uniform(0, 320), random.uniform(0, 180), tipo) for _ in range(qtd)]
        else:
            self.tipo_atual = "nenhum"
            self.particulas.clear()

    def atualizar(self) -> None:
        if self.tipo_atual == "nenhum":
            return
        for p in self.particulas:
            p.atualizar()
        # Efeito de relâmpago na tempestade da Fase 10
        if self.tipo_atual == "chuva":
            if self.relampago_timer > 0:
                self.relampago_timer -= 1
            elif random.random() < 0.003:
                self.relampago_timer = 2

    def desenhar(self, surface: pygame.Surface) -> None:
        if self.tipo_atual == "nenhum":
            return
        for p in self.particulas:
            p.desenhar(surface)
        if self.relampago_timer > 0:
            flash = pygame.Surface((320, 180), pygame.SRCALPHA)
            flash.fill((255, 255, 255, 55))
            surface.blit(flash, (0, 0))

