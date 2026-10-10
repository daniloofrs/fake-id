"""
tests/test_bloco_c.py — Bateria de Testes para o Bloco C (Fases 6 e 7 do Plano Mestre):
1. Códice Multiversal (codice.py: Bestiário, Dimensões e Arsenal & Mascotes).
2. Sistema de Conquistas 8-Bit (conquistas.py: Catálogo, Toasts retrô e Gatilhos).
3. Persistência atômica de Conquistas (save.py).
4. Renderização gráfica das novas telas de UI (ui.py: Códice e Conquistas).
5. Navegação e Estados no loop de jogo (main.py: ESTADO_CODICE e ESTADO_CONQUISTAS).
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

import codice
import conquistas
import save
from ui import UI
from main import (
    Jogo,
    ESTADO_MENU,
    ESTADO_CODICE,
    ESTADO_CONQUISTAS,
    ESTADO_FASE,
)
from player import Player


class TestBlocoC(unittest.TestCase):
    def setUp(self):
        self.tela = pygame.Surface((320, 180))
        self.ui = UI()

    def test_codice_banco_de_dados(self):
        # Validação do Bestiário
        self.assertEqual(len(codice.BESTIARIO), 11)
        tipos_bestiario = {e.tipo for e in codice.BESTIARIO}
        self.assertIn("infectado", tipos_bestiario)
        self.assertIn("shadow_mclovin", tipos_bestiario)

        # Validação das 11 Dimensões
        self.assertEqual(len(codice.DIMENSOES), 11)
        for i, dim in enumerate(codice.DIMENSOES, start=1):
            self.assertEqual(dim.numero, i)
            self.assertTrue(len(dim.nome) > 0)
            self.assertTrue(len(dim.lore) > 0)

        # Validação do Arsenal & Mascotes
        self.assertEqual(len(codice.ARSENAL_E_MASCOTES), 7)
        nomes_itens = {item.nome for item in codice.ARSENAL_E_MASCOTES}
        self.assertIn("Lâmina do Caos", nomes_itens)
        self.assertIn("Picareta de Diamante", nomes_itens)
        self.assertIn("Teia do Homem-Aranha", nomes_itens)
        self.assertIn("Mascote do Freddy", nomes_itens)
        self.assertIn("Mascote do Tails", nomes_itens)
        self.assertIn("Mascote do Woody", nomes_itens)
        self.assertIn("Mascote Mini Dino", nomes_itens)

    def test_sistema_conquistas_e_toasts(self):
        mgr = conquistas.GerenciadorConquistas()
        self.assertEqual(len(mgr.obter_desbloqueadas()), 0)

        # Desbloqueio de nova conquista
        ok = mgr.desbloquear("identidade_aprovada")
        self.assertTrue(ok)
        self.assertTrue(mgr.esta_desbloqueada("identidade_aprovada"))
        self.assertTrue(mgr.som_pendente)
        self.assertEqual(len(mgr.fila_toasts), 1)

        # Idempotência: desbloquear novamente deve retornar False sem duplicar
        ok_repetido = mgr.desbloquear("identidade_aprovada")
        self.assertFalse(ok_repetido)
        self.assertEqual(len(mgr.fila_toasts), 1)

        # Ciclo de vida do Toast
        mgr.atualizar()
        self.assertIsNotNone(mgr.toast_ativo)
        toast = mgr.toast_ativo

        # Renderização do Toast
        mgr.desenhar_toast(self.tela, self.ui.fonte_hud, self.ui.fonte_hud_bold)
        self.assertEqual(self.tela.get_size(), (320, 180))

        # Atualização até expirar
        for _ in range(toast.DURACAO_TOTAL_FRAMES + 5):
            mgr.atualizar()
        self.assertIsNone(mgr.toast_ativo)

    def test_persistencia_conquistas_save(self):
        p = Player(40, 90)
        conqs = ["identidade_aprovada", "esquiva_havaiana"]
        cfg = {"screenshake": True, "tela_cheia": False, "vibracao": True}

        save.salvar_progresso(2, {1}, p, configuracoes=cfg, conquistas=conqs)
        carregado = save.carregar_progresso()
        self.assertIsNotNone(carregado)
        self.assertIn("conquistas", carregado)
        self.assertEqual(carregado["conquistas"], sorted(conqs))

        # Teste de preservação quando conquistas=None
        save.salvar_progresso(3, {1, 2}, p, configuracoes=cfg, conquistas=None)
        carregado_preservado = save.carregar_progresso()
        self.assertEqual(carregado_preservado["conquistas"], sorted(conqs))

    def test_renderizacao_ui_codice_todas_abas(self):
        # Aba 0: Inimigos (progresso fase 3: itens 1-3 desbloqueados, demais bloqueados)
        self.ui.desenhar_codice(self.tela, aba_atual=0, indice_selecionado=0, maior_fase_desbloqueada=3)
        self.ui.desenhar_codice(self.tela, aba_atual=0, indice_selecionado=6, maior_fase_desbloqueada=3)

        # Aba 1: Dimensões
        self.ui.desenhar_codice(self.tela, aba_atual=1, indice_selecionado=1, maior_fase_desbloqueada=5)
        self.ui.desenhar_codice(self.tela, aba_atual=1, indice_selecionado=8, maior_fase_desbloqueada=5)

        # Aba 2: Arsenal & Mascotes
        self.ui.desenhar_codice(self.tela, aba_atual=2, indice_selecionado=2, maior_fase_desbloqueada=4)
        self.ui.desenhar_codice(self.tela, aba_atual=2, indice_selecionado=5, maior_fase_desbloqueada=4)

        self.assertEqual(self.tela.get_size(), (320, 180))

    def test_renderizacao_ui_conquistas(self):
        # Galeria vazia
        self.ui.desenhar_conquistas(self.tela, conquistas_desbloqueadas=[], indice_selecionado=0)

        # Galeria parcial
        self.ui.desenhar_conquistas(
            self.tela,
            conquistas_desbloqueadas=["identidade_aprovada", "arquiteto_destrutivo"],
            indice_selecionado=3,
        )

        # Galeria completa
        todas = list(conquistas.CATALOGO_CONQUISTAS.keys())
        self.ui.desenhar_conquistas(self.tela, conquistas_desbloqueadas=todas, indice_selecionado=7)

        self.assertEqual(self.tela.get_size(), (320, 180))

    def test_jogo_navegacao_menu_7_opcoes(self):
        jogo = Jogo()
        self.assertEqual(jogo.estado, ESTADO_MENU)

        # Opção 3: Códice Multiversal
        jogo.menu_opcao = 3
        tecla_enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN)
        pygame.event.post(tecla_enter)
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_CODICE)

        # Voltar ao menu com ESC
        tecla_esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        pygame.event.post(tecla_esc)
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_MENU)

        # Opção 4: Conquistas
        jogo.menu_opcao = 4
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN))
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_CONQUISTAS)

        # Voltar ao menu com ESC
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE))
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_MENU)

    def test_gatilhos_de_conquistas_em_fase(self):
        jogo = Jogo()
        jogo.iniciar_fase(1)
        self.assertEqual(jogo.dano_sofrido_fase_atual, 0)

        # Simula vitória na Fase 1 sem sofrer dano
        jogo.fragmento_rect = pygame.Rect(jogo.player.x, jogo.player.y, 10, 10)
        jogo.atualizar()

        # Deve ter desbloqueado "identidade_aprovada" e "esquiva_havaiana"
        self.assertTrue(jogo.conquistas.esta_desbloqueada("identidade_aprovada"))
        self.assertTrue(jogo.conquistas.esta_desbloqueada("esquiva_havaiana"))


if __name__ == "__main__":
    unittest.main()
