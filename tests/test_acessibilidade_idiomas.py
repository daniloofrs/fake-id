"""
tests/test_acessibilidade_idiomas.py — Testes Automatizados para a Etapa 3 (Bloco D / Fase 9):
Acessibilidade, Localização PT-BR/EN, Modos de Daltonismo, Assist Mode e Audio Mixer.
"""

import os
import sys
import unittest
import tempfile
import json
import pygame

# Força driver dummy para execução headless em CI / terminal
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import idiomas
from ui import UI, PALETAS_DALTONISMO
from audio import get_audio
import save
from main import Jogo


class TestAcessibilidadeIdiomas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        idiomas.definir_idioma("pt")

    def test_01_sistema_idiomas_traducao_e_fallback(self):
        """Valida tradução de chaves em PT e EN, interpolação e ausência de KeyError."""
        idiomas.definir_idioma("pt")
        self.assertEqual(idiomas.obter_idioma_atual(), "pt")
        self.assertEqual(idiomas.t("menu_novo_jogo"), "NOVO JOGO")
        self.assertEqual(idiomas.t("cfg_titulo"), "CONFIGURAÇÕES")

        idiomas.definir_idioma("en")
        self.assertEqual(idiomas.obter_idioma_atual(), "en")
        self.assertEqual(idiomas.t("menu_novo_jogo"), "NEW GAME")
        self.assertEqual(idiomas.t("cfg_titulo"), "SETTINGS")

        # Interpolação com formatação
        txt_formatado = idiomas.t("menu_dimensao_progresso", fase=3, frags=2)
        self.assertIn("DIMENSION 03/11", txt_formatado)
        self.assertIn("FRAGS: 2/10", txt_formatado)

        # Resiliência e Fail-safe
        txt_fallback = idiomas.t("chave_totalmente_inexistente_12345")
        self.assertEqual(txt_fallback, "chave_totalmente_inexistente_12345")

    def test_02_paletas_daltonismo_na_ui(self):
        """Valida troca e aplicação das 4 paletas de daltonismo na interface."""
        ui = UI()
        for modo in ("padrao", "protanopia", "deuteranopia", "tritanopia"):
            ui.definir_modo_daltonico(modo)
            self.assertEqual(ui.modo_daltonico, modo)
            self.assertEqual(ui.cor_verde, PALETAS_DALTONISMO[modo]["verde"])
            self.assertEqual(ui.cor_amarelo, PALETAS_DALTONISMO[modo]["amarelo"])
            self.assertEqual(ui.cor_vermelho, PALETAS_DALTONISMO[modo]["vermelho"])
            self.assertEqual(ui.cor_ciano, PALETAS_DALTONISMO[modo]["ciano"])

            # Garante que as cores são tuplas RGB válidas
            r, g, b = ui.cor_vermelho
            self.assertTrue(0 <= r <= 255 and 0 <= g <= 255 and 0 <= b <= 255)

    def test_03_assist_mode_reducao_de_dano(self):
        """Valida cálculo de mitigação de dano do Assist Mode (-25% e -50%)."""
        jogo = Jogo(escala=1)

        jogo.assist_mode = "desligado"
        self.assertEqual(jogo._calcular_dano_jogador(20), 20)
        self.assertEqual(jogo._calcular_dano_jogador(10), 10)

        jogo.assist_mode = "leve"  # -25% de dano
        self.assertEqual(jogo._calcular_dano_jogador(20), 15)
        self.assertEqual(jogo._calcular_dano_jogador(10), 8)

        jogo.assist_mode = "forte"  # -50% de dano
        self.assertEqual(jogo._calcular_dano_jogador(20), 10)
        self.assertEqual(jogo._calcular_dano_jogador(10), 5)

        # Garante dano mínimo de 1 mesmo com dano base baixo
        self.assertEqual(jogo._calcular_dano_jogador(1), 1)

    def test_04_audio_mixer_master_volume(self):
        """Valida que o mixer de áudio suporta volume master e escala BGM e SFX."""
        audio = get_audio()
        audio.definir_volume_geral(1.0)
        audio.definir_volume_bgm(0.5)
        audio.definir_volume_sfx(0.8)
        self.assertAlmostEqual(audio.volume_geral, 1.0)
        self.assertAlmostEqual(audio.volume_bgm, 0.5)
        self.assertAlmostEqual(audio.volume_sfx, 0.8)

        # Reduzindo o volume geral para 50%
        audio.definir_volume_geral(0.5)
        self.assertAlmostEqual(audio.volume_geral, 0.5)
        self.assertAlmostEqual(audio.volume_bgm, 0.5)
        self.assertAlmostEqual(audio.volume_sfx, 0.8)

    def test_05_persistencia_novas_configuracoes(self):
        """Valida que save.py persiste e recarrega os campos de acessibilidade e áudio."""
        with tempfile.TemporaryDirectory() as tmpdir:
            save_path = os.path.join(tmpdir, "test_save.json")
            os.environ["FAKEID_SAVE_PATH"] = save_path
            try:
                jogo = Jogo(escala=1)
                jogo.idioma = "en"
                jogo.modo_daltonico = "protanopia"
                jogo.assist_mode = "leve"
                jogo.volume_geral = 0.8
                jogo.volume_bgm = 0.4
                jogo.volume_sfx = 0.6
                jogo.speedrun_ativo = True

                cfg = jogo.obter_configuracoes()
                save.salvar_progresso(
                    fase_atual=5,
                    fases_concluidas={1, 2, 3, 4},
                    player=jogo.player,
                    configuracoes=cfg,
                )

                dados = save.carregar_progresso()
                self.assertIsNotNone(dados)
                cfg_carregada = dados["configuracoes"]
                self.assertEqual(cfg_carregada["idioma"], "en")
                self.assertEqual(cfg_carregada["daltonismo"], "protanopia")
                self.assertEqual(cfg_carregada["assist"], "leve")
                self.assertAlmostEqual(cfg_carregada["volume_geral"], 0.8)
                self.assertAlmostEqual(cfg_carregada["volume_bgm"], 0.4)
                self.assertAlmostEqual(cfg_carregada["volume_sfx"], 0.6)
                self.assertTrue(cfg_carregada["speedrun"])
            finally:
                os.environ.pop("FAKEID_SAVE_PATH", None)

    def test_06_renderizacao_abas_configuracoes(self):
        """Valida que a tela de configurações desenha sem erros para as 3 abas."""
        ui = UI()
        surface = pygame.Surface((320, 180))

        for aba in (0, 1, 2):
            for lang in ("pt", "en"):
                ui.desenhar_configuracoes(
                    surface=surface,
                    screenshake_ativo=True,
                    vibracao_ativa=True,
                    speedrun_ativo=True,
                    opcao_config=0,
                    aba_config=aba,
                    volume_geral=0.9,
                    volume_bgm=0.3,
                    volume_sfx=0.5,
                    idioma=lang,
                    modo_daltonico="padrao",
                    assist_mode="desligado",
                    tick=10,
                )
                self.assertIsInstance(surface, pygame.Surface)


if __name__ == "__main__":
    unittest.main()
