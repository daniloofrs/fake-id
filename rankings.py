"""
rankings.py — Sistema de Speedrun, Métricas Arcade e Avaliação de Ranks (S/A/B/C)
para McLovin: Multiverso 8-Bit.

Calcula a eficiência do jogador em cada dimensão e na campanha completa,
considerando tempo, integridade física (dano sofrido) e inimigos neutralizados.
"""

from __future__ import annotations
from typing import Any

# Par times canônicos por fase (em segundos) para balizamento de Rank S
PAR_TIMES_FASE: dict[int, float] = {
    1: 30.0,   # The Last of Us
    2: 35.0,   # God of War
    3: 35.0,   # Minecraft
    4: 40.0,   # FNAF
    5: 25.0,   # Sonic (alta velocidade)
    6: 40.0,   # Vingadores
    7: 45.0,   # Slasher
    8: 35.0,   # Clube da Luta
    9: 35.0,   # Toy Story
    10: 45.0,  # Jurassic Park
    11: 55.0,  # Street Fighter (Chefe)
}


def formatar_tempo(segundos: float) -> str:
    """Formata tempo decorrido em precisão milimétrica MM:SS.ms (ex: 01:23.45)."""
    if segundos < 0:
        segundos = 0.0
    minutos = int(segundos // 60)
    segs = int(segundos % 60)
    centésimos = int((segundos - int(segundos)) * 100)
    return f"{minutos:02d}:{segs:02d}.{centésimos:02d}"


def calcular_rank(
    id_fase: int,
    tempo_segundos: float,
    dano_sofrido: int,
    inimigos_derrotados: int,
    inimigos_total: int,
) -> dict[str, Any]:
    """
    Avalia a performance da fase e retorna dicionário estruturado:
    - rank: 'S' | 'A' | 'B' | 'C'
    - pontos: int
    - tempo_segundos: float
    - tempo_formatado: str
    - dano_sofrido: int
    - no_damage: bool
    - abate_completo: bool
    - par_time: float
    """
    par = PAR_TIMES_FASE.get(id_fase, 35.0)
    no_damage = (dano_sofrido == 0)
    abate_completo = (inimigos_derrotados >= inimigos_total and inimigos_total > 0)

    # Base de pontos
    pontos = 10000

    # Bônus por rapidez em relação ao par time
    diff_tempo = par - tempo_segundos
    if diff_tempo > 0:
        # Terminou antes do par time: +80 pts por segundo economizado
        pontos += int(diff_tempo * 80)
    else:
        # Terminou depois: penalidade de 40 pts por segundo excedente
        pontos -= int(abs(diff_tempo) * 40)

    # Penalidade por dano sofrido
    pontos -= dano_sofrido * 25

    # Bônus especiais
    if no_damage:
        pontos += 3000
    if abate_completo:
        pontos += 1500

    pontos = max(500, pontos)

    # Atribuição estrita do Rank:
    # Rank S: Exige pelo menos 13.000 pontos (ou no-damage dentro de 1.2x do par time)
    if no_damage and tempo_segundos <= par * 1.25:
        rank = "S"
    elif pontos >= 13000:
        rank = "S"
    elif pontos >= 9500:
        rank = "A"
    elif pontos >= 6500:
        rank = "B"
    else:
        rank = "C"

    return {
        "id_fase": id_fase,
        "rank": rank,
        "pontos": pontos,
        "tempo_segundos": round(tempo_segundos, 2),
        "tempo_formatado": formatar_tempo(tempo_segundos),
        "dano_sofrido": dano_sofrido,
        "no_damage": no_damage,
        "abate_completo": abate_completo,
        "par_time": par,
    }


def calcular_rank_geral(historico_fases: dict[int, dict[str, Any]]) -> dict[str, Any]:
    """
    Consolida as 11 fases para a tela pós-créditos de avaliação final da campanha.
    """
    if not historico_fases:
        return {
            "rank_final": "C",
            "tempo_total_segundos": 0.0,
            "tempo_total_formatado": "00:00.00",
            "pontos_total": 0,
            "total_no_damage": 0,
            "total_danos": 0,
        }

    tempo_total = sum(d.get("tempo_segundos", 0.0) for d in historico_fases.values())
    pontos_total = sum(d.get("pontos", 0) for d in historico_fases.values())
    total_no_damage = sum(1 for d in historico_fases.values() if d.get("no_damage", False))
    total_danos = sum(d.get("dano_sofrido", 0) for d in historico_fases.values())

    pesos = {"S": 4, "A": 3, "B": 2, "C": 1}
    media_peso = sum(pesos.get(d.get("rank", "C"), 1) for d in historico_fases.values()) / max(1, len(historico_fases))

    if media_peso >= 3.7 and total_no_damage >= 4:
        rank_final = "S"
    elif media_peso >= 2.8:
        rank_final = "A"
    elif media_peso >= 1.8:
        rank_final = "B"
    else:
        rank_final = "C"

    return {
        "rank_final": rank_final,
        "tempo_total_segundos": round(tempo_total, 2),
        "tempo_total_formatado": formatar_tempo(tempo_total),
        "pontos_total": pontos_total,
        "total_no_damage": total_no_damage,
        "total_danos": total_danos,
        "fases_concluidas": len(historico_fases),
    }
