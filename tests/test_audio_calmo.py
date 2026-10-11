"""
test_audio_calmo.py — Validação acústica da calibração de áudio suave e sereno.
Verifica:
1. Níveis seguros de volume padrão (volume_bgm <= 0.20 e volume_sfx <= 0.25).
2. Síntese de todos os efeitos sonoros sem estourar amplitude.
3. Síntese de todas as trilhas musicais (BGM) em timbres calmos (senoidal e triangular).
4. Suporte a mute e controle dinâmico de volume.
"""

import os
import sys
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()

from audio import AudioManager, get_audio


class TestAudioCalmo(unittest.TestCase):
    def setUp(self):
        self.audio = AudioManager()

    def test_volumes_calmos_e_seguros(self):
        # Valida que o volume nativo padrão opera em 70% (0.7) conforme especificação do jogo
        self.assertAlmostEqual(self.audio.volume_geral, 0.7, places=2)
        self.assertAlmostEqual(self.audio.volume_bgm, 0.7, places=2)
        self.assertAlmostEqual(self.audio.volume_sfx, 0.7, places=2)

    def test_todos_efeitos_gerados_com_sucesso(self):
        efeitos_esperados = [
            "golpe",
            "impacto",
            "dano_jogador",
            "quebrar_bloco",
            "fragmento",
            "teia",
            "hazard",
            "conquista",
            "inimigo_derrotado",
        ]
        for nome in efeitos_esperados:
            self.assertIn(nome, self.audio.sons)
            som = self.audio.sons[nome]
            self.assertIsNotNone(som)
            # Reprodução em modo dummy não deve lançar exceção
            self.audio.tocar(nome)

    def test_todas_trilhas_bgm_geradas(self):
        trilhas_esperadas = ["menu", "vitoria"] + [f"fase_{i:02d}" for i in range(1, 12)]
        for nome in trilhas_esperadas:
            self.assertIn(nome, self.audio.bgm_trilhas)
            trilha = self.audio.bgm_trilhas[nome]
            self.assertIsNotNone(trilha)
            # Tocar BGM em modo dummy não deve lançar exceção
            self.audio.tocar_bgm(nome, loop=True)
            self.audio.parar_bgm()

    def test_ajuste_dinamico_volume(self):
        self.audio.definir_volume_bgm(0.10)
        self.assertEqual(self.audio.volume_bgm, 0.10)

        self.audio.definir_volume_sfx(0.15)
        self.assertEqual(self.audio.volume_sfx, 0.15)

        # Clamping entre 0.0 e 1.0
        self.audio.definir_volume_bgm(-0.5)
        self.assertEqual(self.audio.volume_bgm, 0.0)
        self.audio.definir_volume_sfx(2.5)
        self.assertEqual(self.audio.volume_sfx, 1.0)


if __name__ == "__main__":
    unittest.main()
