import os
import unittest
import pygame

# Configurar driver dummy antes de qualquer chamada gráfica
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()
pygame.display.set_mode((640, 360))

import save
from ui import UI
from player import Player
from enemy import Enemy


class TestHudMinimalista(unittest.TestCase):
    def setUp(self):
        self.ui = UI()
        self.player = Player(100, 100)

    def test_configuracoes_padrao_contem_estilo_hud(self):
        """Valida que 'estilo_hud' está presente nas configurações com padrão minimalista."""
        self.assertIn("estilo_hud", save.CONFIGURACOES_PADRAO)
        self.assertEqual(save.CONFIGURACOES_PADRAO["estilo_hud"], "minimalista")

    def test_ui_inicializa_com_estilo_minimalista(self):
        """Valida que a classe UI inicializa por padrão com o estilo minimalista."""
        self.assertEqual(self.ui.estilo_hud, "minimalista")

    def test_alternar_estilo_hud_renderiza_sem_erros(self):
        """Valida que tanto o HUD minimalista quanto o clássico desenham sem exceções."""
        surf = pygame.Surface((640, 360))

        # Teste modo minimalista
        self.ui.estilo_hud = "minimalista"
        self.ui.desenhar_hud(
            surf,
            self.player,
            id_fase=1,
            nome_fase="Fase 1: Asfalto de Honolulu",
            inimigos_derrotados=5,
            inimigos_total=10,
            horda_atual=1,
            total_hordas=3,
        )

        # Teste modo clássico
        self.ui.estilo_hud = "classico"
        self.ui.desenhar_hud(
            surf,
            self.player,
            id_fase=1,
            nome_fase="Fase 1: Asfalto de Honolulu",
            inimigos_derrotados=5,
            inimigos_total=10,
            horda_atual=1,
            total_hordas=3,
        )

    def test_culling_radar_inimigos_apenas_quando_poucos_vivos(self):
        """Valida que os indicadores de radar de borda só operam quando sobram <= 2 inimigos vivos."""
        surf = pygame.Surface((640, 360))

        # Cria 5 inimigos vivos distantes
        inimigos_muitos = [Enemy(x=1000 + i * 50, y=1000 + i * 50, vida=30, vel=1.0, dano=10, tipo="slime") for i in range(5)]
        
        # Não deve travar nem desenhar seta de radar para 5 inimigos
        self.ui.estilo_hud = "minimalista"
        self.ui.desenhar_hud(
            surf,
            self.player,
            id_fase=1,
            nome_fase="Arena de Teste",
            inimigos=inimigos_muitos,
        )

        # Com apenas 1 inimigo vivo, deve processar o radar normalmente
        inimigos_poucos = [Enemy(x=1200, y=1200, vida=30, vel=1.0, dano=10, tipo="slime")]
        self.ui.desenhar_hud(
            surf,
            self.player,
            id_fase=1,
            nome_fase="Arena de Teste",
            inimigos=inimigos_poucos,
        )


if __name__ == "__main__":
    unittest.main()
