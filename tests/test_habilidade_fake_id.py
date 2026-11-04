import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()
pygame.display.set_mode((640, 360))

from player import Player
from enemy import Enemy


class TestHabilidadeFakeID(unittest.TestCase):
    def setUp(self):
        self.player = Player(150, 150)

    def test_inicializacao_habilidade_fake_id(self):
        """Valida que o jogador inicia com cooldown zerado e timer de animação pronto."""
        self.assertEqual(self.player.cooldown_fake_id, 0)
        self.assertEqual(self.player.timer_anim_fake_id, 0)
        self.assertEqual(self.player.cooldown_fake_id_max, 900)

    def test_ativacao_habilidade_e_cooldown(self):
        """Valida acionamento da habilidade 'I AM MCLOVIN!' e bloqueio por cooldown."""
        sucesso = self.player.ativar_habilidade_fake_id()
        self.assertTrue(sucesso)
        self.assertEqual(self.player.cooldown_fake_id, 900)
        self.assertEqual(self.player.timer_anim_fake_id, 40)

        # Segunda tentativa imediata deve falhar pois está em cooldown
        sucesso_bloqueado = self.player.ativar_habilidade_fake_id()
        self.assertFalse(sucesso_bloqueado)

    def test_atualizacao_decaimento_cooldown(self):
        """Valida que atualizar() decrementa o cooldown e o timer de animação do Fake ID."""
        self.player.ativar_habilidade_fake_id()
        self.assertEqual(self.player.cooldown_fake_id, 900)
        self.assertEqual(self.player.timer_anim_fake_id, 40)

        self.player.atualizar()
        self.assertEqual(self.player.cooldown_fake_id, 899)
        self.assertEqual(self.player.timer_anim_fake_id, 39)

    def test_reset_fase_limpa_cooldown_fake_id(self):
        """Valida que reiniciar a fase restaura o cooldown da habilidade para zero imediatamente."""
        self.player.ativar_habilidade_fake_id()
        self.assertGreater(self.player.cooldown_fake_id, 0)
        self.assertGreater(self.player.timer_anim_fake_id, 0)

        self.player.reset_fase((80, 80))
        self.assertEqual(self.player.cooldown_fake_id, 0)
        self.assertEqual(self.player.timer_anim_fake_id, 0)

    def test_inimigo_atordoado_com_fake_id(self):
        """Valida que inimigo atordoado com timer_confuso_fake_id não se move nem ataca."""
        inimigo = Enemy(x=180, y=180, vida=50, vel=1.5, dano=10, tipo="slime")
        inimigo.timer_confuso_fake_id = 120

        pos_x_inicial = inimigo.pos_x
        pos_y_inicial = inimigo.pos_y

        # Atualiza o inimigo perseguindo o player
        inimigo.atualizar(self.player.rect, paredes=[])

        # A posição deve permanecer intacta enquanto confuso
        self.assertEqual(inimigo.pos_x, pos_x_inicial)
        self.assertEqual(inimigo.pos_y, pos_y_inicial)
        self.assertEqual(inimigo.timer_confuso_fake_id, 119)

    def test_desenho_com_habilidade_ativa_sem_crash(self):
        """Valida que tanto player quanto inimigos desenham seus estados especiais sem crash."""
        surf = pygame.Surface((640, 360))
        self.player.ativar_habilidade_fake_id()
        self.player.desenhar(surf)

        inimigo = Enemy(x=180, y=180, vida=50, vel=1.5, dano=10, tipo="slime")
        inimigo.timer_confuso_fake_id = 100
        inimigo.desenhar(surf)


if __name__ == "__main__":
    unittest.main()
