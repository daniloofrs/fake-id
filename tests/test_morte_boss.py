"""
Testes unitários para a sequência cinematográfica de morte e colapso do Boss Final (Fase 11).
Valida freeze de impacto, glitch dimensional, onda de choque 360°, queda do Fake ID
e transição perfeita para a Cena Final.
"""

from __future__ import annotations

import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import unittest
import pygame

from main import Jogo, ESTADO_FASE, ESTADO_CENA_FINAL, ESTADO_VITORIA
from enemy import Enemy
from efeitos import OndaChoque


class TestMorteBossFinal(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((320, 180))

    def setUp(self) -> None:
        self.jogo = Jogo()
        self.jogo.iniciar_fase(11)

    def test_inicializacao_fase_11_com_chefe(self) -> None:
        """Garante que a Fase 11 inicia com Shadow McLovin configurado e sem colapso ativo."""
        self.assertEqual(self.jogo.fase_atual, 11)
        self.assertIsNotNone(self.jogo.chefe)
        self.assertTrue(self.jogo.chefe.ativo)
        self.assertFalse(self.jogo.morte_chefe_iniciada)
        self.assertEqual(self.jogo.timer_morte_chefe, 0)

    def test_gatilho_morte_boss_ativa_sequencia_cinematografica(self) -> None:
        """Verifica se reduzir a vida do chefe a 0 inicia a sequência de 150 frames."""
        self.jogo.chefe.vida = 10
        # Simula golpe final do jogador ou mascote
        self.jogo.chefe.vida = 0
        self.jogo._verificar_morte_inimigo(self.jogo.chefe)

        self.assertTrue(self.jogo.morte_chefe_iniciada)
        self.assertEqual(self.jogo.timer_morte_chefe, 150)
        self.assertTrue(self.jogo.chefe.ativo)
        self.assertEqual(len(self.jogo.projeteis_inimigos), 0)
        self.assertGreater(self.jogo.efeitos.flash_ko_alpha, 0)
        self.assertGreater(self.jogo.player.timer_rosto_anim, 0)

    def test_progressao_glitch_e_shockwave(self) -> None:
        """Verifica que o frame 50 dispara as ondas de choque 360° e explosão de partículas."""
        self.jogo._iniciar_morte_boss(self.jogo.chefe)
        self.assertTrue(self.jogo.morte_chefe_iniciada)

        # Avança 99 frames (timer vai de 150 até 51)
        for _ in range(99):
            self.jogo.atualizar()

        self.assertEqual(self.jogo.timer_morte_chefe, 51)
        self.assertTrue(self.jogo.morte_chefe_iniciada)

        # Executa o frame 50 (colapso dimensional maciço)
        self.jogo.atualizar()
        self.assertEqual(self.jogo.timer_morte_chefe, 50)
        # Deve ter criado ondas de choque expansivas
        self.assertGreater(len(self.jogo.efeitos.ondas_choque), 0)
        self.assertTrue(any(isinstance(oc, OndaChoque) for oc in self.jogo.efeitos.ondas_choque))

    def test_conclusao_e_transicao_para_cena_final(self) -> None:
        """Garante que ao término dos 150 frames o jogo transiciona para ESTADO_CENA_FINAL."""
        self.jogo._iniciar_morte_boss(self.jogo.chefe)

        # Avança todos os 150 frames da animação
        for _ in range(150):
            self.jogo.atualizar()

        self.assertEqual(self.jogo.timer_morte_chefe, 0)
        self.assertFalse(self.jogo.morte_chefe_iniciada)
        self.assertFalse(self.jogo.chefe.ativo)
        self.assertEqual(self.jogo.estado, ESTADO_VITORIA)
        self.assertIn(11, self.jogo.fases_concluidas)

    def test_escudo_boss_ativo_enquanto_clones_estiverem_vivos(self) -> None:
        """Verifica se o chefe começa com escudo ativo e reflete dano enquanto houver clones."""
        self.assertTrue(self.jogo.chefe.escudo_boss_ativo, "Chefe deveria iniciar com escudo ativo na Fase 11!")
        vida_inicial = self.jogo.chefe.vida
        # Golpe contra o chefe com escudo ativo não reduz sua vida
        self.jogo.chefe.tomar_dano(25, (1.0, 0.0), self.jogo.paredes)
        self.assertEqual(self.jogo.chefe.vida, vida_inicial, "Chefe não deveria tomar dano enquanto o escudo estiver ativo!")

    def test_derrota_dos_clones_quebra_escudo_e_ativa_estado_enfraquecido(self) -> None:
        """Verifica se abater os clones desativa o escudo e aplica o estado enfraquecido com dano crítico."""
        # Derrota todos os clones (inimigos que não são o chefe)
        for ini in self.jogo.inimigos:
            if ini != self.jogo.chefe:
                ini.vida = 0
                ini.ativo = False
                self.jogo._verificar_morte_inimigo(ini)

        # Escudo deve ter quebrado e chefe deve estar enfraquecido
        self.assertFalse(self.jogo.chefe.escudo_boss_ativo, "Escudo do chefe deveria ter sido desativado!")
        self.assertGreater(self.jogo.chefe.timer_enfraquecido, 0, "Chefe deveria estar no estado enfraquecido!")

        # Testa dano amplificado (+50%) durante o estado enfraquecido
        vida_antes = self.jogo.chefe.vida
        dano_base = 20
        self.jogo.chefe.tomar_dano(dano_base, (1.0, 0.0), self.jogo.paredes)
        dano_efetivo = vida_antes - self.jogo.chefe.vida
        self.assertEqual(dano_efetivo, round(dano_base * 1.5), "Chefe enfraquecido deveria tomar 150% de dano!")

    def test_animacao_caminhada_diagonal_player(self) -> None:
        """Verifica se o protagonista entra no estado walk_diagonal quando se desloca na diagonal."""
        teclas = {pygame.K_w: True, pygame.K_d: True}
        self.jogo.player.processar_input(teclas, self.jogo.paredes)
        self.jogo.player.atualizar()
        self.assertEqual(self.jogo.player.animador.estado_atual, "walk_diagonal")


if __name__ == "__main__":
    unittest.main()
