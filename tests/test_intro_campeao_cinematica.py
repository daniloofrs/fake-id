"""
Testes TDD — Tarefa 1: Freeze-Frame Cinemático e Sequenciamento de Introdução de Campeão.
Garante que a Horda 3 não lance combate em tempo real debaixo do banner VS e que o Codec
aguarde a vinheta terminar antes de abrir transmissão no rádio.
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from main import Jogo
from enemy import Enemy


class TestIntroCampeaoCinematica(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def setUp(self) -> None:
        self.jogo = Jogo(escala=1)
        self.jogo.iniciar_fase(1)
        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0
        if hasattr(self.jogo, "gerenciador_codec"):
            self.jogo.gerenciador_codec.ativo = False
            self.jogo.gerenciador_codec.mensagem_atual = None
            self.jogo.gerenciador_codec.fila_mensagens.clear()

    def test_01_spawn_campeao_inicia_freeze_frame_e_enfileira_codec(self) -> None:
        """Ao atingir Horda 3 com campeão, congelar_combate_intro deve ser ativado e o Codec enfileirado."""
        self.jogo.horda_atual = 3
        self.jogo._spawna_horda(3)

        self.assertIsNotNone(self.jogo.campeao_horda)
        self.assertGreater(getattr(self.jogo, "congelar_combate_intro", 0), 0)
        self.assertGreater(getattr(self.jogo, "vs_splash_timer", 0), 0)
        # O Codec NÃO deve estar ativo ainda durante o banner VS
        self.assertFalse(self.jogo.gerenciador_codec.ativo)
        self.assertEqual(getattr(self.jogo, "confronto_codec_pendente", None), 1)

    def test_02_combate_e_inimigos_pausados_durante_freeze_frame(self) -> None:
        """Durante o freeze-frame, a posição dos combatentes não é alterada e o jogador não sofre dano."""
        self.jogo.horda_atual = 3
        self.jogo._spawna_horda(3)
        self.jogo.congelar_combate_intro = 30
        self.jogo.vs_splash_timer = 30

        pos_player_inicial = (self.jogo.player.x, self.jogo.player.y)
        hp_inicial = self.jogo.player.vida

        # Posiciona inimigo diretamente sobre o player
        ini = self.jogo.inimigos[0]
        ini.x = self.jogo.player.x
        ini.y = self.jogo.player.y
        ini.rect.center = self.jogo.player.rect.center
        pos_ini_inicial = (ini.x, ini.y)

        # Atualiza um frame do jogo
        self.jogo.atualizar()

        # Timer decai
        self.assertEqual(self.jogo.congelar_combate_intro, 29)
        # Ninguém se moveu
        self.assertEqual((self.jogo.player.x, self.jogo.player.y), pos_player_inicial)
        self.assertEqual((ini.x, ini.y), pos_ini_inicial)
        # Nenhum dano sofrido
        self.assertEqual(self.jogo.player.vida, hp_inicial)

    def test_03_codec_dispara_quando_splash_encerra(self) -> None:
        """Quando o timer de VS splash chega a 0, o Codec pendente é disparado sequencialmente."""
        self.jogo.horda_atual = 3
        self.jogo._spawna_horda(3)
        self.jogo.congelar_combate_intro = 1
        self.jogo.vs_splash_timer = 1

        self.assertFalse(self.jogo.gerenciador_codec.ativo)

        # Atualiza para zerar os timers
        self.jogo.atualizar()

        self.assertEqual(self.jogo.congelar_combate_intro, 0)
        self.assertEqual(self.jogo.vs_splash_timer, 0)
        self.assertIsNone(self.jogo.confronto_codec_pendente)
        self.assertTrue(self.jogo.gerenciador_codec.ativo)

    def test_04_skip_instantaneo_com_botao_de_acao(self) -> None:
        """Pressionar ataque/pulo pula o freeze-frame imediatamente."""
        self.jogo.horda_atual = 3
        self.jogo._spawna_horda(3)
        self.jogo.congelar_combate_intro = 50
        self.jogo.vs_splash_timer = 50

        # Simula método de pulo de intro
        self.jogo.pular_intro_campeao()

        self.assertEqual(self.jogo.congelar_combate_intro, 0)
        self.assertEqual(self.jogo.vs_splash_timer, 0)
        self.assertIsNone(self.jogo.confronto_codec_pendente)
        self.assertTrue(self.jogo.gerenciador_codec.ativo)


if __name__ == "__main__":
    unittest.main()
