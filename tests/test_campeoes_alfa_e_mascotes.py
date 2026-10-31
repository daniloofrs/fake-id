import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from enemy import Enemy


class TestCampeoesAlfaEMascotes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_campeao_alfa_escala_e_ia_hibrida_investida_e_orbe(self) -> None:
        alvo = pygame.Rect(300, 180, 24, 32)
        comum = Enemy(180, 180, vida=40, vel=0.8, dano=12, tipo="infectado")
        self.assertAlmostEqual(comum.obter_escala_campeao(), 1.0)

        campeao = Enemy(180, 180, vida=100, vel=0.8, dano=12, tipo="infectado")
        campeao.eh_campeao_alfa = True
        self.assertAlmostEqual(campeao.obter_escala_campeao(), 1.22)

        # Com HP > 65% e cooldown zerado a média distância (120px), Campeão inicia investida telegrafada
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando")

        # Com HP <= 65% e cooldown zerado, Campeão telegrafa disparo de Orbe Alfa e cria projétil
        campeao.estado_ia = "normal"
        campeao.vida = 60
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando_tiro")
        for _ in range(15):
            campeao.atualizar(alvo, [])
        self.assertEqual(len(campeao.novos_projeteis), 1)
        self.assertEqual(campeao.novos_projeteis[0].dano, 16)

    def test_02_creeper_campeao_alfa_preserva_fusivel_explosivo(self) -> None:
        alvo = pygame.Rect(200, 180, 24, 32)
        creeper_alfa = Enemy(180, 180, vida=80, vel=0.8, dano=20, tipo="creeper")
        creeper_alfa.eh_campeao_alfa = True
        creeper_alfa.atualizar(alvo, [])
        self.assertGreater(creeper_alfa.timer_fusivel, 0, "Creeper Alfa a curta distância deve acionar o fusível")

    def test_03_mascote_tails_esfera_cinetica_e_reducao_dash_cooldown(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        p.andando = True
        p.dash_cooldown = 20
        ini = Enemy(180, 100, vida=40, vel=0.7, dano=10, tipo="infectado")
        tails = Mascote("Mascote do Tails", 100, 100)

        projeteis = []
        for _ in range(75):
            novos = tails.atualizar(p.x, p.y, 0, 1, [ini], p, [])
            projeteis.extend(novos)

        self.assertGreaterEqual(len(projeteis), 1, "Tails deve disparar esfera cinética após 75 frames")
        self.assertEqual(projeteis[0].dano, 7)
        self.assertLess(p.dash_cooldown, 20, "Tails deve acelerar a recarga do dash do jogador")

    def test_04_ataque_sincronizado_esquadrao_mascotes(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        ini = Enemy(220, 120, vida=50, vel=0.7, dano=10, tipo="infectado")
        freddy = Mascote("Mascote do Freddy", 100, 100)

        # Sem inimigos ativos -> retorna None com segurança (Review Focus #3)
        self.assertIsNone(freddy.disparar_sincronizado([], p))
        ini.ativo = False
        self.assertIsNone(freddy.disparar_sincronizado([ini], p))

        # Com inimigo ativo -> dispara projétil sincronizado fortalecido (dano 14)
        ini.ativo = True
        proj = freddy.disparar_sincronizado([ini], p)
        self.assertIsNotNone(proj)
        self.assertEqual(proj.dano, 14)


if __name__ == "__main__":
    unittest.main()
