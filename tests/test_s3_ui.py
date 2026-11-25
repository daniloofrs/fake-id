import os
import pathlib
import sys
import unittest
from unittest.mock import patch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import idiomas
from ui import ALTURA, LARGURA, UI


class TestSprint3UI(unittest.TestCase):
    def setUp(self) -> None:
        self.ui = UI()
        idiomas.definir_idioma("pt")

    def tearDown(self) -> None:
        idiomas.definir_idioma("pt")

    def test_aba_controles_configuracoes_pt_e_en(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        textos: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(s, txt, *args, **kwargs):
            textos.append(str(txt))
            return orig_texto(s, txt, *args, **kwargs)

        mapa = {
            "atacar": "J",
            "dash": "SHIFT",
            "supremo": "Q",
            "arma": "TAB",
            "fake_id": "E",
            "teia": "F",
        }

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_configuracoes(
                surf,
                screenshake_ativo=True,
                aba_config=3,
                opcao_config=0,
                idioma="pt",
                mapeamento_controles=mapa,
                acao_aguardando_tecla="dash",
            )

        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))
        self.assertIn("CONTROLES", textos)
        self.assertTrue(any("ATACAR" in t for t in textos))
        self.assertTrue(any("ESQUIVA" in t for t in textos))
        self.assertTrue(any("SUPREMO" in t for t in textos))
        self.assertTrue(any("ARMA" in t for t in textos))
        self.assertTrue(any("FAKE ID" in t for t in textos))
        self.assertTrue(any("TEIA" in t for t in textos))
        self.assertTrue(any("PRESSIONE TECLA" in t for t in textos))
        self.assertIn("[J]", textos)

        textos.clear()
        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_configuracoes(
                surf,
                screenshake_ativo=True,
                aba_config=3,
                opcao_config=1,
                idioma="en",
                mapeamento_controles=mapa,
                acao_aguardando_tecla="atacar",
            )
        self.assertIn("CONTROLS", textos)
        self.assertTrue(any("PRESS KEY" in t for t in textos))

    def test_desenhar_slots_save_640x360_e_zero_alloc(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        slots = [
            {
                "ocupado": True,
                "progresso_pct": 64,
                "tempo_total": 1845,
                "rank_medio": "A",
                "mascotes": ["Freddy", "Tails"],
            },
            None,
            {
                "ocupado": True,
                "progresso_pct": 100,
                "tempo_total": 3720,
                "rank_medio": "S",
                "mascotes": ["Freddy", "Tails", "Woody", "Mini Dino"],
            },
        ]

        textos: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(s, txt, *args, **kwargs):
            textos.append(str(txt))
            return orig_texto(s, txt, *args, **kwargs)

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            # Warm-up
            self.ui.desenhar_slots_save(surf, slots, slot_selecionado=0, tick=10)

        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))
        self.assertIn("FAKE ID #1", textos)
        self.assertIn("64%", textos)
        self.assertIn("30:45", textos)
        self.assertIn("A", textos)
        self.assertTrue(any("Freddy" in t for t in textos))
        self.assertTrue(any("CARTEIRA EM BRANCO" in t for t in textos))

        # Pós-warmup: não deve alocar pygame.Surface
        with patch("pygame.Surface", side_effect=AssertionError("Alocacao inesperada em desenhar_slots_save")):
            self.ui.desenhar_slots_save(surf, slots, slot_selecionado=2, tick=20)

    def test_desenhar_extras_mclovin_640x360_e_trava_hall(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        extras = {
            "cabecao": True,
            "turbo": True,
            "espelho": False,
            "honolulu": False,
        }

        textos: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(s, txt, *args, **kwargs):
            textos.append(str(txt))
            return orig_texto(s, txt, *args, **kwargs)

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_extras_mclovin(surf, extras, selecionado=1, desbloqueado=True, tick=15)

        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))
        self.assertIn("Cabeção", textos)
        self.assertIn("Turbo 1.35x", textos)
        self.assertIn("Espelho", textos)
        self.assertIn("Festa em Honolulu", textos)
        self.assertTrue(any("HALL DA FAMA" in t.upper() for t in textos))

        # Modo bloqueado
        textos.clear()
        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_extras_mclovin(surf, extras, selecionado=0, desbloqueado=False, tick=30)
        self.assertTrue(any("BLOQUEADO" in t for t in textos))

        # Pós-warmup: zero-alloc
        with patch("pygame.Surface", side_effect=AssertionError("Alocacao inesperada em desenhar_extras_mclovin")):
            self.ui.desenhar_extras_mclovin(surf, extras, selecionado=2, desbloqueado=True, tick=45)

    def test_desenhar_prompt_diegetico_14px_acima_e_zero_alloc(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        surf.fill((0, 0, 0))

        # Alpha 0 não desenha nada
        self.ui.desenhar_prompt_diegetico(surf, 320, 180, "[E] INTERAGIR", alpha=0)
        self.assertEqual(surf.get_at((320, 166))[:3], (0, 0, 0))

        # Alpha > 0 desenha centrado 14px acima de (320, 180) -> y=166
        self.ui.desenhar_prompt_diegetico(surf, 320, 180, "[E] INTERAGIR", alpha=220)
        self.assertNotEqual(surf.get_at((320, 166))[:3], (0, 0, 0))

        # Pós-warmup: zero-alloc
        with patch("pygame.Surface", side_effect=AssertionError("Alocacao inesperada em desenhar_prompt_diegetico")):
            self.ui.desenhar_prompt_diegetico(surf, 200, 120, "[E] FALA", alpha=180)

    def test_desenhar_hud_dojo_e_zero_alloc(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        textos: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(s, txt, *args, **kwargs):
            textos.append(str(txt))
            return orig_texto(s, txt, *args, **kwargs)

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_hud_dojo(surf, ultimo_hit=42, dps=128.4, combo=9, arma_atual="Lâmina do Caos")

        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))
        self.assertTrue(any("DOJO" in t for t in textos))
        self.assertIn("42", textos)
        self.assertIn("128.4", textos)
        self.assertIn("9x", textos)
        self.assertIn("Lâmina do Caos", textos)

        # Pós-warmup: zero-alloc
        with patch("pygame.Surface", side_effect=AssertionError("Alocacao inesperada em desenhar_hud_dojo")):
            self.ui.desenhar_hud_dojo(surf, ultimo_hit=55, dps=140.0, combo=12, arma_atual="Picareta")

    def test_t_seguro_fallback_e_scorecard_i18n(self) -> None:
        self.assertEqual(self.ui._t_seguro("chave_inexistente_xyz", "Fallback PT", "Fallback EN", idioma="pt"), "Fallback PT")
        self.assertEqual(self.ui._t_seguro("chave_inexistente_xyz", "Fallback PT", "Fallback EN", idioma="en"), "Fallback EN")
        self.assertEqual(self.ui._t_seguro("cfg_titulo", "X", "Y", idioma="en"), "SETTINGS")

        surf = pygame.Surface((LARGURA, ALTURA))
        idiomas.definir_idioma("en")
        textos: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(s, txt, *args, **kwargs):
            textos.append(str(txt))
            return orig_texto(s, txt, *args, **kwargs)

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.desenhar_scorecard(
                surf,
                {1: {"rank": "S", "tempo_formatado": "01:10.00"}},
                {"rank_final": "S", "tempo_total_formatado": "01:10.00", "pontos_total": 9999},
            )
        self.assertIn("MULTIVERSE SCORECARD", textos)
        self.assertIn("[ENTER / SPACE] Continue", textos)


if __name__ == "__main__":
    unittest.main()
