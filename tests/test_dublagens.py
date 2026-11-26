"""
Testes unitários para o sistema de dublagem offline (canal_voz, cache e ducking seguro).
"""

from __future__ import annotations

import os
import pathlib
import sys
import tempfile
import unittest
import wave
from unittest.mock import MagicMock, patch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from audio import AudioManager


class TestDublagensAudio(unittest.TestCase):
    def test_01_canal_voz_reservado_e_fallback_sem_arquivo(self):
        ga = AudioManager()
        if ga.disponivel:
            self.assertIsNotNone(ga.canal_voz)
        with patch.object(ga, "tocar_voz_dialogo") as mock_bip:
            ok = ga.tocar_dublagem("chave_inexistente_999", "McLovin", cena="cena_final", idioma="pt")
        self.assertFalse(ok)
        mock_bip.assert_called_once_with("McLovin")

    def test_02_tocar_e_parar_dublagem_headless_e_ogg_corrompido(self):
        ga = AudioManager()
        with tempfile.TemporaryDirectory() as tmp:
            caminho_ruim = os.path.join(tmp, "corrompido.ogg")
            with open(caminho_ruim, "wb") as f:
                f.write(b"not-an-ogg")
            with patch.object(ga, "obter_caminho_dublagem", return_value=caminho_ruim), \
                 patch.object(ga, "tocar_voz_dialogo") as mock_bip:
                ok = ga.tocar_dublagem("fala_00", "Narrador")
            self.assertFalse(ok)
            mock_bip.assert_called_once_with("Narrador")
        ga.parar_dublagem()  # não deve levantar mesmo sem mixer init

    def test_03_ducking_preserva_slowmo_e_voz_ativa(self):
        ga = AudioManager()
        ga.disponivel = True
        ga.canal_voz = MagicMock()
        ga.canal_voz.get_busy.return_value = True
        ga._dublagem_duck_ativo = True
        ga.slowmo_duck_timer = 0.0
        ga.duck_bgm(True, 0.55)
        with patch("pygame.mixer.get_init", return_value=(44100, -16, 2)):
            ga.atualizar(0.5)
        self.assertTrue(ga.ducking_ativo)  # voz ainda tocando mantém duck

        ga.canal_voz.get_busy.return_value = False
        ga.slowmo_duck_timer = 1.0
        with patch("pygame.mixer.get_init", return_value=(44100, -16, 2)):
            ga.atualizar(0.1)
        self.assertTrue(ga.ducking_ativo)  # slowmo ainda ativo mantém duck


class TestDublagensIntegracao(unittest.TestCase):
    def test_04_cena_final_dispara_corta_e_suprime_bips_typewriter(self):
        from main import Jogo

        jogo = Jogo()
        with patch.object(jogo.audio, "tocar_dublagem", return_value=True) as mock_dub, \
             patch.object(jogo.audio, "parar_dublagem") as mock_stop, \
             patch.object(jogo.audio, "dublagem_ativa", return_value=True), \
             patch.object(jogo.audio, "tocar_voz_dialogo") as mock_bip:
            jogo._entrar_cena_final()
            mock_dub.assert_called_with("cena_final_fala_00", "Narrador", cena="cena_final", idioma=jogo.idioma)

            # Typewriter não deve disparar bip se dublagem_ativa() == True
            jogo.typewriter_chars = 0
            for _ in range(10):
                jogo.atualizar()
            mock_bip.assert_not_called()

            # Avançar para próxima fala deve cortar dublagem anterior e tocar a nova
            jogo.typewriter_chars = 9999
            jogo._avancar_fala_cena_final()
            mock_stop.assert_called()
            mock_dub.assert_called_with("cena_final_fala_01", "McLovin", cena="cena_final", idioma=jogo.idioma)

            # Pular cena final deve cortar dublagem
            jogo._pular_cena_final()
            self.assertGreaterEqual(mock_stop.call_count, 2)

    def test_05_safe_room_dispara_dublagem_estranho(self):
        from main import Jogo, ESTADO_SAFE_ROOM

        jogo = Jogo()
        jogo.estado = ESTADO_SAFE_ROOM
        jogo.safe_room_opcao = 3
        with patch.object(jogo.audio, "tocar_dublagem", return_value=False) as mock_dub:
            jogo._executar_acao_safe_room()
        mock_dub.assert_called_once_with("safe_room_fala_00", "Dr. Estranho", cena="safe_room", idioma=jogo.idioma)

    def test_06_safe_room_saida_corta_dublagem_e_codec_dispara(self):
        from main import Jogo, ESTADO_SAFE_ROOM

        jogo = Jogo()
        jogo.estado = ESTADO_SAFE_ROOM
        jogo.safe_room_opcao = 4
        with patch.object(jogo.audio, "parar_dublagem") as mock_stop, \
             patch.object(jogo, "iniciar_fase"):
            jogo._executar_acao_safe_room()
        mock_stop.assert_called_once()

        with patch.object(jogo.audio, "tocar_dublagem", return_value=False) as mock_dub:
            jogo.gerenciador_codec.iniciar_conversa_dupla(1)
        mock_dub.assert_called_once_with("codec_f01_00", "DOUTOR ESTRANHO", cena="codec", idioma=jogo.idioma)

    def test_07_happy_path_wav_cache_hit_e_ducking_em_atualizar(self):
        from main import Jogo, ESTADO_CENA_FINAL, ESTADO_SAFE_ROOM

        if pygame.mixer.get_init() is None:
            pygame.mixer.init(frequency=22050, size=-16, channels=1)

        ga = AudioManager()
        ga.disponivel = True
        ga.canal_voz = MagicMock()
        ga.canal_voz.get_busy.return_value = True

        with tempfile.TemporaryDirectory() as tmp:
            caminho_wav = os.path.join(tmp, "fala_valida.wav")
            with wave.open(caminho_wav, "wb") as wf:
                wf.setnchannels(1)
                wf.setsampwidth(2)
                wf.setframerate(22050)
                wf.writeframes(b"\x00\x00" * 2205)

            with patch.object(ga, "obter_caminho_dublagem", return_value=caminho_wav):
                ok1 = ga.tocar_dublagem("fala_valida", "McLovin", cena="cena_final", idioma="pt")
                self.assertTrue(ok1)
                self.assertLessEqual(ga.ducking_fator, 0.20)
                self.assertIn(caminho_wav, ga._cache_dublagens)
                self.assertIsNotNone(ga._cache_dublagens[caminho_wav])
                self.assertEqual(ga.canal_voz.play.call_count, 1)

                with patch("builtins.open", wraps=open) as spy_open:
                    ok2 = ga.tocar_dublagem("fala_valida", "McLovin", cena="cena_final", idioma="pt")
                self.assertTrue(ok2)
                spy_open.assert_not_called()
                self.assertEqual(ga.canal_voz.play.call_count, 2)

        jogo = Jogo()
        jogo.audio.disponivel = True
        jogo.audio.canal_voz = MagicMock()
        jogo.audio.canal_voz.get_busy.return_value = True
        jogo.audio._dublagem_duck_ativo = True
        jogo.audio.slowmo_duck_timer = 0.0
        jogo.audio.duck_bgm(True, 0.16)

        for estado_alvo in (ESTADO_CENA_FINAL, ESTADO_SAFE_ROOM):
            jogo.estado = estado_alvo
            for _ in range(5):
                jogo.atualizar()
            self.assertTrue(
                jogo.audio.ducking_ativo,
                f"ducking_ativo deveria permanecer True em {estado_alvo} enquanto dublagem_ativa() for True",
            )
            self.assertLessEqual(jogo.audio.ducking_fator, 0.20)

        # Mesmo entre uma fala e outra (canal_voz ocioso), ESTADO_CENA_FINAL mantém BGM atenuada
        jogo.audio.canal_voz.get_busy.return_value = False
        jogo.estado = ESTADO_CENA_FINAL
        for _ in range(3):
            jogo.atualizar()
        self.assertTrue(jogo.audio.ducking_ativo)
        self.assertLessEqual(jogo.audio.ducking_fator, 0.20)


if __name__ == "__main__":
    unittest.main()
