"""
tests/test_codec_e_clima.py — Testes automatizados do Codec Multiversal e do Sistema de Clima.
"""

import os
import unittest
import pygame

# Inicialização sem display para ambiente de teste headless
os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()

import codec
import clima
import save
from player import Player
from ui import UI


class TestCodecEClima(unittest.TestCase):
    def setUp(self) -> None:
        self.surface = pygame.Surface((640, 360))
        self.ui = UI()

    def test_01_codec_conversa_dupla_11_fases(self) -> None:
        """Valida que todas as 11 fases possuem conversas em 2 atos no Codec."""
        gerenciador = codec.GerenciadorCodec()
        for f in range(1, 12):
            self.assertIn(f, codec.CONVERSAS_DIMENSOES, f"Fase {f} deve ter diálogo definido no Codec")
            falas = codec.CONVERSAS_DIMENSOES[f]
            self.assertEqual(len(falas), 2, f"Fase {f} deve ter exatamente 2 falas (Dr. Estranho + McLovin)")
            self.assertEqual(falas[0]["emissor"], "dr_estranho")
            self.assertEqual(falas[1]["emissor"], "mclovin")

            gerenciador.iniciar_conversa_dupla(f)
            self.assertTrue(gerenciador.ativo)
            self.assertIsNotNone(gerenciador.mensagem_atual)
            self.assertEqual(gerenciador.mensagem_atual["emissor"], "dr_estranho")

    def test_02_codec_avancar_e_fechar_interativo(self) -> None:
        """Valida avanço progressivo do Codec (typewriter -> próxima fala -> fechar)."""
        gerenciador = codec.GerenciadorCodec()
        gerenciador.iniciar_conversa_dupla(1)
        self.assertTrue(gerenciador.ativo)

        # 1º toque em [ESPAÇO]: adianta a digitação da 1ª fala
        gerenciador.avancar_ou_fechar()
        self.assertGreaterEqual(gerenciador.caracteres_revelados, len(gerenciador.mensagem_atual["texto"]) - 2)

        # 2º toque em [ESPAÇO]: passa para a 2ª fala (McLovin)
        gerenciador.avancar_ou_fechar()
        self.assertTrue(gerenciador.ativo)
        self.assertEqual(gerenciador.mensagem_atual["emissor"], "mclovin")

        # 3º toque: adianta texto do McLovin
        gerenciador.avancar_ou_fechar()
        self.assertGreaterEqual(gerenciador.caracteres_revelados, len(gerenciador.mensagem_atual["texto"]) - 2)

        # 4º toque: encerra transmissão
        gerenciador.avancar_ou_fechar()
        self.assertFalse(gerenciador.ativo)
        self.assertIsNone(gerenciador.mensagem_atual)

    def test_03_codec_alerta_hp_e_chamada_manual(self) -> None:
        """Valida gatilho de HP crítico com Danilo e chamada manual com tecla [C]."""
        gerenciador = codec.GerenciadorCodec()

        # Alerta de HP crítico
        disparou = gerenciador.disparar_alerta_vida_baixa(20, tick_atual=100)
        self.assertTrue(disparou)
        self.assertTrue(gerenciador.ativo)
        self.assertEqual(gerenciador.mensagem_atual["emissor"], "danilo")

        # Cooldown impede disparo consecutivo antes de 30s
        disparou_de_novo = gerenciador.disparar_alerta_vida_baixa(15, tick_atual=200)
        self.assertFalse(disparou_de_novo)

        # Chamada manual [C]
        gerenciador.disparar_chamada_manual()
        self.assertTrue(gerenciador.ativo)
        self.assertIn(gerenciador.mensagem_atual["emissor"], ("danilo", "gabriel", "joao", "dr_estranho"))

    def test_04_codec_desenho_sem_erros(self) -> None:
        """Valida renderização do Codec com retratos e fontes na surface virtual."""
        gerenciador = codec.GerenciadorCodec()
        gerenciador.iniciar_conversa_dupla(1)
        for _ in range(10):
            gerenciador.atualizar(1.0)
        # Não deve levantar exceções
        gerenciador.desenhar(self.surface, self.ui)

    def test_05_sistema_clima_11_perfis(self) -> None:
        """Valida todos os 11 perfis climáticos do SistemaClima e atualização de física."""
        clima_sys = clima.SistemaClima()
        for f in range(1, 12):
            clima_sys.iniciar_dimensao(f)
            self.assertEqual(clima_sys.dimensao_atual, f)
            self.assertGreater(len(clima_sys.pool), 0)

            # Simula 30 frames de atualização e desenho
            for _ in range(30):
                clima_sys.atualizar(1.0)
            clima_sys.desenhar(self.surface)

    def test_06_sistema_clima_toggle(self) -> None:
        """Valida que desabilitar o clima impede desenho de partículas."""
        clima_sys = clima.SistemaClima()
        clima_sys.habilitado = False
        clima_sys.atualizar(1.0)
        self.assertEqual(clima_sys.tick_interno, 0)

    def test_07_save_e_load_clima_dinamico(self) -> None:
        """Valida persistência e sanitização da opção clima_dinamico no save.py."""
        backup_save = None
        if os.path.exists("save.json"):
            with open("save.json", "rb") as f:
                backup_save = f.read()

        try:
            player = Player(40, 90)
            cfg_custom = {
                "screenshake": False,
                "clima_dinamico": False,
                "crt": "arcade",
            }
            res = save.salvar_progresso(
                fase_atual=1,
                fases_concluidas=[1],
                player=player,
                configuracoes=cfg_custom,
            )
            self.assertTrue(res)

            dados = save.carregar_progresso()
            self.assertIsNotNone(dados)
            self.assertFalse(dados["configuracoes"].get("clima_dinamico", True))
            self.assertEqual(dados["configuracoes"].get("crt"), "arcade")
        finally:
            if backup_save is not None:
                with open("save.json", "wb") as f:
                    f.write(backup_save)
            elif os.path.exists("save.json"):
                os.remove("save.json")


if __name__ == "__main__":
    unittest.main()
