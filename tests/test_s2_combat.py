import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from player import Player
from enemy import Enemy


class TestS2Combat(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_quick_swap_cancel_e_anti_spam(self) -> None:
        p = Player(100.0, 100.0)
        p.itens.extend(["Lâmina do Caos", "Faca do Michael Myers"])
        p.arma_equipada = "fake_id"

        # Ataque base com fake_id (hitbox 40x40)
        p.iniciar_ataque()
        alcance_normal = p.hitbox_ataque.width
        self.assertEqual(alcance_normal, 40)

        # Simula janela final do ataque (0 < tempo_ataque <= 4) e preserva combo
        p.tempo_ataque = 3
        p.timer_combo_golpe = 28
        p.cooldown_ataque = 18

        nova_arma = p.alternar_arma()
        self.assertEqual(nova_arma, "lamina")
        self.assertTrue(p.quick_swap_ativo)
        self.assertEqual(p.quick_swap_cd, 35)
        self.assertEqual(p.cooldown_ataque, 0)
        self.assertEqual(p.timer_combo_golpe, 28)
        self.assertFalse(p.atacando)

        # Golpe seguinte consome quick_swap_ativo e ganha +20% alcance e -20% cooldown
        p.iniciar_ataque()
        self.assertFalse(p.quick_swap_ativo)
        # Lâmina base = 56, +20% = 67
        self.assertEqual(p.hitbox_ataque.width, round(56 * 1.20))
        self.assertEqual(p.cooldown_ataque, round(22 * 0.80))

        # Anti-spam: enquanto quick_swap_cd > 0, nova troca em cooldown não ativa quick_swap_ativo
        p.cooldown_ataque = 15
        p.alternar_arma()
        self.assertFalse(p.quick_swap_ativo)
        self.assertEqual(p.cooldown_ataque, 15)

    def test_02_just_frame_deflect_janela_e_reset_cooldown(self) -> None:
        p = Player(100.0, 100.0)
        self.assertFalse(p.esta_em_just_frame_deflect())

        p.iniciar_ataque()
        # Frame 1 (tempo_ataque=10), Frame 2 (9), Frame 3 (8) -> True
        for expected in (True, True, True, False):
            self.assertEqual(p.esta_em_just_frame_deflect(), expected)
            p.atualizar()

        # registrar_just_frame_deflect zera cooldown_ataque
        p.cooldown_ataque = 20
        p.registrar_just_frame_deflect()
        self.assertEqual(p.cooldown_ataque, 0)

    def test_03_febre_havaiana_bonus_e_reset_ao_tomar_dano(self) -> None:
        p = Player(100.0, 100.0)
        p.combo_atual = 9
        self.assertFalse(p.febre_havaiana_ativa)

        p.combo_atual = 10
        self.assertTrue(p.febre_havaiana_ativa)

        # -2f no cooldown_ataque
        p.iniciar_ataque()
        self.assertEqual(p.cooldown_ataque, 20)

        # +15% ganho de Supremo (fake_id 1.5 * 1.15 = 1.725)
        energia = p.ganhar_energia_supremo(10.0)
        self.assertAlmostEqual(energia, 17.25)

        # +12% velocidade na movimentação
        x_antes = p.x
        p.processar_input({pygame.K_d: True}, paredes=[])
        desloc_febre = p.x - x_antes

        p.combo_atual = 0
        self.assertFalse(p.febre_havaiana_ativa)
        p_normal = Player(100.0, 100.0)
        x_antes_norm = p_normal.x
        p_normal.processar_input({pygame.K_d: True}, paredes=[])
        desloc_normal = p_normal.x - x_antes_norm
        self.assertGreater(desloc_febre, desloc_normal)

        # Reseta ao tomar dano
        p.combo_atual = 12
        self.assertTrue(p.febre_havaiana_ativa)
        p.invulneravel_timer = 0
        p.tomar_dano(10)
        self.assertEqual(p.combo_atual, 0)
        self.assertFalse(p.febre_havaiana_ativa)

    def test_04_carimbada_civica_comum_e_campeao_boss(self) -> None:
        # Comum com HP > 35% e golpe pesado enquanto stunado -> 1.8x
        ini_comum = Enemy(200.0, 200.0, vida=100, tipo="infectado")
        ini_comum.stun_timer = 20
        ativou = ini_comum.tomar_dano(20, golpe_pesado=True)
        self.assertTrue(ativou)
        self.assertIsNotNone(ini_comum.evento_carimbada_civica)
        self.assertEqual(ini_comum.vida, 100 - round(20 * 1.8))

        # Comum com HP <= 35% e confuso -> execução instantânea
        ini_exec = Enemy(200.0, 200.0, vida=100, tipo="zumbi")
        ini_exec.vida = 35
        ini_exec.timer_confuso_fake_id = 15
        ativou_exec = ini_exec.tomar_dano(10, golpe_pesado=False)
        self.assertTrue(ativou_exec)
        self.assertEqual(ini_exec.vida, 0)
        self.assertFalse(ini_exec.ativo)

        # Campeão Alfa -> +25% de dano
        campeao = Enemy(200.0, 200.0, vida=200, tipo="draugr")
        campeao.eh_campeao_alfa = True
        campeao.stun_timer = 20
        ativou_camp = campeao.tomar_dano(40, dash_strike=True)
        self.assertTrue(ativou_camp)
        self.assertEqual(campeao.vida, 200 - round(40 * 1.25))

        # Sem stun/confusão -> não ativa Carimbada Cívica
        ini_normal = Enemy(200.0, 200.0, vida=100, tipo="infectado")
        ativou_norm = ini_normal.tomar_dano(20, golpe_pesado=True)
        self.assertFalse(ativou_norm)
        self.assertIsNone(ini_normal.evento_carimbada_civica)
        self.assertEqual(ini_normal.vida, 80)

    def test_05_antecipacao_fisica_sprite_inimigo(self) -> None:
        surf = pygame.Surface((640, 360), pygame.SRCALPHA)
        ini = Enemy(320.0, 180.0, vida=80, tipo="draugr")
        ini.sprite = pygame.Surface((16, 16), pygame.SRCALPHA)
        ini.sprite.fill((120, 120, 120, 255))
        from animacao import criar_animador_entidade
        ini.animador = criar_animador_entidade(ini.sprite, tipo="enemy")

        ini.estado_ia = "telegrafando"
        ini.timer_ia = 5  # Últimos 6 frames
        ini.olhando_direita = True
        ini.desenhar(surf)

        # Verifica contorno amarelo (255, 240, 120) e ausência de flash vermelho sólido
        encontrou_contorno = False
        encontrou_brilho_ocular = False
        for x in range(300, 340):
            for y in range(155, 195):
                cor = surf.get_at((x, y))[:3]
                if cor == (255, 240, 120):
                    encontrou_contorno = True
                if cor == (255, 250, 160):
                    encontrou_brilho_ocular = True
        self.assertTrue(encontrou_contorno, "Deve desenhar contorno (255, 240, 120) nos últimos 6 frames")
        self.assertTrue(encontrou_brilho_ocular, "Deve desenhar brilho ocular zero-alloc nos últimos 6 frames")


if __name__ == "__main__":
    unittest.main()
