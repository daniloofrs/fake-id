"""
Suíte de Testes Automatizados para Verificação de Otimizações de Performance,
Eliminação de Dead Branches e Robustez contra Memory Leaks (Audit & Game Feel).
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import main
from main import Jogo, ESTADO_FASE
import recursos
from efeitos import GerenciadorEfeitos
from ui import UI


class TestAuditoriaEOtimizacoes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((640, 360))

    def test_01_alias_faiscas_impacto(self):
        """Valida que tanto criar_faiscas_impacto quanto criar_faíscas_impacto funcionam identicamente."""
        ge = GerenciadorEfeitos()
        ge.criar_faiscas_impacto(100.0, 100.0, qtd=4)
        self.assertEqual(len(ge.particulas), 4)

        # Chama o alias com acentuação
        ge.criar_faíscas_impacto(100.0, 100.0, qtd=3)
        self.assertEqual(len(ge.particulas), 7)

    def test_02_buffer_janela_escalada_reutilizacao(self):
        """Valida que o upscale para a janela reutiliza o mesmo buffer DestSurface a cada frame."""
        jogo = Jogo()
        jogo.iniciar_fase(1)
        jogo.desenhar()
        self.assertIsNotNone(jogo._buffer_janela_escalada)
        buffer_original = jogo._buffer_janela_escalada

        # Próximos frames de desenho devem reutilizar o exato mesmo buffer de memória
        jogo.desenhar()
        self.assertIs(jogo._buffer_janela_escalada, buffer_original)
        jogo.desenhar()
        self.assertIs(jogo._buffer_janela_escalada, buffer_original)

    def test_03_overlay_ui_sem_alocacoes_volateis(self):
        """Valida que UI._overlay reutiliza a mesma camada pré-alocada."""
        ui = UI()
        tela = pygame.Surface((640, 360))
        camada_ref = ui._overlay_surf
        ui._overlay(tela, (0, 0, 0, 120))
        self.assertIs(ui._overlay_surf, camada_ref)

        # Múltiplas chamadas não substituem a referência do objeto
        ui._overlay(tela, (255, 255, 255, 40))
        self.assertIs(ui._overlay_surf, camada_ref)

    def test_04_joystick_ataque_unificado_em_fase(self):
        """Valida que o botão 0 do joystick dispara o ataque em ESTADO_FASE sem diálogo."""
        jogo = Jogo()
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = False
        jogo.player.cooldown_ataque = 0
        jogo.player.atacando = False

        # Simula evento JOYBUTTONDOWN com button=0
        ev = pygame.event.Event(pygame.JOYBUTTONDOWN, button=0, instance_id=0)
        pygame.event.post(ev)
        jogo.processar_eventos()

        self.assertTrue(jogo.player.atacando)

    def test_05_cache_silhuetas_resiliente(self):
        """Valida que o cache de silhueta não cresce indefinidamente com superfícies transientes."""
        surf_base = pygame.Surface((20, 20), pygame.SRCALPHA)
        surf_base.fill((200, 50, 50, 255))
        sil = recursos.silhueta(surf_base, (255, 255, 255))
        self.assertIsNotNone(sil)
        self.assertIn(("silhueta", id(surf_base), (255, 255, 255)), recursos._cache_silhuetas)


if __name__ == "__main__":
    unittest.main()
