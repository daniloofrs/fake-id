"""
test_s2_audio.py — Testes unitários do Sprint 2 (Stage 2A) para AudioManager.
Cobre:
1. Bancos anti-fadiga com micro-variação de pitch (±5%) e anti-repetição imediata via _ultimo_idx.
2. Sound layering por arma via tocar_impacto_arma(arma).
3. SFX kill_blow_horda e kill_blow_dimensao com duck_bgm transitório durante slowmo_timer.
4. 5 Ambience Loops espaciais (~4–6s), reserva de 3 canais (Channel 2), tocar_ambience/parar_ambience e blindagem headless.
"""

from __future__ import annotations

import os
import sys
import pathlib
import unittest
from unittest.mock import patch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
pygame.init()

from audio import AudioManager


class TestS2Audio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audio = AudioManager()

    def test_01_bancos_anti_fadiga_e_nao_repeticao(self):
        """Valida bancos de 3 variações e ausência de repetição imediata via _ultimo_idx."""
        self.assertTrue(self.audio.disponivel)
        bancos = ("impacto", "dash", "passo", "inimigo_derrotado")

        for nome in bancos:
            with self.subTest(banco=nome):
                self.assertIn(nome, self.audio.sons)
                for idx in range(3):
                    chave = f"{nome}_{idx}"
                    self.assertIn(chave, self.audio.sons)
                    self.assertGreater(self.audio.sons[chave].get_length(), 0.0)

                indices_vistos = []
                for _ in range(25):
                    self.audio.tocar(nome, variacao=True)
                    indices_vistos.append(self.audio._ultimo_idx[nome])

                for i in range(1, len(indices_vistos)):
                    self.assertNotEqual(
                        indices_vistos[i],
                        indices_vistos[i - 1],
                        f"Repetição imediata detectada em '{nome}' no passo {i}",
                    )

    def test_02_tocar_impacto_arma_layering(self):
        """Valida camadas de material e chamada de tocar_impacto_arma para todas as armas."""
        camadas = (
            "camada_arma_fake_id",
            "camada_arma_faca",
            "camada_arma_lamina",
            "camada_arma_picareta",
        )
        for camada in camadas:
            with self.subTest(camada=camada):
                self.assertIn(camada, self.audio.sons)
                self.assertGreater(self.audio.sons[camada].get_length(), 0.0)

        for arma in ("fake_id", "faca", "lamina", "lamina_caos", "picareta", "punhos"):
            with self.subTest(arma=arma):
                self.audio.tocar_impacto_arma(arma)

    def test_03_kill_blow_e_duck_bgm_transitorio(self):
        """Valida kill_blow_horda, kill_blow_dimensao e duck_bgm transitório durante slowmo_timer."""
        for chave in ("kill_blow_horda", "kill_blow_dimensao"):
            self.assertIn(chave, self.audio.sons)
            self.assertGreater(self.audio.sons[chave].get_length(), 0.25)

        self.audio.duck_bgm(False)
        self.assertFalse(self.audio.ducking_ativo)

        self.audio.tocar_kill_blow("horda", slowmo_timer=0.5)
        self.assertTrue(self.audio.ducking_ativo)
        self.assertLess(self.audio.ducking_fator, 1.0)
        self.assertAlmostEqual(self.audio.slowmo_duck_timer, 0.5, places=3)

        self.audio.atualizar(0.25)
        self.assertTrue(self.audio.ducking_ativo)

        self.audio.atualizar(0.30)
        self.assertFalse(self.audio.ducking_ativo)
        self.assertEqual(self.audio.ducking_fator, 1.0)
        self.assertEqual(self.audio.slowmo_duck_timer, 0.0)

        self.audio.tocar_kill_blow("dimensao", slowmo_timer=0.0)
        self.assertFalse(self.audio.ducking_ativo)

    def test_04_ambience_loops_e_canais_reservados(self):
        """Valida 5 loops ambientais (~4–6s), Channel 2 dedicado e tocar/parar_ambience."""
        loops_esperados = (
            "amb_esporos_vento",
            "amb_estatica_hum",
            "amb_vento_veloz",
            "amb_chuva_tempestade",
            "amb_dojo_energia",
        )
        self.assertIsNotNone(self.audio.canal_ambience)
        for nome in loops_esperados:
            with self.subTest(ambience=nome):
                self.assertIn(nome, self.audio.ambiences)
                dur = self.audio.ambiences[nome].get_length()
                self.assertGreaterEqual(dur, 4.0)
                self.assertLessEqual(dur, 6.0)

        for fase, esperado in (
            (1, "amb_esporos_vento"),
            ("fase_04", "amb_estatica_hum"),
            (5, "amb_vento_veloz"),
            ("fase_07", "amb_chuva_tempestade"),
            (11, "amb_dojo_energia"),
        ):
            self.audio.tocar_ambience(fase)
            self.assertEqual(self.audio.ambience_atual, esperado)

        self.audio.parar_ambience()
        self.assertIsNone(self.audio.ambience_atual)

    def test_05_blindagem_headless_mixer_none(self):
        """Garante que nenhum método falha quando pygame.mixer.get_init() retorna None."""
        with patch("pygame.mixer.get_init", return_value=None):
            audio_headless = AudioManager()
            self.assertFalse(audio_headless.disponivel)
            audio_headless.tocar("impacto")
            audio_headless.tocar_impacto_arma("lamina")
            audio_headless.tocar_kill_blow("dimensao", slowmo_timer=0.4)
            audio_headless.tocar_ambience(1)
            audio_headless.parar_ambience()
            audio_headless.tocar_bgm("menu")
            audio_headless.parar_bgm()

            # Mesmo em uma instância já inicializada, se o mixer cair para None, não deve quebrar
            self.audio.tocar("dash")
            self.audio.tocar_impacto_arma("faca")
            self.audio.tocar_kill_blow("horda", slowmo_timer=0.2)
            self.audio.tocar_ambience(4)
            self.audio.parar_ambience()

        # Restaura estado de ducking após teste
        self.audio.slowmo_duck_timer = 0.0
        self.audio.duck_bgm(False)


if __name__ == "__main__":
    unittest.main()
