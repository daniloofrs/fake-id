"""
save.py — Sistema de Persistência e Salvamento Automático
Projeto: McLovin: Multiverso 8-Bit (Fake ID)

Gerencia salvamento atômico, leitura resiliente, verificação de integridade
e reconstrução determinística de atributos para a seleção de fases.
"""

from __future__ import annotations

import importlib
import json
import os
import shutil
from typing import Any

# Resolução de caminho absoluto ancorado à raiz do projeto
try:
    from recursos import caminho_absoluto
except ImportError:
    _BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    def caminho_absoluto(rel: str) -> str:
        return rel if os.path.isabs(rel) else os.path.join(_BASE_DIR, rel)


NOME_ARQUIVO_SAVE = "save.json"
SLOTS_DISPONIVEIS = (1, 2, 3)
_slot_ativo = 1

KEYBINDS_PADRAO: dict[str, str] = {
    "mover_cima": "w",
    "mover_baixo": "s",
    "mover_esquerda": "a",
    "mover_direita": "d",
    "atacar": "space",
    "dash": "lshift",
    "teia": "e",
    "supremo": "q",
    "pausar": "escape",
}

EXTRAS_MCLOVIN_PADRAO: dict[str, bool] = {
    "cabecao": False,
    "turbo": False,
    "espelho": False,
    "honolulu": False,
}

CONFIGURACOES_PADRAO: dict[str, Any] = {
    "screenshake": True,
    "tela_cheia": True,
    "vibracao": True,
    "speedrun": False,
    "idioma": "pt",
    "daltonismo": "padrao",
    "assist": "desligado",
    "crt": "desligado",
    "clima_dinamico": True,
    "volume_geral": 0.7,
    "volume_bgm": 0.7,
    "volume_sfx": 0.7,
    "tema_menu": "hollow_knight",
    "estilo_hud": "minimalista",
    "notificacoes_combate": "cinematica",
    "keybinds": dict(KEYBINDS_PADRAO),
    "extras_mclovin": dict(EXTRAS_MCLOVIN_PADRAO),
}

# Recompensas canônicas de fallback (conforme README.md e levels/SCHEMA.md)
RECOMPENSAS_CANONICAS: dict[int, dict] = {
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


def _validar_slot(slot: int | None) -> int:
    """Valida e normaliza o número do slot (1..3), usando _slot_ativo quando None."""
    if slot is None:
        return _slot_ativo
    try:
        s = int(slot)
    except (TypeError, ValueError):
        return _slot_ativo
    return max(1, min(3, s))


def definir_slot_ativo(slot: int) -> int:
    """Define o slot ativo global (1, 2 ou 3) e retorna o valor aplicado."""
    global _slot_ativo
    _slot_ativo = _validar_slot(slot)
    return _slot_ativo


def obter_slot_ativo() -> int:
    """Retorna o slot ativo atual (1, 2 ou 3)."""
    return _slot_ativo


def _diretorio_saves() -> str:
    """Retorna o diretório base para resolução de arquivos de slot."""
    caminho_env = os.environ.get("FAKEID_SAVE_PATH")
    if caminho_env:
        return os.path.dirname(os.path.abspath(caminho_env))
    return os.path.dirname(caminho_absoluto(NOME_ARQUIVO_SAVE))


def _caminho_slot_direto(slot: int, diretorio: str | None = None) -> str:
    """Retorna o caminho de save_slot_{slot}.json sem disparar migração."""
    s = max(1, min(3, int(slot)))
    nome = f"save_slot_{s}.json"
    if diretorio is not None:
        return os.path.join(diretorio, nome)
    caminho_env = os.environ.get("FAKEID_SAVE_PATH")
    if caminho_env:
        return os.path.join(os.path.dirname(os.path.abspath(caminho_env)), nome)
    return caminho_absoluto(nome)


def migrar_save_legado(diretorio: str | None = None) -> bool:
    """
    Migra save.json legado para save_slot_1.json de forma não-destrutiva
    apenas quando nenhum dos 3 slots existir ainda.
    Retorna True se uma migração foi realizada.
    """
    if diretorio is not None:
        caminho_legado = os.path.join(diretorio, NOME_ARQUIVO_SAVE)
    else:
        caminho_env = os.environ.get("FAKEID_SAVE_PATH")
        if caminho_env:
            caminho_legado = os.path.join(os.path.dirname(os.path.abspath(caminho_env)), NOME_ARQUIVO_SAVE)
        else:
            caminho_legado = caminho_absoluto(NOME_ARQUIVO_SAVE)

    if not os.path.isfile(caminho_legado):
        return False

    caminhos_slots = [_caminho_slot_direto(s, diretorio=diretorio) for s in SLOTS_DISPONIVEIS]
    if any(os.path.exists(p) for p in caminhos_slots):
        return False

    destino = caminhos_slots[0]
    destino_tmp = destino + ".tmp"
    try:
        shutil.copy2(caminho_legado, destino_tmp)
        os.replace(destino_tmp, destino)
        return True
    except Exception:
        if os.path.exists(destino_tmp):
            try:
                os.remove(destino_tmp)
            except OSError:
                pass
        return False


def caminho_save(slot: int | None = None, caminho_arquivo: str | None = None) -> str:
    """
    Retorna o caminho do arquivo de save.
    - Se caminho_arquivo for informado explicitamente, retorna-o diretamente.
    - Se FAKEID_SAVE_PATH estiver definido e slot for None, preserva 100% o comportamento legado.
    - Caso contrário, resolve save_slot_{slot}.json (com migração não-destrutiva de save.json).
    """
    if caminho_arquivo:
        return caminho_arquivo
    caminho_env = os.environ.get("FAKEID_SAVE_PATH")
    if caminho_env and slot is None:
        return caminho_env
    migrar_save_legado()
    s = _validar_slot(slot)
    return _caminho_slot_direto(s)


def _obter_recompensa_fase(fase: int) -> dict:
    """
    Obtém os dados declarativos de recompensa da fase a partir de levels/level_XX.py,
    com fallback seguro para a tabela canônica.
    """
    try:
        nome_modulo = f"levels.level_{fase:02d}"
        modulo = importlib.import_module(nome_modulo)
        level_data = getattr(modulo, "LEVEL_DATA", {})
        recompensa = level_data.get("recompensa")
        if isinstance(recompensa, dict):
            return recompensa
    except Exception:
        pass
    return RECOMPENSAS_CANONICAS.get(fase, {})


def _sanitizar_keybinds(raw: Any) -> dict[str, str]:
    """Sanitiza dicionário de keybinds garantindo todas as ações padrão."""
    res = dict(KEYBINDS_PADRAO)
    if isinstance(raw, dict):
        for acao, padrao in KEYBINDS_PADRAO.items():
            val = raw.get(acao)
            if isinstance(val, str) and val.strip():
                res[acao] = val.strip().lower()
    return res


def _sanitizar_extras_mclovin(raw: Any) -> dict[str, bool]:
    """Sanitiza dicionário de extras do McLovin garantindo flags booleanas."""
    res = dict(EXTRAS_MCLOVIN_PADRAO)
    if isinstance(raw, dict):
        for chave in EXTRAS_MCLOVIN_PADRAO:
            if chave in raw:
                res[chave] = bool(raw[chave])
    return res


def existe_save(slot: int | None = None, caminho_arquivo: str | None = None) -> bool:
    """
    Retorna True se o arquivo existir e contiver JSON válido com a chave 'fase_atual'.
    Retorna False para arquivos inexistentes, vazios ou corrompidos.
    """
    caminho = caminho_save(slot=slot, caminho_arquivo=caminho_arquivo)
    if not os.path.isfile(caminho):
        return False
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)
        return isinstance(dados, dict) and "fase_atual" in dados
    except Exception:
        return False


def carregar_progresso(slot: int | None = None, caminho_arquivo: str | None = None) -> dict | None:
    """
    Lê e valida o arquivo de save de forma segura.
    Retorna o dicionário com os dados estruturados e sanitizados,
    ou None em caso de ausência, erro de I/O ou corrupção do arquivo.
    """
    caminho = caminho_save(slot=slot, caminho_arquivo=caminho_arquivo)
    if not os.path.isfile(caminho):
        return None

    try:
        with open(caminho, "r", encoding="utf-8") as f:
            dados = json.load(f)

        if not isinstance(dados, dict):
            return None

        if "fase_atual" not in dados:
            return None

        versao = int(dados.get("versao", 1))
        fase_atual = int(dados.get("fase_atual", 1))
        fase_atual = max(1, min(11, fase_atual))

        fases_raw = dados.get("fases_concluidas", [])
        if isinstance(fases_raw, (list, set, tuple)):
            fases_concluidas = sorted(
                list({int(x) for x in fases_raw if isinstance(x, (int, float, str)) and str(x).isdigit()})
            )
        else:
            fases_concluidas = []

        p_raw = dados.get("player", {})
        if not isinstance(p_raw, dict):
            p_raw = {}

        player_data = {
            "vida_max": int(p_raw.get("vida_max", 100)),
            "resistencia": round(float(p_raw.get("resistencia", 0.0)), 4),
            "ataque": int(p_raw.get("ataque", 15)),
            "vel": round(float(p_raw.get("vel", 1.5)), 4),
            "fragmentos": max(0, min(10, int(p_raw.get("fragmentos", 0)))),
            "itens": [str(x) for x in p_raw.get("itens", []) if isinstance(x, (str, int))],
            "mascotes": [str(x) for x in p_raw.get("mascotes", []) if isinstance(x, (str, int))],
        }

        cfg_raw = dados.get("configuracoes", {})
        if not isinstance(cfg_raw, dict):
            cfg_raw = {}

        configuracoes = {
            "screenshake": bool(cfg_raw.get("screenshake", True)),
            "tela_cheia": bool(cfg_raw.get("tela_cheia", True)),
        }
        if "crt" in cfg_raw:
            configuracoes["crt"] = str(cfg_raw["crt"])
        if "clima_dinamico" in cfg_raw:
            configuracoes["clima_dinamico"] = bool(cfg_raw["clima_dinamico"])
        if "vibracao" in cfg_raw:
            configuracoes["vibracao"] = bool(cfg_raw["vibracao"])
        if "speedrun" in cfg_raw:
            configuracoes["speedrun"] = bool(cfg_raw["speedrun"])
        if "idioma" in cfg_raw:
            configuracoes["idioma"] = str(cfg_raw["idioma"])
        if "daltonismo" in cfg_raw:
            configuracoes["daltonismo"] = str(cfg_raw["daltonismo"])
        if "assist" in cfg_raw:
            configuracoes["assist"] = str(cfg_raw["assist"])
        if "volume_geral" in cfg_raw:
            try:
                configuracoes["volume_geral"] = round(float(cfg_raw["volume_geral"]), 2)
            except Exception:
                configuracoes["volume_geral"] = 0.7
        if "volume_bgm" in cfg_raw:
            try:
                configuracoes["volume_bgm"] = round(float(cfg_raw["volume_bgm"]), 2)
            except Exception:
                configuracoes["volume_bgm"] = 0.7
        if "volume_sfx" in cfg_raw:
            try:
                configuracoes["volume_sfx"] = round(float(cfg_raw["volume_sfx"]), 2)
            except Exception:
                configuracoes["volume_sfx"] = 0.7
        if "tema_menu" in cfg_raw:
            configuracoes["tema_menu"] = str(cfg_raw["tema_menu"]) if cfg_raw["tema_menu"] in ("hollow_knight", "cyber_glass") else "hollow_knight"
        if "estilo_hud" in cfg_raw:
            configuracoes["estilo_hud"] = str(cfg_raw["estilo_hud"]) if cfg_raw["estilo_hud"] in ("minimalista", "classico") else "minimalista"
        if "notificacoes_combate" in cfg_raw:
            configuracoes["notificacoes_combate"] = str(cfg_raw["notificacoes_combate"]) if cfg_raw["notificacoes_combate"] in ("cinematica", "foco_combate") else "cinematica"
        if "keybinds" in cfg_raw:
            configuracoes["keybinds"] = _sanitizar_keybinds(cfg_raw["keybinds"])
        if "extras_mclovin" in cfg_raw:
            configuracoes["extras_mclovin"] = _sanitizar_extras_mclovin(cfg_raw["extras_mclovin"])

        conquistas_raw = dados.get("conquistas", [])
        if isinstance(conquistas_raw, (list, set, tuple)):
            conquistas = [str(x) for x in conquistas_raw if isinstance(x, str)]
        else:
            conquistas = []

        ranks_raw = dados.get("ranks", {})
        ranks = ranks_raw if isinstance(ranks_raw, dict) else {}

        arcade_raw = dados.get("arcade", {})
        arcade = arcade_raw if isinstance(arcade_raw, dict) else {}

        return {
            "versao": versao,
            "fase_atual": fase_atual,
            "fases_concluidas": fases_concluidas,
            "player": player_data,
            "configuracoes": configuracoes,
            "conquistas": conquistas,
            "ranks": ranks,
            "arcade": arcade,
        }
    except Exception:
        return None


def salvar_progresso(
    fase_atual: int,
    fases_concluidas: set[int] | list[int],
    player: Any,
    configuracoes: dict | None = None,
    conquistas: list[str] | set[str] | None = None,
    ranks: dict | None = None,
    arcade: dict | None = None,
    slot: int | None = None,
    caminho_arquivo: str | None = None,
) -> bool:
    """
    Serializa o progresso do jogo usando gravação atômica (.tmp + os.replace).
    Garante que falhas súbitas ou travamentos não corrompam o save pré-existente.

    Parâmetros:
    - fase_atual: próximo número de fase desbloqueado para continuar (1 a 11).
    - fases_concluidas: conjunto ou lista de fases já concluídas.
    - player: instância de Player ou dicionário com atributos persistentes.
    - configuracoes: dicionário opcional com opções do usuário (screenshake, tela_cheia, vibracao, speedrun, acessibilidade).
    - conquistas: lista ou conjunto opcional de IDs de conquistas desbloqueadas.
    - ranks: dicionário opcional com métricas de desempenho e ranks por fase.
    - arcade: dicionário opcional com placar de recordes e iniciais do Hall da Fama.

    Retorna True se gravado com sucesso, ou False em caso de falha.
    """
    if isinstance(player, dict):
        vida_max = int(player.get("vida_max", 100))
        resistencia = round(float(player.get("resistencia", 0.0)), 4)
        ataque = int(player.get("ataque", 15))
        vel = round(float(player.get("vel", 1.5)), 4)
        fragmentos = int(player.get("fragmentos", 0))
        itens = list(player.get("itens", []))
        mascotes = list(player.get("mascotes", []))
    else:
        vida_max = int(getattr(player, "vida_max", 100))
        resistencia = round(float(getattr(player, "resistencia", 0.0)), 4)
        ataque = int(getattr(player, "ataque", 15))
        vel = round(float(getattr(player, "vel", 1.5)), 4)
        fragmentos = int(getattr(player, "fragmentos", 0))
        itens = list(getattr(player, "itens", []))
        mascotes = list(getattr(player, "mascotes", []))

    fases_list = sorted(list({int(f) for f in fases_concluidas}))

    if configuracoes is None:
        cfg_final = dict(CONFIGURACOES_PADRAO)
        cfg_final["keybinds"] = dict(KEYBINDS_PADRAO)
        cfg_final["extras_mclovin"] = dict(EXTRAS_MCLOVIN_PADRAO)
    else:
        cfg_final = dict(configuracoes)
        if "keybinds" in cfg_final:
            cfg_final["keybinds"] = _sanitizar_keybinds(cfg_final["keybinds"])
        if "extras_mclovin" in cfg_final:
            cfg_final["extras_mclovin"] = _sanitizar_extras_mclovin(cfg_final["extras_mclovin"])

    save_anterior = None
    if conquistas is None or ranks is None or arcade is None:
        save_anterior = carregar_progresso(slot=slot, caminho_arquivo=caminho_arquivo)

    # Preserva conquistas existentes se não foram fornecidas explicitamente
    if conquistas is None:
        conquistas_final = save_anterior.get("conquistas", []) if save_anterior else []
    else:
        conquistas_final = sorted(list({str(c) for c in conquistas if isinstance(c, (str, int))}))

    # Preserva ranks existentes se não foram fornecidos explicitamente
    if ranks is None:
        ranks_final = save_anterior.get("ranks", {}) if save_anterior else {}
    else:
        ranks_final = dict(ranks)

    # Preserva arcade existente se não fornecido explicitamente
    if arcade is None:
        arcade_final = save_anterior.get("arcade", {}) if save_anterior else {}
    else:
        arcade_final = dict(arcade)

    dados = {
        "versao": 1,
        "fase_atual": int(fase_atual),
        "fases_concluidas": fases_list,
        "player": {
            "vida_max": vida_max,
            "resistencia": resistencia,
            "ataque": ataque,
            "vel": vel,
            "fragmentos": max(0, min(10, fragmentos)),
            "itens": itens,
            "mascotes": mascotes,
        },
        "configuracoes": cfg_final,
        "conquistas": conquistas_final,
        "ranks": ranks_final,
        "arcade": arcade_final,
    }

    caminho = caminho_save(slot=slot, caminho_arquivo=caminho_arquivo)
    caminho_tmp = caminho + ".tmp"
    diretorio = os.path.dirname(caminho)
    if diretorio:
        os.makedirs(diretorio, exist_ok=True)

    try:
        with open(caminho_tmp, "w", encoding="utf-8") as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(caminho_tmp, caminho)
        return True
    except Exception:
        if os.path.exists(caminho_tmp):
            try:
                os.remove(caminho_tmp)
            except OSError:
                pass
        return False


def apagar_save(slot: int | None = None, caminho_arquivo: str | None = None) -> bool:
    """
    Remove o arquivo de save alvo e eventuais resquícios de .tmp de forma segura.
    Retorna True se o arquivo não existe mais no disco.
    """
    sucesso = True
    caminho = caminho_save(slot=slot, caminho_arquivo=caminho_arquivo)
    caminho_tmp = caminho + ".tmp"
    for p in (caminho, caminho_tmp):
        if os.path.exists(p):
            try:
                os.remove(p)
            except OSError:
                sucesso = False
    return sucesso


def _calcular_rank_medio(ranks: dict) -> str:
    """Calcula a letra de rank médio (S/A/B/C/D) a partir do dicionário de ranks por fase."""
    if not isinstance(ranks, dict) or not ranks:
        return "-"
    pesos = {"S": 5, "A": 4, "B": 3, "C": 2, "D": 1}
    letras = ["", "D", "C", "B", "A", "S"]
    valores = []
    for info in ranks.values():
        if isinstance(info, dict):
            r = str(info.get("rank", "")).upper()
            if r in pesos:
                valores.append(pesos[r])
    if not valores:
        return "-"
    media = round(sum(valores) / len(valores))
    media = max(1, min(5, media))
    return letras[media]


def _calcular_tempo_total(ranks: dict) -> float:
    """Soma os tempos registrados por fase em ranks."""
    if not isinstance(ranks, dict):
        return 0.0
    total = 0.0
    for info in ranks.values():
        if isinstance(info, dict):
            val = info.get("tempo_segundos", info.get("tempo", 0.0))
            if isinstance(val, (int, float)):
                total += float(val)
    return round(total, 2)


def listar_resumo_slots() -> list[dict]:
    """
    Retorna uma lista com o resumo dos 3 slots de save:
    slot, existe, percentual, tempo_total, rank_medio, mascotes, fase_atual, fragmentos.
    Executa migração não-destrutiva de save.json legado para o Slot 1 se aplicável.
    """
    migrar_save_legado()
    resumos: list[dict] = []
    for s in SLOTS_DISPONIVEIS:
        dados = carregar_progresso(slot=s)
        if not dados:
            resumos.append({
                "slot": s,
                "existe": False,
                "percentual": 0,
                "tempo_total": 0.0,
                "rank_medio": "-",
                "mascotes": [],
                "fase_atual": 1,
                "fragmentos": 0,
            })
            continue

        fases_conc = dados.get("fases_concluidas", [])
        percentual = max(0, min(100, int(round((len(fases_conc) / 11.0) * 100))))
        ranks = dados.get("ranks", {})
        player_data = dados.get("player", {})
        resumos.append({
            "slot": s,
            "existe": True,
            "percentual": percentual,
            "tempo_total": _calcular_tempo_total(ranks),
            "rank_medio": _calcular_rank_medio(ranks),
            "mascotes": list(player_data.get("mascotes", [])),
            "fase_atual": int(dados.get("fase_atual", 1)),
            "fragmentos": int(player_data.get("fragmentos", 0)),
        })
    return resumos


def reconstruir_atributos_para_fase(fase_desejada: int) -> dict:
    """
    Reconstrói de forma determinística os atributos acumulados canônicos para uma fase (1 a 11).
    Aplica as recompensas de todas as fases anteriores (1 até fase_desejada - 1).

    Retorna um dicionário compatível com o bloco 'player' de save.json:
    {
        'vida_max': int,
        'resistencia': float,
        'ataque': int,
        'vel': float,
        'fragmentos': int,
        'itens': list[str],
        'mascotes': list[str]
    }
    """
    fase_alvo = max(1, min(11, int(fase_desejada)))

    vida_max = 100
    resistencia = 0.0
    ataque = 15
    vel = 1.5
    fragmentos = 0
    itens: list[str] = []
    mascotes: list[str] = []

    for f in range(1, fase_alvo):
        recompensa = _obter_recompensa_fase(f)
        atributos = recompensa.get("atributos", {})
        if "vida_max" in atributos:
            vida_max += int(atributos["vida_max"])
        if "resistencia" in atributos:
            resistencia = round(resistencia + float(atributos["resistencia"]), 4)
        if "ataque" in atributos:
            ataque += int(atributos["ataque"])
        if "vel" in atributos:
            vel = round(vel + float(atributos["vel"]), 4)

        for item in recompensa.get("itens", []):
            if item not in itens:
                itens.append(item)

        for mascote in recompensa.get("mascotes", []):
            if mascote not in mascotes:
                mascotes.append(mascote)

        fragmentos = min(10, fragmentos + 1)

    return {
        "vida_max": vida_max,
        "resistencia": round(resistencia, 4),
        "ataque": ataque,
        "vel": round(vel, 4),
        "fragmentos": fragmentos,
        "itens": itens,
        "mascotes": mascotes,
    }


def aplicar_atributos_no_player(player: Any, atributos: dict) -> None:
    """
    Utilitário para aplicar um dicionário de atributos (proveniente de save ou reconstrução)
    diretamente na instância de Player.
    """
    if not isinstance(atributos, dict):
        return
    if "vida_max" in atributos:
        player.vida_max = int(atributos["vida_max"])
        player.vida = player.vida_max
    if "resistencia" in atributos:
        player.resistencia = float(atributos["resistencia"])
    if "ataque" in atributos:
        player.ataque = int(atributos["ataque"])
    if "vel" in atributos:
        player.vel = float(atributos["vel"])
    if "fragmentos" in atributos:
        player.fragmentos = int(atributos["fragmentos"])
    if "itens" in atributos:
        player.itens = list(atributos["itens"])
    if "mascotes" in atributos:
        player.mascotes = list(atributos["mascotes"])


def registrar_rank_fase(fase_id: int, rank_info: dict) -> bool:
    """Registra ou atualiza o melhor rank de uma dimensão no save."""
    progresso = carregar_progresso()
    if not progresso:
        return False
    ranks = dict(progresso.get("ranks", {}))
    ranks[str(fase_id)] = rank_info if not isinstance(ranks.get(str(fase_id)), dict) or rank_info.get("pontos", 0) >= ranks[str(fase_id)].get("pontos", 0) else ranks[str(fase_id)]
    return salvar_progresso(
        fase_atual=progresso["fase_atual"],
        fases_concluidas=progresso["fases_concluidas"],
        player=progresso["player"],
        configuracoes=progresso["configuracoes"],
        conquistas=progresso["conquistas"],
        ranks=ranks,
        arcade=progresso.get("arcade"),
    )


def obter_leaderboard_arcade(fase_id: int | None = None) -> list[dict]:
    """Retorna os registros do Hall da Fama Arcade para a fase informada (ou 'geral')."""
    progresso = carregar_progresso()
    if not progresso:
        return []
    arcade = progresso.get("arcade", {})
    chave = str(fase_id) if fase_id is not None else "geral"
    return list(arcade.get(chave, []))


def eh_novo_recorde_arcade(fase_id: int, pontos: int) -> bool:
    """Retorna True se a pontuação se qualifica para o Top 5 da dimensão."""
    leaderboard = obter_leaderboard_arcade(fase_id)
    if len(leaderboard) < 5:
        return True
    menor_pontuacao = min(reg.get("pontos", 0) for reg in leaderboard)
    return pontos > menor_pontuacao


def registrar_recorde_arcade(
    fase_id: int,
    iniciais: str,
    pontos: int,
    tempo_formatado: str,
    rank: str,
) -> bool:
    """Insere um novo recorde no Hall da Fama Arcade com iniciais (Top 5)."""
    progresso = carregar_progresso()
    if not progresso:
        progresso = {
            "fase_atual": 1,
            "fases_concluidas": [],
            "player": {
                "vida_max": 100,
                "vida": 100,
                "ataque": 15,
                "resistencia": 0.0,
                "vel": 1.5,
                "itens": [],
                "mascotes": [],
                "fragmentos": 0,
            },
            "configuracoes": {},
            "conquistas": [],
            "ranks": {},
            "arcade": {},
        }
    arcade = dict(progresso.get("arcade", {}))
    chave = str(fase_id)
    lista = list(arcade.get(chave, []))
    novo_item = {
        "tag": (iniciais.strip().upper() or "AAA")[:3],
        "pontos": int(pontos),
        "tempo": str(tempo_formatado),
        "rank": str(rank),
    }
    lista.append(novo_item)
    lista.sort(key=lambda x: x["pontos"], reverse=True)
    arcade[chave] = lista[:5]

    return salvar_progresso(
        fase_atual=progresso["fase_atual"],
        fases_concluidas=progresso["fases_concluidas"],
        player=progresso["player"],
        configuracoes=progresso["configuracoes"],
        conquistas=progresso["conquistas"],
        ranks=progresso.get("ranks"),
        arcade=arcade,
    )


def carregar_configuracoes(slot: int | None = None) -> dict:
    """
    Carrega as configurações salvas pelo usuário, completando com CONFIGURACOES_PADRAO.
    """
    prog = carregar_progresso(slot=slot)
    cfg = dict(CONFIGURACOES_PADRAO)
    cfg["keybinds"] = dict(KEYBINDS_PADRAO)
    cfg["extras_mclovin"] = dict(EXTRAS_MCLOVIN_PADRAO)
    if prog and isinstance(prog.get("configuracoes"), dict):
        cfg_salva = dict(prog["configuracoes"])
        kb = cfg_salva.pop("keybinds", None)
        ex = cfg_salva.pop("extras_mclovin", None)
        cfg.update(cfg_salva)
        if kb is not None:
            cfg["keybinds"] = _sanitizar_keybinds(kb)
        if ex is not None:
            cfg["extras_mclovin"] = _sanitizar_extras_mclovin(ex)
    if cfg.get("tema_menu") not in ("hollow_knight", "cyber_glass"):
        cfg["tema_menu"] = "hollow_knight"
    if cfg.get("estilo_hud") not in ("minimalista", "classico"):
        cfg["estilo_hud"] = "minimalista"
    if cfg.get("notificacoes_combate") not in ("cinematica", "foco_combate"):
        cfg["notificacoes_combate"] = "cinematica"
    return cfg


def salvar_configuracoes(configuracoes: dict, slot: int | None = None) -> bool:
    """
    Grava o dicionário de configurações atômico preservando o save existente ou criando um novo.
    """
    prog = carregar_progresso(slot=slot)
    cfg_para_salvar = dict(CONFIGURACOES_PADRAO)
    cfg_para_salvar["keybinds"] = dict(KEYBINDS_PADRAO)
    cfg_para_salvar["extras_mclovin"] = dict(EXTRAS_MCLOVIN_PADRAO)
    cfg_in = dict(configuracoes)
    kb = cfg_in.pop("keybinds", None)
    ex = cfg_in.pop("extras_mclovin", None)
    cfg_para_salvar.update(cfg_in)
    if kb is not None:
        cfg_para_salvar["keybinds"] = _sanitizar_keybinds(kb)
    if ex is not None:
        cfg_para_salvar["extras_mclovin"] = _sanitizar_extras_mclovin(ex)
    if cfg_para_salvar.get("tema_menu") not in ("hollow_knight", "cyber_glass"):
        cfg_para_salvar["tema_menu"] = "hollow_knight"
    if cfg_para_salvar.get("estilo_hud") not in ("minimalista", "classico"):
        cfg_para_salvar["estilo_hud"] = "minimalista"
    if cfg_para_salvar.get("notificacoes_combate") not in ("cinematica", "foco_combate"):
        cfg_para_salvar["notificacoes_combate"] = "cinematica"

    if prog:
        return salvar_progresso(
            fase_atual=prog.get("fase_atual", 1),
            fases_concluidas=prog.get("fases_concluidas", []),
            player=prog.get("player", {}),
            configuracoes=cfg_para_salvar,
            conquistas=prog.get("conquistas", []),
            ranks=prog.get("ranks", {}),
            arcade=prog.get("arcade", {}),
            slot=slot,
        )
    return salvar_progresso(
        fase_atual=1,
        fases_concluidas=[],
        player={},
        configuracoes=cfg_para_salvar,
        conquistas=[],
        ranks={},
        arcade={},
        slot=slot,
    )


