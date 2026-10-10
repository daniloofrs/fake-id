"""
test_m3_systems.py — Bateria de Validação para Milestone 3:
1. Tela inicial caprichada e navegação completa por cursor (W/S/Setas e ENTER/ESPAÇO).
2. Seleção de Fases com reconstrução canônica de atributos.
3. Configurações com alternância de screenshake.
4. Projéteis táticos de inimigos (Soldado de Plástico e Shadow McLovin fase 2).
5. Apresentação: CardFase e FendaDimensional.
"""

import os
import sys
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main
import save
from efeitos import ProjetilInimigo, CardFase, FendaDimensional


def test_menu_navigation():
    print("[TEST M3.1] Navegação no Menu Inicial...")
    jogo = main.Jogo()
    assert jogo.estado == main.ESTADO_MENU
    assert jogo.menu_opcao == 0  # Default NOVO JOGO

    # Simula seta para baixo (K_DOWN)
    ev_down = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN})
    pygame.event.post(ev_down)
    jogo.processar_eventos()
    # Se tem save, vai para 1 (CONTINUAR), senão pula para 3 (CONFIGURAÇÕES)
    if jogo.tem_save:
        assert jogo.menu_opcao == 1, f"Deveria estar na opção 1 (CONTINUAR), obtido: {jogo.menu_opcao}"
    else:
        assert jogo.menu_opcao == 3, f"Sem save deveria pular para opção 3, obtido: {jogo.menu_opcao}"

    # Renderiza tela inicial sem exceção
    jogo.desenhar()
    print("  -> Menu inicial desenhado e navegado com sucesso: OK")


def test_stage_select_screen():
    print("\n[TEST M3.2] Tela de Seleção de Fases...")
    # Cria save com fases 1 a 6 desbloqueadas
    p = main.Player(40, 90)
    save.salvar_progresso(6, list(range(1, 6)), p)

    jogo = main.Jogo()
    jogo.estado = main.ESTADO_SELECAO_FASES
    jogo.fase_selecionada = 1

    # Navega para a fase 4 com setas
    for _ in range(3):
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_DOWN}))
        jogo.processar_eventos()
    assert jogo.fase_selecionada == 4, f"Fase selecionada deve ser 4, obtido: {jogo.fase_selecionada}"

    # Desenha tela de seleção de fases
    jogo.desenhar()

    # Confirma seleção com ENTER
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN}))
    jogo.processar_eventos()
    assert jogo.estado == main.ESTADO_FASE, "Deve ter iniciado a fase"
    assert jogo.fase_atual == 4, f"Fase atual deve ser 4, obtido: {jogo.fase_atual}"
    # Verifica que atributos foram canonicamente reconstruídos para a fase 4
    canon_stats = save.reconstruir_atributos_para_fase(4)
    assert jogo.player.vida_max == canon_stats["vida_max"], "HP máximo canônico não coincide"
    assert jogo.player.ataque == canon_stats["ataque"], "Ataque canônico não coincide"
    print("  -> Seleção de fase 4 executada com stats canônicos reconstruídos: OK")


def test_settings_screen():
    print("\n[TEST M3.3] Tela de Configurações...")
    jogo = main.Jogo()
    jogo.estado = main.ESTADO_CONFIGURACOES
    jogo.config_opcao = 0
    shake_inicial = jogo.screenshake_habilitado

    # Alterna screenshake com ESPAÇO
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE}))
    jogo.processar_eventos()
    assert jogo.screenshake_habilitado != shake_inicial, "Screenshake deve ter sido alternado"

    # Desenha configurações
    jogo.desenhar()

    # Retorna ao menu com ESC
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE}))
    jogo.processar_eventos()
    assert jogo.estado == main.ESTADO_MENU, "Deve ter retornado ao menu principal"
    print("  -> Alternância de configurações e retorno ao menu: OK")


def test_enemy_projectiles_and_tactical_ai():
    print("\n[TEST M3.4] Projéteis Inimigos e IA Tática...")
    jogo = main.Jogo()
    jogo.iniciar_fase(9)  # Toy Story (possui soldados de plástico)
    
    soldado = None
    for ini in jogo.inimigos:
        if ini.tipo == "soldado_plastico":
            soldado = ini
            break

    assert soldado is not None, "Fase 9 deve conter ao menos um soldado_plastico"
    # Força cooldown do soldado para 1 frame e posiciona a 60px do jogador
    soldado.cooldown_especial = 1
    soldado.pos_x = float(jogo.player.rect.centerx + 60)
    soldado.pos_y = float(jogo.player.rect.centery)
    soldado.rect.center = (round(soldado.pos_x), round(soldado.pos_y))

    # Atualiza jogo para que o soldado dispare
    jogo.atualizar()
    assert len(jogo.projeteis_inimigos) > 0, "Soldado de plástico deveria ter disparado um projétil"
    proj = jogo.projeteis_inimigos[0]
    assert proj.ativo is True

    # Move projétil para colidir diretamente com o jogador
    proj.x = float(jogo.player.rect.centerx)
    proj.y = float(jogo.player.rect.centery)
    proj.rect.center = (round(proj.x), round(proj.y))

    hp_antes = jogo.player.vida
    jogo.atualizar()
    assert jogo.player.vida < hp_antes, "Jogador deveria ter sofrido dano do projétil inimigo"
    assert proj.ativo is False, "Projétil deveria ser desativado após o impacto"
    print("  -> Disparo, trajetória e dano de projétil inimigo validados: OK")


def test_boss_phase_2_tactical_behavior():
    print("\n[TEST M3.5] Shadow McLovin: Fase 2 e Projéteis Sombrios...")
    jogo = main.Jogo()
    jogo.iniciar_fase(11)
    chefe = jogo.chefe
    assert chefe is not None, "Fase 11 deve possuir o chefe Shadow McLovin"

    # Reduz vida do chefe para 40% (ativa modo fúria)
    chefe.vida = int(chefe.vida_max * 0.4)
    chefe.cooldown_especial = 1
    chefe.pos_x = float(jogo.player.rect.centerx + 70)
    chefe.pos_y = float(jogo.player.rect.centery)
    chefe.rect.center = (round(chefe.pos_x), round(chefe.pos_y))

    jogo.atualizar()
    # Verifica que disparou projétil sombrio ou telegrafou investida
    assert len(chefe.novos_projeteis) > 0 or len(jogo.projeteis_inimigos) > 0 or chefe.estado_ia in ("telegrafando", "dash"), (
        "Chefe na fase 2 deve ter ativado comportamento de fúria (projétil ou investida)"
    )
    print("  -> Comportamento de fúria da fase 2 do Boss verificado: OK")


def test_card_fase_and_fenda_presentation():
    print("\n[TEST M3.6] Apresentação: CardFase e FendaDimensional...")
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    assert jogo.card_fase is not None
    assert jogo.card_fase.ativo is True

    # Desenha cena com card ativo
    jogo.desenhar()

    # Simula decaimento do card
    for _ in range(125):
        jogo.atualizar()
    assert jogo.card_fase.ativo is False, "CardFase deve desativar após o timer de ~120 frames"

    # Ativa e atualiza fenda dimensional
    jogo.fenda.iniciar()
    assert jogo.fenda.ativa is True
    jogo.desenhar()
    for _ in range(35):
        jogo.fenda.atualizar()
    assert jogo.fenda.ativa is False, "FendaDimensional deve desativar após sua duração"
    print("  -> CardFase e FendaDimensional funcionam e renderizam sem erros: OK")


if __name__ == "__main__":
    test_menu_navigation()
    test_stage_select_screen()
    test_settings_screen()
    test_enemy_projectiles_and_tactical_ai()
    test_boss_phase_2_tactical_behavior()
    test_card_fase_and_fenda_presentation()
    print("\n========================================================")
    print("TODOS OS SISTEMAS DO MILESTONE 3 FORAM VALIDADOS COM 100%!")
    print("========================================================")
