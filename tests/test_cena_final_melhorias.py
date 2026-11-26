"""
tests/test_cena_final_melhorias.py — Testes abrangentes para a revisão da Cena Final,
Créditos, Scorecard Multiversal, Áudio contínuo, i18n PT/EN, zero-alloc e pós-zeramento.
"""

from __future__ import annotations

import os
import pathlib
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

import audio
import idiomas
import main
import save
from ui import ALTURA, LARGURA, UI


class TestCenaFinalMelhorias(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._old_save_env = os.environ.get("FAKEID_SAVE_PATH")
        os.environ["FAKEID_SAVE_PATH"] = os.path.join(self._tmp.name, "save_cena_final.json")
        save.definir_slot_ativo(1)
        idiomas.definir_idioma("pt")
        self.jogo = main.Jogo(escala=1, pular_abertura=True)

    def tearDown(self) -> None:
        idiomas.definir_idioma("pt")
        if self._old_save_env is None:
            os.environ.pop("FAKEID_SAVE_PATH", None)
        else:
            os.environ["FAKEID_SAVE_PATH"] = self._old_save_env
        self._tmp.cleanup()

    def test_01_i18n_pt_en_cena_final_e_creditos_completos(self) -> None:
        """Todas as 21 falas, locutores, prompts e créditos existem e renderizam em PT e EN."""
        chaves_ui = [
            "cena_final_loc_narrador",
            "cena_final_loc_mclovin",
            "cena_final_loc_estranho",
            "cena_final_loc_gabriel",
            "cena_final_loc_danilo",
            "cena_final_loc_joao",
            "cena_final_loc_shadow",
            "cena_final_adeus",
            "cena_final_prompt_pular",
            "cena_final_prompt_avancar",
            "creditos_titulo",
            "creditos_subtitulo",
            "creditos_obrigado",
            "creditos_rodape",
            "creditos_aba_equipe",
            "creditos_aba_scorecard",
            "creditos_postgame_desbloqueado",
            "creditos_postgame_itens",
            "creditos_postgame_bloqueado",
        ]
        for i in range(len(main.FALAS_CENA_FINAL)):
            chaves_ui.append(f"cena_final_fala_{i:02d}")

        for lang in ("pt", "en"):
            for ch in chaves_ui:
                self.assertIn(ch, idiomas.TEXTOS[lang], f"Chave ausente em {lang}: {ch}")
                self.assertTrue(idiomas.TEXTOS[lang][ch].strip(), f"Chave vazia em {lang}: {ch}")

        ui = self.jogo.ui
        surf = pygame.Surface((LARGURA, ALTURA))
        for lang in ("pt", "en"):
            self.jogo.idioma = lang
            idiomas.definir_idioma(lang)
            for idx in range(len(main.FALAS_CENA_FINAL)):
                fala = self.jogo._obter_fala_cena_final(idx)
                ui.desenhar_cena_final(
                    surf,
                    fala,
                    idx,
                    len(main.FALAS_CENA_FINAL),
                    tick=idx * 7 + 5,
                    chars_visiveis=len(fala["texto"]),
                    mascotes=["Mascote do Freddy", "Mascote do Tails", "Mascote do Woody", "Mascote de Dinossauro"],
                    idioma=lang,
                    transicao_ato_timer=12 if idx == 3 else 0,
                )
        self.assertNotEqual(
            idiomas.TEXTOS["pt"]["cena_final_fala_00"],
            idiomas.TEXTOS["en"]["cena_final_fala_00"],
        )

    def test_02_audio_continuidade_e_voz_shadow(self) -> None:
        """Fase 11 para ambience, entrada na cena final toca BGM 'cena_final' em loop e voz Shadow é roteada."""
        self.assertIn("cena_final", audio.PARTITURAS_BGM)
        am = self.jogo.audio
        if am.disponivel:
            self.assertIn("voz_shadow", am.sons)
        with patch.object(am, "tocar") as mock_tocar:
            am.tocar_voz_dialogo("Shadow McLovin")
            mock_tocar.assert_called_with("voz_shadow")

        self.jogo.iniciar_fase(11)
        self.assertIsNotNone(self.jogo.chefe)
        with patch.object(self.jogo.audio, "parar_ambience", wraps=self.jogo.audio.parar_ambience) as spy_amb:
            self.jogo._concluir_vitoria_fase11()
            spy_amb.assert_called_once()
        self.assertEqual(self.jogo.estado, main.ESTADO_VITORIA)
        self.assertNotIn("quero_arma_de_fogo", self.jogo.conquistas.obter_desbloqueadas())

        with patch.object(self.jogo.audio, "tocar_bgm", wraps=self.jogo.audio.tocar_bgm) as spy_bgm:
            ev_enter = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
            with patch("pygame.event.get", return_value=[ev_enter]):
                self.jogo.processar_eventos()
            self.assertEqual(self.jogo.estado, main.ESTADO_CENA_FINAL)
            spy_bgm.assert_called_with("cena_final", loop=True)

        # Fallback seguro sem mixer
        orig_disp = am.disponivel
        try:
            am.disponivel = False
            am.tocar_bgm("cena_final", loop=True)
            am.tocar_voz_dialogo("Shadow McLovin")
            am.parar_ambience()
        finally:
            am.disponivel = orig_disp

    def test_03_paridade_input_skip_esc_e_conquista_ato2(self) -> None:
        """RETURN, SPACE e Gamepad A completam typewriter antes de avançar; ESC/B pula aos Créditos; conquista no Ato 2."""
        self.jogo._entrar_cena_final()
        fala0 = self.jogo._obter_fala_cena_final(0)
        self.jogo.typewriter_chars = 10
        self.assertLess(self.jogo.typewriter_chars, len(fala0["texto"]))

        ev_ret = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
        with patch("pygame.event.get", return_value=[ev_ret]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.indice_fala_final, 0)
        self.assertEqual(self.jogo.typewriter_chars, len(fala0["texto"]))

        # Avança com RETURN após completar
        with patch("pygame.event.get", return_value=[ev_ret]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.indice_fala_final, 1)

        # Avança até índice 3 (breach) e 4 (Ato 2 UNIESP)
        self.jogo.typewriter_chars = 0
        self.jogo._avancar_fala_cena_final()  # -> 2
        self.jogo._avancar_fala_cena_final()  # -> 3 (breach)
        self.assertEqual(self.jogo.indice_fala_final, 3)
        self.assertGreater(self.jogo.cena_final_transicao_timer, 0)
        self.assertNotIn("quero_arma_de_fogo", self.jogo.conquistas.obter_desbloqueadas())

        self.jogo._avancar_fala_cena_final()  # -> 4 (Ato 2)
        self.assertEqual(self.jogo.indice_fala_final, 4)
        self.assertIn("quero_arma_de_fogo", self.jogo.conquistas.obter_desbloqueadas())

        # ESC pula para ESTADO_CREDITOS
        ev_esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE, mod=0)
        with patch("pygame.event.get", return_value=[ev_esc]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, main.ESTADO_CREDITOS)

        # Gamepad B também pula da Cena Final
        self.jogo._entrar_cena_final()
        ev_joy_b = pygame.event.Event(pygame.JOYBUTTONDOWN, button=1, instance_id=0)
        with patch("pygame.event.get", return_value=[ev_joy_b]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, main.ESTADO_CREDITOS)

    def test_04_zero_alloc_cena_final_e_creditos_320x180_e_640x360(self) -> None:
        """desenhar_cena_final e desenhar_creditos não alocam Surfaces/scales após warm-up e suportam 320x180."""
        ui = UI()
        surf_hd = pygame.Surface((LARGURA, ALTURA))
        surf_sd = pygame.Surface((320, 180))
        dados_camp = {
            "historico_fases": {
                f: {"rank": "S" if f <= 5 else "A", "tempo_formatado": f"00:{20 + f:02d}.00", "pontos": 12000}
                for f in range(1, 12)
            },
            "rank_geral": {"rank_final": "S", "tempo_total_formatado": "04:46.00", "pontos_total": 132000},
            "telemetria": {"combo_maximo": 18, "perfect_dashes": 9, "deflects": 4, "wall_splats": 6},
            "conquistas_qtd": 7,
            "conquistas_total": 9,
            "campanha_zerada": True,
        }
        masc = ["Mascote do Freddy", "Mascote do Tails", "Mascote do Woody", "Mascote de Dinossauro"]

        # Warm-up de todos os atos e páginas
        for idx in (0, 3, 10, 19, 20):
            fala = main.FALAS_CENA_FINAL[idx]
            ui.desenhar_cena_final(surf_hd, fala, idx, 21, tick=30, chars_visiveis=15, mascotes=masc, transicao_ato_timer=10)
        ui.desenhar_creditos(surf_hd, tick=10, dados_campanha=dados_camp, idioma="pt", pagina=0)
        ui.desenhar_creditos(surf_hd, tick=10, dados_campanha=dados_camp, idioma="en", pagina=1)
        ui.desenhar_creditos(surf_sd, tick=10, dados_campanha=dados_camp, idioma="pt", pagina=0)

        with patch("pygame.Surface", side_effect=AssertionError("Alocacao de Surface proibida!")), patch(
            "pygame.transform.scale", side_effect=AssertionError("scale por frame proibido!")
        ), patch(
            "pygame.transform.smoothscale", side_effect=AssertionError("smoothscale por frame proibido!")
        ), patch(
            "pygame.transform.rotate", side_effect=AssertionError("rotate por frame proibido!")
        ):
            for idx in (0, 3, 10, 19, 20):
                fala = main.FALAS_CENA_FINAL[idx]
                ui.desenhar_cena_final(surf_hd, fala, idx, 21, tick=65, chars_visiveis=20, mascotes=masc, transicao_ato_timer=6)
            ui.desenhar_creditos(surf_hd, tick=45, dados_campanha=dados_camp, idioma="pt", pagina=0)
            ui.desenhar_creditos(surf_hd, tick=60, dados_campanha=dados_camp, idioma="en", pagina=1)
            ui.desenhar_creditos(surf_sd, tick=75, dados_campanha=dados_camp, idioma="en", pagina=1)

    def test_05_creditos_scorecard_alternancia_e_extras_gating(self) -> None:
        """TAB alterna Créditos/Scorecard preservando ranks; Extras do McLovin exige Fase 11 concluída."""
        # Sem zerar a Fase 11, Extras do McLovin permanece bloqueado para alternância via modal
        self.jogo.fases_concluidas.clear()
        self.jogo.estado = main.ESTADO_MENU
        self.jogo.abrir_modal_extras()
        antes_turbo = self.jogo.extras_mclovin["turbo"]
        ev_down = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DOWN, mod=0)
        ev_ok = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0)
        with patch("pygame.event.get", return_value=[ev_down, ev_ok]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.extras_mclovin["turbo"], antes_turbo)

        # Após concluir Fase 11, ranks são preservados no Scorecard dos Créditos e Extras é liberado
        self.jogo.iniciar_fase(11)
        self.jogo.historico_ranks_run[1] = {"rank": "S", "tempo_segundos": 21.0, "tempo_formatado": "00:21.00", "pontos": 14000, "no_damage": True, "dano_sofrido": 0}
        self.jogo._concluir_vitoria_fase11()
        self.jogo._ir_para_creditos(origem="cena_final")
        self.assertEqual(self.jogo.estado, main.ESTADO_CREDITOS)
        self.assertIsNotNone(self.jogo._creditos_dados_campanha)
        self.assertTrue(self.jogo._creditos_dados_campanha["campanha_zerada"])
        self.assertIn(11, self.jogo._creditos_dados_campanha["historico_fases"])

        ev_tab = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_TAB, mod=0)
        with patch("pygame.event.get", return_value=[ev_tab]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.creditos_pagina, 1)
        self.jogo.desenhar()

        ev_space = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0)
        with patch("pygame.event.get", return_value=[ev_space]):
            self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, main.ESTADO_MENU)
        self.assertIn(11, self.jogo.fases_concluidas)

        self.jogo.abrir_modal_extras()
        with patch("pygame.event.get", return_value=[ev_down, ev_ok]):
            self.jogo.processar_eventos()
        self.assertNotEqual(self.jogo.extras_mclovin["turbo"], antes_turbo)

    def test_06_fresh_save_quero_arma_de_fogo_persiste_em_memoria_e_disco(self) -> None:
        """Sem save prévio, vencer Fase 11 ativa tem_save e preserva 'quero_arma_de_fogo' no Ato 2 e Créditos."""
        self.assertFalse(self.jogo.tem_save)
        self.assertFalse(save.existe_save())

        self.jogo.iniciar_fase(11)
        self.jogo._concluir_vitoria_fase11()
        self.assertTrue(self.jogo.tem_save)
        self.assertTrue(save.existe_save())

        self.jogo._entrar_cena_final()
        for _ in range(4):
            self.jogo.typewriter_chars = 0
            self.jogo._avancar_fala_cena_final()
        self.assertEqual(self.jogo.indice_fala_final, 4)
        self.assertIn("quero_arma_de_fogo", self.jogo.conquistas.obter_desbloqueadas())

        self.jogo._ir_para_creditos(origem="cena_final")
        self.assertIn("quero_arma_de_fogo", self.jogo.conquistas.obter_desbloqueadas())
        dados_disco = save.carregar_progresso()
        self.assertIsNotNone(dados_disco)
        self.assertIn("quero_arma_de_fogo", dados_disco["conquistas"])
        self.assertGreaterEqual(self.jogo._creditos_dados_campanha["conquistas_qtd"], 2)

    def test_07_continuar_campanha_preserva_ranks_sessoes_anteriores(self) -> None:
        """continuar_campanha() + Safe Room / vitória Fase 11 preservam ranks 1..11 no disco e Scorecard."""
        ranks_previos = {
            str(f): {
                "rank": "S" if f % 2 == 1 else "A",
                "tempo_segundos": 25.0 + f,
                "tempo_formatado": f"00:{25 + f:02d}.00",
                "pontos": 12000 + f * 100,
                "no_damage": f % 2 == 1,
                "dano_sofrido": 0 if f % 2 == 1 else 10,
            }
            for f in range(1, 11)
        }
        save.salvar_progresso(
            fase_atual=11,
            fases_concluidas=list(range(1, 11)),
            player={"vida_max": 150, "ataque": 50, "resistencia": 0.4, "vel": 2.3, "fragmentos": 10},
            ranks=ranks_previos,
        )

        jogo2 = main.Jogo(escala=1, pular_abertura=True)
        self.assertTrue(jogo2.continuar_campanha())
        self.assertEqual(jogo2.historico_ranks_run, {})

        # Salvar na Safe Room não deve apagar os ranks anteriores
        jogo2.safe_room_opcao = 1
        jogo2._executar_acao_safe_room()
        disco_safe = save.carregar_progresso()
        for f in range(1, 11):
            self.assertIn(str(f), disco_safe["ranks"])

        # Concluir Fase 11 preserva 1..10 e adiciona 11
        jogo2.iniciar_fase(11)
        jogo2._concluir_vitoria_fase11()
        jogo2._ir_para_creditos(origem="cena_final")

        disco_final = save.carregar_progresso()
        for f in range(1, 12):
            self.assertIn(str(f), disco_final["ranks"])
            self.assertIn(f, jogo2._creditos_dados_campanha["historico_fases"])

    def test_08_easter_egg_consistencia_save_sem_e_com_save(self) -> None:
        """Easter egg sem save não cria arquivo parcial; com save existente persiste fases 1..11 e ranks."""
        self.assertFalse(self.jogo.tem_save)
        self.assertFalse(save.existe_save())
        self.jogo._ativar_easter_egg_desenvolvedor()
        self.assertFalse(save.existe_save())
        self.assertFalse(self.jogo.tem_save)

        # Agora com save existente contendo rank da Fase 1
        save.salvar_progresso(
            fase_atual=2,
            fases_concluidas=[1],
            player={"vida_max": 120, "ataque": 15},
            ranks={"1": {"rank": "S", "tempo_segundos": 20.0, "tempo_formatado": "00:20.00", "pontos": 15000}},
        )
        jogo_com_save = main.Jogo(escala=1, pular_abertura=True)
        self.assertTrue(jogo_com_save.tem_save)
        jogo_com_save._ativar_easter_egg_desenvolvedor()
        dados = save.carregar_progresso()
        self.assertEqual(dados["fases_concluidas"], list(range(1, 12)))
        self.assertIn("1", dados["ranks"])

    def test_09_gamepad_modais_menu_e_sync_troca_delete_slot(self) -> None:
        """Gamepad A/B/Hat respeita modais no menu e troca/exclusão de slot sincroniza extras_mclovin."""
        old_env = os.environ.pop("FAKEID_SAVE_PATH", None)
        try:
            with patch.object(save, "caminho_absoluto", side_effect=lambda rel: os.path.join(self._tmp.name, rel)):
                save.definir_slot_ativo(1)
                # Slot 1 concluído (Fase 11)
                save.salvar_progresso(
                    fase_atual=11,
                    fases_concluidas=list(range(1, 12)),
                    player={"vida_max": 150, "ataque": 50},
                    slot=1,
                )
                self.jogo.estado = main.ESTADO_MENU
                self.jogo.atualizar_status_save(sincronizar_slot=True)
                self.assertIn(11, self.jogo.fases_concluidas)

                # Abre modal Extras e navega/alterna/fecha via Gamepad sem disparar menu_opcao=0
                self.jogo.menu_opcao = 0
                self.jogo.abrir_modal_extras()
                antes_turbo = self.jogo.extras_mclovin["turbo"]
                ev_hat_down = pygame.event.Event(pygame.JOYHATMOTION, hat=0, value=(0, -1), instance_id=0)
                ev_joy_a = pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=0)
                ev_joy_b = pygame.event.Event(pygame.JOYBUTTONDOWN, button=1, instance_id=0)
                with patch("pygame.event.get", return_value=[ev_hat_down, ev_joy_a, ev_joy_b]):
                    self.jogo.processar_eventos()
                self.assertEqual(self.jogo.estado, main.ESTADO_MENU)
                self.assertFalse(self.jogo.modal_extras_ativo)
                self.assertNotEqual(self.jogo.extras_mclovin["turbo"], antes_turbo)

                # Abre modal Slots e troca para Slot 2 (vazio) via Gamepad Hat + A
                self.jogo.abrir_modal_slots_save()
                ev_hat_right = pygame.event.Event(pygame.JOYHATMOTION, hat=0, value=(1, 0), instance_id=0)
                with patch("pygame.event.get", return_value=[ev_hat_right, ev_joy_a]):
                    self.jogo.processar_eventos()
                self.assertEqual(self.jogo.estado, main.ESTADO_MENU)
                self.assertFalse(self.jogo.modal_slots_ativo)
                self.assertEqual(save.obter_slot_ativo(), 2)
                self.assertNotIn(11, self.jogo.fases_concluidas)

                # Volta para Slot 1 e deleta Slot 1: fases_concluidas deve limpar imediatamente
                save.definir_slot_ativo(1)
                self.jogo.atualizar_status_save(sincronizar_slot=True)
                self.assertIn(11, self.jogo.fases_concluidas)
                self.jogo.abrir_modal_slots_save()
                ev_del = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_DELETE, mod=0)
                with patch("pygame.event.get", return_value=[ev_del]):
                    self.jogo.processar_eventos()
                self.assertNotIn(11, self.jogo.fases_concluidas)
        finally:
            if old_env is not None:
                os.environ["FAKEID_SAVE_PATH"] = old_env
            save.definir_slot_ativo(1)

    def test_10_toasts_conquistas_atualizam_em_cena_final_e_creditos(self) -> None:
        """Toast de conquista anima e encerra em ESTADO_CENA_FINAL e ESTADO_CREDITOS."""
        self.jogo._entrar_cena_final()
        for _ in range(4):
            self.jogo.typewriter_chars = 0
            self.jogo._avancar_fala_cena_final()
        self.assertEqual(len(self.jogo.conquistas.fila_toasts), 1)

        self.jogo.atualizar()
        self.assertIsNotNone(self.jogo.conquistas.toast_ativo)
        vida_antes = self.jogo.conquistas.toast_ativo.tempo_vida
        self.jogo.atualizar()
        self.assertLess(self.jogo.conquistas.toast_ativo.tempo_vida, vida_antes)

        self.jogo._ir_para_creditos(origem="cena_final")
        for _ in range(300):
            self.jogo.atualizar()
        self.assertIsNone(self.jogo.conquistas.toast_ativo)

    def test_11_creditos_guard_entrada_nao_dict_historico_fases(self) -> None:
        """desenhar_creditos ignora entradas corrompidas não-dict em historico_fases sem crash."""
        surf = pygame.Surface((LARGURA, ALTURA))
        dados_corrompidos = {
            "historico_fases": {
                1: "corrompido",
                "2": 123,
                3: {"rank": "S", "tempo_formatado": "00:30.00"},
            },
            "rank_geral": {"rank_final": "S", "tempo_total_formatado": "00:30.00", "pontos_total": 12000},
            "telemetria": {},
        }
        self.jogo.ui.desenhar_creditos(surf, tick=10, dados_campanha=dados_corrompidos, idioma="pt", pagina=1)


if __name__ == "__main__":
    unittest.main()
