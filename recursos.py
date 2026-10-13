"""
Carregamento de assets (sprites e fundos) com cache e fallback.

Todas as funções retornam None quando o arquivo não existe ou ainda não há
display inicializado; quem chama desenha o placeholder retangular nesse caso.
"""

from __future__ import annotations

import os
import sys
import pygame


def obter_base_dir() -> str:
    """Retorna o diretório base resiliente para execução padrão ou embutida no PyInstaller."""
    if hasattr(sys, "_MEIPASS"):
        return getattr(sys, "_MEIPASS")
    return os.path.dirname(os.path.abspath(__file__))


BASE_DIR = obter_base_dir()

_cache: dict[tuple, pygame.Surface | None] = {}


def caminho_absoluto(rel: str) -> str:
    """Resolve caminhos relativos à pasta do projeto com suporte a standalone."""
    if os.path.isabs(rel):
        return rel
    return os.path.join(obter_base_dir(), rel)


# Mapeamento de retrocompatibilidade de nomes de cenários e assets
ALIASES_ASSETS: dict[str, str] = {
    "assets/fases/FASE-7-HALLOWEEN.jpg": "assets/fases/FASE-7-SLASHER.jpg",
    "assets/fases/FASE-8-LUTA.jpg": "assets/fases/FASE-8-CLUBE-LUTA.jpg",
    "assets/fases/FASE-9-TOY.jpg": "assets/fases/FASE-9-TOY-STORY.jpg",
    "assets/fases/FASE-4-FNAF.jpg": "assets/fases/fase-4-FNAF.jpg",
    "assets/fases/FASE-7-HALLOWEEN.png": "assets/fases/FASE-7-SLASHER.jpg",
    "assets/fases/FASE-8-LUTA.png": "assets/fases/FASE-8-CLUBE-LUTA.jpg",
    "assets/fases/FASE-9-TOY.png": "assets/fases/FASE-9-TOY-STORY.jpg",
}


def resolver_caminho_asset(caminho: str) -> str:
    """Resolve aliases conhecidos, normaliza barras e resolve variações de case ou nomes legados."""
    caminho_norm = caminho.replace("\\", "/")
    if caminho_norm in ALIASES_ASSETS:
        return ALIASES_ASSETS[caminho_norm]

    # Se o arquivo já existe no caminho absoluto, retorna ele
    if os.path.isfile(caminho_absoluto(caminho_norm)):
        return caminho_norm

    # Busca resiliente para imagens da pasta assets/fases/
    if "assets/fases/" in caminho_norm:
        nome_arq = os.path.basename(caminho_norm).lower()
        pasta_fases = caminho_absoluto("assets/fases")
        if os.path.isdir(pasta_fases):
            try:
                arquivos = os.listdir(pasta_fases)
                # 1. Correspondência exata case-insensitive
                for real_file in arquivos:
                    if real_file.lower() == nome_arq:
                        return f"assets/fases/{real_file}"
                # 2. Correspondência por prefixo de fase (ex: FASE-7- -> FASE-7-SLASHER.jpg)
                prefixos = (
                    "fase-7-", "fase-8-", "fase-9-", "fase-4-",
                    "fase-1-", "fase-2-", "fase-3-", "fase-5-",
                    "fase-6-", "fase-10-", "fase-11-"
                )
                for prefixo in prefixos:
                    if nome_arq.startswith(prefixo):
                        for real_file in arquivos:
                            if real_file.lower().startswith(prefixo):
                                return f"assets/fases/{real_file}"
            except Exception:
                pass
    return caminho_norm


def _carregar_imagem(caminho: str, alpha: bool) -> pygame.Surface | None:
    caminho = resolver_caminho_asset(caminho)
    try:
        img = pygame.image.load(caminho_absoluto(caminho))
        try:
            return img.convert_alpha() if alpha else img.convert()
        except pygame.error:
            # Sem display ainda (convert falha em testes ou headless), retorna a imagem bruta
            return img
    except FileNotFoundError:
        print(f"[recursos] arquivo não encontrado: {caminho} (usando placeholder)")
    except pygame.error as erro:
        print(f"[recursos] não foi possível carregar {caminho}: {erro}")
    return None


def _reduzir_com_alpha_duro(img: pygame.Surface, tamanho: tuple[int, int]) -> pygame.Surface:
    """
    Reduz a imagem com filtro suave usando alpha pré-multiplicado (evita franjas
    coloridas nas bordas) e depois binariza o alpha para bordas duras de pixel art.
    """
    premul = img.premul_alpha() if hasattr(img, "premul_alpha") else img
    pequena = pygame.transform.smoothscale(premul, tamanho)
    largura, altura = tamanho
    for x in range(largura):
        for y in range(altura):
            r, g, b, a = pequena.get_at((x, y))
            if a >= 128:
                if premul is not img and a < 255:
                    r, g, b = (min(255, c * 255 // a) for c in (r, g, b))
                pequena.set_at((x, y), (r, g, b, 255))
            else:
                pequena.set_at((x, y), (0, 0, 0, 0))
    return pequena


def _adicionar_contorno(img: pygame.Surface, cor: tuple[int, int, int] = (14, 10, 16)) -> pygame.Surface:
    """Contorno escuro de 1px ao redor da silhueta (legibilidade sobre o fundo)."""
    mascara = pygame.mask.from_surface(img)
    sombra = mascara.to_surface(setcolor=(*cor, 255), unsetcolor=(0, 0, 0, 0))
    saida = pygame.Surface((img.get_width() + 2, img.get_height() + 2), pygame.SRCALPHA)
    for dx, dy in ((0, 1), (2, 1), (1, 0), (1, 2)):
        saida.blit(sombra, (dx, dy))
    saida.blit(img, (1, 1))
    return saida


def carregar_sprite(
    caminho: str | None,
    altura: int,
    min_alpha: int = 64,
    contorno: bool = True,
) -> pygame.Surface | None:
    """Carrega um PNG, recorta a área útil, reduz para 'altura' px e aplica contorno."""
    if not caminho:
        return None
    chave = ("sprite", caminho, altura, min_alpha, contorno)
    if chave in _cache:
        return _cache[chave]

    img = _carregar_imagem(caminho, alpha=True)
    if img is None:
        return None  # não cacheia: pode ter sido só falta de display

    area = img.get_bounding_rect(min_alpha=min_alpha)
    if area.width == 0 or area.height == 0:
        _cache[chave] = None
        return None

    recorte = img.subsurface(area).copy()
    largura = max(1, round(area.width * altura / area.height))
    sprite = _reduzir_com_alpha_duro(recorte, (largura, altura))
    if contorno:
        sprite = _adicionar_contorno(sprite)

    _cache[chave] = sprite
    return sprite


def silhueta(sprite: pygame.Surface, cor: tuple[int, int, int]) -> pygame.Surface:
    """Versão chapada do sprite em uma única cor (usada no flash de dano)."""
    chave = ("silhueta", id(sprite), cor)
    if chave not in _cache:
        mascara = pygame.mask.from_surface(sprite)
        _cache[chave] = mascara.to_surface(setcolor=(*cor, 255), unsetcolor=(0, 0, 0, 0))
    return _cache[chave]


def carregar_fundo(
    caminho: str | None,
    tamanho: tuple[int, int] = (640, 360),
    escurecer: int = 0,
) -> pygame.Surface | None:
    """Carrega uma imagem cobrindo 'tamanho' (mantém proporção, corta o centro)."""
    if not caminho:
        return None
    chave = ("fundo", caminho, tamanho, escurecer)
    if chave in _cache:
        return _cache[chave]

    img = _carregar_imagem(caminho, alpha=False)
    if img is None:
        return None

    larg_alvo, alt_alvo = tamanho
    escala = max(larg_alvo / img.get_width(), alt_alvo / img.get_height())
    nova = (max(1, round(img.get_width() * escala)), max(1, round(img.get_height() * escala)))
    img = pygame.transform.smoothscale(img, nova)
    corte = pygame.Rect(0, 0, larg_alvo, alt_alvo)
    corte.center = (nova[0] // 2, nova[1] // 2)
    fundo = img.subsurface(corte).copy()

    if escurecer > 0:
        fundo.fill((escurecer, escurecer, escurecer), special_flags=pygame.BLEND_RGB_SUB)

    _cache[chave] = fundo
    return fundo


def carregar_textura_obstaculo(
    caminho: str | None,
    tamanho: tuple[int, int] = (24, 24),
) -> pygame.Surface | None:
    """Carrega uma textura quadrada para ladrilhamento de obstáculos e paredes com cache."""
    if not caminho:
        return None
    caminho = resolver_caminho_asset(caminho)
    if not os.path.exists(caminho_absoluto(caminho)):
        return None
    chave = ("textura_obstaculo", caminho, tamanho)
    if chave in _cache:
        return _cache[chave]

    img = _carregar_imagem(caminho, alpha=False)
    if img is None:
        return None

    if img.get_size() != tamanho:
        img = pygame.transform.scale(img, tamanho)

    _cache[chave] = img
    return img

