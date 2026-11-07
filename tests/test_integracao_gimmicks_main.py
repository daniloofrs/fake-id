import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from main import Jogo
from props import GimmickInterativo

class TestIntegracaoGimmicksMain(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def setUp(self):
        self.jogo = Jogo()

    def tearDown(self):
        pass

    def test_fase_instancia_gimmicks_polimorficos(self):
        self.jogo.iniciar_fase(1)
        self.assertTrue(hasattr(self.jogo, "gimmicks_arena"))
        self.assertGreater(len(self.jogo.gimmicks_arena), 0)
        for g in self.jogo.gimmicks_arena:
            self.assertIsInstance(g, GimmickInterativo)
            self.assertEqual(g.fase, 1)

    def test_tiro_jogador_aciona_gimmick(self):
        self.jogo.iniciar_fase(3)  # Minecraft TNT
        self.assertGreater(len(self.jogo.gimmicks_arena), 0)
        tnt = self.jogo.gimmicks_arena[0]
        # Simula projétil atingindo o rect do gimmick
        acionou = self.jogo.processar_impacto_projetil_gimmick(tnt.rect.centerx, tnt.rect.centery, dano=20)
        self.assertTrue(acionou)
        self.assertTrue(tnt.pavio_aceso or not tnt.pronto)

    def test_atualizar_e_desenhar_gimmicks_sem_erro(self):
        self.jogo.iniciar_fase(5)  # Sonic Mola
        self.jogo._atualizar_gimmicks(0.016)
        self.jogo._desenhar_gimmicks()
        # Garante que roda a cada tick sem exceções
        self.jogo._atualizar_gimmicks(0.016)

if __name__ == "__main__":
    unittest.main()
