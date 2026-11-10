from collections import defaultdict
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from main import Jogo
from player import Player
from enemy import Enemy
from ui import UI


class TestInputEPerfectDash(unittest.TestCase):
    def test_teclas_j_e_k_funcionam_para_atacar_e_dash(self) -> None:
        p = Player(100, 100)
        p.processar_input({pygame.K_j: True}, [])
        self.assertTrue(p.atacando, "Tecla J deveria iniciar ataque")

        p2 = Player(100, 100)
        p2.processar_input({pygame.K_k: True}, [])
        self.assertGreater(p2.dash_timer, 0, "Tecla K deveria iniciar dash")
        self.assertTrue(p2.dash_just_started)

    def test_perfect_dash_dispara_no_jogo_quando_inimigo_esta_proximo(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        ini = Enemy(jogo.player.rect.centerx + 30, jogo.player.rect.centery, tipo="infectado")
        jogo.inimigos = [ini]

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_LSHIFT: True})
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertGreater(jogo.player.perfect_dash_timer, 0, "Perfect Dash deve ativar em runtime!")
        self.assertFalse(jogo.player.dash_just_started, "Flag deve ser consumida após um dash")

    def test_perfect_dash_dispara_com_tecla_k(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        ini = Enemy(jogo.player.rect.centerx + 30, jogo.player.rect.centery, tipo="infectado")
        jogo.inimigos = [ini]

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_k: True})
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertGreater(jogo.player.perfect_dash_timer, 0, "Perfect Dash com tecla K deve ativar em runtime!")
        self.assertFalse(jogo.player.dash_just_started, "Flag deve ser consumida após um dash")

    def test_buffer_dash_registrado_durante_hitstop_e_executa_no_frame_seguinte(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0
        jogo.efeitos.aplicar_hitstop(1)
        jogo.player.dash_cooldown = 0
        jogo.player.dash_timer = 0

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_k: True})
            jogo.atualizar()
            self.assertGreater(getattr(jogo.player, "buffer_dash_timer", 0), 0, "Deveria registrar buffer_dash_timer no hitstop")
            self.assertEqual(jogo.player.dash_timer, 0, "Não deve executar dash durante hitstop")

            pygame.key.get_pressed = lambda: defaultdict(bool)
            jogo.atualizar()
            self.assertGreater(jogo.player.dash_timer, 0, "Dash enfileirado deve executar no frame seguinte")
            self.assertEqual(getattr(jogo.player, "buffer_dash_timer", 0), 0, "Buffer de dash deve ser consumido")
        finally:
            pygame.key.get_pressed = orig_get_pressed

    def test_buffer_dash_com_shift_durante_cooldown(self) -> None:
        p = Player(100, 100)
        p.dash_cooldown = 10
        p.dash_timer = 0
        p.processar_input({pygame.K_LSHIFT: True}, [])
        self.assertEqual(p.dash_timer, 0)
        self.assertGreater(getattr(p, "buffer_dash_timer", 0), 0)

    def test_buffer_ataque_registrado_durante_hitstop(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0
        jogo.efeitos.aplicar_hitstop(3)
        jogo.player.cooldown_ataque = 5
        jogo.player.atacando = False

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool, {pygame.K_SPACE: True})
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertGreater(jogo.player.buffer_ataque_timer, 0)

    def test_hud_pill_fake_id_muda_para_f_com_teia(self) -> None:
        ui = UI()
        p = Player(100, 100)
        p.itens = []
        txt_sem_teia, _ = ui._obter_rotulo_fake_id(p)
        self.assertTrue(txt_sem_teia.startswith("[E:"))

        p.itens = ["Teia do Homem-Aranha"]
        txt_com_teia, _ = ui._obter_rotulo_fake_id(p)
        self.assertTrue(txt_com_teia.startswith("[F:"))
        self.assertLessEqual(ui.obter_largura_action_pills(p), 110)


if __name__ == "__main__":
    unittest.main()
