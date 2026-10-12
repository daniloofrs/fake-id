"""
Testes Unitários para Hit Flash Vermelho (Estilo Minecraft), Áudio 30s e Nome Oficial Fake ID.
"""

import os
import unittest
import pygame

# Inicialização headless para testes
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

pygame.init()
pygame.display.set_mode((320, 180))

from player import Player
from audio import AudioManager, PARTITURAS_BGM
import build


class TestHitFlashEAudio(unittest.TestCase):
    def setUp(self):
        self.player = Player(160, 90)
        self.audio = AudioManager()

    def test_hit_flash_timer_ciclo_de_vida(self):
        """Verifica se o hit flash vermelho é ativado ao sofrer dano e decrementado a cada frame."""
        self.assertEqual(self.player.hit_flash_timer, 0)

        # Ao tomar dano, hit_flash_timer deve ir para 12 frames (~0.2s a 60 FPS)
        dano = self.player.tomar_dano(15)
        self.assertGreater(dano, 0)
        self.assertEqual(self.player.hit_flash_timer, 12)

        # A cada frame de atualização, deve decrementar
        self.player.atualizar()
        self.assertEqual(self.player.hit_flash_timer, 11)

        # Atualiza pelos 11 frames restantes
        for _ in range(11):
            self.player.atualizar()
        self.assertEqual(self.player.hit_flash_timer, 0)

        # Não deve ficar negativo
        self.player.atualizar()
        self.assertEqual(self.player.hit_flash_timer, 0)

    def test_hit_flash_reset_fase(self):
        """Verifica se reset_fase limpa o hit flash timer."""
        self.player.tomar_dano(10)
        self.assertGreater(self.player.hit_flash_timer, 0)
        self.player.reset_fase((160, 90))
        self.assertEqual(self.player.hit_flash_timer, 0)

    def test_hit_flash_desenho_sem_erros(self):
        """Verifica que o desenho com hit_flash ativo renderiza normalmente na surface."""
        surf = pygame.Surface((320, 180), pygame.SRCALPHA)
        self.player.tomar_dano(10)
        self.assertGreater(self.player.hit_flash_timer, 0)
        # Deve desenhar sem levantar exceção
        self.player.desenhar(surf)

    def test_duracao_trilhas_bgm_30_segundos(self):
        """Verifica se todas as fases canônicas e o menu possuem loops expandidos de ~28 a 30 segundos."""
        chaves_fases = ["menu"] + [f"fase_{i:02d}" for i in range(1, 12)]
        for chave in chaves_fases:
            self.assertIn(chave, PARTITURAS_BGM, f"Chave {chave} ausente de PARTITURAS_BGM")
            trilha = self.audio.bgm_trilhas.get(chave)
            self.assertIsNotNone(trilha, f"Falha ao sintetizar trilha {chave}")
            duracao = trilha.get_length()
            self.assertGreaterEqual(
                duracao, 25.0,
                f"Trilha {chave} tem duração {duracao:.2f}s, esperava ao menos 25s (~30s loop)"
            )
            self.assertLessEqual(
                duracao, 35.0,
                f"Trilha {chave} tem duração {duracao:.2f}s, esperava no máximo 35s"
            )

    def test_sfx_calibrados_duracao_correta(self):
        """Verifica se os efeitos sonoros mantêm suas durações intencionais e não tocam acelerados."""
        self.assertIn("golpe", self.audio.sons)
        self.assertIn("dano_jogador", self.audio.sons)
        self.assertIn("boss_ko", self.audio.sons)

        dur_golpe = self.audio.sons["golpe"].get_length()
        dur_dano = self.audio.sons["dano_jogador"].get_length()
        dur_boss = self.audio.sons["boss_ko"].get_length()

        self.assertAlmostEqual(dur_golpe, 0.08, delta=0.02)
        self.assertAlmostEqual(dur_dano, 0.14, delta=0.03)
        self.assertAlmostEqual(dur_boss, 0.38, delta=0.05)

    def test_nome_oficial_fake_id_em_build(self):
        """Garante que o build gera o executável com o nome oficial FakeID."""
        self.assertEqual(build.NOME_EXECUTAVEL, "FakeID")


if __name__ == "__main__":
    unittest.main()
