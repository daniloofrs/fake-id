"""
Testes unitários para o Modo Apresentação / Proteção de Atalhos de Demonstração.
Garante que jogadores comuns não acionem cheats por engano e que os atalhos
funcionem com 100% de fidelidade quando o modo for ativado com Ctrl+Shift+P.
"""
import os
import sys
import unittest

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

DIRETORIO_RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if DIRETORIO_RAIZ not in sys.path:
    sys.path.insert(0, DIRETORIO_RAIZ)

from main import Jogo, ESTADO_FASE, ESTADO_CENA_FINAL, LARGURA_LOGICA, ALTURA_LOGICA


class TestModoApresentacao(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()

    @classmethod
    def tearDownClass(cls):
        pygame.quit()

    def setUp(self):
        self.jogo = Jogo()
        self.jogo.janela = pygame.display.set_mode((LARGURA_LOGICA, ALTURA_LOGICA))

    def test_01_atalhos_bloqueados_por_padrao(self):
        """Sem o atalho Ctrl+Shift+P, as teclas F8, F9, F10 e M são ignoradas."""
        self.assertFalse(self.jogo.modo_apresentacao_ativo)
        self.assertFalse(self.jogo.god_mode)

        # Simula F8 sem Ctrl+Shift+P
        evento_f8 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F8, mod=0)
        pygame.event.post(evento_f8)
        self.jogo.processar_eventos()
        self.assertFalse(self.jogo.god_mode, "F8 não deve ativar God Mode sem o Modo Apresentação!")

        # Simula M sem Ctrl+Shift+P
        evento_m = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m, mod=0)
        pygame.event.post(evento_m)
        self.jogo.processar_eventos()
        self.assertFalse(self.jogo.audio_mutado, "M não deve mutar sem o Modo Apresentação!")

    def test_02_ativacao_e_desativacao_com_ctrl_shift_p(self):
        """Ctrl+Shift+P ativa e desativa o modo apresentação com segurança."""
        mod_ctrl_shift = pygame.KMOD_CTRL | pygame.KMOD_SHIFT
        evento_ativar = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_p, mod=mod_ctrl_shift)
        pygame.event.post(evento_ativar)
        self.jogo.processar_eventos()

        self.assertTrue(self.jogo.modo_apresentacao_ativo, "Ctrl+Shift+P deve ativar o Modo Apresentação!")
        self.assertGreater(self.jogo.timer_toast_apresentacao, 0)
        self.assertIn("ATIVADO", self.jogo.msg_toast_apresentacao)

        # Desativação
        pygame.event.post(evento_ativar)
        self.jogo.processar_eventos()
        self.assertFalse(self.jogo.modo_apresentacao_ativo, "Ctrl+Shift+P deve desativar o Modo Apresentação!")
        self.assertIn("DESATIVADO", self.jogo.msg_toast_apresentacao)

    def test_03_god_mode_f8_e_salvaguarda_vida(self):
        """Com modo apresentação ativo, F8 ativa God Mode e recupera vida/estamina."""
        self.jogo.modo_apresentacao_ativo = True
        self.jogo.iniciar_fase(1)

        evento_f8 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F8, mod=0)
        pygame.event.post(evento_f8)
        self.jogo.processar_eventos()

        self.assertTrue(self.jogo.god_mode, "F8 deve ligar o God Mode!")

        # Simula dano extremo e cooldown de dash
        self.jogo.player.vida = 5
        self.jogo.player.dash_cooldown = 40
        self.jogo.atualizar()

        # O God Mode deve recuperar para valor seguro e zerar cooldown
        self.assertEqual(self.jogo.player.vida, self.jogo.player.vida_max, "God mode deve regenerar a vida do jogador!")
        self.assertEqual(self.jogo.player.dash_cooldown, 0, "God mode deve zerar cooldown de dash!")

    def test_04_salto_de_fase_f9_e_cena_final_f10(self):
        """F9 salta para a próxima fase e F10 transporta para a cena final da UNIESP."""
        self.jogo.modo_apresentacao_ativo = True
        self.jogo.iniciar_fase(3)

        # F9 avança de fase
        evento_f9 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F9, mod=0)
        pygame.event.post(evento_f9)
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.portal_transicao_fase_alvo, 4, "F9 deve avançar para a fase seguinte!")

        # F10 vai para a cena final
        evento_f10 = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_F10, mod=0)
        pygame.event.post(evento_f10)
        self.jogo.processar_eventos()
        self.assertEqual(self.jogo.estado, ESTADO_CENA_FINAL, "F10 deve transportar para a Cena Final!")

    def test_05_mute_rapido_m(self):
        """Tecla M muta e desmuta instantaneamente quando o modo estiver ativo."""
        self.jogo.modo_apresentacao_ativo = True
        self.jogo.volume_geral = 0.8
        self.jogo.audio.definir_volume_geral(0.8)

        evento_m = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_m, mod=0)
        pygame.event.post(evento_m)
        self.jogo.processar_eventos()

        self.assertTrue(self.jogo.audio_mutado, "M deve mutar o áudio!")
        self.assertEqual(self.jogo.audio.volume_geral, 0.0)

        # Segundo pressionamento restaura
        pygame.event.post(evento_m)
        self.jogo.processar_eventos()

        self.assertFalse(self.jogo.audio_mutado, "Segundo M deve desmutar o áudio!")
        self.assertEqual(self.jogo.audio.volume_geral, 0.8)

    def test_06_renderizacao_hud_apresentacao(self):
        """Renderiza o badge e o toast do modo apresentação sem erros na surface."""
        surface = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA))
        self.jogo.modo_apresentacao_ativo = True
        self.jogo.god_mode = True
        self.jogo.audio_mutado = True
        self.jogo.timer_toast_apresentacao = 60
        self.jogo.msg_toast_apresentacao = "TESTE DE HUD APRESENTACAO"

        # Não deve lançar nenhuma exceção
        self.jogo._desenhar_hud_apresentacao(surface)


if __name__ == "__main__":
    unittest.main()
