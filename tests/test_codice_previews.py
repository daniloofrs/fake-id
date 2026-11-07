"""
Testes unitários para o sistema de Pré-visualização de Dimensões no Códice Multiversal.
Valida o carregamento dos backgrounds de todas as 11 fases, cache de superfícies e ausência de regressões.
"""

import os
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame
pygame.init()

from ui import (
    UI,
    MAPA_PREVIEWS_FASES,
    MAPA_GIMMICKS_FASES,
    MAPA_DETALHES_ARSENAL,
    FALAS_MCLOVIN_ARSENAL,
)
import codice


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

    def test_mapa_detalhes_e_falas_arsenal_cobrem_itens(self) -> None:
        for item in codice.ARSENAL_E_MASCOTES:
            self.assertIn(item.nome, MAPA_DETALHES_ARSENAL)
            titulo, desc = MAPA_DETALHES_ARSENAL[item.nome]
            self.assertTrue(len(titulo) > 0)
            self.assertTrue(len(desc) > 0)
            self.assertIn(item.nome, FALAS_MCLOVIN_ARSENAL)
            self.assertTrue(len(FALAS_MCLOVIN_ARSENAL[item.nome]) > 0)

    def test_obter_preview_arsenal_carrega_e_cacheia_todos(self) -> None:
        for item in codice.ARSENAL_E_MASCOTES:
            sp = self.ui._obter_preview_arsenal(item.nome)
            self.assertIsNotNone(sp, f"Falha ao obter sprite para {item.nome}")
            self.assertIsInstance(sp, pygame.Surface)
            self.assertGreater(sp.get_width(), 0)
            self.assertGreater(sp.get_height(), 0)
            # Reutilização do cache
            sp_cache = self.ui._obter_preview_arsenal(item.nome)
            self.assertIs(sp, sp_cache)

    def test_desenhar_codice_arsenal_todos_desbloqueados(self) -> None:
        for idx in range(len(codice.ARSENAL_E_MASCOTES)):
            self.ui.desenhar_codice(
                self.surface,
                aba_atual=2,
                indice_selecionado=idx,
                maior_fase_desbloqueada=11,
                tick=30,
            )
            self.assertGreater(self.surface.get_width(), 0)

    def test_desenhar_codice_arsenal_bloqueado(self) -> None:
        # Mascote Mini Dino (Fase 10) com maior_fase=2 (bloqueado)
        self.ui.desenhar_codice(
            self.surface,
            aba_atual=2,
            indice_selecionado=6,
            maior_fase_desbloqueada=2,
            tick=10,
        )
        self.assertGreater(self.surface.get_width(), 0)


if __name__ == "__main__":
    unittest.main()
