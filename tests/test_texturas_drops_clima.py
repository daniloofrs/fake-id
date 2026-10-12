import os
import unittest
import pygame

os.environ["SDL_VIDEODRIVER"] = "dummy"
pygame.init()
pygame.display.set_mode((1, 1))

from player import Player
from enemy import Enemy
from efeitos import GerenciadorEfeitos, ItemDrop, SistemaClima, ParticulaClima, Pegada
from recursos import carregar_sprite, carregar_fundo, carregar_textura_obstaculo
from main import carregar_dados_fase


class TestTexturasDropsClima(unittest.TestCase):
    def test_todos_os_sprites_das_11_fases_existem_e_carregam(self):
        """Verifica se cada uma das 11 fases possui sprites válidos para seus inimigos."""
        for num_fase in range(1, 12):
            dados = carregar_dados_fase(num_fase)
            inimigos = dados.get("inimigos", [])
            self.assertTrue(len(inimigos) > 0, f"Fase {num_fase} sem inimigos")
            for ini in inimigos:
                caminho = ini.get("sprite")
                self.assertIsNotNone(caminho, f"Fase {num_fase} possui inimigo sem sprite")
                self.assertTrue(os.path.exists(caminho), f"Arquivo de sprite não encontrado: {caminho}")
                surf = carregar_sprite(caminho, 22)
                self.assertIsNotNone(surf, f"Falha ao carregar sprite: {caminho}")
                self.assertGreater(surf.get_width(), 0)
                self.assertGreater(surf.get_height(), 0)

    def test_texturas_chao_das_11_fases_existem_e_carregam(self):
        """Verifica se 100% das 11 fases possuem background_image válido e cobrem 640x360."""
        for num_fase in range(1, 12):
            dados = carregar_dados_fase(num_fase)
            caminho_bg = dados.get("background_image")
            self.assertIsNotNone(caminho_bg, f"Fase {num_fase} não possui background_image definido")
            self.assertTrue(os.path.exists(caminho_bg), f"Textura de chão não encontrada para Fase {num_fase}: {caminho_bg}")
            surf = carregar_fundo(caminho_bg)
            self.assertIsNotNone(surf, f"Falha ao carregar textura de chão da Fase {num_fase}")
            self.assertEqual(surf.get_size(), (640, 360), f"Textura da Fase {num_fase} não possui resolução 640x360")

    def test_paredes_e_bordas_harmonizadas_das_11_fases(self):
        """Verifica se todas as fases possuem cor_parede e cor_borda válidas no schema."""
        for num_fase in range(1, 12):
            dados = carregar_dados_fase(num_fase)
            cor_parede = dados.get("cor_parede")
            cor_borda = dados.get("cor_borda")
            self.assertIsNotNone(cor_parede, f"Fase {num_fase} sem cor_parede")
            self.assertIsNotNone(cor_borda, f"Fase {num_fase} sem cor_borda")
            self.assertEqual(len(cor_parede), 3)
            self.assertEqual(len(cor_borda), 3)

    def test_texturas_obstaculos_das_11_fases_e_bloco_destrutivel(self):
        """Verifica se 100% das 11 fases possuem textura_obstaculo válida de 24x24 e bloco destrutível."""
        for num_fase in range(1, 12):
            dados = carregar_dados_fase(num_fase)
            caminho_obs = dados.get("textura_obstaculo")
            self.assertIsNotNone(caminho_obs, f"Fase {num_fase} não possui textura_obstaculo definida")
            self.assertTrue(os.path.exists(caminho_obs), f"Textura de obstáculo da Fase {num_fase} não existe: {caminho_obs}")
            surf = carregar_textura_obstaculo(caminho_obs)
            self.assertIsNotNone(surf, f"Falha ao carregar textura de obstáculo da Fase {num_fase}")
            self.assertEqual(surf.get_size(), (24, 24), f"Textura de obstáculo da Fase {num_fase} não possui tamanho 24x24")

        # Validação do bloco destrutível
        caminho_bloco = "assets/obstaculos/bloco_destrutivel.png"
        self.assertTrue(os.path.exists(caminho_bloco), "Bloco destrutível não existe no disco")
        surf_bloco = carregar_textura_obstaculo(caminho_bloco)
        self.assertIsNotNone(surf_bloco, "Falha ao carregar textura do bloco destrutível")
        self.assertEqual(surf_bloco.get_size(), (24, 24))

    def test_sprites_dos_tres_drops_existem_e_carregam(self):
        """Verifica se os 3 drops (cerveja, energético, escudo) existem e carregam."""
        for tipo in ("cerveja", "energetico", "escudo"):
            caminho = f"assets/sprites/drop_{tipo}.png"
            self.assertTrue(os.path.exists(caminho), f"Sprite do drop {tipo} não existe")
            surf = carregar_sprite(caminho, 16)
            self.assertIsNotNone(surf, f"Falha ao carregar sprite do drop {tipo}")
            self.assertGreater(surf.get_width(), 0)

    def test_mecanica_cura_player(self):
        """Testa método curar() do jogador."""
        p = Player(100, 100)
        p.vida = 50
        curado = p.curar(15)
        self.assertEqual(curado, 15)
        self.assertEqual(p.vida, 65)

        # Não deve ultrapassar vida_max
        p.curar(100)
        self.assertEqual(p.vida, p.vida_max)

    def test_mecanica_escudo_bloqueio(self):
        """Testa se o escudo bloqueia 100% de um golpe e é consumido."""
        p = Player(100, 100)
        p.vida = 80
        p.escudo_ativo = True

        retorno = p.tomar_dano(25)
        self.assertEqual(retorno, -1, "Dano deveria retornar -1 (bloqueado)")
        self.assertEqual(p.vida, 80, "Vida do jogador não deveria diminuir com escudo")
        self.assertFalse(p.escudo_ativo, "Escudo deveria ter sido consumido")
        self.assertGreater(p.invulneravel_timer, 0, "Deveria conceder frames de invulnerabilidade")

        # Próximo dano sem escudo deve causar dano normal
        p.invulneravel_timer = 0
        retorno2 = p.tomar_dano(20)
        self.assertGreater(retorno2, 0)
        self.assertLess(p.vida, 80)

    def test_mecanica_boost_velocidade(self):
        """Testa se boost_vel_timer aumenta a velocidade do jogador."""
        p = Player(100, 100)
        vel_base = p.vel
        p.boost_vel_timer = 300

        teclas = {pygame.K_d: True}
        p.processar_input(teclas, [])
        # Deslocamento deve ter sido 1.5 * 1.30 * 2.0 = 3.9 px (escala 640x360)
        self.assertAlmostEqual(p.x, 100 + vel_base * 1.30 * 2.0, places=1)

        # Decremento no atualizar
        p.atualizar()
        self.assertEqual(p.boost_vel_timer, 299)

    def test_item_drop_ciclo_de_vida(self):
        """Testa a classe ItemDrop."""
        drop = ItemDrop(160, 90, "cerveja")
        self.assertTrue(drop.ativo)
        self.assertEqual(drop.tipo, "cerveja")
        y_inicial = drop.rect.centery
        drop.atualizar()
        self.assertEqual(drop.tempo_vida, 419)

        # Simula expiração
        drop.tempo_vida = 1
        drop.atualizar()
        self.assertFalse(drop.ativo)

    def test_gerenciador_efeitos_drops(self):
        """Testa integração de drops no GerenciadorEfeitos."""
        efeitos = GerenciadorEfeitos()
        efeitos.criar_drop(50, 50, "escudo")
        self.assertEqual(len(efeitos.drops), 1)
        efeitos.atualizar()
        self.assertEqual(len(efeitos.drops), 1)
        efeitos.limpar_drops()
        self.assertEqual(len(efeitos.drops), 0)

    def test_clima_para_todas_as_11_fases(self):
        """Verifica se todas as 11 fases configuram clima ativo e partículas."""
        clima = SistemaClima()
        for fase in range(1, 12):
            clima.configurar_para_fase(fase)
            self.assertNotEqual(clima.tipo_clima, "nenhum", f"Fase {fase} ficou sem clima configurado")
            self.assertGreater(len(clima.particulas), 0, f"Fase {fase} sem partículas de clima")
            clima.atualizar()

    def test_dissipacao_para_todos_os_inimigos(self):
        """Testa criar_dissipacao_inimigo para cada um dos arquétipos das 11 fases."""
        efeitos = GerenciadorEfeitos()
        tipos = [
            "infectado", "draugr", "creeper", "freddy_animatronico",
            "motobug", "chitauri", "psicopata_mascarado", "lutador_clandestino",
            "soldado_plastico", "velociraptor", "shadow_mclovin"
        ]
        for t in tipos:
            efeitos.particulas.clear()
            efeitos.criar_dissipacao_inimigo(100, 100, tipo=t)
            self.assertGreater(len(efeitos.particulas), 10, f"Inimigo {t} gerou poucas partículas")

    def test_carregar_textura_obstaculo_fallback(self):
        """Testa carregamento de textura de obstáculo com None e caminhos inexistentes."""
        self.assertIsNone(carregar_textura_obstaculo(None))
        self.assertIsNone(carregar_textura_obstaculo("assets/obstaculos/inexistente.png"))

    def test_sistema_pegadas_e_terreno(self):
        """Testa criação, atualização, desenho e limpeza de pegadas no GerenciadorEfeitos."""
        efeitos = GerenciadorEfeitos()
        self.assertEqual(len(efeitos.pegadas), 0)

        # Adiciona pegadas de diferentes terrenos
        efeitos.adicionar_pegada(50, 50, tipo="neve")
        self.assertEqual(len(efeitos.pegadas), 1)
        self.assertEqual(efeitos.pegadas[0].tipo, "neve")
        self.assertEqual(efeitos.pegadas[0].tempo_vida, 140)

        efeitos.adicionar_pegada(55, 50, tipo="lama")
        self.assertEqual(len(efeitos.pegadas), 2)

        # Atualização reduz o tempo de vida
        efeitos.atualizar()
        self.assertEqual(efeitos.pegadas[0].tempo_vida, 139)

        # Desenho não lança exceções
        surf = pygame.Surface((320, 180))
        efeitos.desenhar_pegadas(surf)

        # Limpeza esvazia a lista
        efeitos.limpar_pegadas()
        self.assertEqual(len(efeitos.pegadas), 0)

    def test_renderizacao_ladrilhamento_obstaculos(self):
        """Verifica se Jogo renderiza obstáculos com e sem textura sem erros."""
        from main import Jogo
        jogo = Jogo()
        jogo.speedrun_ativo = False
        jogo.iniciar_fase(2)
        jogo.desenhar_cenario_e_entidades()

        # Testa com textura temporária injetada
        tex_teste = pygame.Surface((24, 24))
        tex_teste.fill((90, 90, 100))
        jogo.textura_obstaculo = tex_teste
        jogo.textura_destrutivel = tex_teste
        jogo.desenhar_cenario_e_entidades()
        self.assertEqual(jogo.tela_virtual.get_size(), (640, 360))


if __name__ == "__main__":
    unittest.main()

