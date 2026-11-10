import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import efeitos
from efeitos import DetritoFisico, ItemDrop
from mascote import Mascote
from main import Jogo, ESTADO_FASE, ESTADO_PAUSA


class TestPerformanceRenderCache(unittest.TestCase):
    def test_detrito_drop_e_mascote_nao_alocam_surface_a_cada_frame(self) -> None:
        surf = pygame.Surface((640, 360))
        d = DetritoFisico(100, 100, 1.0, -1.0, "lego", (220, 40, 40), tempo_vida=100)
        drop = ItemDrop(120, 120, "cerveja")
        pet = Mascote("Mascote do Freddy", 140, 140)

        # Warm-up do cache no primeiro frame
        d.desenhar(surf)
        drop.desenhar(surf)
        pet.desenhar(surf)

        # No segundo frame com mesmo estado visual, zero pygame.Surface deve ser alocada
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no hot loop!")):
            d.desenhar(surf)
            drop.desenhar(surf)
            pet.desenhar(surf)

    def test_fogueira_nao_gera_brasas_enquanto_jogo_pausado(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(7)  # Fase 7 possui hazard tipo 'fogueira'
        jogo.efeitos.particulas.clear()
        jogo.estado = ESTADO_PAUSA

        qtd_antes = len(jogo.efeitos.particulas)
        jogo.desenhar()
        self.assertEqual(
            len(jogo.efeitos.particulas),
            qtd_antes,
            "desenhar() não pode criar novas partículas de brasa quando o jogo está em pausa!",
        )

    def test_cache_detritos_cap_limite_256(self) -> None:
        surf = pygame.Surface((640, 360))
        # Verifica se o dicionário de cache _CACHE_DETRITOS_SURF existe e respeita o teto de 256
        self.assertTrue(hasattr(efeitos, "_CACHE_DETRITOS_SURF"), "efeitos deve possuir _CACHE_DETRITOS_SURF")
        efeitos._CACHE_DETRITOS_SURF.clear()

        # Inserir mais de 256 variações únicas
        for i in range(260):
            d = DetritoFisico(10, 10, 0.0, 0.0, f"tipo_{i}", (i % 256, (i * 2) % 256, (i * 3) % 256), tempo_vida=100)
            d.desenhar(surf)

        self.assertLessEqual(
            len(efeitos._CACHE_DETRITOS_SURF),
            256,
            "Cache de detritos não pode exceder o teto de 256 entradas!",
        )

    def test_detrito_desenhar_rgb_e_rgba(self) -> None:
        surf_rgb = pygame.Surface((64, 64))
        surf_rgba = pygame.Surface((64, 64), pygame.SRCALPHA)
        d = DetritoFisico(20, 20, 0.0, 0.0, "lego", (200, 50, 50), tempo_vida=50)
        # Deve desenhar sem levantar exceção em ambos os formatos de superfície
        d.desenhar(surf_rgb)
        d.desenhar(surf_rgba)

    def test_fogueira_gera_brasas_em_atualizar_durante_combate(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(7)
        jogo.efeitos.particulas.clear()
        jogo.estado = ESTADO_FASE

        jogo.atualizar()
        self.assertGreater(
            len(jogo.efeitos.particulas),
            0,
            "atualizar() deve gerar brasas da fogueira durante combate ativo na fase 7!",
        )


if __name__ == "__main__":
    unittest.main()
