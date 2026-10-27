"""
test_expansoes_arcade_fullhd.py — Testes das Expansões Arcade e Resolução Full HD
Valida:
1. Resolução Full HD nativa 1920x1080 (320x180 escalado 6x).
2. Síntese e disparo dos 4 SFX de Mascotes (Freddy, Tails, Woody, Dino).
3. Expressões dinâmicas do McLovin no HUD (4 estados 8-bit).
4. Vitrine e pedestais holográficos do Códice Multiversal.
5. Modo Arcade Extra "Maratona Multiversal" (ondas de campeões e pontuação).
"""

from __future__ import annotations

import os
import unittest
import pygame

# Inicialização headless para testes automatizados
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
pygame.init()

from audio import AudioManager, get_audio
from main import Jogo, CAMPEOES_MARATONA, ESTADO_FASE, ESTADO_SOUND_TEST, ESTADO_INICIAIS_ARCADE
from player import Player
from mascote import Mascote
from ui import UI, MAPA_SPRITES_BESTIARIO, MASCOTES_CORES
import save


class TestExpansoesArcadeFullHD(unittest.TestCase):
    def setUp(self) -> None:
        self.jogo = Jogo(escala=3)
        self.ui = UI()
        self.audio = get_audio()

    def tearDown(self) -> None:
        pass

    # 1. Teste de Resolução Nativa Full HD 1920x1080
    def test_resolucao_full_hd_nativa(self) -> None:
        self.assertEqual(self.jogo.escala, 3)
        self.assertEqual(self.jogo.largura_janela, 1920)
        self.assertEqual(self.jogo.altura_janela, 1080)
        self.assertEqual(self.jogo.tela_virtual.get_size(), (640, 360))

    # 2. Teste dos 4 Novos SFX Procedurais dos Mascotes
    def test_sfx_mascotes_presentes_e_disparaveis(self) -> None:
        chaves_pets = ["pet_freddy", "pet_tails", "pet_woody", "pet_dino"]
        for chave in chaves_pets:
            self.assertIn(chave, self.audio.sons, f"SFX '{chave}' não encontrado no AudioManager!")
            self.assertIsNotNone(self.audio.sons[chave])

        # Testa chamada dos sons
        for chave in chaves_pets:
            self.audio.tocar(chave)

    # 3. Teste de Integração dos SFX nas ações dos Mascotes
    def test_mascotes_acionamento_sfx(self) -> None:
        player = Player(100, 100)
        player.vida = 80
        player.vida_max = 100

        # Freddy: disparo de projétil
        freddy = Mascote("Mascote do Freddy", 100, 100)
        freddy.timer_acao = 90
        from enemy import Enemy
        ini = Enemy(140, 100, vida=30)
        projeteis = freddy.atualizar(player.x, player.y, 0, 1, [ini], player, [])
        self.assertGreater(len(projeteis), 0, "Mascote Freddy deveria ter gerado projétil!")

        # Woody: regeneração passiva
        woody = Mascote("Mascote do Woody", 100, 100)
        woody.timer_acao = 180
        vida_antes = player.vida
        woody.atualizar(player.x, player.y, 0, 1, [], player, [])
        self.assertGreater(player.vida, vida_antes, "Mascote Woody deveria ter curado 1 HP!")

        # Dino: mordida
        dino = Mascote("Mascote de Dinossauro", 100, 100)
        dino.timer_acao = 90
        ini_perto = Enemy(110, 100, vida=30)
        vida_ini_antes = ini_perto.vida
        dino.atualizar(player.x, player.y, 0, 1, [ini_perto], player, [])
        self.assertLess(ini_perto.vida, vida_ini_antes, "Mascote Dino deveria ter desferido mordida!")

    # 4. Teste das Expressões Faciais Dinâmicas do McLovin no HUD
    def test_expressoes_rosto_mclovin_hud(self) -> None:
        player = Player(100, 100)
        surf = pygame.Surface((320, 180), pygame.SRCALPHA)

        # 4.1 Estado Confiante (HP >= 70%)
        player.vida = 90
        player.vida_max = 100
        player.timer_rosto_anim = 0
        self.ui._desenhar_retrato_mclovin(surf, player, x=2, y=1)

        # 4.2 Estado Smirk / Crítico (timer_rosto_anim > 0)
        player.iniciar_ataque()
        player.registrar_acerto("inimigo_1")
        self.assertGreater(player.timer_rosto_anim, 0)
        self.ui._desenhar_retrato_mclovin(surf, player, x=2, y=1)

        # 4.3 Estado Tenso (30% <= HP < 70%)
        player.timer_rosto_anim = 0
        player.vida = 50
        self.ui._desenhar_retrato_mclovin(surf, player, x=2, y=1)

        # 4.4 Estado Pânico Crítico (HP < 30%)
        player.vida = 15
        self.ui._desenhar_retrato_mclovin(surf, player, x=2, y=1)

        # Renderização do HUD completo
        self.ui.desenhar_hud(surf, player, id_fase=1, nome_fase="The Last of Us")

    # 5. Teste da Vitrine e Pedestais Holográficos do Códice
    def test_vitrine_pedestais_codice(self) -> None:
        surf = pygame.Surface((320, 180))

        # Testa as 3 abas do Códice
        for aba in (0, 1, 2):
            self.ui.desenhar_codice(
                surf,
                maior_fase_desbloqueada=11,
                aba_atual=aba,
                indice_selecionado=0,
                tick=60,
            )

        self.assertEqual(len(MAPA_SPRITES_BESTIARIO), 11)
        self.assertIn("Mascote do Freddy", MASCOTES_CORES)

    # 6. Teste da Maratona Multiversal (20 Ondas com Inimigos Variados)
    def test_maratona_multiversal_fluxo(self) -> None:
        self.assertEqual(len(CAMPEOES_MARATONA), 20, "A Maratona deve possuir exatamente 20 hordas!")

        # Inicia a Maratona
        self.jogo.iniciar_maratona()
        self.assertTrue(self.jogo.modo_maratona)
        self.assertEqual(self.jogo.onda_maratona, 1)
        # Onda 1 possui 2 infectados
        self.assertEqual(len(self.jogo.inimigos), 2)
        self.assertEqual(self.jogo.inimigos[0].tipo, "infectado")
        self.assertEqual(self.jogo.inimigos[1].tipo, "infectado")

        # Simula derrota de todos os inimigos da Onda 1
        for ini in self.jogo.inimigos:
            ini.ativo = False
        self.jogo.atualizar()
        self.assertGreater(self.jogo.pontos_maratona, 0)

        # Simula espera do timer para Onda 2 (3 inimigos: 2 infectados + 1 draugr)
        self.jogo.timer_proxima_onda = 1
        self.jogo.atualizar()
        self.assertEqual(self.jogo.onda_maratona, 2)
        self.assertEqual(len(self.jogo.inimigos), 3)
        tipos_onda_2 = {i.tipo for i in self.jogo.inimigos}
        self.assertIn("infectado", tipos_onda_2)
        self.assertIn("guerreiro_nordico", tipos_onda_2)

        # Testa a Onda Final 20 (Chefe Shadow McLovin Supremo + generais)
        self.jogo._spawna_horda_maratona(20)
        self.assertEqual(len(self.jogo.inimigos), 13)
        self.assertIsNotNone(self.jogo.chefe)
        self.assertEqual(self.jogo.chefe.tipo, "shadow_mclovin")

        # Simula HUD da Maratona
        self.jogo.desenhar_cenario_e_entidades()

    # 7. Teste das 11 Trilhas Temáticas Dimensionais
    def test_bgm_11_fases_tematicas(self) -> None:
        trilhas = self.audio.obter_lista_trilhas()
        self.assertIn("menu", trilhas)
        self.assertIn("vitoria", trilhas)
        for i in range(1, 12):
            chave = f"fase_{i:02d}"
            self.assertIn(chave, trilhas, f"Trilha BGM '{chave}' deve existir no AudioManager!")
            self.assertIsNotNone(self.audio.bgm_trilhas[chave])

    # 8. Teste de Volume Padrão Calibrado em 70%
    def test_volume_padrao_setenta_porcento(self) -> None:
        self.assertAlmostEqual(self.audio.volume_geral, 0.7, places=2)
        self.assertAlmostEqual(self.audio.volume_bgm, 0.7, places=2)
        self.assertAlmostEqual(self.audio.volume_sfx, 0.7, places=2)
        self.assertAlmostEqual(self.jogo.volume_geral, 0.7, places=2)
        self.assertAlmostEqual(self.jogo.volume_bgm, 0.7, places=2)
        self.assertAlmostEqual(self.jogo.volume_sfx, 0.7, places=2)

    # 9. Teste do Novo SFX de Inimigo Derrotado
    def test_sfx_inimigo_derrotado_ao_abater(self) -> None:
        self.assertIn("inimigo_derrotado", self.audio.sons)
        self.assertIsNotNone(self.audio.sons["inimigo_derrotado"])

        from enemy import Enemy
        self.jogo.iniciar_fase(1)
        ini = Enemy(100, 100, vida=10)
        ini.ativo = True
        ini.tomar_dano(20, (0, 0), self.jogo.paredes)
        self.jogo._verificar_morte_inimigo(ini)
        self.assertFalse(ini.ativo)

    # 10. Teste de Diálogo Seguro (Tempo Ilimitado de Leitura sem Perseguição/Dano)
    def test_dialogo_fase_sem_pressa_e_dispensa(self) -> None:
        self.jogo.iniciar_fase(1)
        self.jogo.dialogo_fase_ativo = True
        self.jogo.timer_fala_fase = 9999
        self.assertTrue(self.jogo.dialogo_fase_ativo)
        self.assertGreater(self.jogo.timer_fala_fase, 1000)

        # Salva posições iniciais dos inimigos
        posicoes_iniciais = [(ini.rect.x, ini.rect.y) for ini in self.jogo.inimigos]
        vida_jogador_antes = self.jogo.player.vida

        # Atualiza múltiplos quadros: nenhum inimigo deve se mover ou ferir o jogador
        for _ in range(5):
            self.jogo.atualizar()

        for idx, ini in enumerate(self.jogo.inimigos):
            self.assertEqual((ini.rect.x, ini.rect.y), posicoes_iniciais[idx])
        self.assertEqual(self.jogo.player.vida, vida_jogador_antes)

        # Pressionar ESPAÇO dispensa o diálogo e inicia o combate com segurança
        evento_espaco = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        pygame.event.post(evento_espaco)
        self.jogo.processar_eventos()
        self.assertFalse(self.jogo.dialogo_fase_ativo)


if __name__ == "__main__":
    unittest.main()
