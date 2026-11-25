import math
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from player import Player, aplicar_deadzone_radial


class TestS1Player(unittest.TestCase):
    # ------------------------------------------------------------------ 1. Corner-sliding
    def test_corner_sliding_nudge_em_sobreposicao_rasa(self) -> None:
        p = Player(100, 100)
        # Parede à direita, com sobreposição rasa de 5 px na quina superior (rect.bottom = 116, parede.top = 111)
        parede = pygame.Rect(p.rect.right + 1, p.rect.bottom - 5, 32, 32)
        y_inicial = p.y
        p._mover(3.0, 0.0, [parede])
        delta_y = y_inicial - p.y
        self.assertGreaterEqual(delta_y, 1.8)
        self.assertLessEqual(delta_y, 2.5)
        self.assertEqual(p.rect.right, parede.left)

    def test_corner_sliding_nao_ocorre_se_sobreposicao_profunda(self) -> None:
        p = Player(100, 100)
        parede = pygame.Rect(p.rect.right + 1, p.rect.top - 4, 32, 40)
        y_inicial = p.y
        p._mover(3.0, 0.0, [parede])
        self.assertEqual(p.y, y_inicial)

    def test_corner_sliding_bloqueado_se_espaco_adjacente_ocupado(self) -> None:
        p = Player(100, 100)
        parede = pygame.Rect(p.rect.right + 1, p.rect.bottom - 5, 32, 32)
        teto_bloqueio = pygame.Rect(p.rect.left, p.rect.top - 2, p.rect.width, 2)
        y_inicial = p.y
        p._mover(3.0, 0.0, [parede, teto_bloqueio])
        self.assertEqual(p.y, y_inicial)

    def test_corner_sliding_funciona_durante_dash(self) -> None:
        p = Player(100, 100)
        p.dash_timer = 5
        parede = pygame.Rect(p.rect.right + 1, p.rect.bottom - 4, 32, 32)
        y_inicial = p.y
        p._mover(6.0, 0.5, [parede])
        self.assertLess(p.y, y_inicial)

    # ------------------------------------------------------------------ 2. Deadzone radial + micro-rampa
    def test_deadzone_radial_zera_ruido_e_reescala(self) -> None:
        self.assertEqual(aplicar_deadzone_radial(0.10, 0.10, 0.22), (0.0, 0.0))
        rx, ry = aplicar_deadzone_radial(0.61, 0.0, 0.22)
        self.assertAlmostEqual(rx, 0.5, places=4)
        self.assertAlmostEqual(ry, 0.0, places=4)
        self.assertEqual(aplicar_deadzone_radial(1.0, 0.0, 0.22), (1.0, 0.0))

    def test_processar_input_ignora_ruido_analogico_na_deadzone(self) -> None:
        p = Player(100, 100)
        x0, y0 = p.x, p.y
        p.processar_input({}, [], input_gamepad=(0.12, 0.12, False, False))
        self.assertEqual((p.x, p.y), (x0, y0))
        self.assertFalse(p.andando)

    def test_micro_rampa_aceleracao_3f_frenagem_4f_e_pivot_snap(self) -> None:
        p = Player(100, 100)
        # Aceleração: frame 1 já move, frame 3 atinge 100%
        p.processar_input({pygame.K_d: True}, [])
        self.assertGreater(p.x, 100.0)
        self.assertAlmostEqual(p._vel_ramp_x, 1.0 / 3.0, places=4)
        p.processar_input({pygame.K_d: True}, [])
        self.assertAlmostEqual(p._vel_ramp_x, 2.0 / 3.0, places=4)
        p.processar_input({pygame.K_d: True}, [])
        self.assertAlmostEqual(p._vel_ramp_x, 1.0, places=4)

        # Pivot snap instantâneo + evento_poeira_frenagem
        p.processar_input({pygame.K_a: True}, [])
        self.assertTrue(p.evento_poeira_frenagem)
        self.assertLess(p._vel_ramp_x, 0.0)

        # Completa rampa para esquerda e testa frenagem em 4 frames
        p.processar_input({pygame.K_a: True}, [])
        p.processar_input({pygame.K_a: True}, [])
        self.assertAlmostEqual(p._vel_ramp_x, -1.0, places=4)
        self.assertFalse(p.evento_poeira_frenagem)

        for _ in range(3):
            p.processar_input({}, [])
            self.assertLess(p._vel_ramp_x, 0.0)
        p.processar_input({}, [])
        self.assertEqual(p._vel_ramp_x, 0.0)

    # ------------------------------------------------------------------ 3. Aim-Assist cônico
    def test_aim_assist_conico_orienta_lunge_e_hitbox(self) -> None:
        p = Player(100, 100)
        p.olhando_direcao = (1, 0)
        # Alvo dentro de ±22° (dy=12, dx=48 -> ~14°) e alcance <= 64 px
        alvo_proximo = pygame.Rect(148 - 10, 112 - 10, 20, 20)
        alvo_longe = pygame.Rect(180 - 10, 100 - 10, 20, 20)  # 80 px (> 64)
        p.iniciar_ataque(alvos_aim=[alvo_longe, alvo_proximo])

        self.assertGreater(p.y, 100.0, "Micro-lunge deve inclinar para baixo rumo ao alvo")
        self.assertGreater(p.hitbox_ataque.centery, p.rect.centery)

    def test_aim_assist_ignora_alvo_fora_do_cone_ou_alcance(self) -> None:
        p = Player(100, 100)
        p.olhando_direcao = (1, 0)
        alvo_fora_cone = pygame.Rect(130 - 10, 130 - 10, 20, 20)  # 45° (> 22°)
        alvo_fora_alcance = pygame.Rect(175 - 10, 100 - 10, 20, 20)  # 75 px (> 64)
        p.iniciar_ataque(alvos_aim=[alvo_fora_cone, alvo_fora_alcance])

        self.assertEqual(p.y, 100.0)
        self.assertEqual(p.hitbox_ataque.centery, p.rect.centery)

    # ------------------------------------------------------------------ 4. Velocity lean cacheado (zero-alloc)
    def test_velocity_lean_angulos_e_zero_alloc_pos_warmup(self) -> None:
        p = Player(100, 100)
        surf = pygame.Surface((320, 180))

        # Direita -> -5°, Esquerda -> +5°, Parado -> 0°
        p._vel_ramp_x = 0.8
        self.assertEqual(p._obter_angulo_lean(), -5)
        p.desenhar(surf)  # warmup

        p._vel_ramp_x = -0.8
        self.assertEqual(p._obter_angulo_lean(), 5)
        p.desenhar(surf)  # warmup

        p._vel_ramp_x = 0.0
        self.assertEqual(p._obter_angulo_lean(), 0)
        p.desenhar(surf)  # warmup

        # Pós-warmup: 0 chamadas a pygame.transform.rotate e 0 alocações de Surface no lean
        rot_orig = pygame.transform.rotate
        chamadas_rotate = 0

        def contar_rotate(s: pygame.Surface, ang: float) -> pygame.Surface:
            nonlocal chamadas_rotate
            chamadas_rotate += 1
            return rot_orig(s, ang)

        pygame.transform.rotate = contar_rotate
        try:
            p._vel_ramp_x = 0.8
            p.desenhar(surf)
            p._vel_ramp_x = -0.8
            p.desenhar(surf)
            p._vel_ramp_x = 0.0
            p.desenhar(surf)
        finally:
            pygame.transform.rotate = rot_orig

        self.assertEqual(chamadas_rotate, 0, "Velocity lean deve ser zero-alloc pós-warmup")


if __name__ == "__main__":
    unittest.main()
