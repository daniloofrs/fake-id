"""
Módulo de Interface do Usuário (UI) para McLovin: Multiverso 8-Bit.
Projetado para renderização estrita na resolução lógica de 320x180 pixels.
Todo texto é renderizado SEM antialias para manter o visual de pixel art
quando a tela é ampliada em escala inteira (6x em Full HD).
"""

from __future__ import annotations

import math
from typing import Any
import pygame

LARGURA = 320
ALTURA = 180

BRANCO = (255, 255, 255)
SOMBRA = (8, 8, 12)
AMARELO = (241, 196, 15)
CIANO = (0, 230, 255)
VERDE = (46, 204, 113)
VERMELHO = (231, 76, 60)
CINZA = (150, 158, 170)


def _fonte(nome: str, tamanho: int, negrito: bool) -> pygame.font.Font:
    """Tahoma (nítida sem antialias); cai para a fonte padrão do pygame se faltar."""
    try:
        if pygame.font.match_font(nome):
            return pygame.font.SysFont(nome, tamanho, bold=negrito)
    except Exception:
        pass
    fonte = pygame.font.Font(None, tamanho + 4)
    fonte.set_bold(negrito)
    return fonte


class UI:
    def __init__(self) -> None:
        """
        Inicializa fontes adequadas para a escala lógica 320x180:
        - fonte_pequena: HUD e textos secundários
        - fonte_media: subtítulos e instruções
        - fonte_grande: títulos de telas
        - fonte_titulo: título do jogo no menu
        """
        self.fonte_hud = _fonte("tahoma", 8, False)
        self.fonte_hud_bold = _fonte("tahoma", 8, True)
        self.fonte_pequena = _fonte("tahoma", 11, False)
        self.fonte_media = _fonte("tahoma", 11, True)
        self.fonte_grande = _fonte("tahoma", 16, True)
        self.fonte_titulo = _fonte("tahoma", 22, True)

    # ------------------------------------------------------------------ utilitários
    def _texto(
        self,
        surface: pygame.Surface,
        texto: str,
        fonte: pygame.font.Font,
        cor: tuple[int, int, int],
        sombra: bool = True,
        **posicao: Any,
    ) -> pygame.Rect:
        """Renderiza texto sem antialias, com sombra de 1px. Ex: center=(160, 90)."""
        img = fonte.render(texto, False, cor)
        rect = img.get_rect(**posicao)
        if sombra:
            surface.blit(fonte.render(texto, False, SOMBRA), rect.move(1, 1))
        surface.blit(img, rect)
        return rect

    def _overlay(self, surface: pygame.Surface, cor_rgba: tuple[int, int, int, int]) -> None:
        camada = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        camada.fill(cor_rgba)
        surface.blit(camada, (0, 0))

    def _moldura(self, surface: pygame.Surface, rect: pygame.Rect, cor: tuple[int, int, int]) -> None:
        """Moldura dupla estilo 8-bit com cantos recortados."""
        painel = pygame.Surface(rect.size, pygame.SRCALPHA)
        painel.fill((10, 10, 16, 200))
        surface.blit(painel, rect)
        pygame.draw.rect(surface, cor, rect, 1)
        pygame.draw.rect(surface, SOMBRA, rect.inflate(-4, -4), 1)
        for canto in (rect.topleft, (rect.right - 1, rect.top), (rect.left, rect.bottom - 1),
                      (rect.right - 1, rect.bottom - 1)):
            surface.set_at(canto, SOMBRA)

    # ------------------------------------------------------------------ HUD
    def desenhar_hud(
        self,
        surface: pygame.Surface,
        player: Any,
        id_fase: int,
        nome_fase: str,
        inimigos_derrotados: int = 0,
        inimigos_total: int = 0,
    ) -> None:
        """
        Desenha o HUD superior (faixa compacta de 14px):
        - Barra de vida sutil (38x6 px) + 'HP v/max'
        - 'Fase N: Nome' no centro
        - 'Inim D/T' e 'Frag X/10' à direita com fonte reduzida
        """
        faixa = pygame.Surface((LARGURA, 14), pygame.SRCALPHA)
        faixa.fill((10, 12, 16, 210))
        surface.blit(faixa, (0, 0))
        pygame.draw.line(surface, (45, 48, 58), (0, 14), (LARGURA - 1, 14))

        # 1. Barra de vida compacta
        vida = max(0, int(getattr(player, "vida", 0)))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        proporcao = max(0.0, min(1.0, vida / vida_max))
        cor_vida = VERDE if proporcao > 0.5 else AMARELO if proporcao > 0.25 else VERMELHO

        barra = pygame.Rect(4, 4, 38, 6)
        pygame.draw.rect(surface, (30, 32, 38), barra)
        preenchido = round((barra.width - 2) * proporcao)
        if preenchido > 0:
            pygame.draw.rect(surface, cor_vida, (barra.x + 1, barra.y + 1, preenchido, barra.height - 2))
        pygame.draw.rect(surface, (180, 185, 200), barra, 1)

        rect_hp = self._texto(surface, f"HP {vida}/{vida_max}", self.fonte_hud, BRANCO,
                              midleft=(barra.right + 4, 7))

        # 2. Lado direito: fragmentos e contagem de inimigos
        rect_frag = self._texto(surface, f"Frag {getattr(player, 'fragmentos', 0)}/10",
                                self.fonte_hud, CIANO, midright=(LARGURA - 4, 7))
        limite_direito = rect_frag.left
        if inimigos_total > 0:
            rect_ini = self._texto(surface, f"Inim {inimigos_derrotados}/{inimigos_total}",
                                   self.fonte_hud, (240, 110, 100), midright=(rect_frag.left - 8, 7))
            limite_direito = rect_ini.left

        # 3. Fase no centro
        espaco_esq, espaco_dir = rect_hp.right + 6, limite_direito - 6
        texto_fase = f"Fase {id_fase}: {nome_fase}"
        if self.fonte_hud.size(texto_fase)[0] > espaco_dir - espaco_esq:
            texto_fase = f"Fase {id_fase}"
        self._texto(surface, texto_fase, self.fonte_hud, (215, 220, 225),
                    center=((espaco_esq + espaco_dir) // 2, 7))

    # ------------------------------------------------------------------ telas
    def desenhar_menu(
        self,
        surface: pygame.Surface,
        fundo: pygame.Surface | None = None,
        tick: int = 0,
        player: Any = None,
        opcao_selecionada: int = 0,
        tem_save: bool = False,
        dados_save: dict | None = None,
    ) -> None:
        """
        Tela inicial caprichada com estética retrô 8-bit, estrelas flutuantes,
        logo dimensional estilizada, opções com cursor navegável e status do save.
        """
        surface.fill((10, 12, 20))

        # Camada de estrelas com duas velocidades (efeito de profundidade e parallax)
        for i in range(30):
            vel_estrela = 2 if i % 3 == 0 else 1
            sx = (i * 31 + (tick // (4 // vel_estrela)) * (1 if i % 2 == 0 else -1)) % LARGURA
            sy = (i * 23 + tick // 5) % (ALTURA - 12)
            brilho = 120 + int(90 * math.sin((tick + i * 13) * 0.08))
            cor_est = (brilho, min(255, brilho + 30), 255) if vel_estrela == 2 else (brilho - 30, brilho - 30, brilho)
            surface.set_at((sx, sy), cor_est)

        # Grade cibernética retrô na base
        for gy in range(130, ALTURA, 10):
            pygame.draw.line(surface, (18, 25, 45), (0, gy), (LARGURA, gy), 1)

        # Moldura estética externa com cantos de neon ciano
        pygame.draw.rect(surface, (35, 50, 80), (5, 5, LARGURA - 10, ALTURA - 10), 1)
        for cx, cy in [(6, 6), (LARGURA - 10, 6), (6, ALTURA - 10), (LARGURA - 10, ALTURA - 10)]:
            pygame.draw.rect(surface, (0, 230, 255), (cx, cy, 4, 4))

        # Título principal estilizado com flutuação dimensional e sombra
        flutua = 1 if (tick // 25) % 2 else 0
        y_logo = 26 + flutua

        # Sombra projetada e texto principal neon
        self._texto(surface, "FAKE ID", self.fonte_titulo, (12, 14, 24), center=(LARGURA // 2 + 2, y_logo + 2), sombra=False)
        self._texto(surface, "FAKE ID", self.fonte_titulo, AMARELO, center=(LARGURA // 2, y_logo))
        self._texto(surface, "MULTIVERSO 8-BIT", self.fonte_grande, CIANO, center=(LARGURA // 2, y_logo + 21))

        # Badge decorativa "DOC. 616"
        badge = pygame.Rect(LARGURA // 2 + 56, y_logo - 8, 42, 10)
        pygame.draw.rect(surface, (210, 45, 45), badge)
        pygame.draw.rect(surface, (255, 200, 200), badge, 1)
        self._texto(surface, "DOC. 616", self.fonte_hud, BRANCO, center=badge.center, sombra=False)

        # --- Ilustração Retrô da Carteira Falsa (Lado Esquerdo) ---
        id_rect = pygame.Rect(14, 60, 56, 74)
        pygame.draw.rect(surface, (25, 30, 48), id_rect)
        pygame.draw.rect(surface, (0, 230, 255), id_rect, 1)
        # Cabeçalho da licença
        pygame.draw.rect(surface, (30, 80, 150), (id_rect.x + 1, id_rect.y + 1, id_rect.width - 2, 9))
        self._texto(surface, "HAWAII", self.fonte_hud, BRANCO, center=(id_rect.centerx, id_rect.y + 5), sombra=False)

        # Foto / Avatar do McLovin
        foto_rect = pygame.Rect(id_rect.x + 14, id_rect.y + 13, 28, 34)
        pygame.draw.rect(surface, (12, 16, 26), foto_rect)
        pygame.draw.rect(surface, (60, 80, 120), foto_rect, 1)

        # Renderiza sprite do McLovin no card com animação suave de respiração
        if player and getattr(player, "sprite", None):
            spr = player.sprite
            bob = 1 if (tick // 30) % 2 else 0
            spr_pos = (foto_rect.centerx - spr.get_width() // 2, foto_rect.bottom - spr.get_height() - 2 + bob)
            surface.blit(spr, spr_pos)
        else:
            # Silhueta estilizada caso sprite não esteja disponível
            pygame.draw.circle(surface, (241, 196, 15), (foto_rect.centerx, foto_rect.y + 10), 6)
            pygame.draw.rect(surface, (241, 196, 15), (foto_rect.centerx - 8, foto_rect.y + 17, 16, 14))

        # Texto do documento
        self._texto(surface, "McLOVIN", self.fonte_hud_bold, AMARELO, center=(id_rect.centerx, id_rect.y + 52), sombra=False)
        self._texto(surface, "06/03/1981", self.fonte_hud, (180, 190, 210), center=(id_rect.centerx, id_rect.y + 61), sombra=False)
        self._texto(surface, "LIC: 01-47", self.fonte_hud, (120, 140, 165), center=(id_rect.centerx, id_rect.y + 69), sombra=False)

        # Opções do Menu com cursor navegável centralizado
        opcoes = [
            ("NOVO JOGO", True),
            ("CONTINUAR", tem_save),
            ("SELEÇÃO DE FASES", tem_save),
            ("CONFIGURAÇÕES", True),
            ("SAIR", True),
        ]

        y_base = 65
        espaco_opcoes = 14

        for idx, (nome, habilitada) in enumerate(opcoes):
            y_item = y_base + idx * espaco_opcoes
            selecionado = (idx == opcao_selecionada)

            if not habilitada:
                cor_item = (70, 75, 85)
            elif selecionado:
                cor_item = BRANCO
            else:
                cor_item = (170, 175, 190)

            # Cursor animado piscante com glow de fundo
            if selecionado:
                cursor_pulso = 2 if (tick // 15) % 2 == 0 else 0
                x_cursor = LARGURA // 2 - 58 - cursor_pulso
                pygame.draw.polygon(surface, CIANO, [(x_cursor, y_item - 3), (x_cursor + 5, y_item), (x_cursor, y_item + 3)])
                faixa_sel = pygame.Surface((114, 11), pygame.SRCALPHA)
                faixa_sel.fill((0, 230, 255, 35))
                surface.blit(faixa_sel, (LARGURA // 2 - 54, y_item - 5))

            self._texto(surface, nome, self.fonte_pequena if selecionado else self.fonte_hud_bold, cor_item, center=(LARGURA // 2 + 3, y_item))

        # Detalhes do save ativo se existir
        if tem_save and dados_save:
            fase_salva = dados_save.get("fase_atual", 1)
            frags = dados_save.get("player", {}).get("fragmentos", 0)
            resumo_save = f"Progresso: Fase {fase_salva}  |  Fragmentos: {frags}/10"
            self._texto(surface, resumo_save, self.fonte_hud, (80, 220, 140), center=(LARGURA // 2, 145))
        else:
            self._texto(surface, "Um documento falso. Onze dimensões.", self.fonte_hud, CINZA, center=(LARGURA // 2, 145))

        # Rodapé de instruções
        self._texto(surface, "W/S ou Setas: Navegar   ENTER/ESPAÇO: Escolher   F11: Tela Cheia",
                    self.fonte_hud, (100, 110, 130), center=(LARGURA // 2, 168))

    def desenhar_selecao_fases(
        self,
        surface: pygame.Surface,
        maior_fase_desbloqueada: int,
        fase_selecionada: int,
        tick: int = 0,
    ) -> None:
        """Tela de seleção de fases em grade elegante 8-bit."""
        surface.fill((12, 15, 24))
        pygame.draw.rect(surface, (0, 230, 255), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        self._texto(surface, "SELEÇÃO DE DIMENSÕES", self.fonte_grande, CIANO, center=(LARGURA // 2, 16))
        self._texto(surface, "Escolha uma dimensão desbloqueada", self.fonte_hud, CINZA, center=(LARGURA // 2, 28))

        nomes_fases = {
            1: "The Last of Us",
            2: "God of War",
            3: "Minecraft",
            4: "FNAF",
            5: "Sonic",
            6: "Vingadores",
            7: "Slasher",
            8: "Clube da Luta",
            9: "Toy Story",
            10: "Jurassic Park",
            11: "Street Fighter (Boss)",
        }

        # Grade em 2 colunas
        col1_x = 24
        col2_x = 168
        y_ini = 38
        h_item = 18

        for f in range(1, 12):
            col = col1_x if f <= 6 else col2_x
            row = (f - 1) if f <= 6 else (f - 7)
            y_item = y_ini + row * h_item

            desbloqueada = f <= maior_fase_desbloqueada
            selecionada = (f == fase_selecionada)

            caixa = pygame.Rect(col, y_item, 128, 16)
            if selecionada:
                pygame.draw.rect(surface, (30, 70, 110), caixa)
                pygame.draw.rect(surface, AMARELO, caixa, 1)
            else:
                pygame.draw.rect(surface, (18, 22, 34), caixa)
                pygame.draw.rect(surface, (40, 50, 70), caixa, 1)

            if desbloqueada:
                cor_txt = BRANCO if selecionada else (200, 205, 215)
                texto = f"{f:02d}. {nomes_fases.get(f, '')}"
            else:
                cor_txt = (80, 85, 95)
                texto = f"{f:02d}. [Bloqueada]"

            self._texto(surface, texto, self.fonte_hud, cor_txt, midleft=(caixa.x + 4, caixa.centery))

        self._texto(surface, "Setas/WASD: Selecionar   ENTER: Iniciar   ESC: Voltar ao Menu",
                    self.fonte_hud, (120, 130, 150), center=(LARGURA // 2, 168))

    def desenhar_configuracoes(
        self,
        surface: pygame.Surface,
        screenshake_ativo: bool,
        opcao_config: int = 0,
        tick: int = 0,
    ) -> None:
        """Tela simples e elegante de configurações de acessibilidade."""
        surface.fill((12, 14, 22))
        pygame.draw.rect(surface, (60, 80, 120), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        self._texto(surface, "CONFIGURAÇÕES", self.fonte_grande, AMARELO, center=(LARGURA // 2, 26))

        itens = [
            ("SCREENSHAKE (TREMOR)", "LIGADO" if screenshake_ativo else "DESLIGADO"),
            ("TELA CHEIA", "F11 no Teclado"),
            ("VOLTAR", ""),
        ]

        for idx, (titulo, val) in enumerate(itens):
            y = 65 + idx * 24
            sel = (idx == opcao_config)
            cor = BRANCO if sel else (170, 180, 195)
            if sel:
                self._texto(surface, ">", self.fonte_pequena, CIANO, midright=(LARGURA // 2 - 60, y))
            self._texto(surface, titulo, self.fonte_pequena, cor, midleft=(LARGURA // 2 - 50, y))
            if val:
                cor_val = VERDE if val == "LIGADO" else (220, 100, 100) if val == "DESLIGADO" else CIANO
                self._texto(surface, val, self.fonte_pequena, cor_val, midright=(LARGURA // 2 + 75, y))

        self._texto(surface, "W/S para mover   ESPAÇO/ENTER para alternar   ESC voltar",
                    self.fonte_hud, (120, 130, 150), center=(LARGURA // 2, 162))

    def desenhar_vitoria(
        self,
        surface: pygame.Surface,
        id_fase: int,
        nome_fase: str,
        recompensa: dict,
        recompensa_aplicada: bool = True,
    ) -> None:
        """
        Tela de vitória: título, fragmento recuperado e recompensas recebidas
        (ou aviso de que a recompensa já tinha sido obtida).
        """
        self._overlay(surface, (6, 18, 12, 170))
        painel = pygame.Rect(24, 22, LARGURA - 48, ALTURA - 44)
        self._moldura(surface, painel, VERDE)

        self._texto(surface, "FASE CONCLUÍDA!", self.fonte_grande, VERDE, center=(LARGURA // 2, 40))
        self._texto(surface, f"Fase {id_fase}: {nome_fase}", self.fonte_pequena, (180, 220, 195),
                    center=(LARGURA // 2, 58))
        self._texto(surface, "Fragmento Dimensional Recuperado!", self.fonte_media, CIANO,
                    center=(LARGURA // 2, 76))

        if recompensa_aplicada:
            partes = []
            for chave, valor in recompensa.get("atributos", {}).items():
                if chave == "vida_max":
                    partes.append(f"+{valor} Vida Máxima")
                elif chave == "resistencia":
                    partes.append(f"+{round(valor * 100)}% Resistência")
                elif chave == "ataque":
                    partes.append(f"+{valor} Ataque")
                elif chave == "vel":
                    partes.append(f"+{valor} Velocidade")
                else:
                    partes.append(f"+{valor} {chave.capitalize()}")
            partes += [str(i) for i in recompensa.get("itens", [])]
            partes += [str(m) for m in recompensa.get("mascotes", [])]

            self._texto(surface, "Recompensas:", self.fonte_pequena, AMARELO, center=(LARGURA // 2, 98))
            self._texto(surface, ", ".join(partes) if partes else "Nenhuma", self.fonte_media, BRANCO,
                        center=(LARGURA // 2, 112))
        else:
            self._texto(surface, "Recompensa já obtida anteriormente.", self.fonte_pequena, CINZA,
                        center=(LARGURA // 2, 104))

        self._texto(surface, "ENTER ou ESPAÇO para continuar", self.fonte_pequena, (200, 200, 200),
                    center=(LARGURA // 2, 140))

    def desenhar_game_over(self, surface: pygame.Surface) -> None:
        """Tela de Game Over com instrução para reiniciar a fase."""
        self._overlay(surface, (40, 4, 4, 175))
        painel = pygame.Rect(40, 40, LARGURA - 80, ALTURA - 80)
        self._moldura(surface, painel, (192, 57, 43))

        self._texto(surface, "VOCÊ MORREU", self.fonte_grande, VERMELHO, center=(LARGURA // 2, 66))
        self._texto(surface, "Pressione R para reiniciar a fase", self.fonte_media, BRANCO,
                    center=(LARGURA // 2, 92))
        self._texto(surface, "Seus atributos conquistados foram mantidos.", self.fonte_pequena,
                    (190, 150, 150), center=(LARGURA // 2, 114))

    def desenhar_pausa(self, surface: pygame.Surface) -> None:
        """Tela de pausa."""
        self._overlay(surface, (0, 0, 0, 150))
        painel = pygame.Rect(80, 55, LARGURA - 160, ALTURA - 110)
        self._moldura(surface, painel, AMARELO)
        self._texto(surface, "PAUSADO", self.fonte_grande, AMARELO, center=(LARGURA // 2, 76))
        self._texto(surface, "ESC  continuar", self.fonte_pequena, BRANCO, center=(LARGURA // 2, 98))
        self._texto(surface, "Q  voltar ao menu", self.fonte_pequena, BRANCO, center=(LARGURA // 2, 110))

    def desenhar_boss_hud(self, surface: pygame.Surface, boss: Any) -> None:
        """Barra de vida do Chefe Final (Shadow McLovin) no rodapé."""
        if not getattr(boss, "ativo", True):
            return
        largura_barra = 160
        altura_barra = 6
        x = (LARGURA - largura_barra) // 2
        y = ALTURA - 14

        vida = max(0, int(getattr(boss, "vida", 0)))
        vida_max = max(1, int(getattr(boss, "vida_max", 1)))
        proporcao = min(1.0, max(0.0, vida / vida_max))

        # Fundo e preenchimento roxo/carmesim
        pygame.draw.rect(surface, (30, 10, 30), (x, y, largura_barra, altura_barra))
        preenchido = round(largura_barra * proporcao)
        if preenchido > 0:
            pygame.draw.rect(surface, (148, 0, 211), (x, y, preenchido, altura_barra))
            pygame.draw.line(surface, (218, 112, 214), (x, y), (x + preenchido, y))
        pygame.draw.rect(surface, (255, 255, 255), (x, y, largura_barra, altura_barra), 1)

        nome = getattr(boss, "tipo", "CHEFE").replace("_", " ").upper()
        self._texto(surface, f"{nome} - {vida}/{vida_max}", self.fonte_pequena, (240, 200, 255),
                    center=(LARGURA // 2, y - 6))

    def desenhar_cena_final(self, surface: pygame.Surface, fala: dict, indice: int, total: int, tick: int) -> None:
        """
        Cena Final: McLovin encontra os desenvolvedores (Gabriel, Danilo, João)
        e Doutor Estranho no quarto/sala de criação.
        """
        surface.fill((20, 24, 34))

        # Piso e parede da sala de desenvolvimento
        pygame.draw.rect(surface, (35, 40, 55), (0, 0, LARGURA, 100))
        pygame.draw.rect(surface, (50, 45, 40), (0, 100, LARGURA, 80))
        pygame.draw.line(surface, (70, 75, 95), (0, 100), (LARGURA, 100), 2)

        # Três computadores/mesas dos criadores (Gabriel, Danilo, João)
        for i, nome in enumerate(["GABRIEL", "DANILO", "JOÃO"]):
            cx = 60 + i * 100
            # Mesa e monitor
            pygame.draw.rect(surface, (70, 50, 35), (cx - 20, 80, 40, 20))
            pygame.draw.rect(surface, (30, 30, 40), (cx - 10, 60, 20, 16))
            pygame.draw.rect(surface, (0, 200, 255), (cx - 8, 62, 16, 12))
            # Desenvolvedor (placeholder estilizado)
            cor_dev = (50, 120, 200) if i == 0 else ((200, 100, 50) if i == 1 else (100, 180, 80))
            pygame.draw.rect(surface, cor_dev, (cx - 6, 70, 12, 18))
            self._texto(surface, nome, self.fonte_pequena, (200, 200, 220), center=(cx, 50))

        # McLovin à esquerda e Doutor Estranho à direita
        pygame.draw.rect(surface, (36, 112, 130), (30, 95, 12, 18))  # McLovin
        self._texto(surface, "McLovin", self.fonte_pequena, AMARELO, center=(36, 90))

        pygame.draw.rect(surface, (180, 30, 30), (280, 95, 12, 18))  # Doutor Estranho
        self._texto(surface, "Dr. Estranho", self.fonte_pequena, (255, 100, 100), center=(286, 90))

        # Caixa de Diálogo na parte inferior
        caixa = pygame.Rect(10, 118, LARGURA - 20, 56)
        self._moldura(surface, caixa, CIANO)

        locutor = fala.get("locutor", "")
        texto = fala.get("texto", "")
        cor_locutor = fala.get("cor", AMARELO)

        self._texto(surface, locutor, self.fonte_media, cor_locutor, topleft=(caixa.x + 8, caixa.y + 6))
        self._texto(surface, texto, self.fonte_pequena, BRANCO, topleft=(caixa.x + 8, caixa.y + 22))

        # Indicador para avançar piscando
        if (tick // 25) % 2 == 0:
            self._texto(surface, f"ESPAÇO / ENTER [{indice + 1}/{total}]", self.fonte_pequena, (180, 180, 180),
                        bottomright=(caixa.right - 8, caixa.bottom - 4))
