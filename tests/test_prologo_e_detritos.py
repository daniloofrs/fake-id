"""
Suíte de Testes Automatizados para Prólogo (Fase 0), Detritos Físicos ('Juice')
e Transição Dimensional com o Portal do Dr. Estranho.
"""

import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import main
from main import Jogo, ESTADO_VIDEO_INTRO, ESTADO_TRANSICAO_PORTAL, ESTADO_FASE, carregar_dados_fase
import levels.level_00 as level_00
from efeitos import DetritoFisico, GerenciadorEfeitos
import recursos


class TestPrologoEDetritos(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        if pygame.display.get_surface() is None:
            pygame.display.set_mode((640, 360))

    def test_01_schema_fase_00_declarativo(self):
        """Valida que level_00.py respeita 100% o SCHEMA.md."""
        dados = level_00.LEVEL_DATA
        self.assertEqual(dados["id"], 0)
        self.assertIn("Quarto de Fogell", dados["nome"])
        self.assertIsInstance(dados["paredes"], list)
        self.assertTrue(len(dados["paredes"]) >= 4)
        self.assertIn("spawn_jogador", dados)
        self.assertIn("objetivo", dados)
        self.assertEqual(dados["objetivo"]["tipo"], "coletar_fragmento")
        self.assertIn("Fake ID", dados["objetivo"]["nome"])
        self.assertIn("inimigos", dados)
        self.assertIn("recompensa", dados)
        self.assertEqual(dados["recompensa"]["atributos"], {})

    def test_02_carregar_dados_fase_0(self):
        """Testa o escalonamento 2.0x de carregar_dados_fase(0)."""
        dados = carregar_dados_fase(0)
        self.assertEqual(dados["id"], 0)
        self.assertTrue(len(dados["paredes"]) >= 4)
        # Verifica se o spawn foi escalado
        sx, sy = dados["spawn_jogador"]
        self.assertEqual((sx, sy), (level_00.LEVEL_DATA["spawn_jogador"][0] * 2, level_00.LEVEL_DATA["spawn_jogador"][1] * 2))

    def test_03_detrito_fisico_movimento_e_repique(self):
        """Testa física do detrito: gravidade, repique e fade."""
        d = DetritoFisico(
            x=100.0,
            y=100.0,
            vx=2.0,
            vy=1.0,
            tipo_detrito="lego",
            cor=(255, 0, 0),
            tempo_vida=60,
            gravidade=0.2,
        )
        d.chao_y = 105.0  # Chão virtual próximo para testar repique
        y_inicial = d.y
        d.atualizar()
        self.assertGreater(d.y, y_inicial)
        self.assertGreater(d.x, 100.0)

        # Força colisão com solo virtual
        d.y = 106.0
        d.vy = 2.0
        d.atualizar()
        # Após repicar, velocidade vertical deve inverter (negativa) ou diminuir
        self.assertEqual(d.repiques, 1)
        self.assertLess(d.vy, 0.0)

        # Desenho em surface
        surf = pygame.Surface((320, 180), pygame.SRCALPHA)
        d.desenhar(surf)
        self.assertTrue(d.ativa)

    def test_04_gerenciador_efeitos_criar_detritos_morte(self):
        """Valida que criar_dissipacao_inimigo gera detritos temáticos na lista de detritos."""
        ge = GerenciadorEfeitos()
        ge.criar_dissipacao_inimigo(120.0, 80.0, tipo="soldado_plastico")
        self.assertGreater(len(ge.detritos), 0)
        # O tipo para soldado_plastico é lego
        self.assertEqual(ge.detritos[0].tipo, "lego")

        # Atualiza e limpa detritos
        ge.atualizar()
        self.assertTrue(ge.detritos[0].ativa)
        ge.limpar_boss_efeitos()
        self.assertEqual(len(ge.detritos), 0)

    def test_05_recursos_gerar_quarto_e_portal(self):
        """Valida que os geradores visuais criam surfaces de dimensões corretas."""
        quarto = recursos.gerar_fundo_quarto_fogell((640, 360))
        self.assertIsNotNone(quarto)
        self.assertEqual(quarto.get_size(), (640, 360))

        portal = recursos.carregar_portal_dr_estranho((128, 128), angulo=45.0)
        self.assertIsNotNone(portal)
        self.assertGreater(portal.get_width(), 0)

        frame = recursos.carregar_frame_video_intro(1)
        self.assertIsNotNone(frame)
        self.assertEqual(frame.get_size(), (640, 360))

    def test_06_fluxo_jogo_fase_0_e_transicao_portal(self):
        """Testa a integração no motor Jogo: iniciar Fase 0 e transição de portal."""
        jogo = Jogo()
        jogo.iniciar_fase(0)
        self.assertEqual(jogo.fase_atual, 0)
        self.assertIsNotNone(jogo.fundo_imagem)
        self.assertEqual(jogo.fundo_imagem.get_size(), (640, 360))
        self.assertEqual(jogo.estado, ESTADO_FASE)

        # Testa ativação da transição de portal para Fase 1
        jogo.iniciar_transicao_portal(1)
        self.assertEqual(jogo.estado, ESTADO_TRANSICAO_PORTAL)
        self.assertEqual(jogo.portal_transicao_fase_alvo, 1)
        self.assertEqual(jogo.portal_transicao_timer, 110)

        # Atualiza um frame da transição
        jogo.atualizar()
        self.assertEqual(jogo.portal_transicao_timer, 109)

    def test_07_fluxo_4_atos_com_video_ato_1(self):
        """Valida que iniciar_nova_campanha inicia no Prólogo (Fase 0) e, ao concluir, passa pelos Atos 1..4 até o portal da Fase 1."""
        jogo = Jogo()
        jogo.iniciar_nova_campanha()
        self.assertEqual(jogo.estado, ESTADO_FASE)
        self.assertEqual(jogo.fase_atual, 0)

        # Concluir o Prólogo inicia os 4 Atos em vídeo (Ato 1)
        jogo._concluir_transicao_vitoria_fase()
        self.assertEqual(jogo.estado, main.ESTADO_INTRO)
        self.assertEqual(jogo.intro_quadro, 0)
        self.assertEqual(jogo.video_intro_frame, 1)

        # Renderiza o Ato 1 com o vídeo e legenda embaixo sem erros
        jogo.desenhar()

        # Simula fim do vídeo do Ato 1 -> deve avançar automaticamente para o Ato 2 (quadro 1)
        jogo.video_intro_subframe = 144.0
        jogo.atualizar()
        self.assertEqual(jogo.estado, main.ESTADO_INTRO)
        self.assertEqual(jogo.intro_quadro, 1)

        # Renderiza Ato 2, avança para Ato 3 e Ato 4
        jogo.desenhar()
        jogo.intro_quadro = 2
        jogo.desenhar()
        jogo.intro_quadro = 3
        jogo.desenhar()

        # Simula tecla Espaço no Ato 4 -> deve iniciar a transição de portal para a Fase 1
        ev = pygame.event.Event(pygame.KEYDOWN, key=pygame.K_SPACE)
        pygame.event.post(ev)
        jogo.processar_eventos()
        self.assertEqual(jogo.estado, ESTADO_TRANSICAO_PORTAL)
        self.assertEqual(jogo.portal_transicao_fase_alvo, 1)

    def test_08_videos_atos_2_3_4_e_progressao_automatica(self):
        """Valida o carregamento dos quadros de vídeo dos Atos 2, 3 e 4 e o avanço automático até a Fase 1."""
        for ato in (2, 3, 4):
            f_ini = recursos.carregar_frame_video_intro(1, ato=ato)
            f_fim = recursos.carregar_frame_video_intro(192, ato=ato)
            self.assertIsNotNone(f_ini, f"Frame inicial do Ato {ato} não encontrado")
            self.assertIsNotNone(f_fim, f"Frame final do Ato {ato} não encontrado")
            self.assertEqual(f_ini.get_size(), (640, 360))
            self.assertEqual(f_fim.get_size(), (640, 360))

        jogo = Jogo()
        jogo.iniciar_nova_campanha()
        jogo._concluir_transicao_vitoria_fase()
        # Ato 1 -> Ato 2
        jogo.video_intro_subframe = 144.0
        jogo.atualizar()
        self.assertEqual(jogo.intro_quadro, 1)
        self.assertEqual(jogo.video_intro_frame, 1)

        # Ato 2 -> Ato 3 (após 192 frames)
        jogo.video_intro_subframe = 192.0
        jogo.atualizar()
        self.assertEqual(jogo.intro_quadro, 2)
        self.assertEqual(jogo.video_intro_frame, 1)

        # Ato 3 -> Ato 4 (após 192 frames)
        jogo.video_intro_subframe = 192.0
        jogo.atualizar()
        self.assertEqual(jogo.intro_quadro, 3)
        self.assertEqual(jogo.video_intro_frame, 1)

        # Ato 4 -> Transição Portal para Fase 1 (após 192 frames)
        jogo.video_intro_subframe = 192.0
        jogo.atualizar()
        self.assertEqual(jogo.estado, ESTADO_TRANSICAO_PORTAL)
        self.assertEqual(jogo.portal_transicao_fase_alvo, 1)

    def test_09_portal_prologo_fora_das_paredes_e_no_chao(self):
        """Garante que o portal (objetivo), spawn e caixa de treino na Fase 0 não colidem com paredes e ficam no chão."""
        dados = carregar_dados_fase(0)
        paredes = [pygame.Rect(*p) for p in dados["paredes"]]

        obj = dados["objetivo"]
        rect_portal = pygame.Rect(obj["x"], obj["y"], obj["largura"], obj["altura"])
        # O portal deve ficar no chão central (tapete, y >= 200 em 640x360), nunca em cima da mesa/computador
        self.assertGreaterEqual(rect_portal.centery, 200)
        for p in paredes:
            self.assertFalse(rect_portal.colliderect(p), f"Portal {rect_portal} colide com a parede {p}")

        sx, sy = dados["spawn_jogador"]
        rect_player = pygame.Rect(0, 0, 24, 32)
        rect_player.center = (sx, sy)
        for p in paredes:
            self.assertFalse(rect_player.colliderect(p), f"Spawn do jogador {rect_player} colide com a parede {p}")
        self.assertFalse(rect_player.colliderect(rect_portal), "Spawn do jogador não deve sobrepor o portal")

        for ini in dados["inimigos"]:
            rect_ini = pygame.Rect(0, 0, 24, 28)
            rect_ini.center = (ini["x"], ini["y"])
            for p in paredes:
                self.assertFalse(rect_ini.colliderect(p), f"Inimigo {rect_ini} colide com a parede {p}")

    def test_10_escala_visual_personagem_e_caixa_no_quarto_fase_0(self):
        """Valida que o McLovin e a Caixa de Treino usam escala ampliada compatível com o quarto na Fase 0 e 1.0x nas demais."""
        jogo = Jogo()
        jogo.iniciar_fase(0)
        ex, ey = jogo.player.obter_escala_visual()
        self.assertAlmostEqual(ex, 1.85, places=2)
        self.assertAlmostEqual(ey, 1.85, places=2)
        self.assertEqual(jogo.player.rect.size, (24, 32))

        # Caixa de treino deve ter sprite ampliado (56px base + 2px contorno = 58px) para o quarto
        self.assertEqual(len(jogo.inimigos), 1)
        caixa = jogo.inimigos[0]
        self.assertEqual(caixa.tipo, "caixa_treino")
        if caixa.sprite is not None:
            self.assertEqual(caixa.sprite.get_height(), 58)

        # Ao avançar para a Fase 1, a escala visual do jogador deve voltar ao padrão 1.0x
        jogo.iniciar_fase(1)
        ex1, ey1 = jogo.player.obter_escala_visual()
        self.assertAlmostEqual(ex1, 1.0, places=2)
        self.assertAlmostEqual(ey1, 1.0, places=2)




if __name__ == "__main__":
    unittest.main()
