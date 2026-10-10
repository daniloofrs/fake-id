"""
Testes unitários para o módulo de efeitos visuais e sanitização de cores (Pygame).
Garante que partículas, projéteis, números de dano e efeitos ambientais
nunca causem 'ValueError: invalid color' ao renderizar em Surface.
"""

from __future__ import annotations
import os
import unittest
os.environ["SDL_VIDEODRIVER"] = "dummy"
import pygame

pygame.init()
pygame.font.init()

from efeitos import (
    Particula,
    NumeroDano,
    ProjetilInimigo,
    ParticulaClima,
    FendaDimensional,
    GerenciadorEfeitos,
)


class TestEfeitosSanitizacaoCores(unittest.TestCase):
    def setUp(self) -> None:
        self.surface = pygame.Surface((320, 180), pygame.SRCALPHA)
        self.fonte = pygame.font.Font(None, 12)

    def test_particula_sanitiza_cores_invalidas(self) -> None:
        """Particula deve sanitizar cores negativas, floats e >255 sem lançar exceção ao desenhar."""
        cores_teste = [
            (-15, 230, 255),        # Vermelho negativo (caso exato do bug reportado)
            (300, -50, 999),        # Extremos fora de [0, 255]
            (120.7, 45.2, 210.9),   # Floats
            (-10, 0, 260, 300),     # RGBA fora de limites
        ]
        for cor in cores_teste:
            p = Particula(x=50, y=50, vx=1.0, vy=1.0, cor=cor, tamanho=2, tempo_vida=10)
            # Verifica que a cor interna é convertida em inteiros válidos [0, 255]
            for c in p.cor:
                self.assertIsInstance(c, int)
                self.assertGreaterEqual(c, 0)
                self.assertLessEqual(c, 255)
            # Desenha na surface - não pode lançar ValueError
            try:
                p.desenhar(self.surface)
            except ValueError as e:
                self.fail(f"Particula.desenhar falhou com cor {cor}: {e}")

    def test_criar_faiscas_impacto_cores_limites(self) -> None:
        """criar_faíscas_impacto nunca deve gerar valores negativos ou > 255 mesmo em cores limites."""
        gerenciador = GerenciadorEfeitos()
        cores_base = [
            (0, 230, 255),      # Cor da barreira do fragmento (que causava o crash)
            (0, 0, 0),          # Preto absoluto
            (255, 255, 255),    # Branco absoluto
            (10, 15, 20),       # Valores próximos a zero
            (255, 120, 30),     # Lâmina do Caos
            (255, 220, 80),     # Padrão
        ]

        for cor in cores_base:
            gerenciador.particulas.clear()
            # Gera 50 partículas para testar amplamente a dispersão aleatória
            gerenciador.criar_faíscas_impacto(100, 100, qtd=50, cor_base=cor)
            for p in gerenciador.particulas:
                for c in p.cor:
                    self.assertIsInstance(c, int, f"Canal de cor não é int: {c}")
                    self.assertGreaterEqual(c, 0, f"Canal de cor negativo gerado: {c} com cor_base {cor}")
                    self.assertLessEqual(c, 255, f"Canal de cor > 255 gerado: {c} com cor_base {cor}")
                # Testa desenhar na tela
                p.desenhar(self.surface)

    def test_numero_dano_sanitizacao(self) -> None:
        """NumeroDano deve desenhar sem erro mesmo com cores extremas."""
        nd = NumeroDano(60, 60, valor=25, cor=(-20, 300, 150))
        nd.desenhar(self.surface, self.fonte)
        for c in nd.cor:
            self.assertGreaterEqual(c, 0)
            self.assertLessEqual(c, 255)

    def test_projetil_inimigo_sanitizacao(self) -> None:
        """ProjetilInimigo deve desenhar sem erro mesmo com cores extremas."""
        proj = ProjetilInimigo(40, 40, vx=1, vy=0, dano=10, cor=(-10, 280, 50))
        proj.desenhar(self.surface)
        for c in proj.cor:
            self.assertGreaterEqual(c, 0)
            self.assertLessEqual(c, 255)

    def test_fenda_dimensional_ciclo_completo(self) -> None:
        """FendaDimensional deve atualizar e desenhar seu ciclo completo sem erro de cor."""
        fenda = FendaDimensional()
        fenda.iniciar()
        while fenda.ativa:
            fenda.atualizar()
            fenda.desenhar(self.surface)

    def test_particula_clima_todos_os_tipos(self) -> None:
        """Todos os tipos de clima devem desenhar perfeitamente sem erro."""
        tipos = ["esporos", "neve", "brasas", "vento", "chuva", "cosmico", "padrao"]
        for t in tipos:
            pc = ParticulaClima(160, 90, tipo=t)
            pc.desenhar(self.surface)


if __name__ == "__main__":
    unittest.main()
