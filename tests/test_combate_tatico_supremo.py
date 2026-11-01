import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from player import Player


class TestCombateTaticoSupremo(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_ciclo_troca_armas_e_fallback_sem_itens(self) -> None:
        p = Player(100, 100)
        p.fase_atual = 1
        self.assertEqual(p.obter_armas_disponiveis(), ["fake_id"])
        self.assertEqual(p.alternar_arma(), "fake_id")
        self.assertEqual(p.obter_tipo_arma(), "fake_id")

        p.itens.extend(["Lâmina do Caos", "Picareta de Diamante", "Faca do Michael Myers"])
        self.assertEqual(p.obter_armas_disponiveis(), ["fake_id", "lamina", "picareta", "faca"])
        self.assertEqual(p.alternar_arma(), "lamina")
        self.assertEqual(p.obter_tipo_arma(), "lamina")
        self.assertEqual(p.alternar_arma(), "picareta")
        self.assertEqual(p.obter_tipo_arma(), "picareta")
        self.assertEqual(p.alternar_arma(), "faca")
        self.assertEqual(p.obter_tipo_arma(), "faca")
        self.assertEqual(p.alternar_arma(), "fake_id")

    def test_02_modificadores_estilo_arma_no_ataque(self) -> None:
        p = Player(100, 100)
        p.itens.extend(["Lâmina do Caos", "Picareta de Diamante", "Faca do Michael Myers"])

        p.arma_equipada = "picareta"
        p.iniciar_ataque()
        self.assertTrue(p.golpe_pesado, "Picareta deve aplicar golpe_pesado em qualquer ataque")
        self.assertEqual(p.hitbox_ataque.width, 40)

        p.atacando = False
        p.arma_equipada = "lamina"
        p.iniciar_ataque()
        self.assertEqual(p.hitbox_ataque.width, 56, "Lâmina do Caos deve ter hitbox 56x56")

        p.atacando = False
        p.arma_equipada = "faca"
        p.iniciar_ataque()
        self.assertEqual(p.cooldown_ataque, 8, "Faca equipada deve ter cooldown ultra-rápido de 8 frames")

    def test_03_energia_supremo_carga_bloqueio_prologo_e_reset(self) -> None:
        p = Player(100, 100)
        p.fase_atual = 1
        p.arma_equipada = "fake_id"
        # Fake ID ganha 1.5x de energia
        val = p.ganhar_energia_supremo(20.0)
        self.assertAlmostEqual(val, 30.0)
        self.assertFalse(p.ativar_supremo(), "Não deve ativar com menos de 100 de energia")

        p.ganhar_energia_supremo(100.0)
        self.assertAlmostEqual(p.energia_supremo, 100.0)

        # Bloqueado na Fase 0 (Prólogo)
        p.fase_atual = 0
        self.assertFalse(p.ativar_supremo())
        self.assertAlmostEqual(p.energia_supremo, 100.0)

        # Liberado na Fase 1+
        p.fase_atual = 1
        self.assertTrue(p.ativar_supremo())
        self.assertAlmostEqual(p.energia_supremo, 0.0)
        self.assertEqual(p.supremo_timer, 30)
        self.assertGreaterEqual(p.invulneravel_timer, 60)

        p.reset_fase((120, 120))
        self.assertEqual(p.supremo_timer, 0)

    def test_04_execucao_supremo_aoe_reflexao_e_respeito_escudo_boss(self) -> None:
        from main import Jogo
        from enemy import Enemy
        from efeitos import ProjetilInimigo

        jogo = Jogo()
        jogo.iniciar_fase(1)
        jogo._dispensar_dialogo_fase()
        jogo.player.x, jogo.player.y = 320.0, 180.0
        jogo.player.rect.center = (320, 180)
        jogo.player.energia_supremo = 100.0

        ini_perto = Enemy(360, 180, vida=60, vel=0.7, dano=10, tipo="infectado")
        boss_escudo = Enemy(300, 180, vida=200, vel=1.0, dano=20, tipo="shadow_mclovin")
        boss_escudo.escudo_boss_ativo = True
        jogo.inimigos = [ini_perto, boss_escudo]

        proj = ProjetilInimigo(340, 180, -3.0, 0.0, dano=15)
        jogo.projeteis_inimigos = [proj]

        ativou = jogo.executar_supremo_jogador()
        self.assertTrue(ativou)
        self.assertEqual(ini_perto.vida, 15, "Inimigo no raio deve sofrer 45 de dano AoE")
        self.assertGreaterEqual(ini_perto.timer_enfraquecido, 120)
        self.assertEqual(boss_escudo.vida, 200, "Boss com escudo ativo não deve perder vida no Supremo")
        self.assertTrue(proj.refletido, "Projétil inimigo deve ser refletido pelo Supremo")
        self.assertIn("autoridade_havaiana", jogo.conquistas.desbloqueadas)

    def test_05_inimigo_arremessado_em_hazard_sofre_dano_com_cooldown(self) -> None:
        from main import Jogo
        from enemy import Enemy

        jogo = Jogo()
        jogo.iniciar_fase(3)
        jogo._dispensar_dialogo_fase()

        jogo.hazards = [{"tipo": "lava", "x": 200, "y": 200, "largura": 40, "altura": 40, "dano": 12, "efeito": "dano_continuo"}]
        ini = Enemy(215, 215, vida=60, vel=0.7, dano=10, tipo="zumbi")
        ini.voando_knockback = True
        jogo.inimigos = [ini]
        pts_antes = jogo.pontos_total_campanha

        atingidos_1 = jogo._processar_hazards_inimigos()
        self.assertEqual(atingidos_1, 1)
        self.assertEqual(ini.vida, 35, "Inimigo arremessado na lava deve sofrer 25 de dano")
        self.assertEqual(jogo.pontos_total_campanha, pts_antes + 300)

        # No frame seguinte imediato, o cooldown_hazard impede segundo dano instantâneo
        atingidos_2 = jogo._processar_hazards_inimigos()
        self.assertEqual(atingidos_2, 0)
        self.assertEqual(ini.vida, 35)

    def test_06_fixes_revisao_audio_bloqueio_dialogo_e_vfx_arma(self) -> None:
        from main import Jogo

        jogo = Jogo()
        jogo.iniciar_fase(1)
        jogo.player.energia_supremo = 100.0

        # 1. Bloqueio durante diálogo ativo ou jogador morto
        jogo.dialogo_fase_ativo = True
        self.assertFalse(jogo.executar_supremo_jogador(), "Supremo deve ser bloqueado durante diálogo ativo")
        self.assertAlmostEqual(jogo.player.energia_supremo, 100.0)

        jogo._dispensar_dialogo_fase()
        jogo.player.vida = 0
        self.assertFalse(jogo.executar_supremo_jogador(), "Supremo deve ser bloqueado com jogador morto")
        self.assertAlmostEqual(jogo.player.energia_supremo, 100.0)

        # 2. Som válido ao ativar Supremo
        jogo.player.vida = 100
        sons_tocados: list[str] = []
        orig_tocar = jogo.audio.tocar
        jogo.audio.tocar = lambda nome, *a, **kw: (sons_tocados.append(nome), orig_tocar(nome, *a, **kw))
        try:
            self.assertTrue(jogo.executar_supremo_jogador())
            self.assertIn("explosao", sons_tocados)
            self.assertNotIn("subir_nivel", sons_tocados)
        finally:
            jogo.audio.tocar = orig_tocar

        # 3. Efeito de arma respeita arma_equipada mesmo possuindo Lâmina do Caos
        jogo.player.itens.extend(["Lâmina do Caos", "Faca do Michael Myers", "Picareta de Diamante"])
        jogo.player.arma_equipada = "faca"
        self.assertEqual(jogo._obter_efeito_arma_atual(), "faca")
        jogo.player.arma_equipada = "picareta"
        self.assertEqual(jogo._obter_efeito_arma_atual(), "picareta")
        jogo.player.arma_equipada = "fake_id"
        self.assertEqual(jogo._obter_efeito_arma_atual(), "padrao")


    def test_06_hud_exibe_icone_supremo_quando_pronto(self) -> None:
        """Valida que o chip do supremo com energia 100% desenha o micro-icone F-ID."""
        from ui import UI
        ui = UI()
        player = Player(100, 100)
        player.fase_atual = 1
        player.energia_supremo = 100.0
        surf = pygame.Surface((640, 360))
        ui.desenhar_hud(surf, player, id_fase=1, nome_fase="Teste")
        self.assertEqual(surf.get_size(), (640, 360))
        self.assertIsNotNone(ui.simbolo_hud_supremo)
        self.assertEqual(ui.simbolo_hud_supremo.get_size(), (12, 12))


if __name__ == "__main__":
    unittest.main()
