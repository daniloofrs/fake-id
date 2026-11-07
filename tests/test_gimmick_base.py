import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickInterativo, criar_gimmicks_fase

class TestGimmickBase(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_gimmick_base_instancia_e_cooldown(self):
        g = GimmickInterativo(100.0, 100.0, 32, 32, fase=1, tempo_recarga=2.0)
        self.assertEqual(g.fase, 1)
        self.assertTrue(g.pronto)
        self.assertEqual(g.timer_recarga, 0.0)
        
        # Teste de acionamento
        acionou = g.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertFalse(g.pronto)
        self.assertEqual(g.timer_recarga, 2.0)

        # Atualiza com dt=1.0 -> ainda em recarga
        g.atualizar(1.0, jogador=None, inimigos=[], paredes=[], efeitos=None, audio=None)
        self.assertFalse(g.pronto)
        self.assertAlmostEqual(g.timer_recarga, 1.0)

        # Atualiza com mais dt=1.0 -> pronto novamente
        g.atualizar(1.0, jogador=None, inimigos=[], paredes=[], efeitos=None, audio=None)
        self.assertTrue(g.pronto)
        self.assertEqual(g.timer_recarga, 0.0)

    def test_fabrica_retorna_lista_para_todas_as_fases(self):
        arena = pygame.Rect(32, 32, 576, 296)
        for fase in range(1, 12):
            gimmicks = criar_gimmicks_fase(fase, arena)
            self.assertIsInstance(gimmicks, list)
            for g in gimmicks:
                self.assertIsInstance(g, GimmickInterativo)
                self.assertEqual(g.fase, fase)

if __name__ == "__main__":
    unittest.main()
