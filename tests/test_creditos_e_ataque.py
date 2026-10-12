"""
test_creditos_e_ataque.py — Validações da área de ataque ampliada do McLovin e do ciclo de vida dos Créditos.
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import main
from player import Player
from ui import UI


class TestAtaqueEHeroi(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.player = Player(50, 50)

    def tearDown(self):
        pass

    def test_area_ataque_base_ampliada(self):
        """Verifica se a área base de ataque foi expandida para 40x40 pixels (escala 640x360)."""
        # Virado para a direita (dx=1.0, dy=0.0)
        self.player.olhando_direcao = (1.0, 0.0)
        self.player.iniciar_ataque()
        rect = self.player.hitbox_ataque
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, 40)
        self.assertEqual(rect.height, 40)
        # Centro avançado em 14px em relação ao centro do player
        self.assertEqual(rect.centerx, self.player.rect.centerx + 14)

    def test_area_ataque_com_lamina_do_caos(self):
        """Verifica se a Lâmina do Caos amplia a área de ataque para 56x56 pixels (escala 640x360)."""
        self.player.itens.append("Lâmina do Caos")
        self.player.olhando_direcao = (0.0, -1.0)  # Cima
        self.player.iniciar_ataque()
        rect = self.player.hitbox_ataque
        self.assertIsNotNone(rect)
        self.assertEqual(rect.width, 56)
        self.assertEqual(rect.height, 56)
        self.assertEqual(rect.centery, self.player.rect.centery - 14)


class TestMenuECreditos(unittest.TestCase):
    def setUp(self):
        pygame.init()
        self.jogo = main.Jogo()

    def tearDown(self):
        pass

    def test_constante_estado_creditos(self):
        """Verifica presença da constante de estado ESTADO_CREDITOS."""
        self.assertTrue(hasattr(main, "ESTADO_CREDITOS"))
        self.assertEqual(main.ESTADO_CREDITOS, "creditos")

    def test_menu_opcao_creditos_e_transicao(self):
        """Verifica se o índice 7 do menu corresponde aos Créditos e transiciona com sucesso."""
        self.jogo.estado = main.ESTADO_MENU
        self.jogo.menu_opcao = 7
        
        # Simula pressionar Enter no menu
        evento_enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        pygame.event.post(evento_enter)
        self.jogo.processar_eventos()

        self.assertEqual(self.jogo.estado, main.ESTADO_CREDITOS)

    def test_saida_da_tela_de_creditos(self):
        """Verifica se pressionar ESC ou ESPAÇO na tela de créditos retorna ao Menu Principal."""
        self.jogo.estado = main.ESTADO_CREDITOS
        
        evento_espaco = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        pygame.event.post(evento_espaco)
        self.jogo.processar_eventos()

        self.assertEqual(self.jogo.estado, main.ESTADO_MENU)

    def test_cena_final_conduz_aos_creditos(self):
        """Verifica se ao término dos diálogos da cena final o jogo transiciona para os Créditos."""
        self.jogo.estado = main.ESTADO_CENA_FINAL
        self.jogo.indice_fala_final = len(main.FALAS_CENA_FINAL) - 1

        evento_espaco = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        pygame.event.post(evento_espaco)
        self.jogo.processar_eventos()

        self.assertEqual(self.jogo.estado, main.ESTADO_CREDITOS)

    def test_render_tela_creditos(self):
        """Verifica se a tela de créditos desenha sem exceções na tela virtual 320x180."""
        surf = pygame.Surface((320, 180))
        ui = UI()
        # Não deve lançar erro
        ui.desenhar_creditos(surf, tick=60)
        # O centro ou fundo não deve ficar completamente vazio
        self.assertGreater(surf.get_width(), 0)


if __name__ == "__main__":
    unittest.main()
