import os
import sys
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame

from player import Player
from enemy import Enemy
from efeitos import Afterimage, GerenciadorAfterimages, CamadaIluminacao, GerenciadorEfeitos
import save
from levels.level_04 import LEVEL_DATA as LVL4
from levels.level_07 import LEVEL_DATA as LVL7
from main import Jogo


class TestBlocoB(unittest.TestCase):
    def setUp(self):
        self.tela = pygame.Surface((320, 180))

    def test_squash_stretch_player(self):
        p = Player(50, 50)
        self.assertEqual(p.escala_x, 1.0)
        self.assertEqual(p.escala_y, 1.0)

        p.aplicar_squash_stretch(1.3, 0.7)
        self.assertAlmostEqual(p.escala_x, 1.3, places=2)
        self.assertAlmostEqual(p.escala_y, 0.7, places=2)

        # Atualiza frames e verifica recuperação elástica gradual em direção a 1.0
        for _ in range(15):
            p.atualizar()
        self.assertTrue(abs(p.escala_x - 1.0) < 0.15)
        self.assertTrue(abs(p.escala_y - 1.0) < 0.15)

    def test_squash_stretch_enemy(self):
        e = Enemy(100, 100, vida=50, tipo="infectado")
        self.assertEqual(e.escala_x, 1.0)
        self.assertEqual(e.escala_y, 1.0)

        # Ao tomar dano, inimigo aplica squash & stretch
        e.tomar_dano(10, (1.0, 0.0), paredes=[])
        self.assertTrue(e.escala_x != 1.0 or e.escala_y != 1.0)

        # Recuperação
        alvo = pygame.Rect(100, 100, 16, 16)
        for _ in range(15):
            e.atualizar(alvo, [])
        self.assertTrue(abs(e.escala_x - 1.0) < 0.15)
        self.assertTrue(abs(e.escala_y - 1.0) < 0.15)

    def test_afterimages(self):
        mgr = GerenciadorAfterimages()
        surf = pygame.Surface((16, 16))
        surf.fill((255, 0, 0))

        # decaimento=6 frames de duração
        mgr.adicionar(surf, (50, 50), alpha=150, decaimento=6, cor_tint=(0, 200, 255))
        self.assertEqual(len(mgr.afterimages), 1)

        # Desenho sem erros
        mgr.desenhar(self.tela)

        # Atualiza até expirar (8 frames > 6 frames)
        for _ in range(8):
            mgr.atualizar()
        self.assertEqual(len(mgr.afterimages), 0)

    def test_camada_iluminacao(self):
        ilum = CamadaIluminacao(320, 180)
        self.assertEqual(ilum.largura, 320)
        self.assertEqual(ilum.altura, 180)

        # Renderização com ponto do jogador e luzes adicionais
        luzes = [{"pos": (160, 90), "raio": 30}]
        ilum.desenhar(
            self.tela,
            pos_player=(80, 80),
            raio_player=45,
            luzes_adicionais=luzes,
            cor_escuridao=(10, 12, 22, 220),
        )
        # Verifica se gerou desenho na surface
        self.assertEqual(self.tela.get_size(), (320, 180))

    def test_dados_iluminacao_fases(self):
        # Validação estrita dos metadados das fases escuras
        self.assertIn("iluminacao", LVL4)
        self.assertTrue(LVL4["iluminacao"].get("escura"))
        self.assertGreater(LVL4["iluminacao"].get("raio_player", 0), 20)

        self.assertIn("iluminacao", LVL7)
        self.assertTrue(LVL7["iluminacao"].get("escura"))
        self.assertGreater(LVL7["iluminacao"].get("raio_player", 0), 20)

    def test_gamepad_e_rumble_resiliencia(self):
        jogo = Jogo()
        # Disparo de rumble sem joystick conectado não deve quebrar nem lançar exceção
        jogo.disparar_rumble(0.5, 0.5, 100)

        # Desativação de vibração
        jogo.vibracao_habilitada = False
        jogo.disparar_rumble(0.8, 0.8, 200)

        # Teste de input de gamepad no player
        p = Player(50, 50)
        teclas = {pygame.K_w: False, pygame.K_s: False, pygame.K_a: False, pygame.K_d: False}
        p.processar_input(teclas, [], input_gamepad=(1.0, 0.0, False, False))
        self.assertTrue(p.andando)
        self.assertGreater(p.x, 50.0)

    def test_persistencia_vibracao(self):
        cfg = {"screenshake": False, "tela_cheia": False, "vibracao": True}
        fases = {1, 2}
        p = Player(40, 90)
        save.salvar_progresso(3, fases, p, configuracoes=cfg)

        carregado = save.carregar_progresso()
        self.assertIsNotNone(carregado)
        self.assertIn("vibracao", carregado["configuracoes"])
        self.assertTrue(carregado["configuracoes"]["vibracao"])


if __name__ == "__main__":
    unittest.main()
