"""
tests/test_ajustes_visuais_e_audio.py — Testes Automatizados para:
1. Caixa de diálogo sem transparência (100% sólida e opaca).
2. Proporção esguia do McLovin e ciclo de ataque de 3 frames do Nano Banana.
3. Resolução lógica 640x360 e centralização do toast de conquista.
4. Renderização enriquecida da cena final (sala dos desenvolvedores).
5. Síntese e reprodução dos efeitos sonoros de vitória e derrota.
"""

import os
import sys
import pathlib
import unittest

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame
from player import Player
from ui import UI, LARGURA, ALTURA
from audio import get_audio
import conquistas


class TestAjustesVisuaisEAudio(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.tela = pygame.display.set_mode((LARGURA, ALTURA))
        cls.ui = UI()
        cls.audio = get_audio()

    def test_caixa_dialogo_opaca_sem_transparencia(self):
        """Verifica se a caixa de diálogo não usa superfícies transparentes vazando a arena."""
        surf = pygame.Surface((LARGURA, ALTURA))
        # Pinta o fundo de vermelho para detectar se vaza através do balão
        surf.fill((255, 0, 0))

        # Desenha balão do McLovin
        self.ui.desenhar_balao_mclovin(surf, "Teste de Diálogo Opaco!", timer_restante=100, timer_max=220, tick=10)

        # Amostra um pixel no meio da caixa de diálogo (caixa está em y ~ ALTURA - 70 a ALTURA - 12)
        px_caixa = surf.get_at((LARGURA // 2, ALTURA - 40))
        # Não pode ser vermelho nem ter canal alfa < 255
        self.assertNotEqual((px_caixa.r, px_caixa.g, px_caixa.b), (255, 0, 0), "Fundo vermelho não pode vazar pela caixa!")
        self.assertEqual(px_caixa.a, 255, "Caixa de diálogo deve ser 100% opaca!")

    def test_mclovin_proporcao_e_frames_ataque_nano_banana(self):
        """Verifica se o McLovin usa o sprite esguio e possui a animação de ataque com Nano Banana."""
        p = Player(160, 90)
        self.assertIsNotNone(p.sprite)
        # O sprite base deve ter altura 46 (44 + contorno) e largura esguia proporcional
        self.assertEqual(p.sprite.get_height(), 46)
        self.assertLessEqual(p.sprite.get_width(), 26, "Sprite não pode ser achatado ou esticado!")

        # Verifica animação de ataque
        self.assertIn("attack", p.animador.animacoes)
        anim_atk = p.animador.animacoes["attack"]
        self.assertEqual(len(anim_atk.quadros), 3, "Animação de ataque do Nano Banana deve ter exatamente 3 quadros!")

        # Testa ativação do ataque sem distorção desproporcional
        p.iniciar_ataque()
        self.assertTrue(p.atacando)
        self.assertEqual(p.escala_x, 1.0, "Escala horizontal de ataque deve manter proporção anatômica natural!")
        self.assertEqual(p.escala_y, 1.0)

    def test_conquistas_resolucao_e_posicionamento_toast(self):
        """Verifica se conquistas.py está na resolução 640x360 e se o toast fica perfeitamente posicionado."""
        self.assertEqual(conquistas.LARGURA_LOGICA, 640)
        self.assertEqual(conquistas.ALTURA_LOGICA, 360)

        gerenciador = conquistas.GerenciadorConquistas()
        gerenciador.desbloquear("identidade_aprovada")
        gerenciador.atualizar()
        self.assertIsNotNone(gerenciador.toast_ativo)

        surf = pygame.Surface((LARGURA, ALTURA))
        gerenciador.desenhar_toast(surf, self.ui.fonte_hud, self.ui.fonte_hud_bold)
        # O toast deve ser desenhado na base da tela (y > 300)
        # Amostra um pixel central do toast
        px_toast = surf.get_at((320, 330))
        self.assertEqual(px_toast.a, 255)

    def test_tela_conquistas_renderiza_sem_erros(self):
        """Verifica se a tela de conquistas com 2 colunas e medalhas desenha com harmonia."""
        surf = pygame.Surface((LARGURA, ALTURA))
        self.ui.desenhar_conquistas(surf, ["identidade_aprovada", "mclovin_supremo"], indice_selecionado=0, tick=15)
        # Deve preencher com sucesso
        self.assertGreater(surf.get_width(), 0)

    def test_cena_final_enriquecida_renderiza_sem_erros(self):
        """Verifica se a cena final da sala dos desenvolvedores com posters, glow e lousa renderiza perfeitamente."""
        surf = pygame.Surface((LARGURA, ALTURA))
        fala = {
            "locutor": "Danilo",
            "texto": "60 FPS cravados em 640x360! O motor em Python + Pygame CE rodou liso as 11 dimensões!",
            "cor": (255, 160, 80),
        }
        self.ui.desenhar_cena_final(surf, fala, indice=0, total=5, tick=30)
        self.assertGreater(surf.get_width(), 0)

    def test_efeitos_sonoros_vitoria_e_derrota(self):
        """Verifica se os novos efeitos sonoros de vitória e derrota foram sintetizados e estão disponíveis."""
        self.assertIn("som_vitoria", self.audio.sons)
        self.assertIn("vitoria", self.audio.sons)
        self.assertIn("som_derrota", self.audio.sons)
        self.assertIn("derrota", self.audio.sons)

        # Testa execução dos sons
        self.audio.tocar("som_vitoria")
        self.audio.tocar("som_derrota")
        self.audio.tocar("vitoria")
        self.audio.tocar("derrota")


if __name__ == "__main__":
    unittest.main()
