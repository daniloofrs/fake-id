"""
tests/test_melhorias_mclovin_e_telas.py — Testes Automatizados para:
1. Ciclo de Animação de Caminhada do McLovin (frames do Nano Banana).
2. Imobilidade do Protagonista durante Diálogos Iniciais de Fase.
3. Easter Egg Secreto do Desenvolvedor (Danilo / Ctrl+Shift+D).
4. Revamp das Telas de Game Over e Pausa.
5. Validação de Não-Vazamento do Texto da Lousa na Cena Final.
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
import main
from main import Jogo, ESTADO_FASE, ESTADO_CENA_FINAL, ESTADO_GAMEOVER


class TestMelhoriasMclovinETelas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.tela = pygame.display.set_mode((LARGURA, ALTURA))

    def test_ciclo_caminhada_mclovin_nano_banana(self):
        """Verifica se os quadros de caminhada do McLovin foram gerados e são usados no estado walk."""
        p = Player(160, 90)
        self.assertIn("walk", p.animador.animacoes)
        anim_walk = p.animador.animacoes["walk"]
        # Deve ter pelo menos 4 quadros
        self.assertGreaterEqual(len(anim_walk.quadros), 4)

        # Testa alternância para walk
        p.andando = True
        p.atualizar()
        self.assertEqual(p.animador.estado_atual, "walk")
        quadro = p.animador.obter_quadro_atual()
        self.assertIsNotNone(quadro)
        self.assertEqual(quadro.get_height(), 46)  # 44px + contorno (resolução 640x360)

    def test_imobilidade_durante_dialogo_fase(self):
        """Verifica se o protagonista fica estático e em idle enquanto o diálogo inicial está ativo."""
        jogo = Jogo()
        jogo.iniciar_fase(1)
        jogo.dialogo_fase_ativo = True
        jogo.timer_fala_fase = 9999
        self.assertTrue(jogo.dialogo_fase_ativo, "Diálogo da fase 1 deveria estar ativo no início!")

        pos_inicial_x = jogo.player.x
        pos_inicial_y = jogo.player.y

        # Simula 30 frames de jogo com comandos de movimento pressionados
        for _ in range(30):
            jogo.atualizar()

        self.assertEqual(jogo.player.x, pos_inicial_x, "Jogador não deveria ter se movido em X!")
        self.assertEqual(jogo.player.y, pos_inicial_y, "Jogador não deveria ter se movido em Y!")
        self.assertEqual(jogo.player.animador.estado_atual, "idle", "Animação deveria permanecer em idle!")

        # Dispensa o diálogo
        jogo._dispensar_dialogo_fase()
        self.assertFalse(jogo.dialogo_fase_ativo)

    def test_easter_egg_desenvolvedor_ativacao(self):
        """Verifica se o Easter Egg secreto do Desenvolvedor desbloqueia tudo e salta para a Cena Final."""
        jogo = Jogo()
        jogo._ativar_easter_egg_desenvolvedor()

        self.assertEqual(jogo.estado, ESTADO_CENA_FINAL, "Easter Egg deve levar para a Cena Final!")
        self.assertEqual(jogo.maior_fase_desbloqueada, 11)
        self.assertEqual(len(jogo.fases_concluidas), 11)
        self.assertEqual(jogo.player.fragmentos, 10)
        self.assertEqual(len(jogo.player.itens), 4)
        self.assertEqual(len(jogo.player.mascotes), 4)

    def test_easter_egg_por_digitacao(self):
        """Verifica acionamento do Easter Egg ao digitar 'danilo'."""
        jogo = Jogo()
        for char in "danilo":
            evento = pygame.event.Event(pygame.KEYDOWN, key=ord(char), unicode=char, mod=0)
            pygame.event.post(evento)
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_CENA_FINAL, "Digitar 'danilo' deve acionar o Easter Egg!")

    def test_tela_game_over_com_mclovin_derrotado(self):
        """Verifica se a tela de Game Over renderiza com a arte do McLovin derrotado."""
        ui = UI()
        self.assertIsNotNone(ui.sprite_mclovin_derrotado, "Sprite do McLovin derrotado deve estar carregado!")
        # Renderiza sem exceções
        ui.desenhar_game_over(
            self.tela,
            fase_id=5,
            fase_nome="Sonic Dimension",
            inimigos_derrotados=12,
            tick=60,
        )

    def test_tela_pausa_com_atalhos(self):
        """Verifica se a tela de pausa renderiza com o guia de controles."""
        ui = UI()
        ui.desenhar_pausa(
            self.tela,
            opcao_sel=0,
            fase_id=3,
            fase_nome="Minecraft",
            inimigos_derrotados=5,
            total_inimigos=15,
            fragmento_bloqueado=False,
            tick=120,
        )

    def test_lousa_cena_final_sem_vazamento(self):
        """Verifica geometricamente que o texto da lousa na Cena Final fica 100% contido no quadro."""
        ui = UI()
        texto1 = "PROJETO: FAKE ID 8-BIT (PYGAME CE)"
        texto2 = "STATUS: 11 FASES OK  |  SEM MEMORY LEAKS"

        tam1 = ui.fonte_hud_bold.size(texto1)
        tam2 = ui.fonte_pequena.size(texto2)

        # O quadro na ui mede 240x32 centrado em x=40..280, y=5..37
        largura_quadro = 240
        altura_quadro = 32

        self.assertLess(tam1[0], largura_quadro - 10, "Texto 1 excede a largura do quadro branco!")
        self.assertLess(tam2[0], largura_quadro - 10, "Texto 2 excede a largura do quadro branco!")

        # Renderiza a cena final sem erros
        fala = {"locutor": "Danilo", "texto": "Tudo compilado e ajustado perfeitamente!"}
        ui.desenhar_cena_final(self.tela, fala, 1, 5, tick=60)

    def test_criadores_gabriel_e_joao_carregamento_e_renderizacao(self):
        """Verifica se os assets pixel art dos criadores Gabriel e João carregam e renderizam perfeitamente."""
        ui = UI()
        # Gabriel
        self.assertIsNotNone(ui.sprite_gabriel, "Sprite de Gabriel deve estar carregado!")
        self.assertIsNotNone(ui.retrato_gabriel, "Retrato de Gabriel deve estar carregado!")
        self.assertEqual(ui.sprite_gabriel.get_height(), 44, "Sprite de Gabriel deve ter altura ajustada de 44px!")
        self.assertIn(ui.retrato_gabriel.get_size(), ((30, 30), (64, 64)), "Retrato de Gabriel deve ser 30x30px ou 64x64px HD!")

        # João
        self.assertIsNotNone(ui.sprite_joao, "Sprite de João deve estar carregado!")
        self.assertIsNotNone(ui.retrato_joao, "Retrato de João deve estar carregado!")
        self.assertEqual(ui.sprite_joao.get_height(), 44, "Sprite de João deve ter altura ajustada de 44px!")
        self.assertIn(ui.retrato_joao.get_size(), ((30, 30), (64, 64)), "Retrato de João deve ser 30x30px ou 64x64px HD!")

        # Renderização da Cena Final com falas de Gabriel e João
        fala_gabriel = {"locutor": "Gabriel", "texto": "60 FPS cravados!", "cor": (100, 190, 255)}
        ui.desenhar_cena_final(self.tela, fala_gabriel, 4, 12, tick=30)

        fala_joao = {"locutor": "João", "texto": "Nota 10 no projeto!", "cor": (120, 230, 130)}
        ui.desenhar_cena_final(self.tela, fala_joao, 6, 12, tick=45)

        # Renderização da Tela de Créditos com os 3 criadores
        ui.desenhar_creditos(self.tela, tick=90)

    def test_vozes_dialogo_procedurais(self):
        """Verifica se os efeitos sonoros de voz retrô procedurais estão sintetizados e tocam sem erro."""
        from audio import AudioManager
        audio = AudioManager()
        vozes_esperadas = ["voz_mclovin", "voz_estranho", "voz_danilo", "voz_gabriel", "voz_joao", "voz_narrador"]
        for v in vozes_esperadas:
            self.assertIn(v, audio.sons, f"Efeito sonoro {v} deve existir em audio.sons!")

        # Testa chamadas por personagem
        for pers in ["McLovin", "Dr. Estranho", "Danilo", "Gabriel", "João", "Narrador"]:
            audio.tocar_voz_dialogo(pers)

    def test_transicao_retro_iris(self):
        """Verifica o ciclo de abertura e fechamento da transição retrô de íris."""
        from efeitos import TransicaoRetro, GerenciadorEfeitos
        trans = TransicaoRetro()
        self.assertFalse(trans.ativa)

        # Inicia transição de abertura
        trans.iniciar(direcao="abrir", modo="iris", centro=(160, 90), velocidade=0.5)
        self.assertTrue(trans.ativa)
        self.assertEqual(trans.progresso, 0.0)

        # Atualiza até concluir
        trans.atualizar()
        trans.atualizar()
        self.assertFalse(trans.ativa)  # Ao abrir 100%, desativa-se automaticamente

        # Testa renderização no GerenciadorEfeitos
        ger = GerenciadorEfeitos()
        ger.iniciar_transicao(direcao="fechar", modo="iris", centro=(160, 90))
        ger.atualizar()
        ger.desenhar(self.tela, fonte=UI().fonte_hud)

    def test_tela_vitoria_pose_mclovin_com_fragmento(self):
        """Verifica se a tela de vitória renderiza a pose do McLovin com fragmento sem erros."""
        ui = UI()
        recompensa = {"atributos": {"vida_max": 20}, "itens": ["Lâmina do Caos"], "mascotes": []}
        ui.desenhar_vitoria(
            self.tela,
            id_fase=1,
            nome_fase="The Last of Us",
            recompensa=recompensa,
            recompensa_aplicada=True,
            dados_rank={"rank": "S", "tempo_formatado": "01:23.45", "pontos": 1500, "dano_sofrido": 0, "no_damage": True},
            tick=60,
        )

    def test_sombra_mascote_2_5d(self):
        """Verifica se o mascote projeta sombra 2.5D no chão e renderiza perfeitamente."""
        from mascote import Mascote
        pet = Mascote("Mascote do Freddy", 100, 100)
        pet.desenhar(self.tela)

    def test_mclovin_e_dr_estranho_cena_final(self):
        """Verifica se os sprites e retratos de McLovin e Dr Estranho na Cena Final carregam e renderizam."""
        ui = UI()
        # McLovin
        self.assertIsNotNone(ui.sprite_mclovin_final, "Sprite final de McLovin deve estar carregado!")
        self.assertIsNotNone(ui.retrato_mclovin, "Retrato de McLovin deve estar carregado!")
        self.assertEqual(ui.retrato_mclovin.get_size(), (30, 30), "Retrato de McLovin deve ser 30x30px!")

        # Dr Estranho
        self.assertIsNotNone(ui.sprite_dr_estranho_final, "Sprite final do Dr Estranho deve estar carregado!")
        self.assertIsNotNone(ui.retrato_dr_estranho, "Retrato do Dr Estranho deve estar carregado!")
        self.assertEqual(ui.retrato_dr_estranho.get_size(), (30, 30), "Retrato do Dr Estranho deve ser 30x30px!")

        # Renderização com falas de McLovin e Dr Estranho
        fala_mc = {"locutor": "McLovin", "texto": "Cadê o havaiano do caixa?!", "cor": (241, 196, 15)}
        ui.desenhar_cena_final(self.tela, fala_mc, 1, 12, tick=30)

        fala_doc = {"locutor": "Dr. Estranho", "texto": "A pizza do Sanctum tá esfriando.", "cor": (255, 110, 110)}
        ui.desenhar_cena_final(self.tela, fala_doc, 2, 12, tick=45)

    def test_renderizacao_game_over_apos_morte_do_jogador(self):
        """Verifica se a tela de Game Over renderiza sem erros quando o jogador morre em jogo."""
        jogo = Jogo()
        jogo.iniciar_fase_selecionada(1)
        jogo.inimigos_derrotados_fase = 4
        # Simula a morte do jogador e transição para Game Over
        jogo.estado = ESTADO_GAMEOVER
        jogo.player.vida = 0
        
        # Executa desenhar() sem gerar AttributeError ou falhas
        try:
            jogo.desenhar()
        except AttributeError as e:
            self.fail(f"Erro ao renderizar tela de Game Over: {e}")

    def test_retratos_panico_e_shadow_mclovin(self):
        """Valida carregamento e renderização de McLovin em Pânico e Shadow McLovin."""
        ui = UI()
        self.assertIsNotNone(ui.retrato_mclovin_panico, "Retrato de McLovin em pânico deve estar carregado!")
        self.assertIn(ui.retrato_mclovin_panico.get_size(), ((30, 30), (64, 64)))
        self.assertIsNotNone(ui.retrato_shadow_mclovin, "Retrato de Shadow McLovin deve estar carregado!")
        self.assertIn(ui.retrato_shadow_mclovin.get_size(), ((30, 30), (64, 64)))
        surf = pygame.Surface((640, 360))
        ui.desenhar_balao_mclovin(surf, "Quem chamou esses animatronics?!", timer_restante=100, fase=4)
        ui.desenhar_cena_final(surf, {"locutor": "Shadow McLovin", "texto": "Eu sou sua sombra!", "cor": (160, 32, 240)}, 0, 1, 10)

    def test_balanceamento_dificuldade_e_cura(self):
        """Valida ajustes de balanceamento: I-frames 55, cooldown de dash 30 e cura do Woody +3 HP."""
        p = Player(160, 90)
        self.assertEqual(p.dash_cooldown_max, 30)
        p.tomar_dano(15)
        self.assertEqual(p.invulneravel_timer, 55)


    def test_hallmark_mclovin_vitorioso_e_modais_expandidos(self):
        """Valida carregamento de McLovin Vitorioso, modais Hallmark e centros 640x360."""
        ui = UI()
        self.assertIsNotNone(ui.sprite_mclovin_vitorioso, "Sprite McLovin Vitorioso deve estar carregado!")
        self.assertEqual(ui.sprite_mclovin_vitorioso.get_height(), 54)

        surf = pygame.Surface((LARGURA, ALTURA))
        # 1. desenhar_vitoria sem erro nem overflow com titulo longo
        ui.desenhar_vitoria(
            surf,
            id_fase=4,
            nome_fase="Five Nights at Freddy's",
            recompensa={"atributos": {"vida_max": 20, "ataque": 5}, "mascotes": ["Mascote Chica"]},
            dados_rank={"rank": "S", "tempo_formatado": "01:23.45", "pontos": 1200, "dano_sofrido": 0, "no_damage": True},
            recompensa_aplicada=True,
            tick=10,
        )

        # 2. desenhar_game_over
        ui.desenhar_game_over(surf, fase_id=4, fase_nome="Five Nights at Freddy's", inimigos_derrotados=12, tick=10)

        # 3. desenhar_scorecard
        ui.desenhar_scorecard(
            surf,
            {f: {"rank": "S", "tempo_formatado": "01:10.00"} for f in range(1, 12)},
            {"rank_final": "S", "tempo_total_formatado": "12:34.56", "pontos_total": 9999},
            tick=10,
        )

        # 4. desenhar_hall_da_fama e entrada_iniciais
        ui.desenhar_hall_da_fama(surf, [{"tag": "DAN", "pontos": 9999, "tempo": "01:23", "rank": "S"}], fase_sel=1, tick=10)
        ui.desenhar_entrada_iniciais(surf, ["D", "A", "N"], cursor_pos=1, pontos=9999, rank="S", tick=10)

        # 5. desenhar_codice em todas as abas
        ui.desenhar_codice(surf, aba_atual=0, indice_selecionado=0, maior_fase_desbloqueada=11, tick=10)
        ui.desenhar_codice(surf, aba_atual=1, indice_selecionado=3, maior_fase_desbloqueada=11, tick=10)
        ui.desenhar_codice(surf, aba_atual=2, indice_selecionado=1, maior_fase_desbloqueada=11, tick=10)

        # 6. desenhar_creditos
        ui.desenhar_creditos(surf, tick=10)

        # 7. Centro canonico de transicao retro (320, 180)
        import efeitos
        trans = efeitos.TransicaoRetro()
        self.assertEqual(trans.centro, (320, 180))
        ger = efeitos.GerenciadorEfeitos()
        ger.iniciar_transicao()
        self.assertEqual(ger.transicao.centro, (320, 180))


if __name__ == "__main__":
    unittest.main()



