"""
Módulo de Animação 8-Bit para McLovin: Multiverso 8-Bit.
Gerencia sequências de quadros, máquinas de estados visuais (idle, walk, attack, hurt)
e geração procedural de variações de frames de pixel art a partir de sprites base.
"""

from __future__ import annotations

import math
import pygame


class Animacao:
    """Representa uma sequência de quadros com controle de taxa de quadros e repetição."""
    def __init__(self, quadros: list[pygame.Surface], ticks_por_quadro: int = 8, loop: bool = True) -> None:
        self.quadros = quadros if quadros else [pygame.Surface((16, 22), pygame.SRCALPHA)]
        self.quadros_esq: list[pygame.Surface] = [
            pygame.transform.flip(q, True, False) for q in self.quadros
        ]
        self.ticks_por_quadro = max(1, ticks_por_quadro)
        self.loop = loop

    def obter_quadro(self, timer: int, olhando_direita: bool = True) -> pygame.Surface:
        lista = self.quadros if olhando_direita else self.quadros_esq
        if not lista:
            return pygame.Surface((16, 22), pygame.SRCALPHA)
        total_ticks = len(lista) * self.ticks_por_quadro
        if total_ticks == 0:
            return lista[0]

        if self.loop:
            idx = (timer // self.ticks_por_quadro) % len(lista)
        else:
            idx = min(len(lista) - 1, timer // self.ticks_por_quadro)
        return lista[idx]


class AnimadorSprite:
    """Controlador de máquina de estados de animação para entidades 2D."""
    def __init__(self) -> None:
        self.animacoes: dict[str, Animacao] = {}
        self.estado_atual: str = "idle"
        self.timer: int = 0
        self.olhando_direita: bool = True

    def adicionar_animacao(self, nome: str, animacao: Animacao) -> None:
        self.animacoes[nome] = animacao

    def definir_estado(self, novo_estado: str) -> None:
        if novo_estado != self.estado_atual and novo_estado in self.animacoes:
            self.estado_atual = novo_estado
            self.timer = 0

    def atualizar(self) -> None:
        self.timer += 1

    def obter_quadro_atual(self) -> pygame.Surface:
        anim = self.animacoes.get(self.estado_atual)
        if anim is None:
            # Fallback para idle ou qualquer primeira animação
            anim = self.animacoes.get("idle")
            if anim is None and self.animacoes:
                anim = next(iter(self.animacoes.values()))
        if anim is None:
            return pygame.Surface((16, 22), pygame.SRCALPHA)

        return anim.obter_quadro(self.timer, olhando_direita=self.olhando_direita)


def gerar_frames_caminhada(sprite_base: pygame.Surface) -> list[pygame.Surface]:
    """
    Gera proceduralmente um ciclo de caminhada de 4 quadros (8-bit)
    a partir de um sprite base: neutro, passo esquerdo, neutro, passo direito.
    """
    w, h = sprite_base.get_size()
    quadros: list[pygame.Surface] = []

    # Frame 0: Neutro
    f0 = sprite_base.copy()
    quadros.append(f0)

    # Frame 1: Passo 1 (inclinação sutil de 1px e elevação de passada)
    f1 = pygame.Surface((w, h), pygame.SRCALPHA)
    f1.blit(sprite_base, (0, -1))
    # Efeito de deslocamento sutil da base dos pés (1px)
    rodape_rect = pygame.Rect(0, h - 4, w, 4)
    f1.blit(sprite_base, (1, -1), rodape_rect)
    quadros.append(f1)

    # Frame 2: Neutro com respiração/bobbing
    f2 = pygame.Surface((w, h), pygame.SRCALPHA)
    f2.blit(sprite_base, (0, 0))
    quadros.append(f2)

    # Frame 3: Passo 2 (inclinação oposta)
    f3 = pygame.Surface((w, h), pygame.SRCALPHA)
    f3.blit(sprite_base, (0, -1))
    f3.blit(sprite_base, (-1, -1), rodape_rect)
    quadros.append(f3)

    return quadros


def gerar_frames_caminhada_diagonal(sprite_base: pygame.Surface) -> list[pygame.Surface]:
    """
    Gera proceduralmente um ciclo de caminhada em ângulo 3/4 diagonal de 4 quadros (8-bit)
    a partir de um sprite base, aplicando leve inclinação e passada em profundidade.
    """
    w, h = sprite_base.get_size()
    quadros: list[pygame.Surface] = []
    rodape_rect = pygame.Rect(0, h - 5, w, 5)

    # Frame 0: Postura diagonal neutra (leve passada)
    f0 = pygame.Surface((w, h), pygame.SRCALPHA)
    f0.blit(sprite_base, (0, 0))
    quadros.append(f0)

    # Frame 1: Avanço da passada dianteira (+1px x, -1px y, pés deslocados em profundidade)
    f1 = pygame.Surface((w, h), pygame.SRCALPHA)
    f1.blit(sprite_base, (1, -1))
    f1.blit(sprite_base, (2, 0), rodape_rect)
    quadros.append(f1)

    # Frame 2: Passo de transição com sutil oscilação vertical
    f2 = pygame.Surface((w, h), pygame.SRCALPHA)
    f2.blit(sprite_base, (0, 1))
    quadros.append(f2)

    # Frame 3: Avanço da passada traseira (-1px x, -1px y)
    f3 = pygame.Surface((w, h), pygame.SRCALPHA)
    f3.blit(sprite_base, (-1, -1))
    f3.blit(sprite_base, (-1, 0), rodape_rect)
    quadros.append(f3)

    return quadros


def gerar_frames_ataque(sprite_base: pygame.Surface) -> list[pygame.Surface]:
    """Gera 3 frames de postura de ataque (preparação, estocada e recuperação)."""
    w, h = sprite_base.get_size()
    quadros: list[pygame.Surface] = []

    # Frame 0: Recuo de preparação
    f0 = pygame.Surface((w + 4, h), pygame.SRCALPHA)
    f0.blit(sprite_base, (0, 0))
    quadros.append(f0)

    # Frame 1: Estocada para frente (+3px)
    f1 = pygame.Surface((w + 4, h), pygame.SRCALPHA)
    f1.blit(sprite_base, (3, 0))
    quadros.append(f1)

    # Frame 2: Recuperação (+1px)
    f2 = pygame.Surface((w + 4, h), pygame.SRCALPHA)
    f2.blit(sprite_base, (1, 0))
    quadros.append(f2)

    return quadros


def gerar_frame_dano(sprite_base: pygame.Surface) -> pygame.Surface:
    """Gera silhueta branca pura para flash de dano (hurt)."""
    w, h = sprite_base.get_size()
    f_dano = pygame.Surface((w, h), pygame.SRCALPHA)
    for x in range(w):
        for y in range(h):
            cor = sprite_base.get_at((x, y))
            if cor.a > 30:
                f_dano.set_at((x, y), (255, 255, 255, cor.a))
    return f_dano


def criar_animador_entidade(
    sprite_base: pygame.Surface | None,
    tipo: str = "comum",
    sprite_path: str | None = None,
) -> AnimadorSprite:
    """Fábrica de AnimadorSprite configurado com idle, walk, attack e hurt."""
    animador = AnimadorSprite()

    if sprite_base is None:
        # Cria sprite retangular fallback
        sprite_base = pygame.Surface((12, 22), pygame.SRCALPHA)
        cor_corpo = (220, 50, 50) if tipo == "boss" else (50, 150, 50)
        pygame.draw.rect(sprite_base, cor_corpo, (0, 0, 12, 22))

    # Animação Idle (2 frames sutis)
    w, h = sprite_base.get_size()
    f_idle1 = sprite_base.copy()
    f_idle2 = pygame.Surface((w, h), pygame.SRCALPHA)
    f_idle2.blit(sprite_base, (0, 1))
    anim_idle = Animacao([f_idle1, f_idle2], ticks_por_quadro=20, loop=True)
    animador.adicionar_animacao("idle", anim_idle)

    # Animação Walk (4 frames)
    frames_walk = None
    if tipo == "player":
        try:
            from recursos import carregar_sprite
            fw = []
            altura_alvo = (sprite_base.get_height() - 2) if sprite_base else 44
            for i in range(4):
                f = carregar_sprite(f"assets/Personagens/mclovin_walk_{i}.png", altura_alvo)
                if f:
                    fw.append(f)
            if len(fw) == 4:
                frames_walk = fw
        except Exception:
            pass

    elif sprite_path:
        try:
            from recursos import carregar_frames_walk_inimigo
            altura_alvo = sprite_base.get_height() if sprite_base else 42
            fw = carregar_frames_walk_inimigo(sprite_path, altura_alvo)
            if fw and len(fw) >= 2:
                frames_walk = fw
        except Exception:
            pass

    if not frames_walk:
        frames_walk = gerar_frames_caminhada(sprite_base)

    anim_walk = Animacao(frames_walk, ticks_por_quadro=7, loop=True)
    animador.adicionar_animacao("walk", anim_walk)

    # Animação Walk Diagonal (caminhada em ângulo 3/4)
    frames_walk_diag = gerar_frames_caminhada_diagonal(sprite_base)
    anim_walk_diag = Animacao(frames_walk_diag, ticks_por_quadro=7, loop=True)
    animador.adicionar_animacao("walk_diagonal", anim_walk_diag)

    # Animação Attack (3 frames com Nano Banana)
    frames_atk = None
    if tipo == "player":
        try:
            from recursos import carregar_sprite
            fa = []
            altura_alvo = (sprite_base.get_height() - 2) if sprite_base else 44
            for i in range(3):
                f = carregar_sprite(f"assets/Personagens/mclovin_attack_{i}.png", altura_alvo)
                if f:
                    fa.append(f)
            if len(fa) == 3:
                frames_atk = fa
        except Exception:
            pass

    elif sprite_path:
        try:
            from recursos import carregar_frames_attack_inimigo
            altura_alvo = sprite_base.get_height() if sprite_base else 42
            fa = carregar_frames_attack_inimigo(sprite_path, altura_alvo)
            if fa and len(fa) >= 2:
                frames_atk = fa
        except Exception:
            pass

    if not frames_atk:
        frames_atk = gerar_frames_ataque(sprite_base)

    anim_atk = Animacao(frames_atk, ticks_por_quadro=4, loop=False)
    animador.adicionar_animacao("attack", anim_atk)

    # Animação Hurt (1 frame branco)
    f_hurt = gerar_frame_dano(sprite_base)
    anim_hurt = Animacao([f_hurt], ticks_por_quadro=6, loop=False)
    animador.adicionar_animacao("hurt", anim_hurt)

    return animador
