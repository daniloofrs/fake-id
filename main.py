"""
Motor Principal e Loop de Jogo — Fake ID
11 Fases + Batalha Final + Cena dos Criadores

Resolução Lógica Interna: 320x180 (16:9 pixel art).
Escala da Janela: Full HD (escala 6x = 1920x1080) com ajuste dinâmico e F11 para tela cheia.
"""

from __future__ import annotations
import ctypes
import importlib
import os
import sys
import math
import random
import pygame

# DPI Awareness e AppUserModelID no Windows antes de inicializar o display
if sys.platform == "win32":
    try:
        # Registra ID explícito de aplicativo para o Windows exibir o ícone personalizado na barra de tarefas (mesmo rodando via python main.py)
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("uniesp.fakeid.multiverse.1.5")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

from player import Player, aplicar_deadzone_radial
from enemy import Enemy
from ui import UI, FALAS_MCLOVIN_FASES
from mascote import Mascote, ProjetilMascote
import recursos
from recursos import carregar_fundo, carregar_textura_obstaculo
from audio import get_audio
import efeitos
from efeitos import GerenciadorEfeitos, ProjetilInimigo, CardFase, FendaDimensional
from conquistas import GerenciadorConquistas, CATALOGO_CONQUISTAS
import codice
import save
import rankings
import idiomas
import props
import codec
from codec import GerenciadorCodec
import clima
from clima import SistemaClima


# --- Configurações de Resolução e Escala ---
LARGURA_LOGICA = 640
ALTURA_LOGICA = 360
ESCALA_PADRAO = 3  # Modo nativo Full HD 1920x1080 (3x 640x360)
FPS = 60

# --- Estados do Jogo ---
ESTADO_ABERTURA = "abertura"
ESTADO_MENU = "menu"
ESTADO_FASE = "fase"
ESTADO_PAUSA = "pausa"
ESTADO_VITORIA = "vitoria"
ESTADO_GAMEOVER = "game_over"
ESTADO_CENA_FINAL = "cena_final"
ESTADO_SELECAO_FASES = "selecao_fases"
ESTADO_CONFIGURACOES = "configuracoes"
ESTADO_CODICE = "codice"
ESTADO_CONQUISTAS = "conquistas"
ESTADO_INTRO = "intro"
ESTADO_HALL_DA_FAMA = "hall_da_fama"
ESTADO_INICIAIS_ARCADE = "iniciais_arcade"
ESTADO_SOUND_TEST = "sound_test"
ESTADO_CREDITOS = "creditos"
ESTADO_SAFE_ROOM = "safe_room"
ESTADO_VIDEO_INTRO = "video_intro"
ESTADO_TRANSICAO_PORTAL = "transicao_portal"
ESTADO_DOJO = "dojo"

_MAPA_ALIAS_TECLAS: dict[str, int] = {
    "space": pygame.K_SPACE,
    "espaco": pygame.K_SPACE,
    "lshift": pygame.K_LSHIFT,
    "rshift": pygame.K_RSHIFT,
    "shift": pygame.K_LSHIFT,
    "return": pygame.K_RETURN,
    "enter": pygame.K_RETURN,
    "escape": pygame.K_ESCAPE,
    "esc": pygame.K_ESCAPE,
    "tab": pygame.K_TAB,
}


class _TeclasMapeadasProxy:
    """Proxy zero-alloc que mapeia keybinds configurados mantendo os atalhos padrão ativos."""

    def __init__(self) -> None:
        self._base = None
        self._extras: dict[int, tuple[int, ...]] = {}

    def configurar(self, base, extras: dict[int, tuple[int, ...]]) -> _TeclasMapeadasProxy:
        self._base = base
        self._extras = extras
        return self

    def __getitem__(self, key: int) -> bool:
        base = self._base
        if base is None:
            return False
        try:
            if base[key]:
                return True
        except (KeyError, IndexError, TypeError):
            pass
        alt_keys = self._extras.get(key)
        if alt_keys:
            for ak in alt_keys:
                try:
                    if base[ak]:
                        return True
                except (KeyError, IndexError, TypeError):
                    pass
        return False

MAPA_NOMES_ARMAS: dict[str, str] = {
    "fake_id": "FAKE ID",
    "lamina": "LAMINA DO CAOS",
    "picareta": "PICARETA",
    "faca": "FACA",
}

FAIXAS_SOUND_TEST = [
    ("menu", "bgm"),
    ("fase_01", "bgm"),
    ("fase_02", "bgm"),
    ("fase_03", "bgm"),
    ("fase_04", "bgm"),
    ("fase_05", "bgm"),
    ("fase_06", "bgm"),
    ("fase_07", "bgm"),
    ("fase_08", "bgm"),
    ("fase_09", "bgm"),
    ("fase_10", "bgm"),
    ("fase_11", "bgm"),
    ("vitoria", "bgm"),
    ("safe_room", "bgm"),
    ("sfx_golpe", "sfx"),
    ("sfx_dash", "sfx"),
    ("sfx_fragmento", "sfx"),
    ("sfx_impacto", "sfx"),
    ("sfx_bonus", "sfx"),
    ("sfx_boss_ko", "sfx"),
    ("sfx_boss_colapso", "sfx"),
    ("sfx_inimigo_derrotado", "sfx"),
    ("sfx_som_vitoria", "sfx"),
    ("sfx_som_derrota", "sfx"),
]

# --- 20 HORDAS DA MARATONA MULTIVERSAL (com múltiplos inimigos variados e escalonamento) ---
HORDAS_MARATONA: list[dict] = [
    {
        "onda": 1,
        "nome": "Onda 1: Os Primeiros Infectados",
        "tipo": "infectado",
        "inimigos": [
            {"tipo": "infectado", "nome": "Infectado Alfa", "vida": 24, "vel": 0.75, "dano": 10, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "infectado", "nome": "Infectado Beta", "vida": 24, "vel": 0.75, "dano": 10, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
        ],
    },
    {
        "onda": 2,
        "nome": "Onda 2: Rastejantes e Nórdicos",
        "tipo": "guerreiro_nordico",
        "inimigos": [
            {"tipo": "infectado", "nome": "Infectado Raivoso", "vida": 26, "vel": 0.8, "dano": 10, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "infectado", "nome": "Infectado Corredor", "vida": 26, "vel": 0.8, "dano": 10, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Guerreiro", "vida": 34, "vel": 0.8, "dano": 12, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
        ],
    },
    {
        "onda": 3,
        "nome": "Onda 3: Fúria de Midgard e Pólvora",
        "tipo": "creeper",
        "inimigos": [
            {"tipo": "guerreiro_nordico", "nome": "Draugr Vanguarda", "vida": 34, "vel": 0.8, "dano": 12, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Escudeiro", "vida": 34, "vel": 0.8, "dano": 12, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "creeper", "nome": "Creeper Instável", "vida": 28, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 4,
        "nome": "Onda 4: Terror Noturno da Pizzaria",
        "tipo": "freddy_animatronico",
        "inimigos": [
            {"tipo": "creeper", "nome": "Creeper Furtivo", "vida": 30, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Acelerado", "vida": 30, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Líder", "vida": 36, "vel": 0.75, "dano": 12, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Sombra", "vida": 36, "vel": 0.75, "dano": 12, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
        ],
    },
    {
        "onda": 5,
        "nome": "Onda 5: Turbinas e Engrenagens",
        "tipo": "robo_pilhas",
        "inimigos": [
            {"tipo": "freddy_animatronico", "nome": "Freddy Vigoroso", "vida": 38, "vel": 0.75, "dano": 12, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Mecânico", "vida": 38, "vel": 0.75, "dano": 12, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 34, "vel": 1.05, "dano": 12, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Raio", "vida": 34, "vel": 1.05, "dano": 12, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
        ],
    },
    {
        "onda": 6,
        "nome": "Onda 6: Incursão Extraterrestre",
        "tipo": "soldado_thanos",
        "inimigos": [
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 35, "vel": 1.05, "dano": 12, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Supersônico", "vida": 35, "vel": 1.1, "dano": 12, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 42, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Soldado", "vida": 42, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Blindado", "vida": 38, "vel": 0.8, "dano": 12, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
        ],
    },
    {
        "onda": 7,
        "nome": "Onda 7: Sexta-Feira Dimensional",
        "tipo": "slasher_assassino",
        "inimigos": [
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 44, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Guarda", "vida": 44, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 46, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Sinistro", "vida": 46, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "creeper", "nome": "Creeper Detonador", "vida": 32, "vel": 0.9, "dano": 15, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 8,
        "nome": "Onda 8: Clube da Brutalidade",
        "tipo": "lutador_clube",
        "inimigos": [
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 48, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Caçador", "vida": 48, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 44, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Subterrâneo", "vida": 44, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Veterano", "vida": 44, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 36, "vel": 1.1, "dano": 12, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
        ],
    },
    {
        "onda": 9,
        "nome": "Onda 9: Pelotão de Brinquedo e Garras",
        "tipo": "soldado_plastico",
        "inimigos": [
            {"tipo": "soldado_plastico", "nome": "Comandante Plástico", "vida": 38, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "soldado_plastico", "nome": "Soldadinho Sargento", "vida": 38, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "soldado_plastico", "nome": "Soldadinho Atirador", "vida": 38, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 46, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Brutal", "vida": 46, "vel": 0.9, "dano": 14, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Voraz", "vida": 50, "vel": 1.1, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
        ],
    },
    {
        "onda": 10,
        "nome": "Onda 10: Caçada Jurássica Noturna",
        "tipo": "velociraptor",
        "inimigos": [
            {"tipo": "velociraptor", "nome": "Raptor Líder", "vida": 52, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Raptor Veloz", "vida": 50, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Raptor Perseguidor", "vida": 50, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "soldado_plastico", "nome": "Comandante Plástico", "vida": 40, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "soldado_plastico", "nome": "Soldadinho Guarda", "vida": 40, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 50, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Noturno", "vida": 50, "vel": 0.75, "dano": 16, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
        ],
    },
    {
        "onda": 11,
        "nome": "Onda 11: Renascimento das Pragas Dimensionais",
        "tipo": "infectado",
        "inimigos": [
            {"tipo": "infectado", "nome": "Infectado Alfa", "vida": 38, "vel": 0.85, "dano": 12, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "infectado", "nome": "Infectado Beta", "vida": 38, "vel": 0.85, "dano": 12, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "infectado", "nome": "Infectado Feroz", "vida": 38, "vel": 0.85, "dano": 12, "sprite": "assets/Personagens/Infectado - Fase 1.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Veterano", "vida": 46, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Guerreiro", "vida": 46, "vel": 0.85, "dano": 14, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "creeper", "nome": "Creeper Instável", "vida": 36, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Atômico", "vida": 36, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 12,
        "nome": "Onda 12: Velocidade Máxima e Fogo",
        "tipo": "robo_pilhas",
        "inimigos": [
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo Overclock", "vida": 42, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo Pro", "vida": 42, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Supersônico", "vida": 42, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Alfa", "vida": 52, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Caçador", "vida": 52, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Veloz", "vida": 52, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 46, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Guardião", "vida": 46, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
        ],
    },
    {
        "onda": 13,
        "nome": "Onda 13: Batalha de Resistência Cósmica",
        "tipo": "soldado_thanos",
        "inimigos": [
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 50, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Soldado", "vida": 50, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri General", "vida": 50, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 50, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Brutal", "vida": 50, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Incansável", "vida": 50, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Blindado", "vida": 48, "vel": 0.85, "dano": 15, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Berserker", "vida": 48, "vel": 0.85, "dano": 15, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
        ],
    },
    {
        "onda": 14,
        "nome": "Onda 14: Esquadrão Sombrio das Sombras",
        "tipo": "freddy_animatronico",
        "inimigos": [
            {"tipo": "freddy_animatronico", "nome": "Freddy Líder", "vida": 50, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Pesadelo", "vida": 50, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Fantasma", "vida": 50, "vel": 0.8, "dano": 15, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 54, "vel": 0.8, "dano": 18, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Perseguidor", "vida": 54, "vel": 0.8, "dano": 18, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Noturno", "vida": 54, "vel": 0.8, "dano": 18, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "creeper", "nome": "Creeper Instável", "vida": 38, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Radioativo", "vida": 38, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Supremo", "vida": 38, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 15,
        "nome": "Onda 15: O Clone de Shadow McLovin",
        "tipo": "shadow_mclovin",
        "inimigos": [
            {"tipo": "shadow_mclovin", "nome": "Shadow McLovin (Clone)", "vida": 75, "vel": 0.95, "dano": 18, "sprite": "assets/Personagens/Shadow McLovin - Fase 11.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Guarda", "vida": 54, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Veloze", "vida": 54, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 44, "vel": 1.1, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Foguete", "vida": 44, "vel": 1.1, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "soldado_plastico", "nome": "Comandante Plástico", "vida": 45, "vel": 0.9, "dano": 15, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "soldado_plastico", "nome": "Soldadinho de Elite", "vida": 45, "vel": 0.9, "dano": 15, "sprite": "assets/Personagens/Soldadinho - Fase 9.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 52, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Batedor", "vida": 52, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
        ],
    },
    {
        "onda": 16,
        "nome": "Onda 16: Caos Frenético e Velocidade",
        "tipo": "velociraptor",
        "inimigos": [
            {"tipo": "velociraptor", "nome": "Raptor Feroz", "vida": 56, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Raptor Voraz", "vida": 56, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Raptor Supremo", "vida": 56, "vel": 1.15, "dano": 18, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 45, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Choque", "vida": 45, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Pulso", "vida": 45, "vel": 1.15, "dano": 14, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 56, "vel": 0.8, "dano": 18, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Letal", "vida": 56, "vel": 0.8, "dano": 18, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "creeper", "nome": "Creeper Instável", "vida": 40, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Atômico", "vida": 40, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 17,
        "nome": "Onda 17: Colosso dos Lutadores e Titãs",
        "tipo": "lutador_clube",
        "inimigos": [
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 56, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Brutal", "vida": 56, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Vingador", "vida": 56, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Titã", "vida": 56, "vel": 0.95, "dano": 16, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Veterano", "vida": 52, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Berserker", "vida": 52, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Ancestral", "vida": 52, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 54, "vel": 0.85, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Comandante", "vida": 54, "vel": 0.85, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Atirador", "vida": 54, "vel": 0.85, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
        ],
    },
    {
        "onda": 18,
        "nome": "Onda 18: Apocalipse Sombrio e Garras",
        "tipo": "slasher_assassino",
        "inimigos": [
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 60, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Voraz", "vida": 60, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Noturno", "vida": 60, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Líder", "vida": 55, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Pesadelo", "vida": 55, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Colosso", "vida": 55, "vel": 0.85, "dano": 16, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Alfa", "vida": 58, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Feroz", "vida": 58, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Supremo", "vida": 58, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "creeper", "nome": "Creeper Instável", "vida": 42, "vel": 1.0, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
            {"tipo": "creeper", "nome": "Creeper Mega-Bomba", "vida": 42, "vel": 1.0, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
    {
        "onda": 19,
        "nome": "Onda 19: Guarda Imperial do Vazio",
        "tipo": "soldado_thanos",
        "inimigos": [
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 60, "vel": 0.9, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri General", "vida": 60, "vel": 0.9, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Defensor", "vida": 60, "vel": 0.9, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 60, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Fera", "vida": 60, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Vingador", "vida": 60, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 62, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Carniceiro", "vida": 62, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Alfa", "vida": 60, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Predador", "vida": 60, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Titã", "vida": 55, "vel": 0.9, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
            {"tipo": "guerreiro_nordico", "nome": "Draugr Berserker", "vida": 55, "vel": 0.9, "dano": 16, "sprite": "assets/Personagens/Draugr - Fase 2.png"},
        ],
    },
    {
        "onda": 20,
        "nome": "Onda 20: Confronto Supremo - Shadow McLovin e os Generais",
        "tipo": "shadow_mclovin",
        "inimigos": [
            {"tipo": "shadow_mclovin", "nome": "Shadow McLovin Supremo (Chefe)", "vida": 140, "vel": 1.05, "dano": 22, "chefe": True, "sprite": "assets/Personagens/Shadow McLovin - Fase 11.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Alfa", "vida": 60, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "velociraptor", "nome": "Velociraptor Predador", "vida": 60, "vel": 1.2, "dano": 20, "sprite": "assets/Personagens/Velociraptor - Fase 10.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri de Elite", "vida": 60, "vel": 0.9, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "soldado_thanos", "nome": "Chitauri Comandante", "vida": 60, "vel": 0.9, "dano": 18, "sprite": "assets/Personagens/Chitauri - Fase 6.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Imortal", "vida": 65, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "slasher_assassino", "nome": "Slasher Letal", "vida": 65, "vel": 0.85, "dano": 20, "sprite": "assets/Personagens/Slasher - Fase 7.png"},
            {"tipo": "lutador_clube", "nome": "Campeão Tyler", "vida": 60, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "lutador_clube", "nome": "Lutador Vingador", "vida": 60, "vel": 1.0, "dano": 18, "sprite": "assets/Personagens/Lutador - Fase 8.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Turbo", "vida": 50, "vel": 1.15, "dano": 16, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "robo_pilhas", "nome": "Badnik Choque", "vida": 50, "vel": 1.15, "dano": 16, "sprite": "assets/Personagens/Badnik - Fase 5.png"},
            {"tipo": "freddy_animatronico", "nome": "Freddy Líder", "vida": 60, "vel": 0.85, "dano": 18, "sprite": "assets/Personagens/Freddy - Fase 4.png"},
            {"tipo": "creeper", "nome": "Creeper Atômico", "vida": 45, "vel": 1.0, "dano": 20, "sprite": "assets/Personagens/Creeper - Fase 3.png"},
        ],
    },
]

# Alias para retrocompatibilidade
CAMPEOES_MARATONA = HORDAS_MARATONA

# Catálogo CCGS (/team-level + /team-combat): Eventos Dinâmicos de Arena & Anomalias por Dimensão (1 a 11)
EVENTOS_ARENA_DIMENSAO: dict[int, dict] = {
    1: {
        "nome": "CHUVA DE ESPOROS",
        "subtitulo": "Zonas Fúngicas + Suprimento do Sanctum",
        "cor": (120, 225, 90),
        "dano_zona": 18,
    },
    2: {
        "nome": "IRA DE FIMBULWINTER",
        "subtitulo": "Impactos Gélidos + Suprimento do Sanctum",
        "cor": (90, 205, 255),
        "dano_zona": 18,
    },
    3: {
        "nome": "CHUVA DE REDSTONE",
        "subtitulo": "Detonações Cúbicas + Suprimento do Sanctum",
        "cor": (255, 95, 95),
        "dano_zona": 20,
    },
    4: {
        "nome": "CURTO FAZBEAR",
        "subtitulo": "Surtos Elétricos + Suprimento do Sanctum",
        "cor": (255, 200, 55),
        "dano_zona": 18,
    },
    5: {
        "nome": "BOMBARDEIO EGGMAN",
        "subtitulo": "Mísseis Orbitais + Suprimento do Sanctum",
        "cor": (70, 185, 255),
        "dano_zona": 18,
    },
    6: {
        "nome": "ARTILHARIA CHITAURI",
        "subtitulo": "Feixes Alienígenas + Suprimento do Sanctum",
        "cor": (0, 235, 255),
        "dano_zona": 20,
    },
    7: {
        "nome": "LUA DE SANGUE",
        "subtitulo": "Fendas Sombrias + Suprimento do Sanctum",
        "cor": (255, 75, 95),
        "dano_zona": 20,
    },
    8: {
        "nome": "PROJETO MAYHEM",
        "subtitulo": "Química Instável + Suprimento do Sanctum",
        "cor": (255, 130, 195),
        "dano_zona": 20,
    },
    9: {
        "nome": "CAIXA DO ANDY",
        "subtitulo": "Chuva de Peças + Suprimento do Sanctum",
        "cor": (255, 220, 65),
        "dano_zona": 18,
    },
    10: {
        "nome": "TEMPESTADE INGEN",
        "subtitulo": "Raios de Contenção + Suprimento do Sanctum",
        "cor": (85, 240, 130),
        "dano_zona": 22,
    },
    11: {
        "nome": "COLAPSO MULTIVERSAL",
        "subtitulo": "Fendas de Hadouken + Suprimento do Sanctum",
        "cor": (210, 95, 255),
        "dano_zona": 24,
    },
}

# --- Diálogos da Cena Final (conforme README.md e roteiro acadêmico) ---
FALAS_CENA_FINAL = [
    {
        "locutor": "Narrador",
        "texto": "Com a queda de Shadow McLovin, o RG dourado do Havaí volta às mãos de Fogell e as fraturas dimensionais finalmente começam a se fechar...",
        "cor": (210, 215, 225),
        "chave_texto": "cena_final_fala_00",
    },
    {
        "locutor": "McLovin",
        "texto": "FINALMENTE! Eu sobrevivi! Meu Fake ID tá inteiro! Cadê a conveniência da BR-230?! O pessoal da UNIESP tá me esperando pra festa em Intermares!",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_01",
    },
    {
        "locutor": "Dr. Estranho",
        "texto": "O portal cósmico está estabilizado, garoto. Atravesse com seu documento e recupere sua vida normal.",
        "cor": (255, 110, 110),
        "chave_texto": "cena_final_fala_02",
    },
    {
        "locutor": "Narrador",
        "texto": "Mas ao cruzar a fenda, McLovin não surge na festa... e sim numa sala cheia de computadores.",
        "cor": (210, 215, 225),
        "chave_texto": "cena_final_fala_03",
    },
    {
        "locutor": "Gabriel",
        "texto": "CARAMBA! Olha só Danilo, João! O McLovin aguentou até o fim sem dar segmentation fault!",
        "cor": (100, 190, 255),
        "chave_texto": "cena_final_fala_04",
    },
    {
        "locutor": "Danilo",
        "texto": "60 FPS cravados em 640x360! O motor em Python + Pygame CE rodou liso as 11 dimensões!",
        "cor": (255, 160, 80),
        "chave_texto": "cena_final_fala_05",
    },
    {
        "locutor": "João",
        "texto": "Parabéns, McLovin! O Professor Ravel Vasconcelos vai ter que dar nota 10 com louvor nessa entrega de Sistemas Operacionais!",
        "cor": (120, 230, 130),
        "chave_texto": "cena_final_fala_06",
    },
    {
        "locutor": "McLovin",
        "texto": "Espera um segundo... Quem diabos são vocês três?! Cadê minha casa?! Por que eu tive que passar por tudo isso?!",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_07",
    },
    {
        "locutor": "Danilo",
        "texto": "Nós somos os criadores do seu jogo! Danilo, Gabriel e João, da Ciência da Computação da UNIESP. Você está dentro de um software!",
        "cor": (255, 160, 80),
        "chave_texto": "cena_final_fala_08",
    },
    {
        "locutor": "McLovin",
        "texto": "UM SOFTWARE?! Vocês tão me dizendo que eu atravessei 11 DIMENSÕES por causa de um trabalho de Sistemas Operacionais da UNIESP?!",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_09",
    },
    {
        "locutor": "Gabriel",
        "texto": "Pelo menos você ganhou a Lâmina do Caos, a Picareta de Diamante e até quatro mascotes de estimação! Eu queria ter esse esquadrão...",
        "cor": (100, 190, 255),
        "chave_texto": "cena_final_fala_10",
    },
    {
        "locutor": "McLovin",
        "texto": "EU QUASE FUI EXPLODIDO POR UM CREEPER E FATIADO PELO JASON! Eu só tenho 17 anos! Quer dizer... 25 anos!",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_11",
        "emocao": "panico",
    },
    {
        "locutor": "Dr. Estranho",
        "texto": "Com licença... A pizza do Sanctum tá esfriando. Vou conjurar o portal definitivo antes que dê tela azul.",
        "cor": (255, 110, 110),
        "chave_texto": "cena_final_fala_12",
    },
    {
        "locutor": "McLovin",
        "texto": "Espera aí... Antes de me mandarem de volta, me prometam uma coisa.",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_13",
    },
    {
        "locutor": "João",
        "texto": "Qualquer coisa, McLovin. Mais estamina? Mais velocidade? Mais uma ferramenta?",
        "cor": (120, 230, 130),
        "chave_texto": "cena_final_fala_14",
    },
    {
        "locutor": "McLovin",
        "texto": "Na próxima vez que me botarem num jogo... me deem uma arma de verdade.",
        "cor": (241, 196, 15),
        "chave_texto": "cena_final_fala_15",
    },
    {
        "locutor": "Gabriel",
        "texto": "Mas cara, você tinha a Teia do Homem-Aranha, a Faca do Myers, Picareta e Lâmina de Fogo! Olha que irado!",
        "cor": (100, 190, 255),
        "chave_texto": "cena_final_fala_16",
    },
    {
        "locutor": "McLovin",
        "texto": "Uma arma de fogo. Uma pistola de verdade. Qualquer coisa que atire balas de chumbo!",
        "cor": (255, 230, 90),
        "chave_texto": "cena_final_fala_17",
    },
    {
        "locutor": "Danilo",
        "texto": "Anotado no backlog da sequência! Pode pular no portal, McLovin!",
        "cor": (255, 160, 80),
        "chave_texto": "cena_final_fala_18",
    },
    {
        "locutor": "Gabriel",
        "texto": "Acho que ele não gostou muito do nosso jogo...",
        "cor": (100, 190, 255),
        "chave_texto": "cena_final_fala_19",
    },
    {
        "locutor": "Narrador",
        "texto": "O portal se fecha em definitivo. Com seu Fake ID em mãos, McLovin volta à conveniência da BR-230 rumo à festa em Intermares. Projeto UNIESP concluído com 100% de sucesso!",
        "cor": (100, 190, 255),
        "chave_texto": "cena_final_fala_20",
    },
]


def carregar_dados_fase(numero_fase: int) -> dict:
    nome_modulo = f"levels.level_{numero_fase:02d}"
    modulo = importlib.import_module(nome_modulo)
    raw = modulo.LEVEL_DATA

    # Escalonamento dinâmico para resolução lógica 640x360 (fator 2.0x preservando schema)
    dados = dict(raw)

    if "paredes" in raw:
        dados["paredes"] = [(x * 2, y * 2, w * 2, h * 2) for (x, y, w, h) in raw["paredes"]]

    if "paredes_destrutiveis" in raw:
        dados["paredes_destrutiveis"] = [
            (x * 2, y * 2, w * 2, h * 2) for (x, y, w, h) in raw["paredes_destrutiveis"]
        ]

    if "spawn_jogador" in raw:
        sx, sy = raw["spawn_jogador"]
        dados["spawn_jogador"] = (sx * 2, sy * 2)

    if "objetivo" in raw:
        obj = dict(raw["objetivo"])
        obj["x"] = obj.get("x", 0) * 2
        obj["y"] = obj.get("y", 0) * 2
        obj["largura"] = obj.get("largura", 10) * 2
        obj["altura"] = obj.get("altura", 10) * 2
        dados["objetivo"] = obj

    if "inimigos" in raw:
        inimigos_escalados = []
        for ini in raw["inimigos"]:
            ini_c = dict(ini)
            ini_c["x"] = ini.get("x", 0) * 2
            ini_c["y"] = ini.get("y", 0) * 2
            ini_c["vel"] = ini.get("vel", 0.7) * 2.0
            inimigos_escalados.append(ini_c)
        dados["inimigos"] = inimigos_escalados

    if "hordas" in raw:
        hordas_escaladas = []
        for horda in raw["hordas"]:
            horda_escalada = []
            for ini in horda:
                ini_c = dict(ini)
                ini_c["x"] = ini.get("x", 0) * 2
                ini_c["y"] = ini.get("y", 0) * 2
                ini_c["vel"] = ini.get("vel", 0.7) * 2.0
                horda_escalada.append(ini_c)
            hordas_escaladas.append(horda_escalada)
        dados["hordas"] = hordas_escaladas

    if "hazards" in raw:
        hazards_escalados = []
        for hz in raw["hazards"]:
            hz_c = dict(hz)
            hz_c["x"] = hz.get("x", 0) * 2
            hz_c["y"] = hz.get("y", 0) * 2
            hz_c["largura"] = hz.get("largura", 16) * 2
            hz_c["altura"] = hz.get("altura", 16) * 2
            hazards_escalados.append(hz_c)
        dados["hazards"] = hazards_escalados

    if "pontos_teia" in raw:
        dados["pontos_teia"] = [(tx * 2, ty * 2) for (tx, ty) in raw["pontos_teia"]]

    if "props" in raw:
        props_escalados = []
        for p in raw["props"]:
            p_c = dict(p)
            p_c["x"] = p.get("x", 0) * 2
            p_c["y"] = p.get("y", 0) * 2
            props_escalados.append(p_c)
        dados["props"] = props_escalados

    if "iluminacao" in raw:
        ilum = dict(raw["iluminacao"])
        if "raio_player" in ilum:
            ilum["raio_player"] = ilum["raio_player"] * 2
        if "luzes" in ilum:
            ilum["luzes"] = [
                {"pos": (l["pos"][0] * 2, l["pos"][1] * 2), "raio": l["raio"] * 2}
                for l in ilum["luzes"]
            ]
        dados["iluminacao"] = ilum

    return dados


class Jogo:
    def __init__(self, escala: int | None = None, pular_abertura: bool | None = None) -> None:
        pygame.init()
        pygame.display.set_caption("Fake ID")

        self.tela_cheia = True
        driver = os.environ.get("SDL_VIDEODRIVER", "")

        # Cálculo de escala proporcional adaptada à tela do usuário (Padrão Nativo Full HD 1920x1080 -> 3x)
        if escala is not None:
            self.escala = max(1, escala)
        else:
            if driver == "dummy":
                self.escala = 3
            else:
                try:
                    desk_w, desk_h = 1920, 1080
                    if sys.platform == "win32":
                        desk_w = ctypes.windll.user32.GetSystemMetrics(0)
                        desk_h = ctypes.windll.user32.GetSystemMetrics(1)
                    else:
                        desktop_sizes = pygame.display.get_desktop_sizes()
                        if desktop_sizes:
                            desk_w, desk_h = desktop_sizes[0]

                    # Prioriza Full HD nativo (1920x1080, escala 3x perfeita para 640x360)
                    if desk_w >= 1920 and desk_h >= 1080:
                        self.escala = 3
                    else:
                        # Em telas menores, calcula o maior múltiplo inteiro confortável
                        limite_w = desk_w - 40
                        limite_h = desk_h - 80
                        fator = min(limite_w // LARGURA_LOGICA, limite_h // ALTURA_LOGICA)
                        self.escala = max(1, int(fator))
                except Exception:
                    self.escala = 3

        self.largura_janela = LARGURA_LOGICA * self.escala
        self.altura_janela = ALTURA_LOGICA * self.escala

        # Configura o ícone oficial da janela e da barra de tarefas ANTES da criação do display
        try:
            _icone_app = recursos._carregar_imagem(recursos.caminho_absoluto("assets/ui/fake_id_symbol.png"), alpha=True)
            if _icone_app:
                pygame.display.set_icon(_icone_app)
        except Exception:
            pass

        if driver == "dummy":
            self.janela = pygame.display.set_mode((self.largura_janela, self.altura_janela))
        else:
            # Inicializa automaticamente em tela cheia no display real (F11 / ALT+ENTER alterna)
            try:
                self.janela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
            except pygame.error:
                self.tela_cheia = False
                self.janela = pygame.display.set_mode(
                    (self.largura_janela, self.altura_janela), pygame.RESIZABLE
                )

        self.tela_virtual = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA))
        self._buffer_janela_escalada: pygame.Surface | None = None
        self._tamanho_buffer_escalado: tuple[int, int] = (0, 0)
        self._cache_halo_portal: dict[int, pygame.Surface] = {}
        self._cache_portal_rot: dict[tuple[int, int], pygame.Surface] = {}
        self._cache_sombra_parede: dict[tuple[int, int, int], pygame.Surface] = {}
        self._surf_ao_arena: pygame.Surface | None = None
        self.relogio = pygame.time.Clock()
        self.ui = UI()
        self.audio = get_audio()
        self.efeitos = GerenciadorEfeitos()

        # Progresso persistente do jogador
        self.player = Player(80, 180)
        self.fase_atual = 1
        self.maior_fase_desbloqueada: int = 1
        self.fases_concluidas: set[int] = set()
        self.recompensa_fase_aplicada = False

        # Configurações do jogo e opções persistentes
        self.configuracoes: dict = save.carregar_configuracoes()
        self.configuracoes["tela_cheia"] = self.tela_cheia
        self.screenshake_habilitado: bool = bool(self.configuracoes.get("screenshake", True))
        self.vibracao_habilitada: bool = bool(self.configuracoes.get("vibracao", True))
        self.tema_menu: str = str(self.configuracoes.get("tema_menu", "hollow_knight"))
        self.ui.tema_menu = self.tema_menu
        self.estilo_hud: str = str(self.configuracoes.get("estilo_hud", "minimalista"))
        self.ui.estilo_hud = self.estilo_hud
        self.notificacoes_combate: str = str(self.configuracoes.get("notificacoes_combate", "cinematica"))
        self.ui.notificacoes_combate = self.notificacoes_combate
        kb_padrao = dict(getattr(save, "KEYBINDS_PADRAO", {}))
        kb_cfg = self.configuracoes.get("keybinds", {})
        self.keybinds: dict[str, str] = {**kb_padrao, **(kb_cfg if isinstance(kb_cfg, dict) else {})}
        ex_padrao = dict(getattr(save, "EXTRAS_MCLOVIN_PADRAO", {}))
        ex_cfg = self.configuracoes.get("extras_mclovin", {})
        self.extras_mclovin: dict[str, bool] = {
            k: bool(ex_cfg.get(k, v)) if isinstance(ex_cfg, dict) else bool(v)
            for k, v in ex_padrao.items()
        }
        self._teclas_proxy = _TeclasMapeadasProxy()
        self.acao_aguardando_tecla: str | None = None
        self.modal_slots_ativo: bool = False
        self.slot_selecionado: int = max(0, save.obter_slot_ativo() - 1)
        self.slots_resumo_cache: list[dict] = []
        self.modal_extras_ativo: bool = False
        self.extra_selecionado: int = 0

        # Onboarding diegético, Dojo "Boneco Havaiano", desafio_estilo e Sala Segura 5.5
        self.prompts_diegeticos_usos: dict[str, int] = {}
        self.prompt_diegetico_ativo: str = ""
        self.prompt_diegetico_timer: int = 0
        self.dojo_origem: str = ESTADO_MENU
        self.dojo_boneco_rect: pygame.Rect = pygame.Rect(420, 166, 24, 32)
        self.dojo_ultimo_hit: float = 0.0
        self.dojo_dps: float = 0.0
        self.dojo_combo: int = 0
        self.dojo_combo_timer: int = 0
        self.dojo_dano_janela: list[tuple[int, float]] = []
        self.dojo_mascote_idx: int = 0
        self.usou_dash_fase: bool = False
        self.usou_supremo_fase: bool = False
        self.max_combo_fase: int = 0
        self.desafio_estilo_cumprido: bool = False
        self.safe_room_cafes_tomados: int = 0
        self.safe_room_cafeinado: bool = False
        self.safe_room_rg_inspecionado: bool = False

        # Navegação no Menu Inicial, Seleção de Fases e Configurações
        self.dados_save: dict | None = save.carregar_progresso()
        self.tem_save: bool = self.dados_save is not None
        self.menu_opcao: int = 0
        self.fase_selecionada: int = 1
        self.config_opcao: int = 0
        if self.dados_save:
            self.fases_concluidas = set(self.dados_save.get("fases_concluidas", []))
            f_salva = int(self.dados_save.get("fase_atual", 1))
            self.maior_fase_desbloqueada = max(1, min(11, f_salva))
            if self.fases_concluidas:
                self.maior_fase_desbloqueada = max(
                    self.maior_fase_desbloqueada,
                    min(11, max(self.fases_concluidas) + 1),
                )
            self.fase_selecionada = self.maior_fase_desbloqueada
            cfg = self.dados_save.get("configuracoes", {})
            if "screenshake" in cfg:
                self.screenshake_habilitado = bool(cfg["screenshake"])
            if "vibracao" in cfg:
                self.vibracao_habilitada = bool(cfg["vibracao"])
            if "tema_menu" in cfg and cfg["tema_menu"] in ("hollow_knight", "cyber_glass"):
                self.tema_menu = str(cfg["tema_menu"])
                self.ui.tema_menu = self.tema_menu
            if "estilo_hud" in cfg and cfg["estilo_hud"] in ("minimalista", "classico"):
                self.estilo_hud = str(cfg["estilo_hud"])
                self.ui.estilo_hud = self.estilo_hud
            if "notificacoes_combate" in cfg and cfg["notificacoes_combate"] in ("cinematica", "foco_combate"):
                self.notificacoes_combate = str(cfg["notificacoes_combate"])
                self.ui.notificacoes_combate = self.notificacoes_combate

        # Suporte Plug-and-Play a Gamepad USB / Bluetooth
        self.joysticks: list[pygame.joystick.Joystick] = []
        try:
            pygame.joystick.init()
            for idx in range(pygame.joystick.get_count()):
                j = pygame.joystick.Joystick(idx)
                j.init()
                self.joysticks.append(j)
        except Exception:
            pass

        # Projéteis de inimigos, apresentação e transições
        self.projeteis_inimigos: list[ProjetilInimigo] = []
        self.card_fase: CardFase | None = None
        self.fenda: FendaDimensional = FendaDimensional()
        self.timer_fala_fase: int = 0
        self.dialogo_fase_ativo: bool = False

        # Entidades da fase
        self.level_data: dict = {}
        self.paredes: list[pygame.Rect] = []
        self.paredes_destrutiveis: list[pygame.Rect] = []
        self.pontos_teia: list[tuple[int, int]] = []
        self.inimigos: list[Enemy] = []
        self.chefe: Enemy | None = None
        self.campeao_horda: Enemy | None = None
        self.vs_splash_timer: int = 0
        self.vs_splash_duracao: int = 60
        self.vs_splash_alvo: Enemy | None = None
        self.congelar_combate_intro: int = 0
        self.confronto_codec_pendente: int | None = None
        self.timer_morte_chefe: int = 0
        self.morte_chefe_iniciada: bool = False
        self.fake_id_drop_pos: tuple[float, float] = (0.0, 0.0)
        self.fake_id_drop_y: float = 0.0
        self.fake_id_drop_vy: float = 0.0
        self.fragmento_rect: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self.fragmento_coletado = False
        self.fragmento_bloqueado: bool = False
        self.fila_spawn_inimigos: list[dict] = []
        self.total_inimigos_fase: int = 15
        self.inimigos_derrotados_fase: int = 0
        self.spawn_timer: int = 0

        # Sistema de 3 Hordas progressivas por fase
        self.horda_atual: int = 1
        self.total_hordas: int = 3
        self.hordas_fase: list[list[dict]] = []
        self.banner_horda_texto: str = ""
        self.banner_horda_subtexto: str = ""
        self.banner_horda_timer: int = 0
        self.fundo_imagem: pygame.Surface | None = None
        self.textura_obstaculo: pygame.Surface | None = None
        self.textura_destrutivel: pygame.Surface | None = None
        self.passo_timer: int = 0
        self.inimigos_pendentes_horda: list[dict] = []
        self.safe_room_opcao: int = 0
        self.safe_room_salvo: bool = False
        self.rotacao_portal: float = 0.0
        self.sprite_portal_estranho: pygame.Surface | None = None
        try:
            raw_portal = recursos._carregar_imagem("assets/efeitos/portal_dr_estranho.png", alpha=True)
            if raw_portal:
                self.sprite_portal_estranho = pygame.transform.scale(raw_portal, (36, 36))
        except Exception:
            pass

        # Props destrutíveis, partículas e snacks de cura (Padrão Hallmark)
        self.props_destrutiveis: list[props.PropDestrutivel] = []
        self.snacks_cura: list[props.SnackCura] = []
        self.particulas_props: list[props.ParticulaEstilhaco] = []
        self.filtro_crt: str = "desligado"
        self.safe_room_msg: str = ""
        self.safe_room_estranho_fala: str = ""
        self.safe_room_jukebox_idx: int = 0
        self._idx_fala_estranho: int = 0
        self._buffer_scanlines_crt: pygame.Surface | None = None
        self._cena_mundo: pygame.Surface = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA))
        self._cam_look_x: float = 0.0
        self._cam_look_y: float = 0.0
        self._alvos_aim_cache: list = []
        self.portal_entrada_timer: int = 0
        self.portal_entrada_pos: tuple[int, int] = (0, 0)
        self.vitoria_anim_timer: int = 0
        self.vitoria_anim_pendente: bool = False
        self.forcar_anim_vitoria: bool = False
        self._carimbada_snack_cooldown: int = 0
        self.micro_zoom_timer: int = 0
        self.micro_zoom_fator: float = 1.0
        self.pontos_total_campanha: int = 0
        self.gerenciador_codec: GerenciadorCodec = GerenciadorCodec(audio=self.audio)
        self.sistema_clima: SistemaClima = SistemaClima()
        self.clima_dinamico: bool = True

        # Mascotes ativos e projéteis
        self.mascotes_ativos: list[Mascote] = []
        self.projeteis_mascotes: list[ProjetilMascote] = []

        # Perigos de cenário (hazards)
        self.hazards: list[dict] = []
        self.cooldown_hazard_jogador: int = 0

        # Cena Final & Creditos
        self.indice_fala_final = 0
        self.typewriter_chars = 0
        self.cena_final_transicao_timer: int = 0
        self.creditos_pagina: int = 0
        self._creditos_dados_campanha: dict | None = None

        # Sistema de Conquistas e Códice Multiversal
        self.conquistas: GerenciadorConquistas = GerenciadorConquistas()
        if self.dados_save:
            self.conquistas.carregar_do_save(self.dados_save.get("conquistas", []))
        self.codice_aba: int = 0
        self.codice_item: int = 0
        self.codice_modo_anim: int = 0
        self.conquista_selecionada: int = 0
        self.blocos_destruidos_total: int = 0
        self.dano_sofrido_fase_atual: int = 0

        # Sistema de Speedrun e Avaliação de Ranks
        self.speedrun_ativo: bool = False
        self.tempo_fase_inicio: int = 0
        self.tempo_fase_decorrido: float = 0.0
        self.dados_rank_atual: dict | None = None
        self.historico_ranks_run: dict[int, dict] = {}
        self.telemetria_campanha: dict[str, int] = {}
        self._resetar_telemetria_campanha()

        # Configurações de Acessibilidade e Áudio Mixer
        self.config_aba: int = 0
        self.idioma: str = "pt"
        self.modo_daltonico: str = "padrao"
        self.assist_mode: str = "desligado"
        self.volume_geral: float = 0.7
        self.volume_bgm: float = 0.7
        self.volume_sfx: float = 0.7

        if self.dados_save:
            cfg = self.dados_save.get("configuracoes", {})
            self.speedrun_ativo = bool(cfg.get("speedrun", False))
            self.idioma = str(cfg.get("idioma", "pt"))
            self.modo_daltonico = str(cfg.get("daltonismo", "padrao"))
            self.assist_mode = str(cfg.get("assist", "desligado"))
            self.volume_geral = float(cfg.get("volume_geral", 0.7))
            self.volume_bgm = float(cfg.get("volume_bgm", 0.7))
            self.volume_sfx = float(cfg.get("volume_sfx", 0.7))

        idiomas.definir_idioma(self.idioma)
        self.ui.definir_modo_daltonico(self.modo_daltonico)
        self.audio.definir_volume_geral(self.volume_geral)
        self.audio.definir_volume_bgm(self.volume_bgm)
        self.audio.definir_volume_sfx(self.volume_sfx)

        # Expansões Arcade
        self.intro_quadro: int = 0
        self.hall_fase_sel: int = 1
        self.sound_test_aba: int = 0
        self.sound_test_item: int = 0
        self.sound_test_tocando: str | None = None
        self.arcade_iniciais: list[str] = ["A", "A", "A"]
        self.arcade_cursor_pos: int = 0
        self.arcade_dados_pendentes: dict | None = None
        self.pausa_opcao_selecionada: int = 0
        self.modo_maratona: bool = False
        self.onda_maratona: int = 1
        self.pontos_maratona: int = 0
        self.tempo_maratona: int = 0
        self.timer_proxima_onda: int = 0
        self.buffer_easter_egg: str = ""

        # Sistemas de Combate & Interatividade (Combo, Speedrun e Arenas)
        self.combo_atual: int = 0
        self.combo_timer: int = 0
        self.combo_max_timer: int = 150
        self.combo_rank: str = ""
        self.tempo_speedrun_frames: int = 0
        self.objetos_arena: list[dict] = []
        self.gimmicks_arena: list[Any] = []
        self.limites_arena: pygame.Rect = pygame.Rect(32, 32, 576, 296)
        self.ultimo_dt: float = 1.0 / FPS
        self.evento_arena_ativo: dict | None = None
        self.evento_arena_timer: int = 0
        self.zonas_anomalia: list[dict] = []

        # Variáveis da Intro em Vídeo e Transição Dimensional do Dr. Estranho
        self.video_intro_frame: int = 1
        self.video_intro_subframe: float = 0.0
        self.portal_transicao_fase_alvo: int = 1
        self.portal_transicao_timer: int = 0
        self.portal_transicao_rotacao: float = 0.0
        self.portal_transicao_escala: float = 0.15

        # Modo Apresentação / Banca Universitária (Protegido por atalho seguro Ctrl+Shift+P)
        self.modo_apresentacao_ativo: bool = False
        self.god_mode: bool = False
        self.audio_mutado: bool = False
        self.volume_backup: float = 0.7
        self.timer_toast_apresentacao: int = 0
        self.msg_toast_apresentacao: str = ""
        self.cor_toast_apresentacao: tuple[int, int, int] = (0, 230, 255)

        # Pacote Game Feel (Slow-Motion Finisher, Attract Mode & Combo Acadêmico)
        self.slowmo_timer: int = 0
        self.slowmo_max_timer: int = 22
        self.slowmo_texto: str = ""
        self.slowmo_cor: tuple[int, int, int] = (255, 215, 40)
        self.attract_mode_ativo: bool = False
        self.menu_idle_timer: int = 0
        self.menu_idle_limite: int = 1200  # 20 segundos a 60 FPS
        self.attract_timer: int = 0
        self.attract_max_duracao: int = 1500  # 25 segundos de demonstração
        self._attract_indice_fase: int = 0
        self._snapshot_attract: dict | None = None

        self.abertura_timer: int = 0
        self.abertura_duracao_total: int = 450
        self.abertura_etapa: int = 0
        self.abertura_concluida: bool = False

        self.rodando = True
        self.tick_contador = 0
        deve_iniciar_abertura = (driver != "dummy") if pular_abertura is None else (not bool(pular_abertura))
        if deve_iniciar_abertura:
            self.iniciar_abertura_pre_menu()
        else:
            self.estado = ESTADO_MENU
            self.audio.tocar_bgm("menu", loop=True)

    @staticmethod
    def _tecla_segura(teclas: Any, tecla: int) -> bool:
        """Lê seguramente o estado de uma tecla a partir de mapeamento, lista ou tupla."""
        try:
            return bool(teclas[tecla])
        except (KeyError, IndexError, TypeError):
            return False

    def obter_rank_combo(self, hits: int | None = None) -> str:
        """Retorna o rank estilizado de combo conforme o número de acertos consecutivos."""
        c = self.combo_atual if hits is None else hits
        if c >= 15:
            return "NOTA 10 DO RAVEL!"
        if c >= 12:
            return "McLOVIN!"
        if c >= 8:
            return "SUPERBAD!"
        if c >= 5:
            return "RADICAL!"
        if c >= 2:
            return "NICE!"
        return ""

    def _resetar_telemetria_campanha(self) -> None:
        """Reinicia os contadores AAA globais da run para exibição ao zerar a Fase 11."""
        self.telemetria_campanha = {
            "perfect_dashes": 0,
            "deflects": 0,
            "wall_splats": 0,
            "dash_strikes": 0,
            "combo_maximo": 0,
        }

    def _incrementar_combo(self) -> None:
        """Incrementa o contador de combo, atualiza o Style Rank e dispara callouts nos marcos arcade."""
        self.combo_atual += 1
        self.max_combo_fase = max(getattr(self, "max_combo_fase", 0), self.combo_atual)
        self.player.combo_atual = self.combo_atual
        self.combo_timer = self.combo_max_timer
        self.combo_rank = self.obter_rank_combo(self.combo_atual)
        self.telemetria_campanha["combo_maximo"] = max(
            self.telemetria_campanha.get("combo_maximo", 0),
            self.combo_atual,
        )

        marcos = {
            5: ("5x RADICAL!", (0, 235, 255), 8),
            10: ("10x SUPERBAD!", (255, 185, 40), 12),
            15: ("NOTA 10 DO RAVEL!", (255, 215, 0), 16),
            25: ("25x McLOVIN SUPREME!", (255, 80, 220), 20),
        }
        marco = marcos.get(self.combo_atual)
        if marco is not None:
            txt_m, cor_m, qtd_faiscas = marco
            self.audio.tocar("combo_milestone")
            if self.combo_atual == 15:
                self.audio.tocar("bonus")
            self.efeitos.criar_faíscas_impacto(
                self.player.rect.centerx,
                self.player.rect.centery,
                qtd=qtd_faiscas,
                cor_base=cor_m,
            )
            self.efeitos.adicionar_numero_dano(
                self.player.rect.centerx,
                max(24, self.player.rect.top - 12),
                0,
                cor=cor_m,
                texto=txt_m,
            )

    def iniciar_attract_mode(self) -> None:
        """Inicia o modo de demonstração automática arcade após ociosidade no menu principal."""
        fases_vitrine = [2, 4, 6, 9, 10]
        fase_escolhida = fases_vitrine[self._attract_indice_fase % len(fases_vitrine)]
        self._attract_indice_fase += 1

        # Salva snapshot do estado atual para restaurar sem efeitos colaterais ao sair
        self._snapshot_attract = {
            "fase_atual": self.fase_atual,
            "maior_fase_desbloqueada": self.maior_fase_desbloqueada,
            "fases_concluidas": set(self.fases_concluidas),
            "menu_opcao": self.menu_opcao,
            "player_itens": list(getattr(self.player, "itens", [])),
            "player_mascotes": list(getattr(self.player, "mascotes", [])),
            "player_vida": getattr(self.player, "vida", 100),
            "player_vida_max": getattr(self.player, "vida_max", 100),
            "player_ataque": getattr(self.player, "ataque", 15),
            "player_resistencia": getattr(self.player, "resistencia", 0.0),
            "player_vel": getattr(self.player, "vel", 1.5),
            "player_fragmentos": getattr(self.player, "fragmentos", 0),
        }

        self.player = Player(80, 180)
        self.player.vida = self.player.vida_max = 150
        self.player.ataque = 35
        self.player.vel = 2.1
        self.player.itens = ["Lâmina do Caos", "Teia do Homem-Aranha"]
        self.player.mascotes = ["Mascote do Freddy", "Mascote do Tails"]

        self.iniciar_fase(fase_escolhida)
        self.attract_mode_ativo = True
        self.attract_timer = 0
        self.menu_idle_timer = 0
        self.dialogo_fase_ativo = False
        self.timer_fala_fase = 0
        self.banner_horda_timer = 0
        if hasattr(self, "fenda"):
            self.fenda.concluida = True
            self.fenda.ativa = False
        if self.card_fase:
            self.card_fase.timer = 0

    def encerrar_attract_mode(self) -> None:
        """Encerra a demonstração automática e retorna imediatamente ao Menu Principal."""
        self.attract_mode_ativo = False
        self.attract_timer = 0
        self.menu_idle_timer = 0
        self.slowmo_timer = 0
        self.efeitos.resetar_hitstop()

        snap = self._snapshot_attract
        self._snapshot_attract = None
        if snap:
            self.fase_atual = snap["fase_atual"]
            self.maior_fase_desbloqueada = snap["maior_fase_desbloqueada"]
            self.fases_concluidas = set(snap["fases_concluidas"])
            self.menu_opcao = snap["menu_opcao"]
            self.player = Player(70, 110)
            self.player.itens = list(snap["player_itens"])
            self.player.mascotes = list(snap["player_mascotes"])
            self.player.vida_max = snap["player_vida_max"]
            self.player.vida = snap["player_vida"]
            self.player.ataque = snap["player_ataque"]
            self.player.resistencia = snap["player_resistencia"]
            self.player.vel = snap["player_vel"]
            self.player.fragmentos = snap["player_fragmentos"]
            self.sincronizar_mascotes()

        self.atualizar_status_save()
        self.fundo_imagem = None
        self.estado = ESTADO_MENU
        self.audio.tocar_bgm("menu", loop=True)

    def _obter_input_ia_attract_mode(self) -> tuple[float, float, bool, bool]:
        """Calcula movimentação, esquiva e ataques autônomos do McLovin durante o Attract Mode."""
        px, py = float(self.player.rect.centerx), float(self.player.rect.centery)

        # 1. Prioridade: rebater ou esquivar de projéteis inimigos muito próximos
        for proj in self.projeteis_inimigos:
            if proj.ativo and not getattr(proj, "refletido", False):
                dp = math.hypot(proj.x - px, proj.y - py)
                if dp < 44.0:
                    dx_p = (proj.x - px) / max(1.0, dp)
                    dy_p = (proj.y - py) / max(1.0, dp)
                    return (dx_p, dy_p, True, dp < 24.0)

        # 2. Persegue e combate o inimigo ativo mais próximo na arena
        vivos = [i for i in self.inimigos if i.ativo and not getattr(i, "dissipado", False)]
        if not vivos:
            ang = self.tick_contador * 0.05
            return (math.cos(ang) * 0.6, math.sin(ang) * 0.6, False, False)

        alvo = min(vivos, key=lambda i: math.hypot(i.rect.centerx - px, i.rect.centery - py))
        vx = float(alvo.rect.centerx - px)
        vy = float(alvo.rect.centery - py)
        dist = math.hypot(vx, vy)
        if dist < 1.0:
            return (1.0, 0.0, True, False)

        nx = vx / dist
        ny = vy / dist
        # Oscilação lateral suave para contornar obstáculos e dar dinamismo à luta
        osc = math.sin(self.tick_contador * 0.09) * 0.35
        dx = max(-1.0, min(1.0, nx - ny * osc))
        dy = max(-1.0, min(1.0, ny + nx * osc))

        atacar = dist <= 40.0 or (self.tick_contador % 28 == 0 and dist <= 65.0)
        usar_dash = (38.0 < dist < 96.0) and (self.player.dash_cooldown == 0) and (self.tick_contador % 50 == 0)
        if dist <= 26.0:
            # Mantém o olhar na direção do inimigo para acertar os golpes do combo
            dx = nx * 0.35
            dy = ny * 0.35

        return (dx, dy, atacar, usar_dash)

    def _notificar_apresentacao(self, msg: str, cor: tuple[int, int, int] = (0, 230, 255)) -> None:
        """Exibe um toast temporário na tela informando o estado da apresentação."""
        self.msg_toast_apresentacao = msg
        self.cor_toast_apresentacao = cor
        self.timer_toast_apresentacao = 180

    def iniciar_abertura_pre_menu(self) -> None:
        """Inicia a sequência de abertura cinematográfica/arcade antes do Menu Principal."""
        self.abertura_timer = 0
        self.abertura_etapa = 0
        self.abertura_concluida = False
        self.menu_idle_timer = 0
        self.estado = ESTADO_ABERTURA
        self.audio.tocar_bgm("menu", loop=True)
        self.audio.tocar("fenda")

    def avancar_abertura_pre_menu(self) -> None:
        """Avança para a próxima etapa da abertura pré-menu ou conclui para o Menu Principal."""
        if self.abertura_etapa < 2:
            self.abertura_etapa += 1
            self.abertura_timer = self.abertura_etapa * 150
            som = "combo_milestone" if self.abertura_etapa == 2 else "fenda"
            self.audio.tocar(som)
        else:
            self.encerrar_abertura_pre_menu()

    def encerrar_abertura_pre_menu(self) -> None:
        """Encerra a abertura pré-menu e entra no Menu Principal com a trilha ativa."""
        if self.estado == ESTADO_MENU and self.abertura_concluida:
            return
        self.abertura_concluida = True
        self.menu_idle_timer = 0
        self.estado = ESTADO_MENU
        self.audio.tocar("menu_selecionar")
        self.audio.tocar_bgm("menu", loop=True)

    def iniciar_video_intro(self) -> None:
        """Inicia o Prólogo de 4 Atos começando pelo vídeo do Ato 1 com áudio e legenda."""
        self.intro_quadro = 0
        self.video_intro_frame = 1
        self.video_intro_subframe = 0.0
        self.audio.tocar_arquivo_som("assets/sounds/intro_ato_1.ogg")
        self.estado = ESTADO_INTRO

    def iniciar_transicao_portal(self, proxima_fase: int) -> None:
        """Inicia animação do Portal do Dr. Estranho rodopiando entre as fases."""
        self.portal_transicao_fase_alvo = proxima_fase
        self.portal_transicao_timer = 110  # ~1.8 segundos a 60 FPS
        self.portal_transicao_rotacao = 0.0
        self.portal_transicao_escala = 0.15
        if hasattr(self, "fenda"):
            self.fenda.concluida = True
            self.fenda.ativa = False
        if hasattr(self, "efeitos") and hasattr(self.efeitos, "transicao"):
            self.efeitos.transicao.ativa = False
        self.audio.tocar("fenda")
        self.estado = ESTADO_TRANSICAO_PORTAL

    def atualizar_status_save(self, *, sincronizar_slot: bool = False) -> None:
        """Atualiza informações do save ao retornar ao menu principal ou trocar/apagar slot."""
        self.dados_save = save.carregar_progresso()
        self.tem_save = self.dados_save is not None
        em_menu = (getattr(self, "estado", None) == ESTADO_MENU)
        if self.dados_save:
            f_salva = int(self.dados_save.get("fase_atual", 1))
            cfg_s = self.dados_save.get("configuracoes", {})
            if "crt" in cfg_s:
                self.filtro_crt = str(cfg_s["crt"])
            if "clima_dinamico" in cfg_s:
                self.clima_dinamico = bool(cfg_s["clima_dinamico"])
                if hasattr(self, "sistema_clima"):
                    self.sistema_clima.habilitado = self.clima_dinamico
            fc = self.dados_save.get("fases_concluidas", [])
            if sincronizar_slot or em_menu:
                self.fases_concluidas = {int(f) for f in fc if str(f).isdigit()}
                self.maior_fase_desbloqueada = max(1, min(11, f_salva))
                if self.fases_concluidas:
                    self.maior_fase_desbloqueada = max(
                        self.maior_fase_desbloqueada,
                        min(11, max(self.fases_concluidas) + 1),
                    )
                self.conquistas.carregar_do_save(self.dados_save.get("conquistas", []))
            else:
                self.maior_fase_desbloqueada = max(self.maior_fase_desbloqueada, max(1, min(11, f_salva)))
                if fc:
                    self.maior_fase_desbloqueada = max(self.maior_fase_desbloqueada, min(11, max(fc) + 1))
                conq_merged = set(self.dados_save.get("conquistas", [])) | set(self.conquistas.obter_desbloqueadas())
                self.conquistas.carregar_do_save(sorted(conq_merged))
        elif sincronizar_slot or em_menu:
            self.fases_concluidas = set()
            self.maior_fase_desbloqueada = 1
            self.conquistas.carregar_do_save([])

    def _obter_ranks_para_salvar(self) -> dict[str, dict]:
        """Mescla os ranks já salvos no disco com os da run atual sem perder sessões anteriores."""
        merged: dict[str, dict] = {}
        fontes = []
        if isinstance(getattr(self, "dados_save", None), dict):
            fontes.append(self.dados_save.get("ranks", {}))
        dados_disco = save.carregar_progresso()
        if isinstance(dados_disco, dict):
            fontes.append(dados_disco.get("ranks", {}))
        for src in fontes:
            if isinstance(src, dict):
                for k, v in src.items():
                    if str(k).isdigit() and isinstance(v, dict):
                        chave = str(int(k))
                        merged[chave] = dict(v)
        run_ranks = getattr(self, "historico_ranks_run", None)
        if isinstance(run_ranks, dict):
            for k, v in run_ranks.items():
                if str(k).isdigit() and isinstance(v, dict):
                    chave = str(int(k))
                    atual = merged.get(chave)
                    if not isinstance(atual, dict) or int(v.get("pontos", 0)) >= int(atual.get("pontos", 0)):
                        merged[chave] = dict(v)
        return merged

    def iniciar_nova_campanha(self) -> None:
        """Reinicia a campanha pelo Prólogo/Tutorial (Fase 0) seguido dos 4 Atos em vídeo."""
        self.player = Player(70, 110)
        self.fase_atual = 0
        self.maior_fase_desbloqueada = 1
        self.fases_concluidas.clear()
        self.mascotes_ativos.clear()
        self.historico_ranks_run.clear()
        self._resetar_telemetria_campanha()
        self.iniciar_fase(0)

    def iniciar_fase(self, numero_fase: int) -> None:
        """Carrega e inicia a fase informada (1 a 11)."""
        self.efeitos.resetar_hitstop()
        self.slowmo_timer = 0
        self.slowmo_texto = ""
        self.vitoria_anim_timer = 0
        self.vitoria_anim_pendente = False
        self._carimbada_snack_cooldown = 0
        self.micro_zoom_timer = 0
        self.micro_zoom_fator = 1.0
        self.attract_mode_ativo = False
        self.modo_maratona = False
        self.fase_atual = numero_fase
        self.inimigos_pendentes_horda.clear()
        self.rotacao_portal = 0.0
        self.player.fase_atual = numero_fase
        self.level_data = carregar_dados_fase(numero_fase)
        self.recompensa_fase_aplicada = False
        self.card_fase = CardFase(numero_fase, self.level_data.get("nome", ""))
        self.fenda.iniciar()
        self.props_destrutiveis.clear()
        for p_d in self.level_data.get("props", []):
            self.props_destrutiveis.append(
                props.PropDestrutivel(
                    x=p_d.get("x", 100),
                    y=p_d.get("y", 100),
                    fase=numero_fase,
                    drop_garantido=p_d.get("drop_garantido", False),
                )
            )
        self.snacks_cura.clear()
        self.particulas_props.clear()
        self.dialogo_fase_ativo = False
        self.timer_fala_fase = 0
        if hasattr(self, "sistema_clima"):
            self.sistema_clima.iniciar_dimensao(numero_fase)
        if hasattr(self, "gerenciador_codec"):
            self.gerenciador_codec.iniciar_conversa_dupla(numero_fase)
        self.projeteis_inimigos.clear()
        self.hazards = self.level_data.get("hazards", [])
        self.cooldown_hazard_jogador = 0
        self.dano_sofrido_fase_atual = 0
        self.tempo_fase_inicio = pygame.time.get_ticks()
        self.tempo_fase_decorrido = 0.0
        self.dados_rank_atual = None
        self.usou_dash_fase = False
        self.usou_supremo_fase = False
        self.max_combo_fase = 0
        self.desafio_estilo_cumprido = False
        self.prompt_diegetico_ativo = ""
        self.prompt_diegetico_timer = 0
        if numero_fase == 2 and "Lâmina do Caos" in self.player.itens:
            self._disparar_prompt_diegetico("arma", "[TAB] Trocar Arma")
        elif numero_fase == 6 and "Teia do Homem-Aranha" in self.player.itens:
            self._disparar_prompt_diegetico("teia", "[E] Teia do Aranha")
        elif numero_fase >= 1:
            self._disparar_prompt_diegetico("fake_id", "[F] Fake ID")
        if numero_fase == 0:
            self.audio.tocar_bgm("menu", loop=True)
            self.audio.parar_ambience()
        else:
            self.audio.tocar_bgm(f"fase_{numero_fase:02d}", loop=True)
            self.audio.tocar_ambience(numero_fase)
        self.iluminacao_data = self.level_data.get("iluminacao")
        self.efeitos.afterimages.limpar()
        self.efeitos.clima.configurar_para_fase(numero_fase)
        self.efeitos.limpar_drops()
        self.efeitos.limpar_pegadas()

        # Configura paredes
        self.paredes = [pygame.Rect(*p) for p in self.level_data.get("paredes", [])]
        self.paredes_destrutiveis = [
            pygame.Rect(*p) for p in self.level_data.get("paredes_destrutiveis", [])
        ]
        self.paredes.extend(self.paredes_destrutiveis)

        self.pontos_teia = [tuple(pt) for pt in self.level_data.get("pontos_teia", [])]

        # Configura objetivo / fragmento
        obj = self.level_data.get("objetivo", {})
        if obj and obj.get("tipo") == "coletar_fragmento":
            self.fragmento_rect = pygame.Rect(obj["x"], obj["y"], obj.get("largura", 10), obj.get("altura", 10))
            self.fragmento_coletado = False
        else:
            self.fragmento_rect = pygame.Rect(-100, -100, 0, 0)
            self.fragmento_coletado = True  # Em fases de boss puro (F11)

        # Configura inimigos e sistema de spawn progressivo com fendas dimensionais
        self.inimigos = []
        self.chefe = None
        self.timer_morte_chefe = 0
        self.morte_chefe_iniciada = False
        self.fake_id_drop_pos = (0.0, 0.0)
        self.fake_id_drop_y = 0.0
        self.fake_id_drop_vy = 0.0
        self.efeitos.limpar_boss_efeitos()
        self.fila_spawn_inimigos.clear()

        # Configura inimigos e sistema de 3 Hordas progressivas
        self.inimigos = []
        self.chefe = None
        self.campeao_horda = None
        self.vs_splash_timer = 0
        self.vs_splash_alvo = None
        self.congelar_combate_intro = 0
        self.confronto_codec_pendente = None
        self.timer_morte_chefe = 0
        self.morte_chefe_iniciada = False
        self.fake_id_drop_pos = (0.0, 0.0)
        self.fake_id_drop_y = 0.0
        self.fake_id_drop_vy = 0.0
        self.efeitos.limpar_boss_efeitos()
        self.fila_spawn_inimigos.clear()

        # Configura as 3 hordas declarativas da fase
        raw_hordas = self.level_data.get("hordas")
        if raw_hordas and len(raw_hordas) > 0:
            self.hordas_fase = [list(h) for h in raw_hordas]
        else:
            # Fallback seguro dividindo a lista de inimigos em 3 hordas crescentes (3, 5, 7)
            modelos = self.level_data.get("inimigos", [])
            h1 = modelos[:3] if len(modelos) >= 3 else modelos
            h2 = modelos[3:8] if len(modelos) >= 8 else modelos
            h3 = modelos[8:15] if len(modelos) >= 15 else modelos
            self.hordas_fase = [h1, h2, h3]

        self.total_hordas = len(self.hordas_fase)
        self.horda_atual = 1
        self.total_inimigos_fase = sum(len(h) for h in self.hordas_fase)
        self.inimigos_derrotados_fase = 0

        if numero_fase == 11:
            self.fragmento_bloqueado = False
            modelo_chefe = next(
                (e for e in self.level_data.get("inimigos", []) if e.get("tipo") == "shadow_mclovin" or e.get("chefe")),
                None
            )
            if modelo_chefe:
                self.chefe = Enemy(
                    float(modelo_chefe["x"]),
                    float(modelo_chefe["y"]),
                    vida=modelo_chefe.get("vida", 550),
                    vel=modelo_chefe.get("vel", 1.25),
                    dano=modelo_chefe.get("dano", 34),
                    tipo="shadow_mclovin",
                    sprite_path=modelo_chefe.get("sprite"),
                )
                self._ajustar_posicao_fora_de_paredes(self.chefe)
                self.chefe.escudo_boss_ativo = True
                self.chefe.nome_campeao = "SHADOW McLOVIN"
                self.chefe.subtitulo_campeao = "O Falsificador Supremo"
                self.vs_splash_alvo = self.chefe
                self.vs_splash_duracao = 120
                self.vs_splash_timer = 120
                self.inimigos.append(self.chefe)
        else:
            self.fragmento_bloqueado = True

        # Spawna a Horda 1 com portais dimensionais
        self._spawna_horda(1)
        if numero_fase == 0:
            self.banner_horda_texto = "PRÓLOGO: QUARTO DE FOGELL"
            self.banner_horda_subtexto = "COLETE O FAKE ID E TREINE O SOCO!"
            self.banner_horda_timer = 120
        else:
            self.banner_horda_texto = f"HORDA 1 / {self.total_hordas}"
            self.banner_horda_subtexto = "PREPARE-SE PARA O COMBATE!"
            self.banner_horda_timer = 90

        # Fundo temático
        caminho_bg = self.level_data.get("background_image")
        self.fundo_imagem = carregar_fundo(caminho_bg) if caminho_bg else None
        if numero_fase == 0 and self.fundo_imagem is None:
            self.fundo_imagem = recursos.gerar_fundo_quarto_fogell()

        # Texturas temáticas de obstáculos e blocos quebráveis
        caminho_obs = self.level_data.get("textura_obstaculo")
        self.textura_obstaculo = carregar_textura_obstaculo(caminho_obs) if caminho_obs else None
        self.textura_destrutivel = carregar_textura_obstaculo("assets/obstaculos/bloco_destrutivel.png")
        self.efeitos.limpar_pegadas()

        # Atualiza / sincroniza lista de mascotes ativos a partir do inventário do jogador (máximo 4)
        self.sincronizar_mascotes()
        self.projeteis_mascotes.clear()

        # Reseta o sistema de Combo
        self.combo_atual = 0
        self.combo_timer = 0
        self.combo_rank = ""
        self.player.combo_atual = 0
        self.player.febre_havaiana_ativa = False

        # Inicializa objetos interativos da arena para TODAS as 11 dimensões (CCGS /team-level + /team-combat)
        self.objetos_arena = []
        arena_bounds = getattr(self, "limites_arena", pygame.Rect(32, 32, 576, 296))
        self.gimmicks_arena = props.criar_gimmicks_fase(numero_fase, arena_bounds)
        self.evento_arena_ativo = None
        self.evento_arena_timer = 0
        self.zonas_anomalia = []
        if numero_fase == 1:
            # Fase 1 (TLOU): Tijolos arremessáveis/chutáveis
            self.objetos_arena = [
                {"tipo": "tijolo", "x": 220.0, "y": 140.0, "vx": 0.0, "vy": 0.0, "voando": False, "ativo": True},
                {"tipo": "tijolo", "x": 420.0, "y": 230.0, "vx": 0.0, "vy": 0.0, "voando": False, "ativo": True},
                {"tipo": "tijolo", "x": 300.0, "y": 270.0, "vx": 0.0, "vy": 0.0, "voando": False, "ativo": True},
            ]

        # Reseta o jogador para o spawn da fase, restaurando vida = vida_max (com bônus acumulados)
        spawn = self.level_data.get("spawn_jogador", (40, 90))
        self.player.reset_fase(spawn)
        if self.level_data.get("portal_entrada"):
            self.portal_entrada_timer = 36
            self.portal_entrada_pos = (int(spawn[0]), int(spawn[1]))
        else:
            self.portal_entrada_timer = 0
        self._cam_look_x = 0.0
        self._cam_look_y = 0.0
        self.efeitos.iniciar_transicao(direcao="abrir", modo="iris", centro=self.player.rect.center)
        self.estado = ESTADO_FASE

    def disparar_rumble(self, fraca: float = 0.5, forte: float = 0.5, duracao_ms: int = 150) -> None:
        """Dispara vibração hática nos gamepads conectados com fallback gracioso."""
        if not getattr(self, "vibracao_habilitada", True):
            return
        for joy in self.joysticks:
            try:
                if hasattr(joy, "rumble"):
                    joy.rumble(fraca, forte, duracao_ms)
            except Exception:
                pass

    def sincronizar_mascotes(self) -> None:
        """Garante que instâncias dos mascotes no inventário do jogador estejam ativas (máx 4)."""
        nomes_mascotes = self.player.mascotes[:4]
        atuais = {m.nome: m for m in self.mascotes_ativos}
        novos: list[Mascote] = []
        for nome in nomes_mascotes:
            if nome in atuais:
                novos.append(atuais[nome])
            else:
                novos.append(Mascote(nome, self.player.x, self.player.y))
        self.mascotes_ativos = novos

    def reiniciar_fase_apos_morte(self) -> None:
        """Reinicia a fase atual mantendo atributos/itens/mascotes de fases concluídas."""
        if self.modo_maratona:
            self.iniciar_maratona()
        else:
            self.iniciar_fase(self.fase_atual)

    def reiniciar_fase_rapido(self, pular_codec: bool = True) -> None:
        """Reinício instantâneo (<0.25s) da fase atual, opcionalmente pulando CardFase e Codec inicial."""
        if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
            self.audio.parar_dublagem()
        self.reiniciar_fase_apos_morte()
        if pular_codec:
            if getattr(self, "card_fase", None) is not None:
                self.card_fase.timer = 0
            if hasattr(self, "gerenciador_codec") and self.gerenciador_codec is not None:
                self.gerenciador_codec.ativo = False
                if hasattr(self.gerenciador_codec, "fila_mensagens"):
                    self.gerenciador_codec.fila_mensagens.clear()
                if hasattr(self.gerenciador_codec, "mensagem_atual"):
                    self.gerenciador_codec.mensagem_atual = None
            self.dialogo_fase_ativo = False
            self.timer_fala_fase = 0

    def _obter_alvos_aim_vivos(self) -> list:
        """Retorna lista reutilizável (zero-alloc) com inimigos e chefes vivos para aim-assist."""
        cache = getattr(self, "_alvos_aim_cache", None)
        if cache is None:
            cache = []
            self._alvos_aim_cache = cache
        cache.clear()
        for ini in getattr(self, "inimigos", ()):
            if getattr(ini, "ativo", False) and getattr(ini, "vida", 0) > 0:
                cache.append(ini)
        chefe = getattr(self, "chefe", None)
        if chefe is not None and getattr(chefe, "ativo", False) and getattr(chefe, "vida", 0) > 0:
            cache.append(chefe)
        campeao = getattr(self, "campeao_horda", None)
        if campeao is not None and getattr(campeao, "ativo", False) and getattr(campeao, "vida", 0) > 0:
            cache.append(campeao)
        return cache

    @staticmethod
    def _detectar_dispositivo_joystick(nome_joy: str) -> str:
        """Classifica nome do joystick em 'ps' (PlayStation) ou 'xbox'."""
        nome_l = str(nome_joy or "").lower()
        if any(tok in nome_l for tok in ("ps4", "ps5", "dualsense", "dualshock", "playstation", "sony", "wireless controller")):
            return "ps"
        return "xbox"

    def _atualizar_dispositivo_por_evento_joy(self, evento: pygame.event.Event) -> None:
        """Atualiza self.ui.dispositivo_input ('xbox' ou 'ps') com base no joystick do evento."""
        if not hasattr(self, "ui"):
            return
        inst_id = getattr(evento, "instance_id", None)
        nome_joy = ""
        for joy in getattr(self, "joysticks", ()):
            try:
                if inst_id is None or joy.get_instance_id() == inst_id:
                    nome_joy = joy.get_name()
                    break
            except Exception:
                continue
        if not nome_joy and getattr(self, "joysticks", None):
            try:
                nome_joy = self.joysticks[0].get_name()
            except Exception:
                nome_joy = ""
        self.ui.dispositivo_input = self._detectar_dispositivo_joystick(nome_joy)

    def calcular_offset_camera(self) -> tuple[int, int]:
        """Calcula o offset de câmera no mundo (look-ahead <= 3px + screenshake) sem afetar o HUD."""
        if self.estado != ESTADO_FASE:
            return (0, 0)
        lx = max(-3, min(3, round(getattr(self, "_cam_look_x", 0.0))))
        ly = max(-3, min(3, round(getattr(self, "_cam_look_y", 0.0))))
        usar_shake = getattr(self, "screenshake_habilitado", True)
        sh_x = int(self.efeitos.screenshake.offset_x) if usar_shake else 0
        sh_y = int(self.efeitos.screenshake.offset_y) if usar_shake else 0
        return (lx + sh_x, ly + sh_y)

    def _dispensar_dialogo_fase(self) -> None:
        """Dispensa o diálogo inicial da dimensão e inicia o combate contra as criaturas."""
        if getattr(self, "gerenciador_codec", None) and self.gerenciador_codec.ativo:
            self.gerenciador_codec.avancar_ou_fechar()
        if not getattr(self, "dialogo_fase_ativo", False):
            return
        self.dialogo_fase_ativo = False
        self.timer_fala_fase = 0
        self.audio.tocar("fenda")
        self.efeitos.criar_faíscas_impacto(
            self.player.rect.centerx,
            self.player.rect.centery,
            qtd=8,
            cor_base=(0, 240, 255),
        )

    def pular_intro_campeao(self) -> None:
        """Pula instantaneamente a vinheta/freeze-frame de introdução do Campeão Alfa ou Chefe Final."""
        self.congelar_combate_intro = 0
        self.vs_splash_timer = 0
        self.banner_horda_timer = 0
        if getattr(self, "confronto_codec_pendente", None) is not None:
            if hasattr(self, "gerenciador_codec"):
                self.gerenciador_codec.iniciar_confronto_campeao(self.confronto_codec_pendente)
            self.confronto_codec_pendente = None

    def iniciar_maratona(self) -> None:
        """Inicia o modo arcade Maratona Multiversal (20 ondas contínuas de hordas variadas)."""
        self.modo_maratona = True
        self.onda_maratona = 1
        self.pontos_maratona = 0
        self.tempo_maratona = 0
        self.timer_proxima_onda = 0

        # Carrega a arena definitiva do Torneio (Fase 11)
        self.iniciar_fase(11)
        self.modo_maratona = True
        self.dialogo_fase_ativo = False
        self.timer_fala_fase = 0
        self.inimigos.clear()
        self.chefe = None
        self.fila_spawn_inimigos.clear()
        self.fragmento_rect = pygame.Rect(-100, -100, 0, 0)
        self.fragmento_coletado = True

        # Spawna a primeira horda dimensional da maratona
        self._spawna_horda_maratona(1)
        self.card_fase = None
        self.banner_horda_texto = "MARATONA ARCADE - ONDA 1 / 20"
        self.banner_horda_subtexto = "SOBREVIVA ÀS ONDAS MULTIVERSAIS!"
        self.banner_horda_timer = 120
        if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
            self.audio.parar_dublagem()
        self.audio.tocar_bgm("fase_11", loop=True)
        self.estado = ESTADO_FASE

    def _instanciar_inimigo(self, e: dict, materializar: bool = False) -> Enemy | None:
        """Instancia um inimigo no campo com fenda dimensional e verifica status de chefe."""
        if (e.get("tipo") == "shadow_mclovin" or e.get("chefe", False)) and self.chefe in self.inimigos:
            return None
        ex = float(e.get("x", 320))
        ey = float(e.get("y", 180))
        ex, ey = self._encontrar_posicao_livre(ex, ey)
        inimigo = Enemy(
            ex,
            ey,
            vida=e.get("vida", 20),
            vel=e.get("vel", 0.7),
            dano=e.get("dano", 10),
            tipo=e.get("tipo", "infectado"),
            sprite_path=e.get("sprite"),
        )
        self._ajustar_posicao_fora_de_paredes(inimigo)
        eh_chefe = (e.get("tipo") == "shadow_mclovin" or e.get("chefe", False))
        if eh_chefe:
            self.chefe = inimigo
        elif materializar and self.fase_atual > 0:
            inimigo.timer_materializando = 22
        self.inimigos.append(inimigo)
        self.efeitos.criar_portal_spawn(inimigo.rect.centerx, inimigo.rect.centery)
        self.audio.tocar("fenda")
        if self.chefe and sum(1 for ini in self.inimigos if ini != self.chefe and ini.ativo) > 0:
            self.chefe.escudo_boss_ativo = True
        return inimigo

    def _obter_sprite_portal_estranho(self) -> pygame.Surface | None:
        """Carrega e mantém em cache o sprite do Portal do Doutor Estranho (56x56 px com transparência)."""
        if getattr(self, "sprite_portal_estranho", None) is None:
            try:
                raw_portal = recursos._carregar_imagem("assets/efeitos/portal_dr_estranho.png", alpha=True)
                if raw_portal:
                    self.sprite_portal_estranho = pygame.transform.smoothscale(raw_portal, (56, 56))
            except Exception as erro:
                print(f"[portal_dr_estranho] Erro ao carregar sprite: {erro}")
        return self.sprite_portal_estranho

    def _spawna_horda(self, numero_horda: int) -> None:
        """Invoca a horda mantendo 3 a 4 inimigos no campo e enfileirando os pendentes."""
        if not hasattr(self, "hordas_fase") or not self.hordas_fase:
            return
        if not (1 <= numero_horda <= len(self.hordas_fase)):
            return

        dados_horda = self.hordas_fase[numero_horda - 1]
        self.inimigos_pendentes_horda.clear()
        criados_horda: list[Enemy] = []
        for e in dados_horda:
            ini_criado = self._instanciar_inimigo(e, materializar=(numero_horda >= 2))
            if ini_criado is not None:
                criados_horda.append(ini_criado)

        # Nas Hordas 2 e 3 (Fases 1 a 11), ativa Evento Dinâmico de Arena + Cápsula do Sanctum (CCGS /team-level)
        if numero_horda in (2, 3) and 1 <= self.fase_atual <= 11:
            ev_fallback = EVENTOS_ARENA_DIMENSAO.get(self.fase_atual, EVENTOS_ARENA_DIMENSAO[1])
            ev_climax = self.level_data.get("evento_climax") if isinstance(getattr(self, "level_data", None), dict) else None
            if isinstance(ev_climax, dict) and ev_climax:
                ev_cfg = dict(ev_fallback)
                ev_cfg.update(ev_climax)
            else:
                ev_cfg = dict(ev_fallback)
            self.evento_arena_ativo = ev_cfg
            self.evento_arena_timer = max(480, int(ev_cfg.get("duracao", 480)))
            cx_cap, cy_cap = self._encontrar_posicao_livre(320.0, 185.0, 20, 20)
            # Remove cápsulas antigas inativas e adiciona uma nova Cápsula Mística do Sanctum
            self.objetos_arena = [o for o in self.objetos_arena if o.get("tipo") != "capsula_sanctum" or o.get("ativo")]
            if not any(o.get("tipo") == "capsula_sanctum" and o.get("ativo") for o in self.objetos_arena):
                self.objetos_arena.append(
                    {
                        "tipo": "capsula_sanctum",
                        "rect": pygame.Rect(round(cx_cap - 10), round(cy_cap - 10), 20, 20),
                        "ativo": True,
                    }
                )
            # Gera 2 zonas de anomalia tática iniciais na arena
            cor_z = ev_cfg.get("cor", (0, 235, 255))
            dano_z = int(ev_cfg.get("dano_zona", 18))
            self.zonas_anomalia = [
                {
                    "x": 250.0,
                    "y": 195.0,
                    "raio": 32.0,
                    "timer": 45,
                    "timer_max": 45,
                    "cor": cor_z,
                    "dano": dano_z,
                },
                {
                    "x": 395.0,
                    "y": 215.0,
                    "raio": 32.0,
                    "timer": 60,
                    "timer_max": 60,
                    "cor": cor_z,
                    "dano": dano_z,
                },
            ]

        # Na Horda 3 (Final) das fases 1 a 10, promove o líder a Campeão Alfa com VS Splash e Banter no Codec!
        if numero_horda == 3 and 1 <= self.fase_atual <= 10 and criados_horda:
            import codec
            campeao = max(criados_horda, key=lambda i: i.vida_max)
            dados_c = codec.CONFRONTOS_CAMPEOES.get(self.fase_atual, {})
            campeao.eh_campeao_alfa = True
            campeao.nome_campeao = dados_c.get("nome_campeao", "CAMPEÃO ALFA")
            campeao.subtitulo_campeao = dados_c.get("subtitulo", "Líder da Horda 3")
            campeao.vida_max = max(campeao.vida_max + 20, round(campeao.vida_max * 1.35))
            campeao.vida = campeao.vida_max
            campeao.vida_ghost = float(campeao.vida_max)
            dur_intro = 30 if getattr(self, "notificacoes_combate", "cinematica") == "foco_combate" else 60
            cong_intro = 0 if getattr(self, "notificacoes_combate", "cinematica") == "foco_combate" else 60
            self.campeao_horda = campeao
            self.vs_splash_alvo = campeao
            self.vs_splash_duracao = dur_intro
            self.vs_splash_timer = dur_intro
            self.congelar_combate_intro = cong_intro
            self.banner_horda_timer = 0
            self.confronto_codec_pendente = self.fase_atual
        elif numero_horda == 3 and self.fase_atual == 11 and self.chefe is not None:
            dur_intro = 30 if getattr(self, "notificacoes_combate", "cinematica") == "foco_combate" else 60
            cong_intro = 0 if getattr(self, "notificacoes_combate", "cinematica") == "foco_combate" else 60
            self.vs_splash_alvo = self.chefe
            self.vs_splash_duracao = dur_intro
            self.vs_splash_timer = dur_intro
            self.congelar_combate_intro = cong_intro
            self.banner_horda_timer = 0
            self.confronto_codec_pendente = 11

    def _spawna_horda_maratona(self, onda: int) -> None:
        """Spawna a horda com múltiplos inimigos variados correspondente à onda informada (1 a 20)."""
        if not (1 <= onda <= len(HORDAS_MARATONA)):
            return
        dados_horda = HORDAS_MARATONA[onda - 1]
        modelos = dados_horda.get("inimigos", [])

        # Distribuição de pontos de spawn pela arena do Torneio (escalado para 640x360)
        posicoes_spawn = [
            (480, 190), (440, 120), (440, 260), (360, 100), (360, 240),
            (280, 120), (280, 250), (200, 110), (200, 270), (530, 130),
            (530, 250), (400, 190), (260, 190), (170, 190), (320, 140)
        ]

        # Se o jogador estiver muito à direita, espelha para dar espaço de reação
        if self.player.x > 320:
            posicoes_spawn = [(640 - px, py) for (px, py) in posicoes_spawn]

        novos_inimigos = []
        self.chefe = None

        for idx, dados in enumerate(modelos):
            pt = posicoes_spawn[idx % len(posicoes_spawn)]
            inimigo = Enemy(
                float(pt[0]),
                float(pt[1]),
                vida=dados["vida"],
                vel=dados["vel"] * 2.0,
                dano=dados["dano"],
                tipo=dados["tipo"],
                sprite_path=dados["sprite"],
            )
            if dados.get("chefe", False) or dados["tipo"] == "shadow_mclovin":
                self.chefe = inimigo
            elif onda >= 2:
                inimigo.timer_materializando = 22
            self._ajustar_posicao_fora_de_paredes(inimigo)
            novos_inimigos.append(inimigo)
            self.efeitos.criar_portal_spawn(inimigo.rect.centerx, inimigo.rect.centery)

        self.inimigos = novos_inimigos
        self.audio.tocar("fenda")

    def _spawna_campeao_maratona(self, onda: int) -> None:
        """Alias para manter retrocompatibilidade com chamadas existentes."""
        self._spawna_horda_maratona(onda)

    def _executar_acao_pausa(self) -> None:
        """Executa a opção selecionada no menu de pausa."""
        if self.pausa_opcao_selecionada == 0:
            # Continuar
            self.audio.tocar("menu_selecionar")
            self.estado = ESTADO_FASE
        elif self.pausa_opcao_selecionada == 1:
            # Reiniciar fase
            self.audio.tocar("menu_selecionar")
            self.reiniciar_fase_apos_morte()
        elif self.pausa_opcao_selecionada == 2:
            # Sair para o menu principal
            self.modo_maratona = False
            self.atualizar_status_save()
            self.fase_atual = self.maior_fase_desbloqueada
            self.fase_selecionada = self.maior_fase_desbloqueada
            if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
                self.audio.parar_dublagem()
            self.audio.tocar_bgm("menu", loop=True)
            self.estado = ESTADO_MENU

    def _executar_acao_safe_room(self) -> None:
        """Executa a opção selecionada na Safe Room Multiversal (Padrão Hallmark)."""
        if self.safe_room_opcao == 0:
            # 1. Café Expresso Cósmico (+15 HP e Modo Cafeinado no 2º gole)
            self.safe_room_cafes_tomados = getattr(self, "safe_room_cafes_tomados", 0) + 1
            if self.safe_room_cafes_tomados >= 2 and not getattr(self, "safe_room_cafeinado", False):
                self.safe_room_cafeinado = True
                self.player.vel = min(4.0, round(float(self.player.vel) + 0.15, 2))
                self.audio.tocar("levelup")
                self.safe_room_msg = "* MODO CAFEINADO ATIVADO! VELOCIDADE +15%! *"
                self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top - 10, 0, cor=(255, 215, 40), texto="CAFEINADO!")
            elif self.player.vida < self.player.vida_max:
                cura = min(15, self.player.vida_max - self.player.vida)
                self.player.vida += cura
                self.audio.tocar("item")
                self.safe_room_msg = f"* VOCÊ TOMOU UM GOLE DE CAFÉ EXPRESSO (+{cura} HP) *"
                self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top - 10, 0, cor=(80, 255, 140), texto=f"+{cura} HP")
            else:
                self.safe_room_msg = "* SUA SAÚDE JÁ ESTÁ NO MÁXIMO! (TOME OUTRO GOLE?) *"
                self.audio.tocar("bonus")

        elif self.safe_room_opcao == 1:
            # 2. Máquina de Escrever: Salva o progresso
            self.safe_room_salvo = True
            self.safe_room_msg = "* PROGRESSO REGISTRADO NA FITA DE TINTA! *"
            self.audio.tocar("som_vitoria")
            if save.salvar_progresso(
                max(self.maior_fase_desbloqueada, 6),
                self.fases_concluidas,
                self.player,
                self.obter_configuracoes(),
                conquistas=self.conquistas.obter_desbloqueadas(),
                ranks=self._obter_ranks_para_salvar(),
            ):
                self.tem_save = True
                self.dados_save = save.carregar_progresso()

        elif self.safe_room_opcao == 2:
            # 3. Jukebox Multiversal
            trilhas = ["safe_room", "fase_01", "fase_02", "fase_03", "fase_04", "fase_05"]
            self.safe_room_jukebox_idx = (self.safe_room_jukebox_idx + 1) % len(trilhas)
            bgm = trilhas[self.safe_room_jukebox_idx]
            self.audio.tocar_bgm(bgm, loop=True)
            self.safe_room_msg = f"* SINTONIZADO NA JUKEBOX: {bgm.upper()} *"

        elif self.safe_room_opcao == 3:
            # 4. Falar com Dr. Estranho
            falas = [
                "Dr. Estranho: 'Um conselho, McLovin: use a esquiva (DASH) para passar por projéteis ileso.'",
                "Dr. Estranho: 'Falsificar identidade no Havaí é crime. No Sanctum Sanctorum, é burrice cósmica.'",
                "Dr. Estranho: 'Destrua caixotes e urnas pelo caminho. Você pode achar comida e recuperar vida.'",
                "Dr. Estranho: 'O Shadow McLovin espera você na Dimensão 11. Esteja preparado para o pior.'",
            ]
            idx_sr = self._idx_fala_estranho % len(falas)
            self.safe_room_estranho_fala = falas[idx_sr]
            self._idx_fala_estranho += 1
            self.audio.tocar_dublagem(
                f"safe_room_fala_{idx_sr:02d}",
                "Dr. Estranho",
                cena="safe_room",
                idioma=getattr(self, "idioma", "pt"),
            )

        elif self.safe_room_opcao == 4:
            # 5. Atravessar a Porta para a Fase 6 (Vingadores)
            self.audio.parar_dublagem()
            self.safe_room_estranho_fala = ""
            self.safe_room_msg = ""
            self.iniciar_fase(6)

    def obter_configuracoes(self) -> dict:
        """Retorna as configurações ativas para serialização no save."""
        return {
            "screenshake": getattr(self, "screenshake_habilitado", True),
            "tela_cheia": getattr(self, "tela_cheia", True),
            "vibracao": getattr(self, "vibracao_habilitada", True),
            "speedrun": getattr(self, "speedrun_ativo", False),
            "idioma": getattr(self, "idioma", "pt"),
            "daltonismo": getattr(self, "modo_daltonico", "padrao"),
            "assist": getattr(self, "assist_mode", "desligado"),
            "crt": getattr(self, "filtro_crt", "desligado"),
            "clima_dinamico": getattr(self, "clima_dinamico", True),
            "volume_geral": getattr(self, "volume_geral", 0.7),
            "volume_bgm": getattr(self, "volume_bgm", 0.7),
            "volume_sfx": getattr(self, "volume_sfx", 0.7),
            "tema_menu": getattr(self, "tema_menu", "hollow_knight"),
            "estilo_hud": getattr(self, "estilo_hud", "minimalista"),
            "notificacoes_combate": getattr(self, "notificacoes_combate", "cinematica"),
            "keybinds": dict(getattr(self, "keybinds", getattr(save, "KEYBINDS_PADRAO", {}))),
            "extras_mclovin": dict(getattr(self, "extras_mclovin", getattr(save, "EXTRAS_MCLOVIN_PADRAO", {}))),
        }

    def continuar_campanha(self) -> bool:
        """
        Carrega os dados salvos em save.json e retoma a campanha na fase desbloqueada.
        Restaura atributos do jogador, itens, mascotes e fases concluídas.
        Retorna True se carregou com sucesso, False caso contrário.
        """
        dados = save.carregar_progresso()
        if not dados:
            return False

        self.fases_concluidas = set(dados.get("fases_concluidas", []))
        fase_salva = int(dados.get("fase_atual", 1))
        fase_salva = max(1, min(11, fase_salva))
        self.maior_fase_desbloqueada = fase_salva
        if self.fases_concluidas:
            self.maior_fase_desbloqueada = max(
                self.maior_fase_desbloqueada,
                min(11, max(self.fases_concluidas) + 1),
            )

        p_dados = dados.get("player", {})
        self.player = Player(40, 90)
        save.aplicar_atributos_no_player(self.player, p_dados)

        cfg = dados.get("configuracoes", {})
        if "screenshake" in cfg:
            self.screenshake_habilitado = bool(cfg["screenshake"])
        if "vibracao" in cfg:
            self.vibracao_habilitada = bool(cfg["vibracao"])
        if "speedrun" in cfg:
            self.speedrun_ativo = bool(cfg["speedrun"])
        if "idioma" in cfg:
            self.idioma = str(cfg["idioma"])
            idiomas.definir_idioma(self.idioma)
        if "daltonismo" in cfg:
            self.modo_daltonico = str(cfg["daltonismo"])
            self.ui.definir_modo_daltonico(self.modo_daltonico)
        if "assist" in cfg:
            self.assist_mode = str(cfg["assist"])
        if "volume_geral" in cfg:
            self.volume_geral = float(cfg["volume_geral"])
            self.audio.definir_volume_geral(self.volume_geral)
        if "volume_bgm" in cfg:
            self.volume_bgm = float(cfg["volume_bgm"])
            self.audio.definir_volume_bgm(self.volume_bgm)
        if "volume_sfx" in cfg:
            self.volume_sfx = float(cfg["volume_sfx"])
            self.audio.definir_volume_sfx(self.volume_sfx)
        if "crt" in cfg:
            self.filtro_crt = str(cfg["crt"])
        if "clima_dinamico" in cfg:
            self.clima_dinamico = bool(cfg["clima_dinamico"])
            if hasattr(self, "sistema_clima"):
                self.sistema_clima.habilitado = self.clima_dinamico
        if "tema_menu" in cfg and cfg["tema_menu"] in ("hollow_knight", "cyber_glass"):
            self.tema_menu = str(cfg["tema_menu"])
            self.ui.tema_menu = self.tema_menu
        if "estilo_hud" in cfg and cfg["estilo_hud"] in ("minimalista", "classico"):
            self.estilo_hud = str(cfg["estilo_hud"])
            self.ui.estilo_hud = self.estilo_hud
        if "notificacoes_combate" in cfg and cfg["notificacoes_combate"] in ("cinematica", "foco_combate"):
            self.notificacoes_combate = str(cfg["notificacoes_combate"])
            self.ui.notificacoes_combate = self.notificacoes_combate
        if "keybinds" in cfg and isinstance(cfg["keybinds"], dict):
            self.keybinds = {**getattr(save, "KEYBINDS_PADRAO", {}), **cfg["keybinds"]}
        if "extras_mclovin" in cfg and isinstance(cfg["extras_mclovin"], dict):
            ex_pad = getattr(save, "EXTRAS_MCLOVIN_PADRAO", {})
            self.extras_mclovin = {k: bool(cfg["extras_mclovin"].get(k, v)) for k, v in ex_pad.items()}
        if "tela_cheia" in cfg and bool(cfg["tela_cheia"]) != self.tela_cheia:
            if os.environ.get("SDL_VIDEODRIVER") != "dummy":
                self.alternar_tela_cheia()

        self.sincronizar_mascotes()
        self.iniciar_fase(self.maior_fase_desbloqueada)
        return True

    def iniciar_fase_selecionada(self, numero_fase: int) -> None:
        """Inicia uma fase selecionada preservando o inventário completo conquistado pelo jogador no Save."""
        stats = save.reconstruir_atributos_para_fase(numero_fase)
        self.player = Player(80, 180)
        save.aplicar_atributos_no_player(self.player, stats)

        # Se houver save com progresso, preserva os mascotes e itens já conquistados pelo jogador
        dados_save = save.carregar_progresso()
        if dados_save and "player" in dados_save:
            p_save = dados_save["player"]
            for item in p_save.get("itens", []):
                if item not in self.player.itens:
                    self.player.itens.append(item)
            for mascote in p_save.get("mascotes", []):
                if mascote not in self.player.mascotes:
                    self.player.mascotes.append(mascote)
            self.player.vida_max = max(self.player.vida_max, p_save.get("vida_max", self.player.vida_max))
            self.player.vida = self.player.vida_max
            self.player.ataque = max(self.player.ataque, p_save.get("ataque", self.player.ataque))
            self.player.resistencia = max(self.player.resistencia, float(p_save.get("resistencia", self.player.resistencia)))
            self.player.vel = max(self.player.vel, float(p_save.get("vel", self.player.vel)))

        self.modo_maratona = False
        self.sincronizar_mascotes()
        self.iniciar_fase(numero_fase)

    def _calcular_dano_jogador(self, dano_base: int) -> int:
        """Aplica redutores de Assist Mode sobre o dano sofrido pelo McLovin."""
        if self.assist_mode == "leve":
            return max(1, int(round(dano_base * 0.75)))
        elif self.assist_mode == "forte":
            return max(1, int(round(dano_base * 0.50)))
        return dano_base

    def _executar_acao_configuracoes(self, direcao: int = 1) -> None:
        """Processa a alteração de opções na tela de configurações dividida por abas."""
        if self.config_aba == 0:
            # Aba 0: Jogo
            if self.config_opcao == 0:
                self.screenshake_habilitado = not self.screenshake_habilitado
            elif self.config_opcao == 1:
                self.vibracao_habilitada = not self.vibracao_habilitada
                if self.vibracao_habilitada:
                    self.disparar_rumble(0.6, 0.6, 150)
            elif self.config_opcao == 2:
                self.speedrun_ativo = not self.speedrun_ativo
            elif self.config_opcao == 3:
                # Alternar Filtro Retrô CRT
                estados_crt = ["desligado", "suave", "arcade"]
                idx_crt = estados_crt.index(getattr(self, "filtro_crt", "desligado")) if getattr(self, "filtro_crt", "desligado") in estados_crt else 0
                self.filtro_crt = estados_crt[(idx_crt + direcao) % len(estados_crt)]
                self._buffer_scanlines_crt = None  # Invalida buffer para recriar
                self.audio.tocar("menu_selecionar")
            elif self.config_opcao == 4:
                # Alternar Clima Dinâmico
                self.clima_dinamico = not getattr(self, "clima_dinamico", True)
                if hasattr(self, "sistema_clima"):
                    self.sistema_clima.habilitado = self.clima_dinamico
                self.audio.tocar("menu_selecionar")
            elif self.config_opcao == 5:
                # Alternar Tema do Menu (Hollow Knight / Cyber-Glass)
                self.tema_menu = "cyber_glass" if getattr(self, "tema_menu", "hollow_knight") == "hollow_knight" else "hollow_knight"
                self.ui.tema_menu = self.tema_menu
                self.audio.tocar("menu_selecionar")
            elif self.config_opcao == 6:
                # Alternar Estilo do HUD (Minimalista / Clássico)
                self.estilo_hud = "classico" if getattr(self, "estilo_hud", "minimalista") == "minimalista" else "minimalista"
                self.ui.estilo_hud = self.estilo_hud
                self.audio.tocar("menu_selecionar")
            elif self.config_opcao == 7:
                # Alternar Notificações de Combate (Cinemática / Foco em Combate)
                self.notificacoes_combate = "foco_combate" if getattr(self, "notificacoes_combate", "cinematica") == "cinematica" else "cinematica"
                self.ui.notificacoes_combate = self.notificacoes_combate
                self.audio.tocar("menu_selecionar")
            elif self.config_opcao == 8:
                self.alternar_tela_cheia()
            elif self.config_opcao == 9:
                self.atualizar_status_save()
                self.audio.tocar_bgm("menu", loop=True)
                self.estado = ESTADO_MENU
                return

        elif self.config_aba == 1:
            # Aba 1: Áudio
            if self.config_opcao == 0:
                novo_vol = round(self.volume_geral + direcao * 0.1, 1)
                if novo_vol > 1.0:
                    novo_vol = 0.0 if direcao > 0 else 1.0
                elif novo_vol < 0.0:
                    novo_vol = 1.0 if direcao < 0 else 0.0
                self.volume_geral = max(0.0, min(1.0, novo_vol))
                self.audio.definir_volume_geral(self.volume_geral)
                self.audio.tocar("impacto")
            elif self.config_opcao == 1:
                novo_vol = round(self.volume_bgm + direcao * 0.1, 1)
                if novo_vol > 1.0:
                    novo_vol = 0.0 if direcao > 0 else 1.0
                elif novo_vol < 0.0:
                    novo_vol = 1.0 if direcao < 0 else 0.0
                self.volume_bgm = max(0.0, min(1.0, novo_vol))
                self.audio.definir_volume_bgm(self.volume_bgm)
            elif self.config_opcao == 2:
                novo_vol = round(self.volume_sfx + direcao * 0.1, 1)
                if novo_vol > 1.0:
                    novo_vol = 0.0 if direcao > 0 else 1.0
                elif novo_vol < 0.0:
                    novo_vol = 1.0 if direcao < 0 else 0.0
                self.volume_sfx = max(0.0, min(1.0, novo_vol))
                self.audio.definir_volume_sfx(self.volume_sfx)
                self.audio.tocar("coletar_item")
            elif self.config_opcao == 3:
                self.atualizar_status_save()
                self.audio.tocar_bgm("menu", loop=True)
                self.estado = ESTADO_MENU
                return

        elif self.config_aba == 2:
            # Aba 2: Acessibilidade
            if self.config_opcao == 0:
                self.idioma = "en" if self.idioma == "pt" else "pt"
                idiomas.definir_idioma(self.idioma)
            elif self.config_opcao == 1:
                modos_daltonismo = ["padrao", "protanopia", "deuteranopia", "tritanopia"]
                try:
                    idx = modos_daltonismo.index(self.modo_daltonico)
                except ValueError:
                    idx = 0
                idx = (idx + direcao) % len(modos_daltonismo)
                self.modo_daltonico = modos_daltonismo[idx]
                self.ui.definir_modo_daltonico(self.modo_daltonico)
            elif self.config_opcao == 2:
                modos_assist = ["desligado", "leve", "forte"]
                try:
                    idx = modos_assist.index(self.assist_mode)
                except ValueError:
                    idx = 0
                idx = (idx + direcao) % len(modos_assist)
                self.assist_mode = modos_assist[idx]
            elif self.config_opcao == 3:
                self.atualizar_status_save()
                self.audio.tocar_bgm("menu", loop=True)
                self.estado = ESTADO_MENU
                return

        elif self.config_aba == 3:
            # Aba 3: Controles (6 ações + Restaurar Padrão + Voltar)
            acoes_controles = ("atacar", "dash", "supremo", "arma", "fake_id", "teia")
            if 0 <= self.config_opcao < len(acoes_controles):
                self.acao_aguardando_tecla = acoes_controles[self.config_opcao]
                self.audio.tocar("menu_selecionar")
                return
            elif self.config_opcao == 6:
                self.keybinds = dict(getattr(save, "KEYBINDS_PADRAO", {}))
                self.acao_aguardando_tecla = None
                self.audio.tocar("bonus")
            elif self.config_opcao == 7:
                self.acao_aguardando_tecla = None
                self.atualizar_status_save()
                self.audio.tocar_bgm("menu", loop=True)
                self.estado = ESTADO_MENU
                return

        self.configuracoes = self.obter_configuracoes()
        save.salvar_configuracoes(self.configuracoes)
        if self.tem_save:
            save.salvar_progresso(
                self.maior_fase_desbloqueada,
                self.fases_concluidas,
                self.player,
                self.configuracoes,
                conquistas=self.conquistas.obter_desbloqueadas(),
            )

    def alternar_tela_cheia(self) -> None:
        """Alterna entre modo janela e tela cheia (F11)."""
        self.tela_cheia = not self.tela_cheia
        driver = os.environ.get("SDL_VIDEODRIVER", "")
        if driver == "dummy":
            self.janela = pygame.display.set_mode((self.largura_janela, self.altura_janela))
            return
        if self.tela_cheia:
            self.janela = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        else:
            self.janela = pygame.display.set_mode(
                (self.largura_janela, self.altura_janela), pygame.RESIZABLE
            )

    def _nome_tecla_para_codigo(self, nome: str) -> int | None:
        """Converte nome de tecla salvo em keybinds para constante pygame.K_*."""
        if not nome:
            return None
        chave = str(nome).strip().lower()
        if chave in _MAPA_ALIAS_TECLAS:
            return _MAPA_ALIAS_TECLAS[chave]
        try:
            return pygame.key.key_code(chave)
        except Exception:
            return None

    def _tecla_bate_acao(self, key_code: int, acao: str, padroes: tuple[int, ...] = ()) -> bool:
        """Verifica se a tecla pressionada corresponde ao keybind configurado ou aos atalhos padrão."""
        if key_code in padroes:
            return True
        kb = getattr(self, "keybinds", None)
        if isinstance(kb, dict):
            cod = self._nome_tecla_para_codigo(kb.get(acao, ""))
            if cod is not None and key_code == cod:
                return True
        return False

    def _obter_teclas_mapeadas(self, teclas):
        """Retorna proxy zero-alloc que injeta os keybinds configurados sobre as teclas padrão."""
        kb = getattr(self, "keybinds", None)
        if not isinstance(kb, dict) or not hasattr(self, "_teclas_proxy"):
            return teclas
        extras: dict[int, tuple[int, ...]] = {}
        mapa_acoes = (
            ("mover_cima", pygame.K_w),
            ("mover_baixo", pygame.K_s),
            ("mover_esquerda", pygame.K_a),
            ("mover_direita", pygame.K_d),
            ("atacar", pygame.K_SPACE),
            ("dash", pygame.K_LSHIFT),
        )
        for acao, k_padrao in mapa_acoes:
            cod = self._nome_tecla_para_codigo(kb.get(acao, ""))
            if cod is not None and cod != k_padrao:
                extras[k_padrao] = (cod,)
        if not extras:
            return teclas
        return self._teclas_proxy.configurar(teclas, extras)

    def _disparar_prompt_diegetico(self, chave: str, texto: str, duracao: int = 240) -> None:
        """Exibe prompt diegético acima do McLovin se ainda não atingiu 2 execuções."""
        usos = getattr(self, "prompts_diegeticos_usos", {})
        if usos.get(chave, 0) >= 2:
            return
        self.prompt_diegetico_ativo = texto
        self.prompt_diegetico_chave = chave
        self.prompt_diegetico_timer = duracao

    def _registrar_uso_prompt_diegetico(self, chave: str) -> None:
        """Registra execução da habilidade e oculta o prompt após 2 usos."""
        usos = getattr(self, "prompts_diegeticos_usos", None)
        if usos is None:
            return
        usos[chave] = usos.get(chave, 0) + 1
        if usos[chave] >= 2 and getattr(self, "prompt_diegetico_chave", "") == chave:
            self.prompt_diegetico_ativo = ""
            self.prompt_diegetico_timer = 0

    def abrir_modal_slots_save(self) -> None:
        """Abre o modal '3 Carteiras de Identidade' atualizando o resumo dos 3 slots."""
        self.slots_resumo_cache = save.listar_resumo_slots()
        self.slot_selecionado = max(0, min(2, save.obter_slot_ativo() - 1))
        self.modal_slots_ativo = True
        self.modal_extras_ativo = False
        self.audio.tocar("menu_selecionar")

    def abrir_modal_extras(self) -> None:
        """Abre o modal 'Extras do McLovin'."""
        self.extra_selecionado = 0
        self.modal_extras_ativo = True
        self.modal_slots_ativo = False
        self.audio.tocar("menu_selecionar")

    def abrir_dojo(self, origem_estado: str = ESTADO_MENU) -> None:
        """Abre a arena de treino Dojo 'Boneco Havaiano' preservando armas e mascotes desbloqueados."""
        self.dojo_origem = origem_estado
        self.estado = ESTADO_DOJO
        self.player.rect.center = (180, 180)
        self.player.pos_x = float(self.player.rect.centerx)
        self.player.pos_y = float(self.player.rect.centery)
        self.dojo_boneco_rect = pygame.Rect(420, 166, 24, 32)
        self.dojo_ultimo_hit = 0.0
        self.dojo_dps = 0.0
        self.dojo_combo = 0
        self.dojo_combo_timer = 0
        self.dojo_dano_janela = []
        self.projeteis_mascotes.clear()
        self.sincronizar_mascotes()
        self.audio.tocar("menu_selecionar")

    def _avaliar_desafio_estilo(self) -> tuple[bool, dict | None]:
        """Valida o desafio_estilo declarativo da fase atual."""
        desafio = self.level_data.get("desafio_estilo") if isinstance(getattr(self, "level_data", None), dict) else None
        if not isinstance(desafio, dict):
            return False, None
        tipo = str(desafio.get("tipo", "")).strip().lower()
        meta = desafio.get("meta", 0)
        cumprido = False
        if tipo == "combo_minimo":
            cumprido = max(getattr(self, "max_combo_fase", 0), getattr(self, "combo_atual", 0)) >= int(meta)
        elif tipo == "sem_dash":
            cumprido = not getattr(self, "usou_dash_fase", False)
        elif tipo == "sem_uso_supremo":
            cumprido = not getattr(self, "usou_supremo_fase", False)
        elif tipo == "tempo_alvo":
            cumprido = float(getattr(self, "tempo_fase_decorrido", 999.0)) <= float(meta)
        return cumprido, desafio

    def _desenhar_cameos_fundo(self, surface: pygame.Surface) -> None:
        """Renderiza cameos_fundo declarativos da fase atual sem colisão."""
        cameos = self.level_data.get("cameos_fundo", []) if isinstance(getattr(self, "level_data", None), dict) else []
        for cam in cameos:
            if not isinstance(cam, dict):
                continue
            cx = int(cam.get("x", 0))
            cy = int(cam.get("y", 0))
            cw = max(6, int(cam.get("largura", 12)))
            ch = max(6, int(cam.get("altura", 12)))
            cor = cam.get("cor", (140, 150, 160))
            forma = str(cam.get("forma", "placa")).lower()
            rect = pygame.Rect(cx, cy, cw, ch)
            if forma in ("totem", "estandarte"):
                pygame.draw.rect(surface, cor, rect)
                pygame.draw.rect(surface, (20, 22, 30), rect, 1)
                pygame.draw.line(surface, (235, 220, 140), (cx + 2, cy + 3), (cx + cw - 3, cy + 3), 1)
            elif forma == "tocha":
                pygame.draw.rect(surface, (70, 50, 35), (cx + cw // 2 - 1, cy + 4, 3, ch - 4))
                pygame.draw.circle(surface, cor, (cx + cw // 2, cy + 3), max(2, cw // 3))
            elif forma == "runa":
                pygame.draw.rect(surface, (24, 24, 34), rect)
                pygame.draw.rect(surface, cor, rect, 1)
                pygame.draw.line(surface, cor, (cx + 2, cy + 2), (cx + cw - 3, cy + ch - 3), 1)
                pygame.draw.line(surface, cor, (cx + cw - 3, cy + 2), (cx + 2, cy + ch - 3), 1)
            else:
                pygame.draw.rect(surface, cor, rect)
                pygame.draw.rect(surface, (18, 22, 32), rect, 1)

    def _atualizar_dojo(self) -> None:
        """Atualiza lógica da arena de treino Dojo 'Boneco Havaiano'."""
        teclas = self._obter_teclas_mapeadas(pygame.key.get_pressed())
        arena_dojo = [
            pygame.Rect(0, 0, LARGURA_LOGICA, 32),
            pygame.Rect(0, ALTURA_LOGICA - 16, LARGURA_LOGICA, 16),
            pygame.Rect(0, 0, 16, ALTURA_LOGICA),
            pygame.Rect(LARGURA_LOGICA - 16, 0, 16, ALTURA_LOGICA),
        ]
        self.player.processar_input(teclas, arena_dojo)
        self.player.atualizar(arena_dojo)
        self.efeitos.atualizar()

        if self.dojo_combo_timer > 0:
            self.dojo_combo_timer -= 1
            if self.dojo_combo_timer <= 0:
                self.dojo_combo = 0

        boneco = self.dojo_boneco_rect
        if not self.player.atacando:
            self._dojo_hit_registrado_golpe = False
        elif self.player.hitbox_ataque.colliderect(boneco) and not getattr(self, "_dojo_hit_registrado_golpe", False):
            self._dojo_hit_registrado_golpe = True
            dano = float(self.player.ataque)
            self.dojo_ultimo_hit = dano
            self.dojo_combo += 1
            self.dojo_combo_timer = 150
            self.dojo_dano_janela.append((self.tick_contador, dano))
            self.audio.tocar("impacto")
            self.efeitos.criar_faíscas_impacto(boneco.centerx, boneco.centery, qtd=6, cor_base=(255, 215, 60))
            self.efeitos.adicionar_numero_dano(boneco.centerx, boneco.top - 8, int(dano), cor=(255, 220, 80))

        # Atualiza mascotes no Dojo
        total_masc = len(self.mascotes_ativos)
        for idx_m, mascote in enumerate(self.mascotes_ativos):
            novos_projs = mascote.atualizar(
                float(self.player.rect.centerx),
                float(self.player.rect.centery),
                idx_m,
                total_masc,
                [],
                self.player,
                arena_dojo,
            )
            if novos_projs:
                self.projeteis_mascotes.extend(novos_projs)

        for proj in self.projeteis_mascotes[:]:
            proj.atualizar()
            if proj.rect.colliderect(boneco):
                dano_p = float(getattr(proj, "dano", 8))
                self.dojo_ultimo_hit = dano_p
                self.dojo_combo += 1
                self.dojo_combo_timer = 150
                self.dojo_dano_janela.append((self.tick_contador, dano_p))
                self.efeitos.adicionar_numero_dano(boneco.centerx, boneco.top - 6, int(dano_p), cor=(0, 235, 255))
                self.projeteis_mascotes.remove(proj)
            elif not proj.ativo:
                self.projeteis_mascotes.remove(proj)

        # Calcula DPS numa janela de 180 frames (3s)
        limite_tick = self.tick_contador - 180
        self.dojo_dano_janela = [(t, d) for (t, d) in self.dojo_dano_janela if t >= limite_tick]
        total_dano_3s = sum(d for _, d in self.dojo_dano_janela)
        self.dojo_dps = total_dano_3s / 3.0

    def _desenhar_dojo(self) -> None:
        """Renderiza a arena Dojo 'Boneco Havaiano' com HUD de DPS/Combo."""
        self.tela_virtual.fill((22, 26, 36))
        pygame.draw.rect(self.tela_virtual, (34, 40, 56), (16, 32, LARGURA_LOGICA - 32, ALTURA_LOGICA - 48))
        pygame.draw.rect(self.tela_virtual, (0, 200, 240), (16, 32, LARGURA_LOGICA - 32, ALTURA_LOGICA - 48), 1)
        # Boneco Havaiano (tiki + colar floral)
        b = self.dojo_boneco_rect
        pygame.draw.ellipse(self.tela_virtual, (12, 14, 20), (b.x - 2, b.bottom - 4, b.width + 4, 8))
        pygame.draw.rect(self.tela_virtual, (165, 115, 65), (b.x + 4, b.y + 10, b.width - 8, b.height - 10))
        pygame.draw.circle(self.tela_virtual, (215, 165, 105), (b.centerx, b.y + 8), 8)
        pygame.draw.line(self.tela_virtual, (255, 90, 140), (b.x + 3, b.y + 15), (b.right - 3, b.y + 15), 2)
        for mascote in self.mascotes_ativos:
            mascote.desenhar(self.tela_virtual)
        for proj in self.projeteis_mascotes:
            proj.desenhar(self.tela_virtual)
        self.player.desenhar(self.tela_virtual)
        self.efeitos.desenhar(self.tela_virtual, self.ui.fonte_hud)
        arma_id = getattr(self.player, "arma_equipada", "fake_id")
        arma_nome = MAPA_NOMES_ARMAS.get(arma_id, str(arma_id).upper())
        self.ui.desenhar_hud_dojo(
            self.tela_virtual,
            self.dojo_ultimo_hit,
            self.dojo_dps,
            self.dojo_combo,
            arma_nome,
            tick=self.tick_contador,
            idioma=self.idioma,
        )
        self.ui._texto(
            self.tela_virtual,
            "[TAB] Arma   [M] Mascote   [ESC] Voltar",
            self.ui.fonte_pequena,
            (170, 190, 215),
            center=(LARGURA_LOGICA // 2, ALTURA_LOGICA - 8),
        )

    def _obter_fala_cena_final(self, indice: int) -> dict:
        """Retorna a fala da Cena Final traduzida para o idioma ativo preservando metadados."""
        idx_seg = max(0, min(indice, len(FALAS_CENA_FINAL) - 1))
        base = dict(FALAS_CENA_FINAL[idx_seg])
        chave = base.get("chave_texto")
        if chave:
            lang = getattr(self, "idioma", None) or idiomas.obter_idioma_atual() or "pt"
            mapa = idiomas.TEXTOS.get(lang, idiomas.TEXTOS["pt"])
            trad = mapa.get(chave) or idiomas.TEXTOS["pt"].get(chave)
            if trad:
                base["texto"] = trad
        return base

    def _construir_dados_creditos(self, historico_extra: dict | None = None) -> dict:
        """Consolida ranks da campanha, telemetria e conquistas para a tela de Créditos & Scorecard."""
        ranks_merged: dict[int, dict] = {}
        dados_save = getattr(self, "dados_save", None)
        if isinstance(dados_save, dict):
            ranks_save = dados_save.get("ranks", {}) or {}
            if isinstance(ranks_save, dict):
                for k, v in ranks_save.items():
                    if str(k).isdigit() and isinstance(v, dict):
                        ranks_merged[int(k)] = dict(v)
        for src in (historico_extra, getattr(self, "historico_ranks_run", None)):
            if isinstance(src, dict):
                for k, v in src.items():
                    if str(k).isdigit() and isinstance(v, dict):
                        ranks_merged[int(k)] = dict(v)
        rank_geral = rankings.calcular_rank_geral(ranks_merged) if ranks_merged else {}
        conq_desbloq = self.conquistas.obter_desbloqueadas() if hasattr(self, "conquistas") else []
        return {
            "historico_fases": ranks_merged,
            "rank_geral": rank_geral,
            "telemetria": dict(getattr(self, "telemetria_campanha", {})),
            "conquistas_qtd": len(conq_desbloq),
            "conquistas_total": len(CATALOGO_CONQUISTAS),
            "campanha_zerada": (11 in getattr(self, "fases_concluidas", set())),
        }

    def _entrar_cena_final(self) -> None:
        """Inicia a Cena Final com áudio contínuo, resetando typewriter e transição entre atos."""
        self.estado = ESTADO_CENA_FINAL
        self.indice_fala_final = 0
        self.typewriter_chars = 0
        self.cena_final_transicao_timer = 0
        self.audio.parar_ambience()
        self.audio.tocar_bgm("cena_final", loop=True)
        fala_ini = self._obter_fala_cena_final(0)
        self.audio.tocar_dublagem(
            fala_ini.get("chave_texto", "cena_final_fala_00"),
            fala_ini.get("locutor", "Narrador"),
            cena="cena_final",
            idioma=getattr(self, "idioma", "pt"),
        )

    def _ir_para_creditos(self, origem: str = "cena_final") -> None:
        """Transiciona para ESTADO_CREDITOS preservando histórico consolidado da campanha."""
        historico_snapshot = dict(getattr(self, "historico_ranks_run", {}))
        self.atualizar_status_save()
        self._creditos_dados_campanha = self._construir_dados_creditos(historico_snapshot)
        self.creditos_pagina = 0
        self.audio.parar_dublagem()
        self.audio.parar_ambience()
        self.audio.tocar_bgm("cena_final", loop=True)
        self.estado = ESTADO_CREDITOS

    def _avancar_fala_cena_final(self) -> None:
        """Completa typewriter ativo ou avança para a próxima fala/ato da Cena Final."""
        fala_atual = self._obter_fala_cena_final(self.indice_fala_final)
        texto_fala = fala_atual.get("texto", "")
        if 0 < self.typewriter_chars < len(texto_fala):
            self.typewriter_chars = len(texto_fala)
            return

        self.audio.parar_dublagem()
        self.indice_fala_final += 1
        self.typewriter_chars = 0
        if self.indice_fala_final < len(FALAS_CENA_FINAL):
            fala_nova = self._obter_fala_cena_final(self.indice_fala_final)
            self.audio.tocar_dublagem(
                fala_nova.get("chave_texto", f"cena_final_fala_{self.indice_fala_final:02d}"),
                fala_nova.get("locutor", "Narrador"),
                cena="cena_final",
                idioma=getattr(self, "idioma", "pt"),
            )
            if self.indice_fala_final == 3:
                self.cena_final_transicao_timer = 24
                self.audio.tocar("fenda")
            elif self.indice_fala_final == 4:
                if self.conquistas.desbloquear("quero_arma_de_fogo") and (
                    getattr(self, "tem_save", False) or save.existe_save()
                ):
                    if save.salvar_progresso(
                        max(1, min(11, self.maior_fase_desbloqueada)),
                        self.fases_concluidas,
                        self.player,
                        self.obter_configuracoes(),
                        conquistas=self.conquistas.obter_desbloqueadas(),
                    ):
                        self.tem_save = True
                        self.dados_save = save.carregar_progresso()
            elif self.indice_fala_final == 19:
                self.audio.tocar("fenda")
            elif self.indice_fala_final == 20:
                self.audio.tocar("som_vitoria")
        else:
            self._ir_para_creditos(origem="cena_final")

    def _pular_cena_final(self) -> None:
        """Pula diretamente da Cena Final para ESTADO_CREDITOS."""
        self.audio.parar_dublagem()
        self.audio.tocar("menu_selecionar")
        self._ir_para_creditos(origem="cena_final")

    def _ativar_easter_egg_desenvolvedor(self) -> None:
        """
        Easter Egg Secreto do Desenvolvedor:
        Desbloqueia todo o multiverso e transporta Danilo diretamente
        para a Cena Final dos Criadores e tela de Créditos.
        """
        print("[EASTER EGG ATIVADO] Modo Desenvolvedor: Danilo acessou o Final do Multiverso!")
        try:
            self.audio.tocar("levelup")
        except Exception:
            pass

        # Atribui colecionáveis e stats finais canônicos
        self.maior_fase_desbloqueada = 11
        self.fases_concluidas = set(range(1, 12))
        self.player.fragmentos = 10
        self.player.vida = self.player.vida_max = 150
        self.player.ataque = 50
        self.player.resistencia = 0.40
        self.player.vel = 2.3
        self.player.itens = [
            "Lâmina do Caos",
            "Picareta de Diamante",
            "Teia do Homem-Aranha",
            "Faca do Michael Myers",
        ]
        self.player.mascotes = [
            "Mascote do Freddy",
            "Mascote do Tails",
            "Mascote do Woody",
            "Mascote de Dinossauro",
        ]
        self.sincronizar_mascotes()

        self.configuracoes = self.obter_configuracoes()
        if getattr(self, "tem_save", False) or save.existe_save():
            save.salvar_configuracoes(self.configuracoes)
            if save.salvar_progresso(
                self.maior_fase_desbloqueada,
                self.fases_concluidas,
                self.player,
                self.configuracoes,
                conquistas=self.conquistas.obter_desbloqueadas(),
                ranks=self._obter_ranks_para_salvar(),
            ):
                self.tem_save = True
                self.dados_save = save.carregar_progresso()

        # Transição instantânea para a Cena Final
        self.dialogo_fase_ativo = False
        self.timer_fala_fase = 0
        self._entrar_cena_final()

    def processar_eventos(self) -> None:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            elif evento.type == pygame.VIDEORESIZE:
                if not self.tela_cheia:
                    self.largura_janela = max(LARGURA_LOGICA, evento.w)
                    self.altura_janela = max(ALTURA_LOGICA, evento.h)
                    self.janela = pygame.display.set_mode(
                        (self.largura_janela, self.altura_janela), pygame.RESIZABLE
                    )

            elif getattr(self, "attract_mode_ativo", False) and evento.type in (
                pygame.KEYDOWN,
                pygame.MOUSEBUTTONDOWN,
                pygame.JOYBUTTONDOWN,
                pygame.JOYHATMOTION,
            ):
                if evento.type == pygame.KEYDOWN and evento.key == pygame.K_F11:
                    self.alternar_tela_cheia()
                else:
                    self.encerrar_attract_mode()
                return

            elif evento.type == pygame.KEYDOWN:
                self.menu_idle_timer = 0
                if hasattr(self, "ui"):
                    self.ui.dispositivo_input = "kb"
                mod = getattr(evento, "mod", 0)
                if evento.key == pygame.K_F11 or (evento.key == pygame.K_RETURN and (mod & pygame.KMOD_ALT)):
                    self.alternar_tela_cheia()

                # Easter Egg Secreto do Desenvolvedor: Ctrl + Shift + D ou Ctrl + Shift + F12
                elif (mod & pygame.KMOD_CTRL) and (mod & pygame.KMOD_SHIFT) and (evento.key in (pygame.K_d, pygame.K_F12)):
                    self._ativar_easter_egg_desenvolvedor()
                    return

                # Ativação protegida do Modo Apresentação: Ctrl + Shift + P ou Ctrl + Shift + F1
                elif (mod & pygame.KMOD_CTRL) and (mod & pygame.KMOD_SHIFT) and (evento.key in (pygame.K_p, pygame.K_F1)):
                    self.modo_apresentacao_ativo = not self.modo_apresentacao_ativo
                    if self.modo_apresentacao_ativo:
                        self._notificar_apresentacao("MODO APRESENTACAO ATIVADO [F8: Imortal | F9: Pular | M: Mute]", (46, 204, 113))
                        try:
                            self.audio.tocar("levelup")
                        except Exception:
                            pass
                    else:
                        self.god_mode = False
                        self._notificar_apresentacao("MODO APRESENTACAO DESATIVADO", (231, 76, 60))
                    return

                # Atalhos de Apresentação (LIBERADOS APENAS SE O MODO APRESENTAÇÃO ESTIVER ATIVO)
                elif getattr(self, "modo_apresentacao_ativo", False) and evento.key in (pygame.K_F8, pygame.K_F9, pygame.K_F10, pygame.K_m):
                    if evento.key == pygame.K_F8:
                        self.god_mode = not self.god_mode
                        if self.god_mode:
                            self._notificar_apresentacao("IMORTALIDADE ATIVADA [GOD MODE]", (241, 196, 15))
                            try:
                                self.audio.tocar("coletar_item")
                            except Exception:
                                pass
                        else:
                            self._notificar_apresentacao("IMORTALIDADE DESATIVADA", (200, 200, 200))
                        return

                    elif evento.key == pygame.K_F9:
                        if self.estado == ESTADO_FASE:
                            self._notificar_apresentacao("PULANDO FASE...", (0, 230, 255))
                            if self.fase_atual < 11:
                                self.iniciar_transicao_portal(self.fase_atual + 1)
                            else:
                                self._entrar_cena_final()
                        return

                    elif evento.key == pygame.K_F10:
                        self._notificar_apresentacao("TELEPORTE: CENA FINAL UNIESP", (255, 160, 80))
                        self._entrar_cena_final()
                        return

                    elif evento.key == pygame.K_m:
                        self.audio_mutado = not self.audio_mutado
                        if self.audio_mutado:
                            self.volume_backup = getattr(self, "volume_geral", 0.7)
                            self.audio.definir_volume_geral(0.0)
                            self._notificar_apresentacao("AUDIO MUTADO [M]", (231, 76, 60))
                        else:
                            vol = getattr(self, "volume_backup", 0.7)
                            self.audio.definir_volume_geral(vol)
                            self._notificar_apresentacao(f"AUDIO RESTAURADO ({int(vol * 100)}%)", (46, 204, 113))
                        return

                # Buffer de digitação secreta (digitar DANILO no teclado)
                elif hasattr(evento, "unicode") and evento.unicode and evento.unicode.isalpha():
                    self.buffer_easter_egg = (getattr(self, "buffer_easter_egg", "") + evento.unicode.lower())[-10:]
                    if "danilo" in self.buffer_easter_egg:
                        self.buffer_easter_egg = ""
                        self._ativar_easter_egg_desenvolvedor()
                        return

                if self.estado == ESTADO_ABERTURA:
                    if evento.key == pygame.K_ESCAPE:
                        self.encerrar_abertura_pre_menu()
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.avancar_abertura_pre_menu()

                elif self.estado == ESTADO_MENU:
                    if getattr(self, "modal_slots_ativo", False):
                        if evento.key == pygame.K_ESCAPE:
                            self.modal_slots_ativo = False
                            self.audio.tocar("menu_selecionar")
                        elif evento.key in (pygame.K_LEFT, pygame.K_a):
                            self.slot_selecionado = (self.slot_selecionado - 1) % 3
                            self.audio.tocar("menu_navegar")
                        elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                            self.slot_selecionado = (self.slot_selecionado + 1) % 3
                            self.audio.tocar("menu_navegar")
                        elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                            save.definir_slot_ativo(self.slot_selecionado + 1)
                            self.atualizar_status_save(sincronizar_slot=True)
                            self.modal_slots_ativo = False
                            self.audio.tocar("som_vitoria")
                        elif evento.key in (pygame.K_DELETE, pygame.K_BACKSPACE):
                            save.apagar_save(slot=self.slot_selecionado + 1)
                            self.slots_resumo_cache = save.listar_resumo_slots()
                            self.atualizar_status_save(sincronizar_slot=True)
                            self.audio.tocar("impacto")
                        continue
                    if getattr(self, "modal_extras_ativo", False):
                        chaves_extras = ("cabecao", "turbo", "espelho", "honolulu")
                        if evento.key == pygame.K_ESCAPE:
                            self.modal_extras_ativo = False
                            self.audio.tocar("menu_selecionar")
                        elif evento.key in (pygame.K_UP, pygame.K_w):
                            self.extra_selecionado = (self.extra_selecionado - 1) % 4
                            self.audio.tocar("menu_navegar")
                        elif evento.key in (pygame.K_DOWN, pygame.K_s):
                            self.extra_selecionado = (self.extra_selecionado + 1) % 4
                            self.audio.tocar("menu_navegar")
                        elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                            if 11 in getattr(self, "fases_concluidas", set()):
                                chave_ex = chaves_extras[self.extra_selecionado]
                                self.extras_mclovin[chave_ex] = not self.extras_mclovin.get(chave_ex, False)
                                self.configuracoes = self.obter_configuracoes()
                                save.salvar_configuracoes(self.configuracoes)
                                self.audio.tocar("bonus")
                            else:
                                self.audio.tocar("impacto")
                        continue
                    if evento.key in (pygame.K_TAB, pygame.K_F2):
                        self.abrir_modal_slots_save()
                        continue
                    if evento.key == pygame.K_x:
                        self.abrir_modal_extras()
                        continue
                    if evento.key == pygame.K_d:
                        self.abrir_dojo(ESTADO_MENU)
                        continue
                    opcoes_habilitadas = [True, self.tem_save, self.tem_save, True, True, True, True, True, True]
                    if evento.key in (pygame.K_UP, pygame.K_w):
                        for _ in range(9):
                            self.menu_opcao = (self.menu_opcao - 1) % 9
                            if opcoes_habilitadas[self.menu_opcao]:
                                break
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        for _ in range(9):
                            self.menu_opcao = (self.menu_opcao + 1) % 9
                            if opcoes_habilitadas[self.menu_opcao]:
                                break
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if self.menu_opcao == 0:
                            self.iniciar_nova_campanha()
                        elif self.menu_opcao == 1 and self.tem_save:
                            self.continuar_campanha()
                        elif self.menu_opcao == 2 and self.tem_save:
                            self.modo_maratona = False
                            self.fase_selecionada = self.maior_fase_desbloqueada
                            self.estado = ESTADO_SELECAO_FASES
                        elif self.menu_opcao == 3:
                            self.codice_aba = 0
                            self.codice_item = 0
                            self.estado = ESTADO_CODICE
                        elif self.menu_opcao == 4:
                            self.conquista_selecionada = 0
                            self.estado = ESTADO_CONQUISTAS
                        elif self.menu_opcao == 5:
                            self.sound_test_aba = 0
                            self.sound_test_item = 0
                            self.sound_test_tocando = None
                            self.estado = ESTADO_SOUND_TEST
                        elif self.menu_opcao == 6:
                            self.config_opcao = 0
                            self.estado = ESTADO_CONFIGURACOES
                        elif self.menu_opcao == 7:
                            self._ir_para_creditos(origem="menu")
                        elif self.menu_opcao == 8:
                            self.rodando = False
                    elif evento.key == pygame.K_ESCAPE:
                        self.rodando = False

                elif self.estado == ESTADO_CODICE:
                    total_itens_aba = len(codice.BESTIARIO if self.codice_aba == 0 else (codice.DIMENSOES if self.codice_aba == 1 else codice.ARSENAL_E_MASCOTES))
                    if evento.key == pygame.K_ESCAPE:
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif evento.key in (pygame.K_q, pygame.K_LEFT):
                        self.codice_aba = (self.codice_aba - 1) % 3
                        self.codice_item = 0
                    elif evento.key in (pygame.K_e, pygame.K_RIGHT):
                        self.codice_aba = (self.codice_aba + 1) % 3
                        self.codice_item = 0
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        self.codice_item = (self.codice_item - 1) % max(1, total_itens_aba)
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        self.codice_item = (self.codice_item + 1) % max(1, total_itens_aba)
                    elif evento.key == pygame.K_SPACE:
                        self.codice_modo_anim = (getattr(self, "codice_modo_anim", 0) + 1) % 4
                        self.audio.tocar("bonus" if self.codice_modo_anim == 1 else ("impacto" if self.codice_modo_anim == 3 else "menu_navegar"))
                    elif evento.key == pygame.K_RETURN:
                        if self.codice_aba == 0 and 0 <= self.codice_item < len(codice.BESTIARIO):
                            item_b = codice.BESTIARIO[self.codice_item]
                            if item_b.fase_minima <= self.maior_fase_desbloqueada:
                                self.audio.tocar_bgm(getattr(item_b, "bgm_tema", f"fase_{item_b.fase_minima:02d}"), loop=True)
                        elif self.codice_aba == 1 and 0 <= self.codice_item < len(codice.DIMENSOES):
                            item_d = codice.DIMENSOES[self.codice_item]
                            if item_d.numero <= self.maior_fase_desbloqueada:
                                self.audio.tocar_bgm(f"fase_{item_d.numero:02d}", loop=True)

                elif self.estado == ESTADO_CONQUISTAS:
                    if evento.key == pygame.K_ESCAPE:
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        total_c = max(1, len(conquistas.CATALOGO_CONQUISTAS))
                        self.conquista_selecionada = (self.conquista_selecionada - 2) % total_c
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        total_c = max(1, len(conquistas.CATALOGO_CONQUISTAS))
                        self.conquista_selecionada = (self.conquista_selecionada + 2) % total_c
                    elif evento.key in (pygame.K_LEFT, pygame.K_a):
                        if self.conquista_selecionada % 2 == 1:
                            self.conquista_selecionada -= 1
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        total_c = max(1, len(conquistas.CATALOGO_CONQUISTAS))
                        if self.conquista_selecionada % 2 == 0 and self.conquista_selecionada < total_c - 1:
                            self.conquista_selecionada += 1

                elif self.estado == ESTADO_SELECAO_FASES:
                    if evento.key == pygame.K_ESCAPE:
                        self.atualizar_status_save()
                        self.estado = ESTADO_MENU
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        if self.fase_selecionada > 1:
                            self.fase_selecionada -= 1
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        if self.fase_selecionada < 11:
                            self.fase_selecionada += 1
                    elif evento.key in (pygame.K_LEFT, pygame.K_a):
                        if self.fase_selecionada > 6:
                            self.fase_selecionada -= 6
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        if self.fase_selecionada <= 5:
                            self.fase_selecionada += 6
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if self.fase_selecionada <= self.maior_fase_desbloqueada:
                            self.iniciar_fase_selecionada(self.fase_selecionada)

                elif self.estado == ESTADO_CONFIGURACOES:
                    if getattr(self, "acao_aguardando_tecla", None) is not None:
                        if evento.key == pygame.K_ESCAPE:
                            self.acao_aguardando_tecla = None
                            self.audio.tocar("menu_selecionar")
                        else:
                            nome_tecla = pygame.key.name(evento.key).lower()
                            self.keybinds[self.acao_aguardando_tecla] = nome_tecla
                            self.acao_aguardando_tecla = None
                            self.configuracoes = self.obter_configuracoes()
                            save.salvar_configuracoes(self.configuracoes)
                            self.audio.tocar("bonus")
                        continue
                    limite_opcoes = 10 if self.config_aba == 0 else (8 if self.config_aba == 3 else 4)
                    if evento.key == pygame.K_ESCAPE:
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif evento.key == pygame.K_q:
                        self.config_aba = (self.config_aba - 1) % 4
                        self.config_opcao = 0
                    elif evento.key == pygame.K_e:
                        self.config_aba = (self.config_aba + 1) % 4
                        self.config_opcao = 0
                    elif evento.key in (pygame.K_LEFT, pygame.K_a):
                        if self.config_aba == 1 and self.config_opcao in (0, 1, 2):
                            self._executar_acao_configuracoes(direcao=-1)
                        else:
                            self.config_aba = (self.config_aba - 1) % 4
                            self.config_opcao = 0
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        if self.config_aba == 1 and self.config_opcao in (0, 1, 2):
                            self._executar_acao_configuracoes(direcao=1)
                        else:
                            self.config_aba = (self.config_aba + 1) % 4
                            self.config_opcao = 0
                    elif evento.key in (pygame.K_UP, pygame.K_w):
                        self.config_opcao = (self.config_opcao - 1) % limite_opcoes
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        self.config_opcao = (self.config_opcao + 1) % limite_opcoes
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self._executar_acao_configuracoes(direcao=1)

                elif self.estado == ESTADO_VIDEO_INTRO:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                        self.audio.parar_bgm()
                        self.iniciar_transicao_portal(1)

                elif self.estado == ESTADO_TRANSICAO_PORTAL:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                        self.iniciar_fase(self.portal_transicao_fase_alvo)

                elif self.estado == ESTADO_FASE:
                    if self.fase_atual == 0 and evento.key == pygame.K_ESCAPE:
                        self.audio.tocar("menu_selecionar")
                        self.iniciar_video_intro()
                    elif evento.key in (pygame.K_1, pygame.K_KP1, pygame.K_2, pygame.K_KP2):
                        if getattr(self, "gerenciador_codec", None) and self.gerenciador_codec.ativo and getattr(self.gerenciador_codec, "opcoes_ativas", None):
                            tecla_op = "1" if evento.key in (pygame.K_1, pygame.K_KP1) else "2"
                            if self.gerenciador_codec.escolher_opcao(tecla_op):
                                self.audio.tocar("menu_selecionar")
                    elif self._tecla_bate_acao(evento.key, "pausar", (pygame.K_ESCAPE, pygame.K_p)):
                        self.pausa_opcao_selecionada = 0
                        self.audio.tocar("menu_selecionar")
                        self.estado = ESTADO_PAUSA
                    elif evento.key == pygame.K_c:
                        if hasattr(self, "gerenciador_codec"):
                            self.gerenciador_codec.disparar_chamada_manual()
                    elif self._tecla_bate_acao(evento.key, "arma", (pygame.K_TAB,)):
                        nova_arma = self.player.alternar_arma()
                        self._registrar_uso_prompt_diegetico("arma")
                        self.audio.tocar("menu_navegar")
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top - 10,
                            0,
                            cor=(0, 235, 255),
                            texto=f"[{MAPA_NOMES_ARMAS.get(nova_arma, nova_arma.upper())}]",
                        )
                    elif self._tecla_bate_acao(evento.key, "supremo", (pygame.K_q,)):
                        self.executar_supremo_jogador()
                    elif evento.key == pygame.K_r:
                        self.reiniciar_fase_rapido(pular_codec=True)
                    elif self._tecla_bate_acao(evento.key, "fake_id", (pygame.K_f,)):
                        self.executar_habilidade_fake_id()
                    elif self._tecla_bate_acao(evento.key, "teia", (pygame.K_e,)) or self._tecla_bate_acao(evento.key, "atacar", (pygame.K_SPACE, pygame.K_RETURN, pygame.K_z, pygame.K_j)):
                        if getattr(self, "congelar_combate_intro", 0) > 0:
                            self.pular_intro_campeao()
                        elif getattr(self, "gerenciador_codec", None) and self.gerenciador_codec.ativo:
                            self.gerenciador_codec.avancar_ou_fechar()
                        if getattr(self, "dialogo_fase_ativo", False):
                            self._dispensar_dialogo_fase()
                        if self._tecla_bate_acao(evento.key, "teia", (pygame.K_e,)):
                            if "Teia do Homem-Aranha" in self.player.itens:
                                self.player.usar_teia(self.pontos_teia, self.paredes)
                                self._registrar_uso_prompt_diegetico("teia")
                                self.conquistas.desbloquear("heroi_do_bairro")
                            else:
                                self.executar_habilidade_fake_id()


                elif self.estado == ESTADO_PAUSA:
                    if evento.key in (pygame.K_UP, pygame.K_w):
                        self.pausa_opcao_selecionada = (self.pausa_opcao_selecionada - 1) % 3
                        self.audio.tocar("menu_navegar")
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        self.pausa_opcao_selecionada = (self.pausa_opcao_selecionada + 1) % 3
                        self.audio.tocar("menu_navegar")
                    elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self._executar_acao_pausa()
                    elif evento.key in (pygame.K_ESCAPE, pygame.K_p):
                        self.audio.tocar("menu_selecionar")
                        self.estado = ESTADO_FASE

                elif self.estado == ESTADO_GAMEOVER:
                    if evento.key == pygame.K_r:
                        self.reiniciar_fase_rapido(pular_codec=True)
                    elif evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                        self.reiniciar_fase_apos_morte()
                    elif evento.key == pygame.K_ESCAPE:
                        self.modo_maratona = False
                        self.atualizar_status_save()
                        self.fase_atual = self.maior_fase_desbloqueada
                        self.fase_selecionada = self.maior_fase_desbloqueada
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU

                elif self.estado == ESTADO_VITORIA:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if self.fase_atual == 5:
                            # Transição atmosférica para a Safe Room após a Fase 5
                            self.estado = ESTADO_SAFE_ROOM
                            self.safe_room_opcao = 0
                            self.safe_room_salvo = False
                            self.audio.tocar_bgm("safe_room", loop=True)
                        elif self.fase_atual < 11:
                            self.iniciar_transicao_portal(self.fase_atual + 1)
                        else:
                            self._entrar_cena_final()
                    elif evento.key == pygame.K_ESCAPE:
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU

                elif self.estado == ESTADO_SAFE_ROOM:
                    if evento.key in (pygame.K_UP, pygame.K_w):
                        self.safe_room_opcao = (self.safe_room_opcao - 1) % 5
                        self.audio.tocar("menu_navegar")
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        self.safe_room_opcao = (self.safe_room_opcao + 1) % 5
                        self.audio.tocar("menu_navegar")
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self._executar_acao_safe_room()
                    elif evento.key == pygame.K_i:
                        self.safe_room_rg_inspecionado = True
                        self.safe_room_msg = "* RG DO HAVAÍ: 'McLOVIN - NASC. 03/06/1981 - DOADOR DE ÓRGÃOS' *"
                        self.audio.tocar("bonus")
                    elif evento.key == pygame.K_d:
                        if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
                            self.audio.parar_dublagem()
                        self.abrir_dojo(ESTADO_SAFE_ROOM)
                    elif evento.key == pygame.K_ESCAPE:
                        if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
                            self.audio.parar_dublagem()
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU

                elif self.estado == ESTADO_DOJO:
                    if evento.key == pygame.K_ESCAPE:
                        self.estado = getattr(self, "dojo_origem", ESTADO_MENU)
                        self.audio.tocar("menu_selecionar")
                    elif self._tecla_bate_acao(evento.key, "arma", (pygame.K_TAB,)):
                        nova_arma = self.player.alternar_arma()
                        self.audio.tocar("menu_navegar")
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top - 10,
                            0,
                            cor=(0, 235, 255),
                            texto=f"[{MAPA_NOMES_ARMAS.get(nova_arma, nova_arma.upper())}]",
                        )
                    elif evento.key == pygame.K_m:
                        if self.player.mascotes:
                            self.dojo_mascote_idx = (self.dojo_mascote_idx + 1) % len(self.player.mascotes)
                            m_sel = self.player.mascotes[self.dojo_mascote_idx]
                            self.mascotes_ativos = [Mascote(m_sel, self.player.rect.centerx - 16, self.player.rect.centery - 10)]
                            self.audio.tocar("bonus")

                elif self.estado == ESTADO_CENA_FINAL:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self._avancar_fala_cena_final()
                    elif evento.key == pygame.K_ESCAPE:
                        self._pular_cena_final()

                elif self.estado == ESTADO_CREDITOS:
                    if evento.key in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT, pygame.K_a, pygame.K_d):
                        self.creditos_pagina = (getattr(self, "creditos_pagina", 0) + 1) % 2
                        self.audio.tocar("menu_navegar")
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU

                elif self.estado == ESTADO_INTRO:
                    if evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        self.audio.parar_bgm()
                        self.intro_quadro += 1
                        self.video_intro_frame = 1
                        self.video_intro_subframe = 0.0
                        if self.intro_quadro < 4:
                            self.audio.tocar_arquivo_som(f"assets/sounds/intro_ato_{self.intro_quadro + 1}.ogg")
                            loc_intro = "Dr. Estranho" if self.intro_quadro in (1, 3) else "Narrador"
                            self.audio.tocar_voz_dialogo(loc_intro)
                        else:
                            self.iniciar_transicao_portal(1)
                    elif evento.key == pygame.K_ESCAPE:
                        self.audio.parar_bgm()
                        self.iniciar_transicao_portal(1)

                elif self.estado == ESTADO_HALL_DA_FAMA:
                    if evento.key in (pygame.K_LEFT, pygame.K_a):
                        self.hall_fase_sel = 11 if self.hall_fase_sel <= 1 else self.hall_fase_sel - 1
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        self.hall_fase_sel = 1 if self.hall_fase_sel >= 11 else self.hall_fase_sel + 1
                    elif evento.key == pygame.K_ESCAPE:
                        self.sound_test_aba = 0
                        self.estado = ESTADO_SOUND_TEST

                elif self.estado == ESTADO_INICIAIS_ARCADE:
                    letras = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
                    idx_char = letras.find(self.arcade_iniciais[self.arcade_cursor_pos])
                    if idx_char == -1:
                        idx_char = 0
                    if evento.key in (pygame.K_UP, pygame.K_w):
                        novo_char = letras[(idx_char + 1) % len(letras)]
                        self.arcade_iniciais[self.arcade_cursor_pos] = novo_char
                    elif evento.key in (pygame.K_DOWN, pygame.K_s):
                        novo_char = letras[(idx_char - 1) % len(letras)]
                        self.arcade_iniciais[self.arcade_cursor_pos] = novo_char
                    elif evento.key in (pygame.K_LEFT, pygame.K_a):
                        self.arcade_cursor_pos = max(0, self.arcade_cursor_pos - 1)
                    elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                        self.arcade_cursor_pos = min(2, self.arcade_cursor_pos + 1)
                    elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                        if self.arcade_cursor_pos < 2:
                            self.arcade_cursor_pos += 1
                        else:
                            tag = "".join(self.arcade_iniciais)
                            if self.arcade_dados_pendentes:
                                save.registrar_recorde_arcade(
                                    self.arcade_dados_pendentes["fase"],
                                    tag,
                                    self.arcade_dados_pendentes["pontos"],
                                    self.arcade_dados_pendentes["tempo"],
                                    self.arcade_dados_pendentes["rank"],
                                )
                                if self.arcade_dados_pendentes.get("fase") == 99:
                                    self.sound_test_aba = 2
                                    self.estado = ESTADO_SOUND_TEST
                                else:
                                    self.estado = ESTADO_VITORIA
                            else:
                                self.estado = ESTADO_VITORIA

                elif self.estado == ESTADO_SOUND_TEST:
                    faixas = FAIXAS_SOUND_TEST
                    if evento.key == pygame.K_ESCAPE:
                        self.modo_maratona = False
                        self.atualizar_status_save()
                        self.fase_atual = self.maior_fase_desbloqueada
                        self.fase_selecionada = self.maior_fase_desbloqueada
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif evento.key in (pygame.K_q, pygame.K_e):
                        self.sound_test_aba = (self.sound_test_aba + 1) % 3
                    elif evento.key == pygame.K_h:
                        self.hall_fase_sel = 1
                        self.estado = ESTADO_HALL_DA_FAMA
                    elif self.sound_test_aba == 0:
                        if evento.key in (pygame.K_UP, pygame.K_w):
                            self.sound_test_item = (self.sound_test_item - 1) % len(faixas)
                        elif evento.key in (pygame.K_DOWN, pygame.K_s):
                            self.sound_test_item = (self.sound_test_item + 1) % len(faixas)
                        elif evento.key == pygame.K_RETURN:
                            chave, tipo = faixas[self.sound_test_item]
                            self.sound_test_tocando = chave
                            if tipo == "bgm":
                                self.audio.tocar_bgm(chave, loop=True)
                            else:
                                nome_sfx = chave.replace("sfx_", "")
                                self.audio.tocar(nome_sfx)
                        elif evento.key == pygame.K_SPACE:
                            self.sound_test_tocando = None
                            self.audio.parar_bgm()
                    elif self.sound_test_aba == 1:
                        total_museu = 16
                        if evento.key in (pygame.K_LEFT, pygame.K_a):
                            self.sound_test_item = (self.sound_test_item - 1) % total_museu
                        elif evento.key in (pygame.K_RIGHT, pygame.K_d):
                            self.sound_test_item = (self.sound_test_item + 1) % total_museu
                    elif self.sound_test_aba == 2:
                        if evento.key in (pygame.K_RETURN, pygame.K_SPACE):
                            self.audio.tocar("menu_selecionar")
                            self.iniciar_maratona()

            elif evento.type == pygame.MOUSEBUTTONDOWN:
                if self.estado == ESTADO_ABERTURA:
                    self.avancar_abertura_pre_menu()

            # Eventos de Gamepad Plug-and-Play
            elif evento.type == pygame.JOYDEVICEADDED:
                try:
                    joy = pygame.joystick.Joystick(evento.device_index)
                    joy.init()
                    self.joysticks.append(joy)
                except Exception:
                    pass

            elif evento.type == pygame.JOYDEVICEREMOVED:
                self.joysticks = [j for j in self.joysticks if j.get_instance_id() != evento.instance_id]

            elif evento.type == pygame.JOYBUTTONDOWN:
                self._atualizar_dispositivo_por_evento_joy(evento)
                btn = evento.button
                # Botão Sul (0: A / X) - Ação principal / Confirmar
                if btn == 0:
                    if self.estado == ESTADO_ABERTURA:
                        self.avancar_abertura_pre_menu()
                    elif self.estado == ESTADO_MENU:
                        if getattr(self, "modal_slots_ativo", False):
                            save.definir_slot_ativo(self.slot_selecionado + 1)
                            self.atualizar_status_save(sincronizar_slot=True)
                            self.modal_slots_ativo = False
                            self.audio.tocar("som_vitoria")
                        elif getattr(self, "modal_extras_ativo", False):
                            chaves_extras = ("cabecao", "turbo", "espelho", "honolulu")
                            if 11 in getattr(self, "fases_concluidas", set()):
                                chave_ex = chaves_extras[self.extra_selecionado]
                                self.extras_mclovin[chave_ex] = not self.extras_mclovin.get(chave_ex, False)
                                self.configuracoes = self.obter_configuracoes()
                                save.salvar_configuracoes(self.configuracoes)
                                self.audio.tocar("bonus")
                            else:
                                self.audio.tocar("impacto")
                        elif self.menu_opcao == 0:
                            self.iniciar_nova_campanha()
                        elif self.menu_opcao == 1 and self.tem_save:
                            self.continuar_campanha()
                        elif self.menu_opcao == 2 and self.tem_save:
                            self.modo_maratona = False
                            self.fase_selecionada = self.maior_fase_desbloqueada
                            self.estado = ESTADO_SELECAO_FASES
                        elif self.menu_opcao == 3:
                            self.codice_aba = 0
                            self.codice_item = 0
                            self.estado = ESTADO_CODICE
                        elif self.menu_opcao == 4:
                            self.conquista_selecionada = 0
                            self.estado = ESTADO_CONQUISTAS
                        elif self.menu_opcao == 5:
                            self.sound_test_aba = 0
                            self.sound_test_item = 0
                            self.sound_test_tocando = None
                            self.estado = ESTADO_SOUND_TEST
                        elif self.menu_opcao == 6:
                            self.config_opcao = 0
                            self.estado = ESTADO_CONFIGURACOES
                        elif self.menu_opcao == 7:
                            self._ir_para_creditos(origem="menu")
                        elif self.menu_opcao == 8:
                            self.rodando = False
                    elif self.estado == ESTADO_INTRO:
                        self.audio.parar_bgm()
                        self.intro_quadro += 1
                        self.video_intro_frame = 1
                        self.video_intro_subframe = 0.0
                        if self.intro_quadro < 4:
                            self.audio.tocar_arquivo_som(f"assets/sounds/intro_ato_{self.intro_quadro + 1}.ogg")
                            loc_intro = "Dr. Estranho" if self.intro_quadro in (1, 3) else "Narrador"
                            self.audio.tocar_voz_dialogo(loc_intro)
                        else:
                            self.iniciar_transicao_portal(1)
                    elif self.estado == ESTADO_HALL_DA_FAMA:
                        self.hall_fase_sel = 1 if self.hall_fase_sel >= 11 else self.hall_fase_sel + 1
                    elif self.estado == ESTADO_INICIAIS_ARCADE:
                        if self.arcade_cursor_pos < 2:
                            self.arcade_cursor_pos += 1
                        else:
                            tag = "".join(self.arcade_iniciais)
                            if self.arcade_dados_pendentes:
                                save.registrar_recorde_arcade(
                                    self.arcade_dados_pendentes["fase"],
                                    tag,
                                    self.arcade_dados_pendentes["pontos"],
                                    self.arcade_dados_pendentes["tempo"],
                                    self.arcade_dados_pendentes["rank"],
                                )
                            self.estado = ESTADO_VITORIA
                    elif self.estado == ESTADO_SOUND_TEST:
                        if self.sound_test_aba == 2:
                            self.audio.tocar("menu_selecionar")
                            self.iniciar_maratona()
                        elif self.sound_test_aba == 0:
                            faixas = FAIXAS_SOUND_TEST
                            chave, tipo = faixas[self.sound_test_item % len(faixas)]
                            self.sound_test_tocando = chave
                            if tipo == "bgm":
                                self.audio.tocar_bgm(chave, loop=True)
                            else:
                                nome_sfx = chave.replace("sfx_", "")
                                self.audio.tocar(nome_sfx)
                    elif self.estado == ESTADO_FASE:
                        if getattr(self, "congelar_combate_intro", 0) > 0:
                            self.pular_intro_campeao()
                        elif getattr(self, "gerenciador_codec", None) and self.gerenciador_codec.ativo:
                            self.gerenciador_codec.avancar_ou_fechar()
                        if getattr(self, "dialogo_fase_ativo", False):
                            self._dispensar_dialogo_fase()
                        elif not self.player.atacando and (self.player.cooldown_ataque == 0 or self.player.dash_timer > 0):
                            self.player.iniciar_ataque(
                                dash_strike=(self.player.dash_timer > 0),
                                obstaculos=self.paredes,
                                alvos_aim=self._obter_alvos_aim_vivos(),
                            )
                        else:
                            self.player.buffer_ataque(8)
                    elif self.estado == ESTADO_SELECAO_FASES:
                        if self.fase_selecionada <= self.maior_fase_desbloqueada:
                            self.iniciar_fase_selecionada(self.fase_selecionada)
                    elif self.estado == ESTADO_VIDEO_INTRO:
                        self.audio.parar_bgm()
                        self.iniciar_fase(0)
                    elif self.estado == ESTADO_TRANSICAO_PORTAL:
                        self.iniciar_fase(self.portal_transicao_fase_alvo)
                    elif self.estado == ESTADO_CONFIGURACOES:
                        self._executar_acao_configuracoes(direcao=1)
                    elif self.estado == ESTADO_VITORIA:
                        if self.fase_atual == 5:
                            self.estado = ESTADO_SAFE_ROOM
                            self.safe_room_opcao = 0
                            self.safe_room_salvo = False
                            self.audio.tocar_bgm("safe_room", loop=True)
                        elif self.fase_atual < 11:
                            self.iniciar_transicao_portal(self.fase_atual + 1)
                        else:
                            self._entrar_cena_final()
                    elif self.estado == ESTADO_SAFE_ROOM:
                        self._executar_acao_safe_room()
                    elif self.estado == ESTADO_GAMEOVER:
                        self.reiniciar_fase_apos_morte()
                    elif self.estado == ESTADO_CENA_FINAL:
                        self._avancar_fala_cena_final()
                    elif self.estado == ESTADO_CREDITOS:
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif self.estado == ESTADO_PAUSA:
                        self._executar_acao_pausa()

                # Botão Leste (1: B / Círculo) - Cancelar / Voltar / Teia
                elif btn == 1:
                    if self.estado == ESTADO_MENU:
                        if getattr(self, "modal_slots_ativo", False):
                            self.modal_slots_ativo = False
                            self.audio.tocar("menu_selecionar")
                        elif getattr(self, "modal_extras_ativo", False):
                            self.modal_extras_ativo = False
                            self.audio.tocar("menu_selecionar")
                    elif self.estado == ESTADO_CENA_FINAL:
                        self._pular_cena_final()
                    elif self.estado in (ESTADO_SELECAO_FASES, ESTADO_CONFIGURACOES, ESTADO_CODICE, ESTADO_CONQUISTAS, ESTADO_SOUND_TEST, ESTADO_CREDITOS):
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif self.estado == ESTADO_HALL_DA_FAMA:
                        self.estado = ESTADO_SOUND_TEST
                    elif self.estado == ESTADO_ABERTURA:
                        self.encerrar_abertura_pre_menu()
                    elif self.estado == ESTADO_INTRO:
                        self.audio.parar_bgm()
                        self.iniciar_transicao_portal(1)
                    elif self.estado == ESTADO_INICIAIS_ARCADE:
                        self.arcade_cursor_pos = max(0, self.arcade_cursor_pos - 1)
                    elif self.estado == ESTADO_PAUSA:
                        self.audio.tocar("menu_selecionar")
                        self.estado = ESTADO_FASE
                    elif self.estado in (ESTADO_GAMEOVER, ESTADO_VITORIA):
                        self.atualizar_status_save()
                        self.audio.tocar_bgm("menu", loop=True)
                        self.estado = ESTADO_MENU
                    elif self.estado == ESTADO_FASE and "Teia do Homem-Aranha" in self.player.itens:
                        self.player.usar_teia(self.pontos_teia, self.paredes)

                # Botão Norte (3: Y / Triângulo) - Ativar Habilidade Suprema
                elif btn == 3:
                    if self.estado == ESTADO_FASE:
                        if not getattr(self, "dialogo_fase_ativo", False) and getattr(self.player, "vida", 0) > 0:
                            self.executar_supremo_jogador()

                # Bumpers (4: LB / 5: RB) - Trocar abas no Códice, Configurações e Sound Test / Trocar Arma
                elif btn in (4, 5):
                    if self.estado == ESTADO_CODICE:
                        if btn == 4:
                            self.codice_aba = (self.codice_aba - 1) % 3
                        else:
                            self.codice_aba = (self.codice_aba + 1) % 3
                        self.codice_item = 0
                    elif self.estado == ESTADO_CONFIGURACOES:
                        if btn == 4:
                            self.config_aba = (self.config_aba - 1) % 4
                        else:
                            self.config_aba = (self.config_aba + 1) % 4
                        self.config_opcao = 0
                    elif self.estado == ESTADO_SOUND_TEST:
                        self.sound_test_aba = (self.sound_test_aba + 1) % 3
                    elif self.estado == ESTADO_CREDITOS:
                        self.creditos_pagina = (getattr(self, "creditos_pagina", 0) + 1) % 2
                        self.audio.tocar("menu_navegar")
                    elif self.estado == ESTADO_HALL_DA_FAMA:
                        if btn == 4:
                            self.hall_fase_sel = 11 if self.hall_fase_sel <= 1 else self.hall_fase_sel - 1
                        else:
                            self.hall_fase_sel = 1 if self.hall_fase_sel >= 11 else self.hall_fase_sel + 1
                    elif self.estado == ESTADO_FASE and btn == 4 and self.fase_atual > 0:
                        if not getattr(self, "dialogo_fase_ativo", False) and getattr(self.player, "vida", 0) > 0:
                            nova_arma = self.player.alternar_arma()
                            self.audio.tocar("menu_navegar")
                            self.efeitos.adicionar_numero_dano(
                                self.player.rect.centerx,
                                max(16.0, self.player.rect.top - 10.0),
                                0,
                                cor=(0, 235, 255),
                                texto=f"[{MAPA_NOMES_ARMAS.get(nova_arma, nova_arma.upper())}]",
                            )
                    elif self.estado == ESTADO_FASE and btn == 5:
                        if not getattr(self, "dialogo_fase_ativo", False) and getattr(self.player, "vida", 0) > 0:
                            self.executar_habilidade_fake_id()

                # Botão Start / Menu (6, 7 ou 8) - Pausar ou Pular Abertura
                elif btn in (6, 7, 8):
                    if self.estado == ESTADO_ABERTURA:
                        self.encerrar_abertura_pre_menu()
                    elif self.estado == ESTADO_FASE:
                        self.pausa_opcao_selecionada = 0
                        self.audio.tocar("menu_selecionar")
                        self.estado = ESTADO_PAUSA
                    elif self.estado == ESTADO_PAUSA:
                        self.audio.tocar("menu_selecionar")
                        self.estado = ESTADO_FASE

            # D-Pad (Hat) do Gamepad para navegação de menus
            elif evento.type == pygame.JOYHATMOTION:
                self._atualizar_dispositivo_por_evento_joy(evento)
                hx, hy = evento.value
                if self.estado == ESTADO_MENU:
                    if getattr(self, "modal_slots_ativo", False):
                        if hx == -1:
                            self.slot_selecionado = (self.slot_selecionado - 1) % 3
                            self.audio.tocar("menu_navegar")
                        elif hx == 1:
                            self.slot_selecionado = (self.slot_selecionado + 1) % 3
                            self.audio.tocar("menu_navegar")
                    elif getattr(self, "modal_extras_ativo", False):
                        if hy == 1:
                            self.extra_selecionado = (self.extra_selecionado - 1) % 4
                            self.audio.tocar("menu_navegar")
                        elif hy == -1:
                            self.extra_selecionado = (self.extra_selecionado + 1) % 4
                            self.audio.tocar("menu_navegar")
                    else:
                        opcoes_habilitadas = [True, self.tem_save, self.tem_save, True, True, True, True, True, True]
                        if hy == 1:
                            for _ in range(9):
                                self.menu_opcao = (self.menu_opcao - 1) % 9
                                if opcoes_habilitadas[self.menu_opcao]:
                                    break
                        elif hy == -1:
                            for _ in range(9):
                                self.menu_opcao = (self.menu_opcao + 1) % 9
                                if opcoes_habilitadas[self.menu_opcao]:
                                    break
                elif self.estado == ESTADO_SOUND_TEST:
                    total_itens_st = len(FAIXAS_SOUND_TEST) if self.sound_test_aba == 0 else (16 if self.sound_test_aba == 1 else 1)
                    if hy == 1 or (self.sound_test_aba == 1 and hx == -1):
                        self.sound_test_item = (self.sound_test_item - 1) % total_itens_st
                    elif hy == -1 or (self.sound_test_aba == 1 and hx == 1):
                        self.sound_test_item = (self.sound_test_item + 1) % total_itens_st
                elif self.estado == ESTADO_HALL_DA_FAMA:
                    if hx == -1:
                        self.hall_fase_sel = 11 if self.hall_fase_sel <= 1 else self.hall_fase_sel - 1
                    elif hx == 1:
                        self.hall_fase_sel = 1 if self.hall_fase_sel >= 11 else self.hall_fase_sel + 1
                elif self.estado == ESTADO_CREDITOS and hx in (-1, 1):
                    self.creditos_pagina = (getattr(self, "creditos_pagina", 0) + 1) % 2
                    self.audio.tocar("menu_navegar")
                elif self.estado == ESTADO_CODICE:
                    total_itens_aba = len(codice.BESTIARIO if self.codice_aba == 0 else (codice.DIMENSOES if self.codice_aba == 1 else codice.ARSENAL_E_MASCOTES))
                    if hy == 1:
                        self.codice_item = (self.codice_item - 1) % max(1, total_itens_aba)
                    elif hy == -1:
                        self.codice_item = (self.codice_item + 1) % max(1, total_itens_aba)
                    elif hx == -1:
                        self.codice_aba = (self.codice_aba - 1) % 3
                        self.codice_item = 0
                    elif hx == 1:
                        self.codice_aba = (self.codice_aba + 1) % 3
                        self.codice_item = 0
                elif self.estado == ESTADO_CONQUISTAS:
                    total_c = max(1, len(conquistas.CATALOGO_CONQUISTAS))
                    if hy == 1:
                        self.conquista_selecionada = (self.conquista_selecionada - 2) % total_c
                    elif hy == -1:
                        self.conquista_selecionada = (self.conquista_selecionada + 2) % total_c
                    elif hx == -1 and self.conquista_selecionada % 2 == 1:
                        self.conquista_selecionada -= 1
                    elif hx == 1 and self.conquista_selecionada % 2 == 0 and self.conquista_selecionada < total_c - 1:
                        self.conquista_selecionada += 1
                elif self.estado == ESTADO_SELECAO_FASES:
                    if hy == 1 and self.fase_selecionada > 1:
                        self.fase_selecionada -= 1
                    elif hy == -1 and self.fase_selecionada < 11:
                        self.fase_selecionada += 1
                    elif hx == -1 and self.fase_selecionada > 6:
                        self.fase_selecionada -= 6
                    elif hx == 1 and self.fase_selecionada <= 5:
                        self.fase_selecionada += 6
                elif self.estado == ESTADO_CONFIGURACOES:
                    limite_opcoes = 10 if self.config_aba == 0 else (8 if self.config_aba == 3 else 4)
                    if hy == 1:
                        self.config_opcao = (self.config_opcao - 1) % limite_opcoes
                    elif hy == -1:
                        self.config_opcao = (self.config_opcao + 1) % limite_opcoes
                    elif hx == -1:
                        if self.config_aba == 1 and self.config_opcao in (0, 1, 2):
                            self._executar_acao_configuracoes(direcao=-1)
                        else:
                            self.config_aba = (self.config_aba - 1) % 4
                            self.config_opcao = 0
                    elif hx == 1:
                        if self.config_aba == 1 and self.config_opcao in (0, 1, 2):
                            self._executar_acao_configuracoes(direcao=1)
                        else:
                            self.config_aba = (self.config_aba + 1) % 4
                            self.config_opcao = 0
                elif self.estado == ESTADO_PAUSA:
                    if hy == 1:
                        self.pausa_opcao_selecionada = (self.pausa_opcao_selecionada - 1) % 3
                        self.audio.tocar("menu_navegar")
                    elif hy == -1:
                        self.pausa_opcao_selecionada = (self.pausa_opcao_selecionada + 1) % 3
                        self.audio.tocar("menu_navegar")
                elif self.estado == ESTADO_SAFE_ROOM:
                    if hy == 1:
                        self.safe_room_opcao = (self.safe_room_opcao - 1) % 3
                        self.audio.tocar("menu_navegar")
                    elif hy == -1:
                        self.safe_room_opcao = (self.safe_room_opcao + 1) % 3
                        self.audio.tocar("menu_navegar")

    def _encontrar_posicao_livre(self, x: float, y: float, w: int = 24, h: int = 28) -> tuple[float, float]:
        """Encontra a posição aberta mais próxima para spawn, 100% livre de colisões com paredes e bordas."""
        rect = pygame.Rect(0, 0, w, h)
        rect.center = (round(x), round(y))

        lim_esq, lim_dir = 32, LARGURA_LOGICA - 32
        lim_topo, lim_base = 48, ALTURA_LOGICA - 32

        def _valido(r: pygame.Rect) -> bool:
            if not (lim_esq <= r.centerx <= lim_dir and lim_topo <= r.centery <= lim_base):
                return False
            for p in self.paredes:
                if r.colliderect(p):
                    return False
            return True

        if _valido(rect):
            return float(rect.centerx), float(rect.centery)

        # Busca em espiral ampla para desviar de qualquer bloco ou obstáculo
        for r in range(16, 240, 16):
            for dx, dy in [(0, -r), (0, r), (-r, 0), (r, 0), (-r, -r), (-r, -r), (-r, r), (r, r)]:
                rect.center = (round(x + dx), round(y + dy))
                if _valido(rect):
                    return float(rect.centerx), float(rect.centery)

        return float(max(lim_esq, min(lim_dir, x))), float(max(lim_topo, min(lim_base, y)))

    def _ajustar_posicao_fora_de_paredes(self, ini: Enemy) -> None:
        """Garante que o inimigo recém-invocado não fique preso dentro de uma parede."""
        colide = any(ini.rect.colliderect(p) for p in self.paredes)
        fora = not (32 <= ini.rect.centerx <= LARGURA_LOGICA - 32 and 48 <= ini.rect.centery <= ALTURA_LOGICA - 32)
        if colide or fora:
            fx, fy = self._encontrar_posicao_livre(ini.pos_x, ini.pos_y, ini.rect.width, ini.rect.height)
            ini.rect.center = (round(fx), round(fy))
            ini.pos_x = float(ini.rect.centerx)
            ini.pos_y = float(ini.rect.centery)

    def executar_habilidade_fake_id(self) -> bool:
        """
        Aciona a habilidade de assinatura 'I AM MCLOVIN!': McLovin ergue a identidade
        gerando onda de espanto que atordoa temporariamente todos os inimigos visíveis na arena.
        """
        if self.fase_atual == 0 or getattr(self, "dialogo_fase_ativo", False) or getattr(self.player, "vida", 0) <= 0:
            return False
        if not self.player.ativar_habilidade_fake_id():
            return False

        self._registrar_uso_prompt_diegetico("fake_id")
        self.audio.tocar("levelup")
        self.efeitos.screenshake.tremer(intensidade=3.0, duracao=10)
        self.disparar_rumble(0.6, 0.7, 180)
        self.efeitos.adicionar_numero_dano(
            self.player.rect.centerx,
            self.player.rect.top - 16,
            0,
            cor=(255, 220, 60),
            texto="I AM MCLOVIN!",
        )
        self.efeitos.criar_faíscas_impacto(
            self.player.rect.centerx,
            self.player.rect.centery,
            qtd=16,
            cor_base=(255, 215, 0),
        )

        px = float(self.player.rect.centerx)
        py = float(self.player.rect.centery)
        self.efeitos.registrar_marca_chao(px, self.player.rect.bottom, tipo="cratera", raio=22)
        for ini in self.inimigos:
            if not ini.ativo:
                continue
            dx = float(ini.rect.centerx - px)
            dy = float(ini.rect.centery - py)
            dist = math.hypot(dx, dy)
            if dist <= 280.0:
                if not getattr(ini, "escudo_boss_ativo", False):
                    ini.timer_confuso_fake_id = 150
                    ini.escala_y = 0.82
                    ini.escala_x = 1.20
                    self.efeitos.adicionar_numero_dano(
                        ini.rect.centerx,
                        ini.rect.top - 8,
                        0,
                        cor=(255, 235, 100),
                        texto="???",
                    )
        return True

    def executar_supremo_jogador(self) -> bool:
        """
        Dispara a Habilidade Suprema 'Autoridade Havaiana' se a barra estiver em 100%:
        - Causa 45 de dano AoE e atordoa/enfraquece inimigos em raio de 165px;
        - Respeita o escudo invulnerável do chefe;
        - Reflete todos os projéteis inimigos ativos na arena;
        - Desbloqueia a conquista 'autoridade_havaiana'.
        """
        if self.fase_atual == 0 or getattr(self, "dialogo_fase_ativo", False) or getattr(self.player, "vida", 0) <= 0:
            return False
        if not self.player.ativar_supremo():
            return False

        self.usou_supremo_fase = True
        self._registrar_uso_prompt_diegetico("supremo")
        self.audio.tocar("explosao")
        self.efeitos.screenshake.tremer(intensidade=5.0, duracao=12)
        self.efeitos.aplicar_hitstop(4)
        self.disparar_rumble(0.8, 1.0, 220)
        self.conquistas.desbloquear("autoridade_havaiana")
        self.efeitos.adicionar_numero_dano(
            self.player.rect.centerx,
            self.player.rect.top - 14,
            0,
            cor=(255, 215, 0),
            texto="AUTORIDADE HAVAIANA!",
        )
        self.efeitos.criar_faíscas_impacto(
            self.player.rect.centerx,
            self.player.rect.centery,
            qtd=20,
            cor_base=(255, 215, 0),
        )

        px = float(self.player.rect.centerx)
        py = float(self.player.rect.centery)
        self.efeitos.registrar_marca_chao(px, self.player.rect.bottom, tipo="cratera", raio=22)

        for ini in self.inimigos:
            if not ini.ativo:
                continue
            dx = float(ini.rect.centerx - px)
            dy = float(ini.rect.centery - py)
            dist = math.hypot(dx, dy)
            if dist <= 165.0:
                if getattr(ini, "escudo_boss_ativo", False):
                    self.efeitos.criar_faíscas_impacto(
                        ini.rect.centerx,
                        ini.rect.centery,
                        qtd=8,
                        cor_base=(160, 40, 230),
                    )
                    self.efeitos.adicionar_numero_dano(
                        ini.rect.centerx,
                        ini.rect.top,
                        0,
                        cor=(180, 80, 255),
                        texto="BLOQUEADO!",
                    )
                else:
                    kx, ky = (dx, dy) if dist > 0 else self.player.olhando_direcao
                    ini.tomar_dano(45, (kx, ky), self.paredes, golpe_pesado=True)
                    ini.timer_enfraquecido = max(getattr(ini, "timer_enfraquecido", 0), 120)
                    ini.stun_timer = max(getattr(ini, "stun_timer", 0), 60)
                    self.efeitos.criar_faíscas_impacto(
                        ini.rect.centerx,
                        ini.rect.centery,
                        qtd=10,
                        cor_base=(0, 240, 255),
                    )
                    self.efeitos.adicionar_numero_dano(
                        ini.rect.centerx,
                        ini.rect.top,
                        45,
                        cor=(255, 215, 0),
                        critico=True,
                    )
                    self._verificar_morte_inimigo(ini)

        for proj in self.projeteis_inimigos:
            if proj.ativo and not getattr(proj, "refletido", False):
                vx_r = -proj.vx * 1.4 if (proj.vx != 0 or proj.vy != 0) else 4.5
                vy_r = -proj.vy * 1.4
                proj.refletir(vx_r, vy_r, multiplicador_dano=2.5)
                self.efeitos.criar_brilho_deflect(proj.x, proj.y)

        self.acionar_esquadrao_mascotes()
        return True

    def acionar_esquadrao_mascotes(self) -> int:
        """
        Comanda todos os mascotes ativos a dispararem uma salva coordenada fortalecida
        em direção aos inimigos mais próximos (acionado no Supremo ou Perfect Dash).
        Retorna a quantidade de projéteis disparados.
        """
        dialogo_em_curso = getattr(self, "dialogo_fase_ativo", False) or getattr(self, "timer_fala_fase", 0) > 0
        if dialogo_em_curso:
            return 0
        disparos = 0
        for mascote in getattr(self, "mascotes_ativos", []):
            proj = mascote.disparar_sincronizado(self.inimigos, self.player)
            if proj is not None:
                self.projeteis_mascotes.append(proj)
                disparos += 1
        if disparos > 0:
            self.efeitos.adicionar_numero_dano(
                self.player.rect.centerx,
                max(20.0, self.player.rect.top - 18.0),
                0,
                cor=(255, 215, 0),
                texto="ATAQUE DO ESQUADRAO!",
            )
        return disparos

    def _obter_efeito_arma_atual(self) -> str:
        """Retorna o identificador de efeito visual correspondente à arma atualmente empunhada."""
        arma = self.player.obter_tipo_arma()
        mapa = {"lamina": "lamina_caos", "faca": "faca", "picareta": "picareta"}
        if arma in mapa:
            return mapa[arma]
        if getattr(self.player, "arma_equipada", None) is None and "Teia do Homem-Aranha" in self.player.itens:
            return "teia"
        return "padrao"

    def _processar_hazards_inimigos(self) -> int:
        """
        Verifica inimigos arremessados ou em recuo que caem sobre armadilhas da arena (hazards).
        Aplica 25 de dano ambiental com cooldown de 40 frames e concede +300 pontos.
        """
        for ini in self.inimigos:
            cd = getattr(ini, "cooldown_hazard", 0)
            if cd > 0:
                ini.cooldown_hazard = cd - 1

        if not self.hazards:
            return 0

        atingidos = 0
        for haz in self.hazards:
            efeito = haz.get("efeito", "dano_imediato")
            dano_h = haz.get("dano", 5)
            if efeito not in ("dano_imediato", "dano_continuo") or dano_h <= 0:
                continue
            hr = pygame.Rect(haz["x"], haz["y"], haz.get("largura", 16), haz.get("altura", 16))
            cor_h = haz.get("cor", (255, 110, 30))

            for ini in self.inimigos:
                if not ini.ativo or getattr(ini, "escudo_boss_ativo", False):
                    continue
                em_arremesso = getattr(ini, "voando_knockback", False) or getattr(ini, "tempo_hit", 0) > 0
                if not em_arremesso or getattr(ini, "cooldown_hazard", 0) > 0:
                    continue
                if hr.colliderect(ini.rect):
                    ini.cooldown_hazard = 40
                    ini.tomar_dano(25, (0.0, 0.0), self.paredes)
                    self.pontos_total_campanha += 300
                    self.audio.tocar("hazard")
                    self.efeitos.criar_faíscas_impacto(
                        ini.rect.centerx,
                        ini.rect.centery,
                        qtd=8,
                        cor_base=cor_h,
                    )
                    self.efeitos.adicionar_numero_dano(
                        ini.rect.centerx,
                        ini.rect.top - 8,
                        25,
                        cor=(255, 140, 40),
                        texto="ACIDENTE DE TRABALHO! +300",
                    )
                    self._verificar_morte_inimigo(ini)
                    atingidos += 1

        return atingidos

    def _atualizar_objetos_arena(self) -> None:
        """Atualiza a física e interações dos objetos temáticos da arena (tijolos, molas e lego)."""
        if not self.objetos_arena:
            return

        for obj in self.objetos_arena:
            tipo = obj.get("tipo")
            if tipo == "tijolo" and obj.get("ativo", True):
                if obj.get("voando", False):
                    obj["x"] += obj["vx"]
                    obj["y"] += obj["vy"]
                    obj["vx"] *= 0.95
                    obj["vy"] *= 0.95
                    rect_t = pygame.Rect(round(obj["x"] - 5), round(obj["y"] - 3), 10, 6)
                    for p in self.paredes:
                        if rect_t.colliderect(p):
                            obj["voando"] = False
                            self.audio.tocar("impacto")
                            self.efeitos.criar_faíscas_impacto(round(obj["x"]), round(obj["y"]), qtd=4, cor_base=(160, 80, 50))
                            break
                    for ini in self.inimigos:
                        if ini.ativo and rect_t.colliderect(ini.rect):
                            ini.tomar_dano(15, (obj["vx"], obj["vy"]), self.paredes)
                            ini.tempo_hit = 45  # Atordoamento tático de 45 frames
                            self.audio.tocar("impacto")
                            self.efeitos.criar_faíscas_impacto(round(obj["x"]), round(obj["y"]), qtd=8, cor_base=(255, 140, 50))
                            self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, 15, cor=(255, 140, 50), texto="ATORDOADO!")
                            self._verificar_morte_inimigo(ini)
                            obj["ativo"] = False
                            break
                    if abs(obj["vx"]) < 0.2 and abs(obj["vy"]) < 0.2:
                        obj["voando"] = False
                else:
                    rect_t = pygame.Rect(round(obj["x"] - 6), round(obj["y"] - 4), 12, 8)
                    chutar = self.player.rect.colliderect(rect_t) or (self.player.atacando and self.player.hitbox_ataque.colliderect(rect_t))
                    if chutar:
                        dir_x, dir_y = self.player.olhando_direcao
                        mag = math.hypot(dir_x, dir_y)
                        if mag > 0:
                            obj["vx"] = (dir_x / mag) * 7.5
                            obj["vy"] = (dir_y / mag) * 7.5
                            obj["voando"] = True
                            self.audio.tocar("chute_tijolo")
                            self.efeitos.criar_poeira_passos(round(obj["x"]), round(obj["y"]))

            elif tipo == "mola":
                if obj.get("cooldown", 0) > 0:
                    obj["cooldown"] -= 1
                else:
                    mr = obj["rect"]
                    if self.player.rect.colliderect(mr):
                        dx, dy = obj["dir"]
                        self.player.kb_vx = dx * 8.5
                        self.player.kb_vy = dy * 8.5
                        self.player.escala_x = 0.6
                        self.player.escala_y = 1.4
                        obj["cooldown"] = 25
                        self.audio.tocar("mola")
                        self.efeitos.criar_efeito_mola(mr.centerx, mr.centery)
                    for ini in self.inimigos:
                        if ini.ativo and ini.rect.colliderect(mr):
                            dx, dy = obj["dir"]
                            ini.pos_x += dx * 26.0
                            ini.pos_y += dy * 26.0
                            ini.rect.centerx = round(ini.pos_x)
                            ini.rect.centery = round(ini.pos_y)
                            obj["cooldown"] = 25
                            self.audio.tocar("mola")
                            self.efeitos.criar_efeito_mola(mr.centerx, mr.centery)
                            break

            elif tipo == "lego" and obj.get("ativo", True):
                lr = obj["rect"]
                if self.player.atacando and self.player.hitbox_ataque.colliderect(lr):
                    obj["ativo"] = False
                    self.audio.tocar("quebrar_bloco")
                    self.efeitos.criar_quebra_blocos_lego(lr.centerx, lr.centery)
                    self.efeitos.screenshake.tremer(intensidade=1.5, duracao=4)
                    for ini in self.inimigos:
                        if ini.ativo and math.hypot(ini.rect.centerx - lr.centerx, ini.rect.centery - lr.centery) <= 56.0:
                            ini.tomar_dano(12, (ini.rect.centerx - lr.centerx, ini.rect.centery - lr.centery), self.paredes)
                            self._verificar_morte_inimigo(ini)

            elif tipo in ("runa_gelo", "fliperama_fnaf", "nucleo_stark", "bobina_ingen", "gongo_dojo") and obj.get("ativo", True):
                if obj.get("cooldown", 0) > 0:
                    obj["cooldown"] -= 1
                elif self.player.atacando and self.player.hitbox_ataque.colliderect(obj["rect"]):
                    r_obj = obj["rect"]
                    cx_o, cy_o = float(r_obj.centerx), float(r_obj.centery)
                    obj["cooldown"] = 140
                    mapa_pulso = {
                        "runa_gelo": ((90, 210, 255), 16, 60, "CONGELADO!"),
                        "fliperama_fnaf": ((255, 210, 50), 16, 50, "CURTO-CIRCUITO!"),
                        "nucleo_stark": ((0, 240, 255), 18, 45, "PULSO STARK!"),
                        "bobina_ingen": ((80, 255, 130), 20, 50, "ALTA TENSAO!"),
                        "gongo_dojo": ((255, 215, 0), 18, 55, "ONDA SONICA!"),
                    }
                    cor_p, dano_p, stun_p, txt_p = mapa_pulso.get(tipo, ((0, 230, 255), 16, 45, "IMPACTO!"))
                    self.audio.tocar("critico")
                    self.efeitos.screenshake.tremer(intensidade=3.0, duracao=8)
                    self.efeitos.criar_onda_choque(cx_o, cy_o, raio_max=72.0, velocidade=3.2, largura_anel=2, cor=cor_p)
                    self.efeitos.criar_faíscas_impacto(int(cx_o), int(cy_o), qtd=12, cor_base=cor_p)
                    self.efeitos.adicionar_numero_dano(int(cx_o), int(r_obj.top - 6), 0, cor=cor_p, texto=txt_p)
                    if tipo == "gongo_dojo":
                        self._incrementar_combo()
                    for ini in self.inimigos:
                        if ini.ativo and math.hypot(ini.rect.centerx - cx_o, ini.rect.centery - cy_o) <= 74.0:
                            ini.tomar_dano(dano_p, (ini.rect.centerx - cx_o, ini.rect.centery - cy_o), self.paredes)
                            ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), stun_p)
                            self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, dano_p, cor=cor_p)
                            self._verificar_morte_inimigo(ini)

            elif tipo == "bloco_tnt" and obj.get("ativo", True):
                r_tnt = obj["rect"]
                if obj.get("pavio_timer", 0) > 0:
                    obj["pavio_timer"] -= 1
                    if obj["pavio_timer"] <= 0:
                        obj["ativo"] = False
                        cx_t, cy_t = float(r_tnt.centerx), float(r_tnt.centery)
                        self.audio.tocar("explosao")
                        self.efeitos.criar_explosao_creeper(cx_t, cy_t, raio=52.0)
                        self.efeitos.criar_onda_choque(cx_t, cy_t, raio_max=74.0, velocidade=3.4, largura_anel=3, cor=(255, 90, 40))
                        self.efeitos.screenshake.tremer(intensidade=4.5, duracao=12)
                        for ini in self.inimigos:
                            if ini.ativo and math.hypot(ini.rect.centerx - cx_t, ini.rect.centery - cy_t) <= 76.0:
                                ini.tomar_dano(28, (ini.rect.centerx - cx_t, ini.rect.centery - cy_t), self.paredes)
                                ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), 50)
                                self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, 28, cor=(255, 90, 40), texto="BOOM!")
                                self._verificar_morte_inimigo(ini)
                        for p in self.paredes_destrutiveis[:]:
                            if math.hypot(p.centerx - cx_t, p.centery - cy_t) < 64.0:
                                self.paredes_destrutiveis.remove(p)
                                if p in self.paredes:
                                    self.paredes.remove(p)
                                self.efeitos.criar_estilhacos_bloco(p.x, p.y, p.width, p.height, qtd=8)
                elif self.player.atacando and self.player.hitbox_ataque.colliderect(r_tnt):
                    obj["pavio_timer"] = 35
                    self.audio.tocar("impacto")
                    self.efeitos.adicionar_numero_dano(r_tnt.centerx, r_tnt.top - 6, 0, cor=(255, 80, 80), texto="TNT ATIVADA!")

            elif tipo == "tambor_quimico" and obj.get("ativo", True):
                r_tb = obj["rect"]
                if self.player.atacando and self.player.hitbox_ataque.colliderect(r_tb):
                    obj["ativo"] = False
                    cx_q, cy_q = float(r_tb.centerx), float(r_tb.centery)
                    self.audio.tocar("explosao")
                    self.efeitos.criar_onda_choque(cx_q, cy_q, raio_max=68.0, velocidade=3.0, largura_anel=2, cor=(255, 130, 195))
                    self.efeitos.criar_faíscas_impacto(int(cx_q), int(cy_q), qtd=14, cor_base=(255, 130, 195))
                    self.efeitos.screenshake.tremer(intensidade=3.2, duracao=9)
                    for ini in self.inimigos:
                        if ini.ativo and math.hypot(ini.rect.centerx - cx_q, ini.rect.centery - cy_q) <= 72.0:
                            ini.tomar_dano(20, (ini.rect.centerx - cx_q, ini.rect.centery - cy_q), self.paredes)
                            ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), 50)
                            self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, 20, cor=(255, 130, 195), texto="CAUSTICO!")
                            self._verificar_morte_inimigo(ini)

            elif tipo == "armadilha_urso" and obj.get("ativo", True):
                if obj.get("cooldown", 0) > 0:
                    obj["cooldown"] -= 1
                else:
                    r_arm = obj["rect"].inflate(6, 6)
                    for ini in self.inimigos:
                        if ini.ativo and r_arm.colliderect(ini.rect):
                            ini.tomar_dano(22, (0.0, 0.0), self.paredes)
                            ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), 65)
                            obj["cooldown"] = 150
                            self.audio.tocar("critico")
                            self.efeitos.criar_faíscas_impacto(r_arm.centerx, r_arm.centery, qtd=8, cor_base=(255, 70, 70))
                            self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, 22, cor=(255, 70, 70), texto="PRESO!")
                            self._verificar_morte_inimigo(ini)
                            break

            elif tipo == "capsula_sanctum" and obj.get("ativo", True):
                r_cap = obj["rect"]
                coletou = self.player.rect.colliderect(r_cap) or (self.player.atacando and self.player.hitbox_ataque.colliderect(r_cap))
                if coletou:
                    obj["ativo"] = False
                    self.player.vida = min(self.player.vida_max, self.player.vida + 20)
                    self.player.boost_vel_timer = max(getattr(self.player, "boost_vel_timer", 0), 240)
                    self.player.dash_cooldown = 0
                    self.audio.tocar("bonus")
                    cx_c, cy_c = float(r_cap.centerx), float(r_cap.centery)
                    self.efeitos.criar_onda_choque(cx_c, cy_c, raio_max=76.0, velocidade=3.2, largura_anel=2, cor=(255, 200, 50))
                    self.efeitos.criar_faíscas_impacto(int(cx_c), int(cy_c), qtd=14, cor_base=(255, 215, 0))
                    self.efeitos.adicionar_numero_dano(
                        self.player.rect.centerx,
                        self.player.rect.top - 10,
                        0,
                        cor=(255, 220, 60),
                        texto="SUPRIMENTO DO SANCTUM!",
                    )
                    for ini in self.inimigos:
                        if ini.ativo and math.hypot(ini.rect.centerx - cx_c, ini.rect.centery - cy_c) <= 78.0:
                            ini.tomar_dano(16, (ini.rect.centerx - cx_c, ini.rect.centery - cy_c), self.paredes)
                            ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), 40)
                            self._verificar_morte_inimigo(ini)

        self._atualizar_eventos_arena()

    def _atualizar_eventos_arena(self) -> None:
        """Atualiza o timer do evento dimensional de arena e as zonas de anomalia tática (CCGS /team-level)."""
        if getattr(self, "evento_arena_timer", 0) > 0:
            self.evento_arena_timer -= 1
            if self.evento_arena_timer % 110 == 0 and len(self.zonas_anomalia) < 2 and self.evento_arena_ativo:
                zx = float(random.randint(150, 490))
                zy = float(random.randint(110, 270))
                zx, zy = self._encontrar_posicao_livre(zx, zy, 24, 24)
                self.zonas_anomalia.append(
                    {
                        "x": zx,
                        "y": zy,
                        "raio": 32.0,
                        "timer": 45,
                        "timer_max": 45,
                        "cor": self.evento_arena_ativo.get("cor", (0, 235, 255)),
                        "dano": int(self.evento_arena_ativo.get("dano_zona", 18)),
                    }
                )
            if self.evento_arena_timer <= 0:
                self.evento_arena_ativo = None

        if not getattr(self, "zonas_anomalia", None):
            return

        restantes: list[dict] = []
        for z in self.zonas_anomalia:
            z["timer"] = int(z.get("timer", 0)) - 1
            if z["timer"] <= 0:
                zx, zy = float(z["x"]), float(z["y"])
                raio_z = float(z.get("raio", 32.0))
                cor_z = tuple(z.get("cor", (0, 235, 255)))
                dano_z = int(z.get("dano", 18))
                self.audio.tocar("fenda")
                self.efeitos.criar_onda_choque(zx, zy, raio_max=raio_z + 10.0, velocidade=3.0, largura_anel=2, cor=cor_z)
                self.efeitos.criar_faíscas_impacto(int(zx), int(zy), qtd=10, cor_base=cor_z)
                for ini in self.inimigos:
                    if ini.ativo and math.hypot(ini.rect.centerx - zx, ini.rect.centery - zy) <= raio_z + 16.0:
                        ini.tomar_dano(dano_z, (ini.rect.centerx - zx, ini.rect.centery - zy), self.paredes)
                        ini.tempo_hit = max(getattr(ini, "tempo_hit", 0), 35)
                        self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, dano_z, cor=cor_z)
                        self._verificar_morte_inimigo(ini)
            else:
                restantes.append(z)
        self.zonas_anomalia = restantes

    def _obter_sombra_retangulo(self, w: int, h: int, alpha: int = 85) -> pygame.Surface:
        """Retorna superfície retangular translúcida em cache para sombra 2.5D de obstáculos."""
        chave = (max(4, int(w)), max(4, int(h)), max(10, min(255, int(alpha))))
        cache = getattr(self, "_cache_sombra_parede", None)
        if cache is None:
            cache = {}
            self._cache_sombra_parede = cache
        surf = cache.get(chave)
        if surf is None:
            if len(cache) >= 128:
                cache.clear()
            surf = pygame.Surface((chave[0], chave[1]), pygame.SRCALPHA)
            surf.fill((0, 0, 0, chave[2]))
            cache[chave] = surf
        return surf

    def _obter_ambient_occlusion_arena(self) -> pygame.Surface:
        """Gera e cacheia faixas suaves de Ambient Occlusion nas bordas internas da arena (640x360)."""
        surf = getattr(self, "_surf_ao_arena", None)
        if surf is None:
            surf = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA), pygame.SRCALPHA)
            # Tira superior (y=32..42), inferior (y=334..344), esquerda (x=16..26) e direita (x=614..624)
            for passo in range(10):
                alfa = max(4, 48 - passo * 4)
                pygame.draw.line(surf, (0, 0, 0, alfa), (16, 32 + passo), (623, 32 + passo), 1)
                pygame.draw.line(surf, (0, 0, 0, alfa), (16, 343 - passo), (623, 343 - passo), 1)
                pygame.draw.line(surf, (0, 0, 0, alfa), (16 + passo, 32), (16 + passo, 343), 1)
                pygame.draw.line(surf, (0, 0, 0, alfa), (623 - passo, 32), (623 - passo, 343), 1)
            self._surf_ao_arena = surf
        return surf

    def _desenhar_inimigo_ou_boss_morte(self, ini: Enemy) -> None:
        """Desenha um inimigo ativo ou a coreografia glitch/raio da morte do chefe final."""
        if ini == self.chefe and self.morte_chefe_iniciada:
            if self.timer_morte_chefe > 50:
                frame_g = (self.timer_morte_chefe // 3) % 3
                if frame_g == 1:
                    silhueta = pygame.Surface(ini.rect.size, pygame.SRCALPHA)
                    silhueta.fill((255, 255, 255, 240))
                    self.tela_virtual.blit(silhueta, ini.rect)
                elif frame_g == 2 and self.player.sprite:
                    q_fogell = self.player.animador.obter_quadro_atual()
                    self.tela_virtual.blit(q_fogell, ini.rect)
                else:
                    ini.desenhar(self.tela_virtual)
                cx, cy = ini.rect.centerx, ini.rect.centery
                for _ in range(3):
                    ang = random.uniform(0, 2 * math.pi)
                    comp = random.randint(8, 20)
                    ex = cx + int(math.cos(ang) * comp)
                    ey = cy + int(math.sin(ang) * comp)
                    cor_raio = random.choice([(0, 240, 255), (255, 60, 180), (255, 255, 255)])
                    pygame.draw.line(self.tela_virtual, cor_raio, (cx, cy), (ex, ey), 1)
        else:
            ini.desenhar(self.tela_virtual)

    def _desenhar_objetos_arena(self) -> None:
        """Renderiza os objetos interativos das 11 arenas e os telegraphs de anomalia na tela virtual."""
        # 1. Zonas de Telegraph das Anomalias Dimensionais (zero alocação de Surface por frame)
        for z in getattr(self, "zonas_anomalia", []):
            zx, zy = int(z["x"]), int(z["y"])
            raio_z = max(8, int(z.get("raio", 32)))
            cor_z = tuple(z.get("cor", (0, 235, 255)))
            t_rest = max(0, int(z.get("timer", 1)))
            t_max = max(1, int(z.get("timer_max", 45)))
            prog = 1.0 - (t_rest / t_max)
            efeitos.desenhar_halo_luz(self.tela_virtual, zx, zy, raio_z, cor_z[:3], alpha_max=40)
            pygame.draw.circle(self.tela_virtual, cor_z[:3], (zx, zy), raio_z, 1)
            r_interno = max(2, int(raio_z * prog))
            pygame.draw.circle(self.tela_virtual, cor_z[:3], (zx, zy), r_interno, 1)
            pygame.draw.line(self.tela_virtual, cor_z[:3], (zx - 6, zy), (zx + 6, zy), 1)
            pygame.draw.line(self.tela_virtual, cor_z[:3], (zx, zy - 6), (zx, zy + 6), 1)

        # 2. Objetos Interativos Táticos por Dimensão
        for obj in self.objetos_arena:
            tipo = obj.get("tipo")
            if tipo == "tijolo" and obj.get("ativo", True):
                rx, ry = round(obj["x"]), round(obj["y"])
                pygame.draw.rect(self.tela_virtual, (18, 14, 20), (rx - 6, ry - 4, 12, 8))
                pygame.draw.rect(self.tela_virtual, (180, 75, 45), (rx - 5, ry - 3, 10, 6))
                pygame.draw.rect(self.tela_virtual, (220, 110, 70), (rx - 4, ry - 2, 4, 2))
            elif tipo == "mola":
                mr = obj["rect"]
                pygame.draw.rect(self.tela_virtual, (30, 30, 40), mr.inflate(2, 2))
                pygame.draw.rect(self.tela_virtual, (230, 40, 40), mr)
                pygame.draw.rect(self.tela_virtual, (255, 220, 40), (mr.x + 3, mr.y + 3, mr.width - 6, mr.height - 6))
                pygame.draw.circle(self.tela_virtual, (255, 255, 255), mr.center, 3)
            elif tipo == "lego" and obj.get("ativo", True):
                lr = obj["rect"]
                cor = obj.get("cor", (220, 40, 40))
                pygame.draw.rect(self.tela_virtual, (20, 20, 25), lr.inflate(2, 2))
                pygame.draw.rect(self.tela_virtual, cor, lr)
                pino_cor = (min(255, cor[0] + 45), min(255, cor[1] + 45), min(255, cor[2] + 45))
                pygame.draw.circle(self.tela_virtual, pino_cor, (lr.x + 6, lr.y + 6), 3)
                pygame.draw.circle(self.tela_virtual, pino_cor, (lr.right - 6, lr.y + 6), 3)
                pygame.draw.circle(self.tela_virtual, pino_cor, (lr.x + 6, lr.bottom - 6), 3)
                pygame.draw.circle(self.tela_virtual, pino_cor, (lr.right - 6, lr.bottom - 6), 3)
            elif tipo == "runa_gelo" and obj.get("ativo", True):
                rr = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_r = (70, 110, 140) if cd > 0 else (90, 220, 255)
                if cd == 0:
                    efeitos.desenhar_halo_luz(self.tela_virtual, rr.centerx, rr.centery, 18, (90, 220, 255), alpha_max=45)
                pygame.draw.rect(self.tela_virtual, (24, 34, 48), rr, border_radius=3)
                pygame.draw.rect(self.tela_virtual, cor_r, rr, 1, border_radius=3)
                pygame.draw.polygon(self.tela_virtual, cor_r, [(rr.centerx, rr.y + 3), (rr.right - 4, rr.centery), (rr.centerx, rr.bottom - 3), (rr.x + 4, rr.centery)], 1)
            elif tipo == "bloco_tnt" and obj.get("ativo", True):
                tr = obj["rect"]
                pavio = obj.get("pavio_timer", 0)
                piscar = pavio > 0 and (pavio // 3) % 2 == 1
                cor_tnt = (255, 255, 255) if piscar else (215, 45, 35)
                pygame.draw.rect(self.tela_virtual, cor_tnt, tr, border_radius=2)
                pygame.draw.rect(self.tela_virtual, (240, 240, 245), (tr.x + 1, tr.centery - 4, tr.width - 2, 8))
                pygame.draw.rect(self.tela_virtual, (25, 15, 15), tr, 1, border_radius=2)
            elif tipo == "fliperama_fnaf" and obj.get("ativo", True):
                fr = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_tela = (60, 70, 90) if cd > 0 else ((255, 220, 60) if (self.tick_contador // 6) % 2 == 0 else (0, 230, 255))
                if cd == 0:
                    efeitos.desenhar_halo_luz(self.tela_virtual, fr.centerx, fr.centery, 18, (0, 230, 255), alpha_max=45)
                pygame.draw.rect(self.tela_virtual, (38, 24, 58), fr, border_radius=2)
                pygame.draw.rect(self.tela_virtual, cor_tela, (fr.x + 3, fr.y + 4, fr.width - 6, 9))
                pygame.draw.rect(self.tela_virtual, (180, 90, 240), fr, 1, border_radius=2)
            elif tipo == "nucleo_stark" and obj.get("ativo", True):
                nr = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_arc = (60, 100, 120) if cd > 0 else (0, 240, 255)
                if cd == 0:
                    efeitos.desenhar_halo_luz(self.tela_virtual, nr.centerx, nr.centery, 20, (0, 240, 255), alpha_max=55)
                pygame.draw.circle(self.tela_virtual, (20, 32, 48), nr.center, 10)
                pygame.draw.circle(self.tela_virtual, cor_arc, nr.center, 8, 2)
                pygame.draw.circle(self.tela_virtual, (220, 255, 255) if cd == 0 else cor_arc, nr.center, 4)
            elif tipo == "armadilha_urso" and obj.get("ativo", True):
                ar = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_m = (75, 80, 90) if cd > 0 else (165, 175, 190)
                pygame.draw.ellipse(self.tela_virtual, (25, 28, 34), ar)
                pygame.draw.ellipse(self.tela_virtual, cor_m, ar, 2)
                if cd == 0:
                    pygame.draw.circle(self.tela_virtual, (235, 55, 55), ar.center, 2)
            elif tipo == "tambor_quimico" and obj.get("ativo", True):
                qr = obj["rect"]
                pygame.draw.rect(self.tela_virtual, (55, 42, 62), qr, border_radius=3)
                pygame.draw.rect(self.tela_virtual, (255, 125, 190), (qr.x + 2, qr.y + 6, qr.width - 4, 8))
                pygame.draw.rect(self.tela_virtual, (255, 190, 225), qr, 1, border_radius=3)
            elif tipo == "bobina_ingen" and obj.get("ativo", True):
                br = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_b = (70, 95, 80) if cd > 0 else (85, 250, 135)
                if cd == 0:
                    efeitos.desenhar_halo_luz(self.tela_virtual, br.centerx, br.centery, 18, (85, 250, 135), alpha_max=45)
                pygame.draw.rect(self.tela_virtual, (28, 38, 46), br, border_radius=2)
                pygame.draw.rect(self.tela_virtual, cor_b, br, 1, border_radius=2)
                pygame.draw.circle(self.tela_virtual, (255, 220, 40) if cd == 0 else cor_b, (br.centerx, br.y + 5), 4)
            elif tipo == "gongo_dojo" and obj.get("ativo", True):
                gr = obj["rect"]
                cd = obj.get("cooldown", 0)
                cor_g = (130, 105, 45) if cd > 0 else (255, 215, 35)
                pygame.draw.rect(self.tela_virtual, (95, 30, 25), (gr.x, gr.y, gr.width, 4))
                pygame.draw.circle(self.tela_virtual, cor_g, (gr.centerx, gr.centery + 2), 9)
                pygame.draw.circle(self.tela_virtual, (255, 245, 170), (gr.centerx, gr.centery + 2), 4)
            elif tipo == "capsula_sanctum" and obj.get("ativo", True):
                cr = obj["rect"]
                pulso = 2 if (self.tick_contador // 8) % 2 == 0 else 0
                efeitos.desenhar_halo_luz(self.tela_virtual, cr.centerx, cr.centery, 20, (255, 195, 50), alpha_max=55)
                pygame.draw.circle(self.tela_virtual, (255, 150, 30), cr.center, 10 + pulso, 1)
                pygame.draw.circle(self.tela_virtual, (35, 24, 52), cr.center, 8)
                pygame.draw.circle(self.tela_virtual, (255, 220, 65), cr.center, 8, 2)
                pygame.draw.circle(self.tela_virtual, (0, 240, 255), cr.center, 3)

    def _atualizar_gimmicks(self, dt: float = 0.016) -> None:
        """Atualiza a física, gatilhos e colisões dos gimmicks polimórficos da arena."""
        gimmicks = getattr(self, "gimmicks_arena", None)
        if not gimmicks:
            return

        jogador = getattr(self, "player", None)
        inimigos = getattr(self, "inimigos", [])
        paredes = getattr(self, "paredes", [])
        efeitos = getattr(self, "efeitos", None)
        audio = getattr(self, "audio", None)

        for g in gimmicks:
            g.atualizar(dt, jogador=jogador, inimigos=inimigos, paredes=paredes, efeitos=efeitos, audio=audio)
            if jogador and hasattr(jogador, "rect") and g.rect.colliderect(jogador.rect):
                g.ao_colidir_jogador(jogador, efeitos=efeitos, audio=audio)
            if jogador and getattr(jogador, "atacando", False) and hasattr(jogador, "hitbox_ataque") and jogador.hitbox_ataque:
                if g.rect.colliderect(jogador.hitbox_ataque):
                    if not hasattr(jogador, "registrar_acerto") or jogador.registrar_acerto(g):
                        v_dir = getattr(jogador, "olhando_direcao", getattr(jogador, "direcao", (1.0, 0.0)))
                        dano_atk = getattr(jogador, "ataque", getattr(jogador, "dano", 15))
                        g.ao_atingir(dano=dano_atk, vetor=v_dir, jogador=jogador, efeitos=efeitos, audio=audio)

        # Projéteis de mascotes também interagem com os gimmicks
        for proj in getattr(self, "projeteis_mascotes", []):
            if getattr(proj, "ativo", False):
                if self.processar_impacto_projetil_gimmick(proj.x, proj.y, dano=getattr(proj, "dano", 10), vetor=(getattr(proj, "vx", 0.0), getattr(proj, "vy", 0.0))):
                    proj.ativo = False

    def _desenhar_gimmicks(self) -> None:
        """Renderiza os gimmicks polimórficos ativos na tela virtual."""
        gimmicks = getattr(self, "gimmicks_arena", None)
        if not gimmicks:
            return
        surf = getattr(self, "tela_virtual", None) or getattr(self, "tela", None)
        if not surf:
            return
        tick = getattr(self, "tick_contador", 0)
        for g in gimmicks:
            g.desenhar(surf, tick)

    def processar_impacto_projetil_gimmick(self, x: float, y: float, dano: int = 10, vetor: tuple[float, float] = (0.0, 0.0)) -> bool:
        """Processa impacto de projéteis ou golpes contra os gimmicks da arena."""
        gimmicks = getattr(self, "gimmicks_arena", None)
        if not gimmicks:
            return False
        pt = (round(x), round(y))
        for g in gimmicks:
            if g.rect.collidepoint(pt):
                return g.ao_atingir(dano=dano, vetor=vetor, jogador=getattr(self, "player", None), efeitos=getattr(self, "efeitos", None), audio=getattr(self, "audio", None))
        return False

    def _iniciar_morte_boss(self, inimigo: Enemy) -> None:
        """Inicia a sequência épica de K.O. e colapso dimensional do Shadow McLovin."""
        self.morte_chefe_iniciada = True
        self.timer_morte_chefe = 150  # 2.5s a 60 FPS
        inimigo.ativo = True  # Mantém ativo em cena para o glitch e tremor
        self.projeteis_inimigos.clear()
        self.projeteis_mascotes.clear()
        # Dissipa clones sombrios restantes imediatamente com a queda do chefe
        for outro in self.inimigos:
            if outro != inimigo and outro.ativo:
                outro.ativo = False
                outro.dissipado = True
                self.efeitos.criar_dissipacao_inimigo(outro.rect.centerx, outro.rect.centery, tipo=outro.tipo)
        self.audio.parar_bgm()
        self.audio.tocar("boss_ko")
        self.efeitos.disparar_flash_ko(255.0)
        self.efeitos.screenshake.tremer(intensidade=5.5, duracao=18)
        self.disparar_rumble(0.9, 1.0, 350)
        self.player.timer_rosto_anim = 180  # Rosto triunfante Smirk no HUD
        self.fake_id_drop_pos = (float(inimigo.rect.centerx), float(inimigo.rect.centery))
        self.fake_id_drop_y = float(inimigo.rect.centery - 8)
        self.fake_id_drop_vy = -2.4

    def _atualizar_morte_chefe(self) -> None:
        """Executa a coreografia de desestabilização, shockwaves e colapso do chefe."""
        if not self.chefe:
            self.morte_chefe_iniciada = False
            return

        self.timer_morte_chefe -= 1

        # 1. Fase de Instabilidade Cósmica & Glitch (frames 150 a 51)
        if self.timer_morte_chefe > 50:
            # Shadow McLovin treme violentamente no lugar
            self.chefe.rect.centerx = round(self.fake_id_drop_pos[0] + random.randint(-2, 2))
            self.chefe.rect.centery = round(self.fake_id_drop_pos[1] + random.randint(-1, 1))

            # Centelhas cósmicas e mini-explosões contínuas pelo corpo
            if self.timer_morte_chefe % 6 == 0:
                self.efeitos.criar_faíscas_impacto(
                    self.chefe.rect.centerx + random.randint(-8, 8),
                    self.chefe.rect.centery + random.randint(-10, 10),
                    qtd=5,
                    cor_base=random.choice([(255, 50, 130), (160, 40, 240), (0, 240, 255)]),
                )
                self.audio.tocar("boss_colapso")
                self.efeitos.screenshake.tremer(intensidade=2.2, duracao=5)

        # 2. Momento do Colapso & Onda de Choque 360° (frame 50)
        elif self.timer_morte_chefe == 50:
            cx, cy = self.chefe.rect.centerx, self.chefe.rect.centery
            # Onda de choque expansiva circular dupla 360°
            self.efeitos.criar_onda_choque(cx, cy, raio_max=105.0, velocidade=3.2, largura_anel=3, cor=(0, 240, 255))
            self.efeitos.criar_onda_choque(cx, cy, raio_max=75.0, velocidade=2.4, largura_anel=2, cor=(255, 60, 180))
            # Explosão cósmica de dissipação 8-bit
            self.efeitos.criar_dissipacao_inimigo(cx, cy, tipo="shadow_mclovin")
            self.audio.tocar("fenda")
            self.audio.tocar("boss_ko")
            self.efeitos.disparar_flash_ko(210.0)
            self.efeitos.screenshake.tremer(intensidade=6.0, duracao=20)
            self.disparar_rumble(1.0, 1.0, 400)
            # Oculta o corpo do Shadow McLovin (já desintegrado)
            self.chefe.rect.x = -999

        # 3. Fase pós-explosão (frames 49 a 0): Fake ID dourado caindo e brilhando
        else:
            if self.fake_id_drop_y < self.fake_id_drop_pos[1] + 8:
                self.fake_id_drop_y += self.fake_id_drop_vy
                self.fake_id_drop_vy += 0.12
            if self.timer_morte_chefe % 7 == 0:
                self.efeitos.criar_faíscas_impacto(
                    self.fake_id_drop_pos[0] + random.randint(-4, 4),
                    self.fake_id_drop_y,
                    qtd=3,
                    cor_base=(255, 230, 80),
                )

        # 4. Conclusão e transição para vitória e cena final
        if self.timer_morte_chefe <= 0:
            self.morte_chefe_iniciada = False
            self.chefe.ativo = False
            self.chefe.dissipado = True
            self.inimigos_derrotados_fase = sum(1 for i in self.inimigos if not i.ativo)
            self._concluir_vitoria_fase11()

    def _concluir_vitoria_fase11(self) -> None:
        """Conclui a vitória na Fase 11, registra ranks/save e transiciona para a cena final."""
        self.efeitos.resetar_hitstop()
        self.fenda.iniciar()
        if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
            self.audio.parar_dublagem()
        self.audio.parar_ambience()
        self.audio.tocar_bgm("vitoria", loop=False)
        self.conquistas.desbloquear("mclovin_supremo")
        if self.dano_sofrido_fase_atual == 0:
            self.conquistas.desbloquear("esquiva_havaiana")
        ini_derrotados = sum(1 for i in self.inimigos if not i.ativo)
        self.dados_rank_atual = rankings.calcular_rank(
            11,
            self.tempo_fase_decorrido,
            self.dano_sofrido_fase_atual,
            ini_derrotados,
            len(self.inimigos),
        )
        cumprido_11, desafio_11 = self._avaliar_desafio_estilo()
        self.desafio_estilo_cumprido = cumprido_11
        if cumprido_11 and isinstance(self.dados_rank_atual, dict) and isinstance(desafio_11, dict):
            self.dados_rank_atual["pontos"] = int(self.dados_rank_atual.get("pontos", 0)) + int(desafio_11.get("bonus_pts", 0))
            self.dados_rank_atual["desafio_estilo_cumprido"] = True
        self.historico_ranks_run[11] = self.dados_rank_atual
        if self.fase_atual not in self.fases_concluidas:
            self.fases_concluidas.add(self.fase_atual)
            self.audio.tocar("fragmento")
            if save.salvar_progresso(
                11,
                self.fases_concluidas,
                self.player,
                self.obter_configuracoes(),
                conquistas=self.conquistas.obter_desbloqueadas(),
                ranks=self._obter_ranks_para_salvar(),
            ):
                self.tem_save = True
                self.dados_save = save.carregar_progresso()
        else:
            save.registrar_rank_fase(11, self.dados_rank_atual)

        pts_fase11 = self.dados_rank_atual.get("pontos", 0) if self.dados_rank_atual else 0
        turbo_ativo = bool(getattr(self, "extras_mclovin", {}).get("turbo", False))
        if self.speedrun_ativo and not turbo_ativo and save.eh_novo_recorde_arcade(11, pts_fase11):
            self.arcade_iniciais = ["A", "A", "A"]
            self.arcade_cursor_pos = 0
            self.arcade_dados_pendentes = {
                "fase": 11,
                "pontos": pts_fase11,
                "tempo": self.dados_rank_atual.get("tempo_formatado", "--:--") if self.dados_rank_atual else "--:--",
                "rank": self.dados_rank_atual.get("rank", "C") if self.dados_rank_atual else "C",
            }
            self.estado = ESTADO_INICIAIS_ARCADE
        else:
            self.estado = ESTADO_VITORIA

    def _concluir_transicao_vitoria_fase(self) -> None:
        """Conclui a transição para ESTADO_VITORIA (ou portal/arcade) após o poser de vitória."""
        self.vitoria_anim_timer = 0
        self.vitoria_anim_pendente = False
        pts_fase = self.dados_rank_atual.get("pontos", 0) if self.dados_rank_atual else 0
        self.audio.parar_bgm()
        self.audio.parar_ambience()
        self.audio.tocar("som_vitoria")
        turbo_ativo = bool(getattr(self, "extras_mclovin", {}).get("turbo", False))
        if self.fase_atual == 0:
            self.iniciar_video_intro()
        elif self.speedrun_ativo and not turbo_ativo and save.eh_novo_recorde_arcade(self.fase_atual, pts_fase):
            self.arcade_iniciais = ["A", "A", "A"]
            self.arcade_cursor_pos = 0
            self.arcade_dados_pendentes = {
                "fase": self.fase_atual,
                "pontos": pts_fase,
                "tempo": self.dados_rank_atual.get("tempo_formatado", "--:--") if self.dados_rank_atual else "--:--",
                "rank": self.dados_rank_atual.get("rank", "C") if self.dados_rank_atual else "C",
            }
            self.estado = ESTADO_INICIAIS_ARCADE
        else:
            self.estado = ESTADO_VITORIA

    def _verificar_morte_inimigo(self, inimigo: Enemy) -> None:
        """Verifica se o inimigo morreu e aciona efeito de dissipação exatamente uma vez."""
        if (inimigo.vida <= 0 or not inimigo.ativo) and not getattr(inimigo, "dissipado", False):
            # Se for o confronto de chefe na Fase 11, intercepta para sequência dramática de K.O.!
            if inimigo == self.chefe and self.fase_atual == 11:
                if inimigo.ativo and not self.morte_chefe_iniciada and self.timer_morte_chefe <= 0:
                    self._iniciar_morte_boss(inimigo)
                    return
                elif not inimigo.ativo and not self.morte_chefe_iniciada:
                    self._concluir_vitoria_fase11()
                    return

            inimigo.dissipado = True
            self.inimigos_derrotados_fase += 1
            self.audio.tocar("inimigo_derrotado")
            self.efeitos.criar_dissipacao_inimigo(
                inimigo.rect.centerx,
                inimigo.rect.centery,
                tipo=inimigo.tipo,
                w=inimigo.rect.width,
                h=inimigo.rect.height,
            )

            # Finisher Impact: Slow-Motion cinemático ao abater o último inimigo vivo da horda (fases 1 a 10)
            if 1 <= self.fase_atual <= 10 and not getattr(self, "modo_maratona", False):
                vivos_horda = [
                    i for i in self.inimigos
                    if i != inimigo and i.ativo and i.vida > 0 and not getattr(i, "dissipado", False)
                ]
                if len(vivos_horda) == 0 and len(self.inimigos_pendentes_horda) == 0:
                    eh_ultima_horda = (
                        self.horda_atual >= self.total_hordas
                        or self.inimigos_derrotados_fase >= self.total_inimigos_fase
                    )
                    self.slowmo_timer = self.slowmo_max_timer
                    self.slowmo_cor = (0, 240, 255) if eh_ultima_horda else (255, 215, 40)
                    self.slowmo_texto = "DIMENSAO LIMPA!" if eh_ultima_horda else f"HORDA {self.horda_atual} FINALIZADA!"
                    self.audio.tocar_kill_blow(
                        "dimensao" if eh_ultima_horda else "horda",
                        slowmo_timer=self.slowmo_max_timer / 60.0,
                    )
                    self.micro_zoom_timer = self.slowmo_max_timer
                    self.micro_zoom_fator = 1.06
                    cx_f, cy_f = float(inimigo.rect.centerx), float(inimigo.rect.centery)
                    self.efeitos.criar_onda_choque(
                        cx_f,
                        cy_f,
                        raio_max=68.0 if eh_ultima_horda else 48.0,
                        velocidade=2.8,
                        largura_anel=2,
                        cor=self.slowmo_cor,
                    )
                    self.efeitos.criar_faíscas_impacto(
                        cx_f,
                        cy_f,
                        qtd=18 if eh_ultima_horda else 12,
                        cor_base=self.slowmo_cor,
                    )
                    self.efeitos.adicionar_numero_dano(
                        cx_f,
                        max(28.0, cy_f - 10.0),
                        0,
                        cor=self.slowmo_cor,
                        texto="CLEAR!" if eh_ultima_horda else "FINISH!",
                    )
                    self.efeitos.screenshake.tremer(intensidade=4.2 if eh_ultima_horda else 3.2, duracao=10)

            # Drops em tempo real (Opção 2): 24% de chance de loot retrô ao abater inimigos comuns
            if self.fase_atual <= 11 and random.random() < 0.35:
                r_drop = random.random()
                if r_drop < 0.50:
                    tipo_drop = "cerveja"       # 50% chance: Cerveja (+15 HP)
                elif r_drop < 0.80:
                    tipo_drop = "energetico"    # 30% chance: Energético (+30% velocidade)
                else:
                    tipo_drop = "escudo"        # 20% chance: Distintivo Havaiano (Escudo 1 hit)
                self.efeitos.criar_drop(inimigo.rect.centerx, inimigo.rect.centery, tipo_drop)

            # Espólio garantido ao abater o Campeão Alfa da Horda 3 (+20 HP, +35% Supremo, +500 PTS)
            if getattr(inimigo, "eh_campeao_alfa", False) and not getattr(inimigo, "recompensa_campeao_entregue", False):
                inimigo.recompensa_campeao_entregue = True
                self.player.curar(20)
                self.player.ganhar_energia_supremo(35.0)
                self.pontos_total_campanha += 500
                self.efeitos.adicionar_numero_dano(
                    inimigo.rect.centerx,
                    max(20.0, inimigo.rect.centery - 16.0),
                    0,
                    cor=(255, 215, 40),
                    texto="CAMPEAO DERROTADO! +20 HP",
                )

            # Fase 11: Ao abater um clone sombrio, se todos os clones morrerem, quebra a Barreira do Boss!
            if self.fase_atual == 11 and inimigo != self.chefe and self.chefe and self.chefe.ativo:
                clones_vivos = [
                    i for i in self.inimigos
                    if i != self.chefe and i.ativo and not getattr(i, "dissipado", False)
                ]
                if len(clones_vivos) == 0 and getattr(self.chefe, "escudo_boss_ativo", False):
                    self.chefe.escudo_boss_ativo = False
                    self.chefe.timer_enfraquecido = 300  # 5 segundos a 60 FPS
                    self.audio.tocar("critico")
                    self.efeitos.screenshake.tremer(intensidade=5.0, duracao=12)
                    self.efeitos.criar_faíscas_impacto(
                        self.chefe.rect.centerx,
                        self.chefe.rect.centery,
                        qtd=22,
                        cor_base=(220, 110, 255),
                    )

            # Se derrotou todos os 15 inimigos nas fases 1 a 10, quebra a barreira protetora do fragmento!
            if self.fase_atual <= 10 and self.inimigos_derrotados_fase >= self.total_inimigos_fase:
                if self.fragmento_bloqueado:
                    self.fragmento_bloqueado = False
                    self.audio.tocar("coletar_item")
                    self.efeitos.screenshake.tremer(intensidade=3.0, duracao=8)
                    self.efeitos.criar_faíscas_impacto(
                        self.fragmento_rect.centerx,
                        self.fragmento_rect.centery,
                        qtd=12,
                        cor_base=(0, 230, 255),
                    )

    def atualizar(self) -> None:
        self.tick_contador += 1

        if hasattr(self, "audio") and hasattr(self.audio, "atualizar"):
            self.audio.atualizar(self.ultimo_dt)

        # Sidechain Ducking de áudio (skill audio-design):
        # Atenua a BGM durante Codec, balão de fala, slowmo, dublagem ou Cena Final
        em_cena_final = self.estado == ESTADO_CENA_FINAL
        voz_dublagem = bool(
            hasattr(self, "audio")
            and hasattr(self.audio, "dublagem_ativa")
            and self.audio.dublagem_ativa()
        )
        precisa_duck = (
            em_cena_final
            or voz_dublagem
            or bool(getattr(self, "gerenciador_codec", None) and self.gerenciador_codec.ativo)
            or bool(getattr(self, "balao_mclovin_timer", 0) > 0)
            or bool(getattr(self, "slowmo_timer", 0) > 0)
            or bool(hasattr(self, "audio") and getattr(self.audio, "slowmo_duck_timer", 0.0) > 0.0)
        )
        if hasattr(self, "audio") and hasattr(self.audio, "duck_bgm"):
            if precisa_duck:
                fator_duck = 0.16 if (em_cena_final or voz_dublagem) else 0.60
                if (
                    not getattr(self.audio, "ducking_ativo", False)
                    or abs(getattr(self.audio, "ducking_fator", 1.0) - fator_duck) > 1e-6
                ):
                    self.audio.duck_bgm(True, fator_duck)
            elif getattr(self.audio, "ducking_ativo", False):
                self.audio.duck_bgm(False)

        # Decaimento do toast do Modo Apresentação
        if getattr(self, "timer_toast_apresentacao", 0) > 0:
            self.timer_toast_apresentacao -= 1

        # Salvaguarda do Modo Apresentação (God Mode ativo) ou Attract Mode
        if (getattr(self, "modo_apresentacao_ativo", False) and getattr(self, "god_mode", False)) or getattr(self, "attract_mode_ativo", False):
            if hasattr(self, "player") and self.player:
                if self.player.vida < self.player.vida_max * 0.7:
                    self.player.vida = self.player.vida_max
                self.player.dash_cooldown = max(0, self.player.dash_cooldown - 1) if getattr(self, "attract_mode_ativo", False) else 0

        # Controle de ociosidade no Menu Principal para disparo do Attract Mode (20s)
        if self.estado == ESTADO_MENU and not getattr(self, "attract_mode_ativo", False):
            self.menu_idle_timer += 1
            if self.menu_idle_timer >= self.menu_idle_limite:
                self.iniciar_attract_mode()
                return

        if self.estado == ESTADO_ABERTURA:
            self.abertura_timer += 1
            nova_etapa = min(2, self.abertura_timer // 150)
            if nova_etapa != self.abertura_etapa:
                self.abertura_etapa = nova_etapa
                som = "combo_milestone" if nova_etapa == 2 else "fenda"
                self.audio.tocar(som)
            if self.abertura_timer >= self.abertura_duracao_total:
                self.encerrar_abertura_pre_menu()
            return

        if self.estado == ESTADO_INTRO:
            limite_frames = 144 if self.intro_quadro == 0 else 192
            self.video_intro_subframe += 24.0 / 60.0
            self.video_intro_frame = int(self.video_intro_subframe) + 1
            if self.video_intro_frame > limite_frames:
                self.audio.parar_bgm()
                self.intro_quadro += 1
                self.video_intro_frame = 1
                self.video_intro_subframe = 0.0
                if self.intro_quadro < 4:
                    self.audio.tocar_arquivo_som(f"assets/sounds/intro_ato_{self.intro_quadro + 1}.ogg")
                    loc_intro = "Dr. Estranho" if self.intro_quadro in (1, 3) else "Narrador"
                    self.audio.tocar_voz_dialogo(loc_intro)
                else:
                    self.iniciar_transicao_portal(1)
            return

        if self.estado == ESTADO_VIDEO_INTRO:
            self.video_intro_subframe += 24.0 / 60.0
            self.video_intro_frame = int(self.video_intro_subframe) + 1
            if self.video_intro_frame > 144:
                self.audio.parar_bgm()
                self.iniciar_transicao_portal(1)
            return

        if self.estado == ESTADO_TRANSICAO_PORTAL:
            self.portal_transicao_timer -= 1
            self.portal_transicao_rotacao += 6.5
            prog = 1.0 - max(0.0, self.portal_transicao_timer / 110.0)
            self.portal_transicao_escala = 0.15 + 1.85 * (prog ** 1.4)
            if self.portal_transicao_timer % 2 == 0:
                self.efeitos.criar_faiscas_portal_estranho(
                    320.0,
                    180.0,
                    raio=max(12.0, 38.0 * min(2.0, self.portal_transicao_escala)),
                    qtd=4,
                )
            self.efeitos.atualizar()
            if self.portal_transicao_timer <= 0:
                self.iniciar_fase(self.portal_transicao_fase_alvo)
            return

        if self.estado == ESTADO_CENA_FINAL:
            if getattr(self, "cena_final_transicao_timer", 0) > 0:
                self.cena_final_transicao_timer -= 1
            fala_atual = self._obter_fala_cena_final(self.indice_fala_final)
            texto_fala = fala_atual.get("texto", "")
            if self.typewriter_chars < len(texto_fala):
                antes = self.typewriter_chars
                self.typewriter_chars += 2
                if (antes // 6) < (self.typewriter_chars // 6) and self.typewriter_chars < len(texto_fala):
                    if not self.audio.dublagem_ativa():
                        self.audio.tocar_voz_dialogo(fala_atual.get("locutor", "Narrador"))
            self.conquistas.atualizar()
            if self.conquistas.som_pendente:
                self.audio.tocar("conquista")
                self.disparar_rumble(0.6, 0.8, 200)
                self.conquistas.som_pendente = False
            return

        if self.estado == ESTADO_CREDITOS:
            self.conquistas.atualizar()
            if self.conquistas.som_pendente:
                self.audio.tocar("conquista")
                self.disparar_rumble(0.6, 0.8, 200)
                self.conquistas.som_pendente = False
            return

        if self.estado == ESTADO_DOJO:
            self._atualizar_dojo()
            return

        if self.estado != ESTADO_FASE:
            return

        if getattr(self, "_carimbada_snack_cooldown", 0) > 0:
            self._carimbada_snack_cooldown -= 1

        if getattr(self, "portal_entrada_timer", 0) > 0:
            self.portal_entrada_timer -= 1

        if getattr(self, "micro_zoom_timer", 0) > 0:
            self.micro_zoom_timer -= 1
            if self.micro_zoom_timer <= 0:
                self.micro_zoom_fator = 1.0

        # Poser de Vitória (65f: freeze 8f + feixe ciano-dourado erguendo o RG)
        if getattr(self, "vitoria_anim_timer", 0) > 0:
            self.vitoria_anim_timer -= 1
            self.efeitos.atualizar()
            if self.vitoria_anim_timer <= 0 and getattr(self, "vitoria_anim_pendente", False):
                self._concluir_transicao_vitoria_fase()
            return

        # Gerenciamento do tempo máximo da demonstração automática (Attract Mode)
        if getattr(self, "attract_mode_ativo", False):
            self.attract_timer += 1
            if self.attract_timer >= self.attract_max_duracao or not self.fragmento_bloqueado:
                self.encerrar_attract_mode()
                return

        # Sequência cinematográfica de colapso e K.O. do Boss Final
        if self.morte_chefe_iniciada:
            self._atualizar_morte_chefe()
            self.efeitos.atualizar()
            return

        self.tempo_fase_decorrido = (pygame.time.get_ticks() - self.tempo_fase_inicio) / 1000.0

        em_slowmo = getattr(self, "slowmo_timer", 0) > 0
        if em_slowmo:
            self.slowmo_timer -= 1

        hitstop = self.efeitos.hitstop_ativo()
        if hitstop:
            self.efeitos.atualizar_hitstop()
            bloqueio_dialogo = (
                getattr(self, "dialogo_fase_ativo", False)
                or getattr(self, "timer_fala_fase", 0) > 0
                or getattr(self, "congelar_combate_intro", 0) > 0
            )
            if not bloqueio_dialogo:
                teclas = pygame.key.get_pressed()
                gp_atk_hitstop = False
                gp_dash_hitstop = False
                itens_player = getattr(self.player, "itens", []) if hasattr(self, "player") else []
                tem_teia = "Teia do Homem-Aranha" in itens_player
                for joy in getattr(self, "joysticks", []):
                    try:
                        if joy.get_button(0):
                            gp_atk_hitstop = True
                        num_b = joy.get_numbuttons()
                        if num_b > 1 and joy.get_button(1) and not tem_teia:
                            gp_dash_hitstop = True
                        if num_b > 2 and joy.get_button(2):
                            gp_dash_hitstop = True
                        if num_b > 5 and joy.get_button(5):
                            gp_dash_hitstop = True
                    except Exception:
                        pass

                if self._tecla_segura(teclas, pygame.K_SPACE) or self._tecla_segura(teclas, pygame.K_j) or gp_atk_hitstop:
                    if hasattr(self, "player") and hasattr(self.player, "buffer_ataque"):
                        self.player.buffer_ataque(8)

                if (
                    self._tecla_segura(teclas, pygame.K_LSHIFT)
                    or self._tecla_segura(teclas, pygame.K_RSHIFT)
                    or self._tecla_segura(teclas, pygame.K_k)
                    or gp_dash_hitstop
                ):
                    if hasattr(self, "player") and hasattr(self.player, "buffer_dash"):
                        self.player.buffer_dash(8)
        else:
            teclas = pygame.key.get_pressed()
            # Polling contínuo de analógico e botões do gamepad
            gp_dx = 0.0
            gp_dy = 0.0
            gp_atk = False
            gp_teia = False
            gp_dash = False
            for joy in self.joysticks:
                try:
                    ax = joy.get_axis(0)
                    ay = joy.get_axis(1)
                    dz_x, dz_y = aplicar_deadzone_radial(ax, ay)
                    gp_dx += dz_x
                    gp_dy += dz_y
                    if joy.get_numhats() > 0:
                        hx, hy = joy.get_hat(0)
                        gp_dx += float(hx)
                        gp_dy -= float(hy)
                    if joy.get_button(0):
                        gp_atk = True
                    if joy.get_numbuttons() > 1 and joy.get_button(1):
                        if "Teia do Homem-Aranha" in self.player.itens:
                            gp_teia = True
                        else:
                            gp_dash = True
                    if joy.get_numbuttons() > 2 and joy.get_button(2):
                        gp_dash = True
                    if joy.get_numbuttons() > 5 and joy.get_button(5):
                        gp_dash = True
                except Exception:
                    pass

            if getattr(self, "attract_mode_ativo", False):
                # Se o jogador mexer no controle analógico ou botões durante o Attract Mode, sai imediatamente
                if abs(gp_dx) > 0.3 or abs(gp_dy) > 0.3 or gp_atk or gp_dash or gp_teia:
                    self.encerrar_attract_mode()
                    return
                ai_dx, ai_dy, ai_atk, ai_dash = self._obter_input_ia_attract_mode()
                self.player.processar_input({}, self.paredes, input_gamepad=(ai_dx, ai_dy, ai_atk, ai_dash))
                self.player.atualizar()
            else:
                if gp_teia and "Teia do Homem-Aranha" in self.player.itens and self.player.rastro_teia is None:
                    self.player.usar_teia(self.pontos_teia, self.paredes)

                dialogo_em_curso = getattr(self, "dialogo_fase_ativo", False) or getattr(self, "timer_fala_fase", 0) > 0
                em_freeze_intro = getattr(self, "congelar_combate_intro", 0) > 0
                if em_freeze_intro:
                    self.congelar_combate_intro -= 1
                    self.player.andando = False
                    self.player.atacando = False
                    self.player.tempo_ataque = 0
                    self.player.animador.definir_estado("idle")
                    self.player.atualizar()
                    if gp_atk:
                        self.pular_intro_campeao()
                elif dialogo_em_curso:
                    # Durante os diálogos da fase, o protagonista não se mexe e não ataca para o jogador ler com calma
                    self.player.andando = False
                    self.player.atacando = False
                    self.player.tempo_ataque = 0
                    self.player.cooldown_ataque = 15
                    self.player.animador.definir_estado("idle")
                    self.player.atualizar()
                    if gp_atk:
                        self._dispensar_dialogo_fase()
                else:
                    estava_atacando = bool(self.player.atacando)
                    teclas_map = self._obter_teclas_mapeadas(teclas)
                    vel_orig = self.player.vel
                    if getattr(self, "extras_mclovin", {}).get("turbo", False):
                        self.player.vel = vel_orig * 1.35
                    self.player.processar_input(teclas_map, self.paredes, input_gamepad=(gp_dx, gp_dy, gp_atk, gp_dash))
                    self.player.vel = vel_orig
                    self.player.atualizar(self.paredes)
                    if getattr(self, "prompt_diegetico_timer", 0) > 0:
                        self.prompt_diegetico_timer -= 1
                        if self.prompt_diegetico_timer <= 0:
                            self.prompt_diegetico_ativo = ""
                    if getattr(self.player, "evento_poeira_frenagem", False):
                        dx_f, dy_f = self.player.olhando_direcao
                        self.efeitos.criar_poeira_frenagem(
                            float(self.player.rect.centerx),
                            float(self.player.rect.bottom - 1),
                            -float(dx_f),
                            -float(dy_f),
                        )
                        self.player.evento_poeira_frenagem = False
                    if self.player.atacando and not estava_atacando:
                        if getattr(self.player, "_direcao_aim_ataque", None) is None and hasattr(self.player, "_buscar_direcao_aim_assist"):
                            dir_aim = self.player._buscar_direcao_aim_assist(self._obter_alvos_aim_vivos())
                            if dir_aim is not None:
                                self.player._direcao_aim_ataque = dir_aim
                                if hasattr(self.player, "_posicionar_hitbox"):
                                    self.player._posicionar_hitbox()
                        eh_ds = getattr(self.player, "golpe_dash_strike", False)
                        eh_pesado_swing = getattr(self.player, "golpe_pesado", False)
                        cor_arco = (0, 240, 255) if eh_ds else ((255, 200, 50) if eh_pesado_swing else (240, 245, 255))
                        raio_arco = 30.0 if eh_ds else (28.0 if eh_pesado_swing else 22.0)
                        dx_a, dy_a = self.player.olhando_direcao
                        self.efeitos.criar_arco_corte(
                            float(self.player.rect.centerx),
                            float(self.player.rect.centery),
                            dx_a,
                            dy_a,
                            raio=raio_arco,
                            cor=cor_arco,
                            espessura=3 if (eh_ds or eh_pesado_swing) else 2,
                        )

            # Cronômetro de Speedrun Global
            self.tempo_speedrun_frames += 1

            # Decaimento do Contador de Combo & Style Rank
            if self.combo_timer > 0:
                self.combo_timer -= 1
                if self.combo_timer <= 0:
                    self.combo_atual = 0
                    self.combo_rank = ""
                    self.player.combo_atual = 0

            # Mecânica de Perfect Dash (esquiva tática em janela de risco)
            if getattr(self.player, "dash_just_started", False):
                self.player.dash_just_started = False
                self.usou_dash_fase = True
                ameaca_proxima = False
                for ini in self.inimigos:
                    if not ini.ativo:
                        continue
                    d_ini = math.hypot(ini.rect.centerx - self.player.rect.centerx, ini.rect.centery - self.player.rect.centery)
                    if d_ini < 50.0 or getattr(ini, "estado_ia", "") == "telegrafando" or getattr(ini, "timer_fusivel", 0) > 0:
                        ameaca_proxima = True
                        break
                if ameaca_proxima:
                    self.player.ativar_perfect_dash()
                    self.telemetria_campanha["perfect_dashes"] = self.telemetria_campanha.get("perfect_dashes", 0) + 1
                    self.player.ganhar_energia_supremo(25.0)
                    self.efeitos.criar_brilho_perfect_dash(self.player.rect.centerx, self.player.rect.centery)
                    self.audio.tocar("perfect_dash")
                    self.efeitos.aplicar_hitstop(4)
                    self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, 0, cor=(130, 255, 255), texto="PERFECT DASH!")
                    self.acionar_esquadrao_mascotes()

            # Atualização dos Objetos Interativos de Arena e Gimmicks Polimórficos
            self._atualizar_objetos_arena()
            self._atualizar_gimmicks(getattr(self, "ultimo_dt", 0.016))

            # Afterimages do jogador em alta velocidade (Sonic, teia ou corrida rápida)
            if ((self.player.andando and self.player.vel >= 1.8) or self.player.rastro_teia is not None or abs(self.player.kb_vx) > 2.2) and self.player.sprite is not None:
                if self.tick_contador % 4 == 0:
                    q_player = self.player.animador.obter_quadro_atual()
                    self.efeitos.afterimages.adicionar(
                        q_player,
                        (self.player.rect.centerx, self.player.rect.bottom + 1),
                        alpha=140,
                        decaimento=10,
                        cor_tint=(0, 220, 255),
                    )

            # Se o jogador atacar durante o diálogo seguro, dispensa o diálogo e inicia o combate
            if self.player.atacando and getattr(self, "dialogo_fase_ativo", False):
                self._dispensar_dialogo_fase()

            # Gerenciamento de 3 Hordas Progressivas por fase (apenas na campanha tradicional)
            if not getattr(self, "modo_maratona", False) and not getattr(self, "dialogo_fase_ativo", False):
                if self.banner_horda_timer > 0:
                    self.banner_horda_timer -= 1

                # Densidade equilibrada de combate: mantém 3 a 4 inimigos vivos no campo enquanto houver pendentes
                inimigos_vivos_horda = [ini for ini in self.inimigos if ini.ativo and not getattr(ini, "dissipado", False)]
                if len(inimigos_vivos_horda) < 3 and len(self.inimigos_pendentes_horda) > 0:
                    e = self.inimigos_pendentes_horda.pop(0)
                    self._instanciar_inimigo(e, materializar=True)
                    inimigos_vivos_horda = [ini for ini in self.inimigos if ini.ativo and not getattr(ini, "dissipado", False)]

                # Verifica se a horda atual foi completamente derrotada (vivos e pendentes zerados)
                if len(inimigos_vivos_horda) == 0 and len(self.inimigos_pendentes_horda) == 0:
                    if self.horda_atual < self.total_hordas:
                        self.horda_atual += 1
                        if self.horda_atual == self.total_hordas:
                            self.banner_horda_texto = f"HORDA {self.horda_atual} / {self.total_hordas} - FINAL!"
                            self.banner_horda_subtexto = "ONDA MASSIVA DIMENSIONAL!"
                        else:
                            self.banner_horda_texto = f"HORDA {self.horda_atual} / {self.total_hordas}"
                            self.banner_horda_subtexto = "REFORÇOS INVASORES DETECTADOS!"
                        self.banner_horda_timer = 90
                        self.audio.tocar("fenda")
                        self.efeitos.screenshake.tremer(intensidade=2.5, duracao=6)
                        self._spawna_horda(self.horda_atual)
                    else:
                        # Todas as 3 hordas concluídas com sucesso!
                        if self.fase_atual <= 10 and self.fragmento_bloqueado:
                            self.fragmento_bloqueado = False
                            self.audio.tocar("coletar_item")
                            self.efeitos.screenshake.tremer(intensidade=3.5, duracao=10)
                            self.efeitos.criar_faíscas_impacto(
                                self.fragmento_rect.centerx,
                                self.fragmento_rect.centery,
                                qtd=16,
                                cor_base=(0, 230, 255),
                            )

            # Separação entre inimigos ativos (evita empilhamento)
            for i, ini in enumerate(self.inimigos):
                if ini.ativo:
                    ini.separar(self.inimigos, self.paredes)

            # Reflexão de projéteis inimigos no ar com ataque corpo a corpo (Melee Deflect + Just-Frame)
            if self.player.atacando and self.projeteis_inimigos and not getattr(self, "dialogo_fase_ativo", False):
                deflect_box = self.player.obter_deflect_box()
                dir_x, dir_y = self.player.olhando_direcao
                for proj in self.projeteis_inimigos:
                    if proj.ativo and not getattr(proj, "refletido", False) and deflect_box.colliderect(proj.rect):
                        just_frame = self.player.esta_em_just_frame_deflect()
                        if just_frame:
                            spd_orig = max(3.5, math.hypot(proj.vx, proj.vy))
                            proj.refletir(dir_x * spd_orig, dir_y * spd_orig, multiplicador_dano=4.0)
                            proj.vx = dir_x * spd_orig * 2.0
                            proj.vy = dir_y * spd_orig * 2.0
                            proj.perfuracoes = 1
                            proj._alvos_perfurados = set()
                            self.player.registrar_just_frame_deflect()
                            self.audio.tocar("deflect")
                            self.efeitos.aplicar_hitstop(5)
                            self.efeitos.criar_brilho_deflect(proj.x, proj.y)
                            self.efeitos.adicionar_numero_dano(round(proj.x), round(proj.y - 10), 0, cor=(255, 240, 80), texto="JUST DEFLECT!")
                            self.player.ganhar_energia_supremo(30.0)
                            self.disparar_rumble(0.6, 0.8, 120)
                        else:
                            v_refletido = max(4.6, math.hypot(proj.vx, proj.vy) * 1.4)
                            proj.refletir(dir_x * v_refletido, dir_y * v_refletido, multiplicador_dano=2.5)
                            self.audio.tocar("deflect")
                            self.efeitos.aplicar_hitstop(3)
                            self.efeitos.criar_brilho_deflect(proj.x, proj.y)
                            self.efeitos.adicionar_numero_dano(round(proj.x), round(proj.y - 10), 0, cor=(0, 240, 255), texto="REFLECT!")
                            self.player.ganhar_energia_supremo(20.0)
                            self.disparar_rumble(0.4, 0.6, 90)
                        self.telemetria_campanha["deflects"] = self.telemetria_campanha.get("deflects", 0) + 1
                        self._incrementar_combo()

            # Atualização de combate de cada inimigo
            for inimigo in self.inimigos:
                if not inimigo.ativo:
                    continue

                # Afterimages de investida do Shadow McLovin ou rushers
                if inimigo.tipo == "shadow_mclovin" and inimigo.estado_ia == "dash" and inimigo.sprite is not None:
                    if self.tick_contador % 3 == 0:
                        q_ini = inimigo.animador.obter_quadro_atual()
                        self.efeitos.afterimages.adicionar(
                            q_ini,
                            (inimigo.rect.centerx, inimigo.rect.bottom + 1),
                            alpha=160,
                            decaimento=12,
                            cor_tint=(220, 40, 80),
                        )

                # 0. Jogador atinge Props Destrutíveis (Padrão Hallmark)
                if self.player.atacando and self.player.tempo_ataque >= 8:
                    for prop in self.props_destrutiveis:
                        if not prop.destruido and self.player.hitbox_ataque.colliderect(prop.rect):
                            parts, snack = prop.acertar()
                            self.particulas_props.extend(parts)
                            if snack:
                                self.snacks_cura.append(snack)
                            self.efeitos.screenshake.tremer(intensidade=1.4, duracao=4)
                            self.audio.tocar("impacto_parede")
                            self.efeitos.adicionar_numero_dano(prop.rect.centerx, prop.rect.top - 6, 0, cor=(255, 230, 80), texto="+150 PTS")
                            self.pontos_total_campanha += 150

                # 1. Jogador atinge o inimigo com ataque corpo a corpo (cobre alcance e queima-roupa)
                acertou = self.player.atacando and (
                    self.player.hitbox_ataque.colliderect(inimigo.rect)
                    or self.player.rect.colliderect(inimigo.rect)
                )
                if acertou:
                    if getattr(self, "dialogo_fase_ativo", False):
                        self._dispensar_dialogo_fase()
                    if self.player.registrar_acerto(inimigo):
                        eh_pesado = getattr(self.player, "golpe_pesado", False) or ("Martelo de Thor" in self.player.itens)
                        eh_dash_strike = getattr(self.player, "golpe_dash_strike", False)
                        eh_fatal = inimigo.vida <= self.player.ataque
                        self.efeitos.aplicar_hitstop(5 if eh_fatal else (4 if eh_pesado else 2))
                        kx = float(inimigo.rect.centerx - self.player.rect.centerx)
                        ky = float(inimigo.rect.centery - self.player.rect.centery)
                        if kx == 0 and ky == 0:
                            kx, ky = self.player.olhando_direcao
                        carimbada_ocorreu = inimigo.tomar_dano(
                            self.player.ataque,
                            (kx, ky),
                            self.paredes,
                            golpe_pesado=eh_pesado,
                            dash_strike=eh_dash_strike,
                        )
                        if carimbada_ocorreu:
                            self.efeitos.aplicar_hitstop(6)
                            self.efeitos.criar_onda_choque(
                                float(inimigo.rect.centerx),
                                float(inimigo.rect.centery),
                                raio_max=38.0,
                                velocidade=3.2,
                                largura_anel=2,
                                cor=(255, 215, 40),
                            )
                            self.player.ganhar_energia_supremo(15.0)
                            self.efeitos.adicionar_numero_dano(
                                inimigo.rect.centerx,
                                max(18, inimigo.rect.top - 16),
                                0,
                                cor=(255, 215, 40),
                                texto="CARIMBADA CIVICA!",
                            )
                            if (
                                self.player.vida < self.player.vida_max * 0.40
                                and getattr(self, "_carimbada_snack_cooldown", 0) <= 0
                            ):
                                self.snacks_cura.append(
                                    props.SnackCura(
                                        float(inimigo.rect.centerx),
                                        float(inimigo.rect.centery),
                                        "Lanche Cívico",
                                        15,
                                        (255, 200, 80),
                                        tipo="burger",
                                    )
                                )
                                self._carimbada_snack_cooldown = 480
                        self.efeitos.adicionar_trauma(0.42 if eh_pesado else 0.16)
                        if eh_pesado:
                            self.efeitos.registrar_marca_chao(inimigo.rect.centerx, inimigo.rect.bottom, tipo="rachadura", nx=kx, ny=ky, raio=12)
                            if inimigo.vida > 0 and not carimbada_ocorreu:
                                self.efeitos.adicionar_numero_dano(inimigo.rect.centerx, inimigo.rect.top - 8, 0, cor=(255, 200, 50), texto="SMASH!")

                        # Incrementa Contador de Combo & Style Rank (com patente Nota 10 no 15x)
                        self._incrementar_combo()
                        self.player.ganhar_energia_supremo(10.0)
                        if eh_dash_strike:
                            self.telemetria_campanha["dash_strikes"] = self.telemetria_campanha.get("dash_strikes", 0) + 1
                            self.player.ganhar_energia_supremo(8.0)
                            self.efeitos.adicionar_numero_dano(
                                inimigo.rect.centerx,
                                max(18, inimigo.rect.top - 14),
                                0,
                                cor=(0, 240, 255),
                                texto="DASH STRIKE!",
                            )

                        # Dispara efeito visual temático da arma empunhada (Padrão Hallmark)
                        if eh_pesado:
                            self.efeitos.criar_efeito_arma(inimigo.rect.centerx, inimigo.rect.centery, self.player.olhando_direcao[0], self.player.olhando_direcao[1], "finalizador")
                        tipo_arma = self._obter_efeito_arma_atual()
                        self.efeitos.criar_efeito_arma(self.player.rect.centerx, self.player.rect.centery, self.player.olhando_direcao[0], self.player.olhando_direcao[1], tipo_arma)

                        # Feedback audiovisual e tátil de acerto
                        if getattr(inimigo, "escudo_boss_ativo", False):
                            # Golpe defletido pela Barreira Dimensional
                            self.audio.tocar("bonus")
                            self.efeitos.criar_faiscas_impacto(inimigo.rect.centerx, inimigo.rect.centery, qtd=8, cor_base=(160, 40, 230), dir_x=kx, dir_y=ky)
                            self.efeitos.adicionar_numero_dano(inimigo.rect.centerx, inimigo.rect.top, 0, cor=(180, 80, 255), texto="BLOQUEADO!")
                        else:
                            eh_vulneravel = getattr(inimigo, "timer_enfraquecido", 0) > 0
                            if eh_vulneravel:
                                self.audio.tocar("critico")
                            else:
                                self.audio.tocar_impacto_arma(self.player.obter_tipo_arma())
                            if inimigo.tipo == "shadow_mclovin":
                                self.disparar_rumble(0.7, 0.9, 180)
                            ev_car = getattr(inimigo, "evento_carimbada_civica", None)
                            if carimbada_ocorreu and isinstance(ev_car, dict):
                                dano_causado = int(ev_car.get("dano", self.player.ataque))
                            else:
                                dano_causado = round(self.player.ataque * 1.5) if eh_vulneravel else self.player.ataque
                            cor_faísca = (255, 235, 60) if eh_vulneravel else ((255, 120, 30) if "Lâmina do Caos" in self.player.itens else (255, 220, 80))
                            self.efeitos.criar_faíscas_impacto(inimigo.rect.centerx, inimigo.rect.centery, qtd=8 if eh_vulneravel else 5, cor_base=cor_faísca)
                            cor_dano = (255, 230, 40) if (eh_vulneravel or carimbada_ocorreu) else ((255, 110, 30) if ("Lâmina do Caos" in self.player.itens or self.player.ataque >= 25) else (255, 235, 100))
                            self.efeitos.adicionar_numero_dano(inimigo.rect.centerx, inimigo.rect.top, dano_causado, cor=cor_dano, critico=(eh_vulneravel or eh_pesado or carimbada_ocorreu))
                            self._verificar_morte_inimigo(inimigo)

                # 2. Inimigo persegue o jogador e causa dano por contato (desacelerado durante Slow-Motion Finisher)
                if not getattr(self, "dialogo_fase_ativo", False) and getattr(self, "timer_fala_fase", 0) <= 0 and getattr(self, "congelar_combate_intro", 0) <= 0:
                    if not em_slowmo or self.slowmo_timer % 2 == 0:
                        inimigo.atualizar(self.player.rect, self.paredes, alvo_olhando_direita=self.player.olhando_direita)

                    # Detonação do Creeper com dano em área e destruição de blocos
                    if getattr(inimigo, "explodindo", False):
                        inimigo.explodindo = False
                        self.audio.tocar("explosao")
                        self.efeitos.criar_explosao_creeper(inimigo.pos_x, inimigo.pos_y, raio=42.0)
                        self.efeitos.registrar_marca_chao(inimigo.pos_x, inimigo.pos_y, tipo="cratera", raio=18)
                        self.efeitos.screenshake.tremer(intensidade=4.5, duracao=12)
                        dist_p = math.hypot(self.player.rect.centerx - inimigo.pos_x, self.player.rect.centery - inimigo.pos_y)
                        if dist_p < 62.0:
                            dano_sofrido = self._calcular_dano_jogador(22)
                            self.player.tomar_dano(dano_sofrido, (self.player.rect.centerx - inimigo.pos_x, self.player.rect.centery - inimigo.pos_y))
                            self.audio.tocar("dano_jogador")
                            self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, dano_sofrido, cor=(255, 60, 60))
                        for p in self.paredes_destrutiveis[:]:
                            if math.hypot(p.centerx - inimigo.pos_x, p.centery - inimigo.pos_y) < 55.0:
                                self.paredes_destrutiveis.remove(p)
                                if p in self.paredes:
                                    self.paredes.remove(p)
                                self.efeitos.criar_estilhacos_bloco(p.x, p.y, p.width, p.height, qtd=10)
                        self._verificar_morte_inimigo(inimigo)

                    # 3. Dano por contato contra o jogador (com knockback no jogador)
                    if inimigo.checar_colisao_jogador(self.player.rect):
                        inimigo.disparar_animacao_ataque(14)
                        kx = float(self.player.rect.centerx - inimigo.rect.centerx)
                        ky = float(self.player.rect.centery - inimigo.rect.centery)
                        vida_antes = self.player.vida
                        dano_calc = self._calcular_dano_jogador(inimigo.dano)
                        retorno_dano = self.player.tomar_dano(dano_calc, (kx, ky))
                        dano_sofrido = vida_antes - self.player.vida
                        if retorno_dano == -1:
                            # Bloqueio total pelo escudo havaiano
                            self.audio.tocar("bonus")
                            self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, 0, cor=(0, 230, 255), texto="BLOQUEADO!")
                            self.efeitos.criar_faíscas_impacto(self.player.rect.centerx, self.player.rect.centery, qtd=8, cor_base=(0, 230, 255))
                            self.efeitos.screenshake.tremer(intensidade=1.5, duracao=4)
                        elif dano_sofrido > 0:
                            self.dano_sofrido_fase_atual += dano_sofrido
                            self.combo_atual = 0
                            self.combo_timer = 0
                            self.combo_rank = ""
                            self.audio.tocar("dano_jogador")
                            self.efeitos.screenshake.tremer(intensidade=2.2, duracao=5)
                            self.disparar_rumble(0.6, 0.8, 180)
                            self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, dano_sofrido, cor=(255, 70, 70))
                            self.efeitos.aplicar_hitstop(3)

            # 4. Picareta de Diamante: quebra obstáculos marcados ao atacar
            if self.player.atacando and "Picareta de Diamante" in self.player.itens and self.paredes_destrutiveis:
                for p in self.paredes_destrutiveis[:]:
                    if self.player.hitbox_ataque.colliderect(p):
                        self.paredes_destrutiveis.remove(p)
                        if p in self.paredes:
                            self.paredes.remove(p)
                        self.blocos_destruidos_total += 1
                        if self.blocos_destruidos_total >= 5:
                            self.conquistas.desbloquear("arquiteto_destrutivo")
                        self.audio.tocar("quebrar_bloco")
                        self.efeitos.criar_estilhacos_bloco(p.x, p.y, p.width, p.height, qtd=8)
                        self.efeitos.screenshake.tremer(intensidade=1.5, duracao=4)

            # Atualização e coleta de Snacks de Cura (Padrão Hallmark)
            for snack in self.snacks_cura:
                snack.atualizar()
                if not snack.coletado and self.player.rect.colliderect(snack.rect):
                    snack.coletado = True
                    cura_necessaria = self.player.vida_max - self.player.vida
                    if cura_necessaria > 0:
                        cura_real = min(snack.cura, cura_necessaria)
                        self.player.vida += cura_real
                        self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top - 10, 0, cor=(50, 240, 120), texto=f"+{cura_real} HP")
                        self.audio.tocar("item")
                    else:
                        self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top - 10, 0, cor=(255, 215, 0), texto="+300 PTS")
                        self.pontos_total_campanha += 300
                        self.audio.tocar("item")

            self.snacks_cura = [s for s in self.snacks_cura if not s.expirado]
            self.particulas_props = [p for p in self.particulas_props if p.ativa]
            for p in self.particulas_props:
                p.atualizar()

            # Despertar com shockwave do Chefe após expirar o atordoamento
            if self.chefe and self.chefe.ativo and getattr(self.chefe, "timer_enfraquecido", 0) == 1:
                self.efeitos.screenshake.tremer(intensidade=6.0, duracao=14)
                self.audio.tocar("explosao")
                self.efeitos.criar_faíscas_impacto(
                    self.chefe.rect.centerx,
                    self.chefe.rect.centery,
                    qtd=24,
                    cor_base=(220, 40, 80),
                )
                pdx = float(self.player.rect.centerx - self.chefe.rect.centerx)
                pdy = float(self.player.rect.centery - self.chefe.rect.centery)
                pdist = math.hypot(pdx, pdy)
                if 0 < pdist < 70.0:
                    self.player.kb_vx = pdx / pdist * 4.5
                    self.player.kb_vy = pdy / pdist * 4.5

            # 5. Atualização dos mascotes ativos (bloqueia mira e disparo durante diálogos e freeze-frame)
            total_mascotes = len(self.mascotes_ativos)
            dialogo_em_curso = (
                getattr(self, "dialogo_fase_ativo", False)
                or getattr(self, "timer_fala_fase", 0) > 0
                or getattr(self, "congelar_combate_intro", 0) > 0
            )
            for idx, mascote in enumerate(self.mascotes_ativos):
                novos = mascote.atualizar(
                    self.player.x,
                    self.player.y,
                    idx,
                    total_mascotes,
                    [] if dialogo_em_curso else self.inimigos,
                    self.player,
                    self.paredes,
                )
                if not dialogo_em_curso:
                    self.projeteis_mascotes.extend(novos)

            # 6. Atualização de projéteis dos mascotes (pausados durante diálogos)
            if not dialogo_em_curso:
                for proj in self.projeteis_mascotes:
                    proj.atualizar(self.paredes)
                    if not proj.ativo:
                        continue
                    for ini in self.inimigos:
                        if ini.ativo and proj.rect.colliderect(ini.rect):
                            self.efeitos.aplicar_hitstop(4 if ini.vida <= proj.dano else 2)
                            ini.tomar_dano(proj.dano, (proj.vx, proj.vy), self.paredes)
                            self.audio.tocar("impacto")
                            self.efeitos.criar_faíscas_impacto(ini.rect.centerx, ini.rect.centery, qtd=3, cor_base=(255, 200, 50))
                            self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, proj.dano, cor=(255, 200, 50))
                            self._verificar_morte_inimigo(ini)
                            proj.ativo = False
                            break
                self.projeteis_mascotes = [p for p in self.projeteis_mascotes if p.ativo]

            # Coleta e atualização dos projéteis inimigos contra paredes e jogador (apenas se combate ativo)
            if not dialogo_em_curso:
                for ini in self.inimigos:
                    if getattr(ini, "novos_projeteis", None):
                        self.projeteis_inimigos.extend(ini.novos_projeteis)
                        ini.novos_projeteis.clear()

                for proj in self.projeteis_inimigos:
                    proj.atualizar(self.paredes)
                    if not proj.ativo:
                        continue
                    if getattr(proj, "refletido", False):
                        # Projétil refletido pelo golpe melee do jogador atinge os inimigos
                        alvos_perf = getattr(proj, "_alvos_perfurados", None)
                        for ini in self.inimigos:
                            if ini.ativo and proj.rect.colliderect(ini.rect):
                                if alvos_perf is not None and id(ini) in alvos_perf:
                                    continue
                                if getattr(proj, "perfuracoes", 0) > 0:
                                    proj.perfuracoes -= 1
                                    if alvos_perf is None:
                                        proj._alvos_perfurados = {id(ini)}
                                    else:
                                        alvos_perf.add(id(ini))
                                else:
                                    proj.ativo = False
                                ini.tomar_dano(proj.dano, (proj.vx, proj.vy), self.paredes, golpe_pesado=True)
                                self.audio.tocar("critico")
                                self.efeitos.criar_faíscas_impacto(ini.rect.centerx, ini.rect.centery, qtd=10, cor_base=(0, 240, 255))
                                self.efeitos.adicionar_numero_dano(ini.rect.centerx, ini.rect.top, proj.dano, cor=(0, 240, 255))
                                self.efeitos.screenshake.tremer(intensidade=2.5, duracao=6)
                                self._verificar_morte_inimigo(ini)
                                if not proj.ativo:
                                    break
                    elif proj.rect.colliderect(self.player.rect):
                        proj.ativo = False
                        kx = float(self.player.rect.centerx - proj.x)
                        ky = float(self.player.rect.centery - proj.y)
                        vida_antes = self.player.vida
                        dano_calc = self._calcular_dano_jogador(proj.dano)
                        retorno_dano = self.player.tomar_dano(dano_calc, (kx, ky))
                        dano_sofrido = vida_antes - self.player.vida
                        if retorno_dano == -1:
                            # Bloqueio total pelo escudo
                            self.audio.tocar("bonus")
                            self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, 0, cor=(0, 230, 255), texto="BLOQUEADO!")
                            self.efeitos.criar_faíscas_impacto(self.player.rect.centerx, self.player.rect.centery, qtd=8, cor_base=(0, 230, 255))
                            self.efeitos.screenshake.tremer(intensidade=1.5, duracao=4)
                        elif dano_sofrido > 0:
                            self.dano_sofrido_fase_atual += dano_sofrido
                            self.combo_atual = 0
                            self.combo_timer = 0
                            self.combo_rank = ""
                            self.audio.tocar("dano_jogador")
                            self.efeitos.screenshake.tremer(intensidade=2.2, duracao=5)
                            self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, dano_sofrido, cor=(255, 70, 70))
                            self.efeitos.aplicar_hitstop(3)
                self.projeteis_inimigos = [p for p in self.projeteis_inimigos if p.ativo]

            # Processamento de Wall Splat (impacto em paredes) e Efeito Boliche (dano colateral entre inimigos)
            if not dialogo_em_curso:
                for ini in self.inimigos:
                    if getattr(ini, "evento_wall_splat", None):
                        ev = ini.evento_wall_splat
                        ini.evento_wall_splat = None
                        self.telemetria_campanha["wall_splats"] = self.telemetria_campanha.get("wall_splats", 0) + 1
                        self.audio.tocar("wall_splat")
                        self.efeitos.criar_poeira_wall_splat(ev["x"], ev["y"], ev["nx"], ev["ny"])
                        self.efeitos.registrar_marca_chao(ev["x"], ev["y"], tipo="escoriacao", nx=ev["nx"], ny=ev["ny"], raio=11)
                        self.efeitos.screenshake.tremer(intensidade=3.5, duracao=8)
                        self.efeitos.adicionar_numero_dano(round(ev["x"]), round(ev["y"] - 12), ev["dano"], cor=(255, 190, 60), texto="CRUNCH!")
                        self.disparar_rumble(0.6, 0.7, 140)
                        self.efeitos.aplicar_hitstop(3)
                        self._verificar_morte_inimigo(ini)

                    # Efeito Boliche / Dominó em Cadeia: Inimigo arremessado colide contra outros inimigos e props
                    if ini.ativo and getattr(ini, "voando_knockback", False):
                        spd_kb = math.hypot(ini.vx_kb, ini.vy_kb)
                        if spd_kb >= 4.0:
                            for prop in self.props_destrutiveis:
                                if not prop.destruido and ini.rect.colliderect(prop.rect):
                                    while not prop.destruido:
                                        parts, snack = prop.acertar()
                                        self.particulas_props.extend(parts)
                                        if snack:
                                            self.snacks_cura.append(snack)
                                    self.audio.tocar("impacto_parede")
                                    self.efeitos.screenshake.tremer(intensidade=1.8, duracao=5)
                                    self.pontos_total_campanha += 150
                            for outro in self.inimigos:
                                if outro is not ini and outro.ativo and not getattr(outro, "voando_knockback", False) and ini.rect.colliderect(outro.rect):
                                    dano_boliche = 12
                                    vx_dom, vy_dom = ini.vx_kb * 0.6, ini.vy_kb * 0.6
                                    outro.tomar_dano(dano_boliche, (0.0, 0.0), self.paredes)
                                    outro.aplicar_knockback_pesado(vx_dom, vy_dom)
                                    self.audio.tocar("impacto")
                                    self.efeitos.criar_faíscas_impacto(outro.rect.centerx, outro.rect.centery, qtd=8, cor_base=(255, 200, 80))
                                    self.efeitos.adicionar_numero_dano(outro.rect.centerx, outro.rect.top, dano_boliche, cor=(255, 210, 60), texto="DOMINO!")
                                    ini.vx_kb *= 0.65
                                    ini.vy_kb *= 0.65
                                    self._verificar_morte_inimigo(outro)
                                    break
                        elif spd_kb >= 2.2:
                            for outro in self.inimigos:
                                if outro is not ini and outro.ativo and ini.rect.colliderect(outro.rect):
                                    dano_boliche = 10
                                    outro.tomar_dano(dano_boliche, (ini.vx_kb * 0.7, ini.vy_kb * 0.7), self.paredes)
                                    self.audio.tocar("impacto")
                                    self.efeitos.criar_faíscas_impacto(outro.rect.centerx, outro.rect.centery, qtd=6, cor_base=(255, 200, 80))
                                    self.efeitos.adicionar_numero_dano(outro.rect.centerx, outro.rect.top, dano_boliche, cor=(255, 210, 60))
                                    ini.vx_kb *= 0.65
                                    ini.vy_kb *= 0.65
                                    self._verificar_morte_inimigo(outro)
                                    break

            # Varredura de dissipação ao final das atualizações de inimigos
            for ini in self.inimigos:
                self._verificar_morte_inimigo(ini)

            # 6.5 Interação e colisão com perigos de cenário (hazards)
            if not getattr(self, "dialogo_fase_ativo", False):
                if self.cooldown_hazard_jogador > 0:
                    self.cooldown_hazard_jogador -= 1

                for haz in self.hazards:
                    hr = pygame.Rect(haz["x"], haz["y"], haz.get("largura", 16), haz.get("altura", 16))
                    if haz.get("tipo") == "fogueira":
                        self.efeitos.criar_brasas_fogueira(hr.centerx, hr.centery - 4)
                    if hr.colliderect(self.player.rect):
                        efeito = haz.get("efeito", "dano_imediato")
                        dano = haz.get("dano", 5)
                        if efeito in ("dano_imediato", "dano_continuo") and dano > 0 and self.cooldown_hazard_jogador <= 0:
                            dano_calc = self._calcular_dano_jogador(dano)
                            retorno_dano = self.player.tomar_dano(dano_calc)
                            dano_sofrido = dano_calc if retorno_dano > 0 else 0
                            if retorno_dano == -1:
                                self.audio.tocar("bonus")
                                self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, 0, cor=(0, 230, 255), texto="BLOQUEADO!")
                                self.efeitos.criar_faíscas_impacto(self.player.rect.centerx, self.player.rect.centery, qtd=6, cor_base=(0, 230, 255))
                                self.cooldown_hazard_jogador = 40
                            elif dano_sofrido > 0:
                                self.dano_sofrido_fase_atual += dano_sofrido
                                self.audio.tocar("hazard")
                                if haz.get("tipo") == "cerca_eletrica":
                                    self.efeitos.criar_choque_cerca(self.player.rect.centerx, self.player.rect.centery)
                                self.efeitos.screenshake.tremer(intensidade=1.8, duracao=4)
                                self.efeitos.adicionar_numero_dano(self.player.rect.centerx, self.player.rect.top, dano_sofrido, cor=(255, 120, 50))
                                self.cooldown_hazard_jogador = 35 if efeito == "dano_continuo" else 50
                        elif efeito == "impulso":
                            self.player.kb_vx = haz.get("impulso_x", 4.0)
                            self.player.kb_vy = haz.get("impulso_y", -2.0)
                            self.player.aplicar_squash_stretch(0.72, 1.38)
                            self.disparar_rumble(0.4, 0.4, 120)
                            self.audio.tocar("teia")

                self._processar_hazards_inimigos()

            # 6.6 Coleta de drops de combate em tempo real (Opção 2: Loot 8-Bit)
            for drop in self.efeitos.drops:
                if drop.ativo and self.player.rect.colliderect(drop.rect):
                    drop.ativo = False
                    if drop.tipo == "cerveja":
                        curado = self.player.curar(25)
                        self.audio.tocar("coletar_item")
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top,
                            15,
                            cor=(100, 255, 100),
                            texto="+25 HP",
                        )
                        self.efeitos.criar_faíscas_impacto(
                            self.player.rect.centerx,
                            self.player.rect.centery,
                            qtd=6,
                            cor_base=(120, 255, 120),
                        )
                    elif drop.tipo == "energetico":
                        self.player.boost_vel_timer = 300  # 5 segundos (+30% velocidade)
                        self.audio.tocar("subir_nivel")
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top,
                            0,
                            cor=(60, 220, 255),
                            texto="VEL BOOST!",
                        )
                        self.efeitos.criar_faíscas_impacto(
                            self.player.rect.centerx,
                            self.player.rect.centery,
                            qtd=8,
                            cor_base=(0, 230, 255),
                        )
                    elif drop.tipo == "escudo":
                        self.player.escudo_ativo = True
                        self.audio.tocar("bonus")
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top,
                            0,
                            cor=(255, 220, 40),
                            texto="ESCUDO!",
                        )
                        self.efeitos.criar_faíscas_impacto(
                            self.player.rect.centerx,
                            self.player.rect.centery,
                            qtd=10,
                            cor_base=(255, 215, 60),
                        )

            if self.player.andando:
                self.efeitos.criar_poeira_passos(self.player.rect.centerx, self.player.rect.bottom - 1)

        # Atualização do card de anúncio da dimensão e efeito de fenda
        if self.card_fase:
            self.card_fase.atualizar()
        self.fenda.atualizar()
        if hasattr(self, "sistema_clima"):
            self.sistema_clima.atualizar(1.0)
        if getattr(self, "vs_splash_timer", 0) > 0:
            self.vs_splash_timer -= 1
            if self.vs_splash_timer == 0 and getattr(self, "confronto_codec_pendente", None) is not None:
                if hasattr(self, "gerenciador_codec"):
                    self.gerenciador_codec.iniciar_confronto_campeao(self.confronto_codec_pendente)
                self.confronto_codec_pendente = None
        if hasattr(self, "gerenciador_codec"):
            self.gerenciador_codec.atualizar(1.0)
            if self.player.vida < self.player.vida_max * 0.3:
                self.gerenciador_codec.disparar_alerta_vida_baixa(self.player.vida, self.tick_contador)
            if self.chefe is not None and self.chefe.ativo and not self.morte_chefe_iniciada:
                if getattr(self.chefe, "timer_enfraquecido", 0) > 0:
                    self.gerenciador_codec.disparar_bark_chefe("quebra_escudo")
                if self.chefe.vida <= self.chefe.vida_max * 0.5 and not getattr(self.chefe, "escudo_boss_ativo", False):
                    self.gerenciador_codec.disparar_bark_chefe("furia_50")
        if not getattr(self, "dialogo_fase_ativo", False) and self.timer_fala_fase > 0:
            self.timer_fala_fase -= 1

        # Faíscas dinâmicas do sling ring orbitando o portal cósmico
        if not self.fragmento_coletado and self.fragmento_rect.width > 0 and not self.fragmento_bloqueado:
            self.efeitos.criar_faiscas_portal_estranho(self.fragmento_rect.centerx, self.fragmento_rect.centery)

        # 7. Condição de vitória / avanço de fase
        if self.modo_maratona:
            self.tempo_maratona += 1
            vivos = sum(1 for ini in self.inimigos if ini.ativo)
            if vivos == 0:
                if self.timer_proxima_onda == 0:
                    self.audio.tocar("bonus")
                    self.pontos_maratona += 1000 * self.onda_maratona
                    if self.onda_maratona < 20:
                        self.player.vida = min(self.player.vida_max, self.player.vida + 20)
                        self.timer_proxima_onda = 45
                        self.efeitos.adicionar_numero_dano(
                            self.player.rect.centerx,
                            self.player.rect.top,
                            0,
                            cor=(0, 240, 255),
                            texto=f"ONDA {self.onda_maratona} VENCIDA!",
                        )
                    else:
                        # Vitória na Maratona!
                        self.audio.tocar_bgm("vitoria", loop=False)
                        self.pontos_maratona += self.player.vida * 25
                        t_sec = self.tempo_maratona / 60.0
                        m = int(t_sec // 60)
                        s = int(t_sec % 60)
                        t_str = f"{m:02d}:{s:02d}"
                        self.modo_maratona = False
                        if save.eh_novo_recorde_arcade(99, self.pontos_maratona):
                            self.arcade_iniciais = ["A", "A", "A"]
                            self.arcade_cursor_pos = 0
                            self.arcade_dados_pendentes = {
                                "fase": 99,
                                "pontos": self.pontos_maratona,
                                "tempo": t_str,
                                "rank": "S",
                            }
                            self.estado = ESTADO_INICIAIS_ARCADE
                        else:
                            self.sound_test_aba = 2
                            self.estado = ESTADO_SOUND_TEST
                elif self.timer_proxima_onda > 0:
                    self.timer_proxima_onda -= 1
                    if self.timer_proxima_onda == 0:
                        self.onda_maratona += 1
                        self._spawna_horda_maratona(self.onda_maratona)
        elif self.chefe is not None:
            if not self.chefe.ativo and not self.morte_chefe_iniciada and self.estado == ESTADO_FASE:
                self._concluir_vitoria_fase11()
        else:
            # Fases 1 a 10: interação e vitória ao passar pelo portal do Doutor Estranho
            if not self.fragmento_coletado and self.player.rect.colliderect(self.fragmento_rect):
                if not self.fragmento_bloqueado:
                    self.efeitos.resetar_hitstop()
                    self.fenda.iniciar()
                    self.fragmento_coletado = True
                    if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
                        self.audio.parar_dublagem()
                    self.audio.tocar("fragmento")
                    self.audio.tocar_bgm("vitoria", loop=False)
                    if self.fase_atual == 1:
                        self.conquistas.desbloquear("identidade_aprovada")
                    if self.dano_sofrido_fase_atual == 0:
                        self.conquistas.desbloquear("esquiva_havaiana")
                    if getattr(self, "iluminacao_data", None) and self.iluminacao_data.get("escura"):
                        self.conquistas.desbloquear("luz_no_escuro")
                    ini_derrotados = min(self.total_inimigos_fase, self.inimigos_derrotados_fase)
                    self.dados_rank_atual = rankings.calcular_rank(
                        self.fase_atual,
                        self.tempo_fase_decorrido,
                        self.dano_sofrido_fase_atual,
                        ini_derrotados,
                        self.total_inimigos_fase,
                    )
                    cumprido_est, desafio_est = self._avaliar_desafio_estilo()
                    self.desafio_estilo_cumprido = cumprido_est
                    if cumprido_est and isinstance(self.dados_rank_atual, dict) and isinstance(desafio_est, dict):
                        self.dados_rank_atual["pontos"] = int(self.dados_rank_atual.get("pontos", 0)) + int(desafio_est.get("bonus_pts", 0))
                        self.dados_rank_atual["desafio_estilo_cumprido"] = True
                    self.historico_ranks_run[self.fase_atual] = self.dados_rank_atual

                    # Aplica a recompensa da dimensão no jogador para a continuidade da campanha
                    recompensa_fase = self.level_data.get("recompensa", {})
                    if getattr(self.player, "fragmentos", 0) < self.fase_atual:
                        self.player.aplicar_recompensa(recompensa_fase)
                        self.recompensa_fase_aplicada = True
                    else:
                        # Garante que mascote ou item novo seja integrado mesmo se a fase já tiver sido concluída antes
                        for m_novo in recompensa_fase.get("mascotes", []):
                            if m_novo not in self.player.mascotes:
                                self.player.mascotes.append(m_novo)
                        for i_novo in recompensa_fase.get("itens", []):
                            if i_novo not in self.player.itens:
                                self.player.itens.append(i_novo)
                        self.recompensa_fase_aplicada = False

                    self.sincronizar_mascotes()
                    if len(self.player.mascotes) >= 4:
                        self.conquistas.desbloquear("zoologico_multiversal")

                    if self.fase_atual > 0 and self.fase_atual not in self.fases_concluidas:
                        self.fases_concluidas.add(self.fase_atual)
                        proxima_fase = min(11, self.fase_atual + 1)
                        self.maior_fase_desbloqueada = max(self.maior_fase_desbloqueada, proxima_fase)

                    if self.fase_atual > 0:
                        if save.salvar_progresso(
                            self.maior_fase_desbloqueada,
                            self.fases_concluidas,
                            self.player,
                            self.obter_configuracoes(),
                            conquistas=self.conquistas.obter_desbloqueadas(),
                            ranks=self._obter_ranks_para_salvar(),
                        ):
                            self.tem_save = True
                            self.dados_save = save.carregar_progresso()

                    self.vitoria_anim_timer = 65
                    self.vitoria_anim_pendente = True
                    self.efeitos.aplicar_hitstop(8)
                    if os.environ.get("SDL_VIDEODRIVER") == "dummy" and not getattr(self, "forcar_anim_vitoria", False):
                        self._concluir_transicao_vitoria_fase()

        # 8. Condição de derrota (Game Over)
        if self.player.vida <= 0:
            self.efeitos.resetar_hitstop()
            if hasattr(self, "audio") and hasattr(self.audio, "parar_dublagem"):
                self.audio.parar_dublagem()
            self.audio.parar_bgm()
            self.audio.parar_ambience()
            if self.modo_maratona:
                self.modo_maratona = False
                self.audio.tocar("som_derrota")
                t_sec = self.tempo_maratona / 60.0
                m = int(t_sec // 60)
                s = int(t_sec % 60)
                t_str = f"{m:02d}:{s:02d}"
                if self.pontos_maratona > 0 and save.eh_novo_recorde_arcade(99, self.pontos_maratona):
                    self.arcade_iniciais = ["A", "A", "A"]
                    self.arcade_cursor_pos = 0
                    self.arcade_dados_pendentes = {
                        "fase": 99,
                        "pontos": self.pontos_maratona,
                        "tempo": t_str,
                        "rank": "B",
                    }
                    self.estado = ESTADO_INICIAIS_ARCADE
                else:
                    self.sound_test_aba = 2
                    self.estado = ESTADO_SOUND_TEST
            else:
                if self.estado != ESTADO_GAMEOVER:
                    self.audio.tocar("som_derrota")
                self.estado = ESTADO_GAMEOVER

        # 9. Atualização de efeitos visuais, screenshake e look-ahead da câmera (<= 3px)
        self.efeitos.atualizar()
        v_mov = getattr(self.player, "vetor_movimento", (0.0, 0.0))
        if v_mov[0] != 0.0 or v_mov[1] != 0.0:
            alvo_lx = max(-3.0, min(3.0, float(v_mov[0]) * 3.0))
            alvo_ly = max(-3.0, min(3.0, float(v_mov[1]) * 3.0))
        else:
            dx_olho, dy_olho = getattr(self.player, "olhando_direcao", (0, 0))
            alvo_lx = max(-3.0, min(3.0, float(dx_olho) * 2.0))
            alvo_ly = max(-3.0, min(3.0, float(dy_olho) * 2.0))
        self._cam_look_x = max(-3.0, min(3.0, getattr(self, "_cam_look_x", 0.0) + (alvo_lx - getattr(self, "_cam_look_x", 0.0)) * 0.15))
        self._cam_look_y = max(-3.0, min(3.0, getattr(self, "_cam_look_y", 0.0) + (alvo_ly - getattr(self, "_cam_look_y", 0.0)) * 0.15))
        if self.player.andando:
            self.efeitos.criar_poeira_passos(self.player.rect.centerx, self.player.rect.bottom - 1)
            self.passo_timer += 1
            if self.passo_timer >= 7:
                self.passo_timer = 0
                tipo_terreno = "poeira"
                if self.fase_atual == 2:
                    tipo_terreno = "neve"
                elif self.fase_atual == 3:
                    tipo_terreno = "grama"
                elif self.fase_atual in (7, 10):
                    tipo_terreno = "lama"
                elif self.fase_atual == 11:
                    tipo_terreno = "tatame"
                self.efeitos.adicionar_pegada(self.player.rect.centerx, self.player.rect.bottom - 2, tipo=tipo_terreno)

        # 10. Atualização do gerenciador de conquistas e disparo sonoro/hápitco
        self.conquistas.atualizar()
        if self.conquistas.som_pendente:
            self.audio.tocar("conquista")
            self.disparar_rumble(0.6, 0.8, 200)
            self.conquistas.som_pendente = False

    def desenhar_cenario_e_entidades(self) -> None:
        cam_x, cam_y = self.calcular_offset_camera()
        usar_cena_mundo = (cam_x != 0 or cam_y != 0)
        tela_orig = self.tela_virtual
        if usar_cena_mundo:
            cena = getattr(self, "_cena_mundo", None)
            if cena is None or cena.get_size() != (LARGURA_LOGICA, ALTURA_LOGICA):
                cena = pygame.Surface((LARGURA_LOGICA, ALTURA_LOGICA))
                self._cena_mundo = cena
            self.tela_virtual = cena

        # Fundo (imagem ou cor)
        if self.fundo_imagem:
            self.tela_virtual.blit(self.fundo_imagem, (0, 0))
        else:
            self.tela_virtual.fill(self.level_data.get("background_color", (30, 35, 30)))

        # Marcas de passos, cameos_fundo sem colisão e Ambient Occlusion periférico da arena
        self.efeitos.desenhar_pegadas(self.tela_virtual)
        self._desenhar_cameos_fundo(self.tela_virtual)
        if self.fase_atual != 0:
            self.tela_virtual.blit(self._obter_ambient_occlusion_arena(), (0, 0))

        # Objetos interativos de arena e Gimmicks Polimórficos
        self._desenhar_objetos_arena()
        self._desenhar_gimmicks()

        # Cenário Temático da Fase 4 (FNAF): Palco dos Animatrônicos (chão tablado acessível)
        if self.fase_atual == 4:
            palco_rect = pygame.Rect(470, 36, 160, 110)
            # Base do tablado de madeira
            pygame.draw.rect(self.tela_virtual, (44, 28, 18), palco_rect)
            pygame.draw.rect(self.tela_virtual, (70, 48, 32), palco_rect, 1)
            for px in range(palco_rect.x + 10, palco_rect.right - 10, 16):
                pygame.draw.line(self.tela_virtual, (32, 20, 14), (px, palco_rect.y), (px, palco_rect.bottom - 6), 1)
            # Borda frontal dourada do palco
            pygame.draw.rect(self.tela_virtual, (218, 165, 32), (palco_rect.x, palco_rect.bottom - 6, palco_rect.width, 6))
            pygame.draw.rect(self.tela_virtual, (255, 225, 90), (palco_rect.x, palco_rect.bottom - 3, palco_rect.width, 3))
            # Cortinas laterais de veludo vermelho do Freddy
            cortina_esq = pygame.Rect(palco_rect.x, palco_rect.y, 24, palco_rect.height - 6)
            cortina_dir = pygame.Rect(palco_rect.right - 24, palco_rect.y, 24, palco_rect.height - 6)
            pygame.draw.rect(self.tela_virtual, (140, 20, 30), cortina_esq)
            pygame.draw.rect(self.tela_virtual, (180, 25, 40), (cortina_esq.x + 5, cortina_esq.y, 14, cortina_esq.height))
            pygame.draw.rect(self.tela_virtual, (140, 20, 30), cortina_dir)
            pygame.draw.rect(self.tela_virtual, (180, 25, 40), (cortina_dir.x + 5, cortina_dir.y, 14, cortina_dir.height))
            # Faixa superior do palco
            pygame.draw.rect(self.tela_virtual, (160, 25, 35), (palco_rect.x, palco_rect.y, palco_rect.width, 10))
            pygame.draw.rect(self.tela_virtual, (255, 215, 0), (palco_rect.x, palco_rect.y + 8, palco_rect.width, 2))

        # Paredes sólidas (com sombra 2.5D projetada, chanfro, rachaduras e textura)
        cor_parede = self.level_data.get("cor_parede", (50, 56, 46))
        cor_borda = self.level_data.get("cor_borda", (34, 40, 32))
        cor_luz_parede = tuple(min(255, c + 32) for c in cor_parede[:3])
        cor_lip_parede = tuple(max(0, c - 24) for c in cor_parede[:3])
        for p in self.paredes:
            if self.fase_atual == 0:
                continue
            eh_interno = p.x > 16 and p.right < 624 and p.y > 32 and p.bottom < 344
            if eh_interno and p.width > 0 and p.height > 0:
                self.tela_virtual.blit(self._obter_sombra_retangulo(p.width, p.height, 85), (p.x + 3, p.y + 4))
            if self.fase_atual == 4 and p.width == 56 and p.height == 44:
                # Mesas de pizzaria FNAF com toalha xadrez vermelha e branca
                pygame.draw.rect(self.tela_virtual, (38, 24, 16), p)
                pygame.draw.rect(self.tela_virtual, (18, 10, 6), p, 2)
                toalha = p.inflate(-8, -8)
                pygame.draw.rect(self.tela_virtual, (240, 240, 245), toalha)
                for qx in range(toalha.x, toalha.right, 8):
                    for qy in range(toalha.y, toalha.bottom, 8):
                        if ((qx - toalha.x) // 8 + (qy - toalha.y) // 8) % 2 == 0:
                            pygame.draw.rect(self.tela_virtual, (190, 25, 35), (qx, qy, min(8, toalha.right - qx), min(8, toalha.bottom - qy)))
                # Prato e fatia de pizza sobre a mesa
                pygame.draw.circle(self.tela_virtual, (220, 220, 230), toalha.center, 7)
                pygame.draw.polygon(self.tela_virtual, (230, 160, 30), [toalha.center, (toalha.centerx + 5, toalha.centery - 4), (toalha.centerx + 5, toalha.centery + 4)])
                continue

            if p in self.paredes_destrutiveis:
                if self.fase_atual == 9:
                    # Blocos de Lego Coloridos (Toy Story) com pinos circulares de encaixe
                    idx_cor_lego = ((p.x // 24) + (p.y // 24)) % 4
                    cores_lego = [
                        ((225, 35, 35), (255, 80, 80), (160, 20, 20)),   # Vermelho
                        ((30, 115, 230), (70, 160, 255), (15, 70, 160)),  # Azul
                        ((245, 205, 25), (255, 235, 90), (180, 150, 10)), # Amarelo
                        ((35, 180, 65), (75, 220, 105), (20, 120, 40)),   # Verde
                    ]
                    c_corpo, c_luz, c_sombra = cores_lego[idx_cor_lego]
                    pygame.draw.rect(self.tela_virtual, c_corpo, p)
                    pygame.draw.line(self.tela_virtual, c_luz, (p.left, p.top), (p.right - 1, p.top), 1)
                    pygame.draw.line(self.tela_virtual, c_luz, (p.left, p.top), (p.left, p.bottom - 1), 1)
                    pygame.draw.line(self.tela_virtual, c_sombra, (p.right - 1, p.top), (p.right - 1, p.bottom - 1), 1)
                    pygame.draw.line(self.tela_virtual, c_sombra, (p.left, p.bottom - 1), (p.right - 1, p.bottom - 1), 1)
                    # Pinos cilíndricos superiores do Lego
                    num_pinos = max(1, p.width // 14)
                    for ip in range(num_pinos):
                        pin_x = p.left + 5 + ip * 14
                        pin_y = p.top + 4
                        if pin_x + 6 <= p.right and pin_y + 6 <= p.bottom:
                            pygame.draw.circle(self.tela_virtual, c_sombra, (pin_x, pin_y), 4)
                            pygame.draw.circle(self.tela_virtual, c_luz, (pin_x - 1, pin_y - 1), 3)
                            pygame.draw.circle(self.tela_virtual, c_corpo, (pin_x, pin_y), 3)
                else:
                    if self.textura_destrutivel:
                        tw, th = self.textura_destrutivel.get_size()
                        for tx in range(p.x, p.right, tw):
                            for ty in range(p.y, p.bottom, th):
                                bw = min(tw, p.right - tx)
                                bh = min(th, p.bottom - ty)
                                self.tela_virtual.blit(self.textura_destrutivel, (tx, ty), (0, 0, bw, bh))
                    else:
                        pygame.draw.rect(self.tela_virtual, (110, 80, 50), p)
                    # Chanfro 2.5D + face de espessura inferior + rachaduras progressivas
                    if p.width >= 6 and p.height >= 6:
                        pygame.draw.line(self.tela_virtual, (165, 130, 88), (p.left + 1, p.top + 1), (p.right - 2, p.top + 1), 1)
                        pygame.draw.line(self.tela_virtual, (165, 130, 88), (p.left + 1, p.top + 1), (p.left + 1, p.bottom - 4), 1)
                        pygame.draw.rect(self.tela_virtual, (60, 42, 24), (p.x + 1, p.bottom - 3, p.width - 2, 3))
                        cx_r, cy_r = p.centerx, p.centery - 1
                        pygame.draw.line(self.tela_virtual, (42, 28, 16), (p.x + 3, p.y + 3), (cx_r, cy_r), 1)
                        pygame.draw.line(self.tela_virtual, (42, 28, 16), (cx_r, cy_r), (p.right - 3, p.bottom - 5), 1)
                        pygame.draw.line(self.tela_virtual, (42, 28, 16), (cx_r, cy_r), (p.right - 4, p.y + 4), 1)
                        pygame.draw.line(self.tela_virtual, (185, 150, 105), (p.x + 3, p.y + 4), (cx_r, cy_r + 1), 1)
                    pygame.draw.rect(self.tela_virtual, (70, 50, 30), p, 1)
            elif self.fase_atual == 7 and p.x > 16 and p.right < 624 and p.y > 32 and p.bottom < 344:
                # Cabanas de madeira rústica do acampamento slasher (Halloween)
                pygame.draw.rect(self.tela_virtual, (55, 34, 24), p)
                # Telhado de madeira em ripas escuras
                h_telhado = min(18, p.height // 3)
                pygame.draw.rect(self.tela_virtual, (40, 22, 14), (p.x, p.y, p.width, h_telhado))
                for ry in range(p.y, p.y + h_telhado, 5):
                    pygame.draw.line(self.tela_virtual, (65, 38, 26), (p.x, ry), (p.right - 1, ry), 1)
                # Tábuas de madeira horizontais da parede
                for py_cab in range(p.y + h_telhado, p.bottom, 7):
                    pygame.draw.line(self.tela_virtual, (35, 20, 14), (p.x, py_cab), (p.right - 1, py_cab), 1)
                # Porta rústica central
                porta_w = max(10, p.width // 4)
                porta_h = p.height - h_telhado - 4
                porta_r = pygame.Rect(p.centerx - porta_w // 2, p.bottom - porta_h, porta_w, porta_h)
                pygame.draw.rect(self.tela_virtual, (28, 16, 10), porta_r)
                pygame.draw.circle(self.tela_virtual, (180, 140, 60), (porta_r.right - 3, porta_r.centery), 2)  # Maçaneta
                # Janela com luz âmbar suave assustadora
                if p.width >= 36:
                    jan_r = pygame.Rect(p.x + 6, p.y + h_telhado + 6, 12, 12)
                    pygame.draw.rect(self.tela_virtual, (220, 140, 35), jan_r)
                    pygame.draw.rect(self.tela_virtual, (35, 20, 14), jan_r, 1)
                    pygame.draw.line(self.tela_virtual, (35, 20, 14), (jan_r.centerx, jan_r.top), (jan_r.centerx, jan_r.bottom), 1)
                pygame.draw.rect(self.tela_virtual, (25, 14, 10), p, 2)
            elif self.fase_atual == 10 and p.x > 16 and p.right < 624 and p.y > 32 and p.bottom < 344:
                # Cerca Eletrificada de Alta Voltagem de Jurassic Park
                pygame.draw.rect(self.tela_virtual, (24, 32, 44), p)
                # Postes metálicos nas extremidades
                pygame.draw.rect(self.tela_virtual, (60, 72, 90), (p.x, p.y, 6, p.height))
                pygame.draw.rect(self.tela_virtual, (60, 72, 90), (p.right - 6, p.y, 6, p.height))
                # Fios eletrificados de contenção esticados
                for fy in range(p.y + 8, p.bottom - 4, 12):
                    cor_fio = (140, 240, 255) if (self.tick_contador // 3 + fy) % 4 == 0 else (90, 115, 140)
                    pygame.draw.line(self.tela_virtual, cor_fio, (p.x + 6, fy), (p.right - 6, fy), 2)
                    # Isoladores de cerâmica nos postes
                    pygame.draw.circle(self.tela_virtual, (255, 215, 0), (p.x + 6, fy), 2)
                    pygame.draw.circle(self.tela_virtual, (255, 215, 0), (p.right - 6, fy), 2)
                # Placa de Alta Voltagem no centro da cerca
                placa = pygame.Rect(p.centerx - 12, p.centery - 6, 24, 12)
                if placa.width <= p.width - 12:
                    pygame.draw.rect(self.tela_virtual, (245, 210, 20), placa)
                    pygame.draw.rect(self.tela_virtual, (20, 20, 20), placa, 1)
                    pygame.draw.polygon(self.tela_virtual, (200, 30, 20), [(placa.centerx, placa.y + 2), (placa.x + 4, placa.bottom - 2), (placa.right - 4, placa.bottom - 2)])
                # Arco elétrico pulsante aleatório
                if (self.tick_contador // 4) % 3 == 0:
                    y_arco = p.y + 10 + ((self.tick_contador * 7) % max(1, p.height - 20))
                    pygame.draw.line(self.tela_virtual, (255, 255, 255), (p.x + 8, y_arco), (p.right - 8, y_arco + 3), 1)
                pygame.draw.rect(self.tela_virtual, (75, 90, 115), p, 1)
            else:
                if self.textura_obstaculo:
                    tw, th = self.textura_obstaculo.get_size()
                    for tx in range(p.x, p.right, tw):
                        for ty in range(p.y, p.bottom, th):
                            bw = min(tw, p.right - tx)
                            bh = min(th, p.bottom - ty)
                            self.tela_virtual.blit(self.textura_obstaculo, (tx, ty), (0, 0, bw, bh))
                else:
                    pygame.draw.rect(self.tela_virtual, cor_parede, p)
                if eh_interno and p.width >= 8 and p.height >= 8:
                    pygame.draw.line(self.tela_virtual, cor_luz_parede, (p.left + 1, p.top + 1), (p.right - 2, p.top + 1), 1)
                    pygame.draw.line(self.tela_virtual, cor_luz_parede, (p.left + 1, p.top + 1), (p.left + 1, p.bottom - 4), 1)
                    pygame.draw.rect(self.tela_virtual, cor_lip_parede, (p.x + 1, p.bottom - 3, p.width - 2, 3))
                pygame.draw.rect(self.tela_virtual, cor_borda, p, 1)

        # Perigos de cenário (Hazards)
        for haz in self.hazards:
            hr = pygame.Rect(haz["x"], haz["y"], haz.get("largura", 16), haz.get("altura", 16))
            tipo_haz = haz.get("tipo", "esporos")
            cor_haz = haz.get("cor", (180, 80, 40))
            if tipo_haz == "esporos":
                efeitos.desenhar_halo_luz(self.tela_virtual, hr.centerx, hr.centery, 18, cor_haz[:3], alpha_max=36)
                pygame.draw.ellipse(self.tela_virtual, cor_haz, hr)
                pygame.draw.circle(self.tela_virtual, (140, 200, 80), hr.center, 2)
            elif tipo_haz in ("lava", "fogo"):
                efeitos.desenhar_halo_luz(self.tela_virtual, hr.centerx, hr.centery, 22, (255, 110, 30), alpha_max=55)
                pygame.draw.rect(self.tela_virtual, (220, 60, 20), hr)
                pygame.draw.rect(self.tela_virtual, (255, 200, 30), hr.inflate(-4, -4))
            elif tipo_haz in ("eletricidade", "cerca_eletrica"):
                efeitos.desenhar_halo_luz(self.tela_virtual, hr.centerx, hr.centery, 24, (110, 230, 255), alpha_max=45)
                # Estrutura metálica de alta voltagem de Jurassic Park
                pygame.draw.rect(self.tela_virtual, (20, 28, 40), hr)
                # Postes laterais cinza-chumbo
                pygame.draw.rect(self.tela_virtual, (55, 70, 90), (hr.x, hr.y, 6, hr.height))
                pygame.draw.rect(self.tela_virtual, (55, 70, 90), (hr.right - 6, hr.y, 6, hr.height))
                # Fios eletrificados de contenção horizontais
                for fy in range(hr.y + 8, hr.bottom - 4, 14):
                    cor_fio = (140, 240, 255) if (self.tick_contador // 3 + fy) % 4 == 0 else (90, 120, 150)
                    pygame.draw.line(self.tela_virtual, cor_fio, (hr.x + 6, fy), (hr.right - 6, fy), 2)
                    # Isoladores de cerâmica amarelos
                    pygame.draw.circle(self.tela_virtual, (255, 215, 0), (hr.x + 6, fy), 2)
                    pygame.draw.circle(self.tela_virtual, (255, 215, 0), (hr.right - 6, fy), 2)
                # Placa de Alta Tensão / Perigo
                placa = pygame.Rect(hr.centerx - 10, hr.centery - 6, 20, 12)
                pygame.draw.rect(self.tela_virtual, (245, 210, 20), placa)
                pygame.draw.rect(self.tela_virtual, (10, 10, 10), placa, 1)
                # Raio vermelho de perigo na placa
                pygame.draw.polygon(self.tela_virtual, (220, 30, 20), [(placa.centerx + 1, placa.y + 2), (placa.centerx - 3, placa.centery), (placa.centerx + 2, placa.centery), (placa.centerx - 2, placa.bottom - 2)])
                # Arcos elétricos e centelhas vivas
                if (self.tick_contador // 3) % 2 == 0:
                    y_arco = hr.y + 8 + ((self.tick_contador * 9) % max(1, hr.height - 16))
                    cor_raio = (220, 250, 255) if (self.tick_contador // 6) % 2 == 0 else (255, 235, 80)
                    pygame.draw.line(self.tela_virtual, cor_raio, (hr.x + 4, y_arco), (hr.right - 4, y_arco + 4), 2)
                pygame.draw.rect(self.tela_virtual, (75, 95, 125), hr, 1)
            elif tipo_haz == "fogueira":
                efeitos.desenhar_halo_luz(self.tela_virtual, hr.centerx, hr.centery - 2, 26, (255, 150, 40), alpha_max=60)
                # Anel de pedras na base
                pygame.draw.ellipse(self.tela_virtual, (60, 60, 70), (hr.x + 2, hr.bottom - 10, hr.width - 4, 10))
                # Lenhas cruzadas
                pygame.draw.line(self.tela_virtual, (75, 45, 25), (hr.x + 6, hr.bottom - 4), (hr.right - 6, hr.centery + 2), 4)
                pygame.draw.line(self.tela_virtual, (65, 40, 20), (hr.right - 6, hr.bottom - 4), (hr.x + 6, hr.centery + 2), 4)
                # Chamas multicamadas animadas com brasas
                pulso_fogo = (self.tick_contador // 4) % 3
                r_chama = max(6, hr.width // 4)
                cor_fogo_ext = (255, 60, 15) if pulso_fogo == 0 else ((255, 120, 25) if pulso_fogo == 1 else (255, 90, 20))
                cor_fogo_med = (255, 180, 30) if pulso_fogo == 0 else ((255, 220, 50) if pulso_fogo == 1 else (255, 160, 30))
                pygame.draw.circle(self.tela_virtual, cor_fogo_ext, (hr.centerx, hr.centery - 2), r_chama + 3)
                pygame.draw.circle(self.tela_virtual, cor_fogo_med, (hr.centerx, hr.centery - 3), r_chama)
                pygame.draw.circle(self.tela_virtual, (255, 245, 180), (hr.centerx, hr.centery - 4), max(2, r_chama // 2))
            elif tipo_haz == "mola":
                pygame.draw.rect(self.tela_virtual, (220, 40, 40), hr)
                pygame.draw.circle(self.tela_virtual, (255, 230, 80), hr.center, 4)
            else:
                pygame.draw.rect(self.tela_virtual, cor_haz, hr)
                pygame.draw.rect(self.tela_virtual, (255, 255, 255), hr, 1)

        # Fatias e caixas de pizza caídas no chão da pizzaria (FNAF - Fase 4)
        if self.fase_atual == 4:
            for px_pz, py_pz in [(170, 240), (290, 260), (440, 230), (210, 160), (390, 160)]:
                pygame.draw.polygon(self.tela_virtual, (220, 150, 30), [(px_pz, py_pz), (px_pz + 16, py_pz - 8), (px_pz + 18, py_pz + 8)])
                pygame.draw.polygon(self.tela_virtual, (255, 215, 0), [(px_pz + 3, py_pz), (px_pz + 13, py_pz - 5), (px_pz + 15, py_pz + 5)])
                pygame.draw.circle(self.tela_virtual, (180, 30, 30), (px_pz + 8, py_pz - 2), 3)
                pygame.draw.circle(self.tela_virtual, (180, 30, 30), (px_pz + 11, py_pz + 3), 3)

        # Pontos de ancoragem de teia (se existirem)
        for pt in self.pontos_teia:
            pygame.draw.circle(self.tela_virtual, (255, 255, 255), pt, 3)
            pygame.draw.circle(self.tela_virtual, (150, 200, 255), pt, 5, 1)

        # Portal giratório de entrada da dimensão (primeiros 36 frames da fase)
        if getattr(self, "portal_entrada_timer", 0) > 0:
            px_ent, py_ent = getattr(self, "portal_entrada_pos", self.player.rect.center)
            raio_ent = max(6, int(20 * (self.portal_entrada_timer / 36.0)))
            ang_ent = (36 - self.portal_entrada_timer) * 14.0
            pygame.draw.circle(self.tela_virtual, (0, 230, 255), (px_ent, py_ent), raio_ent, 2)
            pygame.draw.circle(self.tela_virtual, (255, 215, 40), (px_ent, py_ent), max(2, raio_ent - 5), 1)
            rad_e = math.radians(ang_ent)
            ex1 = int(px_ent + math.cos(rad_e) * raio_ent)
            ey1 = int(py_ent + math.sin(rad_e) * raio_ent)
            pygame.draw.circle(self.tela_virtual, (255, 255, 255), (ex1, ey1), 2)

        # Portal Místico do Doutor Estranho (surge apenas após derrotar todos os 15 inimigos)
        if not self.fragmento_coletado and self.fragmento_rect.width > 0:
            if not self.fragmento_bloqueado:
                cx, cy = self.fragmento_rect.center
                self.rotacao_portal = (self.rotacao_portal + 2.5) % 360.0

                sprite_portal = self._obter_sprite_portal_estranho()
                if sprite_portal is not None:
                    # Cache quantizado de rotação/pulso do portal (passo 5° x 2 passos de escala)
                    pulso_step = 1 if math.sin(self.tick_contador * 0.16) >= 0.0 else 0
                    pulso = 1.04 if pulso_step else 0.98
                    w_p = max(8, int(sprite_portal.get_width() * pulso))
                    h_p = max(8, int(sprite_portal.get_height() * pulso))
                    rot_q = (int(self.rotacao_portal // 5) * 5) % 360
                    chave_rot = (rot_q, pulso_step)
                    portal_rot = self._cache_portal_rot.get(chave_rot)
                    if portal_rot is None:
                        if len(self._cache_portal_rot) >= 160:
                            self._cache_portal_rot.clear()
                        portal_scaled = pygame.transform.scale(sprite_portal, (w_p, h_p))
                        portal_rot = pygame.transform.rotate(portal_scaled, float(rot_q))
                        self._cache_portal_rot[chave_rot] = portal_rot

                    # Halo suave alaranjado de fundo com cache
                    halo_r = (w_p + 14) // 2
                    if halo_r not in self._cache_halo_portal:
                        sh = pygame.Surface((halo_r * 2, halo_r * 2), pygame.SRCALPHA)
                        pygame.draw.circle(sh, (255, 140, 20, 40), (halo_r, halo_r), halo_r)
                        self._cache_halo_portal[halo_r] = sh
                    self.tela_virtual.blit(self._cache_halo_portal[halo_r], (cx - halo_r, cy - halo_r), special_flags=pygame.BLEND_RGBA_ADD)

                    # Desenha o portal oficial do Doutor Estranho rotacionando
                    self.tela_virtual.blit(
                        portal_rot,
                        (cx - portal_rot.get_width() // 2, cy - portal_rot.get_height() // 2),
                    )
                else:
                    raio_p = int(18 + 2 * math.sin(self.tick_contador * 0.2))
                    pygame.draw.circle(self.tela_virtual, (255, 140, 20), (cx, cy), raio_p, 2)
                    pygame.draw.circle(self.tela_virtual, (255, 210, 50), (cx, cy), max(2, raio_p - 4), 1)

        # Partículas de estilhaços no piso
        for p in self.particulas_props:
            p.desenhar(self.tela_virtual)

        # Telemetria geométrica de ameaça no chão (Padrão Hades / TMNT)
        for ini in self.inimigos:
            if ini.ativo and hasattr(ini, "desenhar_telegrafo_chao"):
                ini.desenhar_telegrafo_chao(self.tela_virtual)

        # Y-sorting unificado 2.5D por rect.bottom (Props, Snacks, Inimigos, Mascotes e Player)
        fila_profundidade: list[tuple[int, int, str, Any]] = []
        for prop in self.props_destrutiveis:
            if not prop.destruido:
                fila_profundidade.append((prop.rect.bottom, 0, "prop", prop))
        for snack in self.snacks_cura:
            if not snack.coletado and snack.tempo_vida > 0:
                fila_profundidade.append((snack.rect.bottom, 1, "snack", snack))
        for ini in self.inimigos:
            if ini.ativo or (ini == self.chefe and self.morte_chefe_iniciada):
                fila_profundidade.append((ini.rect.bottom, 2, "inimigo", ini))
        for mascote in self.mascotes_ativos:
            m_rect = getattr(mascote, "rect", None)
            m_bot = m_rect.bottom if m_rect is not None else round(mascote.y) + 10
            fila_profundidade.append((m_bot, 3, "mascote", mascote))
        fila_profundidade.append((self.player.rect.bottom, 4, "player", self.player))

        fila_profundidade.sort(key=lambda item: (item[0], item[1]))
        for _, _, tipo_ent, ent in fila_profundidade:
            if tipo_ent == "prop":
                ent.desenhar(self.tela_virtual, tick=self.tick_contador)
            elif tipo_ent == "snack":
                ent.desenhar(self.tela_virtual, tick=self.tick_contador)
            elif tipo_ent == "inimigo":
                self._desenhar_inimigo_ou_boss_morte(ent)
            elif tipo_ent == "mascote":
                ent.desenhar(self.tela_virtual)
            elif tipo_ent == "player":
                ent.desenhar(self.tela_virtual)

        # Detecção de oclusão e silhueta semitransparente quando McLovin fica atrás de entidades/obstáculos
        pr = self.player.rect
        ocluso = False
        for ini in self.inimigos:
            if ini.ativo and ini.rect.bottom > pr.bottom:
                r_occ = ini.rect.move(0, -10).inflate(0, 20) if ini.tipo == "shadow_mclovin" else ini.rect
                if r_occ.colliderect(pr):
                    ocluso = True
                    break
        if not ocluso:
            for prop in self.props_destrutiveis:
                if not prop.destruido and prop.rect.bottom > pr.bottom and prop.rect.colliderect(pr):
                    ocluso = True
                    break
        if not ocluso and self.fase_atual != 0:
            for p in self.paredes:
                if p.x > 16 and p.right < 624 and p.y > 32 and p.bottom < 344:
                    if p.bottom > pr.bottom and p.inflate(2, 4).colliderect(pr):
                        ocluso = True
                        break
        self.player.ocluso_no_frame = ocluso
        if ocluso and hasattr(self.player, "desenhar_silhueta_oclusao"):
            self.player.desenhar_silhueta_oclusao(self.tela_virtual)

        # Fake ID Mítico caindo no chão após o colapso dimensional
        if self.morte_chefe_iniciada and self.timer_morte_chefe <= 50:
            id_x = int(self.fake_id_drop_pos[0]) - 5
            id_y = int(self.fake_id_drop_y) - 4
            # Cartão havaiano 10x7 pixels em pixel art com moldura dourada reluzente
            pygame.draw.rect(self.tela_virtual, (241, 196, 15), (id_x, id_y, 10, 7))
            pygame.draw.rect(self.tela_virtual, (40, 110, 220), (id_x + 1, id_y + 1, 8, 5))
            pygame.draw.rect(self.tela_virtual, (255, 255, 255), (id_x + 2, id_y + 2, 2, 3))
            # Brilho estrelado cintilante
            if (self.tick_contador // 4) % 2 == 0:
                pygame.draw.line(self.tela_virtual, (255, 255, 255), (id_x + 8, id_y - 2), (id_x + 8, id_y + 2), 1)
                pygame.draw.line(self.tela_virtual, (255, 255, 255), (id_x + 6, id_y), (id_x + 10, id_y), 1)

        # Banner K.O. Dimensional estilo arcade retrô
        if self.morte_chefe_iniciada and self.timer_morte_chefe > 95:
            self.ui._texto(
                self.tela_virtual,
                "★ K.O. DIMENSIONAL! ★",
                self.ui.fonte_hud_bold,
                (255, 230, 80),
                sombra=True,
                center=(LARGURA_LOGICA // 2, 70),
            )

        # Projéteis de inimigos
        for proj in self.projeteis_inimigos:
            proj.desenhar(self.tela_virtual)

        # Projéteis dos mascotes
        for proj in self.projeteis_mascotes:
            proj.desenhar(self.tela_virtual)

        # Partículas e números de dano flutuantes
        self.efeitos.desenhar(self.tela_virtual, self.ui.fonte_hud)

        # Iluminação 8-bit com máscara de escuridão se a fase for temática/escura (FNAF e Slasher)
        if getattr(self, "iluminacao_data", None) and self.iluminacao_data.get("escura"):
            self.efeitos.camada_iluminacao.desenhar(
                self.tela_virtual,
                self.player.rect.center,
                raio_player=self.iluminacao_data.get("raio_player", 44),
                luzes_adicionais=self.iluminacao_data.get("luzes", []),
                cor_escuridao=self.iluminacao_data.get("cor_escuridao", (10, 12, 22, 230)),
            )

        # Clima dinâmico e atmosfera viva da dimensão
        if hasattr(self, "sistema_clima"):
            self.sistema_clima.desenhar(self.tela_virtual)
            if getattr(self, "clima_dinamico", True) and 1 <= self.fase_atual <= 11:
                self.tela_virtual.blit(self.sistema_clima.obter_surf_grading(self.fase_atual), (0, 0))

        # Efeito de Fenda Dimensional (transição cósmica)
        self.fenda.desenhar(self.tela_virtual)

        if usar_cena_mundo:
            self.tela_virtual = tela_orig
            if self.fundo_imagem:
                self.tela_virtual.blit(self.fundo_imagem, (0, 0))
            else:
                self.tela_virtual.fill(self.level_data.get("background_color", (30, 35, 30)))
            self.tela_virtual.blit(self._cena_mundo, (cam_x, cam_y))

        # Card retrô de anúncio da dimensão
        if self.card_fase and self.card_fase.ativo:
            self.card_fase.desenhar(self.tela_virtual, self.ui.fonte_hud, self.ui.fonte_hud_bold)

        # Balão cômico de reação do McLovin à dimensão
        if self.timer_fala_fase > 0 and self.fase_atual in FALAS_MCLOVIN_FASES:
            self.ui.desenhar_balao_mclovin(
                self.tela_virtual,
                FALAS_MCLOVIN_FASES[self.fase_atual],
                self.timer_fala_fase,
                timer_max=220, fase=self.fase_atual,
                tick=self.tick_contador,
            )

        # Vinheta periférica de HP crítico pré-alocada
        if hasattr(self.ui, "desenhar_vinheta_critica"):
            self.ui.desenhar_vinheta_critica(self.tela_virtual, self.player, tick=self.tick_contador)

        # HUD superior
        pos_frag = (float(self.fragmento_rect.centerx), float(self.fragmento_rect.centery)) if (not self.fragmento_coletado and self.fragmento_rect.width > 0) else None
        if self.modo_maratona:
            t_sec = self.tempo_maratona / 60.0
            t_str = f"{int(t_sec // 60):02d}:{int(t_sec % 60):02d}"
            self.ui.desenhar_hud(
                self.tela_virtual,
                self.player,
                99,
                f"Maratona ({self.pontos_maratona} pts)",
                inimigos_derrotados=self.onda_maratona - 1,
                inimigos_total=20,
                tempo_speedrun=t_str,
                combo=self.combo_atual,
                combo_timer=self.combo_timer,
                combo_max_timer=self.combo_max_timer,
                combo_rank=self.combo_rank,
                inimigos=self.inimigos,
                fragmento_pos=pos_frag,
            )
        else:
            derrotados = min(self.total_inimigos_fase, self.inimigos_derrotados_fase)
            total_ini = self.total_inimigos_fase
            self.ui.desenhar_hud(
                self.tela_virtual,
                self.player,
                self.level_data.get("id", self.fase_atual),
                self.level_data.get("nome", ""),
                inimigos_derrotados=derrotados,
                inimigos_total=total_ini,
                tempo_speedrun=rankings.formatar_tempo(self.tempo_fase_decorrido) if self.speedrun_ativo else None,
                combo=self.combo_atual,
                combo_timer=self.combo_timer,
                combo_max_timer=self.combo_max_timer,
                combo_rank=self.combo_rank,
                inimigos=self.inimigos,
                fragmento_pos=pos_frag,
                horda_atual=self.horda_atual,
                total_hordas=self.total_hordas,
            )

        # Chip HUD de Evento / Anomalia Dimensional de Arena (CCGS Opção 3)
        if getattr(self, "evento_arena_timer", 0) > 0 and getattr(self, "evento_arena_ativo", None) is not None:
            self.ui.desenhar_evento_arena_hud(
                self.tela_virtual,
                self.evento_arena_ativo,
                timer=self.evento_arena_timer,
                tick=self.tick_contador,
            )

        # VS Splash Card de Campeão Alfa (Horda 3) / Chefe Final ou Banner de Horda
        if getattr(self, "vs_splash_timer", 0) > 0 and getattr(self, "vs_splash_alvo", None) is not None:
            self.ui.desenhar_vs_campeao(
                self.tela_virtual,
                self.vs_splash_alvo,
                fase_id=self.fase_atual,
                timer=self.vs_splash_timer,
                duracao_total=getattr(self, "vs_splash_duracao", 110),
                tick=self.tick_contador,
            )
        elif self.banner_horda_timer > 0 and self.banner_horda_texto:
            self.ui.desenhar_banner_horda(
                self.tela_virtual,
                self.banner_horda_texto,
                self.banner_horda_subtexto,
                self.banner_horda_timer,
            )

        # HUD Universal de Chefe (Shadow McLovin Fase 11 ou Campeão Alfa da Horda 3)
        alvo_boss_hud = None
        if self.chefe is not None and self.chefe.ativo and not self.morte_chefe_iniciada:
            alvo_boss_hud = self.chefe
        elif getattr(self, "campeao_horda", None) is not None and self.campeao_horda.ativo:
            alvo_boss_hud = self.campeao_horda
        if alvo_boss_hud is not None:
            self.ui.desenhar_boss_hud(self.tela_virtual, alvo_boss_hud, tick=self.tick_contador)

        # Efeito cinemático de Slow-Motion no último inimigo da horda
        if getattr(self, "slowmo_timer", 0) > 0:
            self.ui.desenhar_efeito_slowmo(
                self.tela_virtual,
                self.slowmo_timer,
                slowmo_max=getattr(self, "slowmo_max_timer", 22),
                texto=getattr(self, "slowmo_texto", ""),
                cor=getattr(self, "slowmo_cor", (255, 215, 40)),
            )

        # Overlay clássico de fliperama quando em Attract Mode (Demonstração Automática)
        if getattr(self, "attract_mode_ativo", False):
            self.ui.desenhar_overlay_attract_mode(self.tela_virtual, tick=self.tick_contador)

        # Banner de tutorial didático na Fase 0 (Quarto de Fogell)
        if self.fase_atual == 0:
            if getattr(self, "_banner_tut_surf", None) is None:
                txt_tut = "TUTORIAL: [W,A,S,D] Mover  •  [ESPAÇO/J] Soco  •  [SHIFT/K] Dash  •  [ESC] Pular"
                surf_tut = self.ui.fonte_hud_bold.render(txt_tut, False, (255, 230, 80))
                rect_tut = surf_tut.get_rect(center=(LARGURA_LOGICA // 2, 28))
                bg_tut = rect_tut.inflate(18, 6)
                s_bg = pygame.Surface((bg_tut.width, bg_tut.height), pygame.SRCALPHA)
                s_bg.fill((20, 16, 28, 200))
                pygame.draw.rect(s_bg, (255, 200, 50, 220), (0, 0, bg_tut.width, bg_tut.height), 1)
                s_bg.blit(surf_tut, (9, 3))
                self._banner_tut_surf = s_bg
                self._banner_tut_rect = bg_tut
            self.tela_virtual.blit(self._banner_tut_surf, self._banner_tut_rect)

        # Painel de Rádio Multiversal (Codec) estilo Metal Gear / Star Fox
        if hasattr(self, "gerenciador_codec"):
            self.gerenciador_codec.desenhar(self.tela_virtual, self.ui)

        # Onboarding Diegético (desaparece após 2 execuções)
        if getattr(self, "prompt_diegetico_ativo", "") and getattr(self, "prompt_diegetico_timer", 0) > 0:
            alpha_p = min(255, self.prompt_diegetico_timer * 8)
            self.ui.desenhar_prompt_diegetico(
                self.tela_virtual,
                self.player.rect.centerx,
                self.player.rect.top,
                self.prompt_diegetico_ativo,
                alpha=alpha_p,
            )

        # Poser de Vitória (65f): feixe ciano-dourado erguendo o RG
        if getattr(self, "vitoria_anim_timer", 0) > 0:
            progresso_v = 1.0 - (self.vitoria_anim_timer / 65.0)
            px_v, py_v = self.player.rect.centerx, self.player.rect.top
            larg_feixe = max(6, int(22 * (1.0 - progresso_v * 0.4)))
            rect_feixe = pygame.Rect(px_v - larg_feixe // 2, 0, larg_feixe, self.player.rect.bottom)
            pygame.draw.rect(self.tela_virtual, (0, 230, 255), rect_feixe, 1)
            rg_y = round(py_v - 8 - progresso_v * 18)
            pygame.draw.rect(self.tela_virtual, (255, 215, 40), (px_v - 6, rg_y, 12, 8))
            pygame.draw.rect(self.tela_virtual, (0, 230, 255), (px_v - 6, rg_y, 12, 8), 1)

    def desenhar(self) -> None:
        if self.estado == ESTADO_ABERTURA:
            self.ui.desenhar_abertura_pre_menu(
                self.tela_virtual,
                tick=self.tick_contador,
                timer=self.abertura_timer,
                duracao_total=self.abertura_duracao_total,
                etapa=self.abertura_etapa,
            )

        elif self.estado == ESTADO_MENU:
            self.ui.desenhar_menu(
                self.tela_virtual,
                fundo=self.fundo_imagem,
                tick=self.tick_contador,
                player=self.player,
                opcao_selecionada=self.menu_opcao,
                tem_save=self.tem_save,
                dados_save=self.dados_save,
            )
            slot_lbl = save.obter_slot_ativo()
            self.ui._texto(
                self.tela_virtual,
                f"[TAB] Carteiras (Slot {slot_lbl})   [X] Extras   [D] Dojo",
                self.ui.fonte_pequena,
                (170, 200, 225),
                topright=(LARGURA_LOGICA - 10, 8),
            )
            if getattr(self, "modal_slots_ativo", False):
                self.ui.desenhar_slots_save(
                    self.tela_virtual,
                    self.slots_resumo_cache,
                    slot_selecionado=self.slot_selecionado,
                    tick=self.tick_contador,
                    idioma=self.idioma,
                )
            elif getattr(self, "modal_extras_ativo", False):
                self.ui.desenhar_extras_mclovin(
                    self.tela_virtual,
                    self.extras_mclovin,
                    selecionado=self.extra_selecionado,
                    desbloqueado=(11 in getattr(self, "fases_concluidas", set())),
                    tick=self.tick_contador,
                    idioma=self.idioma,
                )

        elif self.estado == ESTADO_SELECAO_FASES:
            ranks_salvos = {}
            if isinstance(getattr(self, "dados_save", None), dict):
                ranks_salvos.update(self.dados_save.get("ranks", {}) or {})
            if getattr(self, "historico_ranks_run", None):
                ranks_salvos.update(self.historico_ranks_run)
            self.ui.desenhar_selecao_fases(
                self.tela_virtual,
                self.maior_fase_desbloqueada,
                self.fase_selecionada,
                tick=self.tick_contador,
                ranks_salvos=ranks_salvos,
            )

        elif self.estado == ESTADO_CONFIGURACOES:
            self.ui.desenhar_configuracoes(
                self.tela_virtual,
                self.screenshake_habilitado,
                vibracao_ativa=self.vibracao_habilitada,
                speedrun_ativo=self.speedrun_ativo,
                opcao_config=self.config_opcao,
                aba_config=self.config_aba,
                volume_geral=self.volume_geral,
                volume_bgm=self.volume_bgm,
                volume_sfx=self.volume_sfx,
                idioma=self.idioma,
                modo_daltonico=self.modo_daltonico,
                assist_mode=self.assist_mode,
                filtro_crt=getattr(self, "filtro_crt", "desligado"),
                clima_ativo=getattr(self, "clima_dinamico", True),
                tick=self.tick_contador,
                tema_menu=getattr(self, "tema_menu", "hollow_knight"),
                estilo_hud=getattr(self, "estilo_hud", "minimalista"),
                notificacoes_combate=getattr(self, "notificacoes_combate", "cinematica"),
                tela_cheia=getattr(self, "tela_cheia", True),
                mapeamento_controles=getattr(self, "keybinds", None),
                acao_aguardando_tecla=getattr(self, "acao_aguardando_tecla", None),
            )

        elif self.estado == ESTADO_VIDEO_INTRO:
            frame_surf = recursos.carregar_frame_video_intro(self.video_intro_frame)
            if frame_surf:
                self.tela_virtual.blit(frame_surf, (0, 0))
            else:
                self.tela_virtual.fill((12, 10, 16))
            # Barra informativa com dica de pular no rodapé (com cache estático)
            if getattr(self, "_skip_intro_surf", None) is None:
                txt_skip = "[ESPAÇO / ESC] Pular Abertura"
                surf_skip = self.ui.fonte_hud_bold.render(txt_skip, False, (255, 235, 120))
                s_rect = surf_skip.get_rect(center=(LARGURA_LOGICA // 2, ALTURA_LOGICA - 18))
                bg_skip = s_rect.inflate(14, 6)
                s_bg = pygame.Surface((bg_skip.width, bg_skip.height), pygame.SRCALPHA)
                s_bg.fill((0, 0, 0, 170))
                s_bg.blit(surf_skip, (7, 3))
                self._skip_intro_surf = s_bg
                self._skip_intro_rect = bg_skip
            self.tela_virtual.blit(self._skip_intro_surf, self._skip_intro_rect)

        elif self.estado == ESTADO_TRANSICAO_PORTAL:
            # Fundo cósmico escuro
            self.tela_virtual.fill((10, 8, 16))
            # Portal do Dr. Estranho com rotação e escala dinâmica
            tam_px = max(32, int(130 * min(2.5, self.portal_transicao_escala)))
            portal_surf = recursos.carregar_portal_dr_estranho(tamanho=(tam_px, tam_px), angulo=self.portal_transicao_rotacao)
            if portal_surf:
                p_rect = portal_surf.get_rect(center=(LARGURA_LOGICA // 2, ALTURA_LOGICA // 2))
                self.tela_virtual.blit(portal_surf, p_rect)

            # Silhueta de McLovin saltando para dentro do vórtice no meio da transição
            if self.player and getattr(self.player, "sprite", None):
                prog = 1.0 - max(0.0, self.portal_transicao_timer / 110.0)
                escala_m = max(0.15, 1.0 - prog * 0.8)
                spr_m = pygame.transform.rotozoom(self.player.sprite, self.portal_transicao_rotacao * 0.5, escala_m)
                m_rect = spr_m.get_rect(center=(LARGURA_LOGICA // 2, ALTURA_LOGICA // 2))
                self.tela_virtual.blit(spr_m, m_rect)

            # Partículas e centelhas místicas
            self.efeitos.desenhar(self.tela_virtual, self.ui.fonte_hud)

            # Anúncio da dimensão de destino
            txt_dim = f"VIAJANDO PARA A DIMENSÃO {self.portal_transicao_fase_alvo}..."
            s_dim = self.ui.fonte_titulo.render(txt_dim, False, (255, 215, 60))
            r_dim = s_dim.get_rect(center=(LARGURA_LOGICA // 2, 38))
            self.tela_virtual.blit(s_dim, r_dim)

            txt_pular = "[ESPAÇO] Pular"
            s_pul = self.ui.fonte_hud_bold.render(txt_pular, False, (180, 180, 190))
            self.tela_virtual.blit(s_pul, (LARGURA_LOGICA - s_pul.get_width() - 14, ALTURA_LOGICA - 20))

        elif self.estado == ESTADO_FASE:
            self.desenhar_cenario_e_entidades()

        elif self.estado == ESTADO_PAUSA:
            self.desenhar_cenario_e_entidades()
            self.ui.desenhar_pausa(
                self.tela_virtual,
                opcao_sel=self.pausa_opcao_selecionada,
                fase_id=self.level_data.get("id", self.fase_atual),
                fase_nome=self.level_data.get("nome", ""),
                inimigos_derrotados=self.inimigos_derrotados_fase,
                total_inimigos=self.total_inimigos_fase,
                fragmento_bloqueado=self.fragmento_bloqueado,
                tick=self.tick_contador,
                player=self.player,
            )

        elif self.estado == ESTADO_VITORIA:
            self.desenhar_cenario_e_entidades()
            self.ui.desenhar_vitoria(
                self.tela_virtual,
                self.level_data.get("id", self.fase_atual),
                self.level_data.get("nome", ""),
                self.level_data.get("recompensa", {}),
                recompensa_aplicada=self.recompensa_fase_aplicada,
                dados_rank=self.dados_rank_atual,
                tick=self.tick_contador,
                telemetria_campanha=self.telemetria_campanha,
                historico_ranks=self.historico_ranks_run,
            )
            if getattr(self, "desafio_estilo_cumprido", False):
                des = self.level_data.get("desafio_estilo", {})
                bonus_des = int(des.get("bonus_pts", 0)) if isinstance(des, dict) else 0
                pygame.draw.rect(self.tela_virtual, (20, 40, 26), (LARGURA_LOGICA - 196, 10, 186, 18))
                pygame.draw.rect(self.tela_virtual, (255, 215, 40), (LARGURA_LOGICA - 196, 10, 186, 18), 1)
                self.ui._texto(
                    self.tela_virtual,
                    f"ESTILO CUMPRIDO! +{bonus_des} PTS",
                    self.ui.fonte_pequena,
                    (255, 230, 90),
                    center=(LARGURA_LOGICA - 103, 19),
                )

        elif self.estado == ESTADO_DOJO:
            self._desenhar_dojo()

        elif self.estado == ESTADO_GAMEOVER:
            self.desenhar_cenario_e_entidades()
            self.ui.desenhar_game_over(
                self.tela_virtual,
                fase_id=self.level_data.get("id", self.fase_atual),
                fase_nome=self.level_data.get("nome", ""),
                inimigos_derrotados=self.inimigos_derrotados_fase,
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_CENA_FINAL:
            fala = self._obter_fala_cena_final(self.indice_fala_final)
            self.ui.desenhar_cena_final(
                self.tela_virtual,
                fala,
                self.indice_fala_final,
                len(FALAS_CENA_FINAL),
                self.tick_contador,
                chars_visiveis=self.typewriter_chars,
                mascotes=list(getattr(self.player, "mascotes", [])),
                idioma=self.idioma,
                transicao_ato_timer=getattr(self, "cena_final_transicao_timer", 0),
            )

        elif self.estado == ESTADO_SAFE_ROOM:
            self.ui.desenhar_safe_room(
                self.tela_virtual,
                opcao_sel=self.safe_room_opcao,
                vida_atual=self.player.vida,
                vida_max=self.player.vida_max,
                salvo_recente=self.safe_room_salvo,
                msg_feedback=getattr(self, "safe_room_msg", ""),
                fala_estranho=getattr(self, "safe_room_estranho_fala", ""),
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_CODICE:
            self.ui.desenhar_codice(
                self.tela_virtual,
                self.codice_aba,
                self.codice_item,
                self.maior_fase_desbloqueada,
                tick=self.tick_contador,
                modo_anim=getattr(self, "codice_modo_anim", 0),
            )

        elif self.estado == ESTADO_CONQUISTAS:
            self.ui.desenhar_conquistas(
                self.tela_virtual,
                self.conquistas.obter_desbloqueadas(),
                self.conquista_selecionada,
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_INTRO:
            self.ui.desenhar_intro_cinematica(
                self.tela_virtual,
                self.intro_quadro,
                tick=self.tick_contador,
                frame_video=self.video_intro_frame,
            )

        elif self.estado == ESTADO_HALL_DA_FAMA:
            registros = save.obter_leaderboard_arcade(self.hall_fase_sel)
            self.ui.desenhar_hall_da_fama(
                self.tela_virtual,
                registros,
                self.hall_fase_sel,
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_INICIAIS_ARCADE:
            self.desenhar_cenario_e_entidades()
            pts = self.arcade_dados_pendentes.get("pontos", 0) if self.arcade_dados_pendentes else 0
            rnk = self.arcade_dados_pendentes.get("rank", "C") if self.arcade_dados_pendentes else "C"
            self.ui.desenhar_entrada_iniciais(
                self.tela_virtual,
                self.arcade_iniciais,
                self.arcade_cursor_pos,
                pts,
                rnk,
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_SOUND_TEST:
            self.ui.desenhar_sound_test_e_museu(
                self.tela_virtual,
                self.sound_test_aba,
                self.sound_test_item,
                self.sound_test_tocando,
                tick=self.tick_contador,
            )

        elif self.estado == ESTADO_CREDITOS:
            self.ui.desenhar_creditos(
                self.tela_virtual,
                tick=self.tick_contador,
                dados_campanha=getattr(self, "_creditos_dados_campanha", None),
                idioma=self.idioma,
                pagina=getattr(self, "creditos_pagina", 0),
            )

        # Notificação Toast de Conquista flutuante retrô por cima de qualquer tela
        self.conquistas.desenhar_toast(self.tela_virtual, self.ui.fonte_hud, self.ui.fonte_hud_bold)

        # Indicador visual e Toasts do Modo Apresentação
        self._desenhar_hud_apresentacao(self.tela_virtual)

        # Renderização escalada na janela com screenshake sutil
        win_w, win_h = self.janela.get_size()
        fator = max(1, min(win_w // LARGURA_LOGICA, win_h // ALTURA_LOGICA))
        scaled_w = LARGURA_LOGICA * fator
        scaled_h = ALTURA_LOGICA * fator

        if self._tamanho_buffer_escalado != (scaled_w, scaled_h) or self._buffer_janela_escalada is None:
            self._buffer_janela_escalada = pygame.Surface((scaled_w, scaled_h))
            self._tamanho_buffer_escalado = (scaled_w, scaled_h)

        zoom_atual = getattr(self, "micro_zoom_fator", 1.0) if getattr(self, "micro_zoom_timer", 0) > 0 else 1.0
        if zoom_atual > 1.01:
            zw = max(160, int(LARGURA_LOGICA / zoom_atual))
            zh = max(90, int(ALTURA_LOGICA / zoom_atual))
            zx = (LARGURA_LOGICA - zw) // 2
            zy = (ALTURA_LOGICA - zh) // 2
            sub_zoom = self.tela_virtual.subsurface(pygame.Rect(zx, zy, zw, zh))
            pygame.transform.scale(sub_zoom, (scaled_w, scaled_h), self._buffer_janela_escalada)
        else:
            pygame.transform.scale(self.tela_virtual, (scaled_w, scaled_h), self._buffer_janela_escalada)

        # Efeito Retrô CRT Opcional pós-escala (Scanlines & Arcade Phosphor em 1920x1080, mantendo 640x360 limpo)
        if getattr(self, "filtro_crt", "desligado") != "desligado":
            if getattr(self, "_buffer_scanlines_crt", None) is None or self._buffer_scanlines_crt.get_size() != (scaled_w, scaled_h):
                self._buffer_scanlines_crt = pygame.Surface((scaled_w, scaled_h), pygame.SRCALPHA)
                alfa_scan = 38 if self.filtro_crt == "suave" else 65
                passo_scan = max(2, fator)
                for sy in range(0, scaled_h, passo_scan):
                    pygame.draw.line(self._buffer_scanlines_crt, (0, 0, 0, alfa_scan), (0, sy), (scaled_w, sy), 1)
                if self.filtro_crt == "arcade":
                    pygame.draw.rect(self._buffer_scanlines_crt, (0, 0, 0, 28), (0, 0, scaled_w, scaled_h), max(2, fator))
            self._buffer_janela_escalada.blit(self._buffer_scanlines_crt, (0, 0))

        pos_x = (win_w - scaled_w) // 2
        pos_y = (win_h - scaled_h) // 2
        self.janela.fill((0, 0, 0))
        self.janela.blit(self._buffer_janela_escalada, (pos_x, pos_y))
        pygame.display.flip()

    def _desenhar_hud_apresentacao(self, surface: pygame.Surface) -> None:
        """Renderiza o badge fixo e toasts flutuantes do Modo Apresentação."""
        # 1. Badge fixo no canto superior direito quando o modo estiver ativo
        if getattr(self, "modo_apresentacao_ativo", False):
            badge_w = 116
            badge_h = 16
            bx = LARGURA_LOGICA - badge_w - 6
            by = 6

            # Fundo escuro com borda neon verde e sombra
            pygame.draw.rect(surface, (8, 12, 18), (bx, by, badge_w, badge_h))
            pygame.draw.rect(surface, (46, 204, 113), (bx, by, badge_w, badge_h), 1)

            # Texto do Badge principal
            self.ui._texto(surface, "APRESENTACAO [ON]", self.ui.fonte_hud_bold, (46, 204, 113), center=(bx + badge_w // 2, by + badge_h // 2), sombra=True)

            # Sub-etiquetas de status dinâmicos (God Mode e Mute)
            sub_y = by + badge_h + 3
            offset_sub_x = bx
            if getattr(self, "god_mode", False):
                sub_w = 46
                pygame.draw.rect(surface, (14, 18, 28), (offset_sub_x, sub_y, sub_w, 13))
                pygame.draw.rect(surface, (241, 196, 15), (offset_sub_x, sub_y, sub_w, 13), 1)
                self.ui._texto(surface, "IMORTAL", self.ui.fonte_pequena, (241, 196, 15), center=(offset_sub_x + sub_w // 2, sub_y + 6), sombra=False)
                offset_sub_x += sub_w + 4

            if getattr(self, "audio_mutado", False):
                sub_m_w = 46
                pygame.draw.rect(surface, (14, 18, 28), (offset_sub_x, sub_y, sub_m_w, 13))
                pygame.draw.rect(surface, (231, 76, 60), (offset_sub_x, sub_y, sub_m_w, 13), 1)
                self.ui._texto(surface, "MUDO", self.ui.fonte_pequena, (231, 76, 60), center=(offset_sub_x + sub_m_w // 2, sub_y + 6), sombra=False)

        # 2. Toast Popup animado no topo central quando acionado
        if getattr(self, "timer_toast_apresentacao", 0) > 0 and getattr(self, "msg_toast_apresentacao", ""):
            msg = self.msg_toast_apresentacao
            cor = getattr(self, "cor_toast_apresentacao", (0, 230, 255))
            larg_t = min(LARGURA_LOGICA - 20, len(msg) * 7 + 28)
            alt_t = 22
            tx = (LARGURA_LOGICA - larg_t) // 2
            ty = 36

            # Fundo escuro com moldura dupla neon e sombra
            pygame.draw.rect(surface, (6, 8, 14), (tx + 2, ty + 2, larg_t, alt_t))
            pygame.draw.rect(surface, (14, 20, 32), (tx, ty, larg_t, alt_t))
            pygame.draw.rect(surface, cor, (tx, ty, larg_t, alt_t), 1)
            pygame.draw.rect(surface, cor, (tx + 2, ty + 2, larg_t - 4, alt_t - 4), 1)

            self.ui._texto(surface, msg, self.ui.fonte_hud_bold, (255, 255, 255), center=(tx + larg_t // 2, ty + alt_t // 2), sombra=True)

    def run(self) -> None:
        while self.rodando:
            delta_ms = self.relogio.tick(FPS)
            self.ultimo_dt = min(max(1e-4, delta_ms / 1000.0), 0.05)
            self.processar_eventos()
            self.atualizar()
            self.desenhar()

        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    Jogo().run()
