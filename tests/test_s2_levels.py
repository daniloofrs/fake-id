import ast
import importlib
import os
import unittest
from pathlib import Path
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from efeitos import GerenciadorEfeitos, MAX_PEGADAS


class TestS2Levels(unittest.TestCase):
    def test_11_fases_possuem_portal_entrada_e_evento_climax(self) -> None:
        tipos_vistos: set[str] = set()
        for num in range(1, 12):
            mod = importlib.import_module(f"levels.level_{num:02d}")
            data = mod.LEVEL_DATA
            self.assertIs(data.get("portal_entrada"), True, f"Fase {num} deve ter portal_entrada=True")
            evento = data.get("evento_climax")
            self.assertIsInstance(evento, dict, f"Fase {num} deve ter evento_climax dict")
            self.assertIsInstance(evento.get("tipo"), str)
            self.assertTrue(len(evento["tipo"]) > 0)
            self.assertNotIn(evento["tipo"], tipos_vistos, f"Tipo duplicado na fase {num}")
            tipos_vistos.add(evento["tipo"])
            self.assertIsInstance(evento.get("intensidade"), int)
            self.assertIsInstance(evento.get("duracao"), int)
            self.assertIsInstance(evento.get("dano"), int)
            cor = evento.get("cor")
            self.assertIsInstance(cor, tuple)
            self.assertEqual(len(cor), 3)

    def test_11_fases_sao_dados_puros_sem_logica_executavel(self) -> None:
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

    def test_ring_buffer_pegadas_max_48_zero_alloc(self) -> None:
        self.assertEqual(MAX_PEGADAS, 48)
        ef = GerenciadorEfeitos()
        self.assertEqual(len(ef._pegadas_pool), MAX_PEGADAS)
        self.assertEqual(len(ef.pegadas), 0)

        ids_iniciais = [id(p) for p in ef._pegadas_pool]

        # Adiciona 60 pegadas (> MAX_PEGADAS) para validar sobrescrita circular
        for i in range(60):
            formato = ("retangulo", "circular", "garra", "bloco")[i % 4]
            ef.adicionar_pegada(10 + i, 20 + i, cor=(120, 200, 255), formato=formato)

        self.assertEqual(len(ef._pegadas_pool), MAX_PEGADAS)
        self.assertEqual([id(p) for p in ef._pegadas_pool], ids_iniciais)
        self.assertEqual(len(ef.pegadas), MAX_PEGADAS)

        tela = pygame.Surface((640, 360))
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface proibida!")):
            ef.desenhar_pegadas(tela)

        ef.limpar_pegadas()
        self.assertEqual(len(ef.pegadas), 0)
        self.assertEqual([id(p) for p in ef._pegadas_pool], ids_iniciais)


if __name__ == "__main__":
    unittest.main()
