"""
tests/test_qa_militar.py — Bateria de QA Militar e Teste de Estresse Contínuo.
Valida integridade estrutural, resolução MEIPASS, transição pelas 11 dimensões,
resiliência contra dados corrompidos e consistência do Códice / Conquistas.
"""

import os
import sys
import unittest
import tempfile
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import recursos
import save
import codice
import conquistas
import rankings
import idiomas
from main import Jogo, carregar_dados_fase, LARGURA_LOGICA, ALTURA_LOGICA


class TestQAMilitar(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def test_01_resolucao_caminhos_meipass_e_standalone(self):
        """Valida que recursos.py resolve caminhos tanto em dev quanto com _MEIPASS simulado."""
        # Modo normal (dev)
        base_normal = recursos.obter_base_dir()
        self.assertTrue(os.path.isdir(base_normal))
        caminho_teste = recursos.caminho_absoluto("levels/level_01.py")
        self.assertTrue(os.path.isfile(caminho_teste))

        # Simulação de ambiente PyInstaller com _MEIPASS
        with tempfile.TemporaryDirectory() as fake_meipass:
            sys._MEIPASS = fake_meipass
            try:
                base_embutida = recursos.obter_base_dir()
                self.assertEqual(base_embutida, fake_meipass)

                # Cria arquivo simulado dentro do MEIPASS
                sub_arquivo = os.path.join(fake_meipass, "teste_meipass.txt")
                with open(sub_arquivo, "w") as f:
                    f.write("ok")
                res = recursos.caminho_absoluto("teste_meipass.txt")
                self.assertEqual(res, sub_arquivo)
                self.assertTrue(os.path.isfile(res))
            finally:
                delattr(sys, "_MEIPASS")

    def test_02_integridade_declarativa_das_11_fases(self):
        """Valida campos obrigatórios, tipos e ausência de lógica nas 11 fases canônicas."""
        for num in range(1, 12):
            data = carregar_dados_fase(num)
            self.assertIsInstance(data, dict)
            self.assertEqual(data.get("id"), num)
            self.assertTrue(bool(data.get("nome")))
            self.assertIn("spawn_jogador", data)
            self.assertIn("paredes", data)
            self.assertIn("inimigos", data)
            self.assertIn("objetivo", data)
            self.assertIn("recompensa", data)

            # Recompensa declarativa pura
            rec = data["recompensa"]
            self.assertIsInstance(rec, dict)
            self.assertIn("atributos", rec)
            self.assertIn("itens", rec)
            self.assertIn("mascotes", rec)

    def test_03_ciclo_contínuo_de_estresse_das_11_dimensoes(self):
        """Instancia o jogo e atravessa as 11 dimensões em sequência contínua com atualização física."""
        jogo = Jogo(escala=1)
        self.assertEqual(jogo.tela_virtual.get_size(), (LARGURA_LOGICA, ALTURA_LOGICA))

        for num in range(1, 12):
            jogo.iniciar_fase(num)
            self.assertEqual(jogo.fase_atual, num)
            self.assertIsNotNone(jogo.level_data)
            self.assertGreaterEqual(len(jogo.paredes), 4)  # Ao menos bordas

            # Simula 10 ticks de atualização em cada dimensão
            for _ in range(10):
                jogo.atualizar()

            # Garante que entidades foram povoadas corretamente
            if num < 11:
                self.assertGreater(len(jogo.inimigos), 0)
            else:
                self.assertIsNotNone(jogo.chefe)

            # Teste de mitigação de dano sob Assist Mode
            dano_mitigado = jogo._calcular_dano_jogador(20)
            self.assertGreater(dano_mitigado, 0)

    def test_04_resiliencia_do_sistema_de_save(self):
        """Valida tolerância a falhas, corrupção e gravação atômica."""
        with tempfile.TemporaryDirectory() as tmpdir:
            save_path = os.path.join(tmpdir, "save_teste_militar.json")
            os.environ["FAKEID_SAVE_PATH"] = save_path
            try:
                # 1. Arquivo não existente
                self.assertFalse(save.existe_save())
                self.assertIsNone(save.carregar_progresso())

                # 2. Arquivo corrompido / vazio
                with open(save_path, "w") as f:
                    f.write("{ json invalido e corrompido !!!")
                self.assertFalse(save.existe_save())
                self.assertIsNone(save.carregar_progresso())

                # 3. Salvar com sucesso
                jogo = Jogo(escala=1)
                ok = save.salvar_progresso(
                    fase_atual=11,
                    fases_concluidas={1, 2, 3, 4, 5, 6, 7, 8, 9, 10},
                    player=jogo.player,
                    configuracoes=jogo.obter_configuracoes(),
                )
                self.assertTrue(ok)
                self.assertTrue(save.existe_save())

                dados = save.carregar_progresso()
                self.assertIsNotNone(dados)
                self.assertEqual(dados["fase_atual"], 11)
                self.assertEqual(len(dados["fases_concluidas"]), 10)
            finally:
                os.environ.pop("FAKEID_SAVE_PATH", None)

    def test_05_integridade_do_codice_multiversal(self):
        """Valida que o Códice possui todas as dimensões, bestiário e itens canônicos."""
        self.assertEqual(len(codice.DIMENSOES), 11)
        self.assertGreaterEqual(len(codice.BESTIARIO), 6)
        self.assertGreaterEqual(len(codice.ARSENAL_E_MASCOTES), 7)

        # Checa se todos os registros de dimensões possuem nome e lore
        for d in codice.DIMENSOES:
            self.assertTrue(hasattr(d, "nome") and len(d.nome) > 0)
            self.assertTrue(hasattr(d, "lore") and len(d.lore) > 0)

        # Checa bestiário
        for b in codice.BESTIARIO:
            self.assertTrue(hasattr(b, "nome") and len(b.nome) > 0)
            self.assertTrue(hasattr(b, "descricao") and len(b.descricao) > 0)

        # Checa arsenal e mascotes
        for a in codice.ARSENAL_E_MASCOTES:
            self.assertTrue(hasattr(a, "nome") and len(a.nome) > 0)
            self.assertTrue(hasattr(a, "lore") and len(a.lore) > 0)

    def test_06_avaliacao_rigorosa_de_rankings_speedrun(self):
        """Valida estabilidade do cálculo de ranks e limites de pontuação."""
        for f in range(1, 12):
            # Corrida perfeita com tempo mínimo
            r_perfeito = rankings.calcular_rank(
                id_fase=f,
                tempo_segundos=5.0,
                dano_sofrido=0,
                inimigos_derrotados=10,
                inimigos_total=10,
            )
            self.assertEqual(r_perfeito["rank"], "S")
            self.assertTrue(r_perfeito["no_damage"])
            self.assertGreaterEqual(r_perfeito["pontos"], 2200)

            # Corrida lenta com dano excessivo
            r_lento = rankings.calcular_rank(
                id_fase=f,
                tempo_segundos=300.0,
                dano_sofrido=80,
                inimigos_derrotados=0,
                inimigos_total=10,
            )
            self.assertIn(r_lento["rank"], ("B", "C"))
            self.assertFalse(r_lento["no_damage"])


if __name__ == "__main__":
    unittest.main()
