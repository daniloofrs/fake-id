import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import player as player_mod
from player import Player
from enemy import Enemy


class TestAAAExpressividadeSpritesFase03(unittest.TestCase):
    def test_squash_stretch_combo_123_e_dash_direcional(self) -> None:
        p = Player(160, 160)
        alvo = object()

        # Hit 1 startup preserva proporcao anatomica (1.0x) e deforma na conexao
        p.iniciar_ataque()
        self.assertEqual(p.combo_golpe_atual, 1)
        self.assertAlmostEqual(p.escala_x, 1.0)
        self.assertAlmostEqual(p.escala_y, 1.0)
        self.assertTrue(p.registrar_acerto(alvo))
        self.assertAlmostEqual(p.escala_x, 1.14)
        self.assertAlmostEqual(p.escala_y, 0.90)

        # Hit 2 uppercut vertical
        p.atacando = False
        p.cooldown_ataque = 0
        p.iniciar_ataque()
        self.assertEqual(p.combo_golpe_atual, 2)
        self.assertAlmostEqual(p.escala_x, 0.90)
        self.assertAlmostEqual(p.escala_y, 1.14)

        # Hit 3 finalizador pesado
        p.atacando = False
        p.cooldown_ataque = 0
        p.iniciar_ataque()
        self.assertEqual(p.combo_golpe_atual, 3)
        self.assertTrue(p.golpe_pesado)
        self.assertAlmostEqual(p.escala_x, 1.28)
        self.assertAlmostEqual(p.escala_y, 0.78)

        # Dash direcional horizontal vs vertical
        p_horiz = Player(160, 160)
        p_horiz.iniciar_dash(1.0, 0.0)
        self.assertAlmostEqual(p_horiz.escala_x, 1.24)
        self.assertAlmostEqual(p_horiz.escala_y, 0.80)

        p_vert = Player(160, 160)
        p_vert.iniciar_dash(0.0, 1.0)
        self.assertAlmostEqual(p_vert.escala_x, 0.82)
        self.assertAlmostEqual(p_vert.escala_y, 1.22)

    def test_afterimages_bicolores_ancora_midbottom_e_sombra_reativa(self) -> None:
        player_mod._CACHE_SOMBRA_PLAYER.clear()
        p = Player(160, 160)
        surf = pygame.Surface((640, 360))

        p.desenhar(surf)
        self.assertIn((24, 8), player_mod._CACHE_SOMBRA_PLAYER)

        self.assertTrue(p.iniciar_dash(1.0, 0.0))
        self.assertEqual(len(p.sombras_dash), 1)
        self.assertEqual(p.sombras_dash[0]["pos"], (p.rect.centerx, p.rect.bottom + 1))
        self.assertEqual(p.sombras_dash[0]["cor"], (0, 235, 255))

        p.desenhar(surf)
        self.assertIn((round(24 * 1.24), 8), player_mod._CACHE_SOMBRA_PLAYER)

        # Upgrade para Perfect Dash tinge os fantasmas para Ouro
        p.ativar_perfect_dash()
        self.assertEqual(p.sombras_dash[0]["cor"], (255, 215, 0))
        p.processar_input({}, [])
        self.assertEqual(p.sombras_dash[-1]["cor"], (255, 215, 0))

    def test_enemy_contorno_semantico_e_squash_ataque(self) -> None:
        ini = Enemy(160, 160, vida=100, tipo="infectado")
        self.assertEqual(ini.obter_cor_contorno(), (235, 35, 35))

        ini.eh_campeao_alfa = True
        self.assertEqual(ini.obter_cor_contorno(), (255, 200, 35))

        ini.timer_enfraquecido = 30
        self.assertEqual(ini.obter_cor_contorno(), (0, 235, 255))

        boss = Enemy(200, 200, vida=40, tipo="shadow_mclovin")
        boss.vida_max = 100
        self.assertEqual(boss.obter_cor_contorno(), (210, 45, 255))

        ini.disparar_animacao_ataque(14)
        self.assertAlmostEqual(ini.escala_x, 1.18)
        self.assertAlmostEqual(ini.escala_y, 0.85)

    def test_zero_alocacao_surface_apos_warmup_fase03(self) -> None:
        surf = pygame.Surface((640, 360))
        p = Player(160, 160)
        p.iniciar_dash(1.0, 0.0)
        p.hit_flash_timer = 10

        champ = Enemy(220, 180, vida=100, tipo="infectado")
        champ.eh_campeao_alfa = True
        champ.timer_enfraquecido = 20
        champ.tempo_hit = 5

        boss = Enemy(300, 180, vida=40, tipo="shadow_mclovin")
        boss.vida_max = 100
        boss.escudo_boss_ativo = True

        # Frame 1 warm-up popula caches de sombra, afterimage, hit-flash, escala, silhuetas e halo
        p.desenhar(surf)
        champ.desenhar(surf)
        boss.desenhar(surf)

        # Frame 2 no mesmo estado visual: zero pygame.Surface permitida
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no hot loop!")):
            p.desenhar(surf)
            champ.desenhar(surf)
            boss.desenhar(surf)


if __name__ == "__main__":
    unittest.main()
