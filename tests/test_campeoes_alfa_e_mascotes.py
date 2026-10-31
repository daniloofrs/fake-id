import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from enemy import Enemy


class TestCampeoesAlfaEMascotes(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((640, 360))

    def test_01_campeao_alfa_escala_e_ia_hibrida_investida_e_orbe(self) -> None:
        alvo = pygame.Rect(300, 180, 24, 32)
        comum = Enemy(180, 180, vida=40, vel=0.8, dano=12, tipo="infectado")
        self.assertAlmostEqual(comum.obter_escala_campeao(), 1.0)

        campeao = Enemy(180, 180, vida=100, vel=0.8, dano=12, tipo="infectado")
        campeao.eh_campeao_alfa = True
        self.assertAlmostEqual(campeao.obter_escala_campeao(), 1.22)

        # Com HP > 65% e cooldown zerado a média distância (120px), Campeão inicia investida telegrafada
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando")

        # Com HP <= 65% e cooldown zerado, Campeão telegrafa disparo de Orbe Alfa e cria projétil
        campeao.estado_ia = "normal"
        campeao.vida = 60
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando_tiro")
        for _ in range(15):
            campeao.atualizar(alvo, [])
        self.assertEqual(len(campeao.novos_projeteis), 1)
        self.assertEqual(campeao.novos_projeteis[0].dano, 16)

    def test_02_creeper_campeao_alfa_preserva_fusivel_explosivo(self) -> None:
        alvo = pygame.Rect(200, 180, 24, 32)
        creeper_alfa = Enemy(180, 180, vida=80, vel=0.8, dano=20, tipo="creeper")
        creeper_alfa.eh_campeao_alfa = True
        creeper_alfa.atualizar(alvo, [])
        self.assertGreater(creeper_alfa.timer_fusivel, 0, "Creeper Alfa a curta distância deve acionar o fusível")

    def test_03_mascote_tails_esfera_cinetica_e_reducao_dash_cooldown(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        p.andando = True
        p.dash_cooldown = 20
        ini = Enemy(180, 100, vida=40, vel=0.7, dano=10, tipo="infectado")
        tails = Mascote("Mascote do Tails", 100, 100)

        projeteis = []
        for _ in range(75):
            novos = tails.atualizar(p.x, p.y, 0, 1, [ini], p, [])
            projeteis.extend(novos)

        self.assertGreaterEqual(len(projeteis), 1, "Tails deve disparar esfera cinética após 75 frames")
        self.assertEqual(projeteis[0].dano, 7)
        self.assertLess(p.dash_cooldown, 20, "Tails deve acelerar a recarga do dash do jogador")

    def test_04_ataque_sincronizado_esquadrao_mascotes(self) -> None:
        from mascote import Mascote
        from player import Player

        p = Player(100, 100)
        ini = Enemy(220, 120, vida=50, vel=0.7, dano=10, tipo="infectado")
        freddy = Mascote("Mascote do Freddy", 100, 100)

        # Sem inimigos ativos -> retorna None com segurança (Review Focus #3)
        self.assertIsNone(freddy.disparar_sincronizado([], p))
        ini.ativo = False
        self.assertIsNone(freddy.disparar_sincronizado([ini], p))

        # Com inimigo ativo -> dispara projétil sincronizado fortalecido (dano 14)
        ini.ativo = True
        proj = freddy.disparar_sincronizado([ini], p)
        self.assertIsNotNone(proj)
        self.assertEqual(proj.dano, 14)

    def test_05_espolio_unico_campeao_alfa_e_gatilho_esquadrao_no_supremo(self) -> None:
        from main import Jogo
        from mascote import Mascote

        jogo = Jogo()
        jogo.iniciar_fase(4)
        jogo._dispensar_dialogo_fase()
        jogo.player.vida = 60
        jogo.player.energia_supremo = 10.0

        campeao = Enemy(200, 180, vida=50, vel=0.8, dano=12, tipo="freddy_animatronico")
        campeao.eh_campeao_alfa = True
        campeao.vida = 0
        campeao.ativo = False
        jogo.inimigos = [campeao]
        pts_antes = jogo.pontos_total_campanha

        # Primeira verificação de morte entrega o espólio de Campeão Alfa
        jogo._verificar_morte_inimigo(campeao)
        self.assertEqual(jogo.player.vida, 80, "Derrotar Campeão Alfa deve curar +20 HP")
        self.assertGreaterEqual(jogo.player.energia_supremo, 45.0, "Deve conceder +35 de energia do Supremo")
        self.assertEqual(jogo.pontos_total_campanha, pts_antes + 500)

        # Segunda chamada no mesmo inimigo não duplica a recompensa (Review Focus #1)
        vida_apos = jogo.player.vida
        pts_apos = jogo.pontos_total_campanha
        jogo._verificar_morte_inimigo(campeao)
        self.assertEqual(jogo.player.vida, vida_apos)
        self.assertEqual(jogo.pontos_total_campanha, pts_apos)

        # Ataque sincronizado do esquadrão ao usar Supremo
        alvo_vivo = Enemy(260, 180, vida=100, vel=0.7, dano=10, tipo="freddy_animatronico")
        jogo.inimigos = [alvo_vivo]
        jogo.mascotes_ativos = [Mascote("Mascote do Freddy", 200, 180), Mascote("Mascote do Tails", 200, 180)]
        jogo.projeteis_mascotes.clear()
        jogo.player.energia_supremo = 100.0

        self.assertTrue(jogo.executar_supremo_jogador())
        self.assertEqual(len(jogo.projeteis_mascotes), 2, "Ambos os mascotes devem disparar sincronizados no Supremo")

    def test_06_campeao_alfa_transicao_sem_deadlock_ao_sofrer_dano_em_telegrafia(self) -> None:
        alvo = pygame.Rect(300, 180, 24, 32)
        campeao = Enemy(180, 180, vida=100, vel=0.8, dano=12, tipo="infectado")
        campeao.eh_campeao_alfa = True
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando")

        # Sofre dano durante a telegrafia cruzando o limiar de 65% de HP
        campeao.vida = 50
        for _ in range(16):
            campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "dash", "Campeão deve concluir telegrafia e executar dash sem deadlock")

        # Conclui o dash
        for _ in range(15):
            campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "normal")

        # No ciclo seguinte com cooldown zerado e vida <= 65%, entra no disparo do Orbe Alfa
        campeao.cooldown_especial = 0
        campeao.atualizar(alvo, [])
        self.assertEqual(campeao.estado_ia, "telegrafando_tiro")

    def test_07_player_fase_atual_sincronizada_e_protecao_prologo(self) -> None:
        from main import Jogo
        from player import Player

        p = Player(100, 100)
        self.assertTrue(hasattr(p, "fase_atual"), "Player deve possuir o atributo fase_atual")
        self.assertEqual(p.fase_atual, 1)

        jogo = Jogo()
        jogo.iniciar_fase(0)
        self.assertEqual(jogo.player.fase_atual, 0, "Player.fase_atual deve sincronizar com Fase 0")
        jogo.player.energia_supremo = 100.0
        self.assertFalse(jogo.executar_supremo_jogador(), "Supremo deve ser bloqueado na Fase 0 (Prólogo)")


if __name__ == "__main__":
    unittest.main()
