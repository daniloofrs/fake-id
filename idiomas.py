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

        # Aba Controles & Remapeamento
        "cfg_aba_geral": "GERAL",
        "cfg_aba_acessibilidade": "ACESSIBILIDADE",
        "cfg_aba_audio": "ÁUDIO",
        "cfg_aba_controles": "CONTROLES",
        "cfg_controles_titulo": "REMAPEAMENTO DE CONTROLES",
        "cfg_controles_restaurar": "RESTAURAR PADRÃO",
        "cfg_remap_mover_cima": "MOVER CIMA",
        "cfg_remap_mover_baixo": "MOVER BAIXO",
        "cfg_remap_mover_esquerda": "MOVER ESQUERDA",
        "cfg_remap_mover_direita": "MOVER DIREITA",
        "cfg_remap_atacar": "ATACAR",
        "cfg_remap_dash": "ESQUIVA (DASH)",
        "cfg_remap_teia": "TEIA / GANCHO",
        "cfg_remap_supremo": "SUPREMO (FAKE ID)",
        "cfg_remap_pausar": "PAUSAR",
        "cfg_remap_aguardando": "PRESSIONE UMA TECLA...",
        "cfg_remap_conflito": "Tecla já atribuída a outra ação!",
        "cfg_remap_dica": "ENTER: Remapear   R: Restaurar Padrões   ESC: Voltar",

        # 3 Carteiras de Identidade (Save Slots)
        "slots_titulo": "CARTEIRAS DE IDENTIDADE",
        "slots_subtitulo": "ESCOLHA UM DOCUMENTO HAVAIANO",
        "slots_carteira": "CARTEIRA #{slot}",
        "slots_vazio": "CARTEIRA EM BRANCO",
        "slots_novo": "CRIAR NOVA IDENTIDADE",
        "slots_progresso": "PROGRESSO: {percentual}%",
        "slots_fase": "DIMENSÃO {fase:02d}/11",
        "slots_tempo": "TEMPO: {tempo}",
        "slots_rank_medio": "RANK MÉDIO: {rank}",
        "slots_mascotes": "MASCOTES: {qtd}/4",
        "slots_apagar": "APAGAR CARTEIRA",
        "slots_confirmar_apagar": "TEM CERTEZA? [ENTER] CONFIRMA  [ESC] CANCELA",
        "slots_rodape": "W/S: Escolher   ENTER: Jogar   DEL: Apagar   ESC: Voltar",

        # Dojo "Boneco Havaiano"
        "dojo_titulo": "DOJO: BONECO HAVAIANO",
        "dojo_subtitulo": "TREINE COMBOS E TESTE ARMAS",
        "dojo_ultimo_hit": "ÚLTIMO HIT: {dano}",
        "dojo_dps": "DPS: {dps:.1f}",
        "dojo_combo": "COMBO: {combo}x",
        "dojo_melhor_combo": "MELHOR COMBO: {combo}x",
        "dojo_dano_total": "DANO TOTAL: {total}",
        "dojo_resetar": "REINICIAR CONTADORES",
        "dojo_rodape": "Ataque o Boneco Havaiano!   [R] Zerar   [ESC] Sair",

        # Extras do McLovin
        "extras_titulo": "EXTRAS DO McLOVIN",
        "extras_subtitulo": "MODIFICADORES RETRÔ DA SALA SECRETA",
        "extras_cabecao": "MODO CABEÇÃO",
        "extras_cabecao_desc": "McLovin com cabeça gigante estilo arcade clássico.",
        "extras_turbo": "MODO TURBO",
        "extras_turbo_desc": "Aumenta a cadência de ataque e velocidade de ação.",
        "extras_espelho": "MODO ESPELHO",
        "extras_espelho_desc": "Inverte horizontalmente a renderização da arena.",
        "extras_honolulu": "FILTRO HONOLULU",
        "extras_honolulu_desc": "Paleta tropical dourada inspirada no Havaí.",
        "extras_bloqueado": "REQUER CONCLUSÃO DA CAMPANHA",

        # Conquistas
        "conq_galeria_titulo": "GALERIA DE CONQUISTAS 8-BIT",
        "conq_desbloqueadas": "DESBLOQUEADAS: {qtd}/{total} ({pct}%)",
        "conq_toast_titulo": "CONQUISTA DESBLOQUEADA!",
        "conq_grau_ouro": "OURO",
        "conq_grau_prata": "PRATA",
        "conq_grau_bronze": "BRONZE",
        "conq_bloqueada": "??? (Bloqueada)",
        "conq_bloqueada_tag": "BLOQ",
        "conq_desc_bloqueada": "Requisito confidencial do multiverso.",
        "conq_identidade_aprovada_titulo": "Identidade Aprovada",
        "conq_identidade_aprovada_desc": "Conclua a Fase 1 e garanta seu primeiro documento havaiano.",
        "conq_esquiva_havaiana_titulo": "Esquiva Havaiana",
        "conq_esquiva_havaiana_desc": "Complete qualquer dimensão sem sofrer nenhum ponto de dano.",
        "conq_arquiteto_destrutivo_titulo": "Arquiteto Destrutivo",
        "conq_arquiteto_destrutivo_desc": "Quebre 5 blocos do cenário usando a Picareta de Diamante.",
        "conq_heroi_do_bairro_titulo": "Herói do Bairro",
        "conq_heroi_do_bairro_desc": "Dispare com sucesso a Teia do Homem-Aranha em um ponto de ancoragem.",
        "conq_zoologico_multiversal_titulo": "Zoológico Multiversal",
        "conq_zoologico_multiversal_desc": "Colete todos os 4 mascotes passivos pelo multiverso.",
        "conq_luz_no_escuro_titulo": "Sobrevivente da Madrugada",
        "conq_luz_no_escuro_desc": "Vença uma fase sob escuridão profunda.",
        "conq_quero_arma_de_fogo_titulo": "Quero Uma Arma de Fogo!",
        "conq_quero_arma_de_fogo_desc": "Alcance a sala secreta de desenvolvimento na cena final.",
        "conq_mclovin_supremo_titulo": "McLovin Supremo",
        "conq_mclovin_supremo_desc": "Derrote Shadow McLovin e restaure a integridade do multiverso.",
        "conq_autoridade_havaiana_titulo": "Autoridade Havaiana",
        "conq_autoridade_havaiana_desc": "Ative a sobrecarga suprema do Fake ID contra uma horda dimensional.",

        # Prompts Diegéticos
        "prompt_interagir": "[{tecla}] Interagir",
        "prompt_portal": "[{tecla}] Entrar no Portal",
        "prompt_teia": "[{tecla}] Lançar Teia",
        "prompt_supremo": "[{tecla}] Autoridade Havaiana",
        "prompt_dash": "[{tecla}] Esquiva",
        "prompt_atacar": "[{tecla}] Atacar",
        "prompt_dojo_bater": "Acerte o Boneco!",
        "prompt_pausar": "[{tecla}] Pausar",
        "prompt_continuar": "[ENTER] Continuar",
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

        # Controls Tab & Remapping
        "cfg_aba_geral": "GENERAL",
        "cfg_aba_acessibilidade": "ACCESSIBILITY",
        "cfg_aba_audio": "AUDIO",
        "cfg_aba_controles": "CONTROLS",
        "cfg_controles_titulo": "CONTROL REMAPPING",
        "cfg_controles_restaurar": "RESTORE DEFAULTS",
        "cfg_remap_mover_cima": "MOVE UP",
        "cfg_remap_mover_baixo": "MOVE DOWN",
        "cfg_remap_mover_esquerda": "MOVE LEFT",
        "cfg_remap_mover_direita": "MOVE RIGHT",
        "cfg_remap_atacar": "ATTACK",
        "cfg_remap_dash": "DASH",
        "cfg_remap_teia": "WEB / GRAPPLE",
        "cfg_remap_supremo": "ULTIMATE (FAKE ID)",
        "cfg_remap_pausar": "PAUSE",
        "cfg_remap_aguardando": "PRESS A KEY...",
        "cfg_remap_conflito": "Key already bound to another action!",
        "cfg_remap_dica": "ENTER: Rebind   R: Restore Defaults   ESC: Back",

        # 3 ID Cards (Save Slots)
        "slots_titulo": "ID CARDS",
        "slots_subtitulo": "CHOOSE A HAWAIIAN DOCUMENT",
        "slots_carteira": "ID CARD #{slot}",
        "slots_vazio": "BLANK ID CARD",
        "slots_novo": "CREATE NEW IDENTITY",
        "slots_progresso": "PROGRESS: {percentual}%",
        "slots_fase": "DIMENSION {fase:02d}/11",
        "slots_tempo": "TIME: {tempo}",
        "slots_rank_medio": "AVG RANK: {rank}",
        "slots_mascotes": "PETS: {qtd}/4",
        "slots_apagar": "DELETE ID CARD",
        "slots_confirmar_apagar": "ARE YOU SURE? [ENTER] CONFIRM  [ESC] CANCEL",
        "slots_rodape": "W/S: Select   ENTER: Play   DEL: Delete   ESC: Back",

        # Dojo "Hawaiian Dummy"
        "dojo_titulo": "DOJO: HAWAIIAN DUMMY",
        "dojo_subtitulo": "PRACTICE COMBOS AND TEST WEAPONS",
        "dojo_ultimo_hit": "LAST HIT: {dano}",
        "dojo_dps": "DPS: {dps:.1f}",
        "dojo_combo": "COMBO: {combo}x",
        "dojo_melhor_combo": "BEST COMBO: {combo}x",
        "dojo_dano_total": "TOTAL DAMAGE: {total}",
        "dojo_resetar": "RESET COUNTERS",
        "dojo_rodape": "Hit the Hawaiian Dummy!   [R] Reset   [ESC] Exit",

        # McLovin Extras
        "extras_titulo": "McLOVIN EXTRAS",
        "extras_subtitulo": "SECRET ROOM RETRO MODIFIERS",
        "extras_cabecao": "BIG HEAD MODE",
        "extras_cabecao_desc": "McLovin with a classic arcade giant head.",
        "extras_turbo": "TURBO MODE",
        "extras_turbo_desc": "Increases attack cadence and action speed.",
        "extras_espelho": "MIRROR MODE",
        "extras_espelho_desc": "Horizontally flips the arena rendering.",
        "extras_honolulu": "HONOLULU FILTER",
        "extras_honolulu_desc": "Golden tropical palette inspired by Hawaii.",
        "extras_bloqueado": "REQUIRES CAMPAIGN COMPLETION",

        # Achievements
        "conq_galeria_titulo": "8-BIT ACHIEVEMENTS GALLERY",
        "conq_desbloqueadas": "UNLOCKED: {qtd}/{total} ({pct}%)",
        "conq_toast_titulo": "ACHIEVEMENT UNLOCKED!",
        "conq_grau_ouro": "GOLD",
        "conq_grau_prata": "SILVER",
        "conq_grau_bronze": "BRONZE",
        "conq_bloqueada": "??? (Locked)",
        "conq_bloqueada_tag": "LOCKED",
        "conq_desc_bloqueada": "Confidential multiverse requirement.",
        "conq_identidade_aprovada_titulo": "ID Approved",
        "conq_identidade_aprovada_desc": "Clear Stage 1 and earn your first Hawaiian document.",
        "conq_esquiva_havaiana_titulo": "Hawaiian Dodge",
        "conq_esquiva_havaiana_desc": "Complete any dimension without taking a single point of damage.",
        "conq_arquiteto_destrutivo_titulo": "Destructive Architect",
        "conq_arquiteto_destrutivo_desc": "Break 5 stage blocks using the Diamond Pickaxe.",
        "conq_heroi_do_bairro_titulo": "Neighborhood Hero",
        "conq_heroi_do_bairro_desc": "Successfully fire Spider-Man's Web at an anchor point.",
        "conq_zoologico_multiversal_titulo": "Multiverse Zoo",
        "conq_zoologico_multiversal_desc": "Collect all 4 passive pets across the multiverse.",
        "conq_luz_no_escuro_titulo": "Dawn Survivor",
        "conq_luz_no_escuro_desc": "Win a stage under deep darkness.",
        "conq_quero_arma_de_fogo_titulo": "I Want a Firearm!",
        "conq_quero_arma_de_fogo_desc": "Reach the secret developer room in the ending scene.",
        "conq_mclovin_supremo_titulo": "Supreme McLovin",
        "conq_mclovin_supremo_desc": "Defeat Shadow McLovin and restore multiverse integrity.",
        "conq_autoridade_havaiana_titulo": "Hawaiian Authority",
        "conq_autoridade_havaiana_desc": "Activate the Fake ID supreme overload against a dimensional horde.",

        # Diegetic Prompts
        "prompt_interagir": "[{tecla}] Interact",
        "prompt_portal": "[{tecla}] Enter Portal",
        "prompt_teia": "[{tecla}] Shoot Web",
        "prompt_supremo": "[{tecla}] Hawaiian Authority",
        "prompt_dash": "[{tecla}] Dash",
        "prompt_atacar": "[{tecla}] Attack",
        "prompt_dojo_bater": "Hit the Dummy!",
        "prompt_pausar": "[{tecla}] Pause",
        "prompt_continuar": "[ENTER] Continue",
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
