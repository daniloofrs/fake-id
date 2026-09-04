import pygame
import sys

from player import Player
from hub import Hub, ROTAS
from arena import Arena, FRASES_FIM

LARGURA, ALTURA = 1920, 1080

ESTADO_HUB = "hub"
ESTADO_ARENA = "arena"
ESTADO_FIM_RODADA = "fim_rodada"
ESTADO_GAME_OVER = "game_over"


class Jogo:
    def __init__(self):
        pygame.init()
        pygame.display.set_caption("Fake ID - protótipo")
        self.tela = pygame.display.set_mode((LARGURA, ALTURA))
        self.relogio = pygame.time.Clock()

        self.fonte = pygame.font.SysFont("arial", 22, bold=True)
        self.fonte_pequena = pygame.font.SysFont("arial", 16)
        self.fonte_grande = pygame.font.SysFont("arial", 34, bold=True)

        self.mascotes_coletados = set()
        self.numero_rodada = 1

        self.estado = ESTADO_HUB
        self.hub = Hub(LARGURA, ALTURA, self.mascotes_coletados)
        self.player = None
        self.arena = None
        self.tema_atual = None

    def _iniciar_arena(self, tema):
        self.tema_atual = tema
        self.player = Player(LARGURA / 2 - 75, ALTURA / 2)
        if self.mascotes_coletados:
            self.player.speed_bonus = 1.0 + 0.08 * len(self.mascotes_coletados)
        self.arena = Arena(LARGURA, ALTURA, tema, self.numero_rodada)
        self.estado = ESTADO_ARENA

    def _processar_evento_arena(self, evento):
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_SPACE:
                self.arena.atirar(self.player)
            elif evento.key == pygame.K_q:
                if self.player.cooldown_pronto("rajada"):
                    self.arena.atirar_rajada(self.player)
                    self.player.marcar_cooldown_rajada()
            elif evento.key == pygame.K_e:
                self.player.usar_escudo()

    def run(self):
        rodando = True
        while rodando:
            dt = self.relogio.tick(60) / 1000.0

            for evento in pygame.event.get():
                if evento.type == pygame.QUIT:
                    rodando = False

                elif self.estado == ESTADO_HUB and evento.type == pygame.KEYDOWN:
                    if evento.key == pygame.K_SPACE and self.hub.rota_selecionada:
                        tema = ROTAS[self.hub.rota_selecionada]["tema"]
                        self._iniciar_arena(tema)

                elif self.estado == ESTADO_ARENA:
                    self._processar_evento_arena(evento)

                elif self.estado == ESTADO_FIM_RODADA and evento.type == pygame.KEYDOWN:
                    self.numero_rodada += 1
                    self.estado = ESTADO_HUB

                elif self.estado == ESTADO_GAME_OVER and evento.type == pygame.KEYDOWN:
                    self.mascotes_coletados.clear()
                    self.numero_rodada = 1
                    self.estado = ESTADO_HUB

            keys = pygame.key.get_pressed()

            if self.estado == ESTADO_HUB:
                self.hub.update(dt, keys)
                self.hub.draw(self.tela, self.fonte, self.fonte_pequena)

            elif self.estado == ESTADO_ARENA:
                self.player.mover(dt, keys, self.arena.bounds_jogador())
                self.arena.update(dt, self.player)
                self.arena.draw(self.tela, self.player, self.fonte, self.fonte_pequena, self.mascotes_coletados)
                if self.arena.finalizada:
                    if self.arena.venceu:
                        self.mascotes_coletados.add(self.tema_atual)
                        self.estado = ESTADO_FIM_RODADA
                    else:
                        self.estado = ESTADO_GAME_OVER

            elif self.estado == ESTADO_FIM_RODADA:
                self._draw_fim_rodada()

            elif self.estado == ESTADO_GAME_OVER:
                self._draw_game_over()

            pygame.display.flip()

        pygame.quit()
        sys.exit()

    def _draw_fim_rodada(self):
        self.tela.fill((20, 30, 24))
        titulo = self.fonte_grande.render("IDENTIDADE PARCIALMENTE VALIDADA", True, (240, 240, 240))
        self.tela.blit(titulo, (LARGURA / 2 - titulo.get_width() / 2, ALTURA / 2 - 60))

        frase = FRASES_FIM.get(self.tema_atual, "")
        frase_txt = self.fonte_pequena.render(frase, True, (200, 200, 200))
        self.tela.blit(frase_txt, (LARGURA / 2 - frase_txt.get_width() / 2, ALTURA / 2 - 10))

        dica = self.fonte_pequena.render("Mascote resgatado! Pressione qualquer tecla para voltar a encruzilhada.",
                                          True, (180, 220, 180))
        self.tela.blit(dica, (LARGURA / 2 - dica.get_width() / 2, ALTURA / 2 + 30))

    def _draw_game_over(self):
        self.tela.fill((30, 15, 15))
        titulo = self.fonte_grande.render("IDENTIDADE RECUSADA", True, (240, 240, 240))
        self.tela.blit(titulo, (LARGURA / 2 - titulo.get_width() / 2, ALTURA / 2 - 40))
        dica = self.fonte_pequena.render("Pressione qualquer tecla para tentar de novo (progresso reiniciado).",
                                          True, (220, 180, 180))
        self.tela.blit(dica, (LARGURA / 2 - dica.get_width() / 2, ALTURA / 2 + 10))


if __name__ == "__main__":
    Jogo().run()
