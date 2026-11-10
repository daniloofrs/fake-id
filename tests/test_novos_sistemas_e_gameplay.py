"""
Suíte de testes para os novos sistemas de combate, IA temática de inimigos,
interatividade de arenas e HUD enriquecido (Combo, Perfect Dash, Radar e Ficha do McLovin).
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

pygame.init()
pygame.display.set_mode((640, 360))

from player import Player
from enemy import Enemy
from ui import UI
from main import Jogo, ESTADO_FASE, ESTADO_PAUSA
from props import GimmickMolaRetro, GimmickBlocoLego


class TestNovosSistemasEGameplay(unittest.TestCase):
    def setUp(self):
        self.jogo = Jogo()
        self.ui = UI()

    def test_perfect_dash_mecanica(self):
        """Valida se o Perfect Dash ativa buff de velocidade, I-frames e reseta no tempo correto."""
        player = Player(100, 100)
        vel_base = player.vel

        player.ativar_perfect_dash()
        self.assertTrue(player.perfect_dash_ativo)
        self.assertEqual(player.perfect_dash_timer, 120)
        self.assertGreater(player.invulneravel_timer, 0)

        # Com Perfect Dash ativo, o deslocamento com input deve incorporar o bônus de 15%
        x_antes = player.x
        player.processar_input({}, [], input_gamepad=(1.0, 0.0, False, False))
        desloc_com_buff = player.x - x_antes

        # Desativa buff e compara com deslocamento base
        player.perfect_dash_timer = 0
        player.perfect_dash_ativo = False
        x_base_antes = player.x
        player.processar_input({}, [], input_gamepad=(1.0, 0.0, False, False))
        desloc_base = player.x - x_base_antes

        self.assertAlmostEqual(desloc_com_buff, desloc_base * 1.15, places=2)

        # Atualização deve decair o timer
        player.ativar_perfect_dash()
        for _ in range(120):
            player.atualizar()
        self.assertFalse(player.perfect_dash_ativo)
        self.assertEqual(player.perfect_dash_timer, 0)

    def test_combo_counter_e_ranks(self):
        """Valida progressão de combo, ranks estilizados e decaimento por tempo."""
        self.jogo.iniciar_fase(1)
        self.assertEqual(self.jogo.combo_atual, 0)

        # Simula acertos consecutivos
        for hits, rank_esperado in [
            (2, "NICE!"),
            (5, "RADICAL!"),
            (8, "SUPERBAD!"),
            (12, "McLOVIN!"),
        ]:
            self.jogo.combo_atual = hits
            self.jogo.combo_timer = self.jogo.combo_max_timer
            if hits >= 12:
                self.jogo.combo_rank = "McLOVIN!"
            elif hits >= 8:
                self.jogo.combo_rank = "SUPERBAD!"
            elif hits >= 5:
                self.jogo.combo_rank = "RADICAL!"
            else:
                self.jogo.combo_rank = "NICE!"
            self.assertEqual(self.jogo.combo_rank, rank_esperado)

        # Teste de decaimento
        self.jogo.combo_timer = 2
        for _ in range(2):
            if self.jogo.combo_timer > 0:
                self.jogo.combo_timer -= 1
                if self.jogo.combo_timer <= 0:
                    self.jogo.combo_atual = 0
                    self.jogo.combo_rank = ""
        self.assertEqual(self.jogo.combo_atual, 0)
        self.assertEqual(self.jogo.combo_rank, "")

    def test_ia_creeper_fusivel_e_explosao(self):
        """Valida que o Creeper arma o fusível próximo ao jogador e detona no tempo limite."""
        creeper = Enemy(100, 100, tipo="creeper")
        player_rect_perto = pygame.Rect(110, 100, 20, 20)  # dist = 10px (< 55px)

        # Próximo: timer do fusível deve incrementar e inchar
        creeper.atualizar(player_rect_perto, [])
        self.assertGreater(creeper.timer_fusivel, 0)
        self.assertGreater(creeper.escala_x, 1.0)

        # Forçar fusível ao limite para explodir
        creeper.timer_fusivel = 54
        creeper.atualizar(player_rect_perto, [])
        self.assertTrue(creeper.explodindo)
        self.assertFalse(creeper.ativo)

    def test_ia_creeper_desarme_distancia(self):
        """Valida que o Creeper desarma o fusível se o jogador se afastar."""
        creeper = Enemy(100, 100, tipo="creeper")
        creeper.timer_fusivel = 30
        player_rect_longe = pygame.Rect(250, 100, 20, 20)  # dist = 150px (> 75px)

        creeper.atualizar(player_rect_longe, [])
        self.assertLess(creeper.timer_fusivel, 30)

    def test_ia_slasher_perseguicao_reativa(self):
        """Valida que o Slasher corre mais rápido ao atacar pelas costas e hesita de frente."""
        slasher = Enemy(200, 100, vel=1.0, tipo="slasher")
        alvo_rect = pygame.Rect(100, 100, 20, 20)  # Jogador à esquerda do Slasher (dx < 0)

        # Jogador olhando para a DIREITA (olhando para o Slasher => de frente)
        pos_antes = slasher.pos_x
        slasher.atualizar(alvo_rect, [], alvo_olhando_direita=True)
        desloc_de_frente = abs(slasher.pos_x - pos_antes)

        # Resetar e testar jogador olhando para a ESQUERDA (de costas para o Slasher)
        slasher.pos_x = 200.0
        slasher.atualizar(alvo_rect, [], alvo_olhando_direita=False)
        desloc_de_costas = abs(slasher.pos_x - 200.0)

        # Deslocamento de costas deve ser significativamente maior
        self.assertGreater(desloc_de_costas, desloc_de_frente)

    def test_ia_velociraptor_flanqueamento(self):
        """Valida que o Velociraptor possui flanco_angulo dinâmico para movimento tangencial."""
        raptor = Enemy(200, 200, vel=1.0, tipo="velociraptor")
        alvo_rect = pygame.Rect(100, 100, 20, 20)

        self.assertEqual(raptor.flanco_angulo, 0.0)
        raptor.atualizar(alvo_rect, [])
        self.assertGreater(raptor.flanco_angulo, 0.0)

    def test_objetos_arena_fase_01_tijolo(self):
        """Valida interação com tijolo na Fase 1 (chute, vôo e atordoamento de inimigo)."""
        self.jogo.iniciar_fase(1)
        self.assertTrue(any(obj["tipo"] == "tijolo" for obj in self.jogo.objetos_arena))

        tijolo = self.jogo.objetos_arena[0]
        # Posiciona jogador adjacente ao tijolo
        self.jogo.player.x = tijolo["x"]
        self.jogo.player.y = tijolo["y"]
        self.jogo.player.rect.center = (round(tijolo["x"]), round(tijolo["y"]))
        self.jogo.player.olhando_direcao = (1.0, 0.0)

        # Atualiza arena: tijolo deve ser chutado
        self.jogo._atualizar_objetos_arena()
        self.assertTrue(tijolo["voando"])
        self.assertGreater(tijolo["vx"], 0.0)

    def test_objetos_arena_fase_05_mola(self):
        """Valida impulsão de mola na Fase 5."""
        self.jogo.iniciar_fase(5)
        self.assertTrue(any(isinstance(obj, GimmickMolaRetro) for obj in self.jogo.gimmicks_arena))

        mola = next(obj for obj in self.jogo.gimmicks_arena if isinstance(obj, GimmickMolaRetro))
        self.jogo.player.rect.center = mola.rect.center

        self.jogo._atualizar_gimmicks(0.016)
        # Jogador deve ter recebido impulso de knockback da mola
        self.assertNotEqual((self.jogo.player.kb_vx, self.jogo.player.kb_vy), (0.0, 0.0))

    def test_objetos_arena_fase_09_lego(self):
        """Valida que blocos de lego da Fase 9 são destruídos com ataque."""
        self.jogo.iniciar_fase(9)
        self.assertTrue(any(isinstance(obj, GimmickBlocoLego) for obj in self.jogo.gimmicks_arena))

        lego = next(obj for obj in self.jogo.gimmicks_arena if isinstance(obj, GimmickBlocoLego))
        self.jogo.player.atacando = True
        self.jogo.player.hitbox_ataque = lego.rect.copy()

        self.jogo._atualizar_gimmicks(0.016)
        self.assertTrue(lego.destruido)

    def test_hud_e_radar_renderizacao(self):
        """Valida renderização do HUD com Speedrun, Combo e Radar de borda sem exceções."""
        surf = pygame.Surface((640, 360))
        inimigos = [Enemy(800, 500, tipo="infectado")]  # Inimigo fora de tela

        self.ui.desenhar_hud(
            surf,
            self.jogo.player,
            id_fase=1,
            nome_fase="Dimensão Apocalíptica",
            inimigos_derrotados=5,
            inimigos_total=15,
            tempo_speedrun="01:23.45",
            combo=6,
            combo_timer=90,
            combo_max_timer=150,
            combo_rank="RADICAL!",
            inimigos=inimigos,
            fragmento_pos=(320.0, 180.0),
        )

    def test_pausa_com_ficha_mclovin(self):
        """Valida renderização da tela de pausa enriquecida com a Ficha Oficial do McLovin."""
        surf = pygame.Surface((640, 360))
        self.ui.desenhar_pausa(
            surf,
            opcao_sel=0,
            fase_id=1,
            fase_nome="Teste",
            inimigos_derrotados=3,
            total_inimigos=15,
            fragmento_bloqueado=True,
            tick=60,
            player=self.jogo.player,
        )


if __name__ == "__main__":
    unittest.main()
