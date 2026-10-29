"""
idiomas.py — Sistema de Internacionalização e Localização (PT-BR / EN)
para McLovin: Multiverso 8-Bit (Fake ID).

Garante troca dinâmica de idioma em tempo de execução sem dependências externas,
com fallback transparente e total resiliência contra KeyError.
"""

from __future__ import annotations
from typing import Any

IDIOMAS_DISPONIVEIS = ["pt", "en"]
_idioma_ativo = "pt"

TEXTOS: dict[str, dict[str, str]] = {
    "pt": {
        # Menu Principal
        "menu_mclovin_em": "* McLOVIN EM: *",
        "menu_subtitulo": "== MULTIVERSO 8-BIT ==",
        "menu_doc": "DOC. 616",
        "menu_novo_jogo": "NOVO JOGO",
        "menu_continuar": "CONTINUAR",
        "menu_selecao_fases": "SELEÇÃO DE FASES",
        "menu_codice": "CÓDICE MULTIVERSAL",
        "menu_conquistas": "CONQUISTAS", "menu_sala_retro": "SALA RETRÔ & EXTRAS", "menu_creditos": "CRÉDITOS",
        "menu_configuracoes": "CONFIGURAÇÕES",
        "menu_sair": "SAIR",
        "menu_sem_permadeath": "11 DIMENSÕES  |  1 DESTINO  |  SEM PERMADEATH",
        "menu_rodape": "[W/S] Navegar   [ENTER] Selecionar   [F11] Tela Cheia",
        "menu_dimensao_progresso": "DIMENSÃO {fase:02d}/11  |  FRAGS: {frags}/10",

        # HUD
        "hud_hp": "HP",
        "hud_frag": "Frag",
        "hud_inim": "Inim",
        "hud_fase": "Fase",

        # Telas de Estado
        "vitoria_titulo": "FASE CONCLUÍDA!",
        "vitoria_fragmento": "Fragmento Dimensional Recuperado!",
        "vitoria_recompensa": "Recompensa:",
        "vitoria_recompensa_ja_obtida": "Recompensa já obtida anteriormente.",
        "vitoria_nenhuma": "Nenhuma",
        "vitoria_continuar": "ENTER ou ESPAÇO para continuar",
        "game_over_titulo": "VOCÊ MORREU",
        "game_over_reiniciar": "Pressione R para reiniciar a fase",
        "game_over_atributos": "Seus atributos conquistados foram mantidos.",
        "pausa_titulo": "PAUSADO",
        "pausa_continuar": "ESPAÇO ou ESC para continuar",
        "pausa_sair_menu": "Q para voltar ao Menu Principal",

        # Configurações
        "cfg_titulo": "CONFIGURAÇÕES",
        "cfg_screenshake": "SCREENSHAKE (TREMOR)",
        "cfg_vibracao": "VIBRAÇÃO GAMEPAD",
        "cfg_speedrun": "CRONÔMETRO SPEEDRUN",
        "cfg_assist": "ASSIST MODE",
        "cfg_daltonico": "PALETA DALTONISMO",
        "cfg_vol_geral": "VOLUME GERAL",
        "cfg_vol_bgm": "VOLUME MÚSICA",
        "cfg_vol_sfx": "VOLUME EFEITOS",
        "cfg_crt": "FILTRO RETRÔ CRT",
        "cfg_crt_desligado": "DESLIGADO",
        "cfg_crt_suave": "SUAVE",
        "cfg_crt_arcade": "ARCADE TUBÃO",
        "cfg_clima": "CLIMA DINÂMICO",
        "cfg_clima_ligado": "LIGADO",
        "cfg_clima_desligado": "DESLIGADO",
        "cfg_idioma": "IDIOMA / LANGUAGE",
        "cfg_tela_cheia": "TELA CHEIA",
        "cfg_voltar": "VOLTAR",
        "cfg_ligado": "LIGADO",
        "cfg_desligado": "DESLIGADO",
        "cfg_assist_desligado": "DESLIGADO",
        "cfg_assist_leve": "-25% DANO",
        "cfg_assist_max": "-50% DANO",
        "cfg_daltonico_padrao": "PADRÃO",
        "cfg_daltonico_protan": "PROTANOPIA",
        "cfg_daltonico_deuteran": "DEUTERANOPIA",
        "cfg_daltonico_tritan": "TRITANOPIA",
        "cfg_rodape": "W/S: Mover   ESPAÇO: Alternar   ESC: Voltar",

        # Scorecard
        "scorecard_titulo": "SCORECARD MULTIVERSAL",
        "scorecard_rank_final": "RANK FINAL",
        "scorecard_tempo_total": "TEMPO",
        "scorecard_pontos": "PTS",
        "scorecard_continuar": "[ENTER / ESPAÇO] Continuar",

        # Códice / Bestiário CCGS
        "codice_rodape_bestiario": "Q/E: Abas   W/S: Inimigo   ESPAÇO: Pose/Walk   ENTER: Tema   ESC: Voltar",
        "codice_nota_mclovin": "NOTA DO McLOVIN:",
        "menu_dica_0": "Inicie uma nova jornada pelas 11 dimensões do multiverso!",
        "menu_dica_1": "Retome sua campanha do último ponto de salvamento.",
        "menu_dica_2": "Rejogue qualquer dimensão desbloqueada em busca do Rank S.",
        "menu_dica_3": "Explore o Bestiário animado em 4 quadros, dimensões e relíquias.",
        "menu_dica_4": "Confira seus troféus de bronze, prata e ouro conquistados.",
        "menu_dica_5": "Ouça a Jukebox 8-bit, visite o Museu e jogue a Maratona Arcade.",
        "menu_dica_6": "Ajuste áudio, filtro CRT, clima dinâmico e acessibilidade.",
        "menu_dica_7": "Conheça os criadores do projeto acadêmico Fake ID.",
        "menu_dica_8": "Salva configurações e encerra a sessão multiversal.",
    },
    "en": {
        # Main Menu
        "menu_mclovin_em": "* McLOVIN IN: *",
        "menu_subtitulo": "== 8-BIT MULTIVERSE ==",
        "menu_doc": "DOC. 616",
        "menu_novo_jogo": "NEW GAME",
        "menu_continuar": "CONTINUE",
        "menu_selecao_fases": "STAGE SELECT",
        "menu_codice": "MULTIVERSE CODEX",
        "menu_conquistas": "ACHIEVEMENTS", "menu_sala_retro": "RETRO ROOM & EXTRAS", "menu_creditos": "CREDITS",
        "menu_configuracoes": "SETTINGS",
        "menu_sair": "QUIT",
        "menu_sem_permadeath": "11 DIMENSIONS  |  1 DESTINY  |  NO PERMADEATH",
        "menu_rodape": "[W/S] Navigate   [ENTER] Select   [F11] Fullscreen",
        "menu_dimensao_progresso": "DIMENSION {fase:02d}/11  |  FRAGS: {frags}/10",

        # HUD
        "hud_hp": "HP",
        "hud_frag": "Frag",
        "hud_inim": "Enemies",
        "hud_fase": "Stage",

        # State Screens
        "vitoria_titulo": "STAGE COMPLETE!",
        "vitoria_fragmento": "Dimensional Fragment Recovered!",
        "vitoria_recompensa": "Reward:",
        "vitoria_recompensa_ja_obtida": "Reward already claimed previously.",
        "vitoria_nenhuma": "None",
        "vitoria_continuar": "ENTER or SPACE to continue",
        "game_over_titulo": "YOU DIED",
        "game_over_reiniciar": "Press R to restart stage",
        "game_over_atributos": "Your acquired attributes were kept.",
        "pausa_titulo": "PAUSED",
        "pausa_continuar": "SPACE or ESC to continue",
        "pausa_sair_menu": "Q to return to Main Menu",

        # Settings
        "cfg_titulo": "SETTINGS",
        "cfg_screenshake": "SCREENSHAKE",
        "cfg_vibracao": "GAMEPAD RUMBLE",
        "cfg_speedrun": "SPEEDRUN TIMER",
        "cfg_assist": "ASSIST MODE",
        "cfg_daltonico": "COLORBLIND MODE",
        "cfg_vol_geral": "MASTER VOLUME",
        "cfg_vol_bgm": "MUSIC VOLUME",
        "cfg_vol_sfx": "SFX VOLUME",
        "cfg_crt": "RETRO CRT FILTER",
        "cfg_crt_desligado": "OFF",
        "cfg_crt_suave": "SMOOTH",
        "cfg_crt_arcade": "ARCADE TUBE",
        "cfg_clima": "DYNAMIC WEATHER",
        "cfg_clima_ligado": "ON",
        "cfg_clima_desligado": "OFF",
        "cfg_idioma": "LANGUAGE / IDIOMA",
        "cfg_tela_cheia": "FULLSCREEN",
        "cfg_voltar": "BACK",
        "cfg_ligado": "ON",
        "cfg_desligado": "OFF",
        "cfg_assist_desligado": "OFF",
        "cfg_assist_leve": "-25% DAMAGE",
        "cfg_assist_max": "-50% DAMAGE",
        "cfg_daltonico_padrao": "DEFAULT",
        "cfg_daltonico_protan": "PROTANOPIA",
        "cfg_daltonico_deuteran": "DEUTERANOPIA",
        "cfg_daltonico_tritan": "TRITANOPIA",
        "cfg_rodape": "W/S: Move   SPACE: Toggle   ESC: Back",

        # Scorecard
        "scorecard_titulo": "MULTIVERSE SCORECARD",
        "scorecard_rank_final": "FINAL RANK",
        "scorecard_tempo_total": "TIME",
        "scorecard_pontos": "PTS",
        "scorecard_continuar": "[ENTER / SPACE] Continue",

        # Codex / Bestiary CCGS
        "codice_rodape_bestiario": "Q/E: Tabs   W/S: Enemy   SPACE: Pose/Walk   ENTER: Theme   ESC: Back",
        "codice_nota_mclovin": "McLOVIN'S NOTE:",
        "menu_dica_0": "Start a brand new journey across all 11 dimensions!",
        "menu_dica_1": "Resume your campaign from the last checkpoint.",
        "menu_dica_2": "Replay any unlocked dimension to chase Rank S.",
        "menu_dica_3": "Inspect the 4-frame animated Bestiary, dimensions and relics.",
        "menu_dica_4": "View your unlocked bronze, silver and gold trophies.",
        "menu_dica_5": "Listen to the 8-bit Jukebox, visit the Museum and play Boss Rush.",
        "menu_dica_6": "Customize audio, CRT filter, weather and accessibility.",
        "menu_dica_7": "Meet the creators of the Fake ID academic project.",
        "menu_dica_8": "Save settings and exit the multiverse session.",
    },
}


def obter_idioma_atual() -> str:
    """Retorna o código do idioma ativo ('pt' ou 'en')."""
    return _idioma_ativo


def definir_idioma(idioma: str) -> None:
    """Define o idioma ativo do sistema com validação segura."""
    global _idioma_ativo
    if idioma.lower() in IDIOMAS_DISPONIVEIS:
        _idioma_ativo = idioma.lower()
    else:
        _idioma_ativo = "pt"


def t(chave: str, **kwargs: Any) -> str:
    """
    Traduz uma chave para o idioma ativo.
    Fallback automático para 'pt' se a chave não existir em 'en'.
    Retorna a própria chave caso não encontrada em nenhum idioma (fail-safe).
    Suporta interpolação de variáveis via kwargs (ex: t('menu_dimensao_progresso', fase=1, frags=0)).
    """
    dicionario_idioma = TEXTOS.get(_idioma_ativo, TEXTOS["pt"])
    texto = dicionario_idioma.get(chave)
    if texto is None:
        texto = TEXTOS["pt"].get(chave, chave)
    if kwargs:
        try:
            return texto.format(**kwargs)
        except Exception:
            return texto
    return texto
