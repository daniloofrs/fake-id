import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

import recursos
from ui import UI, LARGURA, ALTURA
from main import Jogo, FALAS_CENA_FINAL, ESTADO_CENA_FINAL, ESTADO_CREDITOS

class TestCenaFinalCinematica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def test_carregamento_backgrounds_cena_final(self):
        """Valida que os backgrounds da cena final sao carregados com tamanho 640x360."""
        bg_uniesp = recursos.carregar_fundo_cena_final_uniesp()
        bg_vacuo = recursos.carregar_fundo_cena_final_vacuo()
        self.assertIsNotNone(bg_uniesp, "Fundo da UNIESP deve carregar com sucesso")
        self.assertIsNotNone(bg_vacuo, "Fundo do Vacuo deve carregar com sucesso")
        self.assertEqual(bg_uniesp.get_size(), (LARGURA, ALTURA))
        self.assertEqual(bg_vacuo.get_size(), (LARGURA, ALTURA))

    def test_desenhar_cena_final_com_chars_visiveis(self):
        """Testa renderizacao parcial por efeito typewriter sem excecao."""
        ui = UI()
        surface = pygame.Surface((LARGURA, ALTURA))
        fala = FALAS_CENA_FINAL[0]
        ui.desenhar_cena_final(surface, fala, 0, len(FALAS_CENA_FINAL), tick=10, chars_visiveis=20)
        ui.desenhar_cena_final(surface, fala, 0, len(FALAS_CENA_FINAL), tick=10, chars_visiveis=-1)
        self.assertEqual(surface.get_size(), (LARGURA, ALTURA))

    def test_desenhar_todos_os_atos_da_cena_final(self):
        """Testa a renderizacao de cada fala dos 3 Atos da cena final sem falhas ou tofus."""
        ui = UI()
        surface = pygame.Surface((LARGURA, ALTURA))
        total = len(FALAS_CENA_FINAL)
        # Ato 1 (0..3), Ato 2 (4..18), Ato 3 (19..20)
        indices_para_testar = [0, 2, 3, 4, 8, 12, 18, 19, 20]
        for idx in indices_para_testar:
            fala = FALAS_CENA_FINAL[idx]
            ui.desenhar_cena_final(surface, fala, idx, total, tick=60, chars_visiveis=len(fala["texto"]))
            self.assertEqual(surface.get_size(), (LARGURA, ALTURA))

    def test_typewriter_e_skip_no_jogo(self):
        """Testa que main.py incrementa chars e permite fast-skip via espaco."""
        jogo = Jogo()
        jogo.estado = ESTADO_CENA_FINAL
        jogo.indice_fala_final = 0
        jogo.typewriter_chars = 0

        # Atualizar deve incrementar typewriter_chars
        jogo.atualizar()
        self.assertGreater(jogo.typewriter_chars, 0, "Typewriter deve avancar caracteres a cada frame")

        # Pressionar Espaço enquanto digita deve completar o texto instantaneamente
        texto_atual = FALAS_CENA_FINAL[0]["texto"]
        evento_espaco = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE, mod=0)
        pygame.event.post(evento_espaco)
        jogo.processar_eventos()
        self.assertGreaterEqual(jogo.typewriter_chars, len(texto_atual), "Espaco no meio da digitacao deve completar o texto")
        self.assertEqual(jogo.indice_fala_final, 0, "Ainda nao deve ter avancado de fala")

        # Pressionar Espaço com texto completo deve avancar para a proxima fala
        pygame.event.post(evento_espaco)
        jogo.processar_eventos()
        self.assertEqual(jogo.indice_fala_final, 1, "Espaco com texto completo deve avancar a fala")
        self.assertEqual(jogo.typewriter_chars, 0, "Typewriter deve reiniciar para a nova fala")

if __name__ == "__main__":
    unittest.main()
