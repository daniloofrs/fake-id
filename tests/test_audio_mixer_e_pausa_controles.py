import os
import unittest
from unittest.mock import MagicMock

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from audio import AudioManager
from ui import UI, LARGURA, ALTURA


class TestAudioMixerEPausaControles(unittest.TestCase):
    def test_curva_perceptual_nao_linear_e_preservacao_de_ducking(self) -> None:
        am = AudioManager()
        am.disponivel = True
        mock_canal = MagicMock()
        am.canal_bgm = mock_canal

        # Slider em 0.5 deve produzir ganho perceptual ~0.25 (e não 0.5 linear)
        self.assertAlmostEqual(am._ganho_perceptual(0.5), 0.25, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(1.0), 1.0, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(0.0), 0.0, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(-0.5), 0.0, places=4)
        self.assertAlmostEqual(am._ganho_perceptual(1.5), 1.0, places=4)

        # Preservação do ducking ao mexer nos sliders durante fala do Codec
        am.definir_volume_geral(1.0)
        am.definir_volume_bgm(1.0)
        am.duck_bgm(True, fator=0.50)
        mock_canal.set_volume.reset_mock()

        am.definir_volume_geral(0.5)  # ganho perceptual = 0.25; com ducking 0.50 -> 0.125
        self.assertEqual(am.volume_geral, 0.5)
        chamado_vol = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol, 0.125, places=3)

        # Mexer no slider de BGM também preserva ducking
        mock_canal.set_volume.reset_mock()
        am.definir_volume_bgm(0.5)  # ganho_bgm = 0.25, ganho_geral = 0.25, duck = 0.50 -> 0.03125
        self.assertEqual(am.volume_bgm, 0.5)
        chamado_vol = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol, 0.03125, places=4)

        # Desativar ducking restaura volume perceptual pleno dos sliders
        mock_canal.set_volume.reset_mock()
        am.duck_bgm(False)
        chamado_vol = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol, 0.0625, places=4)

    def test_tocar_bgm_escala_unica_e_ajuste_posterior(self) -> None:
        """Garante escala única (Sound em 1.0, Channel controla volume) sem dupla atenuação e sem congelamento."""
        am = AudioManager()
        am.disponivel = True
        mock_canal = MagicMock()
        mock_canal.get_busy.return_value = False
        am.canal_bgm = mock_canal

        # Inicia com volume baixo: 0.5 (ganho perceptual = 0.25)
        am.definir_volume_geral(0.5)
        am.definir_volume_bgm(0.5)
        mock_trilha = MagicMock()
        am.bgm_trilhas = {"menu": mock_trilha}

        am.tocar_bgm("menu")
        # trilha.set_volume deve ser 1.0 (não atenua previamente o objeto Sound)
        mock_trilha.set_volume.assert_called_with(1.0)
        # O canal recebe a atenuação perceptual única (0.25 * 0.25 = 0.0625)
        chamado_vol = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol, 0.0625, places=4)

        # Posteriormente o usuário aumenta os sliders para 100% (1.0)
        mock_canal.set_volume.reset_mock()
        am.definir_volume_geral(1.0)
        am.definir_volume_bgm(1.0)
        # O canal alcança 1.0 perfeitamente sem ficar congelado pela escala do Sound
        chamado_vol_max = mock_canal.set_volume.call_args[0][0]
        self.assertAlmostEqual(chamado_vol_max, 1.0, places=4)

    def test_pausa_renderiza_com_lembrete_de_controles_sem_erro(self) -> None:
        ui = UI()
        surf = pygame.Surface((LARGURA, ALTURA))
        ui.desenhar_pausa(surf, opcao_sel=0, fase_id=2, fase_nome="God of War", tick=10)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_pausa_exibe_texto_atalhos_combate(self) -> None:
        ui = UI()
        surf = pygame.Surface((LARGURA, ALTURA))
        textos_renderizados: list[str] = []
        original_texto = ui._texto

        def mock_texto(surface, texto, *args, **kwargs):
            textos_renderizados.append(texto)
            return original_texto(surface, texto, *args, **kwargs)

        ui._texto = mock_texto  # type: ignore[assignment]
        ui.desenhar_pausa(surf, opcao_sel=0, fase_id=1, tick=0)

        linha_1 = "[ESPAÇO/J] Golpe • [SHIFT/K] Dash • [TAB] Arma"
        linha_2 = "[E/F] Teia / Fake ID • [Q] Supremo"

        self.assertIn(linha_1, textos_renderizados)
        self.assertIn(linha_2, textos_renderizados)

        # Valida rigorosamente limite de largura <= 268px para caber no modal w=280
        w1 = ui.fonte_pequena.size(linha_1)[0]
        w2 = ui.fonte_pequena.size(linha_2)[0]
        self.assertLessEqual(w1, 268, f"Linha 1 excede limite: {w1}px > 268px")
        self.assertLessEqual(w2, 268, f"Linha 2 excede limite: {w2}px > 268px")


if __name__ == "__main__":
    unittest.main()
