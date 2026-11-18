import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from efeitos import GerenciadorEfeitos, MarcaChao, OndaChoque
from enemy import Enemy
from main import Jogo
from player import Player
from ui import UI


class TestAAAHUDReativoEMarcasChaoFase04(unittest.TestCase):
    def test_marca_chao_ring_buffer_24_tipos_e_limpeza_fase(self) -> None:
        ef = GerenciadorEfeitos()
        tipos = ("cratera", "rachadura", "escoriacao")
        for i in range(30):
            ef.registrar_marca_chao(100 + i * 5, 180, tipo=tipos[i % 3], raio=12)

        self.assertEqual(len(ef.marcas_chao), 24, "Ring-buffer de marcas no piso deve respeitar limite 24.")
        self.assertAlmostEqual(ef.marcas_chao[0].x, 100 + 6 * 5)

        surf = pygame.Surface((640, 360))
        surf.fill((90, 95, 100))
        ef.desenhar_pegadas(surf)
        self.assertNotEqual(surf.get_at((round(ef.marcas_chao[0].x), 180))[:3], (90, 95, 100))

        ef.limpar_pegadas()
        self.assertEqual(len(ef.marcas_chao), 0)

    def test_gatilhos_combate_marcas_chao_supremo_pesado_e_wall_splat(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.timer_fala_fase = 0
        jogo.congelar_combate_intro = 0
        jogo.efeitos.marcas_chao.clear()

        # 1. Supremo deixa cratera
        jogo.player.energia_supremo = 100.0
        self.assertTrue(jogo.executar_supremo_jogador())
        self.assertEqual(jogo.efeitos.marcas_chao[-1].tipo, "cratera")

        # 2. Dash-Strike / golpe pesado deixa rachadura no chao ao acertar inimigo
        jogo.efeitos.resetar_hitstop()
        jogo.efeitos.marcas_chao.clear()
        jogo.player.olhando_direcao = (1, 0)
        jogo.player.iniciar_ataque(dash_strike=True)
        ini = Enemy(jogo.player.hitbox_ataque.centerx, jogo.player.hitbox_ataque.centery, vida=100, tipo="infectado")
        jogo.inimigos = [ini]
        jogo.atualizar()
        self.assertTrue(any(m.tipo == "rachadura" for m in jogo.efeitos.marcas_chao))

        # 3. Wall Splat deixa escoriacao direcional
        jogo.efeitos.resetar_hitstop()
        jogo.efeitos.marcas_chao.clear()
        ini.ativo = True
        ini.evento_wall_splat = {"x": 210.0, "y": 160.0, "nx": -1.0, "ny": 0.0, "dano": 14}
        jogo.atualizar()
        self.assertTrue(any(m.tipo == "escoriacao" for m in jogo.efeitos.marcas_chao))

        # 4. Troca de fase limpa marcas anteriores
        jogo.iniciar_fase(2)
        self.assertEqual(len(jogo.efeitos.marcas_chao), 0)

    def test_cursor_menu_interpolado_e_hud_reativo(self) -> None:
        ui = UI()
        surf = pygame.Surface((640, 360))
        self.assertAlmostEqual(ui._cursor_menu_y, 126.0)

        # Seleciona opcao 4 (alvo = 126 + 4*20 = 206): 1o frame interpola suavemente
        ui._desenhar_menu_hollow_knight(surf, tick=10, opcao_selecionada=4)
        self.assertGreater(ui._cursor_menu_y, 126.0)
        self.assertLess(ui._cursor_menu_y, 206.0)

        for t in range(11, 35):
            ui._desenhar_menu_hollow_knight(surf, tick=t, opcao_selecionada=4)
        self.assertAlmostEqual(ui._cursor_menu_y, 206.0, places=1)

        # Combo pop & HUD reativo nos dois estilos
        p = Player(100, 100)
        p.energia_supremo = 100.0
        p.hit_flash_timer = 6
        ui.estilo_hud = "minimalista"
        ui.desenhar_hud(surf, p, 1, "TLOU", combo=5, combo_timer=110)
        self.assertEqual(ui._ultimo_combo_hud, 5)
        self.assertEqual(ui._timer_pop_combo_hud, 8)

        ui.estilo_hud = "classico"
        ui.desenhar_hud(surf, p, 1, "TLOU", combo=6, combo_timer=110)
        self.assertEqual(ui._ultimo_combo_hud, 6)
        self.assertEqual(ui._timer_pop_combo_hud, 8)

    def test_zero_alocacao_surface_apos_warmup_fase04(self) -> None:
        surf = pygame.Surface((640, 360))
        ui = UI()
        p = Player(160, 160)
        p.energia_supremo = 100.0
        p.hit_flash_timer = 6
        p.timer_rosto_anim = 20

        onda = OndaChoque(200, 180, raio_max=60.0)
        marca = MarcaChao(200, 180, tipo="cratera", raio=16)
        btn_rect = pygame.Rect(40, 100, 180, 24)
        card_rect = pygame.Rect(380, 90, 210, 150)

        # Warm-up Frame 1
        onda.desenhar(surf)
        marca.desenhar(surf)
        ui._desenhar_botao_cyber_glass(surf, btn_rect, "JOGAR", selecionado=True, icone="espada", tick=10)
        ui._desenhar_cartao_fake_id(surf, card_rect, player=p, tick=10)
        ui._desenhar_hud_minimalista(surf, p, 1, "FASE 1", combo=6, combo_timer=120)
        ui._desenhar_hud_classico(surf, p, 1, "FASE 1", combo=6, combo_timer=120)

        # Frame 2 sem novas alocacoes pygame.Surface
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no hot loop!")):
            onda.desenhar(surf)
            marca.desenhar(surf)
            ui._desenhar_botao_cyber_glass(surf, btn_rect, "JOGAR", selecionado=True, icone="espada", tick=10)
            ui._desenhar_cartao_fake_id(surf, card_rect, player=p, tick=10)
            ui._desenhar_hud_minimalista(surf, p, 1, "FASE 1", combo=6, combo_timer=120)
            ui._desenhar_hud_classico(surf, p, 1, "FASE 1", combo=6, combo_timer=120)


if __name__ == "__main__":
    unittest.main()
