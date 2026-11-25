import os
import time
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

import main as jogo_mod
from enemy import Enemy
from player import aplicar_deadzone_radial


class _DummyJoystick:
    def __init__(self, nome: str, ax: float = 0.0, ay: float = 0.0, inst_id: int = 0) -> None:
        self._nome = nome
        self._ax = ax
        self._ay = ay
        self._inst_id = inst_id

    def get_name(self) -> str:
        return self._nome

    def get_instance_id(self) -> int:
        return self._inst_id

    def get_axis(self, idx: int) -> float:
        return self._ax if idx == 0 else (self._ay if idx == 1 else 0.0)

    def get_numhats(self) -> int:
        return 0

    def get_numbuttons(self) -> int:
        return 8

    def get_button(self, idx: int) -> int:
        return 0


class TestSprint1Integration(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    def setUp(self) -> None:
        self.jogo = jogo_mod.Jogo()
        self.jogo.iniciar_fase(1)

    def tearDown(self) -> None:
        pygame.event.clear()

    def test_deadzone_radial_no_analogico(self) -> None:
        dx_peq, dy_peq = aplicar_deadzone_radial(0.10, 0.10)
        self.assertEqual((dx_peq, dy_peq), (0.0, 0.0))

        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0
        self.jogo.congelar_combate_intro = 0

        joy = _DummyJoystick("Xbox Wireless Controller", ax=0.12, ay=-0.10)
        self.jogo.joysticks = [joy]
        with patch.object(self.jogo.player, "processar_input") as mock_proc:
            self.jogo.atualizar()
            args, kwargs = mock_proc.call_args
            gp = kwargs["input_gamepad"]
            self.assertEqual((gp[0], gp[1]), (0.0, 0.0))

        joy_ativo = _DummyJoystick("Xbox Wireless Controller", ax=0.80, ay=0.0)
        self.jogo.joysticks = [joy_ativo]
        with patch.object(self.jogo.player, "processar_input") as mock_proc:
            self.jogo.atualizar()
            _, kwargs = mock_proc.call_args
            gp = kwargs["input_gamepad"]
            self.assertGreater(gp[0], 0.5)
            self.assertAlmostEqual(gp[1], 0.0, places=4)

    def test_reiniciar_fase_rapido_pular_codec(self) -> None:
        self.assertIsNotNone(self.jogo.card_fase)
        self.assertTrue(self.jogo.card_fase.ativo)
        self.assertTrue(self.jogo.gerenciador_codec.ativo)

        t0 = time.perf_counter()
        self.jogo.reiniciar_fase_rapido(pular_codec=True)
        elapsed = time.perf_counter() - t0

        self.assertLess(elapsed, 0.25)
        self.assertEqual(self.jogo.estado, jogo_mod.ESTADO_FASE)
        self.assertFalse(self.jogo.card_fase.ativo)
        self.assertFalse(self.jogo.gerenciador_codec.ativo)
        self.assertFalse(self.jogo.dialogo_fase_ativo)

    def test_tecla_r_instant_retry_fase_e_gameover(self) -> None:
        self.jogo.estado = jogo_mod.ESTADO_GAMEOVER
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r, mod=0))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, jogo_mod.ESTADO_FASE)
        self.assertFalse(self.jogo.card_fase.ativo)
        self.assertFalse(self.jogo.gerenciador_codec.ativo)

        self.jogo.card_fase.timer = 100
        self.jogo.gerenciador_codec.ativo = True
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_r, mod=0))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, jogo_mod.ESTADO_FASE)
        self.assertFalse(self.jogo.card_fase.ativo)
        self.assertFalse(self.jogo.gerenciador_codec.ativo)

    def test_autodetecao_kb_xbox_ps(self) -> None:
        joy_ps = _DummyJoystick("DualSense Wireless Controller", inst_id=11)
        joy_xbox = _DummyJoystick("Xbox Series X Controller", inst_id=22)
        self.jogo.joysticks = [joy_ps, joy_xbox]

        pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, button=1, instance_id=11))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.ui.dispositivo_input, "ps")

        pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, button=1, instance_id=22))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.ui.dispositivo_input, "xbox")

        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_w, mod=0))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.ui.dispositivo_input, "kb")

    def test_aim_assist_integrado_no_combate(self) -> None:
        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0
        self.jogo.congelar_combate_intro = 0
        self.jogo.gerenciador_codec.ativo = False
        self.jogo.player.olhando_direcao = (1, 0)
        self.jogo.player.cooldown_ataque = 0
        self.jogo.player.atacando = False

        alvo = Enemy(self.jogo.player.rect.centerx + 40, self.jogo.player.rect.centery + 8, tipo="infectado")
        alvo.ativo = True
        alvo.vida = 20
        self.jogo.inimigos = [alvo]

        self.jogo.joysticks = [_DummyJoystick("Xbox Controller", inst_id=33)]
        pygame.event.post(pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=33))
        self.jogo.processar_eventos()

        self.assertTrue(self.jogo.player.atacando)
        self.assertIsNotNone(self.jogo.player._direcao_aim_ataque)
        self.assertGreater(self.jogo.player._direcao_aim_ataque[0], 0.9)
        self.assertGreater(self.jogo.player._direcao_aim_ataque[1], 0.0)

    def test_poeira_frenagem_disparada_e_flag_resetada(self) -> None:
        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0
        self.jogo.congelar_combate_intro = 0
        self.jogo.efeitos.poeira_frenagem.clear()

        def _marcar_frenagem(*args, **kwargs):
            self.jogo.player.evento_poeira_frenagem = True

        with patch.object(self.jogo.player, "processar_input", side_effect=_marcar_frenagem):
            self.jogo.atualizar()

        self.assertFalse(self.jogo.player.evento_poeira_frenagem)
        self.assertGreater(len(self.jogo.efeitos.poeira_frenagem), 0)

    def test_camera_look_ahead_limitado_e_crt_pos_escala(self) -> None:
        self.jogo.player.vetor_movimento = (1.0, -1.0)
        for _ in range(30):
            self.jogo.atualizar()
        off_x, off_y = self.jogo.calcular_offset_camera()
        self.assertLessEqual(abs(off_x), 3)
        self.assertLessEqual(abs(off_y), 3)

        self.jogo.filtro_crt = "suave"
        self.jogo._buffer_scanlines_crt = None
        self.jogo.desenhar()
        self.assertIsNotNone(self.jogo._buffer_scanlines_crt)
        self.assertEqual(self.jogo._buffer_scanlines_crt.get_size(), self.jogo._buffer_janela_escalada.get_size())


if __name__ == "__main__":
    unittest.main()
