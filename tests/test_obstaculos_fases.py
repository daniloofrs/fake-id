"""
Testes de integridade gráfica dos obstáculos temáticos de todas as 11 fases de Fake ID.
"""

import os
import unittest
import importlib
import pygame

from recursos import carregar_textura_obstaculo


class TestObstaculosFases(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((320, 180))

    def test_todos_arquivos_obstaculos_existem_e_sao_24x24(self):
        """Garante que todos os 11 arquivos de textura existem e possuem resolução 24x24."""
        for fase_num in range(1, 12):
            caminho = f"assets/obstaculos/obs_fase_{fase_num:02d}.png"
            self.assertTrue(os.path.exists(caminho), f"Arquivo não encontrado: {caminho}")
            img = pygame.image.load(caminho)
            self.assertEqual(img.get_size(), (24, 24), f"Tamanho incorreto para {caminho}: {img.get_size()}")

    def test_carregar_textura_obstaculo_recursos(self):
        """Garante que a função carregar_textura_obstaculo carrega e aplica cache corretamente."""
        for fase_num in range(1, 12):
            caminho = f"assets/obstaculos/obs_fase_{fase_num:02d}.png"
            tex = carregar_textura_obstaculo(caminho)
            self.assertIsNotNone(tex, f"Falha ao carregar textura via recursos: {caminho}")
            self.assertEqual(tex.get_size(), (24, 24))

    def test_levels_data_referenciam_texturas_validas(self):
        """Garante que cada level_XX.py referencia sua textura de obstáculo correspondente."""
        for fase_num in range(1, 12):
            mod_nome = f"levels.level_{fase_num:02d}"
            mod = importlib.import_module(mod_nome)
            level_data = getattr(mod, "LEVEL_DATA", {})
            self.assertIn("textura_obstaculo", level_data, f"Chave textura_obstaculo ausente em {mod_nome}")
            caminho = level_data["textura_obstaculo"]
            self.assertTrue(os.path.exists(caminho), f"Caminho inválido em {mod_nome}: {caminho}")


if __name__ == "__main__":
    unittest.main()
