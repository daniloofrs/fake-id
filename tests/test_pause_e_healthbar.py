"""
Testes unitários para o Menu de Pausa Interativo e Mini-Barra de Vida dos Inimigos.
"""

from __future__ import annotations
import os
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

pygame.init()
pygame.font.init()

from main import Jogo, ESTADO_FASE, ESTADO_PAUSA, ESTADO_MENU
from enemy import Enemy
from ui import UI


class TestPauseEHealthBar(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo = Jogo()
        self.jogo.iniciar_fase(1)
        self.surface = pygame.Surface((320, 180), pygame.SRCALPHA)
        self.ui = UI()

    def test_transicao_para_pausa_via_teclado(self) -> None:
        """Pressionar ESC ou P deve transitar para ESTADO_PAUSA e zerar opção selecionada."""
        self.assertEqual(self.jogo.estado, ESTADO_FASE)

        # Simula pressionar ESC
        evento_esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        pygame.event.post(evento_esc)
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, ESTADO_PAUSA)
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 0)

        # Volta para fase
        self.jogo.estado = ESTADO_FASE

        # Simula pressionar P
        evento_p = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p)
        pygame.event.post(evento_p)
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, ESTADO_PAUSA)
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 0)

    def test_navegacao_menu_pausa(self) -> None:
        """Navegação W/S ou Cima/Baixo deve alternar ciclicamente entre as 3 opções."""
        self.jogo.estado = ESTADO_PAUSA
        self.jogo.pausa_opcao_selecionada = 0

        # Para baixo (S) -> Opção 1
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 1)

        # Para baixo (S) -> Opção 2
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 2)

        # Para baixo (S) -> Volta para 0
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_s))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 0)

        # Para cima (W) -> Vai para 2
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_w))
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.pausa_opcao_selecionada, 2)

    def test_acao_continuar(self) -> None:
        """Opção 0 (Continuar) deve retornar o jogo para ESTADO_FASE."""
        self.jogo.estado = ESTADO_PAUSA
        self.jogo.pausa_opcao_selecionada = 0
        self.jogo._executar_acao_pausa()
        self.assertEqual(self.jogo.estado, ESTADO_FASE)

    def test_acao_reiniciar_fase(self) -> None:
        """Opção 1 (Reiniciar Fase) deve recarregar a fase atual e restabelecer HP."""
        self.jogo.player.vida = 10  # Quase morto
        self.jogo.estado = ESTADO_PAUSA
        self.jogo.pausa_opcao_selecionada = 1
        self.jogo._executar_acao_pausa()
        self.assertEqual(self.jogo.estado, ESTADO_FASE)
        self.assertEqual(self.jogo.player.vida, self.jogo.player.vida_max)

    def test_acao_sair_para_menu(self) -> None:
        """Opção 2 (Menu Principal) deve salvar o jogo e ir para ESTADO_MENU."""
        self.jogo.estado = ESTADO_PAUSA
        self.jogo.pausa_opcao_selecionada = 2
        self.jogo._executar_acao_pausa()
        self.assertEqual(self.jogo.estado, ESTADO_MENU)

    def test_desenho_pausa_renderizacao_completa(self) -> None:
        """desenhar_pausa deve renderizar todas as opções e status sem exceção."""
        for opc in range(3):
            for bloqueado in (True, False):
                self.ui.desenhar_pausa(
                    self.surface,
                    opcao_sel=opc,
                    fase_id=1,
                    fase_nome="The Last of Us",
                    inimigos_derrotados=7,
                    total_inimigos=15,
                    fragmento_bloqueado=bloqueado,
                    tick=30,
                )

    def test_mini_barra_vida_inimigo(self) -> None:
        """Mini-barra só deve ser desenhada quando o inimigo estiver ferido."""
        ini = Enemy(100, 100, vida=40, tipo="infectado")
        surf = pygame.Surface((320, 180), pygame.SRCALPHA)

        # Com vida cheia: desenha sem erro
        ini.desenhar(surf)

        # Ferido > 50% HP (verde)
        ini.vida = 30
        ini.desenhar(surf)

        # Ferido entre 25% e 50% HP (amarelo)
        ini.vida = 15
        ini.desenhar(surf)

        # Ferido crítico <= 25% HP (vermelho)
        ini.vida = 5
        ini.desenhar(surf)

        # Chefe Shadow McLovin
        chefe = Enemy(160, 90, vida=150, tipo="shadow_mclovin")
        chefe.vida = 80
        chefe.desenhar(surf)


if __name__ == "__main__":
    unittest.main()
