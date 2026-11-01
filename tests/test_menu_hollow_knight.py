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

    def test_04_menu_hollow_knight_renderiza_todas_opcoes_com_marcadores(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        for opt in range(9):
            self.ui._desenhar_menu_hollow_knight(
                surf,
                tick=opt * 10,
                opcao_selecionada=opt,
                tem_save=(opt != 1),
                dados_save={"fase_atual": 4, "player": {"fragmentos": 3}},
            )
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_05_marcador_procedural_diamante_sem_tofu(self) -> None:
        surf = pygame.Surface((64, 32))
        # Testa desenhar marcador para a esquerda (-1) e direita (1)
        self.ui._desenhar_marcador_hollow_knight(surf, 16, 16, direcao=-1, tick=30)
        self.ui._desenhar_marcador_hollow_knight(surf, 48, 16, direcao=1, tick=30)
        pixels_acesos = sum(1 for x in range(64) for y in range(32) if surf.get_at((x, y))[0] > 0)
        self.assertGreater(pixels_acesos, 10, "Marcador procedural deve desenhar geometria na superfície")


if __name__ == "__main__":
    unittest.main()
