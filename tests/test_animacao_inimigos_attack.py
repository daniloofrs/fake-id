import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

from recursos import carregar_frames_attack_inimigo
from animacao import criar_animador_entidade
from enemy import Enemy

class TestAnimacaoInimigosAttack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_carregar_frames_attack_fallback_seguro_se_inexistente(self):
        """Garante que carregar_frames_attack_inimigo retorne None sem quebrar se não houver arquivos."""
        res = carregar_frames_attack_inimigo(None)
        self.assertIsNone(res)
        res_invalido = carregar_frames_attack_inimigo("assets/Personagens/Inexistente - Fase 99.png", 42)
        self.assertIsNone(res_invalido)

    def test_criar_animador_entidade_com_sprite_path_fallback_attack(self):
        """Valida que criar_animador_entidade com sprite_path use fallback procedural para attack caso não haja frames dedicados."""
        surf_base = pygame.Surface((20, 36), pygame.SRCALPHA)
        pygame.draw.rect(surf_base, (200, 50, 50), (2, 2, 16, 32))
        animador = criar_animador_entidade(surf_base, tipo="comum", sprite_path="assets/Personagens/Inexistente.png")
        self.assertIn("attack", animador.animacoes)
        self.assertGreaterEqual(len(animador.animacoes["attack"].quadros), 2)
        animador.definir_estado("attack")
        self.assertEqual(animador.estado_atual, "attack")
        quadro = animador.obter_quadro_atual()
        self.assertIsInstance(quadro, pygame.Surface)

    def test_carregamento_frames_attack_quando_presentes(self):
        """Valida que carregar_frames_attack_inimigo carregue corretamente quando os arquivos existirem."""
        dir_attack = "assets/Personagens/attack"
        os.makedirs(dir_attack, exist_ok=True)
        path_mock_0 = os.path.join(dir_attack, "mock_monstro_attack_0.png")
        path_mock_1 = os.path.join(dir_attack, "mock_monstro_attack_1.png")

        s = pygame.Surface((16, 32), pygame.SRCALPHA)
        s.fill((220, 50, 50))
        pygame.image.save(s, path_mock_0)
        pygame.image.save(s, path_mock_1)

        try:
            frames = carregar_frames_attack_inimigo("assets/Personagens/mock_monstro.png", 32)
            self.assertIsNotNone(frames)
            self.assertEqual(len(frames), 2)
            for f in frames:
                self.assertIn(f.get_height(), (32, 34))
        finally:
            if os.path.exists(path_mock_0):
                os.remove(path_mock_0)
            if os.path.exists(path_mock_1):
                os.remove(path_mock_1)

    def test_enemy_disparar_animacao_ataque(self):
        """Valida que chamar disparar_animacao_ataque no Enemy aciona o estado 'attack' no animador."""
        inimigo = Enemy(x=100, y=100, tipo="infectado", sprite_path="assets/Personagens/Infectado - Fase 1.png")
        self.assertIsNotNone(inimigo.animador)
        self.assertTrue(hasattr(inimigo, "disparar_animacao_ataque"))
        inimigo.disparar_animacao_ataque(duracao=14)
        self.assertGreaterEqual(inimigo.timer_ataque_anim, 10)
        player_mock_rect = pygame.Rect(300, 300, 24, 28)
        inimigo.atualizar(alvo_rect=player_mock_rect, paredes=[])
        self.assertEqual(inimigo.animador.estado_atual, "attack")

    def test_enemy_atualizar_reseta_para_walk_apos_ataque(self):
        """Valida que após o término do timer de ataque, o inimigo retorna suavemente para 'walk'."""
        inimigo = Enemy(x=100, y=100, tipo="infectado", sprite_path="assets/Personagens/Infectado - Fase 1.png")
        inimigo.disparar_animacao_ataque(duracao=2)
        player_mock_rect = pygame.Rect(300, 300, 24, 28)
        # Frame 1: ataque ativo
        inimigo.atualizar(alvo_rect=player_mock_rect, paredes=[])
        self.assertEqual(inimigo.animador.estado_atual, "attack")
        # Frame 2: ataque ativo terminando
        inimigo.atualizar(alvo_rect=player_mock_rect, paredes=[])
        self.assertEqual(inimigo.animador.estado_atual, "attack")
        # Frame 3: timer zerado -> volta para walk
        inimigo.atualizar(alvo_rect=player_mock_rect, paredes=[])
        self.assertEqual(inimigo.animador.estado_atual, "walk")

    def test_shooter_dispara_animacao_ataque_ao_atirar(self):
        """Valida que atiradores (como Soldadinho de Plástico) acionam a animação de ataque ao emitir o projétil."""
        shooter = Enemy(x=100, y=100, tipo="soldado_plastico", sprite_path="assets/Personagens/Soldadinho - Fase 9.png")
        shooter.estado_ia = "telegrafando_tiro"
        shooter.timer_ia = 1  # No próximo frame conclui a telegrafia e atira
        player_mock_rect = pygame.Rect(180, 100, 24, 28)
        shooter.atualizar(alvo_rect=player_mock_rect, paredes=[])
        self.assertGreater(len(shooter.novos_projeteis), 0)
        self.assertGreater(shooter.timer_ataque_anim, 0)
        self.assertEqual(shooter.animador.estado_atual, "attack")
