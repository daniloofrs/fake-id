"""
Smoke test automatizado para capturar screenshots de:
1. Vídeo de Abertura do Ato 1 (frame da carteira Fake ID)
2. Fase 0: Quarto de Fogell com tutorial didático
3. Transição dimensional do Portal do Dr. Estranho
4. Detritos físicos em ação na Fase 1
"""

import os
import sys
import pygame

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Execução headless offscreen para captura de screenshots sem popup intrusivo
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

from main import Jogo, ESTADO_VIDEO_INTRO, ESTADO_TRANSICAO_PORTAL, ESTADO_FASE

def executar_smoke():
    pygame.init()
    jogo = Jogo()

    # 1. Captura do Vídeo de Abertura (frame 50)
    jogo.iniciar_video_intro()
    jogo.video_intro_frame = 50
    jogo.desenhar()
    os.makedirs("tests/screenshots", exist_ok=True)
    caminho_intro = "tests/screenshots/smoke_video_intro.png"
    pygame.image.save(jogo.tela_virtual, caminho_intro)
    print(f"[SMOKE] Screenshot do vídeo intro salva em: {caminho_intro}")

    # 2. Captura da Fase 0 (Quarto de Fogell + Tutorial)
    jogo.iniciar_fase(0)
    for _ in range(30):
        jogo.atualizar()
    jogo.desenhar()
    caminho_fase0 = "tests/screenshots/smoke_quarto_fogell.png"
    pygame.image.save(jogo.tela_virtual, caminho_fase0)
    print(f"[SMOKE] Screenshot da Fase 0 salva em: {caminho_fase0}")

    # 3. Captura da Transição do Portal do Dr. Estranho
    jogo.iniciar_transicao_portal(1)
    jogo.portal_transicao_timer = 60
    jogo.portal_transicao_rotacao = 120.0
    jogo.portal_transicao_escala = 1.0
    # Gera faíscas místicas
    jogo.efeitos.criar_faiscas_portal_estranho(320.0, 180.0, raio=40.0, qtd=12)
    jogo.desenhar()
    caminho_portal = "tests/screenshots/smoke_transicao_portal.png"
    pygame.image.save(jogo.tela_virtual, caminho_portal)
    print(f"[SMOKE] Screenshot do Portal do Dr. Estranho salva em: {caminho_portal}")

    # 4. Captura da Fase 1 com Detritos Físicos de Inimigo Derrotado
    jogo.iniciar_fase(1)
    for _ in range(25):
        jogo.atualizar()
    # Simula derrota de inimigo gerando detritos de esporo
    jogo.efeitos.criar_dissipacao_inimigo(180.0, 150.0, tipo="infectado")
    for _ in range(8):
        jogo.efeitos.atualizar()
    jogo.desenhar()
    caminho_detritos = "tests/screenshots/smoke_detritos_fase1.png"
    pygame.image.save(jogo.tela_virtual, caminho_detritos)
    print(f"[SMOKE] Screenshot dos detritos físicos salva em: {caminho_detritos}")

    print("[SMOKE TEST 100% CONCLUÍDO COM SUCESSO]")

if __name__ == "__main__":
    executar_smoke()
