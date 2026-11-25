"""
tests/test_s3_save_i18n.py — Testes para Sprint 3 (Stage 3A):
3 Slots de Save, migração segura de save.json, FAKEID_SAVE_PATH,
keybinds, extras_mclovin, chaves i18n PT-BR/EN-US e conquistas bilíngues.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import conquistas
import idiomas
import save


class TestS3SaveI18n(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()

    @classmethod
    def tearDownClass(cls) -> None:
        pygame.quit()

    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.legacy_path = os.path.join(self.tmpdir.name, "save.json")
        os.environ["FAKEID_SAVE_PATH"] = self.legacy_path
        save.definir_slot_ativo(1)
        idiomas.definir_idioma("pt")

    def tearDown(self) -> None:
        os.environ.pop("FAKEID_SAVE_PATH", None)
        save.definir_slot_ativo(1)
        idiomas.definir_idioma("pt")
        self.tmpdir.cleanup()

    def test_01_fakeid_save_path_e_caminho_explicito_preservados(self) -> None:
        """FAKEID_SAVE_PATH (com slot=None) e caminho_arquivo explícito mantêm comportamento legado."""
        self.assertEqual(save.caminho_save(), self.legacy_path)

        explicit = os.path.join(self.tmpdir.name, "custom_explicit.json")
        self.assertEqual(save.caminho_save(caminho_arquivo=explicit), explicit)

        ok = save.salvar_progresso(
            fase_atual=4,
            fases_concluidas=[1, 2, 3],
            player={"vida_max": 120, "ataque": 25},
        )
        self.assertTrue(ok)
        self.assertTrue(os.path.isfile(self.legacy_path))
        self.assertTrue(save.existe_save())
        dados = save.carregar_progresso()
        self.assertIsNotNone(dados)
        self.assertEqual(dados["fase_atual"], 4)

    def test_02_tres_slots_independentes_e_resumo(self) -> None:
        """Slots 1, 2 e 3 salvam, carregam e apagam independentemente, e listar_resumo_slots() reflete o estado."""
        save.salvar_progresso(
            fase_atual=2,
            fases_concluidas=[1],
            player={"mascotes": ["Mascote do Freddy"], "fragmentos": 1},
            ranks={"1": {"rank": "S", "tempo_segundos": 45.5}},
            slot=1,
        )
        save.salvar_progresso(
            fase_atual=6,
            fases_concluidas=[1, 2, 3, 4, 5],
            player={"mascotes": ["Mascote do Freddy", "Mascote do Tails"], "fragmentos": 5},
            ranks={
                "1": {"rank": "A", "tempo_segundos": 50.0},
                "2": {"rank": "B", "tempo_segundos": 70.0},
            },
            slot=3,
        )

        self.assertTrue(os.path.isfile(os.path.join(self.tmpdir.name, "save_slot_1.json")))
        self.assertFalse(os.path.isfile(os.path.join(self.tmpdir.name, "save_slot_2.json")))
        self.assertTrue(os.path.isfile(os.path.join(self.tmpdir.name, "save_slot_3.json")))

        resumos = save.listar_resumo_slots()
        self.assertEqual(len(resumos), 3)

        s1, s2, s3 = resumos
        self.assertTrue(s1["existe"])
        self.assertEqual(s1["percentual"], 9)
        self.assertAlmostEqual(s1["tempo_total"], 45.5)
        self.assertEqual(s1["rank_medio"], "S")
        self.assertEqual(s1["mascotes"], ["Mascote do Freddy"])

        self.assertFalse(s2["existe"])
        self.assertEqual(s2["percentual"], 0)
        self.assertEqual(s2["tempo_total"], 0.0)
        self.assertEqual(s2["rank_medio"], "-")
        self.assertEqual(s2["mascotes"], [])

        self.assertTrue(s3["existe"])
        self.assertEqual(s3["percentual"], 45)
        self.assertAlmostEqual(s3["tempo_total"], 120.0)
        self.assertIn(s3["rank_medio"], ("A", "B"))
        self.assertEqual(len(s3["mascotes"]), 2)

        self.assertTrue(save.apagar_save(slot=1))
        self.assertFalse(save.existe_save(slot=1))
        self.assertTrue(save.existe_save(slot=3))

    def test_03_migracao_nao_destrutiva_save_legado(self) -> None:
        """save.json legado é copiado para save_slot_1.json quando nenhum slot existe, sem apagar save.json."""
        legado = {
            "versao": 1,
            "fase_atual": 7,
            "fases_concluidas": [1, 2, 3, 4, 5, 6],
            "player": {"vida_max": 120, "ataque": 35, "fragmentos": 6, "itens": [], "mascotes": ["Mascote do Freddy"]},
            "configuracoes": {"screenshake": True, "tela_cheia": False},
            "conquistas": ["identidade_aprovada"],
            "ranks": {},
            "arcade": {},
        }
        with open(self.legacy_path, "w", encoding="utf-8") as f:
            json.dump(legado, f)

        resumos = save.listar_resumo_slots()
        self.assertTrue(resumos[0]["existe"])
        self.assertEqual(resumos[0]["fase_atual"], 7)
        self.assertTrue(os.path.isfile(self.legacy_path), "save.json legado deve ser preservado")
        self.assertTrue(os.path.isfile(os.path.join(self.tmpdir.name, "save_slot_1.json")))

        # Não deve sobrescrever slot 1 se algum slot já existir
        save.salvar_progresso(fase_atual=2, fases_concluidas=[1], player={}, slot=1)
        self.assertFalse(save.migrar_save_legado(diretorio=self.tmpdir.name))
        self.assertEqual(save.carregar_progresso(slot=1)["fase_atual"], 2)

    def test_04_keybinds_e_extras_mclovin_padrao_e_sanitizacao(self) -> None:
        """CONFIGURACOES_PADRAO inclui keybinds e extras_mclovin, com sanitização e persistência."""
        self.assertIn("keybinds", save.CONFIGURACOES_PADRAO)
        self.assertIn("extras_mclovin", save.CONFIGURACOES_PADRAO)
        self.assertEqual(
            set(save.CONFIGURACOES_PADRAO["extras_mclovin"].keys()),
            {"cabecao", "turbo", "espelho", "honolulu"},
        )
        self.assertTrue(all(v is False for v in save.CONFIGURACOES_PADRAO["extras_mclovin"].values()))

        cfg = save.carregar_configuracoes(slot=1)
        cfg["keybinds"]["atacar"] = "J"
        cfg["keybinds"]["desconhecida"] = "x"
        cfg["extras_mclovin"]["cabecao"] = 1
        cfg["extras_mclovin"]["honolulu"] = True
        self.assertTrue(save.salvar_configuracoes(cfg, slot=1))

        recarregada = save.carregar_configuracoes(slot=1)
        self.assertEqual(recarregada["keybinds"]["atacar"], "j")
        self.assertNotIn("desconhecida", recarregada["keybinds"])
        self.assertTrue(recarregada["extras_mclovin"]["cabecao"])
        self.assertTrue(recarregada["extras_mclovin"]["honolulu"])
        self.assertFalse(recarregada["extras_mclovin"]["turbo"])
        self.assertFalse(recarregada["extras_mclovin"]["espelho"])

    def test_05_chaves_i18n_pt_e_en_completas(self) -> None:
        """Todas as chaves Sprint 3 existem em PT-BR e EN-US."""
        chaves_obrigatorias = [
            "cfg_aba_controles",
            "cfg_controles_titulo",
            "cfg_controles_restaurar",
            "cfg_remap_atacar",
            "cfg_remap_dash",
            "cfg_remap_aguardando",
            "slots_titulo",
            "slots_carteira",
            "slots_vazio",
            "slots_progresso",
            "slots_tempo",
            "slots_rank_medio",
            "slots_mascotes",
            "dojo_titulo",
            "dojo_ultimo_hit",
            "dojo_dps",
            "dojo_combo",
            "extras_titulo",
            "extras_cabecao",
            "extras_turbo",
            "extras_espelho",
            "extras_honolulu",
            "conq_toast_titulo",
            "conq_galeria_titulo",
            "prompt_interagir",
            "prompt_portal",
            "prompt_dojo_bater",
        ]
        for chave in chaves_obrigatorias:
            self.assertIn(chave, idiomas.TEXTOS["pt"], f"Chave ausente em PT: {chave}")
            self.assertIn(chave, idiomas.TEXTOS["en"], f"Chave ausente em EN: {chave}")
            self.assertNotEqual(idiomas.TEXTOS["pt"][chave], "")
            self.assertNotEqual(idiomas.TEXTOS["en"][chave], "")

    def test_06_conquistas_bilingues(self) -> None:
        """Conquistas retornam títulos e descrições em PT-BR e EN-US e desenham toast sem erros."""
        c = conquistas.CATALOGO_CONQUISTAS["identidade_aprovada"]

        idiomas.definir_idioma("pt")
        self.assertEqual(c.titulo, "Identidade Aprovada")
        self.assertEqual(c.obter_titulo(), "Identidade Aprovada")
        self.assertIn("Fase 1", c.obter_descricao())

        idiomas.definir_idioma("en")
        self.assertEqual(c.titulo, "ID Approved")
        self.assertEqual(c.obter_titulo(), "ID Approved")
        self.assertIn("Stage 1", c.obter_descricao())

        ger = conquistas.GerenciadorConquistas()
        ger.desbloquear("identidade_aprovada")
        ger.atualizar()
        surf = pygame.Surface((640, 360))
        fonte = pygame.font.Font(None, 16)
        ger.desenhar_toast(surf, fonte, fonte)


if __name__ == "__main__":
    unittest.main()
