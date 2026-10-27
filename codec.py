"""
codec.py — Sistema de Rádio Comunicador Multiversal (Codec) estilo Metal Gear / Star Fox.
Permite transmissões dinâmicas em tempo real durante a ação, sem congelar o jogador.
Inclui diálogos narrativos em dupla (Dr. Estranho & McLovin) para as 11 dimensões e alertas contextuais.
"""

from __future__ import annotations
import math
import random
import pygame

# Frequências e canais de rádio temáticos
FREQ_ESTRANHO = "140.85 MHz"
FREQ_CRIADORES = "141.12 MHz"

# Diálogos canônicos em dupla para as 11 dimensões (Ato 1: Dr. Estranho, Ato 2: McLovin)
CONVERSAS_DIMENSOES: dict[int, list[dict]] = {
    1: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Cuidado, garoto. Detecto esporos fúngicos altamente infecciosos. Mantenha distância dos infectados e destrua caixotes por suprimentos.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Esporos?! Doutor, essa porcaria cheira pior que o armário do Evan na formatura! Cadê a festa e as garotas?!",
            "duracao": 250,
        },
    ],
    2: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Entramos no reino nórdico de Midgard. Guerreiros Draugr guardam as ruínas. O Kratos não terá piedade se nos encontrar aqui.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Nórdico gigante com machado duplo?! Cara, eu só queria comprar cerveja com meu RG do Havaí, não lutar com um deus!",
            "duracao": 250,
        },
    ],
    3: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Uma dimensão cúbica instável de matéria prismática. Cuidado com criaturas verdes que assobiam antes de detonar.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Por que minha mão é um bloco de pixels?! Se um bicho verde desse explodir minha identidade falsa eu fico maluco!",
            "duracao": 250,
        },
    ],
    4: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Um estabelecimento abandonado impregnado de energias anômalas. Esses autômatos mecânicos reagem ao menor ruído no escuro.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Eu só queria uma fatia de pizza e duas cervejas geladas... Quem diabos colocou dentes de ferro nesses ursos de pelúcia?!",
            "duracao": 250,
        },
    ],
    5: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "As linhas temporais estão aceleradas nesta colina verdejante. A velocidade dos Badniks supera qualquer reflexo humano comum.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Caramba, minhas pernas tão girando feito ventilador! Tô correndo mais rápido do que quando a viatura bateu na festa!",
            "duracao": 250,
        },
    ],
    6: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Invasão Chitauri no espaço aéreo de Wakanda. Utilize a teia e o escudo místico para conter o avanço das tropas alienígenas.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Alienígenas espaciais invadindo a cidade?! Se o Homem-Aranha não aparecer pra me tirar daqui, eu mesmo uso essa teia!",
            "duracao": 250,
        },
    ],
    7: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Uma aura de puro terror psicológico. Um assassino mascarado de passos lentos persegue qualquer intruso neste acampamento.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "Máscara branca sem expressão e uma faca de cozinha gigante?! Por que todo assassino slasher escolhe justamente a minha noite?!",
            "duracao": 250,
        },
    ],
    8: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Um submundo de combate clandestino. A brutalidade física aqui dita as leis da realidade. Mantenha sua guarda erguida.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "A primeira regra é não falar do clube... A segunda regra é... cara, esses brutamontes sem camisa vão quebrar meus dentes!",
            "duracao": 250,
        },
    ],
    9: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Nossa escala física foi reduzida dimensionalmente. Soldados de infantaria plástica patrulham o perímetro do quarto.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Eu virei um boneco de plástico articulado?! Espero de verdade que esse tal de Andy não resolva me jogar no lixo!",
            "duracao": 250,
        },
    ],
    10: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "Fenda pré-histórica rompida! Répteis carnívoros velozes e vorazes sentem o cheiro de presas frescas na chuva tropical.",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN EM PÂNICO!",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (255, 60, 60),
            "cor_badge": (50, 15, 20),
            "texto": "MEU DEUS, DINOSSAUROS DE VERDADE?! Doutor, se um velociraptor mastigar meu RG falso eu nunca mais volto pro ensino médio!",
            "duracao": 250,
        },
    ],
    11: [
        {
            "emissor": "dr_estranho",
            "nome": "DOUTOR ESTRANHO",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (0, 220, 255),
            "cor_badge": (180, 35, 45),
            "texto": "O núcleo da fenda final. Sua própria sombra multiversal absorveu a energia das 11 relíquias. Feche este portal agora!",
            "duracao": 260,
        },
        {
            "emissor": "mclovin",
            "nome": "McLOVIN: 25 ANOS",
            "freq": FREQ_ESTRANHO,
            "cor_borda": (241, 196, 15),
            "cor_badge": (20, 30, 50),
            "texto": "Um clone sombrio com a minha própria identidade?! Ele pode ter Hadouken cósmico, mas o verdadeiro McLovin de 25 anos sou eu!",
            "duracao": 250,
        },
    ],
}

# Falas manuais ou de suporte quando o jogador aciona a tecla [C]
CURIOSIDADES_MANUAIS: list[dict] = [
    {
        "emissor": "danilo",
        "nome": "DANILO [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (255, 160, 80),
        "cor_badge": (25, 60, 40),
        "texto": "Dica de código: o terceiro golpe do combo é pesado e tem hitstop! Use para atordoar grupos de inimigos.",
        "duracao": 240,
    },
    {
        "emissor": "gabriel",
        "nome": "GABRIEL [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (70, 150, 255),
        "cor_badge": (20, 40, 80),
        "texto": "Curiosidade: Cada dimensão tem 3 caixotes temáticos escondidos. Quebre todos para snacks de cura e pontos!",
        "duracao": 240,
    },
    {
        "emissor": "joao",
        "nome": "JOÃO [DEV]",
        "freq": FREQ_CRIADORES,
        "cor_borda": (80, 220, 120),
        "cor_badge": (25, 55, 35),
        "texto": "Curiosidade: Se você estiver sofrendo muito dano, o Assist Mode nas Opções reduz até 50% do impacto!",
        "duracao": 240,
    },
    {
        "emissor": "dr_estranho",
        "nome": "DOUTOR ESTRANHO",
        "freq": FREQ_ESTRANHO,
        "cor_borda": (0, 220, 255),
        "cor_badge": (180, 35, 45),
        "texto": "Foque no objetivo, McLovin. Derrote as três hordas dimensionais para o Fragmento do Selo se materializar.",
        "duracao": 240,
    },
]


class GerenciadorCodec:
    """
    Gerenciador da Transmissão de Rádio Multiversal (Codec).
    Apresenta mensagens em tempo real com retratos animados, digitação rápida
    e bipes de rádio chiptune, permitindo movimentação e combate desimpedidos.
    """

    def __init__(self) -> None:
        self.fila_mensagens: list[dict] = []
        self.mensagem_atual: dict | None = None
        self.timer_fala: int = 0
        self.timer_max: int = 240
        self.caracteres_revelados: float = 0.0
        self.velocidade_typewriter: float = 1.6  # caracteres por frame
        self.ativo: bool = False
        self.tick_interno: int = 0
        self.ultimo_alerta_hp: int = -9999

    def iniciar_conversa_dupla(self, fase_id: int) -> None:
        """Enfileira a troca de falas em 2 atos da dimensão (Dr. Estranho -> McLovin)."""
        falas = CONVERSAS_DIMENSOES.get(fase_id, [])
        if not falas:
            return
        self.fila_mensagens = [dict(f) for f in falas]
        self._tocar_proxima_mensagem()

    def disparar_alerta_vida_baixa(self, vida_atual: int, tick_atual: int) -> bool:
        """Dispara dica de sobrevivência do Danilo quando HP < 30% (com cooldown de 30s)."""
        if tick_atual - self.ultimo_alerta_hp < 1800:  # 30 segundos
            return False
        self.ultimo_alerta_hp = tick_atual
        msg = {
            "emissor": "danilo",
            "nome": "DANILO [DEV]",
            "freq": FREQ_CRIADORES,
            "cor_borda": (255, 160, 80),
            "cor_badge": (25, 60, 40),
            "texto": "Alerta de emergência! Sua vida está crítica! Destrua caixotes ou urnas no cenário para achar comida e curar!",
            "duracao": 260,
        }
        self.adicionar_mensagem_urgente(msg)
        return True

    def disparar_chamada_manual(self) -> None:
        """Dispara uma curiosidade dos desenvolvedores ou conselho místico via tecla [C]."""
        if self.ativo and len(self.fila_mensagens) > 0:
            self.avancar_ou_fechar()
            return
        msg = dict(random.choice(CURIOSIDADES_MANUAIS))
        self.adicionar_mensagem_urgente(msg)

    def adicionar_mensagem_urgente(self, msg: dict) -> None:
        """Insere uma mensagem no topo da fila e a executa imediatamente."""
        self.fila_mensagens.insert(0, msg)
        self._tocar_proxima_mensagem()

    def _tocar_proxima_mensagem(self) -> None:
        """Avança para a próxima mensagem da fila."""
        if not self.fila_mensagens:
            self.mensagem_atual = None
            self.ativo = False
            self.timer_fala = 0
            return

        self.mensagem_atual = self.fila_mensagens.pop(0)
        self.timer_max = self.mensagem_atual.get("duracao", 240)
        self.timer_fala = self.timer_max
        self.caracteres_revelados = 0.0
        self.ativo = True

    def avancar_ou_fechar(self) -> None:
        """
        Interação do jogador (tecla [ESPAÇO] ou [E]):
        Se o texto ainda não terminou de digitar, completa o texto instantaneamente.
        Se já terminou, avança para a próxima fala da dupla ou encerra.
        """
        if not self.ativo or not self.mensagem_atual:
            return

        texto_total = len(self.mensagem_atual.get("texto", ""))
        if self.caracteres_revelados < texto_total - 2:
            self.caracteres_revelados = float(texto_total)
        else:
            self._tocar_proxima_mensagem()

    def atualizar(self, dt: float = 1.0) -> None:
        """Atualiza a digitação de texto, temporizador e transições de fala."""
        self.tick_interno += 1
        if not self.ativo or not self.mensagem_atual:
            return

        texto_total = len(self.mensagem_atual.get("texto", ""))
        if self.caracteres_revelados < texto_total:
            self.caracteres_revelados = min(float(texto_total), self.caracteres_revelados + self.velocidade_typewriter * dt)

        self.timer_fala -= 1
        if self.timer_fala <= 0:
            self._tocar_proxima_mensagem()

    def desenhar(self, surface: pygame.Surface, ui_contexto: any) -> None:
        """
        Renderiza o painel do Codec em pixel art no topo da tela (640x360).
        Fica posicionado de forma graciosa em Rect(165, 32, 310, 52), abaixo do HUD de 28px,
        deixando a arena livre para movimentação e esquiva.
        """
        if not self.ativo or not self.mensagem_atual:
            return

        # Fade-in suave (primeiros 10 frames) e fade-out (últimos 15 frames)
        if self.timer_fala > self.timer_max - 10:
            alfa = int(255 * ((self.timer_max - self.timer_fala) / 10.0))
        elif self.timer_fala < 15:
            alfa = int(255 * (self.timer_fala / 15.0))
        else:
            alfa = 255
        alfa = max(10, min(255, alfa))

        # Painel central compacto
        caixa = pygame.Rect(165, 32, 310, 52)
        cor_borda = self.mensagem_atual.get("cor_borda", (0, 220, 255))
        cor_badge = self.mensagem_atual.get("cor_badge", (20, 30, 50))
        nome_locutor = self.mensagem_atual.get("nome", "COMUNICADOR")
        freq_str = self.mensagem_atual.get("freq", FREQ_ESTRANHO)
        emissor = self.mensagem_atual.get("emissor", "dr_estranho")

        # Fundo sólido com acabamento de alta opacidade
        pygame.draw.rect(surface, (10, 14, 22), caixa)
        pygame.draw.rect(surface, (18, 26, 40), caixa.inflate(-2, -2))
        pygame.draw.rect(surface, cor_borda, caixa, 1)

        # Cantos com parafusos de rádio 8-bit
        for cx, cy in [(caixa.x + 2, caixa.y + 2), (caixa.right - 4, caixa.y + 2), (caixa.x + 2, caixa.bottom - 4), (caixa.right - 4, caixa.bottom - 4)]:
            pygame.draw.rect(surface, (70, 95, 130), (cx, cy, 2, 2))

        # Retrato do personagem
        moldura_ret = pygame.Rect(caixa.x + 6, caixa.y + 6, 40, 40)
        pygame.draw.rect(surface, (12, 16, 26), moldura_ret)
        pygame.draw.rect(surface, cor_borda, moldura_ret, 1)

        retrato_surf = None
        if emissor == "dr_estranho":
            retrato_surf = getattr(ui_contexto, "retrato_dr_estranho", None)
        elif emissor == "mclovin":
            retrato_surf = getattr(ui_contexto, "retrato_mclovin_panico", None) if "PÂNICO" in nome_locutor else getattr(ui_contexto, "retrato_mclovin", None)
        elif emissor == "danilo":
            retrato_surf = getattr(ui_contexto, "retrato_danilo", None)
        elif emissor == "gabriel":
            retrato_surf = getattr(ui_contexto, "retrato_gabriel", None)
        elif emissor == "joao":
            retrato_surf = getattr(ui_contexto, "retrato_joao", None)

        if retrato_surf is not None:
            if retrato_surf.get_size() != (32, 32):
                ret_desenho = pygame.transform.scale(retrato_surf, (32, 32))
            else:
                ret_desenho = retrato_surf
            surface.blit(ret_desenho, (moldura_ret.x + 4, moldura_ret.y + 4))
        else:
            # Fallback de antena de rádio
            pygame.draw.circle(surface, cor_borda, moldura_ret.center, 8, 2)
            pygame.draw.line(surface, cor_borda, (moldura_ret.centerx, moldura_ret.centery), (moldura_ret.centerx, moldura_ret.centery - 12), 2)

        # Badge do Emissor no Topo
        badge_rect = pygame.Rect(caixa.x + 52, caixa.y + 5, 140, 13)
        pygame.draw.rect(surface, cor_badge, badge_rect)
        pygame.draw.rect(surface, cor_borda, badge_rect, 1)
        ui_contexto._texto(surface, nome_locutor, ui_contexto.fonte_hud_bold, (255, 255, 255), center=badge_rect.center, sombra=False)

        # Frequência de rádio oscilante
        freq_rect = pygame.Rect(caixa.right - 100, caixa.y + 5, 92, 13)
        pulso_sinal = (self.tick_interno // 12) % 4
        barras_sinal = "■" * (pulso_sinal + 1) + "□" * (3 - pulso_sinal)
        ui_contexto._texto(surface, f"{freq_str} {barras_sinal}", ui_contexto.fonte_pequena, (120, 210, 255), midright=(caixa.right - 8, freq_rect.centery), sombra=False)

        # Texto revelado com efeito typewriter
        texto_completo = self.mensagem_atual.get("texto", "")
        num_chars = int(self.caracteres_revelados)
        texto_visivel = texto_completo[:num_chars]

        area_texto = pygame.Rect(caixa.x + 52, caixa.y + 20, caixa.width - 58, 28)
        ui_contexto._texto_multilinha(
            surface,
            texto_visivel,
            ui_contexto.fonte_pequena,
            (235, 245, 255),
            area_texto,
            espacamento=2,
            sombra=True,
            antialias=True,
        )

        # Prompt de avanço [ESPAÇO] discreto no canto inferior direito
        if (self.tick_interno // 20) % 2 == 0:
            ui_contexto._texto(surface, "► [ESPAÇO]", ui_contexto.fonte_pequena, (241, 196, 15), bottomright=(caixa.right - 6, caixa.bottom - 2), sombra=False)
