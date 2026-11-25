"""
tests/test_s3_narrative.py — Testes Sprint 3 (Stage 3A):
- cameos_fundo e desafio_estilo declarativos + pureza AST nas 11 fases (levels/level_01..11.py)
- Escolhas rápidas [1]/[2] (5s) e suporte bilíngue PT-BR/EN-US em codec.py
- Suporte bilíngue PT-BR/EN-US nas fichas/descrições de codice.py
"""

import ast
import importlib
import os
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import codec
import codice
import idiomas
from ui import UI


class TestS3NarrativeLevels(unittest.TestCase):
    def test_11_fases_possuem_cameos_fundo_e_desafio_estilo_validos(self) -> None:
        for num in range(1, 12):
            mod = importlib.import_module(f"levels.level_{num:02d}")
            data = mod.LEVEL_DATA

            # Preservação S2
            self.assertIs(data.get("portal_entrada"), True, f"Fase {num} perdeu portal_entrada")
            self.assertIsInstance(data.get("evento_climax"), dict, f"Fase {num} perdeu evento_climax")
            self.assertIsInstance(data.get("recompensa"), dict, f"Fase {num} perdeu recompensa")

            # cameos_fundo fora de colisão e dentro de 320x180
            cameos = data.get("cameos_fundo")
            self.assertIsInstance(cameos, list, f"Fase {num} deve ter cameos_fundo list")
            self.assertGreaterEqual(len(cameos), 1, f"Fase {num} deve ter ao menos 1 cameo de fundo")
            for cameo in cameos:
                self.assertIsInstance(cameo, dict)
                self.assertIs(cameo.get("colisao"), False, f"Cameo em fase {num} deve ter colisao=False")
                self.assertTrue(0 <= cameo["x"] < 320)
                self.assertTrue(0 <= cameo["y"] < 180)
                self.assertGreater(cameo["largura"], 0)
                self.assertGreater(cameo["altura"], 0)
                self.assertEqual(len(cameo["cor"]), 3)
                self.assertTrue(len(cameo.get("id", "")) > 0)

            # desafio_estilo
            desafio = data.get("desafio_estilo")
            self.assertIsInstance(desafio, dict, f"Fase {num} deve ter desafio_estilo dict")
            self.assertIn(desafio.get("tipo"), {"combo_minimo", "sem_dash", "sem_uso_supremo", "tempo_alvo"})
            self.assertGreaterEqual(desafio.get("bonus_pts", 0), 500)
            self.assertTrue(len(desafio.get("titulo_pt", "")) > 0)
            self.assertTrue(len(desafio.get("titulo_en", "")) > 0)

    def test_11_fases_mantem_pureza_ast_sem_logica_executavel(self) -> None:
        nos_proibidos = (
            ast.FunctionDef,
            ast.AsyncFunctionDef,
            ast.ClassDef,
            ast.For,
            ast.AsyncFor,
            ast.While,
            ast.If,
            ast.Import,
            ast.ImportFrom,
            ast.Lambda,
            ast.ListComp,
            ast.DictComp,
            ast.SetComp,
            ast.GeneratorExp,
        )
        raiz = Path(__file__).resolve().parent.parent / "levels"
        for num in range(1, 12):
            caminho = raiz / f"level_{num:02d}.py"
            tree = ast.parse(caminho.read_text(encoding="utf-8"), filename=str(caminho))
            for node in ast.walk(tree):
                self.assertNotIsInstance(
                    node,
                    nos_proibidos,
                    f"Lógica executável proibida ({type(node).__name__}) em {caminho.name}",
                )


class TestS3NarrativeCodec(unittest.TestCase):
    def setUp(self) -> None:
        idiomas.definir_idioma("pt")
        self.gc = codec.GerenciadorCodec()
        self.ui = UI()
        self.surface = pygame.Surface((640, 360))

    def tearDown(self) -> None:
        idiomas.definir_idioma("pt")

    def test_nos_chave_conversas_dimensoes_possuem_escolhas_e_i18n(self) -> None:
        nos_com_escolha = [1, 2, 4, 6, 8, 10, 11]
        for fase_id in range(1, 12):
            falas = codec.CONVERSAS_DIMENSOES[fase_id]
            self.assertGreaterEqual(len(falas), 2)
            for fala in falas:
                self.assertTrue(len(fala.get("texto", "")) > 0)
                self.assertTrue(len(fala.get("texto_en", "")) > 0, f"Falta texto_en na fase {fase_id}")

        for fase_id in nos_com_escolha:
            fala_escolha = codec.CONVERSAS_DIMENSOES[fase_id][-1]
            self.assertEqual(fala_escolha.get("tempo_escolha_frames"), 300)
            opcoes = fala_escolha.get("opcoes")
            self.assertIsInstance(opcoes, list)
            self.assertEqual(len(opcoes), 2)
            self.assertEqual([op["tecla"] for op in opcoes], ["1", "2"])
            for op in opcoes:
                self.assertTrue(len(op.get("label", "")) > 0)
                self.assertTrue(len(op.get("label_en", "")) > 0)
                resp = op.get("resposta")
                self.assertIsInstance(resp, dict)
                self.assertTrue(len(resp.get("texto", "")) > 0)
                self.assertTrue(len(resp.get("texto_en", "")) > 0)

    def test_escolher_opcao_1_e_2_dispara_resposta_comica(self) -> None:
        for tecla in (1, "2"):
            self.gc.iniciar_conversa_dupla(1)
            self.gc.avancar_ou_fechar()  # completa fala 1
            self.gc.avancar_ou_fechar()  # vai para fala 2 com opções [1]/[2]
            self.assertEqual(len(self.gc.opcoes_ativas), 2)
            self.assertEqual(self.gc.timer_escolha, 300)

            escolheu = self.gc.escolher_opcao(tecla)
            self.assertTrue(escolheu)
            self.assertEqual(len(self.gc.opcoes_ativas), 0)
            self.assertTrue(self.gc.ativo)
            self.assertIsNotNone(self.gc.mensagem_atual)

    def test_timeout_5s_expira_opcoes_sem_travar_codec(self) -> None:
        self.gc.iniciar_conversa_dupla(2)
        self.gc.avancar_ou_fechar()
        self.gc.avancar_ou_fechar()
        self.assertEqual(len(self.gc.opcoes_ativas), 2)
        for _ in range(300):
            self.gc.atualizar()
        self.assertEqual(len(self.gc.opcoes_ativas), 0)
        self.assertFalse(self.gc.escolher_opcao(1))

    def test_renderizacao_bilingue_codec_pt_e_en(self) -> None:
        for lang in ("pt", "en"):
            idiomas.definir_idioma(lang)
            self.gc.iniciar_conversa_dupla(1)
            self.gc.avancar_ou_fechar()
            self.gc.avancar_ou_fechar()
            self.gc.desenhar(self.surface, self.ui)
            self.assertEqual(self.gc.obter_rect(), pygame.Rect(12, 286, 280, 46))


class TestS3NarrativeCodice(unittest.TestCase):
    def tearDown(self) -> None:
        idiomas.definir_idioma("pt")

    def test_bestiario_dimensoes_e_arsenal_possuem_traducao_en(self) -> None:
        for inimigo in codice.BESTIARIO:
            self.assertTrue(len(inimigo.nome_en.strip()) > 0)
            self.assertTrue(len(inimigo.universo_en.strip()) > 0)
            self.assertTrue(len(inimigo.descricao_en.strip()) > 0)
            self.assertTrue(len(inimigo.comentario_mclovin_en.strip()) > 0)

        for dim in codice.DIMENSOES:
            self.assertTrue(len(dim.nome_en.strip()) > 0)
            self.assertTrue(len(dim.universo_en.strip()) > 0)
            self.assertTrue(len(dim.perigo_principal_en.strip()) > 0)
            self.assertTrue(len(dim.fragmento_en.strip()) > 0)
            self.assertTrue(len(dim.lore_en.strip()) > 0)

        for item in codice.ARSENAL_E_MASCOTES:
            self.assertTrue(len(item.nome_en.strip()) > 0)
            self.assertTrue(len(item.categoria_en.strip()) > 0)
            self.assertTrue(len(item.origem_en.strip()) > 0)
            self.assertTrue(len(item.efeito_passivo_en.strip()) > 0)
            self.assertTrue(len(item.lore_en.strip()) > 0)

    def test_helpers_bilingues_codice_alternam_pt_e_en(self) -> None:
        idiomas.definir_idioma("pt")
        ficha_pt = codice.obter_ficha_localizada(codice.BESTIARIO[0])
        self.assertEqual(ficha_pt["nome"], "Infectado Cordyceps")

        idiomas.definir_idioma("en")
        ficha_en = codice.obter_ficha_localizada(codice.BESTIARIO[0])
        self.assertEqual(ficha_en["nome"], "Cordyceps Infected")

        dim_en = codice.obter_texto_localizado(codice.DIMENSOES[0], "nome")
        self.assertEqual(dim_en, "Quarantine Zone")

        item_en = codice.obter_texto_localizado(codice.ARSENAL_E_MASCOTES[0], "nome")
        self.assertEqual(item_en, "Blade of Chaos")


if __name__ == "__main__":
    unittest.main()
