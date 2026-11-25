"""Testes de integração do Sprint 3 (Stage 3B — Gold Master) em main.py."""

import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
import main
import save


class TestS3Integration(unittest.TestCase):
    """Cobre keybinds, 3 slots, Dojo, cameos_fundo, desafio_estilo, Codec [1]/[2] e trava Turbo."""

    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self._old_save_env = os.environ.get("FAKEID_SAVE_PATH")
        os.environ["FAKEID_SAVE_PATH"] = os.path.join(self._tmp.name, "save_test.json")
        save.definir_slot_ativo(1)
        self.jogo = main.Jogo(escala=1, pular_abertura=True)

    def tearDown(self) -> None:
        pygame.quit()
        if self._old_save_env is None:
            os.environ.pop("FAKEID_SAVE_PATH", None)
        else:
            os.environ["FAKEID_SAVE_PATH"] = self._old_save_env
        self._tmp.cleanup()

    def test_keybinds_customizados_e_4a_aba_controles(self) -> None:
        """Keybinds customizados funcionam na fase e a 4ª aba CONTROLES permite remapeamento."""
        self.jogo.estado = main.ESTADO_CONFIGURACOES
        self.jogo.config_aba = 3
        self.jogo.config_opcao = 2  # supremo
        self.jogo._executar_acao_configuracoes()
        self.assertEqual(self.jogo.acao_aguardando_tecla, "supremo")

        ev_remap = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_u, mod=0, unicode="u")
        with patch("pygame.event.get", return_value=[ev_remap]):
            self.jogo.processar_eventos()

        self.assertIsNone(self.jogo.acao_aguardando_tecla)
        self.assertEqual(self.jogo.keybinds["supremo"], "u")
        self.assertTrue(self.jogo._tecla_bate_acao(pygame.K_u, "supremo", (pygame.K_q,)))
        self.assertTrue(self.jogo._tecla_bate_acao(pygame.K_q, "supremo", (pygame.K_q,)))

    def test_3_slots_save_modal_e_troca_slot(self) -> None:
        """Modal 3 Carteiras de Identidade lista e troca o slot ativo."""
        self.jogo.estado = main.ESTADO_MENU
        self.jogo.abrir_modal_slots_save()
        self.assertTrue(self.jogo.modal_slots_ativo)
        self.assertEqual(len(self.jogo.slots_resumo_cache), 3)

        ev_dir = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RIGHT, mod=0, unicode="")
        ev_ok = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, mod=0, unicode="")
        with patch("pygame.event.get", return_value=[ev_dir, ev_ok]):
            self.jogo.processar_eventos()

        self.assertFalse(self.jogo.modal_slots_ativo)
        self.assertEqual(save.obter_slot_ativo(), 2)
        self.jogo.desenhar()

    def test_dojo_boneco_havaiano_dano_dps_combo(self) -> None:
        """Dojo 'Boneco Havaiano' calcula Último Hit, Combo, DPS e renderiza sem erro."""
        self.jogo.player.itens.append("Lâmina do Caos")
        self.jogo.player.mascotes.append("freddy")
        self.jogo.abrir_dojo(main.ESTADO_MENU)
        self.assertEqual(self.jogo.estado, main.ESTADO_DOJO)

        # Posiciona jogador ao lado do boneco e simula ataque acertando
        self.jogo.player.rect.center = (self.jogo.dojo_boneco_rect.left - 8, self.jogo.dojo_boneco_rect.centery)
        self.jogo.player.atacando = True
        self.jogo.player.tempo_ataque = 10
        self.jogo.player.hitbox_ataque = self.jogo.dojo_boneco_rect.copy()

        self.jogo._atualizar_dojo()
        self.assertGreater(self.jogo.dojo_ultimo_hit, 0)
        self.assertEqual(self.jogo.dojo_combo, 1)
        self.assertGreater(self.jogo.dojo_dps, 0.0)
        self.jogo.desenhar()

    def test_cameos_fundo_sem_colisao_e_surf_grading(self) -> None:
        """cameos_fundo são desenhados sem colisão e surf_grading é aplicado sem erros."""
        self.jogo.iniciar_fase(1)
        self.jogo.estado = main.ESTADO_FASE
        cameos = self.jogo.level_data.get("cameos_fundo", [])
        self.assertGreaterEqual(len(cameos), 1)
        for c in cameos:
            self.assertFalse(c.get("colisao", True))
        self.jogo.desenhar()

    def test_desafio_estilo_e_selo_scorecard(self) -> None:
        """desafio_estilo validado soma bônus de pontos e exibe selo no Scorecard."""
        self.jogo.iniciar_fase(2)  # Fase 2: sem_dash
        self.jogo.usou_dash_fase = False
        cumprido, desafio = self.jogo._avaliar_desafio_estilo()
        self.assertTrue(cumprido)
        self.assertIsNotNone(desafio)
        self.jogo.desafio_estilo_cumprido = True
        self.jogo.estado = main.ESTADO_VITORIA
        self.jogo.desenhar()

    def test_codec_escolhas_1_e_2_sem_pausar_combate(self) -> None:
        """Teclas [1]/[2] respondem às escolhas rápidas do Codec durante ESTADO_FASE."""
        self.jogo.iniciar_fase(1)
        self.jogo.estado = main.ESTADO_FASE
        self.jogo.gerenciador_codec.ativo = True
        self.jogo.gerenciador_codec.opcoes_ativas = [
            {"tecla": "1", "texto": "Opção 1", "resposta": {"locutor": "McLovin", "texto": "Foi!"}},
            {"tecla": "2", "texto": "Opção 2", "resposta": {"locutor": "McLovin", "texto": "Não!"}},
        ]
        ev_1 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_1, mod=0, unicode="1")
        with patch("pygame.event.get", return_value=[ev_1]):
            self.jogo.processar_eventos()

        self.assertEqual(self.jogo.estado, main.ESTADO_FASE)
        self.assertEqual(self.jogo.gerenciador_codec.opcoes_ativas, [])

    def test_trava_hall_da_fama_no_modo_turbo(self) -> None:
        """Modo Turbo ativo impede abertura de registro de recorde no Hall da Fama."""
        self.jogo.iniciar_fase(1)
        self.jogo.speedrun_ativo = True
        self.jogo.extras_mclovin["turbo"] = True
        self.jogo.dados_rank_atual = {"pontos": 99999, "tempo_formatado": "00:10", "rank": "S"}
        self.jogo._concluir_transicao_vitoria_fase()
        self.assertEqual(self.jogo.estado, main.ESTADO_VITORIA)

    def test_onboarding_diegetico_desaparece_apos_2_execucoes(self) -> None:
        """Prompt diegético desaparece após 2 execuções da ação."""
        self.jogo._disparar_prompt_diegetico("arma", "[TAB] Trocar Arma")
        self.assertEqual(self.jogo.prompt_diegetico_ativo, "[TAB] Trocar Arma")
        self.jogo._registrar_uso_prompt_diegetico("arma")
        self.assertEqual(self.jogo.prompt_diegetico_ativo, "[TAB] Trocar Arma")
        self.jogo._registrar_uso_prompt_diegetico("arma")
        self.assertEqual(self.jogo.prompt_diegetico_ativo, "")

    def test_safe_room_gags_cafeinado_e_inspecionar_rg(self) -> None:
        """Sala Segura 5.5 ativa Modo Cafeinado no 2º gole e inspeciona RG com [I]."""
        self.jogo.estado = main.ESTADO_SAFE_ROOM
        self.jogo.safe_room_opcao = 0
        vel_antes = self.jogo.player.vel
        self.jogo._executar_acao_safe_room()
        self.assertFalse(self.jogo.safe_room_cafeinado)
        self.jogo._executar_acao_safe_room()
        self.assertTrue(self.jogo.safe_room_cafeinado)
        self.assertGreater(self.jogo.player.vel, vel_antes)

        ev_i = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_i, mod=0, unicode="i")
        with patch("pygame.event.get", return_value=[ev_i]):
            self.jogo.processar_eventos()
        self.assertTrue(self.jogo.safe_room_rg_inspecionado)


if __name__ == "__main__":
    unittest.main()
