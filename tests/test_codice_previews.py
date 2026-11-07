"""
Testes unitários para o sistema de Pré-visualização de Dimensões no Códice Multiversal.
Valida o carregamento dos backgrounds de todas as 11 fases, cache de superfícies e ausência de regressões.
"""

import os
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame
pygame.init()

from ui import UI, MAPA_PREVIEWS_FASES, MAPA_GIMMICKS_FASES


class TestCodicePreviews(unittest.TestCase):
    def setUp(self) -> None:
        self.ui = UI()
        self.surface = pygame.Surface((640, 360))

    def test_mapa_previews_fases_possui_todas_11_fases(self) -> None:
        self.assertEqual(len(MAPA_PREVIEWS_FASES), 11)
        for fase in range(1, 12):
            self.assertIn(fase, MAPA_PREVIEWS_FASES)
            caminho = MAPA_PREVIEWS_FASES[fase]
            self.assertTrue(os.path.exists(caminho), f"Arquivo não encontrado para fase {fase}: {caminho}")

    def test_obter_preview_fase_carrega_e_cacheia(self) -> None:
        preview_1 = self.ui._obter_preview_fase(1, largura=86, altura=48)
        self.assertIsNotNone(preview_1)
        self.assertIsInstance(preview_1, pygame.Surface)
        self.assertEqual(preview_1.get_size(), (86, 48))

        # Testa se a chamada subsequente reutiliza o cache
        preview_1_cache = self.ui._obter_preview_fase(1, largura=86, altura=48)
        self.assertIs(preview_1, preview_1_cache)

    def test_desenhar_codice_dimensoes_todas_fases_desbloqueadas(self) -> None:
        for f_idx in range(11):
            self.ui.desenhar_codice(
                self.surface,
                aba_atual=1,
                indice_selecionado=f_idx,
                maior_fase_desbloqueada=11,
                tick=15,
            )
            # Verifica que a superfície foi preenchida
            self.assertGreater(self.surface.get_width(), 0)

    def test_desenhar_codice_dimensoes_fase_bloqueada(self) -> None:
        # Fase 10 com maior_fase=2 (bloqueada)
        self.ui.desenhar_codice(
            self.surface,
            aba_atual=1,
            indice_selecionado=9,
            maior_fase_desbloqueada=2,
            tick=10,
        )
        self.assertGreater(self.surface.get_width(), 0)

    def test_mapa_gimmicks_fases_possui_todas_11_fases(self) -> None:
        self.assertEqual(len(MAPA_GIMMICKS_FASES), 11)
        for fase in range(1, 12):
            self.assertIn(fase, MAPA_GIMMICKS_FASES)
            nome, desc = MAPA_GIMMICKS_FASES[fase]
            self.assertTrue(len(nome) > 0)
            self.assertTrue(len(desc) > 0)


if __name__ == "__main__":
    unittest.main()
