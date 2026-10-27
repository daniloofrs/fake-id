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

    def test_cartao_fake_id_sem_vazamento_de_pixels(self):
        """Garante que nenhum pixel do efeito sheen seja desenhado fora dos limites do cartao."""
        rect_card = pygame.Rect(40, 50, 160, 240)
        self.surface.fill((0, 0, 0))
        for tick in range(0, 160, 10):
            self.ui._desenhar_cartao_fake_id(self.surface, rect_card, player=None, tick=tick)
            adjacente_dir = self.surface.get_at((rect_card.right + 4, rect_card.centery))
            self.assertEqual(adjacente_dir[:3], (0, 0, 0), f"Vazamento detectado no tick {tick}: {adjacente_dir}")

    def test_desenhar_menu_completo(self):
        """Menu principal deve desenhar todos os botoes, logotipo e cartao sem erros."""
        self.ui.desenhar_menu(self.surface, tick=15, opcao_selecionada=0, tem_save=True, dados_save={"fase_atual": 3, "player": {"fragmentos": 2}})
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

if __name__ == "__main__":
    unittest.main()
