import os
import unittest
from unittest.mock import patch

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

pygame.init()
if pygame.display.get_surface() is None:
    pygame.display.set_mode((640, 360))

from animacao import Animacao, AnimadorSprite
from clima import SistemaClima as SistemaClimaAtmosfera
from efeitos import (
    GerenciadorEfeitos,
    PoeiraFrenagem,
    SistemaClima as SistemaClimaEfeitos,
    TransicaoRetro,
)


class TestS1Visuals(unittest.TestCase):
    def test_animacao_quadros_esq_precomputado_sem_flip_por_frame(self) -> None:
        surf_dir = pygame.Surface((16, 22), pygame.SRCALPHA)
        surf_dir.fill((0, 0, 0, 0))
        surf_dir.set_at((2, 5), (255, 200, 40, 255))

        anim = Animacao([surf_dir], ticks_por_quadro=4, loop=True)
        self.assertEqual(len(anim.quadros_esq), 1)
        # Pixel em x=2 espelhado horizontalmente em largura 16 vai para x=13
        self.assertEqual(anim.quadros_esq[0].get_at((13, 5))[:4], (255, 200, 40, 255))
        self.assertIs(anim.obter_quadro(0), surf_dir)
        self.assertIs(anim.obter_quadro(0, olhando_direita=False), anim.quadros_esq[0])

        animador = AnimadorSprite()
        animador.adicionar_animacao("idle", anim)
        animador.olhando_direita = False

        with patch("pygame.transform.flip", side_effect=AssertionError("flip por frame proibido!")):
            quadro = animador.obter_quadro_atual()
        self.assertIs(quadro, anim.quadros_esq[0])

    def test_relampago_surf_prealocada_zero_alloc(self) -> None:
        clima = SistemaClimaEfeitos()
        self.assertEqual(clima._surf_relampago.get_size(), (640, 360))
        clima.configurar_para_fase(10)
        clima.relampago_timer = 2

        tela = pygame.Surface((640, 360))
        tela.fill((10, 10, 20))
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no relâmpago!")):
            clima.desenhar(tela)

        self.assertGreater(tela.get_at((10, 10))[0], 10)

    def test_transicao_retro_mascara_prealocada_e_iris_centrada(self) -> None:
        trans = TransicaoRetro()
        self.assertEqual(trans._surf_mascara.get_size(), (640, 360))

        # Fallback para centro (320, 180) quando centro=None
        trans.iniciar(direcao="abrir", modo="iris", centro=None)
        self.assertEqual(trans.centro, (320, 180))

        # Íris centrada em (cx, cy) customizado
        trans.iniciar(direcao="abrir", modo="iris", centro=(120, 90), velocidade=0.25)
        trans.atualizar()  # progresso = 0.25

        tela = pygame.Surface((640, 360))
        tela.fill((50, 120, 200))
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface na TransicaoRetro!")):
            trans.desenhar(tela)

        # Centro da íris deve permanecer transparente (cor de fundo preservada)
        self.assertEqual(tela.get_at((120, 90))[:3], (50, 120, 200))
        # Canto distante deve estar coberto pela máscara preta
        self.assertEqual(tela.get_at((630, 350))[:3], (0, 0, 0))

        # Modo fade também deve ser zero-alloc
        trans.iniciar(direcao="fechar", modo="fade", velocidade=0.5)
        trans.atualizar()
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface no fade!")):
            trans.desenhar(tela)

    def test_poeira_frenagem_zero_alloc_e_ciclo_de_vida(self) -> None:
        ef = GerenciadorEfeitos()
        ef.criar_poeira_frenagem(200, 180, dir_x=-1.0, dir_y=0.0, qtd=5)
        self.assertEqual(len(ef.poeira_frenagem), 5)
        self.assertTrue(all(isinstance(p, PoeiraFrenagem) for p in ef.poeira_frenagem))

        tela = pygame.Surface((640, 360))
        fonte = pygame.font.Font(None, 16)
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface na poeira_frenagem!")):
            for p in ef.poeira_frenagem:
                p.desenhar(tela)

        # Avança até expirar todas as partículas
        for _ in range(30):
            ef.atualizar()
        self.assertEqual(len(ef.poeira_frenagem), 0)

    def test_clima_surf_grading_11_dimensoes_cache_zero_alloc(self) -> None:
        clima = SistemaClimaAtmosfera()
        self.assertEqual(clima.surf_grading.get_size(), (640, 360))

        # Warm-up do cache para todas as 11 dimensões
        gradings_1 = {fase: clima.obter_surf_grading(fase) for fase in range(1, 12)}
        for fase, surf in gradings_1.items():
            self.assertEqual(surf.get_size(), (640, 360), f"Grading da fase {fase} deve ser 640x360")

        tela = pygame.Surface((640, 360))
        with patch("pygame.Surface", side_effect=AssertionError("Alocação de pygame.Surface após warmup do grading!")):
            for fase in range(1, 12):
                surf2 = clima.obter_surf_grading(fase)
                self.assertIs(surf2, gradings_1[fase])
                clima.iniciar_dimensao(fase)
                self.assertIs(clima.surf_grading, gradings_1[fase])
                clima.desenhar(tela)


if __name__ == "__main__":
    unittest.main()
