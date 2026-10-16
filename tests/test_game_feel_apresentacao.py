"""
Testes automatizados para o pacote Game Feel & Apresentação:
1. Slow-Motion Cinemático no Último Golpe da Horda (Finisher Impact).
2. Attract Mode (Demonstração Automática de Fliperama no Menu).
3. Classificação de Combo Acadêmica UNIESP (incluindo marco 15x 'NOTA 10 DO RAVEL!').
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from main import Jogo, ESTADO_MENU, ESTADO_FASE


class TesteGameFeelApresentacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def setUp(self):
        self.jogo = Jogo(escala=1)

    def test_slowmo_finisher_no_ultimo_inimigo_da_horda(self):
        """Valida que abater o último inimigo vivo da horda aciona o Slow-Motion Finisher e efeitos."""
        self.jogo.iniciar_fase(1)
        self.jogo.dialogo_fase_ativo = False
        self.assertEqual(self.jogo.slowmo_timer, 0)
        self.assertEqual(len(self.jogo.inimigos), 3)

        # Abate os 2 primeiros inimigos: ainda resta 1 vivo, não deve ativar slow-mo
        for ini in self.jogo.inimigos[:2]:
            ini.vida = 0
            ini.ativo = False
            self.jogo._verificar_morte_inimigo(ini)
        self.assertEqual(self.jogo.slowmo_timer, 0)

        # Abate o último inimigo da Horda 1: deve acionar o Slow-Motion Finisher!
        ultimo = self.jogo.inimigos[2]
        ultimo.vida = 0
        ultimo.ativo = False
        self.jogo._verificar_morte_inimigo(ultimo)

        self.assertEqual(self.jogo.slowmo_timer, self.jogo.slowmo_max_timer)
        self.assertIn("HORDA 1 FINALIZADA", self.jogo.slowmo_texto)

        # Renderiza e atualiza durante o slow-motion sem erros
        self.jogo.desenhar()
        self.jogo.atualizar()
        self.assertEqual(self.jogo.slowmo_timer, self.jogo.slowmo_max_timer - 1)
        self.assertEqual(self.jogo.horda_atual, 2)

    def test_slowmo_finisher_na_ultima_horda_da_fase(self):
        """Valida que o último inimigo da 3ª horda exibe 'DIMENSAO LIMPA!' em ciano."""
        self.jogo.iniciar_fase(2)
        self.jogo.dialogo_fase_ativo = False
        self.jogo.horda_atual = 3
        self.jogo.inimigos_derrotados_fase = 14

        for ini in self.jogo.inimigos[:-1]:
            ini.vida = 0
            ini.ativo = False
            ini.dissipado = True

        ultimo = self.jogo.inimigos[-1]
        ultimo.vida = 0
        ultimo.ativo = False
        self.jogo._verificar_morte_inimigo(ultimo)

        self.assertEqual(self.jogo.slowmo_timer, self.jogo.slowmo_max_timer)
        self.assertEqual(self.jogo.slowmo_texto, "DIMENSAO LIMPA!")
        self.assertEqual(self.jogo.slowmo_cor, (0, 240, 255))

    def test_attract_mode_entrada_por_ociosidade_e_saida_por_tecla(self):
        """Valida que o menu entra em Attract Mode após 20s ocioso e sai imediatamente ao pressionar tecla."""
        self.assertEqual(self.jogo.estado, ESTADO_MENU)
        self.assertFalse(self.jogo.attract_mode_ativo)

        # Preserva estado customizado antes do Attract Mode para checar restauração do snapshot
        self.jogo.maior_fase_desbloqueada = 7
        self.jogo.menu_opcao = 3
        self.jogo.player.vida_max = 135
        self.jogo.player.vida = 135

        # Simula ociosidade no menu até atingir o limite
        self.jogo.menu_idle_timer = self.jogo.menu_idle_limite - 1
        self.jogo.atualizar()

        self.assertTrue(self.jogo.attract_mode_ativo)
        self.assertEqual(self.jogo.estado, ESTADO_FASE)

        # Simula 15 frames de IA jogando e renderizando o overlay arcade
        for _ in range(15):
            self.jogo.atualizar()
            self.jogo.desenhar()
        self.assertTrue(self.jogo.attract_mode_ativo)

        # Envia uma tecla qualquer: deve encerrar o Attract Mode na hora e restaurar o snapshot!
        ev = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0, unicode=" ")
        pygame.event.post(ev)
        self.jogo.processar_eventos()

        self.assertFalse(self.jogo.attract_mode_ativo)
        self.assertEqual(self.jogo.estado, ESTADO_MENU)
        self.assertEqual(self.jogo.menu_opcao, 3)
        self.assertEqual(self.jogo.player.vida_max, 135)

    def test_combo_academico_nota_10_do_ravel(self):
        """Valida os ranks de combo e a celebração especial ao atingir 15x ('NOTA 10 DO RAVEL!')."""
        self.jogo.iniciar_fase(1)
        self.assertEqual(self.jogo.obter_rank_combo(2), "NICE!")
        self.assertEqual(self.jogo.obter_rank_combo(5), "RADICAL!")
        self.assertEqual(self.jogo.obter_rank_combo(8), "SUPERBAD!")
        self.assertEqual(self.jogo.obter_rank_combo(12), "McLOVIN!")
        self.assertEqual(self.jogo.obter_rank_combo(15), "NOTA 10 DO RAVEL!")

        # Incrementa até 15x via _incrementar_combo()
        for _ in range(15):
            self.jogo._incrementar_combo()

        self.assertEqual(self.jogo.combo_atual, 15)
        self.assertEqual(self.jogo.combo_rank, "NOTA 10 DO RAVEL!")

        # Renderiza o HUD com combo 15x sem erros
        self.jogo.desenhar()


if __name__ == "__main__":
    unittest.main()
