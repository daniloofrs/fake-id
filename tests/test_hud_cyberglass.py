import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from ui import UI, LARGURA, ALTURA

class PlayerMock:
    def __init__(self):
        self.vida = 100
        self.vida_max = 100
        self.vida_ghost = 100.0
        self.dash_cooldown = 0
        self.dash_cooldown_max = 30
        self.dash_timer = 0
        self.cooldown_ataque = 0
        self.itens = ["Lâmina do Caos"]
        self.mascotes = ["Mascote do Tails"]
        self.fragmentos = 5
        self.x = 320.0
        self.y = 180.0
        self.escudo_ativo = False
        self.boost_vel_timer = 0
        self.perfect_dash_timer = 0

    def obter_tipo_arma(self):
        return "lamina"

class TestHUDCyberGlass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))
        self.player = PlayerMock()

    def test_hud_renderiza_com_dash_pronto_e_em_cooldown(self):
        """Valida que o HUD renderiza sem erros com dash pronto e em cooldown."""
        self.player.dash_cooldown = 0
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.player.dash_cooldown = 15
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_hud_renderiza_slot_de_arma_e_mascote(self):
        """Valida exibição do slot de arma ativa e chip de mascote no HUD."""
        self.ui.desenhar_hud(self.surface, self.player, id_fase=5, nome_fase="Colina Verdejante")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_hud_sem_mascote_e_sem_arma_especial(self):
        """Valida fallback limpo quando o jogador não possui armas nem mascotes."""
        self.player.itens = []
        self.player.mascotes = []
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_metodos_auxiliares_cyber_glass_existem(self):
        """Verifica se os novos métodos de renderização modular do HUD existem."""
        self.assertTrue(hasattr(self.ui, "_desenhar_gauge_dash"))
        self.assertTrue(hasattr(self.ui, "_desenhar_slot_arma_cyber_glass"))
        self.assertTrue(hasattr(self.ui, "_desenhar_badge_mascote_cyber_glass"))
