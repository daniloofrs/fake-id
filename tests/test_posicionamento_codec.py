"""
Testes TDD — Tarefa 2: Reposicionamento Periférico do Rádio Codec (Toast Não-Obstrutivo).
Garante que o painel do Codec seja renderizado na periferia inferior esquerda,
sem sobrepor o centro de combate, a faixa superior e sem colidir com a barra de vida do chefe.
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import codec
from ui import UI


class TestPosicionamentoCodec(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def setUp(self) -> None:
        self.gc = codec.GerenciadorCodec()
        self.ui = UI()
        self.surface = pygame.Surface((640, 360))

    def test_01_codec_ancorado_no_canto_inferior_esquerdo(self) -> None:
        """O retângulo do Codec deve estar ancorado na periferia inferior esquerda (x <= 20, y >= 270)."""
        self.gc.iniciar_confronto_campeao(1)
        self.assertTrue(self.gc.ativo)
        self.gc.desenhar(self.surface, self.ui)

        rect_codec = self.gc.obter_rect()
        self.assertIsNotNone(rect_codec)
        self.assertLessEqual(rect_codec.x, 20)
        self.assertGreaterEqual(rect_codec.y, 270)
        self.assertLessEqual(rect_codec.bottom, 336)
        self.assertLessEqual(rect_codec.width, 290)

    def test_02_codec_nao_intercepta_topo_nem_centro_combate(self) -> None:
        """O Codec não deve interceptar a zona superior (y < 90) nem o centro da tela (90 <= y <= 270)."""
        self.gc.iniciar_conversa_dupla(1)
        self.gc.desenhar(self.surface, self.ui)

        rect_codec = self.gc.obter_rect()
        zona_superior = pygame.Rect(0, 0, 640, 90)
        zona_central = pygame.Rect(100, 90, 440, 180)

        self.assertFalse(rect_codec.colliderect(zona_superior), f"Codec colide com zona superior: {rect_codec}")
        self.assertFalse(rect_codec.colliderect(zona_central), f"Codec colide com zona central: {rect_codec}")

    def test_03_codec_nao_colide_com_barra_de_vida_do_chefe(self) -> None:
        """O Codec lateral não deve sobrepor a barra de vida do chefe no centro inferior."""
        self.gc.iniciar_confronto_campeao(10)
        self.gc.desenhar(self.surface, self.ui)

        rect_codec = self.gc.obter_rect()
        # Barra do boss fica no centro inferior (x em torno de 190 a 450, y >= 336)
        barra_boss = pygame.Rect(190, 336, 260, 22)
        self.assertFalse(rect_codec.colliderect(barra_boss), f"Codec colide com barra do boss: {rect_codec}")


if __name__ == "__main__":
    unittest.main()
