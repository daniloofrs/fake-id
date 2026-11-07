import os
os.environ["SDL_VIDEODRIVER"] = "dummy"
import unittest
import pygame
from props import GimmickEsporosTLOU, GimmickRunaMidgard, GimmickBlocoTNT

class MockEnemy:
    def __init__(self, x, y, vida=100):
        self.x, self.y = float(x), float(y)
        self.rect = pygame.Rect(round(x - 12), round(y - 12), 24, 24)
        self.vida = vida
        self.stagger_timer = 0
        self.congelado = False

    def tomar_dano(self, dano):
        self.vida -= dano
        return self.vida <= 0

class TestGimmicksLote1(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_esporos_tlou_atinge_inimigos_em_area(self):
        esporo = GimmickEsporosTLOU(150, 150)
        inimigo = MockEnemy(160, 150, vida=50)
        acionou = esporo.ao_atingir(dano=10, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(esporo.nuvem_ativa)
        # Atualiza a nuvem por 0.1s e verifica dano aplicado
        esporo.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertLess(inimigo.vida, 50)
        self.assertGreater(inimigo.stagger_timer, 0)

    def test_runa_midgard_congela_em_raio_72px(self):
        runa = GimmickRunaMidgard(200, 200)
        inimigo = MockEnemy(220, 200)
        acionou = runa.ao_atingir(dano=15, vetor=(0, 1), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(runa.pulso_ativo)
        runa.atualizar(0.1, None, [inimigo], [], None, None)
        self.assertTrue(inimigo.congelado or inimigo.stagger_timer > 0)

    def test_tnt_minecraft_empurravel_e_detona(self):
        tnt = GimmickBlocoTNT(300, 300)
        tnt.empurrar(vetor=(1, 0), forca=8.0)
        self.assertGreater(tnt.vx, 0)
        acionou = tnt.ao_atingir(dano=1, vetor=(1, 0), jogador=None, efeitos=None, audio=None)
        self.assertTrue(acionou)
        self.assertTrue(tnt.pavio_aceso)
        
        # Simula contagem do pavio até a detonação
        inimigo_perto = MockEnemy(310, 300, vida=60)
        tnt.timer_pavio = 0.05
        tnt.atualizar(0.1, None, [inimigo_perto], [], None, None)
        self.assertTrue(tnt.detonado)
        self.assertLess(inimigo_perto.vida, 60)

if __name__ == "__main__":
    unittest.main()
