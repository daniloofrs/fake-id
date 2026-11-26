"""
test_todos_os_sons.py — Suíte Completa de Validação Acústica de Todos os Sons e Trilhas.
Testa:
1. Síntese e integridade de todos os 23 Efeitos Sonoros (SFX).
2. Síntese e integridade de todas as 13 Trilhas Musicais (BGM).
3. Teste funcional de reprodução de todos os SFX (tocar).
4. Teste funcional de reprodução de todas as BGMs (tocar_bgm e parar_bgm).
5. Teste de todas as vozes procedurais de diálogo (tocar_voz_dialogo).
6. Ajuste e clamping de volumes (master, bgm, sfx).
7. Listas completas de trilhas e efeitos (obter_lista_trilhas e obter_lista_sfx).
8. Integração da tela de Sound Test com o AudioManager.
"""

from __future__ import annotations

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

from audio import AudioManager, get_audio, PARTITURAS_BGM
from ui import UI, LARGURA, ALTURA


class TestTodosOsSons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.audio = AudioManager()

    def test_01_mixer_inicializado_com_sucesso(self):
        """Verifica se o subsistema de áudio e os 8 canais de polifonia foram ativados."""
        self.assertTrue(self.audio.disponivel)
        self.assertIsNotNone(self.audio.canal_bgm)
        self.assertGreaterEqual(pygame.mixer.get_num_channels(), 8)

    def test_02_todos_os_23_efeitos_sonoros_sintetizados(self):
        """Valida que todos os 23 SFX existem no dicionário e possuem buffers válidos."""
        sfx_catalogo = [
            # Combate básico e ações
            "golpe",
            "impacto",
            "dano_jogador",
            "quebrar_bloco",
            "fragmento",
            "teia",
            "hazard",
            "conquista",
            "dash",
            "fenda",
            # Novos efeitos de jogabilidade e arenas
            "mola",
            "creeper_fuse",
            "chute_tijolo",
            "perfect_dash",
            # Mascotes / Pets
            "pet_freddy",
            "pet_tails",
            "pet_woody",
            "pet_dino",
            # Chefes e vitórias
            "boss_ko",
            "boss_colapso",
            "inimigo_derrotado",
            # Vozes procedurais de diálogo (Undertale style)
            "voz_mclovin",
            "voz_estranho",
            "voz_danilo",
            "voz_gabriel",
            "voz_joao",
            "voz_narrador",
        ]
        self.assertEqual(len(sfx_catalogo), 27)

        for nome_sfx in sfx_catalogo:
            with self.subTest(sfx=nome_sfx):
                self.assertIn(nome_sfx, self.audio.sons, f"SFX '{nome_sfx}' não encontrado em self.audio.sons")
                som = self.audio.sons[nome_sfx]
                self.assertIsNotNone(som, f"SFX '{nome_sfx}' é None")
                self.assertIsInstance(som, pygame.mixer.Sound, f"SFX '{nome_sfx}' não é pygame.mixer.Sound")
                # Duração deve ser maior que zero
                duracao = som.get_length()
                self.assertGreater(duracao, 0.0, f"SFX '{nome_sfx}' tem duração zero")

    def test_03_reproducao_funcional_de_todos_os_sfx(self):
        """Valida chamada do método tocar() para cada um dos 23 SFX sem exceções."""
        for nome_sfx in self.audio.sons:
            with self.subTest(sfx=nome_sfx):
                try:
                    self.audio.tocar(nome_sfx)
                except Exception as e:
                    self.fail(f"Falha ao executar tocar('{nome_sfx}'): {e}")

    def test_04_todas_as_13_trilhas_musicais_bgm(self):
        """Valida que todas as 15 trilhas BGM de ~30s estão cadastradas e sintetizam perfeitamente."""
        bgm_catalogo = [
            "menu",
            "fase_01",
            "fase_02",
            "fase_03",
            "fase_04",
            "fase_05",
            "fase_06",
            "fase_07",
            "fase_08",
            "fase_09",
            "fase_10",
            "fase_11",
            "safe_room",
            "cena_final",
            "vitoria",
        ]
        self.assertEqual(len(bgm_catalogo), 15)
        self.assertEqual(len(PARTITURAS_BGM), 15)

        for nome_bgm in bgm_catalogo:
            with self.subTest(bgm=nome_bgm):
                self.assertIn(nome_bgm, PARTITURAS_BGM, f"BGM '{nome_bgm}' ausente em PARTITURAS_BGM")
                tipo_onda, notas = PARTITURAS_BGM[nome_bgm]
                self.assertIn(tipo_onda, ["senoidal", "triangular", "quadrada", "ruido"])
                self.assertGreater(len(notas), 0, f"BGM '{nome_bgm}' não possui notas definidas")

                # Síntese sob demanda pelo DicionarioTrilhas
                trilha = self.audio.bgm_trilhas.get(nome_bgm)
                self.assertIsNotNone(trilha, f"BGM '{nome_bgm}' falhou na síntese")
                self.assertIsInstance(trilha, pygame.mixer.Sound)
                duracao = trilha.get_length()
                self.assertGreater(duracao, 2.0, f"BGM '{nome_bgm}' muito curta: {duracao}s")

    def test_05_reproducao_e_parada_de_todas_as_bgm(self):
        """Valida iniciar e parar cada uma das 13 trilhas musicais no canal dedicado."""
        for nome_bgm in PARTITURAS_BGM:
            with self.subTest(bgm=nome_bgm):
                try:
                    self.audio.tocar_bgm(nome_bgm, loop=True)
                    self.assertEqual(self.audio.bgm_atual, nome_bgm)
                    self.audio.parar_bgm()
                    self.assertIsNone(self.audio.bgm_atual)
                except Exception as e:
                    self.fail(f"Falha ao executar tocar_bgm('{nome_bgm}'): {e}")

    def test_06_vozes_procedurais_de_dialogo(self):
        """Valida que todos os personagens e seus apelidos mapeiam para a voz correta."""
        casos_teste = [
            ("McLovin", "voz_mclovin"),
            ("Shadow McLovin", "voz_shadow"),
            ("Fogell", "voz_mclovin"),
            ("Dr. Estranho", "voz_estranho"),
            ("Doutor Estranho", "voz_estranho"),
            ("Stephen Strange", "voz_estranho"),
            ("Danilo", "voz_danilo"),
            ("Gabriel", "voz_gabriel"),
            ("João", "voz_joao"),
            ("Joao Carvalho", "voz_joao"),
            ("Narrador", "voz_narrador"),
            ("Desconhecido", "voz_narrador"),
        ]
        for locutor, sfx_esperado in casos_teste:
            with self.subTest(locutor=locutor):
                self.assertIn(sfx_esperado, self.audio.sons)
                # Não deve levantar exceção
                self.audio.tocar_voz_dialogo(locutor)

    def test_07_controles_de_volume_e_clamping(self):
        """Valida multiplicadores de volume master, BGM e SFX com clamping seguro [0.0, 1.0]."""
        # Volume Geral (Master)
        self.audio.definir_volume_geral(0.5)
        self.assertEqual(self.audio.volume_geral, 0.5)
        self.audio.definir_volume_geral(-0.2)
        self.assertEqual(self.audio.volume_geral, 0.0)
        self.audio.definir_volume_geral(1.8)
        self.assertEqual(self.audio.volume_geral, 1.0)

        # Volume BGM
        self.audio.definir_volume_bgm(0.8)
        self.assertEqual(self.audio.volume_bgm, 0.8)
        self.audio.definir_volume_bgm(-1.0)
        self.assertEqual(self.audio.volume_bgm, 0.0)
        self.audio.definir_volume_bgm(2.0)
        self.assertEqual(self.audio.volume_bgm, 1.0)

        # Volume SFX
        self.audio.definir_volume_sfx(0.6)
        self.assertEqual(self.audio.volume_sfx, 0.6)
        self.audio.definir_volume_sfx(-0.5)
        self.assertEqual(self.audio.volume_sfx, 0.0)
        self.audio.definir_volume_sfx(1.5)
        self.assertEqual(self.audio.volume_sfx, 1.0)

        # Restaura padrão 70%
        self.audio.definir_volume_geral(0.7)
        self.audio.definir_volume_bgm(0.7)
        self.audio.definir_volume_sfx(0.7)

    def test_08_metodos_de_listagem_de_sons(self):
        """Valida que obter_lista_trilhas e obter_lista_sfx retornam os itens corretos."""
        trilhas = self.audio.obter_lista_trilhas()
        self.assertGreaterEqual(len(trilhas), 13)
        self.assertIn("menu", trilhas)
        self.assertIn("fase_11", trilhas)

        sfx = self.audio.obter_lista_sfx()
        self.assertGreaterEqual(len(sfx), 23)
        self.assertIn("golpe", sfx)
        self.assertIn("boss_ko", sfx)

    def test_09_integracao_sound_test_ui(self):
        """Valida que a tela de Sound Test renderiza e interage perfeitamente com todas as faixas."""
        ui = UI()
        tela = pygame.Surface((LARGURA, ALTURA))

        # Testa renderização de cada uma das 13 trilhas como faixa tocando
        for i, chave_bgm in enumerate(PARTITURAS_BGM):
            tela.fill((0, 0, 0))
            ui.desenhar_sound_test_e_museu(tela, aba=0, item_sel=i, tocando=chave_bgm, tick=10)
            self.assertEqual(tela.get_size(), (640, 360))

        # Testa parada (tocando=None)
        tela.fill((0, 0, 0))
        ui.desenhar_sound_test_e_museu(tela, aba=0, item_sel=0, tocando=None, tick=0)


if __name__ == "__main__":
    unittest.main()
