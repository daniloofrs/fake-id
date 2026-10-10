"""
Suíte de Testes Automatizados — Edição Arcade Definitiva (5 Recursos)
Valida:
1. Mecânica de Esquiva (Dash), invulnerabilidade (i-frames), squash/stretch e cooldown.
2. Sistema de Clima Dimensional procedural (partículas de esporos, neve, poeira, chuva, cósmico).
3. Hall da Fama Arcade em save.py (Top 5 local, validação de recorde e persistência).
4. Áudio Jukebox e Sound Test (sfx de dash procedural, lista pública de faixas e efeitos).
5. Renderização completa dos 4 novos estados de UI em resolução nativa 320x180.
"""

import os
import tempfile
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()

from player import Player
from efeitos import SistemaClima, GerenciadorEfeitos
from ui import UI
import save
from audio import get_audio


class TestExpansaoArcade(unittest.TestCase):
    def setUp(self):
        self.player = Player(50, 50)
        self.ui = UI()
        self.tela = pygame.Surface((320, 180))

    def test_01_mecanica_dash_e_invulnerabilidade(self):
        """Testa impulso de dash, i-frames e cooldown do jogador."""
        # Estado inicial
        self.assertEqual(self.player.dash_timer, 0)
        self.assertEqual(self.player.dash_cooldown, 0)
        self.assertEqual(self.player.invulneravel_timer, 0)

        # Inicia dash para a direita
        sucesso = self.player.iniciar_dash(1, 0)
        self.assertTrue(sucesso)
        self.assertGreater(self.player.dash_timer, 0)
        self.assertGreater(self.player.dash_cooldown, 0)
        self.assertGreater(self.player.invulneravel_timer, 0)
        self.assertGreater(self.player.dash_vx, 0)
        self.assertTrue(len(self.player.sombras_dash) > 0)

        # Tentar novo dash em cooldown deve retornar False
        self.assertFalse(self.player.iniciar_dash(1, 0))

        # Jogador invulnerável não deve sofrer dano
        dano_sofrido = self.player.tomar_dano(20)
        self.assertEqual(dano_sofrido, 0)
        self.assertEqual(self.player.vida, self.player.vida_max)

        # Atualizar frames até esgotar dash
        for _ in range(15):
            self.player.atualizar()
        self.assertEqual(self.player.dash_timer, 0)

    def test_02_sistema_clima_por_dimensao(self):
        """Valida que o sistema climático configura partículas corretas para cada dimensão."""
        clima = SistemaClima()

        # Fase 1: Esporos
        clima.configurar_para_fase(1)
        self.assertEqual(clima.tipo_clima, "esporos")
        self.assertGreater(len(clima.particulas), 0)

        # Atualizar partículas
        clima.atualizar()

        # Fase 2: Neve
        clima.configurar_para_fase(2)
        self.assertEqual(clima.tipo_clima, "neve")

        # Fase 10: Chuva
        clima.configurar_para_fase(10)
        self.assertEqual(clima.tipo_clima, "chuva")

        # Fase 11: Cósmico
        clima.configurar_para_fase(11)
        self.assertEqual(clima.tipo_clima, "cosmico")

        # Testar renderização do clima sem quebrar
        clima.desenhar(self.tela)

    def test_03_hall_da_fama_persistente(self):
        """Valida inserção, ordenação e limites do Hall da Fama no save.py."""
        with tempfile.TemporaryDirectory() as tmp_dir:
            test_save_file = os.path.join(tmp_dir, "test_arcade_save.json")
            orig_env = os.environ.get("FAKEID_SAVE_PATH")
            os.environ["FAKEID_SAVE_PATH"] = test_save_file
            try:
                # Sem registros iniciais
                board_ini = save.obter_leaderboard_arcade(1)
                self.assertEqual(len(board_ini), 0)

                # Novo recorde deve ser verdadeiro
                self.assertTrue(save.eh_novo_recorde_arcade(1, 500))

                # Registrar 3 recordes com pontuações diferentes
                save.registrar_recorde_arcade(1, "MCL", 1200, "01:15", "S")
                save.registrar_recorde_arcade(1, "DAN", 850, "01:45", "A")
                save.registrar_recorde_arcade(1, "GAB", 1500, "00:58", "S")

                board = save.obter_leaderboard_arcade(1)
                self.assertEqual(len(board), 3)
                # O primeiro colocado deve ser a maior pontuação (GAB com 1500)
                self.assertEqual(board[0]["tag"], "GAB")
                self.assertEqual(board[0]["pontos"], 1500)
                self.assertEqual(board[1]["tag"], "MCL")
                self.assertEqual(board[2]["tag"], "DAN")

                # Inserir mais 3 registros para testar corte do Top 5
                save.registrar_recorde_arcade(1, "JOA", 950, "01:30", "A")
                save.registrar_recorde_arcade(1, "FOG", 600, "02:10", "B")
                save.registrar_recorde_arcade(1, "LOW", 300, "03:00", "C")

                board_5 = save.obter_leaderboard_arcade(1)
                self.assertEqual(len(board_5), 5)
                # Pontuação de 300 não deve entrar no top 5 (o 5º é FOG com 600)
                tags = [r["tag"] for r in board_5]
                self.assertNotIn("LOW", tags)
                self.assertFalse(save.eh_novo_recorde_arcade(1, 200))
                self.assertTrue(save.eh_novo_recorde_arcade(1, 700))

            finally:
                if orig_env is not None:
                    os.environ["FAKEID_SAVE_PATH"] = orig_env
                else:
                    os.environ.pop("FAKEID_SAVE_PATH", None)

    def test_04_audio_sfx_dash_e_metodos_jukebox(self):
        """Valida disponibilidade do som de dash e listas do Sound Test."""
        audio = get_audio()
        trilhas = audio.obter_lista_trilhas()
        sfx_lista = audio.obter_lista_sfx()

        self.assertIn("fase_01", trilhas)
        self.assertIn("vitoria", trilhas)
        self.assertIn("dash", sfx_lista)

        # Reproduzir dash não deve disparar exceção
        audio.tocar("dash")

    def test_05_renderizacao_interfaces_arcade(self):
        """Valida que todos os 4 novos estados visuais renderizam sem crash na resolução 320x180."""
        # 1. Cutscene de abertura retrô estilo NES (quadros 0 a 3)
        for q in range(4):
            self.ui.desenhar_intro_cinematica(self.tela, quadro=q, tick=120)

        # 2. Hall da Fama Arcade
        registros_mock = [
            {"tag": "AAA", "pontos": 1000, "tempo": "01:00", "rank": "S"},
            {"tag": "BBB", "pontos": 800, "tempo": "01:30", "rank": "A"},
        ]
        self.ui.desenhar_hall_da_fama(self.tela, registros_mock, fase_sel=1, tick=60)
        self.ui.desenhar_hall_da_fama(self.tela, [], fase_sel=5, tick=60)

        # 3. Entrada de Iniciais Arcade
        self.ui.desenhar_entrada_iniciais(
            self.tela,
            iniciais=["M", "C", "L"],
            cursor_pos=1,
            pontos=1250,
            rank="S",
            tick=30,
        )

        # 4. Sound Test / Jukebox e Museu do Multiverso
        self.ui.desenhar_sound_test_e_museu(self.tela, aba=0, item_sel=2, tocando="fase_01", tick=45)
        self.ui.desenhar_sound_test_e_museu(self.tela, aba=1, item_sel=0, tocando=None, tick=45)


if __name__ == "__main__":
    unittest.main()
