"""
Testes TDD — Opção 2 CCGS (/team-narrative + /team-combat + /team-ui):
Diálogos & Intros de Chefe Pré-Combate, VS Splash Card e Campeões Alfa da Horda 3.
"""

import os
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
import codec
from ui import UI
from enemy import Enemy
from main import Jogo


class TestBossIntroECampeoesCCGS(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_catalogo_confrontos_campeoes_11_dimensoes(self) -> None:
        """Verifica se CONFRONTOS_CAMPEOES possui os 11 campeões com nome, subtítulo, sprite e diálogo duplo."""
        self.assertTrue(hasattr(codec, "CONFRONTOS_CAMPEOES"))
        self.assertEqual(len(codec.CONFRONTOS_CAMPEOES), 11)
        for fase_id in range(1, 12):
            self.assertIn(fase_id, codec.CONFRONTOS_CAMPEOES)
            dados = codec.CONFRONTOS_CAMPEOES[fase_id]
            self.assertTrue(dados.get("nome_campeao"))
            self.assertTrue(dados.get("subtitulo"))
            self.assertTrue(dados.get("sprite"))
            falas = dados.get("falas", [])
            self.assertGreaterEqual(len(falas), 2)
            self.assertTrue(falas[0].get("texto"))
            self.assertTrue(falas[1].get("texto"))

        self.assertTrue(hasattr(codec, "BARKS_FASE_CHEFE"))
        self.assertIn("quebra_escudo", codec.BARKS_FASE_CHEFE)
        self.assertIn("furia_50", codec.BARKS_FASE_CHEFE)

    def test_02_iniciar_confronto_campeao_e_barks_no_codec(self) -> None:
        """Verifica se GerenciadorCodec enfileira confrontos de campeão, renderiza retrato inimigo e dispara barks únicos."""
        gc = codec.GerenciadorCodec()
        ui = UI()
        surf = pygame.Surface((640, 360))

        for fase_id in (1, 4, 10, 11):
            gc.iniciar_confronto_campeao(fase_id)
            self.assertTrue(gc.ativo)
            self.assertIsNotNone(gc.mensagem_atual)
            gc.atualizar(5.0)
            gc.desenhar(surf, ui)

        # Bark único (não repete se disparado duas vezes na mesma luta)
        disparou_1 = gc.disparar_bark_chefe("quebra_escudo")
        self.assertTrue(disparou_1)
        disparou_2 = gc.disparar_bark_chefe("quebra_escudo")
        self.assertFalse(disparou_2)

    def test_03_promocao_campeao_alfa_horda_3_fases_1_a_10(self) -> None:
        """Verifica se a Horda 3 nas fases 1 a 10 promove um Campeão Alfa com aura, título e VS Splash."""
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(10)
        jogo.dialogo_fase_ativo = False

        # Avança para Horda 3
        jogo.horda_atual = 3
        jogo._spawna_horda(3)

        self.assertIsNotNone(jogo.campeao_horda)
        self.assertTrue(getattr(jogo.campeao_horda, "eh_campeao_alfa", False))
        self.assertTrue(getattr(jogo.campeao_horda, "nome_campeao", ""))
        self.assertTrue(getattr(jogo.campeao_horda, "subtitulo_campeao", ""))
        self.assertGreater(getattr(jogo, "vs_splash_timer", 0), 0)

        surf = pygame.Surface((640, 360))
        jogo.campeao_horda.desenhar(surf)

    def test_04_ui_desenhar_vs_campeao_e_boss_hud_universal(self) -> None:
        """Verifica se desenhar_vs_campeao e desenhar_boss_hud renderizam campeões de Horda 3 e Shadow McLovin."""
        ui = UI()
        surf = pygame.Surface((640, 360))

        # 1. Campeão Alfa da Fase 10 (Velociraptor / Carnotauro)
        camp = Enemy(320, 180, vida=160, vel=1.2, dano=25, tipo="velociraptor", sprite_path="assets/Personagens/Velociraptor - Fase 10.png")
        camp.eh_campeao_alfa = True
        camp.nome_campeao = "MATRIARCA RAPTOR"
        camp.subtitulo_campeao = "Predadora Alfa do Parque"
        camp.vida = 110

        ui.desenhar_vs_campeao(surf, camp, fase_id=10, timer=85, duracao_total=110, tick=20)
        ui.desenhar_boss_hud(surf, camp, tick=20)

        # 2. Chefe Final Fase 11 (Shadow McLovin) em Fúria (<50% HP)
        boss = Enemy(320, 180, vida=550, vel=1.25, dano=34, tipo="shadow_mclovin", sprite_path="assets/Personagens/Clone Sombrio - Fase 11.png")
        boss.nome_campeao = "SHADOW McLOVIN"
        boss.subtitulo_campeao = "O Falsificador Supremo"
        boss.vida = 200

        ui.desenhar_vs_campeao(surf, boss, fase_id=11, timer=90, duracao_total=120, tick=32)
        ui.desenhar_boss_hud(surf, boss, tick=32)

    def test_05_barks_dinamicos_shadow_mclovin_fase_11(self) -> None:
        """Verifica se quebrar o escudo ou reduzir HP <= 50% do Shadow McLovin aciona barks dinâmicos."""
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(11)
        jogo.dialogo_fase_ativo = False
        self.assertIsNotNone(jogo.chefe)

        # Derrota os clones da Horda 1 para quebrar o escudo ou reduz HP <= 50%
        jogo.chefe.escudo_boss_ativo = False
        jogo.chefe.vida = int(jogo.chefe.vida_max * 0.45)
        jogo.atualizar()

        self.assertIn("furia_50", jogo.gerenciador_codec.barks_disparados)


if __name__ == "__main__":
    unittest.main()
