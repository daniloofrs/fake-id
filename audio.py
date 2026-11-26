"""
Módulo de Áudio Retrô Procedural para McLovin: Multiverso 8-Bit.
Sintetiza efeitos sonoros e trilhas musicais chiptune (8-bit) em tempo real
via buffers nativos de onda (senoidais, quadradas, triangulares e ruído branco),
eliminando dependências de arquivos externos e garantindo áudio autêntico estilo NES.
Possui fallback gracioso silencioso caso o mixer não esteja disponível.
"""

from __future__ import annotations

import array
import math
import os
import random
import struct
import pygame

SAMPLE_RATE = 22050

# ==============================================================================
# Catálogo Canônico de Partituras Chiptune (~28 a 30 Segundos por Dimensão)
# ==============================================================================
PARTITURAS_BGM: dict[str, tuple[str, list[tuple[float, float]]]] = {
    # Menu Principal: Arpejo cósmico / Lofi relaxante em Dó Maior (~28.2s)
    "menu": ("senoidal", [
        (261.63, 0.50), (329.63, 0.50), (392.00, 0.55), (493.88, 0.50),
        (440.00, 0.50), (392.00, 0.50), (329.63, 0.60), (261.63, 0.75), (0, 0.30),
        (220.00, 0.50), (261.63, 0.50), (329.63, 0.55), (392.00, 0.70), (0, 0.30),
        (329.63, 0.50), (392.00, 0.50), (440.00, 0.55), (523.25, 0.70),
        (493.88, 0.50), (440.00, 0.50), (392.00, 0.60), (329.63, 0.75), (0, 0.30),
        (293.66, 0.50), (329.63, 0.50), (392.00, 0.55), (440.00, 0.70), (0, 0.30),
        (174.61, 0.50), (220.00, 0.50), (261.63, 0.55), (349.23, 0.65),
        (329.63, 0.50), (261.63, 0.50), (220.00, 0.60), (196.00, 0.75), (0, 0.30),
        (246.94, 0.50), (293.66, 0.50), (349.23, 0.55), (392.00, 0.70), (0, 0.30),
        (261.63, 0.45), (293.66, 0.45), (329.63, 0.50), (392.00, 0.55),
        (523.25, 0.80), (392.00, 0.55), (329.63, 0.60), (293.66, 0.65),
        (261.63, 1.05), (0, 0.45),
    ]),

    # Fase 01: The Last of Us — Dedilhado solitário de violão em Mi menor (~28.6s)
    "fase_01": ("senoidal", [
        (164.81, 0.50), (196.00, 0.50), (220.00, 0.55), (246.94, 0.70),
        (220.00, 0.45), (196.00, 0.45), (164.81, 0.65), (146.83, 0.55),
        (123.47, 0.50), (130.81, 0.50), (146.83, 0.55), (164.81, 0.95), (0, 0.40),
        (329.63, 0.50), (392.00, 0.50), (440.00, 0.55), (493.88, 0.70),
        (440.00, 0.45), (392.00, 0.45), (329.63, 0.65), (293.66, 0.55),
        (246.94, 0.50), (261.63, 0.50), (293.66, 0.55), (329.63, 0.95), (0, 0.40),
        (130.81, 0.50), (164.81, 0.50), (196.00, 0.55), (246.94, 0.65),
        (220.00, 0.45), (174.61, 0.50), (164.81, 0.60), (146.83, 0.55),
        (123.47, 0.50), (146.83, 0.50), (164.81, 0.55), (196.00, 0.90), (0, 0.40),
        (220.00, 0.50), (196.00, 0.50), (164.81, 0.55), (146.83, 0.60),
        (130.81, 0.55), (123.47, 0.60), (110.00, 0.65), (123.47, 0.70),
        (146.83, 0.60), (164.81, 1.25), (0, 0.45),
    ]),

    # Fase 02: God of War — Marcha nórdica épica em Ré menor (~28.2s)
    "fase_02": ("triangular", [
        (146.83, 0.40), (138.59, 0.40), (146.83, 0.50), (174.61, 0.65),
        (164.81, 0.40), (146.83, 0.55), (110.00, 0.40), (146.83, 0.75),
        (174.61, 0.40), (196.00, 0.40), (220.00, 0.65), (196.00, 0.40),
        (174.61, 0.50), (146.83, 0.85), (0, 0.30),
        (220.00, 0.40), (246.94, 0.40), (261.63, 0.50), (293.66, 0.65),
        (261.63, 0.40), (246.94, 0.55), (220.00, 0.40), (261.63, 0.75),
        (293.66, 0.40), (329.63, 0.40), (349.23, 0.65), (329.63, 0.40),
        (293.66, 0.50), (261.63, 0.85), (0, 0.30),
        (116.54, 0.45), (130.81, 0.45), (146.83, 0.55), (174.61, 0.65),
        (164.81, 0.45), (146.83, 0.50), (130.81, 0.45), (116.54, 0.75),
        (110.00, 0.45), (123.47, 0.45), (138.59, 0.55), (146.83, 0.85), (0, 0.35),
        (174.61, 0.40), (196.00, 0.40), (220.00, 0.50), (261.63, 0.65),
        (246.94, 0.45), (220.00, 0.50), (196.00, 0.55), (174.61, 0.65),
        (164.81, 0.55), (146.83, 1.15), (0, 0.40),
    ]),

    # Fase 03: Minecraft — C418 Sweden meditativo e sereno (~28.2s)
    "fase_03": ("senoidal", [
        (369.99, 0.58), (440.00, 0.58), (493.88, 0.65), (587.33, 0.85),
        (554.37, 0.58), (440.00, 0.58), (369.99, 0.70), (293.66, 0.65),
        (329.63, 0.58), (369.99, 1.00), (0, 0.45),
        (440.00, 0.58), (493.88, 0.58), (554.37, 0.65), (659.25, 0.85),
        (587.33, 0.58), (493.88, 0.58), (440.00, 0.70), (369.99, 0.65),
        (440.00, 0.58), (493.88, 1.00), (0, 0.45),
        (293.66, 0.58), (369.99, 0.58), (440.00, 0.65), (554.37, 0.80),
        (493.88, 0.58), (440.00, 0.58), (369.99, 0.70), (329.63, 0.65),
        (293.66, 0.58), (246.94, 0.95), (0, 0.45),
        (220.00, 0.58), (293.66, 0.58), (369.99, 0.65), (440.00, 0.80),
        (369.99, 0.65), (329.63, 0.70), (293.66, 0.80), (369.99, 1.40), (0, 0.50),
    ]),

    # Fase 04: FNAF — Caixinha de música de corda Toreador Song (~28.4s)
    "fase_04": ("senoidal", [
        (349.23, 0.38), (349.23, 0.38), (392.00, 0.38), (349.23, 0.38),
        (329.63, 0.38), (293.66, 0.38), (261.63, 0.60), (349.23, 0.48),
        (440.00, 0.48), (523.25, 0.75), (466.16, 0.42), (440.00, 0.42),
        (392.00, 0.85), (0, 0.35),
        (293.66, 0.38), (293.66, 0.38), (329.63, 0.38), (293.66, 0.38),
        (261.63, 0.38), (246.94, 0.38), (220.00, 0.60), (293.66, 0.48),
        (369.99, 0.48), (440.00, 0.75), (392.00, 0.42), (349.23, 0.42),
        (329.63, 0.85), (0, 0.35),
        (261.63, 0.42), (329.63, 0.42), (392.00, 0.48), (523.25, 0.65),
        (493.88, 0.48), (392.00, 0.48), (349.23, 0.52), (293.66, 0.70), (0, 0.30),
        (261.63, 0.42), (293.66, 0.42), (349.23, 0.48), (440.00, 0.65),
        (392.00, 0.52), (349.23, 0.65), (329.63, 0.75), (349.23, 1.05), (0, 0.40),
        (349.23, 0.55), (329.63, 0.60), (293.66, 0.65), (261.63, 0.75),
        (220.00, 0.95), (0, 0.50),
    ]),

    # Fase 05: Sonic the Hedgehog — Green Hill Zone veloz e alegre (~28.4s)
    "fase_05": ("senoidal", [
        (392.00, 0.28), (329.63, 0.28), (349.23, 0.28), (392.00, 0.35),
        (523.25, 0.55), (493.88, 0.35), (392.00, 0.40), (329.63, 0.35),
        (349.23, 0.35), (392.00, 0.48), (261.63, 0.68), (293.66, 0.32),
        (329.63, 0.32), (349.23, 0.55), (0, 0.25),
        (440.00, 0.32), (493.88, 0.32), (523.25, 0.38), (587.33, 0.55),
        (523.25, 0.38), (440.00, 0.38), (392.00, 0.42), (329.63, 0.38),
        (392.00, 0.38), (440.00, 0.50), (293.66, 0.68), (329.63, 0.32),
        (349.23, 0.32), (392.00, 0.55), (0, 0.25),
        (523.25, 0.35), (493.88, 0.35), (440.00, 0.40), (392.00, 0.50),
        (349.23, 0.35), (329.63, 0.35), (293.66, 0.42), (261.63, 0.62),
        (293.66, 0.32), (329.63, 0.32), (392.00, 0.42), (523.25, 0.68), (0, 0.25),
        (392.00, 0.32), (440.00, 0.32), (493.88, 0.38), (523.25, 0.55),
        (587.33, 0.42), (523.25, 0.50), (493.88, 0.55), (523.25, 1.00), (0, 0.40),
        (523.25, 0.25), (587.33, 0.25), (659.25, 0.30), (698.46, 0.38),
        (783.99, 0.52), (698.46, 0.35), (659.25, 0.35), (587.33, 0.45),
        (523.25, 0.52), (440.00, 0.45), (392.00, 0.50), (329.63, 0.62),
        (261.63, 0.80), (0, 0.35),
    ]),

    # Fase 06: Vingadores — Fanfarra heroica de Alan Silvestri (~28.8s)
    "fase_06": ("triangular", [
        (220.00, 0.42), (261.63, 0.42), (293.66, 0.48), (329.63, 0.85),
        (293.66, 0.42), (261.63, 0.42), (196.00, 0.55), (220.00, 0.90),
        (261.63, 0.48), (293.66, 0.48), (329.63, 0.60), (392.00, 0.90),
        (329.63, 1.10), (0, 0.35),
        (329.63, 0.42), (392.00, 0.42), (440.00, 0.48), (523.25, 0.90),
        (440.00, 0.42), (392.00, 0.42), (329.63, 0.55), (392.00, 0.90),
        (440.00, 0.48), (493.88, 0.48), (523.25, 0.60), (587.33, 0.90),
        (523.25, 1.15), (0, 0.35),
        (174.61, 0.48), (220.00, 0.48), (261.63, 0.55), (329.63, 0.80),
        (293.66, 0.48), (261.63, 0.48), (220.00, 0.60), (196.00, 0.85), (0, 0.35),
        (220.00, 0.45), (261.63, 0.45), (293.66, 0.50), (329.63, 0.80),
        (392.00, 0.55), (440.00, 0.60), (493.88, 0.70), (440.00, 1.45), (0, 0.50),
    ]),

    # Fase 07: Slasher — Arpejo em 5/4 de Halloween (John Carpenter) (~28.5s)
    "fase_07": ("senoidal", [
        (369.99, 0.20), (277.18, 0.20), (277.18, 0.20), (369.99, 0.20),
        (277.18, 0.20), (277.18, 0.20), (369.99, 0.20), (277.18, 0.20),
        (293.66, 0.26), (277.18, 0.26),
        (369.99, 0.20), (277.18, 0.20), (277.18, 0.20), (369.99, 0.20),
        (277.18, 0.20), (277.18, 0.20), (369.99, 0.20), (277.18, 0.20),
        (311.13, 0.26), (277.18, 0.26), (0, 0.25),
        (369.99, 0.20), (277.18, 0.20), (277.18, 0.20), (369.99, 0.20),
        (277.18, 0.20), (277.18, 0.20), (369.99, 0.20), (277.18, 0.20),
        (329.63, 0.26), (277.18, 0.26),
        (369.99, 0.20), (277.18, 0.20), (277.18, 0.20), (369.99, 0.20),
        (277.18, 0.20), (277.18, 0.20), (369.99, 0.20), (277.18, 0.20),
        (293.66, 0.26), (277.18, 0.26), (0, 0.25),
        (185.00, 0.45), (220.00, 0.45), (277.18, 0.55), (261.63, 0.60),
        (185.00, 0.45), (220.00, 0.45), (293.66, 0.55), (277.18, 0.75), (0, 0.35),
        (440.00, 0.20), (329.63, 0.20), (329.63, 0.20), (440.00, 0.20),
        (329.63, 0.20), (329.63, 0.20), (440.00, 0.20), (329.63, 0.20),
        (349.23, 0.26), (329.63, 0.26),
        (440.00, 0.20), (329.63, 0.20), (329.63, 0.20), (440.00, 0.20),
        (329.63, 0.20), (329.63, 0.20), (440.00, 0.20), (329.63, 0.20),
        (369.99, 0.26), (329.63, 0.26), (0, 0.25),
        (185.00, 0.45), (220.00, 0.45), (277.18, 0.55), (261.63, 0.60),
        (185.00, 0.45), (220.00, 0.45), (293.66, 0.55), (277.18, 0.75), (0, 0.35),
        (369.99, 0.20), (277.18, 0.20), (369.99, 0.20), (277.18, 0.20),
        (440.00, 0.40), (369.99, 0.48), (277.18, 1.35), (0, 0.55),
    ]),

    # Fase 08: Clube da Luta — Pixies Where Is My Mind (~28.5s)
    "fase_08": ("triangular", [
        (164.81, 0.52), (207.65, 0.52), (277.18, 0.65), (220.00, 0.70),
        (246.94, 0.52), (207.65, 0.52), (164.81, 0.65), (138.59, 0.75),
        (164.81, 0.52), (220.00, 0.52), (246.94, 0.65), (164.81, 0.95), (0, 0.35),
        (329.63, 0.52), (415.30, 0.52), (554.37, 0.65), (440.00, 0.70),
        (493.88, 0.52), (415.30, 0.52), (329.63, 0.65), (277.18, 0.75),
        (329.63, 0.52), (440.00, 0.52), (493.88, 0.65), (329.63, 0.95), (0, 0.35),
        (110.00, 0.55), (138.59, 0.55), (164.81, 0.70), (220.00, 0.80),
        (164.81, 0.55), (138.59, 0.55), (110.00, 0.70), (82.41, 0.95), (0, 0.35),
        (164.81, 0.52), (207.65, 0.52), (246.94, 0.65), (277.18, 0.75),
        (246.94, 0.55), (207.65, 0.62), (164.81, 0.70), (164.81, 1.45), (0, 0.50),
    ]),

    # Fase 09: Toy Story — Randy Newman You've Got a Friend in Me (~28.5s)
    "fase_09": ("senoidal", [
        (261.63, 0.50), (329.63, 0.50), (392.00, 0.58), (440.00, 0.58),
        (466.16, 0.45), (493.88, 0.50), (523.25, 0.90), (440.00, 0.58),
        (392.00, 0.65), (329.63, 0.58), (293.66, 0.58), (261.63, 1.05), (0, 0.45),
        (349.23, 0.50), (440.00, 0.50), (523.25, 0.58), (587.33, 0.65),
        (523.25, 0.58), (440.00, 0.58), (392.00, 0.65), (329.63, 0.58),
        (349.23, 0.58), (392.00, 0.65), (293.66, 0.58), (261.63, 1.05), (0, 0.45),
        (220.00, 0.58), (261.63, 0.58), (293.66, 0.65), (349.23, 0.85),
        (329.63, 0.58), (261.63, 0.58), (220.00, 0.65), (196.00, 0.95), (0, 0.45),
        (261.63, 0.50), (329.63, 0.50), (392.00, 0.58), (523.25, 0.90),
        (493.88, 0.58), (440.00, 0.65), (392.00, 0.75), (261.63, 1.65), (0, 0.55),
    ]),

    # Fase 10: Jurassic Park — Tema dos Dinossauros de John Williams (~28.5s)
    "fase_10": ("senoidal", [
        (246.94, 0.50), (220.00, 0.50), (246.94, 0.65), (261.63, 0.90),
        (246.94, 0.58), (220.00, 0.58), (196.00, 0.80), (164.81, 0.65),
        (220.00, 0.72), (196.00, 1.15), (0, 0.45),
        (329.63, 0.50), (293.66, 0.50), (329.63, 0.65), (349.23, 0.90),
        (329.63, 0.58), (293.66, 0.58), (261.63, 0.80), (220.00, 0.65),
        (293.66, 0.72), (261.63, 1.15), (0, 0.45),
        (130.81, 0.55), (164.81, 0.55), (196.00, 0.72), (246.94, 0.95),
        (220.00, 0.65), (196.00, 0.65), (164.81, 0.80), (146.83, 1.05), (0, 0.45),
        (196.00, 0.50), (246.94, 0.50), (293.66, 0.65), (392.00, 1.00),
        (329.63, 0.65), (261.63, 0.72), (220.00, 0.80), (196.00, 1.60), (0, 0.55),
    ]),

    # Fase 11: Street Fighter Boss — Synthwave de combate no Dojo (~28.6s)
    "fase_11": ("triangular", [
        (164.81, 0.38), (196.00, 0.38), (220.00, 0.45), (246.94, 0.54),
        (293.66, 0.48), (246.94, 0.42), (220.00, 0.48), (196.00, 0.54),
        (164.81, 0.42), (220.00, 0.48), (246.94, 0.54), (329.63, 0.90),
        (293.66, 0.42), (246.94, 0.52), (196.00, 0.60), (164.81, 1.05), (0, 0.35),
        (329.63, 0.38), (392.00, 0.38), (440.00, 0.45), (493.88, 0.54),
        (587.33, 0.48), (493.88, 0.42), (440.00, 0.48), (392.00, 0.54),
        (329.63, 0.42), (440.00, 0.48), (493.88, 0.54), (659.25, 0.90),
        (587.33, 0.42), (493.88, 0.52), (392.00, 0.60), (329.63, 1.05), (0, 0.35),
        (130.81, 0.45), (164.81, 0.45), (196.00, 0.52), (246.94, 0.68),
        (220.00, 0.45), (174.61, 0.52), (146.83, 0.60), (130.81, 1.00), (0, 0.35),
        (164.81, 0.38), (220.00, 0.38), (261.63, 0.45), (329.63, 0.68),
        (392.00, 0.52), (440.00, 0.60), (493.88, 0.68), (329.63, 1.45), (0, 0.50),
    ]),

    # Vitória Fanfarra: Acordes triunfantes e calorosos (~4.5s)
    "vitoria": ("senoidal", [
        (261.63, 0.28), (329.63, 0.28), (392.00, 0.32), (523.25, 0.60),
        (392.00, 0.32), (523.25, 0.85), (659.25, 0.45), (783.99, 1.25),
        (0, 0.30),
    ]),

    # Safe Room: Arpejos calmos e contemplativos de piano/synth (Resident Evil / Silent Hill / Alan Wake)
    "safe_room": ("senoidal", [
        (220.00, 0.65), (261.63, 0.65), (329.63, 0.75), (440.00, 1.10),
        (329.63, 0.70), (261.63, 0.70), (220.00, 1.20), (0, 0.40),
        (196.00, 0.65), (246.94, 0.65), (293.66, 0.75), (392.00, 1.10),
        (293.66, 0.70), (246.94, 0.70), (196.00, 1.20), (0, 0.40),
        (174.61, 0.65), (220.00, 0.65), (261.63, 0.75), (349.23, 1.10),
        (261.63, 0.70), (220.00, 0.70), (174.61, 1.20), (0, 0.40),
        (164.81, 0.65), (207.65, 0.65), (246.94, 0.75), (329.63, 1.10),
        (246.94, 0.70), (207.65, 0.70), (164.81, 1.40), (0, 0.50),
    ]),

    # Cena Final & Créditos: Tema nostálgico e triunfante de encerramento (~27.8s)
    "cena_final": ("senoidal", [
        (261.63, 0.40), (329.63, 0.40), (392.00, 0.45), (523.25, 0.75),
        (493.88, 0.40), (440.00, 0.40), (392.00, 0.65), (329.63, 0.55),
        (349.23, 0.40), (440.00, 0.40), (523.25, 0.50), (493.88, 0.45),
        (392.00, 0.80), (0, 0.30),
        (293.66, 0.40), (349.23, 0.40), (440.00, 0.45), (587.33, 0.75),
        (523.25, 0.40), (493.88, 0.40), (440.00, 0.60), (392.00, 0.55),
        (329.63, 0.40), (392.00, 0.40), (493.88, 0.50), (523.25, 0.85), (0, 0.30),
        (220.00, 0.42), (261.63, 0.42), (329.63, 0.48), (440.00, 0.70),
        (392.00, 0.42), (349.23, 0.42), (329.63, 0.65), (293.66, 0.55),
        (261.63, 0.42), (293.66, 0.42), (329.63, 0.48), (392.00, 0.65),
        (440.00, 0.48), (493.88, 0.50), (523.25, 0.90), (0, 0.35),
        (349.23, 0.42), (440.00, 0.42), (523.25, 0.48), (659.25, 0.80),
        (587.33, 0.45), (523.25, 0.45), (493.88, 0.55), (392.00, 0.70),
        (329.63, 0.45), (392.00, 0.45), (523.25, 1.05), (0, 0.45),
    ]),
}


class DicionarioTrilhas(dict):
    """Dicionário com síntese musical sob demanda para loops ricos de ~30 segundos."""
    def __init__(self, audio_manager: AudioManager):
        super().__init__()
        self._audio = audio_manager

    def __getitem__(self, chave: str) -> pygame.mixer.Sound:
        if not super().__contains__(chave):
            som = self._audio._sintetizar_trilha(chave)
            if som:
                super().__setitem__(chave, som)
        return super().__getitem__(chave)

    def get(self, chave: str, default=None) -> pygame.mixer.Sound | None:
        if not super().__contains__(chave):
            som = self._audio._sintetizar_trilha(chave)
            if som:
                super().__setitem__(chave, som)
        return super().get(chave, default)

    def __contains__(self, chave: object) -> bool:
        if isinstance(chave, str) and chave in PARTITURAS_BGM:
            return True
        return super().__contains__(chave)

    def keys(self):
        return PARTITURAS_BGM.keys()

    def __iter__(self):
        return iter(PARTITURAS_BGM.keys())

    def __len__(self) -> int:
        return len(PARTITURAS_BGM)


class AudioManager:
    def __init__(self) -> None:
        self.disponivel = False
        self.sons: dict[str, pygame.mixer.Sound] = {}
        self.ambiences: dict[str, pygame.mixer.Sound] = {}
        self.bgm_trilhas: dict[str, pygame.mixer.Sound] = {}
        self.canal_bgm: pygame.mixer.Channel | None = None
        self.canal_ambience: pygame.mixer.Channel | None = None
        self.canal_voz: pygame.mixer.Channel | None = None
        self.bgm_atual: str | None = None
        self.ambience_atual: str | None = None
        self.volume_geral: float = 0.7  # Multiplicador Master padrão (70%)
        self.volume_bgm: float = 0.7    # Volume BGM nativo padrão (70%)
        self.volume_sfx: float = 0.7    # Volume SFX nativo padrão (70%)
        self.ducking_ativo: bool = False
        self.ducking_fator: float = 1.0
        self.slowmo_duck_timer: float = 0.0
        self._dublagem_duck_ativo: bool = False
        self._cache_dublagens: dict[str, pygame.mixer.Sound | None] = {}
        self._ultimo_idx: dict[str, int] = {}

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            if pygame.mixer.get_init() is None:
                self.disponivel = False
                return
            pygame.mixer.set_num_channels(8)
            pygame.mixer.set_reserved(4)
            self.canal_bgm = pygame.mixer.Channel(0)
            self.canal_ambience = pygame.mixer.Channel(2)
            self.canal_voz = pygame.mixer.Channel(3)
            self.disponivel = True
            self._gerar_sons()
            self._gerar_ambience()
            self._gerar_bgm()
        except Exception:
            self.disponivel = False

    def _criar_som_buffer(self, amostras: list[float], volume: float = 1.0) -> pygame.mixer.Sound | None:
        """Converte lista de floats [-1.0, 1.0] em pygame.mixer.Sound calibrado para a taxa e canais reais."""
        if not self.disponivel:
            return None
        init = pygame.mixer.get_init()
        if init is None:
            return None
        mixer_rate = init[0]
        channels = init[2]
        ratio = max(1, round(mixer_rate / SAMPLE_RATE))

        raw = array.array("h")
        for a in amostras:
            val = max(-1.0, min(1.0, a))
            amostra_int = int(val * 32767 * volume)
            for _ in range(ratio):
                for _ in range(channels):
                    raw.append(amostra_int)
        try:
            return pygame.mixer.Sound(buffer=raw.tobytes())
        except Exception:
            return None

    def _onda(self, tipo: str, t: float, freq: float) -> float:
        """Gera forma de onda relaxante e suave (85% senoidal com harmônico sutil)."""
        fase = (t * freq) % 1.0
        if tipo == "senoidal":
            # Timbre aveludado e relaxante com leve harmônico de sino
            return math.sin(2.0 * math.pi * freq * t) * 0.88 + math.sin(4.0 * math.pi * freq * t) * 0.12
        elif tipo == "triangular":
            # Onda triangular suave (sem cantos ásperos)
            return (2.0 * abs(2.0 * fase - 1.0) - 1.0) * 0.75
        elif tipo == "quadrada":
            # Onda pseudo-quadrada filtrada suavemente (evita buzina estridente)
            return (math.sin(2.0 * math.pi * freq * t) + 0.33 * math.sin(6.0 * math.pi * freq * t)) * 0.65
        elif tipo == "ruido":
            return (random.random() * 2.0 - 1.0) * 0.35
        return 0.0

    def _gerar_melodia(self, notas_duracoes: list[tuple[float, float]], tipo: str = "senoidal") -> pygame.mixer.Sound | None:
        """Gera loop calmo e sereno (~28 a 30s) com envelopes suaves calibrados para os canais do mixer."""
        if not self.disponivel:
            return None
        init = pygame.mixer.get_init()
        mixer_rate = init[0] if init else SAMPLE_RATE
        channels = init[2] if init else 2
        ratio = max(1, round(mixer_rate / SAMPLE_RATE))
        actual_base_rate = mixer_rate / ratio

        raw = array.array("h")
        TWO_PI = 2.0 * math.pi
        FOUR_PI = 4.0 * math.pi
        SIX_PI = 6.0 * math.pi
        sin = math.sin

        for freq, dur in notas_duracoes:
            n_base = int(actual_base_rate * dur)
            if n_base <= 0:
                continue
            if freq <= 0:
                raw.extend([0] * (n_base * ratio * channels))
                continue

            inv_base = 1.0 / actual_base_rate
            inv_n = 1.0 / n_base
            f1 = TWO_PI * freq * inv_base
            f2 = FOUR_PI * freq * inv_base
            f3 = SIX_PI * freq * inv_base

            if ratio == 2 and channels == 2:
                chunk = [0] * (n_base * 4)
                idx = 0
                for i in range(n_base):
                    prog = i * inv_n
                    if prog < 0.10:
                        env = prog * 10.0
                    elif prog > 0.65:
                        env = max(0.0, (1.0 - prog) * 2.857)
                    else:
                        env = 1.0 - (prog - 0.10) * 0.25

                    if tipo == "senoidal":
                        onda = sin(f1 * i) * 0.88 + sin(f2 * i) * 0.12
                    elif tipo == "triangular":
                        fase = (i * inv_base * freq) % 1.0
                        onda = (2.0 * abs(2.0 * fase - 1.0) - 1.0) * 0.75
                    elif tipo == "quadrada":
                        onda = (sin(f1 * i) + 0.33 * sin(f3 * i)) * 0.65
                    else:
                        onda = 0.0

                    v = int(onda * env * 0.65 * 32767)
                    chunk[idx] = v
                    chunk[idx + 1] = v
                    chunk[idx + 2] = v
                    chunk[idx + 3] = v
                    idx += 4
                raw.extend(chunk)
            else:
                chunk = []
                for i in range(n_base):
                    prog = i * inv_n
                    if prog < 0.10:
                        env = prog * 10.0
                    elif prog > 0.65:
                        env = max(0.0, (1.0 - prog) * 2.857)
                    else:
                        env = 1.0 - (prog - 0.10) * 0.25

                    if tipo == "senoidal":
                        onda = sin(f1 * i) * 0.88 + sin(f2 * i) * 0.12
                    elif tipo == "triangular":
                        fase = (i * inv_base * freq) % 1.0
                        onda = (2.0 * abs(2.0 * fase - 1.0) - 1.0) * 0.75
                    elif tipo == "quadrada":
                        onda = (sin(f1 * i) + 0.33 * sin(f3 * i)) * 0.65
                    else:
                        onda = 0.0

                    v = int(onda * env * 0.65 * 32767)
                    for _ in range(ratio):
                        for _ in range(channels):
                            chunk.append(v)
                raw.extend(chunk)

        try:
            return pygame.mixer.Sound(buffer=raw.tobytes())
        except Exception:
            return None

    def _gerar_sons(self) -> None:
        # 1. Golpe / Ataque (com 3 variações de pitch para evitar repetição mecânica)
        dur_golpe = 0.08
        n_golpe = int(SAMPLE_RATE * dur_golpe)
        freqs_base = [210.0, 225.0, 240.0]
        for idx, f_base in enumerate(freqs_base):
            amostras_golpe = []
            for i in range(n_golpe):
                t = i / SAMPLE_RATE
                prog = i / n_golpe
                freq = f_base - (f_base * 0.5) * prog
                onda = math.sin(2.0 * math.pi * freq * t)
                envelope = math.exp(-14.0 * prog)
                amostras_golpe.append(onda * envelope * 0.65)
            som_g = self._criar_som_buffer(amostras_golpe, volume=1.0)
            if som_g:
                self.sons[f"golpe_{idx}"] = som_g
                if idx == 1:
                    self.sons["golpe"] = som_g

        # 2. Impacto ("thud" macio e acolchoado com ruído bem atenuado — banco anti-fadiga ±5%)
        dur_impacto = 0.09
        n_impacto = int(SAMPLE_RATE * dur_impacto)
        fatores_pitch = (0.95, 1.0, 1.05)
        for idx, fator_p in enumerate(fatores_pitch):
            amostras_impacto = []
            for i in range(n_impacto):
                t = i / SAMPLE_RATE
                prog = i / n_impacto
                onda_grave = math.sin(2.0 * math.pi * (110.0 * fator_p) * (1.0 - prog * 0.6) * t)
                ruido = (random.random() * 2.0 - 1.0) * 0.20
                envelope = math.exp(-18.0 * prog)
                amostras_impacto.append((onda_grave * 0.65 + ruido) * envelope * 0.70)
            som = self._criar_som_buffer(amostras_impacto, volume=1.0)
            if som:
                self.sons[f"impacto_{idx}"] = som
                if idx == 1:
                    self.sons["impacto"] = som

        # 3. Dano sofrido pelo jogador (pulso grave sutil e abafado 90Hz -> 45Hz)
        dur_dano = 0.14
        n_dano = int(SAMPLE_RATE * dur_dano)
        amostras_dano = []
        for i in range(n_dano):
            t = i / SAMPLE_RATE
            prog = i / n_dano
            freq = 90.0 - 45.0 * prog
            onda = math.sin(2.0 * math.pi * freq * t)
            envelope = math.exp(-10.0 * prog)
            amostras_dano.append(onda * envelope * 0.65)
        som = self._criar_som_buffer(amostras_dano, volume=1.0)
        if som:
            self.sons["dano_jogador"] = som

        # 4. Quebra de bloco com Picareta (farfalhar sutil de pedras)
        dur_quebra = 0.10
        n_quebra = int(SAMPLE_RATE * dur_quebra)
        amostras_quebra = []
        for i in range(n_quebra):
            prog = i / n_quebra
            ruido = (random.random() * 2.0 - 1.0) * 0.40
            envelope = math.exp(-15.0 * prog)
            amostras_quebra.append(ruido * envelope * 0.70)
        som = self._criar_som_buffer(amostras_quebra, volume=1.0)
        if som:
            self.sons["quebrar_bloco"] = som

        # 5. Coleta de Fragmento Dimensional (carrilhão suave e brilhante estilo sino zen)
        notas = [440.0, 523.25, 659.25, 783.99]
        dur_nota = 0.09
        amostras_frag = []
        for freq in notas:
            n_nota = int(SAMPLE_RATE * dur_nota)
            for i in range(n_nota):
                t = i / SAMPLE_RATE
                prog = i / n_nota
                onda = math.sin(2.0 * math.pi * freq * t) * 0.85 + math.sin(4.0 * math.pi * freq * t) * 0.15
                envelope = math.exp(-6.0 * prog)
                amostras_frag.append(onda * envelope * 0.65)
        som = self._criar_som_buffer(amostras_frag, volume=1.0)
        if som:
            self.sons["fragmento"] = som

        # 6. Teia do Homem-Aranha (deslize de linha suave e calmo)
        dur_teia = 0.10
        n_teia = int(SAMPLE_RATE * dur_teia)
        amostras_teia = []
        for i in range(n_teia):
            t = i / SAMPLE_RATE
            prog = i / n_teia
            freq = 240.0 + 380.0 * prog
            onda = math.sin(2.0 * math.pi * freq * t)
            envelope = math.exp(-12.0 * prog)
            amostras_teia.append(onda * envelope * 0.60)
        som = self._criar_som_buffer(amostras_teia, volume=1.0)
        if som:
            self.sons["teia"] = som

        # 7. Hazard / Dano ambiental (estalo sutil de advertência)
        dur_hazard = 0.10
        n_hazard = int(SAMPLE_RATE * dur_hazard)
        amostras_haz = []
        for i in range(n_hazard):
            t = i / SAMPLE_RATE
            prog = i / n_hazard
            onda = math.sin(2.0 * math.pi * 120.0 * t) * 0.4
            ruido = (random.random() * 2.0 - 1.0) * 0.25
            envelope = math.exp(-14.0 * prog)
            amostras_haz.append((ruido + onda) * envelope * 0.65)
        som = self._criar_som_buffer(amostras_haz, volume=1.0)
        if som:
            self.sons["hazard"] = som

        # 8. Fanfarra de Conquista Desbloqueada (Acorde arpejado sereno estilo sino cristalino)
        notas_conq = [(392.00, 0.10), (493.88, 0.10), (587.33, 0.12), (783.99, 0.28)]
        amostras_conq = []
        for freq, dur in notas_conq:
            n_n = int(SAMPLE_RATE * dur)
            for j in range(n_n):
                t = j / SAMPLE_RATE
                prog = j / n_n
                onda = math.sin(2.0 * math.pi * freq * t) * 0.88 + math.sin(4.0 * math.pi * freq * t) * 0.12
                envelope = math.exp(-5.0 * prog)
                amostras_conq.append(onda * envelope * 0.70)
        som_conq = self._criar_som_buffer(amostras_conq, volume=1.0)
        if som_conq:
            self.sons["conquista"] = som_conq

        # 9. Dash / Esquiva Rápida (swoosh aerodinâmico rápido 340Hz -> 180Hz — banco anti-fadiga ±5%)
        dur_dash = 0.08
        n_dash = int(SAMPLE_RATE * dur_dash)
        for idx, fator_p in enumerate(fatores_pitch):
            amostras_dash = []
            for i in range(n_dash):
                t = i / SAMPLE_RATE
                prog = i / n_dash
                freq = (340.0 - 160.0 * prog) * fator_p
                onda = math.sin(2.0 * math.pi * freq * t) * 0.6 + (random.random() * 2.0 - 1.0) * 0.4
                envelope = math.exp(-12.0 * prog)
                amostras_dash.append(onda * envelope * 0.65)
            som_dash = self._criar_som_buffer(amostras_dash, volume=1.0)
            if som_dash:
                self.sons[f"dash_{idx}"] = som_dash
                if idx == 1:
                    self.sons["dash"] = som_dash

        # 10. Fenda Dimensional / Spawn (pulso suave e místico: 180Hz -> 320Hz com leve seno)
        dur_fenda = 0.11
        n_fenda = int(SAMPLE_RATE * dur_fenda)
        amostras_fenda = []
        for i in range(n_fenda):
            t = i / SAMPLE_RATE
            prog = i / n_fenda
            freq = 160.0 + 120.0 * math.sin(prog * math.pi)
            onda = math.sin(2.0 * math.pi * freq * t) * 0.8 + math.sin(4.0 * math.pi * freq * t) * 0.2
            envelope = math.sin(prog * math.pi) * 0.85
            amostras_fenda.append(onda * envelope * 0.60)
        som_fenda = self._criar_som_buffer(amostras_fenda, volume=1.0)
        if som_fenda:
            self.sons["fenda"] = som_fenda

        # 11. Mascote do Freddy (risadinha mecânica 8-bit de animatrônico)
        amostras_freddy = []
        for f_tom in [220.0, 260.0, 196.0]:
            n_sub = int(SAMPLE_RATE * 0.04)
            for s in range(n_sub):
                t_s = s / SAMPLE_RATE
                p_s = s / n_sub
                onda = math.sin(2.0 * math.pi * f_tom * t_s) * 0.7 + (random.random() * 2.0 - 1.0) * 0.15
                env = math.exp(-8.0 * p_s)
                amostras_freddy.append(onda * env * 0.60)
        s_freddy = self._criar_som_buffer(amostras_freddy, volume=1.0)
        if s_freddy:
            self.sons["pet_freddy"] = s_freddy

        # 12. Mascote do Tails (zumbido veloz de hélice girando)
        dur_tails = 0.12
        n_tails = int(SAMPLE_RATE * dur_tails)
        amostras_tails = []
        for i in range(n_tails):
            t = i / SAMPLE_RATE
            p = i / n_tails
            freq = 440.0 + 160.0 * p
            tremolo = 1.0 + 0.3 * math.sin(2.0 * math.pi * 35.0 * t)
            onda = (2.0 * abs(2.0 * ((t * freq) % 1.0) - 1.0) - 1.0) * 0.65
            env = math.sin(p * math.pi) * tremolo
            amostras_tails.append(onda * env * 0.55)
        s_tails = self._criar_som_buffer(amostras_tails, volume=1.0)
        if s_tails:
            self.sons["pet_tails"] = s_tails

        # 13. Mascote do Woody (corda de brinquedo puxada com estalo retrô)
        dur_woody = 0.10
        n_woody = int(SAMPLE_RATE * dur_woody)
        amostras_woody = []
        for i in range(n_woody):
            t = i / SAMPLE_RATE
            p = i / n_woody
            freq = 320.0 + 80.0 * (1.0 - p)
            onda = math.sin(2.0 * math.pi * freq * t) * 0.75 + math.sin(4.0 * math.pi * freq * t) * 0.25
            estalo = (random.random() * 2.0 - 1.0) * 0.35 if p < 0.2 else 0.0
            env = math.exp(-12.0 * p)
            amostras_woody.append((onda + estalo) * env * 0.65)
        s_woody = self._criar_som_buffer(amostras_woody, volume=1.0)
        if s_woody:
            self.sons["pet_woody"] = s_woody

        # 14. Mascote de Dinossauro (mini rugido pré-histórico encorpado)
        dur_dino = 0.14
        n_dino = int(SAMPLE_RATE * dur_dino)
        amostras_dino = []
        for i in range(n_dino):
            t = i / SAMPLE_RATE
            p = i / n_dino
            freq = 95.0 - 45.0 * p
            onda_dente = (2.0 * ((t * freq) % 1.0) - 1.0) * 0.6
            ruido = (random.random() * 2.0 - 1.0) * 0.25
            env = math.sin(p * math.pi) * 0.85
            amostras_dino.append((onda_dente + ruido) * env * 0.65)
        s_dino = self._criar_som_buffer(amostras_dino, volume=1.0)
        if s_dino:
            self.sons["pet_dino"] = s_dino

        # 15. Boss K.O. Fatal (Estrondo cinematográfico: impacto pesado, grave caindo e estalo retrô)
        dur_ko = 0.38
        n_ko = int(SAMPLE_RATE * dur_ko)
        amostras_ko = []
        for i in range(n_ko):
            t = i / SAMPLE_RATE
            p = i / n_ko
            freq = 190.0 * (1.0 - p * 0.85)
            onda = (
                math.sin(2.0 * math.pi * freq * t) * 0.65
                + (2.0 * ((t * (freq * 0.5)) % 1.0) - 1.0) * 0.25
            )
            ruido = (random.random() * 2.0 - 1.0) * 0.45 if p < 0.25 else 0.0
            envelope = math.exp(-6.5 * p)
            amostras_ko.append((onda + ruido) * envelope * 0.90)
        s_ko = self._criar_som_buffer(amostras_ko, volume=1.0)
        if s_ko:
            self.sons["boss_ko"] = s_ko

        # 16. Boss Colapso Cósmico (glitch de energia instável com estalo e tremolo)
        dur_col = 0.20
        n_col = int(SAMPLE_RATE * dur_col)
        amostras_col = []
        for i in range(n_col):
            t = i / SAMPLE_RATE
            p = i / n_col
            freq = 420.0 + 260.0 * math.sin(2.0 * math.pi * 18.0 * t)
            onda = (
                math.sin(2.0 * math.pi * freq * t) * 0.55
                + (1.0 if math.sin(2.0 * math.pi * (freq * 0.5) * t) > 0 else -1.0) * 0.25
            )
            estalo = (random.random() * 2.0 - 1.0) * 0.35 if (i % 70 < 12) else 0.0
            envelope = (1.0 - p) * 0.85
            amostras_col.append((onda + estalo) * envelope * 0.70)
        s_col = self._criar_som_buffer(amostras_col, volume=1.0)
        if s_col:
            self.sons["boss_colapso"] = s_col

        # 17. Inimigo Derrotado (som simples, positivo e gratificante de sucesso 8-bit — banco anti-fadiga ±5%)
        # Duas notas ascendentes rápidas e suaves: Lá4 (440.0Hz) -> Mi5 (659.25Hz)
        notas_derrota = [(440.0, 0.045), (659.25, 0.065)]
        for idx, fator_p in enumerate(fatores_pitch):
            amostras_derrota = []
            for f_nota, dur_n in notas_derrota:
                f_ef = f_nota * fator_p
                n_samples = int(SAMPLE_RATE * dur_n)
                for s in range(n_samples):
                    t_s = s / SAMPLE_RATE
                    p_s = s / n_samples
                    onda = math.sin(2.0 * math.pi * f_ef * t_s) * 0.82 + math.sin(4.0 * math.pi * f_ef * t_s) * 0.18
                    env = math.exp(-6.5 * p_s)
                    amostras_derrota.append(onda * env * 0.55)
            s_derrota = self._criar_som_buffer(amostras_derrota, volume=1.0)
            if s_derrota:
                self.sons[f"inimigo_derrotado_{idx}"] = s_derrota
                if idx == 1:
                    self.sons["inimigo_derrotado"] = s_derrota

        # 18. Vozes Procedurais Retrô de Diálogos (Estilo Undertale / Animal Crossing)
        vozes_config = [
            ("voz_mclovin", 523.25, 0.045, "quadrada", 0.45),   # Agudo e animado
            ("voz_shadow", 110.00, 0.060, "quadrada", 0.55),    # Grave detuned sombrio
            ("voz_estranho", 146.83, 0.065, "senoidal", 0.60),  # Grave e místico
            ("voz_danilo", 329.63, 0.045, "triangular", 0.50),  # Tech sintetizado
            ("voz_gabriel", 392.00, 0.045, "triangular", 0.50), # Tech brilhante
            ("voz_joao", 293.66, 0.045, "senoidal", 0.50),     # Tech harmônico
            ("voz_narrador", 220.00, 0.050, "senoidal", 0.40),  # Calmo e neutro
        ]
        for nome_voz, f_tom, dur_v, t_onda, vol_v in vozes_config:
            n_s = int(SAMPLE_RATE * dur_v)
            amostras_v = []
            for s in range(n_s):
                t_s = s / SAMPLE_RATE
                p_s = s / n_s
                onda = self._onda(t_onda, t_s, f_tom)
                if nome_voz == "voz_shadow":
                    onda = onda * 0.65 + self._onda("triangular", t_s, f_tom * 0.97) * 0.35
                env = math.exp(-7.0 * p_s)
                amostras_v.append(onda * env * vol_v)
            s_voz = self._criar_som_buffer(amostras_v, volume=1.0)
            if s_voz:
                self.sons[nome_voz] = s_voz

        # 19. Mola de Impulso (Fase 5 - Sonic): Arpejo ascendente elástico 220Hz -> 660Hz
        dur_mola = 0.16
        n_mola = int(SAMPLE_RATE * dur_mola)
        amostras_mola = []
        for i in range(n_mola):
            t = i / SAMPLE_RATE
            p = i / n_mola
            freq = 220.0 + 440.0 * (p ** 0.7)
            tremolo = 1.0 + 0.25 * math.sin(2.0 * math.pi * 40.0 * t)
            onda = (math.sin(2.0 * math.pi * freq * t) * 0.7 + (2.0 * abs(2.0 * ((t * freq * 0.5) % 1.0) - 1.0) - 1.0) * 0.3)
            env = math.sin(p * math.pi) * tremolo
            amostras_mola.append(onda * env * 0.65)
        s_mola = self._criar_som_buffer(amostras_mola, volume=1.0)
        if s_mola:
            self.sons["mola"] = s_mola

        # 20. Pavio do Creeper (Fase 3 - Minecraft): Chiado de pólvora com estalidos
        dur_creeper = 0.22
        n_creeper = int(SAMPLE_RATE * dur_creeper)
        amostras_creeper = []
        for i in range(n_creeper):
            t = i / SAMPLE_RATE
            p = i / n_creeper
            ruido = (random.random() * 2.0 - 1.0) * 0.45
            seno_sutil = math.sin(2.0 * math.pi * 880.0 * t) * 0.15
            env = (0.5 + 0.5 * math.sin(p * math.pi * 8.0)) * 0.8
            amostras_creeper.append((ruido + seno_sutil) * env * 0.60)
        s_creeper = self._criar_som_buffer(amostras_creeper, volume=1.0)
        if s_creeper:
            self.sons["creeper_fuse"] = s_creeper

        # 21. Chute de Tijolo / Garrafa (Fase 1 - TLOU): Impacto seco de arremesso
        dur_chute = 0.12
        n_chute = int(SAMPLE_RATE * dur_chute)
        amostras_chute = []
        for i in range(n_chute):
            t = i / SAMPLE_RATE
            p = i / n_chute
            freq = 180.0 - 90.0 * p
            onda = math.sin(2.0 * math.pi * freq * t) * 0.6
            ruido = (random.random() * 2.0 - 1.0) * 0.35 if p < 0.35 else 0.0
            env = math.exp(-12.0 * p)
            amostras_chute.append((onda + ruido) * env * 0.70)
        s_chute = self._criar_som_buffer(amostras_chute, volume=1.0)
        if s_chute:
            self.sons["chute_tijolo"] = s_chute

        # 22. Perfect Dash (Esquiva Perfeita): Carrilhão cintilante cósmico estilo sino
        notas_pd = [(587.33, 0.04), (880.00, 0.06), (1174.66, 0.12)]
        amostras_pd = []
        for f_pd, dur_pd in notas_pd:
            n_sub_pd = int(SAMPLE_RATE * dur_pd)
            for s in range(n_sub_pd):
                t_s = s / SAMPLE_RATE
                p_s = s / n_sub_pd
                onda = math.sin(2.0 * math.pi * f_pd * t_s) * 0.85 + math.sin(4.0 * math.pi * f_pd * t_s) * 0.15
                env = math.exp(-6.0 * p_s)
                amostras_pd.append(onda * env * 0.65)
        s_pd = self._criar_som_buffer(amostras_pd, volume=1.0)
        if s_pd:
            self.sons["perfect_dash"] = s_pd

        # 23. Som de Vitória (Jingle Heroico Triunfante 8-Bit)
        notas_vit = [(261.63, 0.09), (329.63, 0.09), (392.00, 0.11), (523.25, 0.35)]
        amostras_vit = []
        for f_v, dur_v in notas_vit:
            n_v = int(SAMPLE_RATE * dur_v)
            for s in range(n_v):
                t_s = s / SAMPLE_RATE
                p_s = s / n_v
                # Timbre brilhante estilo trompete/sino 8-bit com harmônicos ricos
                onda = math.sin(2.0 * math.pi * f_v * t_s) * 0.70 + math.sin(4.0 * math.pi * f_v * t_s) * 0.20 + math.sin(6.0 * math.pi * f_v * t_s) * 0.10
                env = math.exp(-4.2 * p_s)
                amostras_vit.append(onda * env * 0.75)
        s_vit = self._criar_som_buffer(amostras_vit, volume=1.0)
        if s_vit:
            self.sons["vitoria"] = s_vit
            self.sons["som_vitoria"] = s_vit

        # 24. Som de Derrota (Jingle Fúnebre Melancólico 8-Bit Game Over)
        notas_der = [(392.00, 0.13), (369.99, 0.13), (349.23, 0.13), (329.63, 0.38)]
        amostras_der = []
        for f_d, dur_d in notas_der:
            n_d = int(SAMPLE_RATE * dur_d)
            for s in range(n_d):
                t_s = s / SAMPLE_RATE
                p_s = s / n_d
                # Pitch slide descendente expressivo na nota final
                f_efetiva = f_d * (1.0 - 0.28 * p_s) if f_d == 329.63 else f_d
                vibrato = 1.0 + 0.07 * math.sin(2.0 * math.pi * 12.0 * t_s)
                onda = (math.sin(2.0 * math.pi * f_efetiva * t_s) * 0.75 + math.sin(3.0 * math.pi * f_efetiva * t_s) * 0.25) * vibrato
                env = math.exp(-3.8 * p_s)
                amostras_der.append(onda * env * 0.70)
        s_der = self._criar_som_buffer(amostras_der, volume=1.0)
        if s_der:
            self.sons["derrota"] = s_der
            self.sons["som_derrota"] = s_der

        # 25. Explosão Retrô 8-Bit (Creeper / TNT / K.O.): Estrondo de ruído branco com sub-grave
        dur_exp = 0.35
        n_exp = int(SAMPLE_RATE * dur_exp)
        amostras_exp = []
        for i in range(n_exp):
            t = i / SAMPLE_RATE
            p = i / n_exp
            freq_grave = 110.0 - 70.0 * p
            onda_grave = math.sin(2.0 * math.pi * freq_grave * t) * 0.45
            ruido = (random.random() * 2.0 - 1.0) * 0.55
            env = math.exp(-8.0 * p)
            amostras_exp.append((onda_grave + ruido) * env * 0.85)
        s_exp = self._criar_som_buffer(amostras_exp, volume=1.0)
        if s_exp:
            self.sons["explosao"] = s_exp

        # 26. Deflect / Rebate Metálico de Projétil: "PING!" cristalino e ressonante
        dur_deflect = 0.12
        n_deflect = int(SAMPLE_RATE * dur_deflect)
        amostras_deflect = []
        for i in range(n_deflect):
            t = i / SAMPLE_RATE
            p = i / n_deflect
            onda_metal = math.sin(2.0 * math.pi * 920.0 * t) * 0.55 + math.sin(2.0 * math.pi * 1840.0 * t) * 0.35
            env = math.exp(-22.0 * p)
            amostras_deflect.append(onda_metal * env * 0.90)
        s_deflect = self._criar_som_buffer(amostras_deflect, volume=1.0)
        if s_deflect:
            self.sons["deflect"] = s_deflect

        # 27. Wall Splat: Impacto seco, encorpado e crocante de esmagamento contra a parede ("CRUNCH!")
        dur_splat = 0.15
        n_splat = int(SAMPLE_RATE * dur_splat)
        amostras_splat = []
        for i in range(n_splat):
            t = i / SAMPLE_RATE
            p = i / n_splat
            freq = 140.0 - 95.0 * p
            onda_grave = math.sin(2.0 * math.pi * freq * t) * 0.65
            ruido = (random.random() * 2.0 - 1.0) * (0.35 if p < 0.3 else 0.08)
            env = math.exp(-14.0 * p)
            amostras_splat.append((onda_grave + ruido) * env * 0.95)
        s_splat = self._criar_som_buffer(amostras_splat, volume=1.0)
        if s_splat:
            self.sons["wall_splat"] = s_splat

        # 28. Combo Milestone (5x / 10x / 15x / 25x): Arpejo arcade ascendente de estilo
        notas_cm = [(440.00, 0.045), (554.37, 0.050), (659.25, 0.085)]
        amostras_cm = []
        for f_cm, dur_cm in notas_cm:
            n_cm = int(SAMPLE_RATE * dur_cm)
            for s in range(n_cm):
                t_s = s / SAMPLE_RATE
                p_s = s / n_cm
                onda = math.sin(2.0 * math.pi * f_cm * t_s) * 0.78 + math.sin(4.0 * math.pi * f_cm * t_s) * 0.22
                env = math.exp(-5.5 * p_s)
                amostras_cm.append(onda * env * 0.72)
        s_cm = self._criar_som_buffer(amostras_cm, volume=1.0)
        if s_cm:
            self.sons["combo_milestone"] = s_cm

        # 29. Passo (caminhada leve 8-bit — banco anti-fadiga ±5%)
        dur_passo = 0.045
        n_passo = int(SAMPLE_RATE * dur_passo)
        for idx, fator_p in enumerate(fatores_pitch):
            amostras_passo = []
            for i in range(n_passo):
                t = i / SAMPLE_RATE
                p = i / n_passo
                freq = (135.0 - 45.0 * p) * fator_p
                onda = math.sin(2.0 * math.pi * freq * t) * 0.55
                ruido = (random.random() * 2.0 - 1.0) * 0.25
                env = math.exp(-20.0 * p)
                amostras_passo.append((onda + ruido) * env * 0.40)
            s_passo = self._criar_som_buffer(amostras_passo, volume=1.0)
            if s_passo:
                self.sons[f"passo_{idx}"] = s_passo
                if idx == 1:
                    self.sons["passo"] = s_passo

        # 30. Camadas de material para Sound Layering por arma (tocar_impacto_arma)
        # 30a. fake_id: estalo seco de papel/cartão plástico
        dur_fid = 0.07
        n_fid = int(SAMPLE_RATE * dur_fid)
        amostras_fid = []
        for i in range(n_fid):
            t = i / SAMPLE_RATE
            p = i / n_fid
            snap = math.sin(2.0 * math.pi * (620.0 - 240.0 * p) * t) * 0.35
            papel = (random.random() * 2.0 - 1.0) * (0.55 if p < 0.45 else 0.18)
            env = math.exp(-16.0 * p)
            amostras_fid.append((snap + papel) * env * 0.70)
        s_fid = self._criar_som_buffer(amostras_fid, volume=1.0)
        if s_fid:
            self.sons["camada_arma_fake_id"] = s_fid

        # 30b. faca: corte metálico agudo e veloz
        dur_faca = 0.085
        n_faca = int(SAMPLE_RATE * dur_faca)
        amostras_faca = []
        for i in range(n_faca):
            t = i / SAMPLE_RATE
            p = i / n_faca
            freq_m = 1480.0 - 520.0 * p
            metal = math.sin(2.0 * math.pi * freq_m * t) * 0.55 + math.sin(2.0 * math.pi * (freq_m * 1.5) * t) * 0.25
            hiss = (random.random() * 2.0 - 1.0) * 0.22
            env = math.exp(-18.0 * p)
            amostras_faca.append((metal + hiss) * env * 0.72)
        s_faca = self._criar_som_buffer(amostras_faca, volume=1.0)
        if s_faca:
            self.sons["camada_arma_faca"] = s_faca

        # 30c. lamina (Lâmina do Caos): aço pesado + crepitar de fogo
        dur_lam = 0.11
        n_lam = int(SAMPLE_RATE * dur_lam)
        amostras_lam = []
        for i in range(n_lam):
            t = i / SAMPLE_RATE
            p = i / n_lam
            aco = math.sin(2.0 * math.pi * (520.0 - 180.0 * p) * t) * 0.45 + math.sin(2.0 * math.pi * 1040.0 * t) * 0.20
            fogo = (random.random() * 2.0 - 1.0) * (0.45 * (1.0 - p * 0.5))
            env = math.exp(-11.0 * p)
            amostras_lam.append((aco + fogo) * env * 0.78)
        s_lam = self._criar_som_buffer(amostras_lam, volume=1.0)
        if s_lam:
            self.sons["camada_arma_lamina"] = s_lam

        # 30d. picareta: ressonância cristalina de diamante + cascalho de rocha
        dur_pic = 0.10
        n_pic = int(SAMPLE_RATE * dur_pic)
        amostras_pic = []
        for i in range(n_pic):
            t = i / SAMPLE_RATE
            p = i / n_pic
            cristal = math.sin(2.0 * math.pi * 1320.0 * t) * 0.45 + math.sin(2.0 * math.pi * 1980.0 * t) * 0.25
            rocha = (random.random() * 2.0 - 1.0) * (0.38 if p < 0.35 else 0.10)
            env = math.exp(-14.0 * p)
            amostras_pic.append((cristal + rocha) * env * 0.75)
        s_pic = self._criar_som_buffer(amostras_pic, volume=1.0)
        if s_pic:
            self.sons["camada_arma_picareta"] = s_pic

        # 31. Kill Blow Horda (finalização impactante de onda/horda)
        dur_kbh = 0.32
        n_kbh = int(SAMPLE_RATE * dur_kbh)
        amostras_kbh = []
        for i in range(n_kbh):
            t = i / SAMPLE_RATE
            p = i / n_kbh
            freq_sub = 160.0 * (1.0 - 0.70 * p)
            sub = math.sin(2.0 * math.pi * freq_sub * t) * 0.65
            brilho = math.sin(2.0 * math.pi * (440.0 + 220.0 * p) * t) * 0.30
            ruido = (random.random() * 2.0 - 1.0) * (0.40 if p < 0.22 else 0.05)
            env = math.exp(-6.0 * p)
            amostras_kbh.append((sub + brilho + ruido) * env * 0.88)
        s_kbh = self._criar_som_buffer(amostras_kbh, volume=1.0)
        if s_kbh:
            self.sons["kill_blow_horda"] = s_kbh

        # 32. Kill Blow Dimensão (finalização épica de dimensão/chefe)
        dur_kbd = 0.55
        n_kbd = int(SAMPLE_RATE * dur_kbd)
        amostras_kbd = []
        for i in range(n_kbd):
            t = i / SAMPLE_RATE
            p = i / n_kbd
            freq_sub = 130.0 * (1.0 - 0.72 * p)
            sub = math.sin(2.0 * math.pi * freq_sub * t) * 0.60
            acorde = (
                math.sin(2.0 * math.pi * 261.63 * t) * 0.22
                + math.sin(2.0 * math.pi * 392.00 * t) * 0.18
                + math.sin(2.0 * math.pi * 523.25 * t) * 0.18
            )
            ruido = (random.random() * 2.0 - 1.0) * (0.45 if p < 0.25 else 0.06)
            env = math.exp(-4.2 * p)
            amostras_kbd.append((sub + acorde + ruido) * env * 0.90)
        s_kbd = self._criar_som_buffer(amostras_kbd, volume=1.0)
        if s_kbd:
            self.sons["kill_blow_dimensao"] = s_kbd

    def _gerar_ambience(self) -> None:
        """Pré-sintetiza 5 loops ambientais espaciais de ~4.5s para reprodução contínua sem emendas."""
        if not self.disponivel or pygame.mixer.get_init() is None:
            return
        dur = 4.5
        n_total = int(SAMPLE_RATE * dur)
        sin = math.sin
        rand = random.random
        two_pi = 2.0 * math.pi
        fade_n = int(SAMPLE_RATE * 0.15)
        inv_fade = 1.0 / max(1, fade_n)

        def _aplicar_crossfade_loop(buf: list[float]) -> list[float]:
            for j in range(fade_n):
                f = j * inv_fade
                buf[j] *= f
                buf[-1 - j] *= f
            return buf

        # 1. amb_esporos_vento: vento suave + farfalhar orgânico de esporos
        buf_esp = []
        filtro = 0.0
        for i in range(n_total):
            t = i / SAMPLE_RATE
            mod = 0.55 + 0.45 * sin(two_pi * 0.35 * t)
            filtro = filtro * 0.92 + (rand() * 2.0 - 1.0) * 0.08
            brisa = sin(two_pi * 92.0 * t) * 0.08 * mod
            buf_esp.append((filtro * 1.8 * mod + brisa) * 0.35)
        s_esp = self._criar_som_buffer(_aplicar_crossfade_loop(buf_esp), volume=1.0)
        if s_esp:
            self.ambiences["amb_esporos_vento"] = s_esp

        # 2. amb_estatica_hum: zumbido elétrico de 60Hz + estática sutil de monitor
        buf_est = []
        for i in range(n_total):
            t = i / SAMPLE_RATE
            hum = sin(two_pi * 60.0 * t) * 0.25 + sin(two_pi * 120.0 * t) * 0.10
            est = (rand() * 2.0 - 1.0) * (0.14 if (i % 1900 < 240) else 0.05)
            buf_est.append((hum + est) * 0.35)
        s_est = self._criar_som_buffer(_aplicar_crossfade_loop(buf_est), volume=1.0)
        if s_est:
            self.ambiences["amb_estatica_hum"] = s_est

        # 3. amb_vento_veloz: rajada rápida de vento com modulação aerodinâmica
        buf_vv = []
        filtro_v = 0.0
        for i in range(n_total):
            t = i / SAMPLE_RATE
            rajada = 0.5 + 0.5 * sin(two_pi * 0.85 * t)
            filtro_v = filtro_v * 0.85 + (rand() * 2.0 - 1.0) * 0.15
            assobio = sin(two_pi * (280.0 + 70.0 * sin(two_pi * 0.4 * t)) * t) * 0.07 * rajada
            buf_vv.append((filtro_v * 1.4 * rajada + assobio) * 0.35)
        s_vv = self._criar_som_buffer(_aplicar_crossfade_loop(buf_vv), volume=1.0)
        if s_vv:
            self.ambiences["amb_vento_veloz"] = s_vv

        # 4. amb_chuva_tempestade: chuva contínua + trovão grave distante
        buf_ch = []
        filtro_c = 0.0
        for i in range(n_total):
            t = i / SAMPLE_RATE
            filtro_c = filtro_c * 0.78 + (rand() * 2.0 - 1.0) * 0.22
            trovao_env = max(0.0, sin(two_pi * 0.22 * t)) ** 4
            trovao = sin(two_pi * 48.0 * t) * 0.32 * trovao_env
            buf_ch.append((filtro_c * 0.95 + trovao) * 0.35)
        s_ch = self._criar_som_buffer(_aplicar_crossfade_loop(buf_ch), volume=1.0)
        if s_ch:
            self.ambiences["amb_chuva_tempestade"] = s_ch

        # 5. amb_dojo_energia: drone ressonante de energia chi/cósmica no dojo
        buf_dj = []
        for i in range(n_total):
            t = i / SAMPLE_RATE
            pulso = 0.75 + 0.25 * sin(two_pi * 0.5 * t)
            drone = sin(two_pi * 110.0 * t) * 0.28 + sin(two_pi * 165.0 * t) * 0.14 + sin(two_pi * 220.0 * t) * 0.08
            buf_dj.append(drone * pulso * 0.35)
        s_dj = self._criar_som_buffer(_aplicar_crossfade_loop(buf_dj), volume=1.0)
        if s_dj:
            self.ambiences["amb_dojo_energia"] = s_dj


    def _sintetizar_trilha(self, chave: str) -> pygame.mixer.Sound | None:
        """Sintetiza uma trilha específica a partir do catálogo de partituras de ~28-30 segundos."""
        dados = PARTITURAS_BGM.get(chave)
        if not dados:
            return None
        tipo, notas = dados
        return self._gerar_melodia(notas, tipo=tipo)

    def _gerar_bgm(self) -> None:
        """Inicializa catálogo de trilhas com síntese sob demanda e loops ricos de ~30s."""
        self.bgm_trilhas = DicionarioTrilhas(self)
        # Pré-sintetiza apenas o tema do menu para início imediato
        if "menu" in PARTITURAS_BGM:
            _ = self.bgm_trilhas["menu"]

    @staticmethod
    def _ganho_perceptual(vol: float) -> float:
        """
        Aplica curva perceptual logarítmica/quadrática clampada em [0.0, 1.0] (skill audio-design).
        A percepção auditiva humana de amplitude sonora é não-linear; elevar o ganho ao quadrado
        permite maior precisão nos volumes médios e baixos dos sliders.
        """
        v = max(0.0, min(1.0, float(vol)))
        return v * v

    def _aplicar_volume_bgm(self) -> None:
        """
        Aplica o volume da trilha no canal BGM combinando ganho perceptual e ducking ativo.
        Garante preservação do ducking caso o usuário altere os sliders de volume durante falas.
        """
        if not self.disponivel or not self.canal_bgm or pygame.mixer.get_init() is None:
            return
        try:
            ganho = (
                self._ganho_perceptual(self.volume_bgm)
                * self._ganho_perceptual(self.volume_geral)
                * self.ducking_fator
            )
            self.canal_bgm.set_volume(ganho)
        except Exception:
            pass

    def _aplicar_volume_ambience(self) -> None:
        """Aplica o volume de ambience no canal dedicado 2 usando o ganho de efeitos."""
        if not self.disponivel or not self.canal_ambience or pygame.mixer.get_init() is None:
            return
        try:
            ganho = (
                self._ganho_perceptual(self.volume_sfx)
                * self._ganho_perceptual(self.volume_geral)
                * 0.45
            )
            self.canal_ambience.set_volume(ganho)
        except Exception:
            pass

    def _aplicar_volume_voz(self) -> None:
        """Aplica o volume de dublagem no canal dedicado 3 usando o ganho perceptual de SFX."""
        if not self.disponivel or not self.canal_voz or pygame.mixer.get_init() is None:
            return
        try:
            ganho = min(
                1.0,
                self._ganho_perceptual(self.volume_sfx)
                * self._ganho_perceptual(self.volume_geral)
                * 1.9,
            )
            self.canal_voz.set_volume(ganho)
        except Exception:
            pass

    def duck_bgm(self, ativo: bool, fator: float = 0.60) -> None:
        """
        Sidechain Ducking de BGM (skill audio-design):
        Atenua o volume da música durante falas do Codec e slow-mo sem sobrescrever o volume base.
        """
        self.ducking_ativo = ativo
        self.ducking_fator = fator if ativo else 1.0
        self._aplicar_volume_bgm()

    def atualizar(self, dt: float) -> None:
        """Atualiza temporizadores transitórios de áudio (como ducking durante slow-mo e dublagem)."""
        voz_ativa = self.dublagem_ativa()
        if self.slowmo_duck_timer > 0.0:
            self.slowmo_duck_timer = max(0.0, self.slowmo_duck_timer - max(0.0, float(dt)))
            if self.slowmo_duck_timer <= 0.0 and not voz_ativa:
                self.duck_bgm(False)
        if self._dublagem_duck_ativo and not voz_ativa:
            self._dublagem_duck_ativo = False
            if self.slowmo_duck_timer <= 0.0:
                self.duck_bgm(False)

    def tocar(self, nome: str, variacao: bool = True) -> None:
        """Toca efeito sonoro com polifonia e seleção anti-repetição (_ultimo_idx) para evitar fadiga."""
        if not self.disponivel or pygame.mixer.get_init() is None:
            return
        chave_som = nome
        if variacao:
            candidatos = sorted(k for k in self.sons.keys() if k.startswith(f"{nome}_"))
            if len(candidatos) > 1:
                ultimo = self._ultimo_idx.get(nome, -1)
                opcoes = [i for i in range(len(candidatos)) if i != ultimo]
                idx_escolhido = random.choice(opcoes)
                self._ultimo_idx[nome] = idx_escolhido
                chave_som = candidatos[idx_escolhido]
            elif candidatos:
                chave_som = candidatos[0]

        som = self.sons.get(chave_som) or self.sons.get(nome)
        if som:
            try:
                fator_var = random.uniform(0.94, 1.04) if variacao else 1.0
                ganho_sfx = self._ganho_perceptual(self.volume_sfx) * self._ganho_perceptual(self.volume_geral)
                vol_final = max(0.0, min(1.0, ganho_sfx * fator_var))
                som.set_volume(vol_final)
                som.play()
            except Exception:
                pass

    def tocar_impacto_arma(self, arma: str = "fake_id") -> None:
        """Sound layering: combina o impacto base com a camada de material específica da arma."""
        if not self.disponivel or pygame.mixer.get_init() is None:
            return
        self.tocar("impacto", variacao=True)
        chave_norm = (arma or "fake_id").lower().strip()
        mapa_armas = {
            "fake_id": "camada_arma_fake_id",
            "carteira": "camada_arma_fake_id",
            "punhos": "camada_arma_fake_id",
            "faca": "camada_arma_faca",
            "lamina": "camada_arma_lamina",
            "lamina_caos": "camada_arma_lamina",
            "picareta": "camada_arma_picareta",
        }
        camada = mapa_armas.get(chave_norm, "camada_arma_fake_id")
        self.tocar(camada, variacao=True)

    def tocar_kill_blow(self, tipo: str = "horda", slowmo_timer: float = 0.0) -> None:
        """Toca SFX de finalização (horda/dimensão) e aplica duck_bgm transitório se houver slow-mo."""
        if not self.disponivel or pygame.mixer.get_init() is None:
            return
        chave = "kill_blow_dimensao" if tipo == "dimensao" else "kill_blow_horda"
        self.tocar(chave, variacao=False)
        if slowmo_timer > 0.0:
            self.duck_bgm(True, fator=0.45)
            self.slowmo_duck_timer = float(slowmo_timer)

    def tocar_ambience(self, fase: int | str) -> None:
        """Toca o loop ambiental correspondente à fase no canal reservado 2 (canal_ambience)."""
        if not self.disponivel or not self.canal_ambience or pygame.mixer.get_init() is None:
            return

        mapa_fases = {
            1: "amb_esporos_vento",
            2: "amb_vento_veloz",
            3: "amb_estatica_hum",
            4: "amb_estatica_hum",
            5: "amb_vento_veloz",
            6: "amb_dojo_energia",
            7: "amb_chuva_tempestade",
            8: "amb_estatica_hum",
            9: "amb_esporos_vento",
            10: "amb_chuva_tempestade",
            11: "amb_dojo_energia",
        }

        chave_amb: str | None = None
        if isinstance(fase, int):
            chave_amb = mapa_fases.get(fase)
        elif isinstance(fase, str):
            f_limpo = fase.strip().lower()
            if f_limpo in self.ambiences:
                chave_amb = f_limpo
            else:
                digitos = "".join(c for c in f_limpo if c.isdigit())
                if digitos:
                    chave_amb = mapa_fases.get(int(digitos))

        if not chave_amb or chave_amb not in self.ambiences:
            return
        if self.ambience_atual == chave_amb and self.canal_ambience.get_busy():
            return

        try:
            som_amb = self.ambiences[chave_amb]
            self.canal_ambience.stop()
            som_amb.set_volume(1.0)
            self.canal_ambience.play(som_amb, loops=-1)
            self._aplicar_volume_ambience()
            self.ambience_atual = chave_amb
        except Exception:
            pass

    def parar_ambience(self) -> None:
        """Interrompe o loop ambiental no canal dedicado 2."""
        if self.disponivel and self.canal_ambience and pygame.mixer.get_init() is not None:
            try:
                self.canal_ambience.stop()
            except Exception:
                pass
        self.ambience_atual = None

    def tocar_voz_dialogo(self, locutor: str) -> None:
        """Toca efeito sonoro procedural característico (estilo Undertale/Animal Crossing) por personagem."""
        loc = locutor.lower().strip()
        if "shadow" in loc:
            self.tocar("voz_shadow")
        elif "mclovin" in loc or "fogell" in loc:
            self.tocar("voz_mclovin")
        elif "estranho" in loc or "strange" in loc or "doutor" in loc or "doctor" in loc:
            self.tocar("voz_estranho")
        elif "danilo" in loc:
            self.tocar("voz_danilo")
        elif "gabriel" in loc:
            self.tocar("voz_gabriel")
        elif "joao" in loc or "joão" in loc:
            self.tocar("voz_joao")
        else:
            self.tocar("voz_narrador")

    def dublagem_ativa(self) -> bool:
        """Retorna True se o canal dedicado de dublagem está reproduzindo uma fala."""
        if not self.disponivel or not self.canal_voz or pygame.mixer.get_init() is None:
            return False
        try:
            return bool(self.canal_voz.get_busy())
        except Exception:
            return False

    def obter_caminho_dublagem(
        self,
        chave: str,
        cena: str = "cena_final",
        idioma: str | None = None,
    ) -> str:
        """Resolve o caminho absoluto do arquivo .ogg de dublagem para o idioma e cena informados."""
        if idioma is None:
            from idiomas import obter_idioma_atual
            lang = obter_idioma_atual()
        else:
            lang = str(idioma).strip().lower()
        if lang not in ("pt", "en"):
            lang = "pt"
        from recursos import caminho_absoluto
        rel = os.path.join("assets", "sounds", "vozes", lang, cena, f"{chave}.ogg")
        return caminho_absoluto(rel)

    def parar_dublagem(self) -> None:
        """Interrompe imediatamente qualquer dublagem ativa e restaura o ducking se não houver slow-mo."""
        if self.disponivel and self.canal_voz and pygame.mixer.get_init() is not None:
            try:
                self.canal_voz.stop()
            except Exception:
                pass
        if self._dublagem_duck_ativo:
            self._dublagem_duck_ativo = False
            if self.slowmo_duck_timer <= 0.0:
                self.duck_bgm(False)

    def tocar_dublagem(
        self,
        chave: str,
        locutor: str = "Narrador",
        cena: str = "cena_final",
        idioma: str | None = None,
    ) -> bool:
        """
        Reproduz dublagem .ogg em canal_voz dedicado com cache em memória e ducking de BGM.
        Faz fallback silencioso para tocar_voz_dialogo(locutor) se o arquivo não existir,
        estiver corrompido ou o mixer não estiver disponível.
        """
        self.parar_dublagem()
        if not self.disponivel or not self.canal_voz or pygame.mixer.get_init() is None:
            self.tocar_voz_dialogo(locutor)
            return False

        caminho = self.obter_caminho_dublagem(chave, cena=cena, idioma=idioma)
        if caminho not in self._cache_dublagens:
            som_carregado: pygame.mixer.Sound | None = None
            if os.path.isfile(caminho):
                try:
                    with open(caminho, "rb") as arq:
                        som_carregado = pygame.mixer.Sound(file=arq)
                except Exception:
                    som_carregado = None
            self._cache_dublagens[caminho] = som_carregado

        som = self._cache_dublagens.get(caminho)
        if som is None:
            self.tocar_voz_dialogo(locutor)
            return False

        try:
            som.set_volume(1.0)
            self.canal_voz.play(som)
            self._aplicar_volume_voz()
            self._dublagem_duck_ativo = True
            self.duck_bgm(True, 0.16)
            return True
        except Exception:
            self._dublagem_duck_ativo = False
            self.tocar_voz_dialogo(locutor)
            return False

    def tocar_bgm(self, nome: str, loop: bool = True) -> None:
        """Toca música de fundo temática no canal dedicado 0 em loop contínuo."""
        if not self.disponivel or not self.canal_bgm or pygame.mixer.get_init() is None:
            return
        if self.bgm_atual == nome and self.canal_bgm.get_busy():
            return  # Já está tocando esta música

        # Busca tema específico ou cai no tema geral
        trilha = self.bgm_trilhas.get(nome)
        if not trilha:
            # Tenta encontrar fase mais próxima ou fallback
            trilha = self.bgm_trilhas.get("fase_01") if "fase" in nome else self.bgm_trilhas.get("menu")
        if trilha:
            try:
                self.canal_bgm.stop()
                trilha.set_volume(1.0)
                self.canal_bgm.play(trilha, loops=-1 if loop else 0)
                self._aplicar_volume_bgm()
                self.bgm_atual = nome
            except Exception:
                pass

    def parar_bgm(self) -> None:
        """Interrompe a reprodução da música de fundo."""
        if self.disponivel and self.canal_bgm and pygame.mixer.get_init() is not None:
            try:
                self.canal_bgm.stop()
            except Exception:
                pass
        self.bgm_atual = None

    def tocar_arquivo_som(self, caminho: str, loop: bool = False) -> None:
        """Toca um arquivo de áudio externo (ex: intro_ato_1.ogg) no canal de áudio."""
        if not self.disponivel or not self.canal_bgm or pygame.mixer.get_init() is None:
            return
        try:
            self.canal_bgm.stop()
            snd = pygame.mixer.Sound(caminho)
            snd.set_volume(1.0)
            self.canal_bgm.play(snd, loops=-1 if loop else 0)
            self._aplicar_volume_bgm()
            self.bgm_atual = caminho
        except Exception:
            pass

    def definir_volume_geral(self, vol: float) -> None:
        """Define o volume geral (master) entre 0.0 e 1.0."""
        self.volume_geral = max(0.0, min(1.0, float(vol)))
        self._aplicar_volume_bgm()
        self._aplicar_volume_ambience()
        self._aplicar_volume_voz()

    def definir_volume_bgm(self, vol: float) -> None:
        self.volume_bgm = max(0.0, min(1.0, float(vol)))
        self._aplicar_volume_bgm()

    def definir_volume_sfx(self, vol: float) -> None:
        self.volume_sfx = max(0.0, min(1.0, float(vol)))
        self._aplicar_volume_ambience()
        self._aplicar_volume_voz()

    def obter_lista_trilhas(self) -> list[str]:
        """Retorna lista de nomes das trilhas de música disponíveis."""
        return list(self.bgm_trilhas.keys())

    def obter_lista_sfx(self) -> list[str]:
        """Retorna lista de nomes dos efeitos sonoros disponíveis."""
        return list(self.sons.keys())

    def obter_nomes_sons(self) -> list[str]:
        """Alias para obter_lista_sfx."""
        return self.obter_lista_sfx()


# Instância global reutilizável
_audio_instancia: AudioManager | None = None


def get_audio() -> AudioManager:
    global _audio_instancia
    if _audio_instancia is None:
        _audio_instancia = AudioManager()
    return _audio_instancia
