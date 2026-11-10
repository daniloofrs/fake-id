"""
Testes TDD (CCGS /team-level + /team-combat + /team-ui + /dev-story) — Opção 3:
Eventos Dinâmicos de Arena, Objetos Táticos nas 11 Dimensões, Cápsulas do Sanctum e Anomalias de Horda.
"""

from __future__ import annotations
import os
import unittest
import pygame

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

from main import Jogo, EVENTOS_ARENA_DIMENSAO
from enemy import Enemy
from ui import UI
from props import (
    GimmickRunaMidgard,
    GimmickBlocoTNT,
    GimmickFliperamaFNAF,
    GimmickMolaRetro,
    GimmickReatorStark,
    GimmickArmadilhaSlasher,
    GimmickTamborQuimico,
    GimmickBlocoLego,
    GimmickBobinaInGen,
    GimmickGongoDojo,
)


class TestEventosArenaEMutadoresCCGS(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((640, 360))

    def test_01_objetos_interativos_em_todas_as_11_dimensoes(self) -> None:
        """Verifica se todas as 11 dimensões possuem objetos interativos temáticos na arena."""
        jogo = Jogo(escala=1)
        # Fase 1 possui tijolos em objetos_arena
        jogo.iniciar_fase(1)
        self.assertGreaterEqual(
            len(jogo.objetos_arena),
            2,
            "Fase 1 deveria ter ao menos 2 objetos interativos na arena",
        )
        self.assertTrue(
            any(obj.get("tipo") == "tijolo" for obj in jogo.objetos_arena),
            "Fase 1 não contém o objeto temático esperado 'tijolo'",
        )

        # Fases 2 a 11 possuem gimmicks polimórficos em gimmicks_arena
        classes_esperadas = {
            2: GimmickRunaMidgard,
            3: GimmickBlocoTNT,
            4: GimmickFliperamaFNAF,
            5: GimmickMolaRetro,
            6: GimmickReatorStark,
            7: GimmickArmadilhaSlasher,
            8: GimmickTamborQuimico,
            9: GimmickBlocoLego,
            10: GimmickBobinaInGen,
            11: GimmickGongoDojo,
        }
        for fase_id, classe_esp in classes_esperadas.items():
            jogo.iniciar_fase(fase_id)
            self.assertGreaterEqual(
                len(jogo.gimmicks_arena),
                1,
                f"Fase {fase_id} deveria ter ao menos 1 gimmick polimórfico na arena",
            )
            self.assertTrue(
                any(isinstance(obj, classe_esp) for obj in jogo.gimmicks_arena),
                f"Fase {fase_id} não contém o gimmick polimórfico esperado '{classe_esp.__name__}'",
            )

    def test_02_interacao_combate_objetos_arena_tnt_runa_e_armadilha(self) -> None:
        """Verifica se golpear runa_gelo, bloco_tnt e armadilha_urso aplica dano tático e stun nos inimigos."""
        jogo = Jogo(escala=1)

        # 1. Fase 2: Runa de Gelo (dano radial + stun ao ser golpeada pelo jogador)
        jogo.iniciar_fase(2)
        jogo.dialogo_fase_ativo = False
        runa = next(o for o in jogo.gimmicks_arena if isinstance(o, GimmickRunaMidgard))
        rx, ry = runa.rect.center
        ini = Enemy(float(rx + 18), float(ry), vida=60, vel=1.0, dano=10, tipo="guerreiro_nordico")
        jogo.inimigos = [ini]
        jogo.player.x = float(rx - 14)
        jogo.player.y = float(ry)
        jogo.player.rect.center = (rx - 14, ry)
        jogo.player.atacando = True
        jogo.player.hitbox_ataque = runa.rect.inflate(8, 8)
        vida_antes = ini.vida
        jogo._atualizar_gimmicks(0.016)
        jogo._atualizar_gimmicks(0.016)
        self.assertLess(ini.vida, vida_antes, "Runa de gelo deveria causar dano radial ao inimigo próximo")
        self.assertTrue(getattr(ini, "congelado", False) or ini.tempo_hit > 0 or getattr(ini, "stun_timer", 0) > 0, "Runa de gelo deveria atordoar/congelar o inimigo")

        # 2. Fase 3: Bloco de TNT (acende pavio e explode após contagem)
        jogo.iniciar_fase(3)
        jogo.dialogo_fase_ativo = False
        tnt = next(o for o in jogo.gimmicks_arena if isinstance(o, GimmickBlocoTNT))
        tx, ty = tnt.rect.center
        ini_c = Enemy(float(tx + 20), float(ty), vida=80, vel=1.0, dano=10, tipo="creeper")
        jogo.inimigos = [ini_c]
        jogo.player.atacando = True
        jogo.player.hitbox_ataque = tnt.rect.inflate(8, 8)
        jogo._atualizar_gimmicks(0.016)
        self.assertTrue(tnt.pavio_aceso, "Golpear TNT deveria ativar o pavio_aceso")
        tnt.timer_pavio = 0.01
        jogo.player.atacando = False
        vida_antes_c = ini_c.vida
        jogo._atualizar_gimmicks(0.016)
        self.assertLess(ini_c.vida, vida_antes_c, "Explosão de TNT deveria causar dano massivo ao inimigo")
        self.assertTrue(tnt.detonado)

        # 3. Fase 7: Armadilha de Urso (aciona quando o inimigo pisa)
        jogo.iniciar_fase(7)
        jogo.dialogo_fase_ativo = False
        armadilha = next(o for o in jogo.gimmicks_arena if isinstance(o, GimmickArmadilhaSlasher))
        ax, ay = armadilha.rect.center
        ini_s = Enemy(float(ax), float(ay), vida=70, vel=1.0, dano=12, tipo="slasher_assassino")
        jogo.inimigos = [ini_s]
        vida_antes_s = ini_s.vida
        jogo._atualizar_gimmicks(0.016)
        self.assertLess(ini_s.vida, vida_antes_s, "Armadilha de urso deveria causar dano ao inimigo que pisa nela")
        self.assertFalse(armadilha.armada)
        self.assertTrue(getattr(ini_s, "preso_timer", 0) > 0 or ini_s.tempo_hit > 0)

    def test_03_evento_anomalia_dimensional_e_capsula_sanctum_nas_hordas_2_e_3(self) -> None:
        """Verifica se Horda 2 e Horda 3 ativam Evento de Arena, Cápsula do Sanctum e bônus tático."""
        self.assertEqual(len(EVENTOS_ARENA_DIMENSAO), 11)
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(6)
        jogo.dialogo_fase_ativo = False

        jogo.horda_atual = 2
        jogo._spawna_horda(2)

        self.assertIsNotNone(jogo.evento_arena_ativo)
        self.assertTrue(jogo.evento_arena_ativo.get("nome"))
        self.assertGreater(jogo.evento_arena_timer, 0)

        capsula = next((o for o in jogo.objetos_arena if o.get("tipo") == "capsula_sanctum" and o.get("ativo")), None)
        self.assertIsNotNone(capsula, "Horda 2 deveria materializar uma Cápsula de Suprimento do Sanctum")

        # Jogador coleta/quebra a Cápsula do Sanctum
        jogo.player.vida = max(10, jogo.player.vida_max - 20)
        vida_antes = jogo.player.vida
        jogo.player.rect.center = capsula["rect"].center
        jogo._atualizar_objetos_arena()
        self.assertFalse(capsula.get("ativo", True))
        self.assertGreater(jogo.player.vida, vida_antes, "Cápsula do Sanctum deveria curar o jogador e conceder buff")
        self.assertGreater(jogo.player.boost_vel_timer, 0)

    def test_04_zonas_anomalia_telegraph_e_impacto_tatico(self) -> None:
        """Verifica se as zonas de anomalia dimensional decaem o telegraph e causam dano aos inimigos no impacto."""
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(8)
        jogo.dialogo_fase_ativo = False
        jogo.horda_atual = 2
        jogo._spawna_horda(2)

        ini = Enemy(320.0, 180.0, vida=80, vel=1.0, dano=12, tipo="lutador_clube")
        jogo.inimigos = [ini]
        jogo.zonas_anomalia = [
            {
                "x": 320.0,
                "y": 180.0,
                "raio": 34.0,
                "timer": 1,
                "timer_max": 45,
                "cor": (255, 90, 150),
                "dano": 18,
            }
        ]
        vida_antes = ini.vida
        jogo._atualizar_eventos_arena()
        self.assertLess(ini.vida, vida_antes, "Impacto da anomalia dimensional deveria causar dano ao inimigo na zona")
        self.assertEqual(len(jogo.zonas_anomalia), 0)

    def test_05_renderizacao_ui_evento_arena_e_objetos_11_fases(self) -> None:
        """Verifica se a renderização de todos os objetos de arena, zonas de anomalia e badge HUD funciona em 640x360."""
        jogo = Jogo(escala=1)
        for fase_id in range(1, 12):
            jogo.iniciar_fase(fase_id)
            jogo.horda_atual = 2
            jogo._spawna_horda(2)
            jogo.zonas_anomalia = [
                {
                    "x": 300.0,
                    "y": 200.0,
                    "raio": 32.0,
                    "timer": 22,
                    "timer_max": 45,
                    "cor": (0, 220, 255),
                    "dano": 18,
                }
            ]
            jogo._desenhar_objetos_arena()
            jogo.ui.desenhar_evento_arena_hud(
                jogo.tela_virtual,
                jogo.evento_arena_ativo,
                timer=jogo.evento_arena_timer,
                tick=20,
            )


if __name__ == "__main__":
    unittest.main()
