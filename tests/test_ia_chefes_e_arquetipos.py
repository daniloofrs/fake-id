import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from enemy import Enemy


class TestIAChefesEArquetipos(unittest.TestCase):
    def test_shadow_mclovin_fase2_alterna_investida_e_hadouken_sem_duplo_decremento(self) -> None:
        boss = Enemy(220, 100, vida=400, vel=1.25, dano=30, tipo="shadow_mclovin")
        boss.vida = 160  # <= 50% (Modo Fúria)
        alvo = pygame.Rect(100, 100, 24, 32)  # 120px (dentro de 70..240)

        boss.cooldown_especial = 10
        boss.atualizar(alvo, [])
        self.assertEqual(
            boss.cooldown_especial, 9,
            "cooldown_especial deve decrementar apenas 1 por tick, nunca 2x!"
        )

        # Força disparos sucessivos em distância média (120px)
        modos_vistos = set()
        for _ in range(2):
            boss.pos_x = 220.0
            boss.pos_y = 100.0
            boss.rect.topleft = (220, 100)
            boss.estado_ia = "normal"
            boss.cooldown_especial = 1
            boss.atualizar(alvo, [])
            modos_vistos.add(boss.estado_ia)
            # Consome a ação telegrafada até finalizar
            for _ in range(40):
                boss.atualizar(alvo, [])

        self.assertIn("telegrafando", modos_vistos)
        self.assertIn("telegrafando_boss", modos_vistos)

    def test_shadow_mclovin_alternancia_continua_distancia_media(self) -> None:
        """Garante que em distância média o chefe alterna com precisão: Dash -> Hadouken -> Dash -> Hadouken."""
        boss = Enemy(220, 100, vida=400, vel=1.25, dano=30, tipo="shadow_mclovin")
        boss.vida = 150  # Modo Fúria <= 50%
        alvo = pygame.Rect(100, 100, 24, 32)  # ~120px

        historico_ataques = []
        for _ in range(4):
            boss.pos_x = 220.0
            boss.pos_y = 100.0
            boss.rect.topleft = (220, 100)
            boss.estado_ia = "normal"
            boss.cooldown_especial = 1
            boss.atualizar(alvo, [])
            historico_ataques.append(boss.estado_ia)
            for _ in range(40):
                boss.atualizar(alvo, [])

        self.assertEqual(
            historico_ataques,
            ["telegrafando", "telegrafando_boss", "telegrafando", "telegrafando_boss"],
            "Shadow McLovin deve alternar estritamente entre investida e hadouken a média distância"
        )

    def test_shadow_mclovin_fora_da_faixa_dispara_hadouken_sem_dash(self) -> None:
        """Verifica que dist >= 240px (ex: 300px) ou dist <= 70px (ex: 50px) dispara telegrafando_boss sem dash."""
        boss = Enemy(400, 100, vida=400, vel=1.25, dano=30, tipo="shadow_mclovin")
        boss.vida = 150  # Modo Fúria <= 50%
        alvo = pygame.Rect(100, 100, 24, 32)  # dist ~ 288px (> 240px)

        # Mesmo com _boss_alternar_ataque alternando, dist >= 240px sempre deve escolher telegrafando_boss
        boss.cooldown_especial = 1
        boss.atualizar(alvo, [])
        self.assertEqual(
            boss.estado_ia, "telegrafando_boss",
            "A longa distância (>= 240px) Shadow McLovin deve priorizar Hadouken sombrio"
        )

        # Testa a curta distância (<= 70px)
        boss.estado_ia = "normal"
        boss.pos_x = 150.0  # dist ~ 41px (< 70px)
        boss.rect.topleft = (150, 100)
        boss.cooldown_especial = 1
        boss.atualizar(alvo, [])
        self.assertEqual(
            boss.estado_ia, "telegrafando_boss",
            "A curta distância (<= 70px) Shadow McLovin deve priorizar Hadouken sombrio"
        )

    def test_arquetipos_fases_4_5_6_ativos(self) -> None:
        alvo = pygame.Rect(100, 100, 24, 32)

        chitauri = Enemy(240, 100, tipo="chitauri")
        chitauri.cooldown_especial = 1
        chitauri.atualizar(alvo, [])
        self.assertEqual(chitauri.estado_ia, "telegrafando_tiro")

        thanos = Enemy(240, 100, tipo="soldado_thanos")
        thanos.cooldown_especial = 1
        thanos.atualizar(alvo, [])
        self.assertEqual(thanos.estado_ia, "telegrafando_tiro")

        buzz = Enemy(240, 100, tipo="buzz_bomber")
        buzz.cooldown_especial = 1
        buzz.atualizar(alvo, [])
        self.assertEqual(buzz.estado_ia, "telegrafando_tiro")

        foxy = Enemy(240, 100, tipo="foxy")
        foxy.cooldown_especial = 1
        foxy.atualizar(alvo, [])
        self.assertEqual(foxy.estado_ia, "telegrafando")


if __name__ == "__main__":
    unittest.main()
