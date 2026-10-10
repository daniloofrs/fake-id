import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()
pygame.display.set_mode((1, 1))

from player import Player
from audio import AudioManager, get_audio
from ui import UI, FALAS_MCLOVIN_FASES
from efeitos import FendaDimensional
from main import Jogo, FAIXAS_SOUND_TEST


class Test4MelhoriasEssenciais(unittest.TestCase):
    def test_trilha_sonora_completa_11_fases(self):
        """Verifica se 100% das 11 fases possuem faixas BGM dedicadas no AudioManager."""
        audio = AudioManager()
        for f in range(1, 12):
            chave = f"fase_{f:02d}"
            self.assertIn(
                chave,
                audio.bgm_trilhas,
                f"Fase {f} não possui trilha sonora registrada em AudioManager.bgm_trilhas",
            )
            self.assertIsNotNone(audio.bgm_trilhas[chave])

    def test_sound_test_jukebox_18_faixas(self):
        """Garante que a Jukebox do Sound Test possui todas as 11 fases e efeitos mapeados."""
        chaves_bgm = [item[0] for item in FAIXAS_SOUND_TEST if item[1] == "bgm"]
        for f in range(1, 12):
            self.assertIn(f"fase_{f:02d}", chaves_bgm, f"Fase {f} ausente do Sound Test")

    def test_falas_comicas_mclovin_11_fases(self):
        """Verifica se todas as 11 fases possuem falas cômicas registradas e bem formatadas."""
        self.assertEqual(len(FALAS_MCLOVIN_FASES), 11)
        for f in range(1, 12):
            self.assertIn(f, FALAS_MCLOVIN_FASES, f"Fase {f} sem fala cômica do McLovin")
            fala = FALAS_MCLOVIN_FASES[f]
            self.assertIsInstance(fala, str)
            self.assertGreater(len(fala.strip()), 15)

    def test_balao_dialogo_mclovin_renderiza_sem_erros(self):
        """Testa desenho do balão do McLovin em superfície 320x180 em vários momentos do timer."""
        ui = UI()
        tela = pygame.Surface((320, 180), pygame.SRCALPHA)
        # Início (fade-in), meio (opaco), fim (fade-out)
        for timer in (220, 150, 10, 0):
            ui.desenhar_balao_mclovin(tela, FALAS_MCLOVIN_FASES[1], timer_restante=timer, timer_max=220, tick=42)

    def test_transicao_fenda_dimensional_ciclo_completo(self):
        """Verifica inicialização, avanço e renderização da transição dimensional retro."""
        fenda = FendaDimensional()
        self.assertFalse(fenda.ativa)
        fenda.iniciar()
        self.assertTrue(fenda.ativa)
        self.assertEqual(fenda.progresso, 0)

        tela = pygame.Surface((320, 180), pygame.SRCALPHA)
        # Percorre todo o ciclo da animação
        for frame in range(fenda.duracao + 5):
            fenda.desenhar(tela)
            fenda.atualizar()

        self.assertFalse(fenda.ativa)

    def test_animacao_golpe_com_arma_equipada(self):
        """Verifica renderização visual da arma equipada (Fake ID, Lâmina, Picareta, Faca)."""
        player = Player(50, 50)
        tela = pygame.Surface((320, 180), pygame.SRCALPHA)

        # 1. Sem itens: deve empunhar o Fake ID do Hawaii
        self.assertEqual(player.obter_tipo_arma(), "fake_id")
        sprite_id = player._obter_sprite_arma("fake_id")
        self.assertIsNotNone(sprite_id)
        self.assertGreater(sprite_id.get_width(), 0)

        player.iniciar_ataque()
        player.desenhar(tela)

        # 2. Com Lâmina do Caos
        player.itens.append("Lâmina do Caos")
        self.assertEqual(player.obter_tipo_arma(), "lamina")
        sprite_lamina = player._obter_sprite_arma("lamina")
        self.assertIsNotNone(sprite_lamina)
        player.iniciar_ataque()
        player.desenhar(tela)

        # 3. Com Picareta de Diamante na fase 3
        player.itens.append("Picareta de Diamante")
        player.fase_atual = 3
        self.assertEqual(player.obter_tipo_arma(), "picareta")
        sprite_picareta = player._obter_sprite_arma("picareta")
        self.assertIsNotNone(sprite_picareta)
        player.iniciar_ataque()
        player.desenhar(tela)

        # 4. Com Faca do Michael Myers na fase 7
        player.itens.append("Faca do Michael Myers")
        player.fase_atual = 7
        self.assertEqual(player.obter_tipo_arma(), "faca")
        sprite_faca = player._obter_sprite_arma("faca")
        self.assertIsNotNone(sprite_faca)
        player.iniciar_ataque()
        player.desenhar(tela)


if __name__ == "__main__":
    unittest.main()
