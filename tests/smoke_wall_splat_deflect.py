"""
Smoke test automatizado para demonstrar e validar visualmente o Wall Splat e o Deflect no motor real do jogo.
Salva screenshots em tests/screenshots/
"""

import os
import sys
sys.path.insert(0, os.path.abspath("."))

import pygame

# Configuração de renderização
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()

from main import Jogo
from efeitos import ProjetilInimigo
from enemy import Enemy

def run_smoke():
    print("[SMOKE] Inicializando motor do Fake ID...")
    jogo = Jogo()
    # Garante que a tela de gameplay está ativa
    jogo.estado_jogo = "jogando"
    jogo.fase_atual = 1
    jogo.iniciar_fase(1)
    jogo.dialogo_fase_ativo = False
    jogo.timer_fala_fase = 0

    os.makedirs("tests/screenshots", exist_ok=True)

    # -------------------------------------------------------------
    # CENÁRIO 1: WALL SPLAT & STUN
    # -------------------------------------------------------------
    print("[SMOKE] Testando Wall Splat e Stun...")
    # Posiciona jogador e inimigo alinhados perto da parede esquerda (x=32)
    jogo.player.x = 80.0
    jogo.player.y = 180.0
    jogo.player.rect.center = (80, 180)
    jogo.player.olhando_direcao = (-1.0, 0.0)

    # Cria inimigo de teste entre o player e a parede esquerda
    ini_splat = Enemy(55.0, 180.0, vida=60, tipo="infectado")
    jogo.inimigos = [ini_splat]

    # Ativa golpe pesado finalizador do combo
    jogo.player.iniciar_ataque()
    jogo.player.combo_golpe_atual = 3
    jogo.player.golpe_pesado = True

    # Executa frames para o golpe atingir o inimigo e arremessá-lo contra a parede
    for f in range(20):
        jogo.atualizar()
        # Se ocorreu o Wall Splat, tira o screenshot do "CRUNCH!"
        if ini_splat.stun_timer > 0:
            jogo.desenhar()
            caminho_splat = "tests/screenshots/smoke_wall_splat_crunch.png"
            pygame.image.save(jogo.tela_virtual, caminho_splat)
            print(f"[SMOKE] Screenshot Wall Splat capturado em: {caminho_splat}")
            break

    # -------------------------------------------------------------
    # CENÁRIO 2: MELEE DEFLECT DE PROJÉTIL
    # -------------------------------------------------------------
    print("[SMOKE] Testando Melee Deflect de Projétil...")
    # Posiciona jogador olhando para a direita
    jogo.player.x = 200.0
    jogo.player.y = 180.0
    jogo.player.rect.center = (200, 180)
    jogo.player.olhando_direcao = (1.0, 0.0)
    jogo.player.olhando_direita = True

    # Cria projétil inimigo vindo em rota de colisão
    proj_teste = ProjetilInimigo(x=235.0, y=180.0, vx=-3.5, vy=0.0, dano=15, cor=(255, 60, 60))
    jogo.projeteis_inimigos = [proj_teste]

    # Inimigo alvo à frente para receber o projétil refletido
    ini_alvo = Enemy(400.0, 180.0, vida=100, tipo="infectado")
    jogo.inimigos = [ini_alvo]

    # Jogador desfere ataque melee para defletir com a deflect_box
    jogo.player.iniciar_ataque()

    for f in range(8):
        jogo.atualizar()
        if proj_teste.refletido:
            jogo.desenhar()
            caminho_deflect = "tests/screenshots/smoke_deflect_reflect.png"
            pygame.image.save(jogo.tela_virtual, caminho_deflect)
            print(f"[SMOKE] Screenshot Deflect capturado em: {caminho_deflect}")
            break

    print("[SMOKE] Concluído com sucesso!")

if __name__ == "__main__":
    run_smoke()
