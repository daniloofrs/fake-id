"""
test_pathfinding_inimigos.py — Testes Automatizados de Pathfinding, Desvio de Obstáculos
e Integração dos Elementos Visuais do Danilo (Criador) na UI.
"""

import os
import sys
import math
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
from enemy import Enemy
from ui import UI
from main import LARGURA_LOGICA, ALTURA_LOGICA


class TestPathfindingInimigos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.tela = pygame.display.set_mode((LARGURA_LOGICA, ALTURA_LOGICA))

    def test_desvio_obstaculo_horizontal(self):
        """
        Verifica que um inimigo bloqueado por um obstáculo horizontal largo
        não fica travado e alcança o jogador ao redor do obstáculo.
        """
        # Obstáculo horizontal no centro
        parede = pygame.Rect(120, 90, 80, 20)
        paredes = [parede]

        # Inimigo começa acima do obstáculo
        inimigo = Enemy(x=160, y=60, tipo="infectado", vida=30, vel=2.0)
        # Jogador está diretamente abaixo do obstáculo (dx inicial = 0)
        jogador_rect = pygame.Rect(154, 130, 12, 14)

        distancia_inicial = math.hypot(
            jogador_rect.centerx - inimigo.rect.centerx,
            jogador_rect.centery - inimigo.rect.centery,
        )

        # Simula 120 frames de perseguição
        alcancou = False
        posicoes = set()
        for frame in range(120):
            inimigo.atualizar(jogador_rect, paredes)
            posicoes.add((inimigo.rect.centerx, inimigo.rect.centery))
            dist_atual = math.hypot(
                jogador_rect.centerx - inimigo.rect.centerx,
                jogador_rect.centery - inimigo.rect.centery,
            )
            if dist_atual < 15 or inimigo.rect.colliderect(jogador_rect):
                alcancou = True
                break

        dist_final = math.hypot(
            jogador_rect.centerx - inimigo.rect.centerx,
            jogador_rect.centery - inimigo.rect.centery,
        )

        # O inimigo deve ter se movido substancialmente e contornado o obstáculo
        self.assertGreater(len(posicoes), 10, "Inimigo ficou completamente imóvel!")
        self.assertTrue(
            alcancou or dist_final < distancia_inicial * 0.5,
            f"Inimigo não conseguiu contornar obstáculo horizontal! Dist final: {dist_final}",
        )

    def test_desvio_obstaculo_vertical(self):
        """
        Verifica que um inimigo bloqueado por um obstáculo vertical
        não fica travado e contorna pelas extremidades superior/inferior.
        """
        parede = pygame.Rect(140, 60, 20, 80)
        paredes = [parede]

        # Inimigo à esquerda, jogador diretamente à direita (dy inicial = 0)
        inimigo = Enemy(x=100, y=100, tipo="infectado", vida=20, vel=2.5)
        jogador_rect = pygame.Rect(180, 94, 12, 14)

        alcancou = False
        for frame in range(120):
            inimigo.atualizar(jogador_rect, paredes)
            dist_atual = math.hypot(
                jogador_rect.centerx - inimigo.rect.centerx,
                jogador_rect.centery - inimigo.rect.centery,
            )
            if dist_atual < 15 or inimigo.rect.colliderect(jogador_rect):
                alcancou = True
                break

        dist_final = math.hypot(
            jogador_rect.centerx - inimigo.rect.centerx,
            jogador_rect.centery - inimigo.rect.centery,
        )
        self.assertTrue(alcancou or dist_final < 30, "Inimigo travou em obstáculo vertical!")

    def test_integracao_danilo_ui(self):
        """
        Verifica se os assets do Danilo (sprite e retrato) são devidamente
        carregados e renderizados na Cena Final e Créditos sem erros de runtime.
        """
        ui = UI()
        self.assertIsNotNone(ui.sprite_danilo, "Sprite do Danilo não foi carregado!")
        self.assertIsNotNone(ui.retrato_danilo, "Retrato do Danilo não foi carregado!")
        self.assertIn(ui.retrato_danilo.get_size(), ((30, 30), (64, 64)), "Retrato do Danilo deve ser 30x30 ou 64x64 HD!")

        # Testa renderização da cena final com locutor Danilo
        fala_teste = {
            "locutor": "Danilo",
            "texto": "Consegui compilar o código do multiverso a tempo da entrega acadêmica!",
        }
        ui.desenhar_cena_final(
            surface=self.tela,
            fala=fala_teste,
            indice=1,
            total=5,
            tick=60,
        )

        # Testa renderização de créditos com Danilo
        ui.desenhar_creditos(surface=self.tela)


if __name__ == "__main__":
    unittest.main()
