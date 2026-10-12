"""
Módulo de Áudio Retrô Procedural para McLovin: Multiverso 8-Bit.
Sintetiza efeitos sonoros e trilhas musicais chiptune (8-bit) em tempo real
via buffers nativos de onda (senoidais, quadradas, triangulares e ruído branco),
eliminando dependências de arquivos externos e garantindo áudio autêntico estilo NES.
Possui fallback gracioso silencioso caso o mixer não esteja disponível.
"""

from __future__ import annotations

import math
import random
import struct
import pygame

SAMPLE_RATE = 22050


class AudioManager:
    def __init__(self) -> None:
        self.disponivel = False
        self.sons: dict[str, pygame.mixer.Sound] = {}
        self.bgm_trilhas: dict[str, pygame.mixer.Sound] = {}
        self.canal_bgm: pygame.mixer.Channel | None = None
        self.bgm_atual: str | None = None
        self.volume_geral: float = 0.7  # Multiplicador Master padrão (70%)
        self.volume_bgm: float = 0.7    # Volume BGM nativo padrão (70%)
        self.volume_sfx: float = 0.7    # Volume SFX nativo padrão (70%)

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=2, buffer=512)
            pygame.mixer.set_num_channels(8)
            self.canal_bgm = pygame.mixer.Channel(0)
            self.disponivel = True
            self._gerar_sons()
            self._gerar_bgm()
        except Exception:
            self.disponivel = False

    def _criar_som_buffer(self, amostras: list[float], volume: float = 1.0) -> pygame.mixer.Sound | None:
        """Converte lista de floats [-1.0, 1.0] em pygame.mixer.Sound de 16-bit mono em volume nativo 100%."""
        if not self.disponivel:
            return None
        raw = bytearray()
        for a in amostras:
            val = max(-1.0, min(1.0, a))
            amostra_int = int(val * 32767 * volume)
            raw.extend(struct.pack("<h", amostra_int))
        try:
            return pygame.mixer.Sound(buffer=bytes(raw))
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
        """Gera loop calmo e sereno com envelopes suaves de sino/piano elétrico retrô."""
        amostras: list[float] = []
        for freq, dur in notas_duracoes:
            n_amostras = int(SAMPLE_RATE * dur)
            for i in range(n_amostras):
                t = i / SAMPLE_RATE
                prog = i / n_amostras
                # Envelope suave estilo sino/carrilhão: ataque gradual de 10% e decaimento exponencial tranquilo
                if prog < 0.10:
                    env = prog / 0.10
                elif prog > 0.65:
                    env = max(0.0, (1.0 - prog) / 0.35)
                else:
                    env = 1.0 - (prog - 0.10) * 0.25

                if freq > 0:
                    val = self._onda(tipo, t, freq) * env
                else:
                    val = 0.0  # Silêncio relaxante
                amostras.append(val * 0.65)
        return self._criar_som_buffer(amostras, volume=1.0)

    def _gerar_sons(self) -> None:
        # 1. Golpe / Ataque (deslocamento de ar suave e aveludado: 220Hz -> 110Hz)
        dur_golpe = 0.08
        n_golpe = int(SAMPLE_RATE * dur_golpe)
        amostras_golpe = []
        for i in range(n_golpe):
            t = i / SAMPLE_RATE
            prog = i / n_golpe
            freq = 220.0 - 110.0 * prog
            onda = math.sin(2.0 * math.pi * freq * t)
            envelope = math.exp(-14.0 * prog)
            amostras_golpe.append(onda * envelope * 0.65)
        som = self._criar_som_buffer(amostras_golpe, volume=1.0)
        if som:
            self.sons["golpe"] = som

        # 2. Impacto ("thud" macio e acolchoado com ruído bem atenuado)
        dur_impacto = 0.09
        n_impacto = int(SAMPLE_RATE * dur_impacto)
        amostras_impacto = []
        for i in range(n_impacto):
            t = i / SAMPLE_RATE
            prog = i / n_impacto
            onda_grave = math.sin(2.0 * math.pi * 110.0 * (1.0 - prog * 0.6) * t)
            ruido = (random.random() * 2.0 - 1.0) * 0.20
            envelope = math.exp(-18.0 * prog)
            amostras_impacto.append((onda_grave * 0.65 + ruido) * envelope * 0.70)
        som = self._criar_som_buffer(amostras_impacto, volume=1.0)
        if som:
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

        # 9. Dash / Esquiva Rápida (swoosh aerodinâmico rápido 340Hz -> 180Hz)
        dur_dash = 0.08
        n_dash = int(SAMPLE_RATE * dur_dash)
        amostras_dash = []
        for i in range(n_dash):
            t = i / SAMPLE_RATE
            prog = i / n_dash
            freq = 340.0 - 160.0 * prog
            onda = math.sin(2.0 * math.pi * freq * t) * 0.6 + (random.random() * 2.0 - 1.0) * 0.4
            envelope = math.exp(-12.0 * prog)
            amostras_dash.append(onda * envelope * 0.65)
        som_dash = self._criar_som_buffer(amostras_dash, volume=1.0)
        if som_dash:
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

        # 17. Inimigo Derrotado (som simples, positivo e gratificante de sucesso 8-bit)
        # Duas notas ascendentes rápidas e suaves: Lá4 (440.0Hz) -> Mi5 (659.25Hz)
        amostras_derrota = []
        notas_derrota = [(440.0, 0.045), (659.25, 0.065)]
        for f_nota, dur_n in notas_derrota:
            n_samples = int(SAMPLE_RATE * dur_n)
            for s in range(n_samples):
                t_s = s / SAMPLE_RATE
                p_s = s / n_samples
                onda = math.sin(2.0 * math.pi * f_nota * t_s) * 0.82 + math.sin(4.0 * math.pi * f_nota * t_s) * 0.18
                env = math.exp(-6.5 * p_s)
                amostras_derrota.append(onda * env * 0.55)
        s_derrota = self._criar_som_buffer(amostras_derrota, volume=1.0)
        if s_derrota:
            self.sons["inimigo_derrotado"] = s_derrota

        # 18. Vozes Procedurais Retrô de Diálogos (Estilo Undertale / Animal Crossing)
        vozes_config = [
            ("voz_mclovin", 523.25, 0.045, "quadrada", 0.45),   # Agudo e animado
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
                env = math.exp(-7.0 * p_s)
                amostras_v.append(onda * env * vol_v)
            s_voz = self._criar_som_buffer(amostras_v, volume=1.0)
            if s_voz:
                self.sons[nome_voz] = s_voz

    def _gerar_bgm(self) -> None:
        """Gera composições temáticas autênticas em chiptune retrô para as 11 dimensões."""
        # Tema do Menu: Arpejo cósmico tranquilo estilo Lofi / Caixinha de Música (Dó Maior sereno)
        trilha_menu = self._gerar_melodia([
            (261.63, 0.42), (329.63, 0.42), (392.00, 0.45), (493.88, 0.40),
            (440.00, 0.42), (392.00, 0.42), (329.63, 0.48), (261.63, 0.60),
            (0, 0.20),
        ], tipo="senoidal")
        if trilha_menu:
            self.bgm_trilhas["menu"] = trilha_menu

        # Fase 01 (The Last of Us): Dedilhado melancólico de violão em Mi menor (Gustavo Santaolalla)
        t1 = self._gerar_melodia([
            (164.81, 0.40), (196.00, 0.40), (220.00, 0.45), (246.94, 0.60),
            (220.00, 0.35), (196.00, 0.35), (164.81, 0.55), (146.83, 0.45),
            (123.47, 0.40), (130.81, 0.40), (146.83, 0.45), (164.81, 0.75),
            (0, 0.30),
        ], tipo="senoidal")
        if t1:
            self.bgm_trilhas["fase_01"] = t1

        # Fase 02 (God of War): Marcha nórdica épica e sombria em Ré menor (Bear McCreary)
        t2 = self._gerar_melodia([
            (146.83, 0.35), (138.59, 0.35), (146.83, 0.45), (174.61, 0.55),
            (164.81, 0.35), (146.83, 0.50), (110.00, 0.35), (146.83, 0.65),
            (174.61, 0.35), (196.00, 0.35), (220.00, 0.60), (196.00, 0.35),
            (174.61, 0.45), (146.83, 0.75),
            (0, 0.25),
        ], tipo="triangular")
        if t2:
            self.bgm_trilhas["fase_02"] = t2

        # Fase 03 (Minecraft): Arpejos pacíficos e meditativos de piano de bloco (C418 "Sweden")
        t3 = self._gerar_melodia([
            (369.99, 0.45), (440.00, 0.45), (493.88, 0.50), (587.33, 0.65),
            (554.37, 0.45), (440.00, 0.45), (369.99, 0.55), (293.66, 0.50),
            (329.63, 0.45), (369.99, 0.75),
            (0, 0.35),
        ], tipo="senoidal")
        if t3:
            self.bgm_trilhas["fase_03"] = t3

        # Fase 04 (FNAF): Caixinha de música de corda do Freddy Fazbear ("Toreador Song" de Bizet)
        t4 = self._gerar_melodia([
            (349.23, 0.28), (349.23, 0.28), (392.00, 0.28), (349.23, 0.28),
            (329.63, 0.28), (293.66, 0.28), (261.63, 0.45), (349.23, 0.35),
            (440.00, 0.35), (523.25, 0.55), (466.16, 0.30), (440.00, 0.30),
            (392.00, 0.60),
            (0, 0.25),
        ], tipo="senoidal")
        if t4:
            self.bgm_trilhas["fase_04"] = t4

        # Fase 05 (Sonic the Hedgehog): Chiptune alegre e veloz de colinas verdes (Green Hill Zone)
        t5 = self._gerar_melodia([
            (392.00, 0.20), (329.63, 0.20), (349.23, 0.20), (392.00, 0.25),
            (523.25, 0.40), (493.88, 0.25), (392.00, 0.30), (329.63, 0.25),
            (349.23, 0.25), (392.00, 0.35), (261.63, 0.50), (293.66, 0.22),
            (329.63, 0.22), (349.23, 0.40),
            (0, 0.18),
        ], tipo="senoidal")
        if t5:
            self.bgm_trilhas["fase_05"] = t5

        # Fase 06 (Vingadores): Fanfarra heróica épica e triunfal dos Vingadores (Alan Silvestri)
        t6 = self._gerar_melodia([
            (220.00, 0.30), (261.63, 0.30), (293.66, 0.35), (329.63, 0.60),
            (293.66, 0.30), (261.63, 0.30), (196.00, 0.40), (220.00, 0.65),
            (261.63, 0.35), (293.66, 0.35), (329.63, 0.45), (392.00, 0.65),
            (329.63, 0.80),
            (0, 0.25),
        ], tipo="triangular")
        if t6:
            self.bgm_trilhas["fase_06"] = t6

        # Fase 07 (Slasher / Halloween): Arpejo cromático hipnótico e arrepiante em 5/4 (John Carpenter)
        t7 = self._gerar_melodia([
            (369.99, 0.15), (277.18, 0.15), (277.18, 0.15), (369.99, 0.15),
            (277.18, 0.15), (277.18, 0.15), (369.99, 0.15), (277.18, 0.15),
            (293.66, 0.18), (277.18, 0.18),
            (369.99, 0.15), (277.18, 0.15), (277.18, 0.15), (369.99, 0.15),
            (277.18, 0.15), (277.18, 0.15), (369.99, 0.15), (277.18, 0.15),
            (311.13, 0.18), (277.18, 0.18),
            (0, 0.15),
        ], tipo="senoidal")
        if t7:
            self.bgm_trilhas["fase_07"] = t7

        # Fase 08 (Clube da Luta): Baixo alternativo e riff underground ("Where Is My Mind?" Pixies)
        t8 = self._gerar_melodia([
            (164.81, 0.35), (207.65, 0.35), (277.18, 0.45), (220.00, 0.50),
            (246.94, 0.35), (207.65, 0.35), (164.81, 0.45), (138.59, 0.55),
            (164.81, 0.35), (220.00, 0.35), (246.94, 0.45), (164.81, 0.65),
            (0, 0.20),
        ], tipo="triangular")
        if t8:
            self.bgm_trilhas["fase_08"] = t8

        # Fase 09 (Toy Story): Ragtime nostálgico e amigável ("You've Got a Friend in Me" Randy Newman)
        t9 = self._gerar_melodia([
            (261.63, 0.25), (329.63, 0.25), (392.00, 0.28), (440.00, 0.30),
            (466.16, 0.22), (493.88, 0.25), (523.25, 0.50), (440.00, 0.30),
            (392.00, 0.35), (329.63, 0.30), (293.66, 0.30), (261.63, 0.55),
            (0, 0.20),
        ], tipo="senoidal")
        if t9:
            self.bgm_trilhas["fase_09"] = t9

        # Fase 10 (Jurassic Park): Tema orquestral imponente dos Dinossauros (John Williams)
        t10 = self._gerar_melodia([
            (246.94, 0.30), (220.00, 0.30), (246.94, 0.40), (261.63, 0.55),
            (246.94, 0.35), (220.00, 0.35), (196.00, 0.50), (164.81, 0.40),
            (220.00, 0.45), (196.00, 0.70),
            (0, 0.25),
        ], tipo="senoidal")
        if t10:
            self.bgm_trilhas["fase_10"] = t10

        # Fase 11 (Street Fighter Boss): Synthwave marcial de arcade e arena de combate
        t11 = self._gerar_melodia([
            (164.81, 0.22), (196.00, 0.22), (220.00, 0.26), (246.94, 0.32),
            (293.66, 0.28), (246.94, 0.25), (220.00, 0.28), (196.00, 0.32),
            (164.81, 0.24), (220.00, 0.28), (246.94, 0.32), (329.63, 0.55),
            (293.66, 0.25), (246.94, 0.30), (196.00, 0.35), (164.81, 0.60),
            (0, 0.18),
        ], tipo="triangular")
        if t11:
            self.bgm_trilhas["fase_11"] = t11

        # Vitória Fanfarra: Acordes reconfortantes e triunfantes
        t_vit = self._gerar_melodia([
            (261.63, 0.22), (329.63, 0.22), (392.00, 0.25), (523.25, 0.50),
            (392.00, 0.25), (523.25, 0.65)
        ], tipo="senoidal")
        if t_vit:
            self.bgm_trilhas["vitoria"] = t_vit

    def tocar(self, nome: str) -> None:
        """Toca efeito sonoro com polifonia em canais secundários."""
        if not self.disponivel:
            return
        som = self.sons.get(nome)
        if som:
            try:
                som.set_volume(self.volume_sfx * self.volume_geral)
                som.play()
            except Exception:
                pass

    def tocar_voz_dialogo(self, locutor: str) -> None:
        """Toca efeito sonoro procedural característico (estilo Undertale/Animal Crossing) por personagem."""
        loc = locutor.lower().strip()
        if "mclovin" in loc or "fogell" in loc:
            self.tocar("voz_mclovin")
        elif "estranho" in loc or "strange" in loc or "doutor" in loc:
            self.tocar("voz_estranho")
        elif "danilo" in loc:
            self.tocar("voz_danilo")
        elif "gabriel" in loc:
            self.tocar("voz_gabriel")
        elif "joao" in loc or "joão" in loc:
            self.tocar("voz_joao")
        else:
            self.tocar("voz_narrador")

    def tocar_bgm(self, nome: str, loop: bool = True) -> None:
        """Toca música de fundo temática no canal dedicado 0 em loop contínuo."""
        if not self.disponivel or not self.canal_bgm:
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
                trilha.set_volume(self.volume_bgm * self.volume_geral)
                self.canal_bgm.play(trilha, loops=-1 if loop else 0)
                self.bgm_atual = nome
            except Exception:
                pass

    def parar_bgm(self) -> None:
        """Interrompe a reprodução da música de fundo."""
        if self.disponivel and self.canal_bgm:
            try:
                self.canal_bgm.stop()
            except Exception:
                pass
        self.bgm_atual = None

    def definir_volume_geral(self, vol: float) -> None:
        """Define o volume geral (master) entre 0.0 e 1.0."""
        self.volume_geral = max(0.0, min(1.0, vol))
        if self.canal_bgm:
            self.canal_bgm.set_volume(self.volume_bgm * self.volume_geral)

    def definir_volume_bgm(self, vol: float) -> None:
        self.volume_bgm = max(0.0, min(1.0, vol))
        if self.canal_bgm:
            self.canal_bgm.set_volume(self.volume_bgm * self.volume_geral)

    def definir_volume_sfx(self, vol: float) -> None:
        self.volume_sfx = max(0.0, min(1.0, vol))

    def obter_lista_trilhas(self) -> list[str]:
        """Retorna lista de nomes das trilhas de música disponíveis."""
        return list(self.bgm_trilhas.keys())

    def obter_lista_sfx(self) -> list[str]:
        """Retorna lista de nomes dos efeitos sonoros disponíveis."""
        return list(self.sons.keys())


# Instância global reutilizável
_audio_instancia: AudioManager | None = None


def get_audio() -> AudioManager:
    global _audio_instancia
    if _audio_instancia is None:
        _audio_instancia = AudioManager()
    return _audio_instancia
