"""
Script de Smoke Test e Validação Visual da Nova Cena Final do Fake ID.
Valida a renderização gráfica de todos os personagens, diálogos, portal místico animado,
pizza do Sanctum Sanctorum, monitores vivos dos desenvolvedores e despedida de McLovin.
"""
import os
import sys
import math

os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

# Assegura que o diretório raiz esteja no path
DIRETORIO_RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if DIRETORIO_RAIZ not in sys.path:
    sys.path.insert(0, DIRETORIO_RAIZ)

from ui import UI, LARGURA, ALTURA
from main import FALAS_CENA_FINAL


def main():
    print("[SMOKE TEST] Inicializando validação da Cena Final...")
    pygame.init()
    pygame.display.set_mode((LARGURA, ALTURA))

    ui = UI()
    surface = pygame.Surface((LARGURA, ALTURA))

    os.makedirs("tests/screenshots", exist_ok=True)

    # Casos de teste específicos para capturar e validar visualmente
    cenarios = [
        ("01_danilo_60fps", 5, "Danilo comentando sobre 60 FPS e testes"),
        ("02_joao_nota10", 6, "João celebrando aprovação nota 10"),
        ("03_mclovin_software", 9, "McLovin indignado por estar num software"),
        ("04_dr_estranho_pizza", 12, "Dr. Estranho com pizza do Sanctum"),
        ("05_mclovin_pistola", 17, "McLovin exigindo uma arma de fogo de verdade"),
        ("06_despedida_portal", 19, "Despedida épica com McLovin sugado no portal"),
    ]

    total_falas = len(FALAS_CENA_FINAL)

    for nome_arquivo, idx, descricao in cenarios:
        fala = FALAS_CENA_FINAL[idx]
        print(f"  -> Testando cenário [{idx}]: {descricao} ({fala['locutor']})...")

        # Roda múltiplos ticks para simular animação fluida sem travar
        for tick in range(60):
            ui.desenhar_cena_final(surface, fala, idx, total_falas, tick=tick * 2)

        # Salva o frame final
        caminho_img = os.path.join("tests", "screenshots", f"smoke_cena_final_{nome_arquivo}.png")
        pygame.image.save(surface, caminho_img)
        print(f"     Screenshot salva em: {caminho_img}")

    # Também roda um loop completo de todas as 21 falas para garantir 100% de cobertura
    print("  -> Validando ciclo completo de todas as 21 falas da cena final...")
    for idx_fala, fala in enumerate(FALAS_CENA_FINAL):
        for tick in range(10):
            ui.desenhar_cena_final(surface, fala, idx_fala, total_falas, tick=tick)

    pygame.quit()
    print("[SMOKE TEST] Cena Final validada com 100% de sucesso!")


if __name__ == "__main__":
    main()
