"""
Testes TDD — Tarefa 4: Configuração de Notificações de Combate (Modo Foco em Combate).
Garante persistência de notificacoes_combate ("cinematica" | "foco_combate"),
alternância no menu de configurações e supressão de freeze-frame no modo foco em combate.
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import save
from main import Jogo


class TestConfiguracaoFocoCombate(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))
        cls.save_backup = None
        if save.existe_save():
            cls.save_backup = save.carregar_progresso()

    @classmethod
    def tearDownClass(cls) -> None:
        if cls.save_backup:
            save.salvar_progresso(
                fase_atual=cls.save_backup.get("fase_atual", 1),
                fases_concluidas=cls.save_backup.get("fases_concluidas", []),
                player=cls.save_backup.get("player", {}),
                configuracoes=cls.save_backup.get("configuracoes", {}),
                conquistas=cls.save_backup.get("conquistas", []),
                ranks=cls.save_backup.get("ranks", {}),
            )
        else:
            save.apagar_save()

    def setUp(self) -> None:
        self.jogo = Jogo(escala=1)
        self.jogo.iniciar_fase(1)
        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0

    def test_01_configuracao_padrao_e_sanitizacao_save(self) -> None:
        """Verifica se notificacoes_combate está presente nas configurações padrão e é sanitizado."""
        self.assertIn("notificacoes_combate", save.CONFIGURACOES_PADRAO)
        self.assertEqual(save.CONFIGURACOES_PADRAO["notificacoes_combate"], "cinematica")

        # Sanitização via salvar_configuracoes / carregar_configuracoes
        save.salvar_configuracoes({"notificacoes_combate": "modo_invalido_hacker"})
        cfg = save.carregar_configuracoes()
        self.assertEqual(cfg["notificacoes_combate"], "cinematica")

        save.salvar_configuracoes({"notificacoes_combate": "foco_combate"})
        cfg = save.carregar_configuracoes()
        self.assertEqual(cfg["notificacoes_combate"], "foco_combate")

    def test_02_alternancia_no_menu_de_configuracoes(self) -> None:
        """Alternar a opção de Notificações de Combate deve comutar entre cinematica e foco_combate."""
        self.jogo.config_aba = 0
        self.jogo.config_opcao = 7  # Opção 7 na Aba Jogo

        self.jogo.notificacoes_combate = "cinematica"
        self.jogo._executar_acao_configuracoes(direcao=1)
        self.assertEqual(self.jogo.notificacoes_combate, "foco_combate")

        self.jogo._executar_acao_configuracoes(direcao=1)
        self.assertEqual(self.jogo.notificacoes_combate, "cinematica")

    def test_03_modo_foco_combate_suprime_freeze_frame_no_spawn(self) -> None:
        """No modo foco_combate, o spawn do Campeão Alfa não congela o combate."""
        self.jogo.notificacoes_combate = "foco_combate"
        self.jogo.horda_atual = 3
        self.jogo._spawna_horda(3)

        self.assertIsNotNone(self.jogo.campeao_horda)
        # No modo foco, congelar_combate_intro deve ser 0 para combate fluido ininterrupto
        self.assertEqual(getattr(self.jogo, "congelar_combate_intro", 0), 0)
        self.assertLessEqual(getattr(self.jogo, "vs_splash_timer", 0), 30)


if __name__ == "__main__":
    unittest.main()
