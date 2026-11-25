"""Testes de integração do Sprint 2 (Stage 2B) em main.py."""

import math
import os
import pathlib
import sys
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

import pygame
import main
import props
from efeitos import ProjetilInimigo
from enemy import Enemy


class TestS2Integration(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo = main.Jogo(escala=3, pular_abertura=True)
        self.jogo.speedrun_ativo = False
        self.jogo.estado = main.ESTADO_FASE
        self.jogo.iniciar_fase(1)
        self.jogo.dialogo_fase_ativo = False
        self.jogo.timer_fala_fase = 0
        self.jogo.congelar_combate_intro = 0
        self.jogo.efeitos.resetar_hitstop()

    def test_portal_entrada_36f_e_evento_climax(self) -> None:
        self.assertEqual(self.jogo.portal_entrada_timer, 36)
        self.jogo.atualizar()
        self.assertEqual(self.jogo.portal_entrada_timer, 35)
        self.jogo.desenhar()

        self.jogo._spawna_horda(2)
        self.assertIsNotNone(self.jogo.evento_arena_ativo)
        self.assertEqual(
            self.jogo.evento_arena_ativo.get("tipo"),
            self.jogo.level_data["evento_climax"]["tipo"],
        )

    def test_just_frame_deflect_2x_vel_4x_dano_e_perfuracao(self) -> None:
        self.jogo.inimigos.clear()
        self.jogo.projeteis_inimigos.clear()
        self.jogo.paredes.clear()

        self.jogo.player.pos_x = 160.0
        self.jogo.player.pos_y = 200.0
        self.jogo.player.rect.center = (160, 200)
        self.jogo.player.olhando_direcao = (1, 0)
        self.jogo.player.atacando = True
        self.jogo.player.duracao_ataque = 10
        self.jogo.player.tempo_ataque = 9  # primeiros 3 frames -> Just-Frame
        self.jogo.player.cooldown_ataque = 12
        self.jogo.player._posicionar_hitbox()
        self.assertTrue(self.jogo.player.esta_em_just_frame_deflect())

        dbox = self.jogo.player.obter_deflect_box()
        proj = ProjetilInimigo(
            dbox.centerx,
            dbox.centery,
            -4.0,
            0.0,
            dano=10,
        )
        self.jogo.projeteis_inimigos.append(proj)

        # Dois inimigos alinhados para testar perfuração de 1 alvo
        ini1 = Enemy(dbox.centerx + 40, dbox.centery, vida=200, vel=0.0, dano=5, tipo="infectado")
        ini2 = Enemy(dbox.centerx + 80, dbox.centery, vida=200, vel=0.0, dano=5, tipo="infectado")
        self.jogo.inimigos.extend([ini1, ini2])

        self.jogo.atualizar()

        self.assertTrue(proj.refletido)
        self.assertEqual(proj.dano, 40)  # 4.0x de 10
        self.assertAlmostEqual(math.hypot(proj.vx, proj.vy), 8.0, places=2)  # 2.0x de 4.0
        self.assertEqual(self.jogo.player.cooldown_ataque, 0)

        # Simula avanço do projétil refletido pelos dois inimigos
        for _ in range(15):
            if not proj.ativo:
                break
            self.jogo.efeitos.resetar_hitstop()
            self.jogo.atualizar()

        self.assertLess(ini1.vida, 200)
        self.assertLess(ini2.vida, 200)
        self.assertFalse(proj.ativo)

    def test_carimbada_civica_hitstop_supremo_e_drop_snack(self) -> None:
        self.jogo.inimigos.clear()
        self.jogo.snacks_cura.clear()
        vida_inicial = int(self.jogo.player.vida_max * 0.30)
        self.jogo.player.vida = vida_inicial  # < 40%
        self.jogo.player.energia_supremo = 0.0
        self.jogo.player.golpe_pesado = True
        self.jogo.player.atacando = True
        self.jogo.player.tempo_ataque = 9
        self.jogo._posicionar_hitbox() if hasattr(self.jogo, "_posicionar_hitbox") else self.jogo.player._posicionar_hitbox()

        ini = Enemy(
            self.jogo.player.hitbox_ataque.centerx,
            self.jogo.player.hitbox_ataque.centery,
            vida=100,
            vel=0.0,
            dano=5,
            tipo="infectado",
        )
        ini.stun_timer = 30
        self.jogo.inimigos.append(ini)

        self.jogo.atualizar()

        self.assertIsNotNone(ini.evento_carimbada_civica)
        self.assertTrue(self.jogo.efeitos.hitstop_ativo())
        self.assertGreaterEqual(self.jogo.player.energia_supremo, 15.0)
        self.assertTrue(len(self.jogo.snacks_cura) == 1 or self.jogo.player.vida > vida_inicial)
        self.assertGreater(self.jogo._carimbada_snack_cooldown, 0)

    def test_domino_em_cadeia_e_props(self) -> None:
        self.jogo.inimigos.clear()
        self.jogo.props_destrutiveis.clear()
        self.jogo.paredes.clear()

        ini1 = Enemy(200, 180, vida=100, vel=0.0, dano=5, tipo="infectado")
        ini2 = Enemy(208, 180, vida=100, vel=0.0, dano=5, tipo="infectado")
        ini1.aplicar_knockback_pesado(6.0, 0.0)
        prop = props.PropDestrutivel(x=200, y=180, fase=1)
        prop.rect.center = (206, 180)
        self.jogo.inimigos.extend([ini1, ini2])
        self.jogo.props_destrutiveis.append(prop)

        self.jogo.atualizar()

        self.assertTrue(prop.destruido)
        self.assertTrue(ini2.voando_knockback)
        self.assertGreater(ini2.vx_kb, 1.8)
        self.assertLess(ini2.vx_kb, 4.0)

    def test_febre_havaiana_combo_e_reset_ao_dano(self) -> None:
        self.jogo.combo_atual = 9
        self.jogo._incrementar_combo()
        self.assertEqual(self.jogo.combo_atual, 10)
        self.assertTrue(self.jogo.player.febre_havaiana_ativa)

        self.jogo.player.invulneravel_timer = 0
        self.jogo.player.escudo_ativo = False
        self.jogo.player.tomar_dano(10)
        self.assertFalse(self.jogo.player.febre_havaiana_ativa)

    def test_vitoria_anim_timer_65f_e_micro_zoom_retorno(self) -> None:
        self.jogo.forcar_anim_vitoria = True
        self.jogo.inimigos_derrotados_fase = self.jogo.total_inimigos_fase
        self.jogo.fragmento_bloqueado = False
        self.jogo.inimigos.clear()
        self.jogo.inimigos_pendentes_horda.clear()
        self.jogo.player.rect.center = self.jogo.fragmento_rect.center

        self.jogo.atualizar()
        self.assertEqual(self.jogo.vitoria_anim_timer, 65)
        self.assertEqual(self.jogo.estado, main.ESTADO_FASE)

        for _ in range(65):
            self.jogo.desenhar()
            self.jogo.atualizar()

        self.assertEqual(self.jogo.vitoria_anim_timer, 0)
        self.assertEqual(self.jogo.estado, main.ESTADO_VITORIA)

        # Micro-zoom retorna exatamente à escala inteira
        self.jogo.micro_zoom_timer = 2
        self.jogo.micro_zoom_fator = 1.06
        self.jogo.estado = main.ESTADO_FASE
        self.jogo.atualizar()
        self.jogo.atualizar()
        self.assertEqual(self.jogo.micro_zoom_timer, 0)
        self.assertEqual(self.jogo.micro_zoom_fator, 1.0)


if __name__ == "__main__":
    unittest.main()
