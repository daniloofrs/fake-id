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


_cache_silhuetas: dict[tuple, pygame.Surface] = {}


def carregar_frames_walk_inimigo(
    caminho_base: str | None,
    altura: int = 42,
    max_frames: int = 4,
) -> list[pygame.Surface] | None:
    """
    Carrega o ciclo de caminhada (walk frames) dedicado para um inimigo.
    Procura por variações de arquivo com sufixos _walk_0, _walk_1, etc.
    Exemplos:
      assets/Personagens/walk/infectado_walk_0.png
      assets/Personagens/walk/Infectado - Fase 1_walk_0.png
      assets/Personagens/Infectado - Fase 1_walk_0.png
    Retorna a lista de frames carregados (se houver pelo menos 2 frames válidos) ou None.
    """
    if not caminho_base:
        return None

    nome_completo = os.path.basename(caminho_base)
    nome_sem_ext = os.path.splitext(nome_completo)[0]
    diretorio = os.path.dirname(caminho_base) or "assets/Personagens"

    prefixos = [
        nome_sem_ext,
        nome_sem_ext.lower(),
        nome_sem_ext.split(" - ")[0].strip().lower(),
        nome_sem_ext.split(" - ")[0].strip().lower().replace(" ", "_"),
        nome_sem_ext.replace(" - ", "_").replace(" ", "_").lower(),
    ]
    if "shadow" in nome_sem_ext.lower() or "clone" in nome_sem_ext.lower():
        prefixos.extend(["clone_sombrio", "shadow_mclovin", "shadow"])
    pastas = [
        os.path.join(diretorio, "walk").replace("\\", "/"),
        diretorio.replace("\\", "/"),
        "assets/Personagens/walk",
        "assets/Personagens",
    ]

    for pasta in pastas:
        for pref in prefixos:
            frames: list[pygame.Surface] = []
            for i in range(max_frames):
                cand1 = f"{pasta}/{pref}_walk_{i}.png"
                cand2 = f"{pasta}/{pref}_{i}.png"
                f = None
                if os.path.isfile(caminho_absoluto(cand1)):
                    f = carregar_sprite(cand1, altura)
                elif os.path.isfile(caminho_absoluto(cand2)):
                    f = carregar_sprite(cand2, altura)

                if f is not None:
                    frames.append(f)
                else:
                    break

            if len(frames) >= 2:
                return frames

    return None


def carregar_frames_attack_inimigo(
    caminho_base: str | None,
    altura: int = 42,
    max_frames: int = 4,
) -> list[pygame.Surface] | None:
    """
    Carrega o ciclo de ataque (attack frames) dedicado para um inimigo.
    Procura por variações de arquivo com sufixos _attack_0, _attack_1, etc.
    Exemplos:
      assets/Personagens/attack/infectado_attack_0.png
      assets/Personagens/attack/Infectado - Fase 1_attack_0.png
      assets/Personagens/Infectado - Fase 1_attack_0.png
    Retorna a lista de frames carregados (se houver pelo menos 2 frames válidos) ou None.
    """
    if not caminho_base:
        return None

    nome_completo = os.path.basename(caminho_base)
    nome_sem_ext = os.path.splitext(nome_completo)[0]
    diretorio = os.path.dirname(caminho_base) or "assets/Personagens"

    prefixos = [
        nome_sem_ext,
        nome_sem_ext.lower(),
        nome_sem_ext.split(" - ")[0].strip().lower(),
        nome_sem_ext.split(" - ")[0].strip().lower().replace(" ", "_"),
        nome_sem_ext.replace(" - ", "_").replace(" ", "_").lower(),
    ]
    if "shadow" in nome_sem_ext.lower() or "clone" in nome_sem_ext.lower():
        prefixos.extend(["clone_sombrio", "shadow_mclovin", "shadow"])
    pastas = [
        os.path.join(diretorio, "attack").replace("\\", "/"),
        diretorio.replace("\\", "/"),
        "assets/Personagens/attack",
        "assets/Personagens",
    ]

    for pasta in pastas:
        for pref in prefixos:
            frames: list[pygame.Surface] = []
            for i in range(max_frames):
                cand1 = f"{pasta}/{pref}_attack_{i}.png"
                cand2 = f"{pasta}/{pref}_{i}.png"
                f = None
                if os.path.isfile(caminho_absoluto(cand1)):
                    f = carregar_sprite(cand1, altura)
                elif os.path.isfile(caminho_absoluto(cand2)):
                    f = carregar_sprite(cand2, altura)

                if f is not None:
                    frames.append(f)
                else:
                    break

            if len(frames) >= 2:
                return frames

    return None


def silhueta(sprite: pygame.Surface, cor: tuple[int, int, int]) -> pygame.Surface:
    """Versão chapada do sprite em uma única cor (usada no flash de dano)."""
    chave = ("silhueta", id(sprite), cor)
    if chave in _cache_silhuetas:
        return _cache_silhuetas[chave]
    # Se o cache de silhuetas temporárias crescer, limpa resíduos de IDs reciclados
    if len(_cache_silhuetas) > 300:
        _cache_silhuetas.clear()
    mascara = pygame.mask.from_surface(sprite)
    surf_silhueta = mascara.to_surface(setcolor=(*cor, 255), unsetcolor=(0, 0, 0, 0))
    _cache_silhuetas[chave] = surf_silhueta
    return surf_silhueta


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


def gerar_fundo_quarto_fogell(tamanho: tuple[int, int] = (640, 360)) -> pygame.Surface:
    """
    Gera cenário aconchegante em pixel art procedural para o Quarto de Fogell (Fase 0).
    Assoalho de madeira, tapete retrô, móveis detalhados, monitor CRT e pôsteres.
    """
    chave = ("fundo_quarto_fogell", tamanho)
    if chave in _cache and _cache[chave] is not None:
        return _cache[chave]

    w, h = tamanho
    surf = pygame.Surface((w, h))
    surf.fill((30, 24, 38))  # Cor ambiente de quarto à noite

    # 1. Assoalho de madeira (tábuas horizontais com variação de cor e rejunte)
    largura_tabua = 16
    cores_madeira = [(68, 48, 32), (76, 54, 36), (62, 44, 28), (82, 58, 40)]
    for y in range(32, h, largura_tabua):
        cor_tabua = cores_madeira[(y // largura_tabua) % len(cores_madeira)]
        pygame.draw.rect(surf, cor_tabua, (0, y, w, largura_tabua))
        pygame.draw.line(surf, (42, 30, 20), (0, y + largura_tabua - 1), (w, y + largura_tabua - 1))
        # Juntas verticais intercaladas
        offset = 48 if (y // largura_tabua) % 2 == 0 else 0
        for x in range(offset, w, 96):
            pygame.draw.line(surf, (42, 30, 20), (x, y), (x, y + largura_tabua - 1))

    # 2. Faixa da parede superior com rodapé
    pygame.draw.rect(surf, (46, 36, 56), (0, 0, w, 48))
    pygame.draw.rect(surf, (90, 70, 50), (0, 46, w, 4))   # Rodapé de madeira
    pygame.draw.line(surf, (120, 95, 70), (0, 46), (w, 46))

    # Pôster "HAWAII" na parede
    pygame.draw.rect(surf, (20, 18, 26), (120, 8, 44, 32))
    pygame.draw.rect(surf, (40, 150, 220), (122, 10, 40, 28))
    pygame.draw.circle(surf, (255, 210, 40), (142, 20), 8)   # Sol havaiano
    pygame.draw.rect(surf, (230, 80, 40), (122, 30, 40, 8))   # Faixa pôr do sol

    # Pôster "SUPERBAD / McLovin"
    pygame.draw.rect(surf, (20, 18, 26), (360, 8, 36, 32))
    pygame.draw.rect(surf, (230, 220, 190), (362, 10, 32, 28))
    pygame.draw.rect(surf, (40, 40, 50), (372, 14, 12, 16))   # Silhueta de óculos

    # 3. Tapete central retrô geométrico
    tapete_rect = pygame.Rect(140, 140, 240, 140)
    pygame.draw.rect(surf, (110, 35, 45), tapete_rect, border_radius=4)
    pygame.draw.rect(surf, (160, 50, 60), tapete_rect.inflate(-8, -8), border_radius=3)
    pygame.draw.rect(surf, (230, 180, 80), tapete_rect.inflate(-16, -16), 2, border_radius=2)
    # Detalhe central no tapete
    pygame.draw.polygon(surf, (230, 180, 80), [
        (tapete_rect.centerx, tapete_rect.centery - 24),
        (tapete_rect.centerx + 36, tapete_rect.centery),
        (tapete_rect.centerx, tapete_rect.centery + 24),
        (tapete_rect.centerx - 36, tapete_rect.centery),
    ], 2)

    # 4. Cama de solteiro (canto superior esquerdo)
    cama_x, cama_y, cama_w, cama_h = 40, 48, 88, 96
    pygame.draw.rect(surf, (50, 35, 25), (cama_x - 2, cama_y - 2, cama_w + 4, cama_h + 4)) # Estrutura
    pygame.draw.rect(surf, (40, 70, 140), (cama_x, cama_y, cama_w, cama_h))                # Cobertor azul
    pygame.draw.rect(surf, (60, 95, 180), (cama_x, cama_y + 24, cama_w, cama_h - 24))      # Dobra
    pygame.draw.rect(surf, (235, 235, 240), (cama_x + 8, cama_y + 4, 32, 20), border_radius=2) # Travesseiro

    # 5. Escrivaninha de computador e monitor CRT (topo centro-direita)
    mesa_x, mesa_y, mesa_w, mesa_h = 340, 48, 108, 48
    pygame.draw.rect(surf, (85, 60, 42), (mesa_x, mesa_y, mesa_w, mesa_h))
    pygame.draw.rect(surf, (110, 80, 55), (mesa_x + 2, mesa_y + 2, mesa_w - 4, mesa_h - 4))
    # Monitor CRT retrô bege
    pygame.draw.rect(surf, (180, 175, 160), (mesa_x + 36, mesa_y + 6, 36, 26), border_radius=2)
    pygame.draw.rect(surf, (20, 80, 50), (mesa_x + 40, mesa_y + 10, 28, 18))  # Tela verde CRT
    pygame.draw.line(surf, (80, 255, 140), (mesa_x + 44, mesa_y + 16), (mesa_x + 62, mesa_y + 16)) # Texto DOS
    # Teclado e mouse
    pygame.draw.rect(surf, (190, 185, 170), (mesa_x + 38, mesa_y + 36, 28, 8))
    pygame.draw.rect(surf, (200, 195, 180), (mesa_x + 70, mesa_y + 38, 6, 8))

    # 6. Guarda-roupa de madeira (canto superior direito)
    gr_x, gr_y, gr_w, gr_h = 500, 48, 84, 44
    pygame.draw.rect(surf, (55, 38, 26), (gr_x, gr_y, gr_w, gr_h))
    pygame.draw.line(surf, (35, 24, 16), (gr_x + gr_w // 2, gr_y), (gr_x + gr_w // 2, gr_y + gr_h), 2)
    # Puxadores dourados
    pygame.draw.circle(surf, (240, 200, 60), (gr_x + gr_w // 2 - 6, gr_y + 22), 2)
    pygame.draw.circle(surf, (240, 200, 60), (gr_x + gr_w // 2 + 6, gr_y + 22), 2)

    # 7. Estante de quadrinhos e fitas VHS (canto inferior esquerdo)
    est_x, est_y, est_w, est_h = 40, 252, 72, 76
    pygame.draw.rect(surf, (70, 50, 35), (est_x, est_y, est_w, est_h))
    for iy in (est_y + 18, est_y + 38, est_y + 58):
        pygame.draw.line(surf, (45, 30, 20), (est_x, iy), (est_x + est_w, iy), 2)
        # Lombadas de livros coloridos
        for ix in range(est_x + 4, est_x + est_w - 6, 7):
            cor_livro = [(190, 40, 40), (40, 120, 200), (220, 180, 30), (50, 160, 60)][(ix // 7) % 4]
            pygame.draw.rect(surf, cor_livro, (ix, iy - 14, 5, 14))

    _cache[chave] = surf
    return surf


def carregar_portal_dr_estranho(tamanho: tuple[int, int] = (128, 128), angulo: float = 0.0) -> pygame.Surface | None:
    """Carrega o portal místico do Dr. Estranho com redimensionamento e rotação suave."""
    caminho = caminho_absoluto("assets/efeitos/portal_dr_estranho.png")
    base = None
    if os.path.isfile(caminho):
        chave_base = ("portal_dr_estranho_base", tamanho)
        if chave_base in _cache:
            base = _cache[chave_base]
        else:
            try:
                img = pygame.image.load(caminho)
                img = img.convert_alpha() if pygame.display.get_surface() else img
                base = pygame.transform.smoothscale(img, tamanho)
                _cache[chave_base] = base
            except Exception:
                base = None

    if base is None:
        # Fallback procedural: vórtice circular de fogo místico
        surf = pygame.Surface(tamanho, pygame.SRCALPHA)
        cx, cy = tamanho[0] // 2, tamanho[1] // 2
        raio = min(cx, cy) - 4
        pygame.draw.circle(surf, (255, 140, 20, 220), (cx, cy), raio, 4)
        pygame.draw.circle(surf, (255, 215, 60, 240), (cx, cy), max(2, raio - 2), 2)
        pygame.draw.circle(surf, (15, 10, 25, 230), (cx, cy), max(1, raio - 5))
        base = surf

    if angulo != 0.0:
        rot = pygame.transform.rotate(base, angulo)
        return rot
    return base


def carregar_frame_video_intro(indice: int, ato: int = 1) -> pygame.Surface | None:
    """Carrega um quadro pré-renderizado dos vídeos de abertura dos Atos 1 a 4."""
    if ato == 1:
        max_frames = 144
        pasta = "assets/videos/intro_frames"
    else:
        max_frames = 192
        pasta = f"assets/videos/intro_ato_{ato}_frames"
    idx_seguro = max(1, min(max_frames, indice))
    caminho_rel = f"{pasta}/frame_{idx_seguro:04d}.jpg"
    caminho_abs = caminho_absoluto(caminho_rel)
    if not os.path.isfile(caminho_abs):
        return None
    chave = ("video_intro_frame", ato, idx_seguro)
    if chave in _cache:
        return _cache[chave]
    try:
        img = pygame.image.load(caminho_abs)
        surf = img.convert() if pygame.display.get_surface() else img
        chaves_video = [k for k in _cache if isinstance(k, tuple) and k[0] == "video_intro_frame"]
        if len(chaves_video) > 60:
            for k_antiga in chaves_video[:30]:
                _cache.pop(k_antiga, None)
        _cache[chave] = surf
        return surf
    except Exception:
        return None


def carregar_fundo_cena_final_uniesp(tamanho: tuple[int, int] = (640, 360)) -> pygame.Surface | None:
    """Carrega o fundo cinematográfico do Laboratório da UNIESP (gerado pelo Nano Banana)."""
    return carregar_fundo(caminho_absoluto("assets/backgrounds/cena_final_uniesp_lab.jpg"), tamanho=tamanho)


def carregar_fundo_cena_final_vacuo(tamanho: tuple[int, int] = (640, 360)) -> pygame.Surface | None:
    """Carrega o fundo cinematográfico do Vácuo Cósmico Multiversal (gerado pelo Nano Banana)."""
    return carregar_fundo(caminho_absoluto("assets/backgrounds/cena_final_vacuo_multiversal.jpg"), tamanho=tamanho)


def carregar_logo_fake_id(tamanho: tuple[int, int] = (156, 48)) -> pygame.Surface | None:
    """Carrega o logotipo oficial do jogo no estilo Superbad (Cooper Black 2D Flat)."""
    img = _carregar_imagem(caminho_absoluto("assets/ui/logo_fake_id_superbad.png"), alpha=True)
    if img:
        if tamanho and img.get_size() != tamanho:
            return pygame.transform.smoothscale(img, tamanho)
        return img
    return None





def carregar_logo_lockup_compacto(tamanho: tuple[int, int] = (96, 27)) -> pygame.Surface | None:
    """Carrega o lockup oficial FAKE ID em proporcao compacta para menus internos."""
    img = _carregar_imagem(caminho_absoluto("assets/ui/fake_id_logo_lockup.png"), alpha=True)
    if img:
        if tamanho and img.get_size() != tamanho:
            return pygame.transform.smoothscale(img, tamanho)
        return img
    return None


def carregar_simbolo_fake_id(tamanho: tuple[int, int] = (32, 32)) -> pygame.Surface | None:
    """Carrega o simbolo monolitico F-ID para badges, HUD e carimbos."""
    img = _carregar_imagem(caminho_absoluto("assets/ui/fake_id_symbol.png"), alpha=True)
    if img:
        if tamanho and img.get_size() != tamanho:
            return pygame.transform.smoothscale(img, tamanho)
        return img
    return None


def carregar_fundo_safe_room(tamanho: tuple[int, int] = (640, 360)) -> pygame.Surface | None:
    """Carrega o cenário 16-bit do Sanctum Sanctorum para a Safe Room Multiversal."""
    return carregar_fundo(caminho_absoluto("assets/backgrounds/safe_room_sanctum.jpg"), tamanho=tamanho)


def carregar_fundo_abertura(ato: int, tamanho: tuple[int, int] = (640, 360)) -> pygame.Surface | None:
    """Carrega o key-art 16-bit correspondente ao ato (1 a 3) da abertura pré-menu."""
    idx = max(1, min(3, int(ato)))
    return carregar_fundo(caminho_absoluto(f"assets/backgrounds/abertura_ato_{idx}.jpg"), tamanho=tamanho)
