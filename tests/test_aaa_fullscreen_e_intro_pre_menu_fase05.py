import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import save
from main import ESTADO_ABERTURA, ESTADO_MENU, Jogo
from ui import UI


class TestAAAFullscreenEIntroPreMenuFase05(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._old_save_env = os.environ.get("FAKEID_SAVE_PATH")
        os.environ["FAKEID_SAVE_PATH"] = os.path.join(self._tmp_dir.name, "save.json")

    def tearDown(self) -> None:
        if self._old_save_env is None:
            os.environ.pop("FAKEID_SAVE_PATH", None)
        else:
            os.environ["FAKEID_SAVE_PATH"] = self._old_save_env
        self._tmp_dir.cleanup()

    def test_fullscreen_automatico_padrao_e_alternancia(self) -> None:
        self.assertTrue(
            save.CONFIGURACOES_PADRAO.get("tela_cheia"),
            "CONFIGURACOES_PADRAO['tela_cheia'] deve iniciar como True por padrao.",
        )

        # Em ambiente headless dummy, estado logico de tela_cheia inicia True e alterna com seguranca
        jogo = Jogo(escala=1)
        self.assertTrue(jogo.tela_cheia, "Jogo deve iniciar com tela_cheia=True por padrao.")
        self.assertTrue(jogo.obter_configuracoes()["tela_cheia"])
        self.assertEqual(jogo.estado, ESTADO_MENU, "Em SDL_VIDEODRIVER=dummy padrao, pular_abertura=None preserva menu imediato.")

        jogo.alternar_tela_cheia()
        self.assertFalse(jogo.tela_cheia)
        jogo.alternar_tela_cheia()
        self.assertTrue(jogo.tela_cheia)

    def test_boot_real_ativa_pygame_fullscreen_e_abertura(self) -> None:
        fake_surf = pygame.Surface((640, 360))
        with patch.dict(os.environ, {"SDL_VIDEODRIVER": "windib"}, clear=False):
            with patch("pygame.init"), patch("pygame.joystick.init"), patch(
                "pygame.joystick.get_count", return_value=0
            ), patch("pygame.display.set_mode", return_value=fake_surf) as mock_set_mode:
                jogo = Jogo(escala=1)
                mock_set_mode.assert_called_with((0, 0), pygame.FULLSCREEN)
                self.assertTrue(jogo.tela_cheia)
                self.assertEqual(jogo.estado, ESTADO_ABERTURA)
                self.assertEqual(jogo.abertura_etapa, 0)
                self.assertEqual(jogo.abertura_timer, 0)

    def test_abertura_pre_menu_progressao_automatica_3_etapas_para_menu(self) -> None:
        jogo = Jogo(escala=1, pular_abertura=False)
        self.assertEqual(jogo.estado, ESTADO_ABERTURA)
        self.assertEqual(jogo.abertura_etapa, 0)
        self.assertFalse(jogo.abertura_concluida)

        # Renderiza quadro inicial
        jogo.desenhar()

        for _ in range(149):
            jogo.atualizar()
        self.assertEqual(jogo.estado, ESTADO_ABERTURA)
        self.assertEqual(jogo.abertura_etapa, 0)

        # Frame 150 -> avanca para etapa 1
        jogo.atualizar()
        self.assertEqual(jogo.abertura_etapa, 1)
        jogo.desenhar()

        # Frame 300 -> avanca para etapa 2
        for _ in range(150):
            jogo.atualizar()
        self.assertEqual(jogo.abertura_etapa, 2)
        jogo.desenhar()

        # Frame 450 -> conclui abertura e entra no Menu Principal
        for _ in range(150):
            jogo.atualizar()
        self.assertEqual(jogo.estado, ESTADO_MENU)
        self.assertTrue(jogo.abertura_concluida)

    def test_controles_pular_e_avancar_abertura_teclado_mouse_e_controle(self) -> None:
        # 1. Avanco por ESPACO e MOUSEBUTTONDOWN etapa a etapa
        jogo = Jogo(escala=1, pular_abertura=False)
        self.assertEqual(jogo.abertura_etapa, 0)

        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE))
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_ABERTURA)
        self.assertEqual(jogo.abertura_etapa, 1)

        pygame.event.post(pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(320, 180)))
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_ABERTURA)
        self.assertEqual(jogo.abertura_etapa, 2)

        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_MENU)
        self.assertTrue(jogo.abertura_concluida)

        # 2. Pular imediato por ESC
        jogo2 = Jogo(escala=1, pular_abertura=False)
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        jogo2.processar_eventos()
        self.assertEqual(jogo2.estado, ESTADO_MENU)
        self.assertTrue(jogo2.abertura_concluida)

        # 3. Controle Joystick A (btn 0) avanca e Start (btn 7) pula
        jogo3 = Jogo(escala=1, pular_abertura=False)
        pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, joy=0, button=0))
        jogo3.processar_eventos()
        self.assertEqual(jogo3.abertura_etapa, 1)

        pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, joy=0, button=7))
        jogo3.processar_eventos()
        self.assertEqual(jogo3.estado, ESTADO_MENU)
        self.assertTrue(jogo3.abertura_concluida)

    def test_desenhar_abertura_pre_menu_zero_alloc_pos_warmup(self) -> None:
        ui = UI()
        surf = pygame.Surface((640, 360))

        # Warm-up das 3 etapas e seus caches/halos
        ui.desenhar_abertura_pre_menu(surf, tick=5, timer=5, duracao_total=450, etapa=0)
        ui.desenhar_abertura_pre_menu(surf, tick=160, timer=160, duracao_total=450, etapa=1)
        ui.desenhar_abertura_pre_menu(surf, tick=320, timer=320, duracao_total=450, etapa=2)

        with patch("pygame.Surface", side_effect=AssertionError("Alocacao de pygame.Surface proibida na abertura!")):
            ui.desenhar_abertura_pre_menu(surf, tick=70, timer=70, duracao_total=450, etapa=0)
            ui.desenhar_abertura_pre_menu(surf, tick=220, timer=220, duracao_total=450, etapa=1)
            ui.desenhar_abertura_pre_menu(surf, tick=445, timer=445, duracao_total=450, etapa=2)


if __name__ == "__main__":
    unittest.main()
