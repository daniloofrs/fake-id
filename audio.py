"""
Módulo de Áudio Retrô Procedural para McLovin: Multiverso 8-Bit.
Sintetiza efeitos sonoros 8-bit em tempo real via buffers nativos de onda
(senoidais, quadradas, ruído branco), eliminando dependências de arquivos externos.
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

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=SAMPLE_RATE, size=-16, channels=1, buffer=512)
            self.disponivel = True
            self._gerar_sons()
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

        # 2. Impacto (estalo crocante de golpe bem-sucedido: ruído + tom 160Hz)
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
            onda = math.sin(2.0 * math.pi * freq * t) + 0.3 * ((random.random() * 2.0 - 1.0))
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
        notas = [523.25, 659.25, 783.99, 1046.50]  # Dó, Mi, Sol, Dó alto
        dur_nota = 0.07
        amostras_frag = []
        for freq in notas:
            n_nota = int(SAMPLE_RATE * dur_nota)
            for i in range(n_nota):
                t = i / SAMPLE_RATE
                onda = math.sin(2.0 * math.pi * freq * t)
                # harmônico suave
                onda += 0.3 * math.sin(2.0 * math.pi * (freq * 2) * t)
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

    def tocar(self, nome: str) -> None:
        """Toca o efeito sonoro de forma não-bloqueante se o mixer estiver disponível."""
        if not self.disponivel:
            return
        som = self.sons.get(nome)
        if som:
            try:
                som.play()
            except Exception:
                pass


# Instância global reutilizável
_audio_instancia: AudioManager | None = None


def get_audio() -> AudioManager:
    global _audio_instancia
    if _audio_instancia is None:
        _audio_instancia = AudioManager()
    return _audio_instancia
