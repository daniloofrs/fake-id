"""
Testes de integração reais para Gimmicks Interativos com Player e Enemy reais (sem mocks).
Valida contratos de posição, dano, stun_timer, tempo_hit, knockback e superfícies pré-alocadas.
"""

import os
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame
pygame.init()

from player import Player
from enemy import Enemy
import props


class TestGimmicksReais(unittest.TestCase):
    def setUp(self) -> None:
        self.arena = pygame.Rect(50, 50, 700, 500)

    def test_gimmick_esporos_com_enemy_real(self) -> None:
        gimmick = props.GimmickEsporosTLOU(200, 200)
        inimigo = Enemy(210, 210, tipo="clicker")
        vida_inicial = inimigo.vida

        # Ativa o gimmick
        gimmick.ao_atingir(dano=10, vetor=(1.0, 0.0))
        self.assertTrue(gimmick.nuvem_ativa)

        # Atualiza a área tóxica
        gimmick.atualizar(dt=0.1, inimigos=[inimigo])
        self.assertLess(inimigo.vida, vida_inicial)
        self.assertGreater(inimigo.stun_timer, 0)
        self.assertIsNotNone(gimmick._surf_nuvem)

    def test_gimmick_runa_midgard_com_enemy_real(self) -> None:
        gimmick = props.GimmickRunaMidgard(200, 200)
        inimigo = Enemy(220, 200, tipo="clicker")
        vida_inicial = inimigo.vida

        gimmick.ao_atingir(dano=15, vetor=(0.0, 1.0))
        self.assertTrue(gimmick.pulso_ativo)

        gimmick.atualizar(dt=0.1, inimigos=[inimigo])
        self.assertLess(inimigo.vida, vida_inicial)
        self.assertTrue(getattr(inimigo, "congelado", False))
        self.assertGreater(inimigo.stun_timer, 0)

    def test_gimmick_tnt_com_enemy_real(self) -> None:
        gimmick = props.GimmickBlocoTNT(200, 200)
        inimigo = Enemy(220, 200, tipo="clicker")
        vida_inicial = inimigo.vida

        gimmick.ao_atingir(dano=5, vetor=(1.0, 0.0))
        self.assertTrue(gimmick.pavio_aceso)

        # Simula contagem do pavio até detonar
        gimmick.atualizar(dt=0.7, inimigos=[inimigo])
        self.assertTrue(gimmick.detonado)
        self.assertLess(inimigo.vida, vida_inicial)
        self.assertGreater(inimigo.stun_timer, 0)

    def test_gimmick_fnaf_atrai_enemy_real(self) -> None:
        gimmick = props.GimmickFliperamaFNAF(200, 200)
        inimigo = Enemy(250, 200, tipo="clicker")
        x_inicial = inimigo.pos_x

        gimmick.ao_atingir(dano=5, vetor=(0.0, 0.0))
        self.assertTrue(gimmick.arco_ativo)

        gimmick.atualizar(dt=0.05, inimigos=[inimigo])
        # Puxa em direção ao gimmick (x menor que 250)
        self.assertLess(inimigo.pos_x, x_inicial)
        self.assertEqual(inimigo.rect.centerx, round(inimigo.pos_x))
        self.assertGreater(inimigo.stun_timer, 0)

    def test_gimmick_mola_retro_com_player_real(self) -> None:
        gimmick = props.GimmickMolaRetro(200, 200, direcao=(1.0, -1.0))
        jogador = Player(200, 200)

        gimmick.ao_colidir_jogador(jogador)
        self.assertGreater(jogador.kb_vx, 0.0)
        self.assertLess(jogador.kb_vy, 0.0)
        self.assertGreater(jogador.invulneravel_timer, 0)

    def test_gimmick_reator_stark_repele_enemy_real(self) -> None:
        gimmick = props.GimmickReatorStark(200, 200)
        inimigo = Enemy(230, 200, tipo="clicker")
        x_inicial = inimigo.pos_x

        gimmick.ao_atingir(dano=10, vetor=(1.0, 0.0))
        self.assertTrue(gimmick.pulso_ativo)

        gimmick.atualizar(dt=0.05, inimigos=[inimigo])
        # Repele para longe (x maior que 230)
        self.assertGreater(inimigo.pos_x, x_inicial)
        self.assertEqual(inimigo.rect.centerx, round(inimigo.pos_x))

    def test_gimmick_armadilha_slasher_prende_enemy_real(self) -> None:
        gimmick = props.GimmickArmadilhaSlasher(200, 200)
        inimigo = Enemy(205, 205, tipo="clicker")
        vida_inicial = inimigo.vida

        gimmick.atualizar(dt=0.016, inimigos=[inimigo])
        self.assertFalse(gimmick.armada)
        self.assertLess(inimigo.vida, vida_inicial)
        self.assertGreater(getattr(inimigo, "preso_timer", 0), 0)

    def test_gimmick_tambor_quimico_com_enemy_real(self) -> None:
        gimmick = props.GimmickTamborQuimico(200, 200)
        inimigo = Enemy(210, 210, tipo="clicker")
        self.assertIsNotNone(gimmick._surf_poca)

        gimmick.ao_atingir(dano=10, vetor=(0.0, 1.0))
        self.assertTrue(gimmick.poca_ativa)

        gimmick.atualizar(dt=0.1, inimigos=[inimigo])
        self.assertTrue(getattr(inimigo, "armadura_reduzida", False))
        self.assertGreater(getattr(inimigo, "timer_enfraquecido", 0), 0)

    def test_gimmick_gongo_dojo_repele_e_atordoa_enemy_real(self) -> None:
        gimmick = props.GimmickGongoDojo(200, 200)
        inimigo = Enemy(240, 200, tipo="clicker")
        x_inicial = inimigo.pos_x
        vida_inicial = inimigo.vida

        gimmick.ao_atingir(dano=15, vetor=(1.0, 0.0))
        self.assertTrue(gimmick.onda_ativa)

        gimmick.atualizar(dt=0.05, inimigos=[inimigo])
        self.assertGreater(inimigo.pos_x, x_inicial)
        self.assertLess(inimigo.vida, vida_inicial)
        self.assertGreater(inimigo.stun_timer, 0)


if __name__ == "__main__":
    unittest.main()
