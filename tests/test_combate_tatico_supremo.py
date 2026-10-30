import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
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


if __name__ == "__main__":
    unittest.main()
