"""
Testes unitários para as novas mecânicas de combate:
- Wall Splat (arremesso contra parede, dano bônus de esmagamento, recuo e atordoamento).
- Deflect / Reflect de Projéteis (rebate com melee, aumento de velocidade, dano 2.5x e cor ciano).
- Combo melee de 3 tempos com golpe pesado finalizador.
"""

import os
import unittest
import pygame

# Inicialização sem display para ambiente de testes
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()
pygame.display.set_mode((640, 360))

from player import Player
from enemy import Enemy
from efeitos import ProjetilInimigo, GerenciadorEfeitos
from audio import get_audio


class TestWallSplatEDeflect(unittest.TestCase):
    def setUp(self) -> None:
        self.player = Player(100.0, 100.0)
        self.paredes = [pygame.Rect(200, 50, 20, 200)]  # Parede vertical em x=200..220

    def test_combo_tres_golpes_e_golpe_pesado(self) -> None:
        """Verifica a progressão do combo melee: golpe 1 -> 2 -> 3 (pesado)."""
        # Golpe 1
        self.player.iniciar_ataque()
        self.assertEqual(self.player.combo_golpe_atual, 1)
        self.assertFalse(self.player.golpe_pesado)

        # Simula fim do 1º golpe e início do 2º golpe durante a janela do combo
        self.player.atacando = False
        self.player.cooldown_ataque = 0
        self.player.iniciar_ataque()
        self.assertEqual(self.player.combo_golpe_atual, 2)
        self.assertFalse(self.player.golpe_pesado)

        # Simula fim do 2º golpe e início do 3º golpe (Finalizador Pesado)
        self.player.atacando = False
        self.player.cooldown_ataque = 0
        self.player.iniciar_ataque()
        self.assertEqual(self.player.combo_golpe_atual, 3)
        self.assertTrue(self.player.golpe_pesado)

    def test_deflect_box_expansao(self) -> None:
        """Verifica se obter_deflect_box retorna área frontal 30% maior quando atacando."""
        self.player.atacando = False
        box_inativa = self.player.obter_deflect_box()
        self.assertEqual(box_inativa.width, 0)

        self.player.iniciar_ataque()
        deflect_box = self.player.obter_deflect_box()
        self.assertGreater(deflect_box.width, self.player.hitbox_ataque.width)
        self.assertGreater(deflect_box.height, self.player.hitbox_ataque.height)

    def test_projetil_refletir(self) -> None:
        """Verifica se ProjetilInimigo.refletir inverte facção, multiplica dano e ajusta cor."""
        proj = ProjetilInimigo(150.0, 100.0, -3.0, 0.0, dano=10, cor=(255, 50, 50))
        self.assertFalse(proj.refletido)

        proj.refletir(novo_vx=5.0, novo_vy=0.0, multiplicador_dano=2.5)
        self.assertTrue(proj.refletido)
        self.assertEqual(proj.dano, 25)
        self.assertAlmostEqual(proj.vx, 5.0 * 1.4)
        self.assertEqual(proj.cor, (0, 240, 255))

    def test_wall_splat_e_stun(self) -> None:
        """Verifica se inimigo arremessado contra parede sólida sofre Wall Splat e atordoamento."""
        # Inimigo colocado a curta distância da parede (x=200..220)
        ini = Enemy(184.0, 100.0, vida=50)
        ini.aplicar_knockback_pesado(8.0, 0.0)
        self.assertTrue(ini.voando_knockback)

        vida_inicial = ini.vida
        # Atualiza a física com a parede à frente
        ini.atualizar(self.player.rect, self.paredes)

        # Deve ter colidido com a parede, sofrido dano de Wall Splat (15 pts) e entrado em stun
        self.assertFalse(ini.voando_knockback)
        self.assertIsNotNone(ini.evento_wall_splat)
        self.assertEqual(ini.evento_wall_splat["dano"], 15)
        self.assertEqual(ini.vida, vida_inicial - 15)
        self.assertEqual(ini.stun_timer, 54)  # 55 frames iniciados, -1 no frame corrente

        # Durante o stun, inimigo não deve se mover em direção ao player
        pos_x_stun = ini.pos_x
        ini.atualizar(self.player.rect, self.paredes)
        self.assertEqual(ini.pos_x, pos_x_stun)
        self.assertEqual(ini.stun_timer, 53)

    def test_gerenciador_efeitos_novos_metodos(self) -> None:
        """Verifica métodos de partículas de deflect e wall splat no GerenciadorEfeitos."""
        ge = GerenciadorEfeitos()
        qtd_ini = len(ge.particulas)
        ge.criar_brilho_deflect(100.0, 100.0)
        self.assertGreater(len(ge.particulas), qtd_ini)

        qtd_meio = len(ge.particulas)
        ge.criar_poeira_wall_splat(200.0, 100.0, normal_x=-1.0, normal_y=0.0)
        self.assertGreater(len(ge.particulas), qtd_meio)

    def test_audio_deflect_e_wall_splat(self) -> None:
        """Verifica se os novos sons sintetizados 'deflect' e 'wall_splat' estão registrados."""
        audio = get_audio()
        nomes_sons = audio.obter_nomes_sons()
        self.assertIn("deflect", nomes_sons)
        self.assertIn("wall_splat", nomes_sons)


if __name__ == "__main__":
    unittest.main()
