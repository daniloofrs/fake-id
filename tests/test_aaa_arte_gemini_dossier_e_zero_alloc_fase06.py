import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import props
import recursos
from enemy import Enemy
from main import ESTADO_CONFIGURACOES, ESTADO_SELECAO_FASES, FAIXAS_SOUND_TEST, Jogo
from ui import UI


class TestAAAArteGeminiDossierEZeroAllocFase06(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._old_save_env = os.environ.get("FAKEID_SAVE_PATH")
        os.environ["FAKEID_SAVE_PATH"] = os.path.join(self._tmp_dir.name, "save.json")

    def tearDown(self) -> None:
        if self._old_save_env is None:
            os.environ.pop("FAKEID_SAVE_PATH", None)
        else:
            os.environ["FAKEID_SAVE_PATH"] = self._old_save_env
        self._tmp_dir.cleanup()

    def test_assets_gemini_fundos_e_sprites_props_snacks_presentes(self) -> None:
        sr = recursos.carregar_fundo_safe_room()
        self.assertIsNotNone(sr, "safe_room_sanctum.jpg deve carregar em 640x360.")
        self.assertEqual(sr.get_size(), (640, 360))

        for ato in (1, 2, 3):
            ab = recursos.carregar_fundo_abertura(ato)
            self.assertIsNotNone(ab, f"abertura_ato_{ato}.jpg deve carregar em 640x360.")
            self.assertEqual(ab.get_size(), (640, 360))

        tipos_props = [dados["tipo"] for dados in props.DADOS_PROPS_DIMENSAO.values()]
        tipos_snacks = [dados["snack_tipo"] for dados in props.DADOS_PROPS_DIMENSAO.values()]
        self.assertEqual(len(tipos_props), 11)
        self.assertEqual(len(tipos_snacks), 11)

        for tp in tipos_props:
            sp = props._obter_sprite_prop(tp, (24, 24))
            self.assertIsNotNone(sp, f"Sprite prop_{tp}.png deve existir e carregar.")
            self.assertEqual(sp.get_size(), (24, 24))

        for ts in tipos_snacks:
            sn = props._obter_sprite_snack(ts)
            self.assertIsNotNone(sn, f"Sprite snack_{ts}.png deve existir e carregar.")
            self.assertEqual(sn.get_size(), (16, 16))

    def test_sound_test_24_faixas_selecao_dossier_e_status_tela_cheia(self) -> None:
        self.assertEqual(len(FAIXAS_SOUND_TEST), 24)
        ui = UI()
        surf = pygame.Surface((640, 360))

        # Navegação completa até os últimos itens (indices 20..23) sem overflow
        for idx in range(len(FAIXAS_SOUND_TEST)):
            ui.desenhar_sound_test_e_museu(surf, aba=0, item_sel=idx, tocando=FAIXAS_SOUND_TEST[idx][0], tick=10)

        # Seleção de Fases com Dossiê e Ranks (chaves str e int)
        ranks = {"1": {"rank": "S", "pontos": 9850, "tempo": "00:24"}, 2: {"rank": "A", "pontos": 7200, "tempo": "00:31"}}
        ui.desenhar_selecao_fases(surf, maior_fase_desbloqueada=5, fase_selecionada=1, tick=20, ranks_salvos=ranks)
        ui.desenhar_selecao_fases(surf, maior_fase_desbloqueada=5, fase_selecionada=2, tick=25, ranks_salvos=ranks)
        ui.desenhar_selecao_fases(surf, maior_fase_desbloqueada=5, fase_selecionada=9, tick=30, ranks_salvos=ranks)

        # Integração completa via Jogo.desenhar em Seleção de Fases e Configurações
        jogo = Jogo(escala=1)
        jogo.maior_fase_desbloqueada = 5
        jogo.fase_selecionada = 1
        jogo.historico_ranks_run = ranks
        jogo.estado = ESTADO_SELECAO_FASES
        jogo.desenhar()

        jogo.estado = ESTADO_CONFIGURACOES
        jogo.tela_cheia = True
        jogo.desenhar()
        jogo.tela_cheia = False
        jogo.desenhar()

        # Verifica rótulo explícito nas configurações em PT e EN
        ui.desenhar_configuracoes(surf, True, tela_cheia=True, idioma="pt")
        ui.desenhar_configuracoes(surf, True, tela_cheia=False, idioma="en")

    def test_zero_alloc_pos_warmup_em_ui_e_props_e_snacks(self) -> None:
        ui = UI()
        surf = pygame.Surface((640, 360))
        boss = Enemy(320, 180, vida=200, tipo="shadow_mclovin")
        evento = {"nome": "BRECHA ESPACIAL", "cor": (0, 235, 255)}

        prop_objs = [props.PropDestrutivel(100 + i * 20, 180, fase=i) for i in range(1, 12)]
        snack_objs = [
            props.SnackCura(
                100 + i * 20,
                220,
                nome=props.DADOS_PROPS_DIMENSAO[i]["snack_nome"],
                cura=10,
                cor=props.DADOS_PROPS_DIMENSAO[i]["snack_cor"],
                tipo=props.DADOS_PROPS_DIMENSAO[i]["snack_tipo"],
            )
            for i in range(1, 12)
        ]

        # Warm-up de todos os caches
        ui.desenhar_evento_arena_hud(surf, evento, timer=300, tick=10)
        ui.desenhar_vs_campeao(surf, boss, fase_id=11, timer=80, duracao_total=110, tick=10)
        ui.desenhar_boss_hud(surf, boss, tick=10)
        ui.desenhar_creditos(surf, tick=10)
        ui.desenhar_safe_room(surf, opcao_sel=0, vida_atual=80, vida_max=100, fala_estranho="Salve!", tick=10)
        for et in (0, 1, 2):
            ui.desenhar_abertura_pre_menu(surf, tick=20, timer=et * 150 + 20, duracao_total=450, etapa=et)
        for pr in prop_objs:
            pr.desenhar(surf, tick=10)
        for sn in snack_objs:
            sn.desenhar(surf, tick=10)

        with patch("pygame.Surface", side_effect=AssertionError("Alocacao de pygame.Surface proibida no hot loop!")), patch(
            "pygame.transform.scale", side_effect=AssertionError("scale por frame proibido no hot loop!")
        ), patch(
            "pygame.transform.smoothscale", side_effect=AssertionError("smoothscale por frame proibido no hot loop!")
        ):
            ui.desenhar_evento_arena_hud(surf, evento, timer=250, tick=25)
            ui.desenhar_vs_campeao(surf, boss, fase_id=11, timer=60, duracao_total=110, tick=25)
            ui.desenhar_boss_hud(surf, boss, tick=25)
            ui.desenhar_creditos(surf, tick=25)
            ui.desenhar_safe_room(surf, opcao_sel=2, vida_atual=80, vida_max=100, fala_estranho="Salve!", tick=25)
            for et in (0, 1, 2):
                ui.desenhar_abertura_pre_menu(surf, tick=40, timer=et * 150 + 40, duracao_total=450, etapa=et)
            for pr in prop_objs:
                pr.desenhar(surf, tick=25)
            for sn in snack_objs:
                sn.desenhar(surf, tick=25)

    def test_portal_fragmento_cacheia_rotacao(self) -> None:
        jogo = Jogo(escala=1)
        jogo.iniciar_fase(1)
        jogo.fragmento_coletado = False
        jogo.fragmento_bloqueado = False
        jogo.fragmento_rect = pygame.Rect(300, 180, 24, 24)
        jogo.rotacao_portal = 12.0
        jogo.tick_contador = 1
        jogo.desenhar_cenario_e_entidades()
        self.assertGreaterEqual(len(jogo._cache_portal_rot), 1)
        tam_cache = len(jogo._cache_portal_rot)

        # Mesmo passo quantizado (5 graus / mesmo sinal de pulso: 11.0+2.5=13.5 -> passo 10)
        with patch("pygame.transform.scale", side_effect=AssertionError("scale repetido no portal!")), patch(
            "pygame.transform.rotate", side_effect=AssertionError("rotate repetido no portal!")
        ):
            jogo.rotacao_portal = 11.0
            jogo.tick_contador = 2
            jogo.desenhar_cenario_e_entidades()
        self.assertEqual(len(jogo._cache_portal_rot), tam_cache)


if __name__ == "__main__":
    unittest.main()
