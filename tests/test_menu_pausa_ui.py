import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from ui import UI, LARGURA, ALTURA

class TestMenuPausaUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))

    def test_botao_cyber_glass_renderizacao(self):
        """Testa desenho do botao cyber glass em estados ativo, inativo e desabilitado."""
        rect = pygame.Rect(100, 100, 180, 24)
        for sel in (True, False):
            for hab in (True, False):
                self.ui._desenhar_botao_cyber_glass(self.surface, rect, "TESTE", selecionado=sel, habilitado=hab, icone="espada", tick=15)
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

if __name__ == "__main__":
    unittest.main()
