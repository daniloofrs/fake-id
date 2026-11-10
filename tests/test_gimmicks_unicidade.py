import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from main import Jogo


class TestGimmicksUnicidadeEDT(unittest.TestCase):
    def test_sem_gimmicks_duplicados_nas_fases_2_a_11(self) -> None:
        tipos_legados_duplicados = {
            "runa_gelo", "bloco_tnt", "fliperama_fnaf", "mola",
            "nucleo_stark", "armadilha_urso", "tambor_quimico",
            "lego", "bobina_ingen", "gongo_dojo",
        }
        jogo = Jogo(escala=1)
        for fase in range(2, 12):
            jogo.iniciar_fase(fase)
            self.assertGreater(len(jogo.gimmicks_arena), 0, f"Fase {fase} deve ter gimmicks_arena")
            for obj in jogo.objetos_arena:
                self.assertNotIn(
                    obj.get("tipo"),
                    tipos_legados_duplicados,
                    f"Fase {fase} não deve duplicar gimmick legado '{obj.get('tipo')}' com props.py",
                )

    def test_golpe_melee_em_gimmick_aciona_apenas_uma_vez_por_ataque(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(6)
        jogo.dialogo_fase_ativo = False
        g = jogo.gimmicks_arena[0]

        chamadas = 0
        orig_ao_atingir = g.ao_atingir

        def spy_atingir(*args, **kwargs):
            nonlocal chamadas
            chamadas += 1
            return orig_ao_atingir(*args, **kwargs)

        g.ao_atingir = spy_atingir
        jogo.player.iniciar_ataque()
        jogo.player.hitbox_ataque = g.rect.inflate(10, 10)

        for _ in range(5):
            jogo._atualizar_gimmicks(0.016)

        self.assertEqual(chamadas, 1, "Mesmo ataque melee deve chamar ao_atingir apenas 1 vez por golpe")

    def test_ultimo_dt_armazenado_e_clamped(self) -> None:
        jogo = Jogo(escala=1)
        self.assertTrue(hasattr(jogo, "ultimo_dt"))
        self.assertGreater(jogo.ultimo_dt, 0.0)
        self.assertLessEqual(jogo.ultimo_dt, 0.05)


if __name__ == "__main__":
    unittest.main()
