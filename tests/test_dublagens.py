"""
Testes unitários para o sistema de dublagem offline (canal_voz, cache e ducking seguro).
"""

from __future__ import annotations

import os
import pathlib
import sys
import tempfile
import unittest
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
            caminho_ruin = os.path.join(tmp, "corrompido.ogg")
            with open(caminho_ruin, "wb") as f:
                f.write(b"not-an-ogg")
            with patch.object(ga, "obter_caminho_dublagem", return_value=caminho_ruin), \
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


if __name__ == "__main__":
    unittest.main()
