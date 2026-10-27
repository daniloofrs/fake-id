"""
Testes unitários para as melhorias de Game Feel, Áudio Reativo,
Input Buffering e Telegrafia de IA da suite gamedev-skills.
"""

import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from player import Player
from efeitos import GerenciadorScreenshake, GerenciadorEfeitos
from audio import AudioManager
from enemy import Enemy


class TestGamedevImprovements(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        if not pygame.display.get_init():
            pygame.display.init()
        pygame.display.set_mode((640, 360))

    def setUp(self):
        self.player = Player(100, 100)
        self.efeitos = GerenciadorEfeitos()
        self.audio = AudioManager()

    def test_trauma_screenshake_quadratico(self):
        """Valida modelo de trauma quadrático (trauma^2) e decaimento orgânico."""
        shake = GerenciadorScreenshake()
        self.assertEqual(shake.trauma, 0.0)

        # Adicionar trauma com clamping
        shake.adicionar_trauma(0.6)
        self.assertAlmostEqual(shake.trauma, 0.6)
        shake.adicionar_trauma(0.8)
        self.assertAlmostEqual(shake.trauma, 1.0)  # teto 1.0

        # Atualiza passos: deve decair suavemente
        shake.atualizar()
        self.assertLess(shake.trauma, 1.0)
        self.assertGreater(shake.trauma, 0.0)

        # Compatibilidade com tremer(intensidade)
        shake.trauma = 0.0
        shake.tremer(intensidade=3.0, duracao=5)
        self.assertGreater(shake.trauma, 0.0)

    def test_input_buffering_combate(self):
        """Valida enfileiramento de comandos de ataque durante cooldown ou dash."""
        # Jogador em cooldown de ataque
        self.player.cooldown_ataque = 12
        self.player.atacando = False
        self.player.dash_timer = 0

        # Dispara comando de ataque durante cooldown
        self.player.processar_input({pygame.K_SPACE: True}, [])
        self.assertEqual(self.player.buffer_ataque_timer, 8)
        self.assertFalse(self.player.atacando)  # ainda em cooldown

        # Avança 11 passos: cooldown cai para 1, buffer cai para 0
        # Vamos testar quando cooldown atinge 0 enquanto buffer ainda está ativo
        self.player.cooldown_ataque = 2
        self.player.buffer_ataque(5)
        self.player.atualizar()  # cooldown = 1, buffer = 4
        self.assertFalse(self.player.atacando)

        self.player.atualizar()  # cooldown = 0, buffer = 3 -> dispara ataque!
        self.assertTrue(self.player.atacando)
        self.assertEqual(self.player.buffer_ataque_timer, 0)

    def test_audio_sidechain_ducking_e_variacao(self):
        """Valida atenuação de BGM durante diálogos e variação de SFX."""
        if not self.audio.disponivel:
            self.skipTest("Mixer de áudio indisponível no ambiente headless.")

        # Teste de ducking
        self.audio.duck_bgm(True, fator=0.60)
        self.assertTrue(self.audio.ducking_ativo)
        self.assertEqual(self.audio.ducking_fator, 0.60)

        self.audio.duck_bgm(False)
        self.assertFalse(self.audio.ducking_ativo)
        self.assertEqual(self.audio.ducking_fator, 1.0)

        # Teste de SFX com variação (não deve levantar exceção)
        self.audio.tocar("golpe", variacao=True)
        self.audio.tocar("impacto", variacao=True)

    def test_telegrafia_ia_inimigos(self):
        """Valida que inimigos atiradores telegrafam antes de disparar projéteis."""
        inimigo_shooter = Enemy(100, 100, tipo="soldado_plastico")
        inimigo_shooter.cooldown_especial = 1
        alvo_rect = pygame.Rect(150, 100, 20, 20)

        # Quando cooldown chega a 0 e alvo está no alcance, entra em telegrafando_tiro
        inimigo_shooter.atualizar(alvo_rect, [])
        self.assertTrue(inimigo_shooter.estado_ia.startswith("telegrafando"))
        self.assertGreater(inimigo_shooter.timer_ia, 0)
        self.assertEqual(len(inimigo_shooter.novos_projeteis), 0)  # Não disparou ainda

        # Consome os frames de telegrafia
        for _ in range(inimigo_shooter.timer_ia + 1):
            inimigo_shooter.atualizar(alvo_rect, [])

        # Agora o projétil foi gerado de forma justa
        self.assertGreater(len(inimigo_shooter.novos_projeteis), 0)


if __name__ == "__main__":
    unittest.main()
