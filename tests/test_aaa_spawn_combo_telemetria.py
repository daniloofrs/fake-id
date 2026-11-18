import os
import unittest
from collections import defaultdict
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from enemy import Enemy
from player import Player
from ui import UI, LARGURA, ALTURA
from audio import AudioManager
from main import Jogo


class TestAAASpawnComboTelemetria(unittest.TestCase):
    def test_inimigo_em_materializacao_nao_se_move_nem_causa_dano(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        # Spawna Horda 2 (com materialização dimensional ativada)
        jogo.inimigos.clear()
        jogo.horda_atual = 2
        jogo._spawna_horda(2)
        self.assertGreater(len(jogo.inimigos), 0)
        ini = jogo.inimigos[0]
        self.assertEqual(ini.timer_materializando, 22)

        # Posiciona exatamente sobre o jogador: não pode causar dano nem mover durante warp-in
        ini.pos_x = float(jogo.player.rect.centerx)
        ini.pos_y = float(jogo.player.rect.centery)
        ini.rect.center = jogo.player.rect.center
        self.assertFalse(ini.checar_colisao_jogador(jogo.player.rect))

        vida_antes = jogo.player.vida
        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool)
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertEqual(jogo.player.vida, vida_antes)
        self.assertEqual(ini.timer_materializando, 21)
        self.assertEqual(ini.rect.center, jogo.player.rect.center)

        # Preserva transição hurt mesmo durante materialização (contrato test_bloco_a)
        ini.tempo_hit = 3
        ini.atualizar(jogo.player.rect, [])
        self.assertEqual(ini.animador.estado_atual, "hurt")

    def test_audio_combo_milestone_e_marcos_em_jogo(self) -> None:
        audio = AudioManager()
        if audio.disponivel:
            self.assertIn("combo_milestone", audio.obter_nomes_sons())

        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.efeitos.numeros_dano.clear()

        textos_gerados: list[str] = []
        for _ in range(25):
            jogo._incrementar_combo()
        for nd in jogo.efeitos.numeros_dano:
            if nd.texto_custom:
                textos_gerados.append(nd.texto_custom)

        self.assertIn("5x RADICAL!", textos_gerados)
        self.assertIn("10x SUPERBAD!", textos_gerados)
        self.assertIn("NOTA 10 DO RAVEL!", textos_gerados)
        self.assertIn("25x McLOVIN SUPREME!", textos_gerados)

    def test_vinheta_critica_reusa_surface_cacheada(self) -> None:
        ui = UI()
        surf = pygame.Surface((LARGURA, ALTURA))
        p = Player(100, 100)
        p.vida_max = 100
        p.vida = 25  # 25% <= 30%

        # Warm-up no primeiro frame
        ui.desenhar_vinheta_critica(surf, p, tick=10)
        self.assertIsNotNone(ui._surf_vinheta_critica)
        surf_ref = ui._surf_vinheta_critica

        # Quadros subsequentes não podem alocar nova pygame.Surface
        with patch("pygame.Surface", side_effect=AssertionError("Vinheta alocou Surface no hot loop!")):
            ui.desenhar_vinheta_critica(surf, p, tick=11)
            ui.desenhar_vinheta_critica(surf, p, tick=25)
        self.assertIs(ui._surf_vinheta_critica, surf_ref)


if __name__ == "__main__":
    unittest.main()
