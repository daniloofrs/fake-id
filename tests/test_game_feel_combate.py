import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from efeitos import GerenciadorEfeitos, NumeroDano, Particula

class TestGameFeelCombate(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def setUp(self):
        self.efeitos = GerenciadorEfeitos()
        self.surface = pygame.Surface((640, 360))
        self.fonte = pygame.font.Font(None, 16)

    def test_hitstop_ciclo_e_consumo(self):
        """Valida que hitstop seja ativado, consumido e decrementado frame a frame."""
        self.assertFalse(self.efeitos.hitstop_ativo())
        self.efeitos.aplicar_hitstop(4)
        self.assertTrue(self.efeitos.hitstop_ativo())
        self.assertEqual(self.efeitos.hitstop_frames, 4)
        
        self.efeitos.atualizar_hitstop()
        self.assertEqual(self.efeitos.hitstop_frames, 3)
        
        self.efeitos.resetar_hitstop()
        self.assertFalse(self.efeitos.hitstop_ativo())

    def test_numero_dano_normal_e_critico(self):
        """Valida física e diferenciação de renderização entre danos normais e críticos."""
        nd_normal = NumeroDano(100, 100, valor=15, critico=False)
        nd_critico = NumeroDano(100, 100, valor=35, critico=True)
        
        self.assertFalse(nd_normal.critico)
        self.assertTrue(nd_critico.critico)
        # O crítico deve possuir impulso vertical maior que o normal
        self.assertLess(nd_critico.vy, nd_normal.vy)
        
        # Teste de renderização sem crash
        nd_normal.desenhar(self.surface, self.fonte)
        nd_critico.desenhar(self.surface, self.fonte)

    def test_particulas_dissipacao_todas_as_11_dimensoes(self):
        """Valida que todas as 11 dimensões geram partículas temáticas exclusivas sem erro."""
        tipos_inimigos = [
            "infectado",              # Fase 1
            "draugr",                 # Fase 2
            "creeper",                # Fase 3
            "freddy_animatronico",    # Fase 4
            "motobug",                # Fase 5
            "chitauri",               # Fase 6
            "psicopata_mascarado",    # Fase 7
            "lutador_clandestino",    # Fase 8
            "soldado_plastico",       # Fase 9
            "velociraptor",           # Fase 10
            "shadow_mclovin",         # Fase 11
        ]
        
        for tipo in tipos_inimigos:
            self.efeitos.particulas.clear()
            self.efeitos.criar_dissipacao_inimigo(100, 100, tipo=tipo, w=24, h=28)
            self.assertGreater(len(self.efeitos.particulas), 0, f"Falha ao gerar partículas para {tipo}")
            
            # Testa atualização e desenho
            for p in self.efeitos.particulas:
                p.atualizar()
                p.desenhar(self.surface)
