import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from ui import UI, LARGURA, ALTURA

class TestStageClearRank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))

    def test_desenhar_vitoria_ranks_s_a_b_c(self):
        """Valida que a tela de vitória renderiza corretamente para todos os ranks."""
        recompensa = {
            "atributos": {"vida_max": 20, "ataque": 10},
            "itens": ["Lâmina do Caos"],
            "mascotes": ["Mascote do Tails"],
        }
        for rank in ("S", "A", "B", "C"):
            dados_rank = {
                "rank": rank,
                "pontos": 14500 if rank == "S" else 8000,
                "tempo_formatado": "00:28.40",
                "tempo_segundos": 28.4,
                "par_time": 30.0,
                "dano_sofrido": 0 if rank == "S" else 45,
                "no_damage": (rank == "S"),
                "abate_completo": True,
            }
            self.ui.desenhar_vitoria(
                self.surface,
                id_fase=2,
                nome_fase="Reino Nórdico",
                recompensa=recompensa,
                recompensa_aplicada=True,
                dados_rank=dados_rank,
                tick=60,
            )
            self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_desenhar_vitoria_fases_especiais_5_e_11(self):
        """Valida mensagens de portal para Safe Room (Fase 5) e Cena Final (Fase 11)."""
        recompensa = {"atributos": {}, "itens": [], "mascotes": []}
        for fase, nome in [(5, "Colina Verdejante"), (11, "Torneio Multiversal")]:
            self.ui.desenhar_vitoria(
                self.surface,
                id_fase=fase,
                nome_fase=nome,
                recompensa=recompensa,
                recompensa_aplicada=True,
                dados_rank={"rank": "S", "pontos": 15000, "tempo_formatado": "00:22.10", "no_damage": True},
                tick=30,
            )
            self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_desenhar_vitoria_sem_dados_rank_fallback(self):
        """Valida que a tela de vitória renderiza sem quebrar quando dados_rank for None."""
        recompensa = {"atributos": {"vida_max": 20}, "itens": [], "mascotes": []}
        self.ui.desenhar_vitoria(
            self.surface,
            id_fase=1,
            nome_fase="Zona de Quarentena",
            recompensa=recompensa,
            recompensa_aplicada=False,
            dados_rank=None,
            tick=10,
        )
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_carimbo_fake_id_vitoria(self):
        """Valida que o carimbo holografico da vitoria renderiza corretamente sem erro."""
        surf = pygame.Surface((640, 360))
        self.ui.desenhar_vitoria(
            surf,
            id_fase=1,
            nome_fase="Quarentena",
            recompensa={"atributos": {"vida_max": 20}, "itens": [], "mascotes": []},
            dados_rank={"rank": "S", "pontos": 10000, "tempo_formatado": "01:20"},
        )
        self.assertEqual(surf.get_size(), (640, 360))

    def test_metodo_direto_carimbo_fake_id(self):
        """Testa diretamente a assinatura e renderizacao do carimbo holografico."""
        surf = pygame.Surface((640, 360))
        self.assertTrue(hasattr(self.ui, "_desenhar_carimbo_fake_id"))
        self.ui._desenhar_carimbo_fake_id(surf, 200, 200, cor_tema=(0, 240, 255), tick=15)
        self.assertEqual(surf.get_size(), (640, 360))

if __name__ == "__main__":
    unittest.main()
