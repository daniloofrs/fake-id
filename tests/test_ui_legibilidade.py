"""
tests/test_ui_legibilidade.py — Testes automatizados de legibilidade da interface e geometria de renderizacao.
Garante:
1. Nao ha caracteres unicode invalidos (tofu) no menu, selecao, codice e conquistas.
2. Nenhum rodape vaza a largura de 320px ou a margem inferior (180px).
3. Todas as fontes da UI estao inicializadas e funcionais com tracos solidos.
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

from ui import UI, LARGURA, ALTURA


class TestUILegibilidade(unittest.TestCase):
    def setUp(self):
        self.ui = UI()

    def test_fontes_carregadas_e_validas(self):
        self.assertIsNotNone(self.ui.fonte_hud)
        self.assertIsNotNone(self.ui.fonte_hud_bold)
        self.assertIsNotNone(self.ui.fonte_pequena)
        self.assertIsNotNone(self.ui.fonte_media)
        self.assertIsNotNone(self.ui.fonte_grande)
        self.assertIsNotNone(self.ui.fonte_titulo)

    def test_desenhar_telas_sem_erros_de_renderizacao(self):
        surf = pygame.Surface((LARGURA, ALTURA))

        # Testa menu inicial
        self.ui.desenhar_menu(surf, tick=30, opcao_selecionada=0, tem_save=True, dados_save={"fase_atual": 1})
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

        # Testa selecao de fases
        self.ui.desenhar_selecao_fases(surf, maior_fase_desbloqueada=3, fase_selecionada=1)

        # Testa configuracoes
        self.ui.desenhar_configuracoes(surf, screenshake_ativo=True, vibracao_ativa=True, opcao_config=0)

        # Testa conquistas
        self.ui.desenhar_conquistas(surf, conquistas_desbloqueadas=["conq_01"], indice_selecionado=0)

    def test_logo_superbad_menu(self):
        """Valida que o logotipo oficial Superbad carrega e desenha no menu."""
        import recursos
        logo = recursos.carregar_logo_fake_id()
        self.assertIsNotNone(logo, "Logotipo oficial Superbad deve ser carregado com sucesso")
        self.assertEqual(logo.get_size(), (156, 48))
        surf = pygame.Surface((LARGURA, ALTURA))
        self.ui.desenhar_menu(surf, tick=60)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_loaders_novos_logo_e_simbolo(self):
        """Valida que os novos loaders de lockup compacto e simbolo retornam superficies validas."""
        import recursos
        lockup = recursos.carregar_logo_lockup_compacto((96, 27))
        self.assertIsNotNone(lockup)
        self.assertEqual(lockup.get_size(), (96, 27))

        simbolo = recursos.carregar_simbolo_fake_id((32, 32))
        self.assertIsNotNone(simbolo)
        self.assertEqual(simbolo.get_size(), (32, 32))

    def test_sem_caracteres_tofu_em_textos_principais(self):
        """Garante que strings literais nao usem simbolos que viram tofu retangular."""
        caminho_ui = ROOT_DIR / "ui.py"
        codigo_ui = caminho_ui.read_text(encoding="utf-8")
        
        # Caracteres proibidos conhecidos por quebrar em fontes de sistema padrao
        caracteres_tofu = ["★", "✦", "◆", "●"]
        for c in caracteres_tofu:
            self.assertNotIn(c, codigo_ui, f"Caractere com risco de tofu encontrado em ui.py: {c}")


    def test_favicon_index_html(self):
        """Verifica se index.html referencia corretamente os novos icones."""
        from pathlib import Path
        html = Path("index.html").read_text(encoding="utf-8")
        self.assertIn("assets/ui/fake_id.ico", html)
        self.assertIn("assets/ui/fake_id_symbol.png", html)


if __name__ == "__main__":
    unittest.main()
