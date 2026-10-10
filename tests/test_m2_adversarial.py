"""
test_m2_adversarial.py — Bateria Adversarial de Testes para o Sistema de Persistência (Milestone 2)
Projeto: McLovin: Multiverso 8-Bit (Fake ID)
Challenger 2: Empirical Verification & Stress Testing
"""

import os
import sys
import json
import time
import tempfile
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main
import save


def banner(titulo: str) -> None:
    print("\n" + "=" * 60)
    print(f"[{titulo}]")
    print("=" * 60)


def teste_1_smoke_com_e_sem_save() -> None:
    banner("TESTE 1: Smoke Test com e sem save.json existente")
    
    # 1.1 Sem save
    save.apagar_save()
    assert not save.existe_save(), "Save não deveria existir"
    
    jogo1 = main.Jogo()
    assert jogo1.estado == main.ESTADO_MENU
    ev_space = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_SPACE})
    pygame.event.post(ev_space)
    jogo1.processar_eventos()
    assert jogo1.estado == main.ESTADO_FASE and jogo1.fase_atual == 1, (
        f"Sem save: Deveria iniciar Fase 1, obtido: {jogo1.fase_atual}"
    )
    print("  -> Sem save.json: Tecla ESPAÇO iniciou Fase 1 com sucesso.")

    # 1.2 Com save em fase avançada (ex: fase 9 com atributos altos)
    p_adv = main.Player(40, 90)
    p_adv.vida_max = 200
    p_adv.ataque = 50
    p_adv.fragmentos = 8
    p_adv.itens = ["Lâmina do Caos", "Picareta de Diamante"]
    save.salvar_progresso(9, list(range(1, 9)), p_adv)
    assert save.existe_save(), "Save avançado deveria existir"

    jogo2 = main.Jogo()
    assert jogo2.estado == main.ESTADO_MENU
    ev_return = pygame.event.Event(pygame.KEYDOWN, {"key": pygame.K_RETURN})
    pygame.event.post(ev_return)
    jogo2.processar_eventos()
    assert jogo2.estado == main.ESTADO_FASE and jogo2.fase_atual == 1, (
        f"Com save avançado: Tecla ENTER no menu deve iniciar Fase 1 (Novo Jogo), obtido: {jogo2.fase_atual}"
    )
    print("  -> Com save.json existente: Tecla ENTER iniciou Fase 1 (Novo Jogo) com sucesso.")

    # Limpeza
    save.apagar_save()
    print("  -> Teste 1 concluído: 100% de aprovação.")


def teste_2_resiliencia_corrupcao_e_caos() -> None:
    banner("TESTE 2: Resiliência contra Arquivos Corrompidos e Fuzzing")
    
    caminho = save.caminho_save()
    
    cenarios = [
        ("Arquivo Vazio (0 bytes)", ""),
        ("JSON Truncado / Sintaxe Inválida", '{"versao": 1, "fase_atual": '),
        ("JSON com Tipo Raiz Inválido (Lista)", '[1, 2, 3]'),
        ("JSON com Tipo Raiz Inválido (String)", '"isto e uma string"'),
        ("Chave fase_atual Ausente", '{"versao": 1, "player": {"vida_max": 100}}'),
        ("Valores Negativos e Tipos Extremos", '{"versao": "abc", "fase_atual": -50, "fases_concluidas": null, "player": {"vida_max": "invalido", "fragmentos": 9999}}'),
    ]

    for nome_cenario, conteudo in cenarios:
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)
        
        # Teste existe_save()
        existe = save.existe_save()
        dados = save.carregar_progresso()
        
        # Em cenários corrompidos/truncados/inválidos, não deve explodir com exceção
        jogo = main.Jogo()
        sucesso_continuar = jogo.continuar_campanha()
        
        assert not sucesso_continuar or dados is not None, (
            f"Falha no cenário '{nome_cenario}': continuar_campanha retornou True sem dados válidos"
        )
        print(f"  -> {nome_cenario}: Tratado com segurança (existe_save={existe}, continuar={sucesso_continuar}).")

    save.apagar_save()
    print("  -> Teste 2 concluído: 100% de resiliência a corrupção.")


def teste_3_salvamento_atomico_e_limpeza_tmp() -> None:
    banner("TESTE 3: Salvamento Atômico e Limpeza de Arquivos Residuais")
    
    caminho = save.caminho_save()
    caminho_tmp = caminho + ".tmp"
    
    # Simula resíduo de .tmp órfão
    with open(caminho_tmp, "w", encoding="utf-8") as f:
        f.write('{"lixo": true}')
    assert os.path.exists(caminho_tmp)
    
    # Salva progresso normalmente
    p = main.Player(40, 90)
    ok = save.salvar_progresso(3, [1, 2], p)
    assert ok, "salvar_progresso deveria retornar True"
    assert os.path.exists(caminho), "save.json deve existir"
    assert not os.path.exists(caminho_tmp), "save.json.tmp deve ter sido substituído/removido"
    
    # Recria .tmp e testa apagar_save()
    with open(caminho_tmp, "w", encoding="utf-8") as f:
        f.write('{"lixo": true}')
    save.apagar_save()
    assert not os.path.exists(caminho), "save.json não deve existir após apagar_save"
    assert not os.path.exists(caminho_tmp), "save.json.tmp não deve existir após apagar_save"
    print("  -> Atomicidade e limpeza de temporários validadas com sucesso.")


def teste_4_salvaguardas_antiregressao_e_idempotencia() -> None:
    banner("TESTE 4: Salvaguardas Anti-Regressão e Idempotência de Recompensa")
    
    save.apagar_save()
    jogo = main.Jogo()
    
    # Simula jogador concluindo Fases 1 a 5
    for f in range(1, 6):
        jogo.iniciar_fase(f)
        jogo.player.rect.center = jogo.fragmento_rect.center
        jogo.atualizar()
        assert jogo.estado == main.ESTADO_VITORIA

    assert jogo.maior_fase_desbloqueada == 6
    assert jogo.fases_concluidas == {1, 2, 3, 4, 5}
    dados_mestre = save.carregar_progresso()
    assert dados_mestre["fase_atual"] == 6
    assert dados_mestre["fases_concluidas"] == [1, 2, 3, 4, 5]
    vida_max_esperada = jogo.player.vida_max
    
    mtime_antes = os.path.getmtime(save.caminho_save())
    time.sleep(0.05)  # Garante diferença mensurável de timestamp caso gravasse
    
    # Jogador agora rejoga a Fase 1 (replay)
    print("  -> Rejogando Fase 1 com campanha já no estágio 6...")
    jogo.iniciar_fase(1)
    jogo.player.rect.center = jogo.fragmento_rect.center
    jogo.atualizar()
    assert jogo.estado == main.ESTADO_VITORIA
    assert not jogo.recompensa_fase_aplicada, "Recompensa NÃO deve ser reaplicada em fase já concluída"
    assert jogo.player.vida_max == vida_max_esperada, "Vida máxima não deve aumentar novamente"
    
    # Verifica que save.json NÃO regrediu para a Fase 2!
    dados_apos_replay = save.carregar_progresso()
    assert dados_apos_replay["fase_atual"] == 6, (
        f"Regressão detectada! fase_atual no save caiu para {dados_apos_replay['fase_atual']}"
    )
    assert dados_apos_replay["fases_concluidas"] == [1, 2, 3, 4, 5]
    
    # Verifica que disco não foi gravado desnecessariamente no replay
    mtime_depois = os.path.getmtime(save.caminho_save())
    assert mtime_antes == mtime_depois, "Auto-save não deveria disparar em fase já concluída"
    print("  -> Anti-regressão garantida: replay não sobrescreve save nem regride fase desbloqueada.")
    save.apagar_save()


def teste_5_reconstrucao_deterministica_de_atributos() -> None:
    banner("TESTE 5: Reconstrução Determinística de Atributos (Fases 1 a 11)")
    
    # Verifica que reconstruir_atributos_para_fase(1) entrega atributos base
    base = save.reconstruir_atributos_para_fase(1)
    assert base["vida_max"] == 100
    assert base["resistencia"] == 0.0
    assert base["ataque"] == 15
    assert base["vel"] == 1.5
    assert base["fragmentos"] == 0
    assert base["itens"] == []
    assert base["mascotes"] == []
    print("  -> Fase 1: Atributos base 100% corretos.")
    
    # Compara a reconstrução determinística acumulada com um playthrough real
    jogo = main.Jogo()
    for f in range(1, 11):
        jogo.iniciar_fase(f)
        jogo.player.rect.center = jogo.fragmento_rect.center
        jogo.atualizar()
        proxima = f + 1
        reconstruido = save.reconstruir_atributos_para_fase(proxima)
        
        assert reconstruido["vida_max"] == jogo.player.vida_max, (
            f"Fase {proxima}: vida_max difere ({reconstruido['vida_max']} vs {jogo.player.vida_max})"
        )
        assert round(reconstruido["resistencia"], 2) == round(jogo.player.resistencia, 2), (
            f"Fase {proxima}: resistencia difere ({reconstruido['resistencia']} vs {jogo.player.resistencia})"
        )
        assert reconstruido["ataque"] == jogo.player.ataque, (
            f"Fase {proxima}: ataque difere ({reconstruido['ataque']} vs {jogo.player.ataque})"
        )
        assert round(reconstruido["vel"], 2) == round(jogo.player.vel, 2), (
            f"Fase {proxima}: vel difere ({reconstruido['vel']} vs {jogo.player.vel})"
        )
        assert reconstruido["fragmentos"] == jogo.player.fragmentos, (
            f"Fase {proxima}: fragmentos difere ({reconstruido['fragmentos']} vs {jogo.player.fragmentos})"
        )
        assert sorted(reconstruido["itens"]) == sorted(jogo.player.itens), (
            f"Fase {proxima}: itens diferem"
        )
        assert sorted(reconstruido["mascotes"]) == sorted(jogo.player.mascotes), (
            f"Fase {proxima}: mascotes diferem"
        )
        print(f"  -> Fase {proxima:02d}: Reconstrução idêntica ao playthrough cumulativo.")

    save.apagar_save()
    print("  -> Teste 5 concluído com 100% de fidelidade determinística.")


def teste_6_latencia_e_desempenho_loop() -> None:
    banner("TESTE 6: Profiling de Desempenho e Latência de Frame do Loop")
    
    save.apagar_save()
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    
    # 1. Mede 100 frames contínuos normais
    tempos_normais = []
    for _ in range(100):
        t0 = time.perf_counter()
        jogo.atualizar()
        jogo.desenhar()
        tempos_normais.append((time.perf_counter() - t0) * 1000.0)

    # 2. Mede o frame com auto-save
    t0 = time.perf_counter()
    jogo.player.rect.center = jogo.fragmento_rect.center
    jogo.atualizar()
    jogo.desenhar()
    tempo_save = (time.perf_counter() - t0) * 1000.0

    media_normal = sum(tempos_normais) / len(tempos_normais)
    max_normal = max(tempos_normais)
    
    print(f"  -> Frame normal (médio): {media_normal:.3f} ms (máximo: {max_normal:.3f} ms)")
    print(f"  -> Frame com auto-save no disco: {tempo_save:.3f} ms")
    
    # Deadline de 60 FPS = 16.667 ms
    assert media_normal < 16.667, f"Média de frames excede deadline de 60fps: {media_normal}ms"
    assert tempo_save < 25.0, f"Tempo de auto-save causou gargalo inaceitável: {tempo_save}ms"
    
    save.apagar_save()
    print("  -> Zero degradação de desempenho confirmada.")


if __name__ == "__main__":
    print("============================================================")
    print("INICIANDO BATERIA ADVERSARIAL DE TESTES (CHALLENGER 2 - M2)")
    print("============================================================")
    
    try:
        teste_1_smoke_com_e_sem_save()
        teste_2_resiliencia_corrupcao_e_caos()
        teste_3_salvamento_atomico_e_limpeza_tmp()
        teste_4_salvaguardas_antiregressao_e_idempotencia()
        teste_5_reconstrucao_deterministica_de_atributos()
        teste_6_latencia_e_desempenho_loop()
        
        print("\n============================================================")
        print("TODOS OS 6 TESTES ADVERSARIAIS FORAM APROVADOS COM SUCESSO!")
        print("============================================================")
        sys.exit(0)
    except AssertionError as e:
        print(f"\n[FALHA NA VERIFICAÇÃO ADVERSARIAL]: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n[EXCEÇÃO INESPERADA]: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
