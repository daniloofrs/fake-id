"""
test_bloco_a.py — Bateria de Testes para o Bloco A (Fases 1, 2 e 3 do Plano Mestre):
1. Motor de Spritesheets & Ciclos de Animação 8-Bit (AnimadorSprite em Player e Enemy).
2. Motor de Chiptune & Trilha Sonora Multiversal (AudioManager BGM procedural e canais).
3. Cenários Vivos & Hazards Interativos nas 11 Dimensões (LEVEL_DATA hazards, dano e impulso).
"""

import os
import sys
import pathlib

ROOT_DIR = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

os.environ["SDL_VIDEODRIVER"] = "dummy"

import pygame
import main
import animacao
import audio
import importlib


def test_animacao_motor():
    print("[TEST BLOCO A.1] Motor de Spritesheets e Ciclos de Animação 8-Bit...")
    surface_teste = pygame.Surface((16, 22), pygame.SRCALPHA)
    pygame.draw.rect(surface_teste, (50, 100, 200), (0, 0, 16, 22))

    animador = animacao.criar_animador_entidade(surface_teste, tipo="player")
    assert "idle" in animador.animacoes
    assert "walk" in animador.animacoes
    assert "attack" in animador.animacoes
    assert "hurt" in animador.animacoes

    # Testa avanço de frames e alternância de estados
    animador.definir_estado("walk")
    assert animador.estado_atual == "walk"
    q1 = animador.obter_quadro_atual()
    assert q1 is not None

    for _ in range(10):
        animador.atualizar()
    q2 = animador.obter_quadro_atual()
    assert q2 is not None

    # Testa espelhamento para a esquerda
    animador.olhando_direita = False
    q_esq = animador.obter_quadro_atual()
    assert q_esq.get_size() == q1.get_size()

    # Testa integração com Player
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    player = jogo.player
    assert hasattr(player, "animador")
    assert player.animador.estado_atual == "idle"

    # Simula ataque e verifica transição para "attack"
    player.iniciar_ataque()
    player.atualizar()
    assert player.animador.estado_atual == "attack"

    # Testa integração com Inimigo
    inimigo = jogo.inimigos[0]
    assert hasattr(inimigo, "animador")
    inimigo.tempo_hit = 5
    inimigo.atualizar(player.rect, jogo.paredes)
    assert inimigo.animador.estado_atual == "hurt"
    print("  -> Ciclos de animação de Player e Inimigo validados com 100% de sucesso: OK")


def test_chiptune_audio_engine():
    print("\n[TEST BLOCO A.2] Motor de Chiptune e Trilha Sonora Multiversal...")
    gerenciador = audio.get_audio()
    # Mesmo em ambiente dummy, as rotinas de geração e métodos devem rodar sem exceção
    gerenciador.definir_volume_bgm(0.4)
    gerenciador.definir_volume_sfx(0.6)
    assert gerenciador.volume_bgm == 0.4
    assert gerenciador.volume_sfx == 0.6

    # Testa troca de músicas BGM
    gerenciador.tocar_bgm("menu")
    gerenciador.tocar_bgm("fase_01")
    gerenciador.tocar_bgm("fase_05")
    gerenciador.tocar_bgm("fase_11")
    gerenciador.tocar_bgm("vitoria", loop=False)
    gerenciador.parar_bgm()

    # Testa efeito sonoro de hazard
    gerenciador.tocar("hazard")
    gerenciador.tocar("golpe")
    print("  -> Chiptune BGM multiversal e canais de áudio operando perfeitamente: OK")


def test_hazards_declarative_schema_and_gameplay():
    print("\n[TEST BLOCO A.3] Cenários Vivos e Hazards Interativos (11 Fases)...")
    # 1. Valida que TODAS as 11 fases possuem declaração válida de hazards
    for f in range(1, 12):
        mod = importlib.import_module(f"levels.level_{f:02d}")
        data = mod.LEVEL_DATA
        assert "hazards" in data, f"Fase {f} deve conter campo declarativo 'hazards'"
        assert isinstance(data["hazards"], list), f"Fase {f}: hazards deve ser uma lista"
        assert len(data["hazards"]) > 0, f"Fase {f} deve ter ao menos um perigo de cenário"
        for haz in data["hazards"]:
            assert "tipo" in haz and "x" in haz and "y" in haz and "dano" in haz and "efeito" in haz, (
                f"Fase {f}: hazard com estrutura incompleta: {haz}"
            )
        print(f"  -> Fase {f:02d} ({data['nome']}): {len(data['hazards'])} hazard(s) declarados.")

    # 2. Testa colisão de gameplay com hazard de dano na Fase 1 (Esporos)
    jogo = main.Jogo()
    jogo.iniciar_fase(1)
    haz = jogo.hazards[0]
    
    # Posiciona o jogador exatamente dentro do hazard
    jogo.player.x = float(haz["x"] + haz["largura"] // 2)
    jogo.player.y = float(haz["y"] + haz["altura"] // 2)
    jogo.player.rect.center = (round(jogo.player.x), round(jogo.player.y))

    hp_antes = jogo.player.vida
    jogo.atualizar()
    assert jogo.player.vida < hp_antes, "Jogador deve ter sofrido dano ao entrar na área de esporos"
    print("  -> Dano contínuo de esporos na Fase 1 verificado com sucesso.")

    # 3. Testa elemento mecânico de mola de impulso na Fase 5 (Sonic)
    jogo.iniciar_fase(5)
    mola = jogo.hazards[0]
    assert mola["tipo"] == "mola"
    assert mola["efeito"] == "impulso"

    jogo.player.x = float(mola["x"] + mola["largura"] // 2)
    jogo.player.y = float(mola["y"] + mola["altura"] // 2)
    jogo.player.rect.center = (round(jogo.player.x), round(jogo.player.y))
    jogo.player.kb_vx = 0.0

    jogo.atualizar()
    assert jogo.player.kb_vx > 0.0, "Mola da Fase 5 deve aplicar impulso horizontal no jogador"
    print("  -> Mecânica de mola e impulso interativo na Fase 5 validada.")

    print("  -> Todos os requisitos de hazards e cenários vivos cumpridos: OK")


if __name__ == "__main__":
    test_animacao_motor()
    test_chiptune_audio_engine()
    test_hazards_declarative_schema_and_gameplay()
    print("\n========================================================")
    print("BLOCO A (FASES 1, 2 E 3) VALIDADO COM 100% DE SUCESSO!")
    print("========================================================")
