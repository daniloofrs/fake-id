import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickFliperamaFNAF, GimmickMolaRetro, GimmickReatorStark, GimmickArmadilhaSlasher

class MockPlayer:
    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(round(x - 10), round(y - 10), 20, 20)
        self.vx, self.vy = 0.0, 0.0
        self.invulneravel_timer = 0

class MockEnemy:
    def __init__(self, x, y, vida=100):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(round(x - 12), round(y - 12), 24, 24)
        self.vida = vida
        self.stagger_timer = 0
        self.preso_timer = 0

    def tomar_dano(self, dano):
        self.vida -= dano
        return self.vida <= 0

class TestGimmicksLote2(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_fliperama_fnaf_atrai_e_eletrocuta(self):
        flip = GimmickFliperamaFNAF(200, 200)
        inimigo = MockEnemy(230, 200, vida=80)
        acionou = flip.ao_atingir(dano=5, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(flip.arco_ativo)
        # Atualiza e atrai o inimigo para o fliperama com choque
        flip.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertLess(inimigo.x, 230)  # Puxado em direção a 200
        self.assertLess(inimigo.vida, 80)

    def test_mola_retro_sonic_arremessa_jogador(self):
        mola = GimmickMolaRetro(100, 100, direcao=(1, 0))
        jogador = MockPlayer(100, 100)
        mola.ao_colidir_jogador(jogador, efeitos=None, audio=None)
        self.assertGreater(jogador.vx, 5.0)
        self.assertGreater(jogador.invulneravel_timer, 0)

    def test_reator_stark_pulso_repulsor(self):
        reator = GimmickReatorStark(250, 250)
        inimigo = MockEnemy(260, 250, vida=100)
        acionou = reator.ao_atingir(dano=10, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(reator.pulso_ativo)
        reator.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertGreater(inimigo.x, 260)  # Empurrado para longe
        self.assertLess(inimigo.vida, 100)

    def test_armadilha_slasher_prende_inimigo(self):
        armadilha = GimmickArmadilhaSlasher(180, 180)
        self.assertTrue(armadilha.armada)
        inimigo = MockEnemy(180, 180, vida=90)
        armadilha.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertFalse(armadilha.armada)
        self.assertLess(inimigo.vida, 90)
        self.assertGreater(inimigo.preso_timer, 0)

if __name__ == "__main__":
    unittest.main()
