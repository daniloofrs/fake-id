"""
Módulo de Interface do Usuário (UI) para McLovin: Multiverso 8-Bit.
Projetado para renderização estrita na resolução lógica de 320x180 pixels.
Todo texto é renderizado SEM antialias para manter o visual de pixel art
quando a tela é ampliada em escala inteira (6x em Full HD).
"""

from __future__ import annotations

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
        if not pygame.font.get_init():
            pygame.font.init()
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
        Desenha o HUD superior (faixa de 16px):
        - Barra de vida (verde >50%, amarelo >25%, vermelho <=25%) + 'HP: v/max'
        - 'Fase N: Nome' no centro
        - 'Fragmentos: X/10' e contador de inimigos à direita
        """
        faixa = pygame.Surface((LARGURA, 16), pygame.SRCALPHA)
        faixa.fill((12, 12, 18, 215))
        surface.blit(faixa, (0, 0))
        pygame.draw.line(surface, (60, 62, 74), (0, 16), (LARGURA - 1, 16))

        # 1. Barra de vida
        vida = max(0, int(getattr(player, "vida", 0)))
        vida_max = max(1, int(getattr(player, "vida_max", 1)))
        proporcao = max(0.0, min(1.0, vida / vida_max))
        cor_vida = VERDE if proporcao > 0.5 else AMARELO if proporcao > 0.25 else VERMELHO

        barra = pygame.Rect(4, 4, 50, 8)
        pygame.draw.rect(surface, (40, 40, 46), barra)
        preenchido = round((barra.width - 2) * proporcao)
        if preenchido > 0:
            pygame.draw.rect(surface, cor_vida, (barra.x + 1, barra.y + 1, preenchido, barra.height - 2))
            # brilho superior
            brilho = tuple(min(255, c + 60) for c in cor_vida)
            pygame.draw.line(surface, brilho, (barra.x + 1, barra.y + 1), (barra.x + preenchido, barra.y + 1))
        pygame.draw.rect(surface, BRANCO, barra, 1)

        rect_hp = self._texto(surface, f"HP {vida}/{vida_max}", self.fonte_pequena, BRANCO,
                              midleft=(barra.right + 4, 8))

        # 2. Lado direito: fragmentos (+ inimigos)
        rect_frag = self._texto(surface, f"Fragmentos: {getattr(player, 'fragmentos', 0)}/10",
                                self.fonte_pequena, CIANO, midright=(LARGURA - 4, 8))
        limite_direito = rect_frag.left
        if inimigos_total > 0:
            rect_ini = self._texto(surface, f"Inimigos {inimigos_derrotados}/{inimigos_total}",
                                   self.fonte_pequena, (230, 120, 100), midright=(rect_frag.left - 8, 8))
            limite_direito = rect_ini.left

        # 3. Fase no centro (encaixada no espaço livre)
        espaco_esq, espaco_dir = rect_hp.right + 6, limite_direito - 6
        texto_fase = f"Fase {id_fase}: {nome_fase}"
        if self.fonte_pequena.size(texto_fase)[0] > espaco_dir - espaco_esq:
            texto_fase = f"Fase {id_fase}"
        self._texto(surface, texto_fase, self.fonte_pequena, (225, 225, 225),
                    center=((espaco_esq + espaco_dir) // 2, 8))

    # ------------------------------------------------------------------ telas
    def desenhar_menu(
        self,
        surface: pygame.Surface,
        fundo: pygame.Surface | None = None,
        tick: int = 0,
        player: Any = None,
    ) -> None:
        """
        Tela de menu: título, instrução piscando, controles e, se houver progresso,
        os atributos acumulados do jogador.
        """
        if fundo is not None:
            surface.blit(fundo, (0, 0))
            self._overlay(surface, (8, 10, 18, 190))
        else:
            surface.fill((16, 18, 26))

        pygame.draw.rect(surface, (60, 80, 120), (6, 6, LARGURA - 12, ALTURA - 12), 1)

        # Título com leve flutuação
        flutua = 1 if (tick // 30) % 2 else 0
        self._texto(surface, "FAKE ID", self.fonte_titulo, AMARELO, center=(LARGURA // 2, 34 + flutua))
        self._texto(surface, "McLovin: Multiverso 8-Bit", self.fonte_grande, CIANO, center=(LARGURA // 2, 58 + flutua))
        self._texto(surface, "Um documento falso. Um multiverso destruído.", self.fonte_pequena, CINZA,
                    center=(LARGURA // 2, 78))

        if (tick // 30) % 2 == 0:
            self._texto(surface, "Pressione ENTER ou ESPAÇO", self.fonte_media, BRANCO,
                        center=(LARGURA // 2, 108))

        # Progresso acumulado
        if player is not None and getattr(player, "fragmentos", 0) > 0:
            resumo = (f"Vida máx {player.vida_max}  |  Resist. {round(min(player.resistencia, 0.6) * 100)}%"
                      f"  |  Fragmentos {player.fragmentos}/10")
            self._texto(surface, resumo, self.fonte_pequena, VERDE, center=(LARGURA // 2, 128))

        self._texto(surface, "WASD mover   ESPAÇO atacar   ESC pausar   F11 tela cheia",
                    self.fonte_pequena, (120, 130, 150), center=(LARGURA // 2, 156))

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
