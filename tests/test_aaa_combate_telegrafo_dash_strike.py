import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from enemy import Enemy
from player import Player
from efeitos import GerenciadorEfeitos
from main import Jogo


class TestAAACombateTelegrafoDashStrike(unittest.TestCase):
    def test_desenhar_telegrafo_chao_sem_alocar_surface(self) -> None:
        surf = pygame.Surface((640, 360))
        alvo = pygame.Rect(240, 120, 24, 32)

        # 1. Rusher telegrafando investida
        rusher = Enemy(120, 120, tipo="velociraptor")
        rusher.cooldown_especial = 1
        rusher.atualizar(alvo, [])
        self.assertEqual(rusher.estado_ia, "telegrafando")

        # 2. Creeper com fusível aceso
        creeper = Enemy(225, 120, tipo="creeper")
        creeper.atualizar(alvo, [])
        self.assertGreater(creeper.timer_fusivel, 0)

        # 3. Shooter mirando projétil
        shooter = Enemy(120, 200, tipo="soldado_plastico")
        shooter.cooldown_especial = 1
        shooter.atualizar(alvo, [])
        self.assertEqual(shooter.estado_ia, "telegrafando_tiro")

        # Renderização no chão NÃO pode alocar novas pygame.Surface por frame
        with patch("pygame.Surface", side_effect=AssertionError("Não deve alocar Surface no telegraph!")):
            rusher.desenhar_telegrafo_chao(surf)
            creeper.desenhar_telegrafo_chao(surf)
            shooter.desenhar_telegrafo_chao(surf)

    def test_dash_strike_ativa_durante_dash_com_hitbox_expandida(self) -> None:
        p = Player(100, 180)
        p.processar_input({pygame.K_LSHIFT: True, pygame.K_d: True}, [])
        self.assertGreater(p.dash_timer, 0)

        p.processar_input({pygame.K_SPACE: True, pygame.K_d: True}, [])
        self.assertTrue(p.atacando)
        self.assertTrue(p.golpe_dash_strike)
        self.assertTrue(p.golpe_pesado)
        self.assertLessEqual(p.dash_timer, 2)
        self.assertEqual(p.hitbox_ataque.width, 50)  # 40 * 1.25

        # Ao encerrar os 10 frames de ataque, flag golpe_dash_strike é limpa
        for _ in range(12):
            p.atualizar()
        self.assertFalse(p.atacando)
        self.assertFalse(p.golpe_dash_strike)

    def test_micro_lunge_respeita_colisao_com_parede(self) -> None:
        parede = pygame.Rect(120, 140, 20, 80)
        p = Player(106, 180)
        p.olhando_direcao = (1, 0)
        p.iniciar_ataque(dash_strike=True, obstaculos=[parede])
        self.assertLessEqual(p.rect.right, parede.left)

    def test_arco_corte_efeito_ciclo_e_desenho_sem_surface(self) -> None:
        ge = GerenciadorEfeitos()
        surf = pygame.Surface((640, 360))
        ge.criar_arco_corte(160.0, 120.0, 1.0, 0.0, raio=28.0, cor=(0, 240, 255))
        self.assertEqual(len(ge.arcos_corte), 1)

        with patch("pygame.Surface", side_effect=AssertionError("ArcoCorte não pode alocar Surface!")):
            ge.desenhar(surf, pygame.font.Font(None, 12))

        for _ in range(10):
            ge.atualizar()
        self.assertEqual(len(ge.arcos_corte), 0)

    def test_dash_strike_concede_supremo_extra_em_combate(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        jogo.player.x = 320.0
        jogo.player.y = 180.0
        jogo.player.rect.center = (320, 180)
        jogo.player.energia_supremo = 0.0
        jogo.player.olhando_direcao = (1, 0)
        jogo.player.iniciar_dash(1.0, 0.0)
        jogo.player.dash_just_started = False  # isola apenas o ganho de Dash-Strike (sem Perfect Dash)
        jogo.player.iniciar_ataque(dash_strike=True, obstaculos=jogo.paredes)

        ini = Enemy(346, 180, vida=100, tipo="infectado")
        jogo.inimigos = [ini]

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool)
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        # Golpe normal daria +10 (+15 com Fake ID); Dash-Strike soma +8 extras (+27 com Fake ID)
        self.assertGreater(jogo.player.energia_supremo, 20.0)
        self.assertLess(ini.vida, 100)


if __name__ == "__main__":
    unittest.main()
