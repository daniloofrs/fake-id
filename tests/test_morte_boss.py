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

from main import Jogo, ESTADO_FASE, ESTADO_CENA_FINAL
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
        self.assertEqual(self.jogo.estado, ESTADO_CENA_FINAL)
        self.assertIn(11, self.jogo.fases_concluidas)

    def test_desenho_sem_erros_durante_toda_sequencia(self) -> None:
        """Renderiza cada um dos frames da animação de morte para validar que não ocorrem falhas gráficas."""
        self.jogo._iniciar_morte_boss(self.jogo.chefe)
        for i in range(150):
            self.jogo.atualizar()
            # Renderiza a tela virtual em cada frame
            self.jogo.desenhar()


if __name__ == "__main__":
    unittest.main()
