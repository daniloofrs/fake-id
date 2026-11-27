"""
Script auxiliar read-only para capturar 4 telas pixel-perfect (1920x1080)
das arenas do Fake ID para uso na composição de vídeo (/brag).
Não altera nenhum arquivo do jogo.
"""

from __future__ import annotations

import os
import pathlib
import sys

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import pygame  # noqa: E402
import main  # noqa: E402

CAPTURES_DIR = ROOT_DIR / "brag-output" / "captures"

CENAS = [
    (1, "fase_01_quarentena.png", 90),
    (2, "fase_02_nordico.png", 90),
    (5, "fase_05_colina.png", 90),
    (11, "fase_11_torneio.png", 90),
]


def capturar() -> None:
    CAPTURES_DIR.mkdir(parents=True, exist_ok=True)
    jogo = main.Jogo()
    jogo.speedrun_ativo = False
    jogo.estado = main.ESTADO_FASE

    for fase_id, nome_arquivo, frames_warmup in CENAS:
        jogo.iniciar_fase(fase_id)
        jogo.estado = main.ESTADO_FASE
        # Simula frames para spawnar inimigos, clima e partículas em movimento
        for _ in range(frames_warmup):
            jogo.atualizar()
        jogo.desenhar()

        # Escala inteira 3x (640x360 -> 1920x1080) nearest-neighbor
        surf_1080p = pygame.transform.scale(jogo.tela_virtual, (1920, 1080))
        destino = CAPTURES_DIR / nome_arquivo
        pygame.image.save(surf_1080p, str(destino))
        print(f"Salvo: {destino} ({surf_1080p.get_width()}x{surf_1080p.get_height()})")

    pygame.quit()


if __name__ == "__main__":
    capturar()
