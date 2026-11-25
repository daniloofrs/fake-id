import os
import pathlib
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from ui import ALTURA, LARGURA, UI


class TestSprint1UI(unittest.TestCase):
    ACOES_ESPERADAS = (
        "atacar",
        "dash",
        "supremo",
        "arma",
        "fake_id",
        "teia",
        "pausa",
        "reiniciar",
        "confirmar",
        "voltar",
    )

    def setUp(self) -> None:
        self.ui = UI()

    def test_rotulo_acao_kb_xbox_ps(self) -> None:
        self.assertEqual(self.ui.dispositivo_input, "kb")
        caracteres_tofu = ("★", "✦", "◆", "●")

        rotulos_por_disp = {}
        for disp in ("kb", "xbox", "ps"):
            self.ui.dispositivo_input = disp
            rotulos = {acao: self.ui.rotulo_acao(acao) for acao in self.ACOES_ESPERADAS}
            rotulos_por_disp[disp] = rotulos
            for acao, texto in rotulos.items():
                self.assertIsInstance(texto, str)
                self.assertTrue(len(texto) > 0, f"Rotulo vazio para {disp}:{acao}")
                for c in caracteres_tofu:
                    self.assertNotIn(c, texto)

        # Valida glifos esperados por dispositivo
        self.assertEqual(rotulos_por_disp["kb"]["reiniciar"], "R")
        self.assertEqual(rotulos_por_disp["kb"]["fake_id"], "E")
        self.assertEqual(rotulos_por_disp["kb"]["teia"], "F")
        self.assertEqual(rotulos_por_disp["kb"]["supremo"], "Q")

        self.assertIn(rotulos_por_disp["xbox"]["confirmar"], {"A", "B", "X", "Y", "LB", "RB", "RT", "Start"})
        self.assertIn(rotulos_por_disp["xbox"]["pausa"], {"A", "B", "X", "Y", "LB", "RB", "RT", "Start"})
        self.assertIn(rotulos_por_disp["ps"]["confirmar"], {"X", "O", "Quad", "Tri", "L1", "R1", "R2", "Options"})
        self.assertIn(rotulos_por_disp["ps"]["pausa"], {"X", "O", "Quad", "Tri", "L1", "R1", "R2", "Options"})

        # HUD pills acompanham dispositivo_input
        player = SimpleNamespace(cooldown_fake_id=0, itens=[])
        self.ui.dispositivo_input = "kb"
        self.assertEqual(self.ui._obter_rotulo_fake_id(player), ("[E: OK]", True))
        self.ui.dispositivo_input = "xbox"
        self.assertEqual(self.ui._obter_rotulo_fake_id(player), ("[LB: OK]", True))
        self.ui.dispositivo_input = "ps"
        self.assertEqual(self.ui._obter_rotulo_fake_id(player), ("[L1: OK]", True))

    def test_desenhar_gameover_carimbo_e_retry_hint(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        textos_capturados: list[str] = []
        orig_texto = self.ui._texto

        def spy_texto(surface, texto, *args, **kwargs):
            textos_capturados.append(str(texto))
            return orig_texto(surface, texto, *args, **kwargs)

        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.dispositivo_input = "kb"
            self.ui.desenhar_gameover(surf, fase_id=4, fase_nome="Pizzaria", inimigos_derrotados=7, tick=4)
            self.ui.desenhar_gameover(surf, fase_id=4, fase_nome="Pizzaria", inimigos_derrotados=7, tick=30)

        self.assertTrue(any("IDENTIDADE CONFISCADA" in t for t in textos_capturados))
        self.assertTrue(any("[R] RECOMEÇAR RÁPIDO" in t for t in textos_capturados))
        self.assertTrue(any("Freddy" in t for t in textos_capturados))

        # Modo EN + Xbox
        textos_capturados.clear()
        with patch.object(self.ui, "_texto", side_effect=spy_texto):
            self.ui.dispositivo_input = "xbox"
            self.ui.desenhar_gameover(
                surf,
                fase_id=1,
                fase_nome="Quarantine",
                inimigos_derrotados=3,
                tick=20,
                idioma="en",
                frase_comica="Custom comic line.",
            )

        self.assertTrue(any("CONFISCATED ID" in t for t in textos_capturados))
        self.assertTrue(any(f"[{self.ui.rotulo_acao('reiniciar')}] QUICK RETRY" in t for t in textos_capturados))
        self.assertTrue(any("Custom comic line." in t for t in textos_capturados))

    def test_retrato_panico_abaixo_ou_igual_30_porcento(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))

        # Usa surface sentinela distinta para garantir que o retrato de panico e desenhado no limite <= 30%
        sentinela = pygame.Surface((24, 24))
        sentinela.fill((250, 20, 140))
        self.ui.retrato_mclovin_panico = sentinela
        self.ui._retrato_mclovin_panico_src = None
        self.ui._retrato_mclovin_panico_24 = None

        p_30 = SimpleNamespace(vida=30, vida_max=100, timer_rosto_anim=0)
        self.ui._desenhar_retrato_mclovin(surf, p_30, x=10, y=5)
        self.assertEqual(surf.get_at((22, 17))[:3], (250, 20, 140))

        # Warm-up feito: segunda chamada com vida <= 30% nao pode alocar pygame.Surface
        p_15 = SimpleNamespace(vida=15, vida_max=100, timer_rosto_anim=5)
        with patch("pygame.Surface", side_effect=AssertionError("Alocacao inesperada no retrato de panico!")):
            self.ui._desenhar_retrato_mclovin(surf, p_15, x=10, y=5)
        self.assertEqual(surf.get_at((22, 17))[:3], (250, 20, 140))

        # Fallback seguro quando retrato_mclovin_panico for None
        self.ui.retrato_mclovin_panico = None
        self.ui._retrato_mclovin_panico_24 = None
        surf_fb = pygame.Surface((LARGURA, ALTURA))
        self.ui._desenhar_retrato_mclovin(surf_fb, p_15, x=10, y=5)
        self.assertNotEqual(surf_fb.get_at((22, 17))[:3], (0, 0, 0))


if __name__ == "__main__":
    unittest.main()
