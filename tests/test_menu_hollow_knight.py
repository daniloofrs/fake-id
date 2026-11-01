import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from ui import UI, LARGURA, ALTURA


class TestMenuHollowKnight(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))
        cls.ui = UI()

    def test_01_atmosfera_hollow_knight_inicializada_e_cacheada(self) -> None:
        self.assertTrue(hasattr(self.ui, "_surf_vinheta_hk"))
        self.assertIsNotNone(self.ui._surf_vinheta_hk)
        self.assertEqual(self.ui._surf_vinheta_hk.get_size(), (LARGURA, ALTURA))

        self.assertTrue(hasattr(self.ui, "_surf_godrays_hk"))
        self.assertIsNotNone(self.ui._surf_godrays_hk)
        self.assertEqual(self.ui._surf_godrays_hk.get_size(), (LARGURA, ALTURA))

        self.assertTrue(hasattr(self.ui, "_esporos_hk"))
        self.assertGreaterEqual(len(self.ui._esporos_hk), 16)

    def test_02_desenhar_fundo_hollow_knight_executa_sem_erros(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        for tick in (0, 30, 60, 120):
            self.ui._desenhar_fundo_hollow_knight(surf, tick)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_03_cabecalho_filigrana_hollow_knight_retorna_y_fim_valido(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        y_fim = self.ui._desenhar_cabecalho_hollow_knight(surf, tick=45)
        self.assertGreaterEqual(y_fim, 90)
        self.assertLessEqual(y_fim, 120, "O cabeçalho não deve ocupar mais de 120px para garantir respiro às 9 opções")


if __name__ == "__main__":
    unittest.main()
