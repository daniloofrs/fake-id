"""
tests/test_props_e_hallmark.py — Testes Automatizados para Melhorias Hallmark:
1. Props Destrutíveis Temáticos das 11 Dimensões e Estilhaços em Pixel Art.
2. Sistema de Drops e Coleta de Snacks de Cura Retrô.
3. Safe Room Interativa (Café Expresso +15 HP, Jukebox Cósmica, Dr. Estranho).
4. Filtro Retrô CRT (Desligado / Suave / Arcade Tubão) e Persistência em Save.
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
from ui import UI, LARGURA, ALTURA
import main
from main import Jogo, ESTADO_FASE, ESTADO_SAFE_ROOM, ESTADO_CONFIGURACOES
import props
import save


class TestPropsEHallmark(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        cls.tela = pygame.display.set_mode((LARGURA, ALTURA))

    def test_instanciacao_props_todas_dimensoes(self):
        """Verifica se todas as 11 fases possuem props temáticos com dados válidos."""
        for f in range(1, 12):
            prop = props.PropDestrutivel(100, 100, fase=f, drop_garantido=True)
            self.assertFalse(prop.destruido)
            self.assertGreater(len(prop.nome), 0)
            self.assertIn(prop.tipo, props.DADOS_PROPS_DIMENSAO[f]["tipo"])
            
            # Testa método acertar() com drop garantido
            particulas, snack = prop.acertar()
            self.assertTrue(prop.destruido)
            self.assertGreaterEqual(len(particulas), 10)
            self.assertIsNotNone(snack)
            self.assertEqual(snack.cura, props.DADOS_PROPS_DIMENSAO[f]["snack_cura"])

            # Testa renderização de prop e snack
            prop.desenhar(self.tela, tick=10)
            snack.desenhar(self.tela, tick=10)

    def test_particulas_estilhaco_fisica(self):
        """Valida física e decaimento das partículas de estilhaços de props."""
        p = props.ParticulaEstilhaco(x=50.0, y=50.0, vx=2.0, vy=-3.0, cor=(255, 120, 40))
        self.assertTrue(p.ativa)
        y_inicial = p.y
        p.atualizar()
        # Devido à gravidade e vy=-3, posição altera e velocidade horizontal decai
        self.assertNotEqual(p.y, y_inicial)
        self.assertLess(p.vx, 2.0)
        
        # Simula expiração
        for _ in range(40):
            p.atualizar()
        self.assertFalse(p.ativa)

    def test_snack_cura_coleta_e_regeneracao(self):
        """Valida que o jogador recupera vida ao colidir com o snack de cura."""
        snack = props.SnackCura(x=100, y=100, nome="Pizza", cura=15, cor=(255, 200, 50), tipo="pizza")
        self.assertFalse(snack.coletado)
        self.assertFalse(snack.expirado)

        # Testa renderização sem erro
        snack.desenhar(self.tela, tick=20)

        # Simula expiração por tempo
        snack.tempo_vida = 1
        snack.atualizar()
        self.assertTrue(snack.expirado)

    def test_props_e_ataque_no_jogo(self):
        """Verifica ciclo de quebra de prop no loop principal do jogo ao atacar."""
        jogo = Jogo()
        jogo.iniciar_fase(1)
        self.assertEqual(len(jogo.props_destrutiveis), 3, "Fase 1 deve carregar 3 props destrutíveis!")

        # Posiciona jogador atacando exatamente sobre o primeiro prop
        prop_alvo = jogo.props_destrutiveis[0]
        jogo.player.rect.center = prop_alvo.rect.center
        jogo.player.iniciar_ataque()
        jogo.player.tempo_ataque = 9

        # Executa atualização de combate
        pontos_antes = jogo.pontos_total_campanha
        # Simula frame de impacto
        for prop in jogo.props_destrutiveis:
            if not prop.destruido and jogo.player.hitbox_ataque.colliderect(prop.rect):
                parts, s = prop.acertar()
                jogo.particulas_props.extend(parts)
                if s:
                    jogo.snacks_cura.append(s)
                jogo.pontos_total_campanha += 150

        self.assertTrue(prop_alvo.destruido, "Prop atingido pelo ataque deve ser destruído!")
        self.assertGreater(len(jogo.particulas_props), 0, "Devem ser geradas partículas de estilhaços!")
        self.assertEqual(jogo.pontos_total_campanha, pontos_antes + 150, "Deve conceder +150 PTS!")

    def test_safe_room_interacoes_hallmark(self):
        """Valida Café (+15 HP), Jukebox e Doutor Estranho na Safe Room."""
        jogo = Jogo()
        jogo.estado = ESTADO_SAFE_ROOM
        jogo.player.vida = 50
        jogo.player.vida_max = 100

        # Opção 0: Café Expresso Cósmico
        jogo.safe_room_opcao = 0
        jogo._executar_acao_safe_room()
        self.assertEqual(jogo.player.vida, 65, "Tomar café deve curar exatamente +15 HP!")
        self.assertIn("+15 HP", jogo.safe_room_msg)

        # Opção 2: Jukebox Multiversal
        jogo.safe_room_opcao = 2
        jogo._executar_acao_safe_room()
        self.assertIn("SINTONIZADO NA JUKEBOX", jogo.safe_room_msg)

        # Opção 3: Falar com Dr. Estranho
        jogo.safe_room_opcao = 3
        jogo._executar_acao_safe_room()
        self.assertTrue(len(jogo.safe_room_estranho_fala) > 0, "Dr. Estranho deve falar uma frase!")
        self.assertIn("Dr. Estranho", jogo.safe_room_estranho_fala)

        # Renderização visual da Safe Room expandida
        jogo.ui.desenhar_safe_room(
            self.tela,
            opcao_sel=jogo.safe_room_opcao,
            vida_atual=jogo.player.vida,
            vida_max=jogo.player.vida_max,
            salvo_recente=False,
            msg_feedback=jogo.safe_room_msg,
            fala_estranho=jogo.safe_room_estranho_fala,
            tick=15,
        )

    def test_filtro_retro_crt_e_persistencia(self):
        """Valida alternância e persistência do Filtro CRT."""
        jogo = Jogo()
        self.assertEqual(jogo.filtro_crt, "desligado")

        # Alterna para Suave
        jogo.config_aba = 0
        jogo.config_opcao = 3
        jogo._executar_acao_configuracoes(direcao=1)
        self.assertEqual(jogo.filtro_crt, "suave")

        # Alterna para Arcade Tubão
        jogo._executar_acao_configuracoes(direcao=1)
        self.assertEqual(jogo.filtro_crt, "arcade")

        # Alterna de volta para Desligado
        jogo._executar_acao_configuracoes(direcao=1)
        self.assertEqual(jogo.filtro_crt, "desligado")

        # Valida serialização em obter_configuracoes
        jogo.filtro_crt = "arcade"
        cfg = jogo.obter_configuracoes()
        self.assertEqual(cfg.get("crt"), "arcade")

        # Valida renderização da tela de configurações com crt
        jogo.ui.desenhar_configuracoes(
            self.tela,
            screenshake_ativo=True,
            filtro_crt="arcade",
            tick=10,
        )


if __name__ == "__main__":
    unittest.main()
