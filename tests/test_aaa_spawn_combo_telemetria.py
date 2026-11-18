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

    def test_telemetria_campanha_e_cartao_vitoria_fase11(self) -> None:
        from efeitos import ProjetilInimigo
        from main import ESTADO_VITORIA

        jogo = Jogo(escala=1)
        self.assertEqual(
            jogo.telemetria_campanha,
            {"perfect_dashes": 0, "deflects": 0, "wall_splats": 0, "dash_strikes": 0, "combo_maximo": 0},
        )
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0

        # 1. Combo máximo persiste mesmo se timer decair depois
        for _ in range(7):
            jogo._incrementar_combo()
        self.assertEqual(jogo.telemetria_campanha["combo_maximo"], 7)

        # 2. Deflect + Dash-Strike + Wall Splat + Perfect Dash
        jogo.player.x = 320.0
        jogo.player.y = 180.0
        jogo.player.rect.center = (320, 180)
        jogo.player.olhando_direcao = (1, 0)
        jogo.player.iniciar_dash(1.0, 0.0)
        jogo.player.iniciar_ataque(dash_strike=True, obstaculos=jogo.paredes)

        ini_perto = Enemy(346, 180, vida=100, tipo="infectado")
        ini_splat = Enemy(500, 180, vida=60, tipo="infectado")
        ini_splat.evento_wall_splat = {"x": 500.0, "y": 180.0, "nx": -1.0, "ny": 0.0, "dano": 15}
        jogo.inimigos = [ini_perto, ini_splat]
        jogo.projeteis_inimigos = [ProjetilInimigo(346.0, 180.0, -3.0, 0.0, dano=12)]

        orig_get_pressed = pygame.key.get_pressed
        try:
            pygame.key.get_pressed = lambda: defaultdict(bool)
            jogo.atualizar()
        finally:
            pygame.key.get_pressed = orig_get_pressed

        self.assertEqual(jogo.telemetria_campanha["perfect_dashes"], 1)
        self.assertEqual(jogo.telemetria_campanha["deflects"], 1)
        self.assertEqual(jogo.telemetria_campanha["dash_strikes"], 1)
        self.assertEqual(jogo.telemetria_campanha["wall_splats"], 1)
        self.assertGreaterEqual(jogo.telemetria_campanha["combo_maximo"], 9)

        # 3. Renderização da vitória na Fase 11 com histórico e telemetria
        jogo.fase_atual = 11
        jogo.level_data = {"id": 11, "nome": "Street Fighter", "recompensa": {"atributos": {}, "itens": [], "mascotes": []}}
        jogo.historico_ranks_run[1] = {"rank": "S", "tempo_segundos": 22.0, "pontos": 14000, "no_damage": True, "dano_sofrido": 0}
        jogo.historico_ranks_run[11] = {"rank": "A", "tempo_segundos": 34.0, "pontos": 11500, "no_damage": False, "dano_sofrido": 15}
        jogo.dados_rank_atual = jogo.historico_ranks_run[11]
        jogo.estado = ESTADO_VITORIA
        jogo.desenhar()
        self.assertEqual(jogo.tela_virtual.get_size(), (LARGURA, ALTURA))

        # 4. iniciar_nova_campanha zera a telemetria
        jogo.iniciar_nova_campanha()
        self.assertEqual(jogo.telemetria_campanha["perfect_dashes"], 0)
        self.assertEqual(jogo.telemetria_campanha["combo_maximo"], 0)


if __name__ == "__main__":
    unittest.main()
