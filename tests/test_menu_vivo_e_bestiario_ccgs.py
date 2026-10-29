"""
test_menu_vivo_e_bestiario_ccgs.py — Testes automatizados seguindo o padrão
Claude Code Game Studios (CCGS) para o Menu Principal Vivo & Bestiário Animado (4 Quadros).
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import codice
import idiomas
import recursos
from ui import UI, MAPA_SPRITES_BESTIARIO


class TestMenuVivoEBestiarioCCGS(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))
        cls.ui = UI()

    def test_01_codice_bestiario_campos_ccgs_completos(self) -> None:
        """Verifica se todas as 11 entradas de BESTIARIO possuem velocidade_aprox, bgm_tema e comentario_mclovin."""
        self.assertEqual(len(codice.BESTIARIO), 11)
        for idx, item in enumerate(codice.BESTIARIO, start=1):
            self.assertEqual(item.fase_minima, idx)
            self.assertTrue(hasattr(item, "velocidade_aprox"), f"Falta velocidade_aprox em {item.nome}")
            self.assertGreater(item.velocidade_aprox, 0.0)
            self.assertTrue(hasattr(item, "bgm_tema"), f"Falta bgm_tema em {item.nome}")
            self.assertTrue(item.bgm_tema.startswith("fase_"), f"bgm_tema inválido em {item.nome}")
            self.assertTrue(hasattr(item, "comentario_mclovin"), f"Falta comentario_mclovin em {item.nome}")
            self.assertGreater(len(item.comentario_mclovin.strip()), 10, f"Comentário vazio em {item.nome}")

    def test_02_mapa_sprites_bestiario_carrega_4_frames_para_todos_11_inimigos(self) -> None:
        """Garante que os 11 inimigos do Bestiário (incluindo Fase 11 Clone Sombrio) carregam 4 frames de caminhada."""
        for fase_id in range(1, 12):
            caminho = MAPA_SPRITES_BESTIARIO.get(fase_id)
            self.assertIsNotNone(caminho, f"Fase {fase_id} sem caminho em MAPA_SPRITES_BESTIARIO")
            frames = self.ui._obter_frames_walk_bestiario(caminho, altura=38)
            self.assertIsNotNone(frames, f"Frames None para fase {fase_id} ({caminho})")
            self.assertGreaterEqual(len(frames), 4, f"Fase {fase_id} deveria ter 4 frames de walk, obteve {len(frames)}")

    def test_03_desenhar_codice_tres_modos_animacao_e_daltonismo(self) -> None:
        """Renderiza o Bestiário nos 3 modos (Walk 4Q, Idle, Hit-Flash) e em paletas de daltonismo sem erros."""
        surf = pygame.Surface((640, 360))
        for modo_dalt in ("padrao", "protanopia", "deuteranopia", "tritanopia"):
            self.ui.definir_modo_daltonico(modo_dalt)
            for modo_anim in (0, 1, 2):
                for idx_inimigo in (0, 4, 10):
                    self.ui.desenhar_codice(
                        surf,
                        aba_atual=0,
                        indice_selecionado=idx_inimigo,
                        maior_fase_desbloqueada=11,
                        tick=24,
                        modo_anim=modo_anim,
                    )
        self.ui.definir_modo_daltonico("padrao")

    def test_04_desenhar_menu_vivo_contextual_todas_opcoes(self) -> None:
        """Verifica se o Menu Principal Vivo renderiza o horizonte 3D, fenda e dicas contextuais para as 9 opções."""
        surf = pygame.Surface((640, 360))
        dados_save_mock = {"fase_atual": 6, "player": {"fragmentos": 5}}
        for idioma in ("pt", "en"):
            idiomas.definir_idioma(idioma)
            for opt in range(9):
                self.ui.desenhar_menu(
                    surf,
                    tick=opt * 15 + 10,
                    opcao_selecionada=opt,
                    tem_save=True,
                    dados_save=dados_save_mock,
                )
        idiomas.definir_idioma("pt")

    def test_05_museu_sala_retro_anima_inimigos_com_walk_frames(self) -> None:
        """Verifica se a aba Museu da Sala Retrô renderiza todos os 16 exemplares usando walk cycle nos inimigos."""
        surf = pygame.Surface((640, 360))
        for item_idx in range(16):
            self.ui.desenhar_sound_test_e_museu(
                surf,
                aba=1,
                item_sel=item_idx,
                tocando="menu",
                tick=16,
            )


if __name__ == "__main__":
    unittest.main()
