"""
Harness de Testes Empíricos e Estresse do Sistema de Persistência (Milestone 2)
Challenger 1 (Milestone 2: Persistence System)

Verifica empiricamente:
1. Full save/load round-trip com atributos não-padronizados (+50 HP, +0.3 res, 3 itens, 2 mascotes).
2. Substituição atômica, integridade e resiliência contra arquivos corrompidos/truncados/nulos.
3. Reconstrução determinística de atributos de fases 1 a 11 comparada contra README.md e levels/SCHEMA.md.
4. Comportamento de continuar_campanha() com save ausente, corrompido e válido, além do fluxo de jogo real.
"""

from __future__ import annotations

import importlib
import json
import os
import pathlib
import sys
import tempfile
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Força execução headless
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main
import player as player_module
import save

# Tabela Canônica de Referência (README.md e levels/SCHEMA.md)
TABELA_CANONICA_SCHEMA = {
    1: {"atributos": {"vida_max": 20, "resistencia": 0.10}, "itens": [], "mascotes": []},
    2: {"atributos": {"ataque": 10}, "itens": ["Lâmina do Caos"], "mascotes": []},
    3: {"atributos": {"resistencia": 0.15}, "itens": ["Picareta de Diamante"], "mascotes": []},
    4: {"atributos": {}, "itens": [], "mascotes": ["Mascote do Freddy"]},
    5: {"atributos": {"vel": 0.5}, "itens": [], "mascotes": ["Mascote do Tails"]},
    6: {"atributos": {"ataque": 10}, "itens": ["Teia do Homem-Aranha"], "mascotes": []},
    7: {"atributos": {"vel": 0.3}, "itens": ["Faca do Michael Myers"], "mascotes": []},
    8: {"atributos": {"ataque": 15}, "itens": [], "mascotes": []},
    9: {"atributos": {"vida_max": 30}, "itens": [], "mascotes": ["Mascote do Woody"]},
    10: {"atributos": {"resistencia": 0.15}, "itens": [], "mascotes": ["Mascote de Dinossauro"]},
    11: {"atributos": {}, "itens": [], "mascotes": []},
}


class BasePersistenceTestCase(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.test_save_path = os.path.join(self.temp_dir.name, "test_save.json")
        os.environ["FAKEID_SAVE_PATH"] = self.test_save_path

    def tearDown(self):
        os.environ.pop("FAKEID_SAVE_PATH", None)
        try:
            self.temp_dir.cleanup()
        except Exception:
            pass


class TestSaveLoadRoundTrip(BasePersistenceTestCase):
    """1. Full save/load round-trip com atributos não-padronizados"""

    def test_full_roundtrip_non_default_stats(self):
        print("\n[TESTE 1] Full save/load round-trip com stats não-padronizados...")
        
        # Cria player com stats não-padronizados (+50 HP, +0.3 res, 3 itens, 2 pets)
        p = player_module.Player(40, 90)
        p.vida_max = 150          # Padrão é 100 (+50 HP)
        p.vida = 150
        p.resistencia = 0.30      # Padrão é 0.0 (+0.30 res)
        p.ataque = 35             # Padrão é 15
        p.vel = 2.2               # Padrão é 1.5
        p.fragmentos = 4          # Padrão é 0
        p.itens = ["Lâmina do Caos", "Picareta de Diamante", "Teia do Homem-Aranha"]
        p.mascotes = ["Mascote do Freddy", "Mascote do Tails"]

        cfg = {"screenshake": False, "tela_cheia": True}
        fase_atual = 5
        fases_concluidas = {1, 2, 3, 4}

        # Salva
        ok = save.salvar_progresso(
            fase_atual=fase_atual,
            fases_concluidas=fases_concluidas,
            player=p,
            configuracoes=cfg,
        )
        self.assertTrue(ok, "salvar_progresso deve retornar True")
        self.assertTrue(save.existe_save(), "existe_save() deve retornar True")
        self.assertTrue(os.path.isfile(self.test_save_path), "Arquivo save.json deve existir no disco")

        # Verifica conteúdo serializado diretamente no JSON
        with open(self.test_save_path, "r", encoding="utf-8") as f:
            raw_data = json.load(f)
        
        self.assertEqual(raw_data.get("versao"), 1)
        self.assertEqual(raw_data.get("fase_atual"), 5)
        self.assertEqual(raw_data.get("fases_concluidas"), [1, 2, 3, 4])
        self.assertEqual(raw_data.get("configuracoes"), {"screenshake": False, "tela_cheia": True})
        
        raw_player = raw_data.get("player", {})
        self.assertEqual(raw_player.get("vida_max"), 150)
        self.assertEqual(raw_player.get("resistencia"), 0.30)
        self.assertEqual(raw_player.get("ataque"), 35)
        self.assertEqual(raw_player.get("vel"), 2.2)
        self.assertEqual(raw_player.get("fragmentos"), 4)
        self.assertEqual(raw_player.get("itens"), ["Lâmina do Caos", "Picareta de Diamante", "Teia do Homem-Aranha"])
        self.assertEqual(raw_player.get("mascotes"), ["Mascote do Freddy", "Mascote do Tails"])

        # Carrega via API carregar_progresso()
        dados = save.carregar_progresso()
        self.assertIsNotNone(dados, "carregar_progresso() não pode retornar None")
        self.assertEqual(dados["fase_atual"], 5)
        self.assertEqual(dados["fases_concluidas"], [1, 2, 3, 4])
        self.assertEqual(dados["configuracoes"], {"screenshake": False, "tela_cheia": True})
        
        p_loaded = dados["player"]
        self.assertEqual(p_loaded["vida_max"], 150)
        self.assertEqual(p_loaded["resistencia"], 0.30)
        self.assertEqual(p_loaded["ataque"], 35)
        self.assertEqual(p_loaded["vel"], 2.2)
        self.assertEqual(p_loaded["fragmentos"], 4)
        self.assertEqual(p_loaded["itens"], ["Lâmina do Caos", "Picareta de Diamante", "Teia do Homem-Aranha"])
        self.assertEqual(p_loaded["mascotes"], ["Mascote do Freddy", "Mascote do Tails"])

        # Aplica a um novo Player e confere estado
        novo_p = player_module.Player(100, 100)
        save.aplicar_atributos_no_player(novo_p, p_loaded)
        self.assertEqual(novo_p.vida_max, 150)
        self.assertEqual(novo_p.vida, 150)
        self.assertEqual(novo_p.resistencia, 0.30)
        self.assertEqual(novo_p.ataque, 35)
        self.assertEqual(novo_p.vel, 2.2)
        self.assertEqual(novo_p.fragmentos, 4)
        self.assertEqual(novo_p.itens, ["Lâmina do Caos", "Picareta de Diamante", "Teia do Homem-Aranha"])
        self.assertEqual(novo_p.mascotes, ["Mascote do Freddy", "Mascote do Tails"])

        print("  -> Round-trip com stats não-padronizados: 100% OK")


class TestAtomicReplacementAndCorruption(BasePersistenceTestCase):
    """2. Substituição Atômica e Resiliência contra Corrupção"""

    def test_corrupt_tmp_file_does_not_affect_existing_save(self):
        print("\n[TESTE 2.1] Arquivo .tmp corrompido não danifica save existente...")
        p = player_module.Player(40, 90)
        save.salvar_progresso(3, [1, 2], p)
        self.assertTrue(save.existe_save())

        dados_originais = save.carregar_progresso()
        self.assertEqual(dados_originais["fase_atual"], 3)

        # Simula criação de arquivo .tmp corrompido (ex: travamento anterior no disco)
        tmp_path = self.test_save_path + ".tmp"
        with open(tmp_path, "w", encoding="utf-8") as f:
            f.write("DADOS_TOTALMENTE_CORROMPIDOS_E_TRUNCADOS_12345!@#$%")

        # 1. carregar_progresso ainda deve ler com perfeição o save.json original
        dados_apos_tmp = save.carregar_progresso()
        self.assertIsNotNone(dados_apos_tmp)
        self.assertEqual(dados_apos_tmp["fase_atual"], 3)
        self.assertEqual(dados_apos_tmp["fases_concluidas"], [1, 2])

        # 2. Um novo salvar_progresso deve sobrescrever o .tmp defeituoso sem falhar
        ok = save.salvar_progresso(4, [1, 2, 3], p)
        self.assertTrue(ok)
        dados_atualizados = save.carregar_progresso()
        self.assertEqual(dados_atualizados["fase_atual"], 4)
        self.assertEqual(dados_atualizados["fases_concluidas"], [1, 2, 3])
        print("  -> .tmp sujo/corrompido isolado e sobrescrito: OK")

    def test_corrupt_save_file_scenarios(self):
        print("\n[TESTE 2.2] Cenários de corrupção do arquivo save.json...")
        
        cenarios = [
            ("Arquivo vazio (0 bytes)", ""),
            ("JSON truncado", '{"versao": 1, "fase_atual": 4, "fases_con'),
            ("Sintaxe inválida", '{"versao": 1, "fase_atual": [invalido]}'),
            ("Não é dicionário (string)", '"apenas_uma_string"'),
            ("Não é dicionário (lista)", '[1, 2, 3, 4]'),
            ("Dicionário sem fase_atual", '{"versao": 1, "itens": []}'),
        ]

        for nome, conteudo in cenarios:
            with open(self.test_save_path, "w", encoding="utf-8") as f:
                f.write(conteudo)
            
            self.assertFalse(
                save.existe_save(),
                f"existe_save() deve ser False para {nome}",
            )
            self.assertIsNone(
                save.carregar_progresso(),
                f"carregar_progresso() deve retornar None para {nome}",
            )
            print(f"  -> Cenário '{nome}': detectado com segurança e rejeitado: OK")

    def test_boundary_values_and_sanitization(self):
        print("\n[TESTE 2.3] Sanitização de valores limites e tipos inconsistentes...")
        conteudo_anomalo = {
            "versao": "1",
            "fase_atual": 999,          # Deve ser clampado para 11
            "fases_concluidas": [1, 2, 2, "3", "invalido", -5],
            "player": {
                "vida_max": -50,
                "resistencia": "0.45",
                "ataque": "25",
                "vel": "2.0",
                "fragmentos": 99,       # Deve ser clampado para 10
                "itens": ["Item A", 123, None],
                "mascotes": ["Pet A"],
            },
            "configuracoes": {
                "screenshake": "not_a_bool",
                "tela_cheia": 1,
            },
        }
        with open(self.test_save_path, "w", encoding="utf-8") as f:
            json.dump(conteudo_anomalo, f)

        self.assertTrue(save.existe_save())
        dados = save.carregar_progresso()
        self.assertIsNotNone(dados)
        self.assertEqual(dados["fase_atual"], 11, "fase_atual deve ser clampada no máximo em 11")
        self.assertEqual(dados["fases_concluidas"], [1, 2, 3], "fases_concluidas deve ser higienizada")
        self.assertEqual(dados["player"]["fragmentos"], 10, "fragmentos deve ser clampado em 10")
        self.assertEqual(dados["player"]["resistencia"], 0.45)
        self.assertEqual(dados["player"]["ataque"], 25)
        self.assertEqual(dados["player"]["vel"], 2.0)
        self.assertEqual(dados["configuracoes"]["screenshake"], True)
        self.assertEqual(dados["configuracoes"]["tela_cheia"], True)
        print("  -> Sanitização robusta contra dados anômalos: OK")

    def test_apagar_save_cleanup(self):
        print("\n[TESTE 2.4] apagar_save() limpa save.json e .tmp residual...")
        with open(self.test_save_path, "w", encoding="utf-8") as f:
            f.write("{}")
        with open(self.test_save_path + ".tmp", "w", encoding="utf-8") as f:
            f.write("{}")

        self.assertTrue(os.path.exists(self.test_save_path))
        self.assertTrue(os.path.exists(self.test_save_path + ".tmp"))

        sucesso = save.apagar_save()
        self.assertTrue(sucesso)
        self.assertFalse(os.path.exists(self.test_save_path))
        self.assertFalse(os.path.exists(self.test_save_path + ".tmp"))

        # Chamada subsequente com arquivos já apagados não deve lançar exceção
        self.assertTrue(save.apagar_save())
        print("  -> Limpeza atômica de resíduos: OK")


class TestAttributeReconstruction(BasePersistenceTestCase):
    """3. Reconstrução Determinística de Atributos (Fases 1 a 11)"""

    def test_reconstruction_all_phases_against_schema_and_declarative_levels(self):
        print("\n[TESTE 3.1] Reconstrução determinística de fases 1 a 11...")

        # 1. Verifica se todos os arquivos levels/level_XX.py correspondem com fidelidade à tabela canônica
        for f in range(1, 12):
            mod_nome = f"levels.level_{f:02d}"
            modulo = importlib.import_module(mod_nome)
            level_data = getattr(modulo, "LEVEL_DATA", None)
            self.assertIsNotNone(level_data, f"LEVEL_DATA ausente em {mod_nome}")
            
            rec_level = level_data.get("recompensa", {})
            rec_schema = TABELA_CANONICA_SCHEMA[f]

            self.assertEqual(
                rec_level.get("atributos", {}),
                rec_schema["atributos"],
                f"Fase {f}: Atributos divergentes entre level_{f:02d}.py e SCHEMA.md",
            )
            self.assertEqual(
                rec_level.get("itens", []),
                rec_schema["itens"],
                f"Fase {f}: Itens divergentes entre level_{f:02d}.py e SCHEMA.md",
            )
            self.assertEqual(
                rec_level.get("mascotes", []),
                rec_schema["mascotes"],
                f"Fase {f}: Mascotes divergentes entre level_{f:02d}.py e SCHEMA.md",
            )

        # 2. Calcula cumulativos esperados matematicamente passo a passo
        esperado_acumulado: dict[int, dict] = {}
        c_vida = 100
        c_res = 0.0
        c_atk = 15
        c_vel = 1.5
        c_frags = 0
        c_itens: list[str] = []
        c_mascotes: list[str] = []

        for f in range(1, 12):
            esperado_acumulado[f] = {
                "vida_max": c_vida,
                "resistencia": round(c_res, 4),
                "ataque": c_atk,
                "vel": round(c_vel, 4),
                "fragmentos": c_frags,
                "itens": list(c_itens),
                "mascotes": list(c_mascotes),
            }
            # Aplica recompensa da fase f para as fases posteriores
            rec = TABELA_CANONICA_SCHEMA[f]
            atrs = rec.get("atributos", {})
            c_vida += atrs.get("vida_max", 0)
            c_res = round(c_res + atrs.get("resistencia", 0.0), 4)
            c_atk += atrs.get("ataque", 0)
            c_vel = round(c_vel + atrs.get("vel", 0.0), 4)
            for it in rec.get("itens", []):
                if it not in c_itens:
                    c_itens.append(it)
            for m in rec.get("mascotes", []):
                if m not in c_mascotes:
                    c_mascotes.append(m)
            c_frags = min(10, c_frags + 1)

        # 3. Testa a saída de save.reconstruir_atributos_para_fase(f)
        for f in range(1, 12):
            reconstruido = save.reconstruir_atributos_para_fase(f)
            esp = esperado_acumulado[f]
            self.assertEqual(
                reconstruido["vida_max"],
                esp["vida_max"],
                f"Fase {f}: vida_max divergente. Obtido {reconstruido['vida_max']}, esperado {esp['vida_max']}",
            )
            self.assertEqual(
                reconstruido["resistencia"],
                esp["resistencia"],
                f"Fase {f}: resistencia divergente. Obtido {reconstruido['resistencia']}, esperado {esp['resistencia']}",
            )
            self.assertEqual(
                reconstruido["ataque"],
                esp["ataque"],
                f"Fase {f}: ataque divergente. Obtido {reconstruido['ataque']}, esperado {esp['ataque']}",
            )
            self.assertEqual(
                reconstruido["vel"],
                esp["vel"],
                f"Fase {f}: vel divergente. Obtido {reconstruido['vel']}, esperado {esp['vel']}",
            )
            self.assertEqual(
                reconstruido["fragmentos"],
                esp["fragmentos"],
                f"Fase {f}: fragmentos divergente. Obtido {reconstruido['fragmentos']}, esperado {esp['fragmentos']}",
            )
            self.assertEqual(
                reconstruido["itens"],
                esp["itens"],
                f"Fase {f}: itens divergentes. Obtido {reconstruido['itens']}, esperado {esp['itens']}",
            )
            self.assertEqual(
                reconstruido["mascotes"],
                esp["mascotes"],
                f"Fase {f}: mascotes divergentes. Obtido {reconstruido['mascotes']}, esperado {esp['mascotes']}",
            )
            print(f"  -> Fase {f:02d}: HP={reconstruido['vida_max']}, RES={reconstruido['resistencia']:.2f}, ATK={reconstruido['ataque']}, VEL={reconstruido['vel']:.1f}, FRAGS={reconstruido['fragmentos']}, ITENS={len(reconstruido['itens'])}, PETS={len(reconstruido['mascotes'])} [OK]")

    def test_reconstruction_boundary_clamping(self):
        print("\n[TESTE 3.2] Clamping de limites em reconstruir_atributos_para_fase...")
        fase_1 = save.reconstruir_atributos_para_fase(1)
        self.assertEqual(save.reconstruir_atributos_para_fase(0), fase_1)
        self.assertEqual(save.reconstruir_atributos_para_fase(-99), fase_1)

        fase_11 = save.reconstruir_atributos_para_fase(11)
        self.assertEqual(save.reconstruir_atributos_para_fase(12), fase_11)
        self.assertEqual(save.reconstruir_atributos_para_fase(999), fase_11)
        print("  -> Clamping de limites (<=0 e >=12): OK")


class TestContinuarCampanhaAndGameplay(BasePersistenceTestCase):
    """4. Comportamento de continuar_campanha() e Integração com Ciclo de Jogo"""

    def test_continuar_campanha_when_save_missing_or_corrupt(self):
        print("\n[TESTE 4.1] continuar_campanha() sem save e com save corrompido...")
        save.apagar_save()
        self.assertFalse(save.existe_save())

        jogo = main.Jogo()
        self.assertEqual(jogo.estado, main.ESTADO_MENU)
        ok = jogo.continuar_campanha()
        self.assertFalse(ok, "continuar_campanha() deve retornar False quando não existe save")
        self.assertEqual(jogo.estado, main.ESTADO_MENU)

        # Agora com arquivo corrompido
        with open(self.test_save_path, "w", encoding="utf-8") as f:
            f.write("{corrompido")
        ok_corrupt = jogo.continuar_campanha()
        self.assertFalse(ok_corrupt, "continuar_campanha() deve retornar False com save corrompido")
        print("  -> Retornos False seguros sem falha ou corrupção de estado: OK")

    def test_continuar_campanha_restores_complete_state(self):
        print("\n[TESTE 4.2] continuar_campanha() restaura estado completo...")
        # Cria save para fase 6
        p = player_module.Player(40, 90)
        p.vida_max = 120
        p.vida = 120
        p.resistencia = 0.25
        p.ataque = 25
        p.vel = 2.0
        p.fragmentos = 5
        p.itens = ["Lâmina do Caos", "Picareta de Diamante"]
        p.mascotes = ["Mascote do Freddy", "Mascote do Tails"]

        cfg = {"screenshake": False, "tela_cheia": False}
        save.salvar_progresso(
            fase_atual=6,
            fases_concluidas={1, 2, 3, 4, 5},
            player=p,
            configuracoes=cfg,
        )

        jogo = main.Jogo()
        ok = jogo.continuar_campanha()
        self.assertTrue(ok)
        self.assertEqual(jogo.estado, main.ESTADO_FASE)
        self.assertEqual(jogo.fase_atual, 6)
        self.assertEqual(jogo.maior_fase_desbloqueada, 6)
        self.assertEqual(jogo.fases_concluidas, {1, 2, 3, 4, 5})
        self.assertEqual(jogo.screenshake_habilitado, False)
        
        # Player restaurado
        self.assertEqual(jogo.player.vida_max, 120)
        self.assertEqual(jogo.player.vida, 120)
        self.assertEqual(jogo.player.resistencia, 0.25)
        self.assertEqual(jogo.player.ataque, 25)
        self.assertEqual(jogo.player.vel, 2.0)
        self.assertEqual(jogo.player.fragmentos, 5)
        self.assertEqual(jogo.player.itens, ["Lâmina do Caos", "Picareta de Diamante"])
        self.assertEqual(jogo.player.mascotes, ["Mascote do Freddy", "Mascote do Tails"])

        # Mascotes sincronizados no jogo
        nomes_ativos = [m.nome for m in jogo.mascotes_ativos]
        self.assertEqual(nomes_ativos, ["Mascote do Freddy", "Mascote do Tails"])
        print("  -> Atributos, mascotes, fases concluídas e tela/screenshake restaurados: OK")

    def test_in_game_autosave_lifecycle_and_anti_regression(self):
        print("\n[TESTE 4.3] Ciclo de auto-save em jogo real e proteção anti-regressão...")
        save.apagar_save()

        jogo = main.Jogo()
        jogo.iniciar_fase(1)
        self.assertEqual(jogo.fase_atual, 1)
        self.assertEqual(jogo.maior_fase_desbloqueada, 1)

        # 1. Coleta fragmento da Fase 1 (desbloqueado após horda)
        jogo.inimigos_derrotados_fase = jogo.total_inimigos_fase
        jogo.fragmento_bloqueado = False
        jogo.player.rect.center = jogo.fragmento_rect.center
        jogo.atualizar()

        self.assertEqual(jogo.estado, main.ESTADO_VITORIA)
        self.assertTrue(save.existe_save())
        self.assertEqual(jogo.maior_fase_desbloqueada, 2)
        self.assertIn(1, jogo.fases_concluidas)

        # Confere o save gravado
        d1 = save.carregar_progresso()
        self.assertEqual(d1["fase_atual"], 2)
        self.assertEqual(d1["fases_concluidas"], [1])
        self.assertEqual(d1["player"]["vida_max"], 120)
        self.assertEqual(d1["player"]["resistencia"], 0.10)
        self.assertEqual(d1["player"]["fragmentos"], 1)

        # 2. Replay da Fase 1 (não deve duplicar recompensa nem regredir maior fase)
        jogo.iniciar_fase(1)
        self.assertEqual(jogo.fase_atual, 1)
        # Coleta o fragmento novamente
        jogo.inimigos_derrotados_fase = jogo.total_inimigos_fase
        jogo.fragmento_bloqueado = False
        jogo.player.rect.center = jogo.fragmento_rect.center
        jogo.atualizar()

        self.assertEqual(jogo.estado, main.ESTADO_VITORIA)
        self.assertFalse(jogo.recompensa_fase_aplicada, "Recompensa não pode ser reaplicada em replay")
        self.assertEqual(jogo.player.vida_max, 120, "vida_max não pode ter sido duplicada para 140")

        # Save permanece com fase_atual=2 e [1]
        d2 = save.carregar_progresso()
        self.assertEqual(d2["fase_atual"], 2)
        self.assertEqual(d2["player"]["vida_max"], 120)

        # 3. Fase 11 - Vitória sobre o Chefe Final
        jogo.iniciar_fase(11)
        self.assertIsNotNone(jogo.chefe)
        jogo.chefe.vida = 0
        jogo.chefe.ativo = False
        jogo.atualizar()

        self.assertIn(jogo.estado, (main.ESTADO_VITORIA, main.ESTADO_CENA_FINAL))
        self.assertIn(11, jogo.fases_concluidas)

        d3 = save.carregar_progresso()
        self.assertEqual(d3["fase_atual"], 11)
        self.assertIn(11, d3["fases_concluidas"])
        print("  -> Auto-save, anti-duplicação e vitória do chefe final: OK")

    def test_iniciar_fase_selecionada_reconstruction(self):
        print("\n[TESTE 4.4] iniciar_fase_selecionada() aplica atributos canônicos...")
        jogo = main.Jogo()
        
        # Inicia fase 8 diretamente via seleção
        jogo.iniciar_fase_selecionada(8)
        self.assertEqual(jogo.fase_atual, 8)
        self.assertEqual(jogo.player.vida_max, 120)
        self.assertEqual(jogo.player.resistencia, 0.25)
        self.assertEqual(jogo.player.ataque, 35)
        self.assertEqual(jogo.player.vel, 2.3)
        self.assertEqual(jogo.player.fragmentos, 7)
        self.assertIn("Faca do Michael Myers", jogo.player.itens)
        self.assertIn("Teia do Homem-Aranha", jogo.player.itens)

        # Inicia fase 10 diretamente via seleção
        jogo.iniciar_fase_selecionada(10)
        self.assertEqual(jogo.fase_atual, 10)
        self.assertEqual(jogo.player.vida_max, 150)
        self.assertEqual(jogo.player.fragmentos, 9)
        self.assertIn("Mascote do Woody", jogo.player.mascotes)
        self.assertEqual(len(jogo.mascotes_ativos), 3)  # Freddy, Tails, Woody
        print("  -> iniciar_fase_selecionada() configurou perfeitamente: OK")


if __name__ == "__main__":
    print("=" * 65)
    print("  SUITE DE TESTES EMPÍRICOS DE PERSISTÊNCIA - MILITAR/ESTRESSE")
    print("=" * 65)
    unittest.main(verbosity=2)
