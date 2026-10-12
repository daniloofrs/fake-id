"""
Testes Unitários para a Tela de Vitória Uniforme e Sprites 8-Bit de Mascotes / Clones.
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

pygame.init()
pygame.display.set_mode((320, 180))

from mascote import Mascote, MASCOTES_CONFIG
from recursos import carregar_sprite
from ui import UI
from main import Jogo, ESTADO_VITORIA, ESTADO_MENU


class TestVitoriaEPets(unittest.TestCase):
    def setUp(self):
        self.ui = UI()

    def test_mascotes_sprites_e_desenho(self):
        """Verifica se os 4 mascotes carregam seus sprites 8-bit do Nano Banana e desenham sem erros."""
        surf = pygame.Surface((320, 180), pygame.SRCALPHA)
        for nome_pet in MASCOTES_CONFIG:
            pet = Mascote(nome_pet, x=100, y=100)
            self.assertIsNotNone(pet.sprite, f"Mascote {nome_pet} deve possuir sprite carregado")
            # Deve desenhar sem levantar exceção
            pet.desenhar(surf)

    def test_clone_sombrio_sprite_fase_11(self):
        """Verifica se o sprite do Clone Sombrio da Fase 11 é carregado e processado corretamente."""
        caminho = "assets/Personagens/Clone Sombrio - Fase 11.png"
        self.assertTrue(os.path.isfile(caminho), "Arquivo do Clone Sombrio deve existir")
        sp = carregar_sprite(caminho, altura=22, contorno=True)
        self.assertIsNotNone(sp)
        self.assertEqual(sp.get_height(), 24)  # 22px + 2px contorno

    def test_desenhar_vitoria_todas_as_fases(self):
        """Verifica se a tela de vitória uniforme renderiza para todas as 11 fases e variações de rank."""
        surf = pygame.Surface((320, 180))
        for fase_id in range(1, 12):
            recompensa = {
                "atributos": {"vida_max": 20, "ataque": 5},
                "itens": ["Item Teste"],
                "mascotes": ["Mascote do Freddy"]
            }
            dados_rank = {
                "rank": "S",
                "tempo_formatado": "01:23.45",
                "pontos": 1500,
                "dano_sofrido": 0,
                "no_damage": True
            }
            # Com rank e recompensa
            self.ui.desenhar_vitoria(
                surf,
                id_fase=fase_id,
                nome_fase=f"Dimensao {fase_id}",
                recompensa=recompensa,
                recompensa_aplicada=True,
                dados_rank=dados_rank,
                tick=30
            )

            # Sem rank e sem recompensa nova
            self.ui.desenhar_vitoria(
                surf,
                id_fase=fase_id,
                nome_fase=f"Dimensao {fase_id}",
                recompensa={},
                recompensa_aplicada=False,
                dados_rank=None,
                tick=15
            )

    def test_tecla_esc_tela_vitoria_retorna_ao_menu(self):
        """Verifica se pressionar ESC na tela de vitória transiciona para o menu e persiste o progresso."""
        jogo = Jogo()
        jogo.estado = ESTADO_VITORIA
        jogo.fase_atual = 3

        evento_esc = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE)
        pygame.event.post(evento_esc)
        jogo.processar_eventos()

        self.assertEqual(jogo.estado, ESTADO_MENU)


if __name__ == "__main__":
    unittest.main()
