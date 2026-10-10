"""
Testes de Legibilidade de Fontes, Tela Inicial e Cena Final
Projeto: McLovin: Multiverso 8-Bit (Fake ID)
"""

import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pygame

# Garante modo headless
os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"

import main
from ui import UI, LARGURA, ALTURA
from player import Player


def test_fontes_e_metricas() -> None:
    """Verifica que a pilha de fontes inicializou perfeitamente e é legível."""
    pygame.init()
    ui = UI()

    assert ui.fonte_hud is not None
    assert ui.fonte_hud_bold is not None
    assert ui.fonte_pequena is not None
    assert ui.fonte_media is not None
    assert ui.fonte_grande is not None
    assert ui.fonte_titulo is not None

    # Testa renderização de texto e sombra
    surf = pygame.Surface((LARGURA, ALTURA))
    r = ui._texto(surf, "Teste 123", ui.fonte_hud_bold, (255, 255, 255), center=(160, 90))
    assert r.width > 0 and r.height > 0
    print("  -> Fontes e renderização com contraste: OK")


def test_texto_multilinha_word_wrap() -> None:
    """Verifica que frases longas quebram em múltiplas linhas e respeitam a largura."""
    ui = UI()
    surf = pygame.Surface((LARGURA, ALTURA))
    limite = pygame.Rect(10, 20, 200, 60)

    frase_longa = "Eu quase morri pra infectados, dinossauros e animatrônicos por causa de um trabalho acadêmico de vocês?!"
    rects = ui._texto_multilinha(surf, frase_longa, ui.fonte_pequena, (255, 255, 255), limite)

    assert len(rects) >= 2, f"Deveria ter quebrado em pelo menos 2 linhas, obtido: {len(rects)}"
    for r in rects:
        assert r.width <= limite.width + 10, f"Linha ultrapassou limite: {r.width} > {limite.width}"
    print("  -> Quebra automática de linhas (word-wrap): OK")


def test_tela_inicial_com_carteira_e_sheen() -> None:
    """Verifica renderização da nova tela inicial, estrelas e efeito holográfico."""
    ui = UI()
    surf = pygame.Surface((LARGURA, ALTURA))
    player = Player(160, 90)

    # Testa sem save
    ui.desenhar_menu(surf, tick=0, player=player, opcao_selecionada=0, tem_save=False)
    # Testa no momento em que o brilho holográfico está ativo (ex: tick=10)
    ui.desenhar_menu(surf, tick=10, player=player, opcao_selecionada=1, tem_save=True, dados_save={"fase_atual": 5, "player": {"fragmentos": 4}})
    # Testa em tick alto
    ui.desenhar_menu(surf, tick=175, player=player, opcao_selecionada=2, tem_save=True)
    print("  -> Tela inicial com carteira Hawaii e efeito holográfico: OK")


def test_dialogos_da_cena_final_completos() -> None:
    """Verifica que todas as falas do novo diálogo final renderizam sem exceções."""
    ui = UI()
    surf = pygame.Surface((LARGURA, ALTURA))
    total_falas = len(main.FALAS_CENA_FINAL)
    assert total_falas >= 15, "Novo diálogo final deve conter todo o roteiro expandido"

    for idx, fala in enumerate(main.FALAS_CENA_FINAL):
        assert "locutor" in fala and "texto" in fala and "cor" in fala
        ui.desenhar_cena_final(surf, fala, idx, total_falas, tick=idx * 15)

    print(f"  -> Todas as {total_falas} falas da cena final renderizadas com sucesso: OK")


if __name__ == "__main__":
    print("[TEST UI] Iniciando validação de legibilidade, tela inicial e cena final...")
    test_fontes_e_metricas()
    test_texto_multilinha_word_wrap()
    test_tela_inicial_com_carteira_e_sheen()
    test_dialogos_da_cena_final_completos()
    print("========================================================")
    print("SUITE DE UI E LEGIBILIDADE APROVADA COM 100% DE SUCESSO!")
    print("========================================================")
