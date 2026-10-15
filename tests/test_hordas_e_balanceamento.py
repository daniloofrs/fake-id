"""
Testes automatizados para validação do sistema de 3 Hordas por Fase e Rebalanceamento de Dificuldade.
Verifica:
1. Todas as 11 fases possuem o campo 'hordas' com exatamente 3 ondas progressivas.
2. Contagem crescente de inimigos por horda (3 -> 5 -> 7; na Fase 11: 3 -> 5 -> 4 com Chefe).
3. Coerência entre 'hordas' e 'inimigos' (retrocompatibilidade e soma total).
4. Rebalanceamento de dificuldade nas dimensões finais (Fases 7 a 11).
5. Escalonamento 2.0x dinâmico em carregar_dados_fase.
"""

import os
import unittest
import importlib

# Configura o driver dummy para execução headless
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from main import carregar_dados_fase, Jogo


class TesteHordasEBalanceamento(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    def test_todas_as_11_fases_possuem_3_hordas_progressivas(self):
        """Valida que cada fase de 1 a 11 possui 'hordas' com 3 listas de contagem crescente."""
        for num_fase in range(1, 12):
            mod_nome = f"levels.level_{num_fase:02d}"
            mod = importlib.import_module(mod_nome)
            raw = mod.LEVEL_DATA

            self.assertIn("hordas", raw, f"Fase {num_fase} deve conter o campo 'hordas'.")
            hordas = raw["hordas"]
            self.assertEqual(len(hordas), 3, f"Fase {num_fase} deve ter exatamente 3 hordas.")

            h1, h2, h3 = hordas[0], hordas[1], hordas[2]
            self.assertIsInstance(h1, list)
            self.assertIsInstance(h2, list)
            self.assertIsInstance(h3, list)

            if num_fase <= 10:
                self.assertEqual(len(h1), 3, f"Fase {num_fase} Horda 1 deve ter 3 inimigos.")
                self.assertEqual(len(h2), 5, f"Fase {num_fase} Horda 2 deve ter 5 inimigos.")
                self.assertEqual(len(h3), 7, f"Fase {num_fase} Horda 3 deve ter 7 inimigos.")
                self.assertEqual(len(h1) + len(h2) + len(h3), 15, f"Fase {num_fase} deve totalizar 15 inimigos.")
            else:
                # Fase 11 (Street Fighter - Torneio Final)
                self.assertEqual(len(h1), 3, "Fase 11 Horda 1 deve ter 3 clones.")
                self.assertEqual(len(h2), 5, "Fase 11 Horda 2 deve ter 5 clones.")
                self.assertEqual(len(h3), 4, "Fase 11 Horda 3 deve ter 4 inimigos (Shadow McLovin + 3 clones).")
                # Confirma que Shadow McLovin está na Horda 3
                tem_chefe = any(ini.get("tipo") == "shadow_mclovin" or ini.get("chefe") for ini in h3)
                self.assertTrue(tem_chefe, "Shadow McLovin deve estar presente na Horda 3 da Fase 11.")

    def test_retrocompatibilidade_campo_inimigos(self):
        """Valida que 'inimigos' é exatamente a união de todas as hordas em todas as fases."""
        for num_fase in range(1, 12):
            mod_nome = f"levels.level_{num_fase:02d}"
            mod = importlib.import_module(mod_nome)
            raw = mod.LEVEL_DATA

            self.assertIn("inimigos", raw)
            total_esperado = sum(len(h) for h in raw["hordas"])
            self.assertEqual(len(raw["inimigos"]), total_esperado)

    def test_escalonamento_dinamico_carregar_dados_fase(self):
        """Valida que carregar_dados_fase multiplica posições e velocidades das hordas por 2.0x."""
        dados = carregar_dados_fase(1)
        self.assertIn("hordas", dados)
        self.assertEqual(len(dados["hordas"]), 3)

        # O primeiro inimigo da horda 1 escalado deve ter exatamente o dobro de posição e velocidade
        ini_raw = importlib.import_module("levels.level_01").HORDA_1[0]
        ini_escalado = dados["hordas"][0][0]
        self.assertEqual(ini_escalado["x"], ini_raw["x"] * 2)
        self.assertEqual(ini_escalado["y"], ini_raw["y"] * 2)
        self.assertAlmostEqual(ini_escalado["vel"], ini_raw["vel"] * 2.0, places=2)

    def test_rebalanceamento_fases_finais(self):
        """Valida que inimigos das fases finais (7 a 11) possuem atributos elevados para manter o desafio."""
        # Fase 7: Slashers devem ter vida >= 60 e dano >= 28
        f7 = importlib.import_module("levels.level_07").LEVEL_DATA
        for horda in f7["hordas"]:
            for ini in horda:
                self.assertGreaterEqual(ini["vida"], 60)
                self.assertGreaterEqual(ini["dano"], 28)

        # Fase 8: Lutadores devem ter velocidade >= 0.85 e vida >= 65
        f8 = importlib.import_module("levels.level_08").LEVEL_DATA
        for horda in f8["hordas"]:
            for ini in horda:
                self.assertGreaterEqual(ini["vida"], 65)
                self.assertGreaterEqual(ini["vel"], 0.85)

        # Fase 9: Soldadinhos e robôs devem ter vida >= 55
        f9 = importlib.import_module("levels.level_09").LEVEL_DATA
        for horda in f9["hordas"]:
            for ini in horda:
                self.assertGreaterEqual(ini["vida"], 55)

        # Fase 10: Velociraptores velozes (vel >= 1.0) e Carnotauro Alfa forte (vida >= 130)
        f10 = importlib.import_module("levels.level_10").LEVEL_DATA
        carnotauro = next(i for i in f10["hordas"][2] if i.get("tipo") == "carnotauro_alfa")
        self.assertGreaterEqual(carnotauro["vida"], 130)
        self.assertGreaterEqual(carnotauro["dano"], 40)

        # Fase 11: Shadow McLovin deve ter vida >= 350 e dano >= 30
        f11 = importlib.import_module("levels.level_11").LEVEL_DATA
        shadow = next(i for i in f11["hordas"][2] if i.get("tipo") == "shadow_mclovin")
        self.assertGreaterEqual(shadow["vida"], 350)
        self.assertGreaterEqual(shadow["dano"], 30)

    def test_ciclo_de_hordas_no_jogo(self):
        """Valida que o loop do Jogo inicializa a Horda 1 e avança de hordas ao derrotar inimigos."""
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False

        self.assertEqual(jogo.horda_atual, 1)
        self.assertEqual(jogo.total_hordas, 3)
        self.assertEqual(len(jogo.inimigos), 3)  # Horda 1 tem 3 inimigos
        self.assertTrue(jogo.fragmento_bloqueado)
        self.assertGreater(jogo.banner_horda_timer, 0)
        self.assertIn("HORDA 1", jogo.banner_horda_texto)

        # Simula a derrota de todos os 3 inimigos da Horda 1
        for ini in jogo.inimigos:
            ini.vida = 0
            ini.ativo = False

        # Chama a atualização de combate
        jogo.atualizar()

        # O jogo deve ter avançado para a Horda 2 e spawnado os 5 inimigos correspondentes!
        self.assertEqual(jogo.horda_atual, 2)
        self.assertEqual(len([i for i in jogo.inimigos if i.ativo]), 5)
        self.assertIn("HORDA 2", jogo.banner_horda_texto)

        # Simula a derrota dos 5 inimigos da Horda 2
        for ini in jogo.inimigos:
            ini.vida = 0
            ini.ativo = False

        jogo.atualizar()

        # O jogo deve ter avançado para a Horda 3 (Final) e spawnado os 7 inimigos!
        self.assertEqual(jogo.horda_atual, 3)
        self.assertEqual(len([i for i in jogo.inimigos if i.ativo]), 7)
        self.assertIn("HORDA 3", jogo.banner_horda_texto)

        # Simula a derrota dos 7 inimigos da Horda 3 (Final)
        for ini in jogo.inimigos:
            ini.vida = 0
            ini.ativo = False

        jogo.atualizar()

        # Todas as hordas concluídas: o fragmento deve ter sido desbloqueado!
        self.assertFalse(jogo.fragmento_bloqueado, "Fragmento deve ser desbloqueado após concluir a Horda 3.")

    def test_detonacao_creeper_e_onda_choque(self):
        """Valida que a detonação do Creeper e criar_onda_choque com duracao executam sem TypeError."""
        from efeitos import GerenciadorEfeitos
        efeitos = GerenciadorEfeitos()

        # 1. Chamada direta de onda de choque com duracao
        efeitos.criar_onda_choque(100.0, 100.0, raio_max=42.0, duracao=14, cor=(100, 255, 120))
        self.assertEqual(len(efeitos.ondas_choque), 1)
        onda = efeitos.ondas_choque[0]
        self.assertTrue(onda.ativa)
        self.assertAlmostEqual(onda.velocidade, 42.0 / 14.0, places=2)

        # 2. Chamada de explosao_creeper com float e int
        efeitos.criar_explosao_creeper(150.0, 120.0, raio=42.0)
        efeitos.criar_explosao_creeper(200.0, 150.0, raio=55)
        self.assertEqual(len(efeitos.ondas_choque), 3)
        self.assertGreater(len(efeitos.particulas), 30)

        # Atualiza efeitos para garantir integridade do ciclo de vida
        efeitos.atualizar()
        self.assertTrue(all(oc.raio_atual > 2.0 for oc in efeitos.ondas_choque))

    def test_resolucao_aliases_assets(self):
        """Valida que aliases legados de nomes de fases são resolvidos para os arquivos reais."""
        from recursos import resolver_caminho_asset, carregar_fundo

        self.assertEqual(
            resolver_caminho_asset("assets/fases/FASE-7-HALLOWEEN.jpg"),
            "assets/fases/FASE-7-SLASHER.jpg",
        )
        self.assertEqual(
            resolver_caminho_asset("assets/fases/FASE-8-LUTA.jpg"),
            "assets/fases/FASE-8-CLUBE-LUTA.jpg",
        )
        self.assertEqual(
            resolver_caminho_asset("assets/fases/FASE-9-TOY.jpg"),
            "assets/fases/FASE-9-TOY-STORY.jpg",
        )

        # Teste com carregar_fundo usando os caminhos legados
        fundo_7 = carregar_fundo("assets/fases/FASE-7-HALLOWEEN.jpg")
        self.assertIsNotNone(fundo_7, "Fundo da Fase 7 deve ser carregado via alias sem falhar.")
        fundo_8 = carregar_fundo("assets/fases/FASE-8-LUTA.jpg")
        self.assertIsNotNone(fundo_8, "Fundo da Fase 8 deve ser carregado via alias sem falhar.")
        fundo_9 = carregar_fundo("assets/fases/FASE-9-TOY.jpg")
        self.assertIsNotNone(fundo_9, "Fundo da Fase 9 deve ser carregado via alias sem falhar.")

    def test_audio_som_explosao(self):
        """Valida que o efeito sonoro de explosao está presente e é reproduzido com sucesso."""
        from audio import AudioManager
        audio = AudioManager()
        self.assertIn("explosao", audio.sons, "SFX 'explosao' deve estar presente no AudioManager.")
        # Teste de invocação sem erro
        audio.tocar("explosao")


if __name__ == "__main__":
    unittest.main()
