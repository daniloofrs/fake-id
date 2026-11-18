import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import efeitos
from efeitos import ProjetilInimigo
from enemy import Enemy
from mascote import Mascote, ProjetilMascote
from player import Player
from props import PropDestrutivel, SnackCura
from main import Jogo


class TestAAAProfundidade25DELuz(unittest.TestCase):
    def test_y_sorting_unificado_e_silhueta_oclusao(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.timer_fala_fase = 0

        # Ajusta player e cria entidades com rect.bottom distintos e conhecidos
        jogo.player.rect.center = (300, 210)
        jogo.player.x, jogo.player.y = 300.0, 210.0

        prop = PropDestrutivel(300, 150, fase=1)
        pet = Mascote("Mascote do Freddy", 300, 180)
        ini = Enemy(300, 215, vida=40, vel=0.5, dano=10, tipo="infectado")
        snack = SnackCura(300, 260, "Racao", 10, (210, 160, 90), "racao")

        jogo.props_destrutiveis = [prop]
        jogo.mascotes_ativos = [pet]
        jogo.inimigos = [ini]
        jogo.snacks_cura = [snack]

        ordem: list[str] = []
        silhuetas_chamadas: list[bool] = []

        orig_prop = prop.desenhar
        orig_pet = pet.desenhar
        orig_ini = ini.desenhar
        orig_snack = snack.desenhar
        orig_player = jogo.player.desenhar
        orig_sil = jogo.player.desenhar_silhueta_oclusao

        def wrap(nome: str, fn):
            def _inner(*args, **kwargs):
                ordem.append(nome)
                return fn(*args, **kwargs)
            return _inner

        prop.desenhar = wrap("prop", orig_prop)
        pet.desenhar = wrap("mascote", orig_pet)
        ini.desenhar = wrap("inimigo", orig_ini)
        snack.desenhar = wrap("snack", orig_snack)
        jogo.player.desenhar = wrap("player", orig_player)

        def _sil_spy(surf):
            silhuetas_chamadas.append(True)
            return orig_sil(surf)

        jogo.player.desenhar_silhueta_oclusao = _sil_spy

        jogo.desenhar_cenario_e_entidades()

        self.assertEqual(
            ordem,
            ["prop", "mascote", "player", "inimigo", "snack"],
            f"Y-sorting deve ordenar estritamente por rect.bottom; ordem obtida={ordem}",
        )
        self.assertTrue(
            jogo.player.ocluso_no_frame,
            "Player atrás e sobreposto a inimigo com rect.bottom maior deve marcar ocluso_no_frame=True.",
        )
        self.assertTrue(silhuetas_chamadas, "Silhueta de oclusão deve ser desenhada quando ocluso_no_frame=True.")

        # Move player à frente do inimigo -> não deve estar mais ocluso
        silhuetas_chamadas.clear()
        jogo.player.rect.center = (300, 245)
        jogo.player.x, jogo.player.y = 300.0, 245.0
        jogo.desenhar_cenario_e_entidades()
        self.assertFalse(jogo.player.ocluso_no_frame)
        self.assertEqual(silhuetas_chamadas, [])

    def test_paredes_25d_sombras_chanfro_e_ambient_occlusion_arena(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(3)  # Fase 3 possui blocos internos e paredes destrutíveis
        jogo._cache_sombra_parede.clear()
        jogo._surf_ao_arena = None

        jogo.desenhar_cenario_e_entidades()

        self.assertIsNotNone(jogo._surf_ao_arena, "Ambient Occlusion da arena deve ser criada e cacheada.")
        self.assertEqual(jogo._surf_ao_arena.get_size(), (640, 360))
        self.assertGreater(
            len(jogo._cache_sombra_parede),
            0,
            "Obstáculos internos devem popular o cache de sombras 2.5D projetadas.",
        )

    def test_projeteis_25d_sombra_cauda_e_halos_aditivos(self) -> None:
        surf = pygame.Surface((320, 240))
        surf.fill((40, 45, 55))

        efeitos._CACHE_HALO_LUZ.clear()
        efeitos._CACHE_SOMBRA_PROJ.clear()

        proj_ini = ProjetilInimigo(120, 100, 4.0, 0.0, cor=(255, 60, 60), raio=4)
        proj_pet = ProjetilMascote(180, 140, 3.0, 0.0, dano=8)

        proj_ini.desenhar(surf)
        proj_pet.desenhar(surf)

        self.assertGreater(len(efeitos._CACHE_HALO_LUZ), 0, "Halo radial aditivo deve ser cacheado.")
        self.assertGreater(len(efeitos._CACHE_SOMBRA_PROJ), 0, "Sombra 2.5D de projétil deve ser cacheada.")

        # Verifica rastro/cauda à esquerda da origem do projétil (movendo em +X) e sombra abaixo
        cor_cauda = surf.get_at((112, 100))[:3]
        cor_sombra = surf.get_at((120, 109))[:3]
        self.assertNotEqual(cor_cauda, (40, 45, 55), "Cauda direcional de cometa deve alterar pixels atrás do projétil.")
        self.assertLess(cor_sombra[0], 40, "Sombra 2.5D abaixo do projétil em voo deve escurecer o piso.")

    def test_zero_alocacao_surface_apos_warmup_fase02(self) -> None:
        surf = pygame.Surface((640, 360))
        prop = PropDestrutivel(120, 120, fase=7)
        snack = SnackCura(180, 140, "Pizza", 10, (255, 195, 45), "pizza")
        proj_ini = ProjetilInimigo(220, 120, 2.5, 0.0, cor=(255, 80, 80), raio=4)
        proj_pet = ProjetilMascote(260, 120, 3.0, 1.0, dano=8)
        player = Player(300, 180)

        jogo = Jogo(escala=1)
        jogo.iniciar_fase(6)
        jogo.zonas_anomalia = [
            {
                "x": 320.0,
                "y": 180.0,
                "raio": 32.0,
                "timer": 25,
                "timer_max": 45,
                "cor": (0, 235, 255),
                "dano": 18,
            }
        ]

        # Warm-up no Frame 1
        prop.desenhar(surf, tick=10)
        snack.desenhar(surf, tick=10)
        proj_ini.desenhar(surf)
        proj_pet.desenhar(surf)
        player.desenhar_silhueta_oclusao(surf)
        jogo._obter_ambient_occlusion_arena()
        jogo._desenhar_objetos_arena()

        # Frame 2 no mesmo estado: zero alocações de pygame.Surface permitidas
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no hot loop!")):
            prop.desenhar(surf, tick=10)
            snack.desenhar(surf, tick=10)
            proj_ini.desenhar(surf)
            proj_pet.desenhar(surf)
            player.desenhar_silhueta_oclusao(surf)
            jogo._obter_ambient_occlusion_arena()
            jogo._desenhar_objetos_arena()


if __name__ == "__main__":
    unittest.main()
