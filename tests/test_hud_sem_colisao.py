"""
Testes TDD — Tarefa 3: Eliminação de Colisão de Eventos e Compactação de Action Pills no HUD.
Garante que os chips de ação no topo esquerdo sejam compactados (largura total <= 110px)
e que o badge de Anomalia Dimensional fique posicionado sem colidir com nenhum elemento.
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from ui import UI
from player import Player


class TestHudSemColisao(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def setUp(self) -> None:
        self.ui = UI()
        self.player = Player(100, 100)
        self.surface = pygame.Surface((640, 360))

    def test_01_largura_action_pills_condensada(self) -> None:
        """As pílulas de ação (arma + habilidade E + supremo) não devem exceder 110px de largura combinada."""
        self.player.arma_equipada = "fake_id"
        self.player.cooldown_fake_id = 0
        self.player.energia_supremo = 100.0

        largura_total = self.ui.obter_largura_action_pills(self.player)
        self.assertLessEqual(
            largura_total,
            110,
            f"Largura das pílulas ({largura_total}px) excede o limite compacto de 110px",
        )

    def test_02_evento_arena_posicionado_sem_colisao(self) -> None:
        """O chip de evento de arena deve estar posicionado na lateral direita com altura fina de 14px."""
        evento = {"nome": "CHUVA DE ESPOROS", "cor": (255, 120, 0)}
        rect_evento = self.ui.obter_rect_evento_arena(evento, timer=300)

        self.assertIsNotNone(rect_evento)
        self.assertGreaterEqual(rect_evento.right, 600)
        self.assertLessEqual(rect_evento.height, 15)
        # Não intercepta o topo central (x entre 150 e 400)
        topo_central = pygame.Rect(150, 0, 250, 100)
        self.assertFalse(rect_evento.colliderect(topo_central))

    def test_03_renderizacao_action_pills_e_evento_sem_erros(self) -> None:
        """Renderização simultânea no HUD deve ocorrer sem exceções e desenhar na superfície."""
        self.player.arma_equipada = "lamina"
        self.player.cooldown_fake_id = 120
        self.player.energia_supremo = 45.0

        self.ui.desenhar_hud(
            self.surface,
            self.player,
            id_fase=1,
            nome_fase="DIMENSÃO 01",
            inimigos_derrotados=5,
            inimigos_total=15,
            horda_atual=3,
            total_hordas=3,
        )
        self.ui.desenhar_evento_arena_hud(
            self.surface,
            {"nome": "TEMPESTADE DE AREIA", "cor": (240, 180, 50)},
            timer=200,
            tick=15,
        )


if __name__ == "__main__":
    unittest.main()
