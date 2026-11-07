import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickTamborQuimico, GimmickBlocoLego, GimmickBobinaInGen, GimmickGongoDojo

class MockEnemy:
    def __init__(self, x, y, vida=100):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(round(x - 12), round(y - 12), 24, 24)
        self.vida = vida
        self.stagger_timer = 0
        self.armadura_reduzida = False

    def tomar_dano(self, dano):
        self.vida -= dano
        return self.vida <= 0

class TestGimmicksLote3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_tambor_quimico_lixivia_espalha_poca(self):
        tambor = GimmickTamborQuimico(150, 150)
        inimigo = MockEnemy(155, 150, vida=100)
        acionou = tambor.ao_atingir(dano=20, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(tambor.poca_ativa)
        tambor.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertTrue(inimigo.armadura_reduzida)
        self.assertLess(inimigo.vida, 100)

    def test_bloco_lego_estilhaca_em_solo(self):
        lego = GimmickBlocoLego(200, 200)
        inimigo = MockEnemy(210, 200, vida=80)
        acionou = lego.ao_atingir(dano=30, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(lego.destruido)
        self.assertGreater(len(lego.estilhacos), 0)
        lego.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertLess(inimigo.vida, 80)

    def test_bobina_ingen_jurassic_alta_tensao(self):
        bobina = GimmickBobinaInGen(300, 300)
        inimigo1 = MockEnemy(315, 300, vida=120)
        inimigo2 = MockEnemy(325, 300, vida=120)
        acionou = bobina.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(bobina.eletrizada)
        bobina.atualizar(0.1, None, [inimigo1, inimigo2], [], None, None)
        self.assertLess(inimigo1.vida, 120)
        self.assertLess(inimigo2.vida, 120)

    def test_gongo_dojo_street_fighter_onda_sonica(self):
        gongo = GimmickGongoDojo(320, 180)
        inimigo = MockEnemy(340, 180, vida=150)
        acionou = gongo.ao_atingir(dano=15, vetor=(0, -1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(gongo.onda_ativa)
        gongo.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertGreater(inimigo.x, 340)  # Empurrado pela onda sonora
        self.assertLess(inimigo.vida, 150)

if __name__ == "__main__":
    unittest.main()
