"""
tests/test_rankings.py — Bateria de Testes para o Bloco D / Fase 8:
1. Avaliação determinística de Ranks S, A, B, C em rankings.py.
2. Bônus No-Damage, par times e formatação milimétrica de tempo.
3. Consolidação do Rank Geral da Campanha.
4. Persistência de Ranks e opção Speedrun em save.py.
5. Renderização de UI (selo de rank na vitória, cronômetro na HUD e tela de scorecard).
6. Integração do ciclo de jogo com métricas ativas em main.py.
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

import rankings
import save
from ui import UI, LARGURA, ALTURA
from main import Jogo, ESTADO_FASE, ESTADO_VITORIA, ESTADO_CONFIGURACOES


class TestRankings(unittest.TestCase):
    def setUp(self):
        self.temp_save = ROOT_DIR / "tests" / "temp_save_rankings.json"
        os.environ["FAKEID_SAVE_PATH"] = str(self.temp_save)
        if self.temp_save.exists():
            self.temp_save.unlink()

    def tearDown(self):
        if self.temp_save.exists():
            self.temp_save.unlink()
        os.environ.pop("FAKEID_SAVE_PATH", None)

    def test_formatacao_tempo(self):
        self.assertEqual(rankings.formatar_tempo(0.0), "00:00.00")
        self.assertEqual(rankings.formatar_tempo(42.5), "00:42.50")
        self.assertEqual(rankings.formatar_tempo(125.75), "02:05.75")
        self.assertEqual(rankings.formatar_tempo(-5.0), "00:00.00")

    def test_calculo_rank_s_no_damage(self):
        # Fase 1: par time 30s. Tempo 22s sem dano sofrido -> Rank S
        resultado = rankings.calcular_rank(
            id_fase=1,
            tempo_segundos=22.0,
            dano_sofrido=0,
            inimigos_derrotados=3,
            inimigos_total=3,
        )
        self.assertEqual(resultado["rank"], "S")
        self.assertTrue(resultado["no_damage"])
        self.assertTrue(resultado["abate_completo"])
        self.assertGreaterEqual(resultado["pontos"], 13000)

    def test_calculo_rank_b_ou_c_com_muito_dano_e_demora(self):
        # Fase 1: par time 30s. Demora 90s e sofre 80 de dano -> Rank C
        resultado = rankings.calcular_rank(
            id_fase=1,
            tempo_segundos=90.0,
            dano_sofrido=80,
            inimigos_derrotados=1,
            inimigos_total=3,
        )
        self.assertIn(resultado["rank"], ("B", "C"))
        self.assertFalse(resultado["no_damage"])

    def test_calculo_rank_geral_campanha(self):
        historico = {
            1: {"rank": "S", "tempo_segundos": 20.0, "pontos": 14000, "no_damage": True, "dano_sofrido": 0},
            2: {"rank": "S", "tempo_segundos": 25.0, "pontos": 14000, "no_damage": True, "dano_sofrido": 0},
            3: {"rank": "S", "tempo_segundos": 25.0, "pontos": 14000, "no_damage": True, "dano_sofrido": 0},
            4: {"rank": "S", "tempo_segundos": 30.0, "pontos": 13500, "no_damage": True, "dano_sofrido": 0},
            5: {"rank": "A", "tempo_segundos": 24.0, "pontos": 11000, "no_damage": False, "dano_sofrido": 15},
        }
        res_geral = rankings.calcular_rank_geral(historico)
        self.assertEqual(res_geral["rank_final"], "S")
        self.assertEqual(res_geral["total_no_damage"], 4)
        self.assertGreater(res_geral["tempo_total_segundos"], 100)

    def test_persistencia_save_speedrun_e_ranks(self):
        # Salva dados com ranks e speedrun ativo
        cfg = {"screenshake": True, "tela_cheia": False, "vibracao": True, "speedrun": True}
        rank_fase_1 = {"rank": "S", "tempo_segundos": 21.5, "pontos": 14500}
        sucesso = save.salvar_progresso(
            fase_atual=2,
            fases_concluidas=[1],
            player={"vida_max": 100, "resistencia": 0.1, "ataque": 15, "vel": 1.5, "fragmentos": 1},
            configuracoes=cfg,
            conquistas=["identidade_aprovada"],
            ranks={1: rank_fase_1},
        )
        self.assertTrue(sucesso)

        carregado = save.carregar_progresso()
        self.assertIsNotNone(carregado)
        self.assertTrue(carregado["configuracoes"]["speedrun"])
        self.assertIn("1", carregado["ranks"])
        self.assertEqual(carregado["ranks"]["1"]["rank"], "S")

        # Testa registrar_rank_fase incremental
        rank_fase_2 = {"rank": "A", "tempo_segundos": 28.0, "pontos": 11200}
        reg_ok = save.registrar_rank_fase(2, rank_fase_2)
        self.assertTrue(reg_ok)

        carregado_2 = save.carregar_progresso()
        self.assertIn("2", carregado_2["ranks"])
        self.assertEqual(carregado_2["ranks"]["2"]["rank"], "A")

    def test_renderizacao_ui_vitoria_com_rank_e_scorecard(self):
        ui = UI()
        surf = pygame.Surface((LARGURA, ALTURA))

        # 1. HUD com speedrun ativo
        ui.desenhar_hud(
            surf,
            player=None,
            id_fase=1,
            nome_fase="The Last of Us",
            inimigos_derrotados=2,
            inimigos_total=3,
            tempo_speedrun="00:15.82",
        )

        # 2. Tela de vitória com dados de rank
        dados_rank = {
            "rank": "S",
            "tempo_formatado": "00:22.40",
            "pontos": 14200,
            "dano_sofrido": 0,
            "no_damage": True,
        }
        ui.desenhar_vitoria(
            surf,
            id_fase=1,
            nome_fase="The Last of Us",
            recompensa={"atributos": {"vida_max": 20}},
            recompensa_aplicada=True,
            dados_rank=dados_rank,
        )

        # 3. Tela de scorecard multiversal
        historico = {
            1: {"rank": "S", "tempo_formatado": "00:22.40"},
            2: {"rank": "A", "tempo_formatado": "00:31.10"},
        }
        rank_geral = {
            "rank_final": "S",
            "tempo_total_formatado": "00:53.50",
            "pontos_total": 25400,
        }
        ui.desenhar_scorecard(surf, historico, rank_geral)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_jogo_coleta_fragmento_gera_rank(self):
        jogo = Jogo()
        jogo.iniciar_fase(1)
        self.assertEqual(jogo.estado, ESTADO_FASE)

        # Simula tempo decorrido e desbloqueio do fragmento após derrotar a horda
        jogo.tempo_fase_decorrido = 25.0
        jogo.inimigos_derrotados_fase = jogo.total_inimigos_fase
        jogo.fragmento_bloqueado = False
        jogo.player.rect.topleft = jogo.fragmento_rect.topleft

        jogo.atualizar()
        self.assertEqual(jogo.estado, ESTADO_VITORIA)
        self.assertIsNotNone(jogo.dados_rank_atual)
        self.assertEqual(jogo.dados_rank_atual["id_fase"], 1)
        self.assertIn("rank", jogo.dados_rank_atual)
        self.assertIn("pontos", jogo.dados_rank_atual)


if __name__ == "__main__":
    unittest.main()
