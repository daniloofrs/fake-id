"""
Validação visual e captura do Badge e Toasts do Modo Apresentação.
"""
import os
import sys

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

DIRETORIO_RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if DIRETORIO_RAIZ not in sys.path:
    sys.path.insert(0, DIRETORIO_RAIZ)

from main import Jogo, LARGURA_LOGICA, ALTURA_LOGICA


def main():
    print("[SMOKE TEST] Capturando visual do Modo Apresentação...")
    pygame.init()
    jogo = Jogo()
    jogo.iniciar_fase(1)

    # Ativa o modo apresentação com God Mode e Mute para captura visual completa
    jogo.modo_apresentacao_ativo = True
    jogo.god_mode = True
    jogo.audio_mutado = True
    jogo.timer_toast_apresentacao = 120
    jogo.msg_toast_apresentacao = "MODO APRESENTACAO ATIVADO [F8: Imortal | F9: Pular | M: Mute]"
    jogo.cor_toast_apresentacao = (46, 204, 113)

    surface = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA))
    jogo.desenhar()

    caminho = "tests/screenshots/smoke_modo_apresentacao.png"
    os.makedirs("tests/screenshots", exist_ok=True)
    pygame.image.save(jogo.tela_virtual, caminho)
    print(f"Screenshot salva em: {caminho}")

    pygame.quit()


if __name__ == "__main__":
    main()
