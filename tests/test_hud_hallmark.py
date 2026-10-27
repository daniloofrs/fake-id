"""
Testes automatizados para o HUD Três Ilhas Arcade (Neo-Retro 16-Bit)
polido conforme a skill better-ui (raios concêntricos, sombras e Ghost Bar).
"""

import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from player import Player
from ui import UI, CORES_TEMAS_FASES, LARGURA, ALTURA


class TestHUDHallmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def setUp(self):
        self.player = Player(100, 100)
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)

    def test_vida_ghost_inicial_e_decaimento(self):
        """Verifica se a Ghost Bar inicializa igual à vida e decai suavemente após sofrer dano."""
        self.assertEqual(self.player.vida, 100)
        self.assertEqual(self.player.vida_ghost, 100.0)

        # Simula dano
        self.player.vida = 60
        self.assertEqual(self.player.vida_ghost, 100.0)

        # Após atualizar um passo lógico, vida_ghost deve decair gradualmente (-0.45)
        self.player.atualizar()
        self.assertAlmostEqual(self.player.vida_ghost, 99.55, places=2)

        # Cura sincroniza a ghost bar caso ela esteja abaixo da nova vida
        self.player.vida_ghost = 50.0
        self.player.curar(20)
        self.assertEqual(self.player.vida, 80)
        self.assertEqual(self.player.vida_ghost, 80.0)

    def test_renderizar_hud_todas_as_11_fases(self):
        """Renderiza o HUD em todas as 11 fases e valida a paleta temática por dimensão."""
        for fase_id in range(1, 12):
            self.surface.fill((0, 0, 0, 0))
            self.assertIn(fase_id, CORES_TEMAS_FASES)
            nome_tema = CORES_TEMAS_FASES[fase_id]["nome"]

            self.ui.desenhar_hud(
                self.surface,
                self.player,
                id_fase=fase_id,
                nome_fase=nome_tema,
                inimigos_derrotados=4,
                inimigos_total=15,
                horda_atual=2,
                total_hordas=3,
            )
            # Verifica se houve renderização na superfície
            self.assertGreater(self.surface.get_bounding_rect().width, 0)

    def test_renderizar_hud_maratona_multiversal(self):
        """Renderiza o HUD especial do modo Maratona Multiversal (fase 99)."""
        self.surface.fill((0, 0, 0, 0))
        self.ui.desenhar_hud(
            self.surface,
            self.player,
            id_fase=99,
            nome_fase="Maratona (150 pts)",
            inimigos_derrotados=5,
            inimigos_total=20,
            tempo_speedrun="03:45",
            combo=14,
            combo_timer=80,
            combo_rank="McLOVIN!",
        )
        self.assertGreater(self.surface.get_bounding_rect().width, 0)

    def test_renderizar_hud_com_badges_e_radar(self):
        """Renderiza o HUD com status ativos de escudo, velocidade, dash e alvos no radar."""
        self.player.escudo_ativo = True
        self.player.boost_vel_timer = 60
        self.player.perfect_dash_timer = 30

        mock_ini = type("MockEnemy", (), {"ativo": True, "pos_x": 600.0, "pos_y": 300.0, "rect": pygame.Rect(600, 300, 20, 20)})()

        self.surface.fill((0, 0, 0, 0))
        self.ui.desenhar_hud(
            self.surface,
            self.player,
            id_fase=1,
            nome_fase="The Last of Us",
            inimigos_derrotados=2,
            inimigos_total=10,
            tempo_speedrun="00:42",
            combo=6,
            combo_timer=120,
            inimigos=[mock_ini],
            fragmento_pos=(50.0, 50.0),
        )
        self.assertGreater(self.surface.get_bounding_rect().width, 0)


if __name__ == "__main__":
    unittest.main()
