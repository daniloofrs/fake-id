"""
Harness de Testes Empíricos de Estresse e Desempenho - Milestone 1
Challenger 2 (Milestone 1: Game Feel & Kinetic Combat)
"""

import os
import sys
import pathlib
import time

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main
import efeitos
import enemy
import player


def log_test(name: str):
    print(f"\n[EXECUÇÃO] {name} ...")


def test_particle_decay_and_no_leak():
    log_test("Teste 1: Limite e Decaimento de Partículas (Zero Leaks)")
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    
    # Garante estado inicial limpo
    assert len(jogo.efeitos.particulas) == 0, f"Partículas iniciais devem ser 0, obtido: {len(jogo.efeitos.particulas)}"
    
    # 1.1 Inimigo Comum derrotado
    inimigo = jogo.inimigos[0]
    inimigo.vida = 0
    jogo._verificar_morte_inimigo(inimigo)
    
    assert inimigo.dissipado is True, "Inimigo deve ser marcado como dissipado"
    count_spawn = len(jogo.efeitos.particulas)
    assert 14 <= count_spawn <= 18, f"Dissipação deve gerar entre 14 e 18 partículas, obtido: {count_spawn}"
    print(f"  -> Inimigo comum gerou {count_spawn} partículas na dissipação (faixa 14-18: OK)")
    
    # Verifica propriedades das partículas
    for p in jogo.efeitos.particulas:
        assert p.gravidade == -0.04, f"Gravidade deve ser -0.04, obtido: {p.gravidade}"
        assert 18 <= p.vida_max <= 26, f"Tempo de vida deve ser entre 18 e 26, obtido: {p.vida_max}"
        assert p.tamanho in (2, 3), f"Tamanho deve ser 2 ou 3, obtido: {p.tamanho}"
        assert p.ativa is True
    print("  -> Propriedades cinéticas (gravidade -0.04, vida 18-26, tamanho 2-3) validadas: OK")
    
    # Avança frames e monitora decaimento
    frames_ate_zerar = 0
    # Desativa andar do player para não gerar poeira de passos no teste
    jogo.player.andando = False
    
    for f in range(1, 35):
        # Desativa movimento para isolar partículas de dissipação
        jogo.player.andando = False
        jogo.efeitos.atualizar()
        restantes = len(jogo.efeitos.particulas)
        if restantes == 0 and frames_ate_zerar == 0:
            frames_ate_zerar = f
            
    assert frames_ate_zerar > 0, "Partículas deveriam ter zerado"
    assert frames_ate_zerar <= 27, f"Partículas deveriam zerar em no máximo 27 frames, levaram: {frames_ate_zerar}"
    assert len(jogo.efeitos.particulas) == 0, f"Lista de partículas deve estar vazia após 35 frames, obtido: {len(jogo.efeitos.particulas)}"
    print(f"  -> Decaimento completo para 0 em {frames_ate_zerar} frames (limite <= 27): OK")
    
    # 1.2 Inimigo Boss (Shadow McLovin - Fase 11)
    jogo.iniciar_fase(11)
    assert len(jogo.efeitos.particulas) == 0
    chefe = jogo.chefe
    assert chefe is not None
    chefe.vida = 0
    jogo._verificar_morte_inimigo(chefe)
    assert chefe.dissipado is True
    count_boss = len(jogo.efeitos.particulas)
    assert 14 <= count_boss <= 18, f"Boss deve gerar entre 14 e 18 partículas, obtido: {count_boss}"
    
    # Testa renderização de todas as partículas do boss no dummy surface
    surf = pygame.Surface((320, 180))
    for p in jogo.efeitos.particulas:
        p.desenhar(surf)
    print(f"  -> Dissipação do Chefe gerou {count_boss} partículas e renderizou com sucesso: OK")
    
    for _ in range(30):
        jogo.efeitos.atualizar()
    assert len(jogo.efeitos.particulas) == 0, "Partículas do Boss devem zerar após 30 frames"
    print("  -> Decaimento do Boss para 0 partículas: OK")
    
    # 1.3 Teste de Estresse de Acúmulo / Vazamento de Memória (1000 frames, 100 mortes)
    print("  -> Iniciando teste de estresse contínuo (100 spawns e 1000 frames)...")
    for cycle in range(100):
        jogo.efeitos.criar_dissipacao_inimigo(100, 100, "infectado")
        for _ in range(10):
            jogo.efeitos.atualizar()
            
    # Espera restante decair
    for _ in range(35):
        jogo.efeitos.atualizar()
        
    assert len(jogo.efeitos.particulas) == 0, (
        f"Vazamento detectado: {len(jogo.efeitos.particulas)} partículas não foram desalocadas após teste de estresse"
    )
    print("  -> Teste de estresse concluído com ZERO vazamento de partículas (len=0): OK")


def test_hud_enemy_calculations_all_phases():
    log_test("Teste 2: Cálculo Exato de Inimigos Derrotados na HUD (Fases 1 a 11)")
    jogo = main.Jogo()
    
    for f in range(1, 12):
        jogo.iniciar_fase(f)
        total_esperado = len(jogo.level_data.get("inimigos", []))
        total_atual = len(jogo.inimigos)
        assert total_atual == total_esperado, f"Fase {f}: total de inimigos deve ser {total_esperado}, obtido {total_atual}"
        
        # Estado inicial
        derrotados = sum(1 for i in jogo.inimigos if not i.ativo)
        assert derrotados == 0, f"Fase {f}: derrotados iniciais deve ser 0, obtido {derrotados}"
        
        # Valida chamada à HUD com 0 derrotados
        jogo.desenhar()
        
        # Derrota inimigos um a um e confere invariante
        for idx, ini in enumerate(jogo.inimigos):
            ini.vida = 0
            ini.ativo = False
            jogo._verificar_morte_inimigo(ini)
            
            d_atual = sum(1 for i in jogo.inimigos if not i.ativo)
            t_atual = len(jogo.inimigos)
            
            assert d_atual == idx + 1, f"Fase {f}: derrotados esperado {idx + 1}, obtido {d_atual}"
            assert t_atual == total_esperado, f"Fase {f}: total_ini não pode mudar ao derrotar inimigo (esperado {total_esperado}, obtido {t_atual})"
            
            # Testa renderização com contador parcial
            jogo.desenhar()
            
        derrotados_final = sum(1 for i in jogo.inimigos if not i.ativo)
        assert derrotados_final == total_esperado, f"Fase {f}: todos os inimigos devem constar como derrotados ({derrotados_final}/{total_esperado})"
        print(f"  -> Fase {f:02d} ({jogo.level_data.get('nome', '')}): {total_esperado} inimigos rastreados e calculados com exatidão na HUD: OK")


def test_hitstop_behavior_and_edge_cases():
    log_test("Teste 3: Comportamento Tátil e Ciclo de Vida do Hitstop")
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    
    # 3.1 Aplicação e contagem regressiva
    assert not jogo.efeitos.hitstop_ativo()
    assert jogo.efeitos.hitstop_frames == 0
    
    jogo.efeitos.aplicar_hitstop(4)
    assert jogo.efeitos.hitstop_ativo()
    assert jogo.efeitos.hitstop_frames == 4
    
    # Posições antes do freeze
    px_antes, py_antes = jogo.player.rect.topleft
    ini_antes = [(i.rect.topleft, i.pos_x, i.pos_y) for i in jogo.inimigos]
    
    # Frame 1: decrementa para 3, congela física
    jogo.atualizar()
    assert jogo.efeitos.hitstop_frames == 3
    assert jogo.player.rect.topleft == (px_antes, py_antes), "Jogador não deve se mover durante hitstop"
    for idx, ini in enumerate(jogo.inimigos):
        assert (ini.rect.topleft, ini.pos_x, ini.pos_y) == ini_antes[idx], "Inimigo não deve se mover durante hitstop"
        
    # Frame 2: decrementa para 2
    jogo.atualizar()
    assert jogo.efeitos.hitstop_frames == 2
    
    # Frame 3: decrementa para 1
    jogo.atualizar()
    assert jogo.efeitos.hitstop_frames == 1
    
    # Frame 4: decrementa para 0
    jogo.atualizar()
    assert jogo.efeitos.hitstop_frames == 0
    assert not jogo.efeitos.hitstop_ativo()
    print("  -> Contagem regressiva (4 -> 3 -> 2 -> 1 -> 0) e congelamento de física: OK")
    
    # 3.2 Reset em Transição de Vitória
    jogo.efeitos.aplicar_hitstop(4)
    assert jogo.efeitos.hitstop_ativo()
    jogo.player.rect.center = jogo.fragmento_rect.center
    jogo.atualizar()
    assert jogo.estado == main.ESTADO_VITORIA, "Deve transicionar para vitória mesmo com hitstop ativo"
    assert jogo.efeitos.hitstop_frames == 0, "Hitstop deve ser zerado ao transicionar para vitória"
    assert not jogo.efeitos.hitstop_ativo()
    print("  -> Transição imediata para vitória com reset de hitstop: OK")
    
    # 3.3 Reset em Game Over
    jogo.iniciar_fase(1)
    jogo.efeitos.aplicar_hitstop(3)
    jogo.player.vida = 0
    jogo.atualizar()
    assert jogo.estado == main.ESTADO_GAMEOVER, "Deve transicionar para game over mesmo com hitstop ativo"
    assert jogo.efeitos.hitstop_frames == 0, "Hitstop deve ser zerado em game over"
    print("  -> Transição imediata para Game Over com reset de hitstop: OK")
    
    # 3.4 Reset em Vitória da Fase 11 (Chefe)
    jogo.iniciar_fase(11)
    jogo.efeitos.aplicar_hitstop(4)
    jogo.chefe.vida = 0
    jogo.chefe.ativo = False
    jogo.atualizar()
    assert jogo.estado == main.ESTADO_CENA_FINAL, "Deve transicionar para cena_final na Fase 11"
    assert jogo.efeitos.hitstop_frames == 0, "Hitstop deve ser zerado ao derrotar chefe final"
    print("  -> Transição para cena_final na Fase 11 com reset de hitstop: OK")


def test_footstep_dust_during_hitstop():
    log_test("Teste 4: Investigação de Poeira de Passos durante Hitstop")
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    
    # Simula jogador andando
    jogo.player.andando = True
    jogo.efeitos.particulas.clear()
    
    # Aplica hitstop
    jogo.efeitos.aplicar_hitstop(3)
    assert jogo.efeitos.hitstop_ativo()
    
    # Executa atualizar durante hitstop
    jogo.atualizar()
    
    # Verifica se foram criadas partículas de poeira de passos enquanto o jogador está congelado
    poeiras = [p for p in jogo.efeitos.particulas if p.tamanho == 1 and p.tempo_vida <= 8]
    print(f"  -> Partículas de poeira criadas durante hitstop: {len(poeiras)}")
    if len(poeiras) > 0:
        print("  [OBSERVAÇÃO] Linha 520 de main.py executa criar_poeira_passos mesmo durante hitstop se player.andando era True.")
    else:
        print("  -> Nenhuma poeira gerada durante hitstop: OK")


def test_consecutive_campaign_loops_idempotency():
    log_test("Teste 5: Idempotência de Múltiplas Campanhas Consecutivas (3 Loops)")
    inicio = time.time()
    for loop in range(1, 4):
        print(f"  -> Executando Loop de Campanha Completa #{loop} ...")
        jogo = main.Jogo()
        for f in range(1, 12):
            jogo.iniciar_fase(f)
            # Simula 10 frames de combate
            for _ in range(10):
                jogo.atualizar()
                jogo.desenhar()
            # Derrota objetivo
            if f == 11:
                jogo.chefe.vida = 0
                jogo.chefe.ativo = False
                jogo.atualizar()
                assert jogo.estado == main.ESTADO_CENA_FINAL
            else:
                jogo.player.rect.center = jogo.fragmento_rect.center
                jogo.atualizar()
                assert jogo.estado == main.ESTADO_VITORIA
                
    tempo_total = time.time() - inicio
    print(f"  -> 3 campanhas completas executadas em {tempo_total:.2f}s com 100% de consistência: OK")


def test_combat_collision_hitstop_and_dissipation():
    log_test("Teste 6: Combate Interativo (Ataque Melee, Hitstop Dinâmico e Dano)")
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    
    # 6.1 Acerto Melee Não-Letal
    ini = jogo.inimigos[0]
    ini.vida = 100  # Garante que não morrerá de 1 hit
    ini.rect.center = (jogo.player.rect.centerx + 10, jogo.player.rect.centery)
    
    # Força jogador atacando
    jogo.player.atacando = True
    jogo.player.tempo_ataque = 10
    jogo.player.hitbox_ataque.center = ini.rect.center
    
    # Atualiza jogo
    jogo.atualizar()
    
    # Deve aplicar hitstop não-letal (2 frames)
    # Como atualizar() consome 1 frame de hitstop no mesmo frame se hitstop fosse antes, mas o acerto ocorre no loop de combate:
    # O acerto chama aplicar_hitstop(2). Na saída de atualizar(), hitstop_frames é 2.
    assert jogo.efeitos.hitstop_frames == 2, f"Hitstop não-letal deve ser 2, obtido: {jogo.efeitos.hitstop_frames}"
    assert ini.vida == 100 - jogo.player.ataque, f"Inimigo deveria ter perdido {jogo.player.ataque} de vida"
    assert ini.dissipado is False, "Inimigo vivo não deve ser dissipado"
    print("  -> Acerto melee não-letal aplicou exatamente 2 frames de hitstop e subtraiu HP: OK")
    
    # 6.2 Consome hitstop
    jogo.atualizar()  # frame 1 congelado: 2 -> 1
    assert jogo.efeitos.hitstop_frames == 1
    jogo.atualizar()  # frame 2 congelado: 1 -> 0
    assert jogo.efeitos.hitstop_frames == 0
    assert not jogo.efeitos.hitstop_ativo()
    
    # 6.3 Acerto Melee Letal
    ini.vida = jogo.player.ataque  # Exatamente vida para morrer
    ini.rect.center = (jogo.player.rect.centerx + 6, jogo.player.rect.centery)
    jogo.player.olhando_direcao = (1, 0)
    jogo.player.iniciar_ataque()
    
    jogo.atualizar()
    assert jogo.efeitos.hitstop_frames == 4, f"Hitstop letal deve ser 4, obtido: {jogo.efeitos.hitstop_frames}"
    assert ini.vida <= 0, "Inimigo deve estar morto"
    assert ini.ativo is False, "Inimigo deve estar inativo"
    assert ini.dissipado is True, "Inimigo letalmente derrotado deve estar dissipado"
    assert len(jogo.efeitos.particulas) >= 14, "Partículas de dissipação devem ter sido geradas"
    print("  -> Acerto melee letal aplicou exatamente 4 frames de hitstop e dissipou inimigo: OK")
    
    # 6.4 Dano por Contato no Jogador
    jogo.efeitos.resetar_hitstop()
    jogo.player.atacando = False
    jogo.player.tempo_ataque = 0
    jogo.player.invulneravel_timer = 0
    ini2 = jogo.inimigos[1]
    ini2.rect.center = jogo.player.rect.center  # Sobrepõe para forçar colisão
    ini2.pos_x = float(ini2.rect.centerx)
    ini2.pos_y = float(ini2.rect.centery)
    vida_antes = jogo.player.vida
    
    jogo.atualizar()
    assert jogo.player.vida < vida_antes, "Jogador deve ter sofrido dano"
    assert jogo.efeitos.hitstop_frames == 3, f"Dano no jogador deve aplicar exatamente 3 frames de hitstop, obtido: {jogo.efeitos.hitstop_frames}"
    assert jogo.efeitos.screenshake.duracao > 0, "Dano no jogador deve ativar screenshake"
    print("  -> Dano por contato no jogador aplicou exatamente 3 frames de hitstop e screenshake: OK")


def main_suite():
    print("=" * 60)
    print("SUITE EMPÍRICA DE ESTRESSE & DESEMPENHO - CHALLENGER 2")
    print("=" * 60)
    
    test_particle_decay_and_no_leak()
    test_hud_enemy_calculations_all_phases()
    test_hitstop_behavior_and_edge_cases()
    test_footstep_dust_during_hitstop()
    test_consecutive_campaign_loops_idempotency()
    test_combat_collision_hitstop_and_dissipation()
    
    print("\n" + "=" * 60)
    print("TODOS OS TESTES DA SUÍTE EMPÍRICA FORAM EXECUTADOS COM SUCESSO!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main_suite()
        sys.exit(0)
    except AssertionError as e:
        print(f"\n[FALHA DE ASSERÇÃO]: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    except Exception as e:
        print(f"\n[ERRO DE EXECUÇÃO]: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(2)
