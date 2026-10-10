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
        self.volume_bgm: float = 0.35
        self.volume_sfx: float = 0.55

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

    def _criar_som_buffer(self, amostras: list[float], volume: float = 0.5) -> pygame.mixer.Sound | None:
        """Converte lista de floats [-1.0, 1.0] em pygame.mixer.Sound de 16-bit mono."""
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
        """Gera forma de onda clássica 8-bit."""
        fase = (t * freq) % 1.0
        if tipo == "quadrada":
            return 0.8 if fase < 0.5 else -0.8
        elif tipo == "triangular":
            return 2.0 * abs(2.0 * fase - 1.0) - 1.0
        elif tipo == "senoidal":
            return math.sin(2.0 * math.pi * freq * t)
        elif tipo == "ruido":
            return random.random() * 2.0 - 1.0
        return 0.0

    def _gerar_melodia(self, notas_duracoes: list[tuple[float, float]], tipo: str = "quadrada") -> pygame.mixer.Sound | None:
        """Gera loop chiptune a partir de lista de tuplas (frequencia_hz, duracao_seg)."""
        amostras: list[float] = []
        for freq, dur in notas_duracoes:
            n_amostras = int(SAMPLE_RATE * dur)
            for i in range(n_amostras):
                t = i / SAMPLE_RATE
                prog = i / n_amostras
                # Envelope ADSR suave (ataque 5% e decaimento 15%)
                if prog < 0.05:
                    env = prog / 0.05
                elif prog > 0.85:
                    env = (1.0 - prog) / 0.15
                else:
                    env = 1.0

                if freq > 0:
                    val = self._onda(tipo, t, freq) * env
                else:
                    val = 0.0  # Pausa
                amostras.append(val * 0.4)
        return self._criar_som_buffer(amostras, volume=self.volume_bgm)

    def _gerar_sons(self) -> None:
        # 1. Golpe / Ataque (swoosh de onda quadrada rápida: 420Hz -> 180Hz)
        dur_golpe = 0.08
        n_golpe = int(SAMPLE_RATE * dur_golpe)
        amostras_golpe = []
        for i in range(n_golpe):
            t = i / SAMPLE_RATE
            freq = 420.0 - (420.0 - 180.0) * (i / n_golpe)
            onda = 1.0 if math.sin(2.0 * math.pi * freq * t) > 0 else -1.0
            envelope = 1.0 - (i / n_golpe)
            amostras_golpe.append(onda * envelope * 0.4)
        som = self._criar_som_buffer(amostras_golpe, volume=0.5)
        if som:
            self.sons["golpe"] = som

        # 2. Impacto (estalo crocante de golpe: ruído + tom 160Hz)
        dur_impacto = 0.10
        n_impacto = int(SAMPLE_RATE * dur_impacto)
        amostras_impacto = []
        for i in range(n_impacto):
            t = i / SAMPLE_RATE
            prog = i / n_impacto
            onda_grave = math.sin(2.0 * math.pi * 160.0 * (1.0 - prog * 0.5) * t)
            ruido = (random.random() * 2.0 - 1.0) * 0.6
            envelope = math.exp(-14.0 * prog)
            amostras_impacto.append((onda_grave * 0.5 + ruido) * envelope)
        som = self._criar_som_buffer(amostras_impacto, volume=0.6)
        if som:
            self.sons["impacto"] = som

        # 3. Dano sofrido pelo jogador (tom grave descendente 130Hz -> 50Hz)
        dur_dano = 0.16
        n_dano = int(SAMPLE_RATE * dur_dano)
        amostras_dano = []
        for i in range(n_dano):
            t = i / SAMPLE_RATE
            prog = i / n_dano
            freq = 130.0 - 80.0 * prog
            onda = math.sin(2.0 * math.pi * freq * t) + 0.3 * (random.random() * 2.0 - 1.0)
            envelope = 1.0 - prog
            amostras_dano.append(onda * envelope)
        som = self._criar_som_buffer(amostras_dano, volume=0.7)
        if som:
            self.sons["dano_jogador"] = som

        # 4. Quebra de bloco com Picareta (ruído de pedra quebrada)
        dur_quebra = 0.12
        n_quebra = int(SAMPLE_RATE * dur_quebra)
        amostras_quebra = []
        for i in range(n_quebra):
            prog = i / n_quebra
            ruido = random.random() * 2.0 - 1.0
            envelope = math.exp(-12.0 * prog)
            amostras_quebra.append(ruido * envelope)
        som = self._criar_som_buffer(amostras_quebra, volume=0.6)
        if som:
            self.sons["quebrar_bloco"] = som

        # 5. Coleta de Fragmento Dimensional (arpejo mágico: C5, E5, G5, C6)
        notas = [523.25, 659.25, 783.99, 1046.50]
        dur_nota = 0.07
        amostras_frag = []
        for freq in notas:
            n_nota = int(SAMPLE_RATE * dur_nota)
            for i in range(n_nota):
                t = i / SAMPLE_RATE
                onda = math.sin(2.0 * math.pi * freq * t) + 0.3 * math.sin(2.0 * math.pi * (freq * 2) * t)
                envelope = 1.0 - (i / n_nota) * 0.3
                amostras_frag.append(onda * envelope * 0.45)
        som = self._criar_som_buffer(amostras_frag, volume=0.6)
        if som:
            self.sons["fragmento"] = som

        # 6. Teia do Homem-Aranha (whistle sibilante ascendente rápido)
        dur_teia = 0.12
        n_teia = int(SAMPLE_RATE * dur_teia)
        amostras_teia = []
        for i in range(n_teia):
            t = i / SAMPLE_RATE
            prog = i / n_teia
            freq = 300.0 + 900.0 * prog
            onda = 0.7 * math.sin(2.0 * math.pi * freq * t) + 0.3 * (random.random() * 2.0 - 1.0)
            envelope = math.exp(-8.0 * prog)
            amostras_teia.append(onda * envelope * 0.4)
        som = self._criar_som_buffer(amostras_teia, volume=0.5)
        if som:
            self.sons["teia"] = som

        # 7. Hazard / Dano ambiental (chiado elétrico / estalo quente)
        dur_hazard = 0.14
        n_hazard = int(SAMPLE_RATE * dur_hazard)
        amostras_haz = []
        for i in range(n_hazard):
            t = i / SAMPLE_RATE
            prog = i / n_hazard
            ruido = (random.random() * 2.0 - 1.0) * 0.7
            onda = math.sin(2.0 * math.pi * 90.0 * t) * 0.4
            envelope = math.exp(-9.0 * prog)
            amostras_haz.append((ruido + onda) * envelope)
        som = self._criar_som_buffer(amostras_haz, volume=0.6)
        if som:
            self.sons["hazard"] = som

        # 8. Fanfarra de Conquista Desbloqueada (Arpejo ascendente C5 - E5 - G5 - C6)
        notas_conq = [(523.25, 0.07), (659.25, 0.07), (783.99, 0.08), (1046.50, 0.22)]
        amostras_conq = []
        for freq, dur in notas_conq:
            n_n = int(SAMPLE_RATE * dur)
            for j in range(n_n):
                t = j / SAMPLE_RATE
                prog = j / n_n
                onda = 1.0 if math.sin(2.0 * math.pi * freq * t) > 0 else -1.0
                envelope = 1.0 - (prog * 0.75)
                amostras_conq.append(onda * envelope * 0.35)
        som_conq = self._criar_som_buffer(amostras_conq, volume=0.6)
        if som_conq:
            self.sons["conquista"] = som_conq

    def _gerar_bgm(self) -> None:
        """Gera pequenas composições chiptune temáticas em loop para as fases e menu."""
        # Tema do Menu: Arpejo cósmico (C - E - G - B - C)
        trilha_menu = self._gerar_melodia([
            (261.63, 0.22), (329.63, 0.22), (392.00, 0.22), (493.88, 0.22),
            (523.25, 0.30), (392.00, 0.22), (329.63, 0.22), (0, 0.10),
        ], tipo="triangular")
        if trilha_menu:
            self.bgm_trilhas["menu"] = trilha_menu

        # Fase 01 (TLoU): Baixo melancólico lento
        t1 = self._gerar_melodia([
            (146.83, 0.35), (130.81, 0.35), (110.00, 0.50), (146.83, 0.35),
            (164.81, 0.35), (146.83, 0.40), (0, 0.15)
        ], tipo="triangular")
        if t1:
            self.bgm_trilhas["fase_01"] = t1

        # Fase 02 (GoW): Ritmo marcial em staccato
        t2 = self._gerar_melodia([
            (110.00, 0.15), (110.00, 0.15), (146.83, 0.20), (110.00, 0.15),
            (164.81, 0.25), (146.83, 0.20), (130.81, 0.25), (110.00, 0.30)
        ], tipo="quadrada")
        if t2:
            self.bgm_trilhas["fase_02"] = t2

        # Fase 03 (Minecraft): Arpejos calmos estilo 8-bit
        t3 = self._gerar_melodia([
            (329.63, 0.25), (392.00, 0.25), (440.00, 0.30), (329.63, 0.25),
            (261.63, 0.35), (293.66, 0.25), (329.63, 0.40), (0, 0.15)
        ], tipo="senoidal")
        if t3:
            self.bgm_trilhas["fase_03"] = t3

        # Fase 05 (Sonic): Acelerado e vibrante (160 BPM)
        t5 = self._gerar_melodia([
            (440.00, 0.10), (493.88, 0.10), (523.25, 0.12), (587.33, 0.12),
            (659.25, 0.15), (587.33, 0.10), (523.25, 0.10), (440.00, 0.15),
            (392.00, 0.12), (440.00, 0.20), (0, 0.08)
        ], tipo="quadrada")
        if t5:
            self.bgm_trilhas["fase_05"] = t5

        # Fase 11 (Street Fighter Boss): Arcade battle theme empolgante
        t11 = self._gerar_melodia([
            (220.00, 0.12), (220.00, 0.12), (329.63, 0.15), (293.66, 0.12),
            (220.00, 0.12), (440.00, 0.18), (392.00, 0.15), (329.63, 0.15),
            (293.66, 0.12), (261.63, 0.15), (220.00, 0.25), (0, 0.08)
        ], tipo="quadrada")
        if t11:
            self.bgm_trilhas["fase_11"] = t11

        # Vitória Fanfarra
        t_vit = self._gerar_melodia([
            (392.00, 0.10), (523.25, 0.10), (659.25, 0.12), (783.99, 0.25),
            (659.25, 0.12), (783.99, 0.40)
        ], tipo="quadrada")
        if t_vit:
            self.bgm_trilhas["vitoria"] = t_vit

    def tocar(self, nome: str) -> None:
        """Toca efeito sonoro com polifonia em canais secundários."""
        if not self.disponivel:
            return
        som = self.sons.get(nome)
        if som:
            try:
                som.set_volume(self.volume_sfx)
                som.play()
            except Exception:
                pass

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
                trilha.set_volume(self.volume_bgm)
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

    def definir_volume_bgm(self, vol: float) -> None:
        self.volume_bgm = max(0.0, min(1.0, vol))
        if self.canal_bgm:
            self.canal_bgm.set_volume(self.volume_bgm)

    def definir_volume_sfx(self, vol: float) -> None:
        self.volume_sfx = max(0.0, min(1.0, vol))


# Instância global reutilizável
_audio_instancia: AudioManager | None = None


def get_audio() -> AudioManager:
    global _audio_instancia
    if _audio_instancia is None:
        _audio_instancia = AudioManager()
    return _audio_instancia
