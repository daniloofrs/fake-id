"""
Smoke Test Automatizado para McLovin: Multiverso 8-Bit.
Executa SEM janela (SDL_VIDEODRIVER=dummy), valida cada fase, simula frames,
força objetivo, verifica recompensas e avanço até a cena final.
"""

import argparse
import os
import sys
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Força execução headless
os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main

TABELA_RECOMPENSAS_CANONICAS = {
    1: {"atributos": {"vida_max": 20, "resistencia": 0.10}, "itens": [], "mascotes": []},
    2: {"atributos": {"ataque": 10}, "itens": ["Lâmina do Caos"], "mascotes": []},
    3: {"atributos": {"resistencia": 0.15}, "itens": ["Picareta de Diamante"], "mascotes": []},
    4: {"atributos": {}, "itens": [], "mascotes": ["Mascote do Freddy"]},
    5: {"atributos": {"vel": 0.5}, "itens": [], "mascotes": ["Mascote do Tails"]},
    6: {"atributos": {"ataque": 10}, "itens": ["Teia do Homem-Aranha"], "mascotes": []},
    7: {"atributos": {"vel": 0.3}, "itens": ["Faca do Michael Myers"], "mascotes": []},
    8: {"atributos": {"ataque": 15}, "itens": [], "mascotes": []},
    9: {"atributos": {"vida_max": 30}, "itens": [], "mascotes": ["Mascote do Woody"]},
    10: {"atributos": {"resistencia": 0.15}, "itens": [], "mascotes": ["Mascote de Dinossauro"]},
    11: {"atributos": {}, "itens": [], "mascotes": []},
}


def testar_fases(max_fase: int = 11) -> None:
    print(f"=== INICIANDO SMOKE TEST (Fases 1 até {max_fase}) ===")
    jogo = main.Jogo()
    jogo.speedrun_ativo = False
    assert jogo.estado == main.ESTADO_MENU, f"Estado inicial deve ser menu, obtido: {jogo.estado}"

    # Pressiona ESPAÇO no menu para iniciar campanha
    evento_start = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
    pygame.event.post(evento_start)
    jogo.processar_eventos()
    if getattr(jogo, "estado", "") == getattr(main, "ESTADO_INTRO", "intro"):
        # Pula cutscene de prólogo com ESC para iniciar a fase 1
        pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_ESCAPE}))
        jogo.processar_eventos()
    assert jogo.estado == main.ESTADO_FASE, f"Estado deve ser fase após start, obtido: {jogo.estado}"
    if jogo.fase_atual == 0:
        jogo.iniciar_fase(1)
    assert jogo.fase_atual == 1, f"Fase inicial deve ser 1, obtido: {jogo.fase_atual}"

    for f in range(1, max_fase + 1):
        print(f"\n--- Testando Fase {f:02d} ---")
        if f > 1 and jogo.fase_atual != f:
            jogo.iniciar_fase(f)

        data = jogo.level_data
        assert data.get("id") == f, f"Fase {f}: id no LEVEL_DATA deve ser {f}"
        nome = data.get("nome", "")
        assert nome, f"Fase {f}: deve possuir nome"
        print(f"Nome da fase: {nome}")

        # Valida conformidade com a tabela canônica do README
        rec_esperada = TABELA_RECOMPENSAS_CANONICAS[f]
        rec_fase = data.get("recompensa", {})
        assert rec_fase == rec_esperada, (
            f"Fase {f}: Recompensa difere da tabela canônica!\n"
            f"Esperado: {rec_esperada}\n"
            f"Obtido:   {rec_fase}"
        )
        print("Recompensa canônica validada: OK")

        # Simula 30 frames de atualização e desenho
        for _ in range(30):
            jogo.atualizar()
            jogo.desenhar()
        print("Simulação de 30 frames: OK")

        # Salva estado anterior do jogador para conferir acúmulo
        vida_max_antes = jogo.player.vida_max
        res_antes = jogo.player.resistencia
        ataque_antes = jogo.player.ataque
        vel_antes = jogo.player.vel
        frag_antes = jogo.player.fragmentos

        # Força conclusão do objetivo da fase
        if f == 11:
            # Fase 11: Chefe Final (Shadow McLovin)
            assert jogo.chefe is not None, "Fase 11 deve possuir o chefe Shadow McLovin"
            jogo.chefe.vida = 0
            jogo.chefe.ativo = False
            jogo.atualizar()
            if jogo.estado == main.ESTADO_VITORIA:
                pygame.event.post(pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN}))
                jogo.processar_eventos()
            assert jogo.estado == main.ESTADO_CENA_FINAL, (
                f"Fase 11: Derrotar o chefe deve acionar a cena_final, obtido: {jogo.estado}"
            )
            print("Derrota do Chefe Shadow McLovin e transição para cena_final: OK")
        else:
            # Fases 1 a 10: Coleta do fragmento
            assert jogo.fragmento_rect.width > 0, f"Fase {f}: fragmento_rect deve existir"
            # Simula a derrota dos 15 inimigos para destravar a barreira protetora do fragmento
            jogo.inimigos_derrotados_fase = jogo.total_inimigos_fase
            jogo.fragmento_bloqueado = False
            for ini in jogo.inimigos:
                ini.ativo = False
                ini.vida = 0
            jogo.fila_spawn_inimigos.clear()
            jogo.player.rect.center = jogo.fragmento_rect.center
            jogo.atualizar()
            assert jogo.estado == main.ESTADO_VITORIA, (
                f"Fase {f}: Coleta do fragmento deve acionar vitoria, obtido: {jogo.estado}"
            )
            print("Coleta de fragmento e transição para vitória: OK")

            # Verifica aplicação dos atributos
            b_atrib = rec_esperada.get("atributos", {})
            if "vida_max" in b_atrib:
                assert jogo.player.vida_max == vida_max_antes + b_atrib["vida_max"], "Bônus de vida_max não aplicado"
            if "resistencia" in b_atrib:
                assert round(jogo.player.resistencia, 2) == round(res_antes + b_atrib["resistencia"], 2), "Bônus de resistencia não aplicado"
            if "ataque" in b_atrib:
                assert jogo.player.ataque == ataque_antes + b_atrib["ataque"], "Bônus de ataque não aplicado"
            if "vel" in b_atrib:
                assert round(jogo.player.vel, 2) == round(vel_antes + b_atrib["vel"], 2), "Bônus de vel não aplicado"

            # Verifica itens e mascotes
            for it in rec_esperada.get("itens", []):
                assert it in jogo.player.itens, f"Item {it} não adicionado ao inventário"
            for m in rec_esperada.get("mascotes", []):
                assert m in jogo.player.mascotes, f"Mascote {m} não adicionado ao inventário"

            assert jogo.player.fragmentos == frag_antes + 1, "Fragmento não incrementado"
            assert jogo.player.vida == jogo.player.vida_max, "Vida não restaurada para vida_max"
            print("Aplicação de recompensa e persistência: OK")

            # Avança para a próxima fase se não for o limite testado
            if f < max_fase:
                evento_prox = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
                pygame.event.post(evento_prox)
                jogo.processar_eventos()
                if jogo.estado in (getattr(main, "ESTADO_TRANSICAO_PORTAL", "transicao_portal"), getattr(main, "ESTADO_SAFE_ROOM", "safe_room")):
                    jogo.iniciar_fase(f + 1)
                assert jogo.fase_atual == f + 1, f"Deveria ter avançado para fase {f + 1}, está em {jogo.fase_atual}"
                assert jogo.estado == main.ESTADO_FASE, f"Deveria estar em estado fase, está em {jogo.estado}"
                print(f"Avanço para Fase {f + 1:02d}: OK")

    # Se testou até a Fase 11, valida o fluxo completo da cena final
    if max_fase == 11:
        print("\n--- Testando Diálogos da Cena Final ---")
        assert jogo.estado == main.ESTADO_CENA_FINAL
        total_falas = len(main.FALAS_CENA_FINAL)
        assert total_falas > 0, "Cena final deve conter falas"

        for i in range(total_falas):
            assert jogo.indice_fala_final == i, f"Índice de fala {i} incorreto"
            jogo.desenhar()
            evento_fala = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
            pygame.event.post(evento_fala)
            jogo.processar_eventos()

        assert jogo.estado == main.ESTADO_CREDITOS, f"Ao final da cena final deve transicionar para os creditos, obtido: {jogo.estado}"
        jogo.desenhar()
        evento_creditos = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
        pygame.event.post(evento_creditos)
        jogo.processar_eventos()
        assert jogo.estado == main.ESTADO_MENU, f"Ao sair dos créditos deve retornar ao menu, obtido: {jogo.estado}"
        print("Fluxo da Cena Final e Créditos concluído com retorno ao menu: OK")

    print(f"\n=== SMOKE TEST PASSOU COM SUCESSO (Fases 1 até {max_fase}) ===")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Smoke test para Fake-id")
    parser.add_argument("--max-fase", type=int, default=1, help="Número máximo da fase a testar (1 a 11)")
    args = parser.parse_args()

    try:
        testar_fases(args.max_fase)
        sys.exit(0)
    except AssertionError as e:
        print(f"\n[ERRO DE SMOKE TEST]: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[EXCEÇÃO NÃO TRATADA]: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
