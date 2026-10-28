import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from recursos import carregar_sprite, carregar_frames_walk_inimigo
from animacao import criar_animador_entidade
from enemy import Enemy

class TestAnimacaoInimigosWalk(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_carregar_frames_walk_fallback_seguro_se_inexistente(self):
        """Garante que carregar_frames_walk_inimigo retorne None sem quebrar se não houver arquivos."""
        res = carregar_frames_walk_inimigo("assets/Personagens/Inexistente - Fase 99.png", 42)
        self.assertIsNone(res)

    def test_criar_animador_entidade_com_sprite_path_fallback(self):
        """Valida que criar_animador_entidade com sprite_path use fallback procedural caso não haja frames dedicados."""
        surf_base = pygame.Surface((20, 36), pygame.SRCALPHA)
        pygame.draw.rect(surf_base, (200, 50, 50), (2, 2, 16, 32))
        animador = criar_animador_entidade(surf_base, tipo="comum", sprite_path="assets/Personagens/Inexistente.png")
        self.assertIn("walk", animador.animacoes)
        self.assertGreaterEqual(len(animador.animacoes["walk"].quadros), 2)

    def test_enemy_inicializa_animador_com_sprite_path(self):
        """Valida que o Enemy instancia o AnimadorSprite repassando seu sprite_path."""
        inimigo = Enemy(x=100, y=100, tipo="infectado", sprite_path="assets/Personagens/Infectado - Fase 1.png")
        self.assertIsNotNone(inimigo.animador)
        self.assertIn("walk", inimigo.animador.animacoes)
        # Ao andar, o animador deve avançar quadros normalmente
        player_mock_rect = pygame.Rect(200, 100, 24, 28)
        inimigo.atualizar(alvo_rect=player_mock_rect, paredes=[])
        quadro = inimigo.animador.obter_quadro_atual()
        self.assertIsInstance(quadro, pygame.Surface)

    def test_carregamento_frames_walk_quando_presentes(self):
        """Valida que carregar_frames_walk_inimigo carregue corretamente quando os arquivos existirem."""
        # Cria diretório temporário/mock de teste
        dir_walk = "assets/Personagens/walk"
        os.makedirs(dir_walk, exist_ok=True)
        path_mock_0 = os.path.join(dir_walk, "mock_test_walk_0.png")
        path_mock_1 = os.path.join(dir_walk, "mock_test_walk_1.png")
        
        s = pygame.Surface((16, 32), pygame.SRCALPHA)
        s.fill((0, 200, 100))
        pygame.image.save(s, path_mock_0)
        pygame.image.save(s, path_mock_1)

        try:
            frames = carregar_frames_walk_inimigo("assets/Personagens/mock_test.png", 32)
            self.assertIsNotNone(frames)
            self.assertEqual(len(frames), 2)
            for f in frames:
                # Com o contorno tático de 1px ao redor, a altura fica altura + 2
                self.assertIn(f.get_height(), (32, 34))
        finally:
            if os.path.exists(path_mock_0):
                os.remove(path_mock_0)
            if os.path.exists(path_mock_1):
                os.remove(path_mock_1)
