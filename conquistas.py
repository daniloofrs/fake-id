"""
conquistas.py — Sistema de Conquistas 8-Bit e Notificações Toast Retrô.
Projeto: McLovin: Multiverso 8-Bit.
"""

import pygame
import idiomas

LARGURA_LOGICA = 640
ALTURA_LOGICA = 360


class Conquista:
    def __init__(self, id: str, titulo: str, descricao: str, grau: str, icone: str) -> None:
        self.id = id
        self._titulo = titulo
        self._descricao = descricao
        self.grau = grau  # "bronze", "prata", "ouro"
        self.icone = icone  # simbolo ASCII ou identificador visual

    @property
    def titulo(self) -> str:
        chave = f"conq_{self.id}_titulo"
        trad = idiomas.t(chave)
        return self._titulo if trad == chave else trad

    @titulo.setter
    def titulo(self, valor: str) -> None:
        self._titulo = valor

    @property
    def descricao(self) -> str:
        chave = f"conq_{self.id}_desc"
        trad = idiomas.t(chave)
        return self._descricao if trad == chave else trad

    @descricao.setter
    def descricao(self, valor: str) -> None:
        self._descricao = valor

    def obter_titulo(self) -> str:
        return self.titulo

    def obter_descricao(self) -> str:
        return self.descricao


# Catálogo canônico de conquistas do McLovin
CATALOGO_CONQUISTAS: dict[str, Conquista] = {
    "identidade_aprovada": Conquista(
        id="identidade_aprovada",
        titulo="Identidade Aprovada",
        descricao="Conclua a Fase 1 e garanta seu primeiro documento havaiano.",
        grau="bronze",
        icone="[ID]",
    ),
    "esquiva_havaiana": Conquista(
        id="esquiva_havaiana",
        titulo="Esquiva Havaiana",
        descricao="Complete qualquer dimensão sem sofrer nenhum ponto de dano.",
        grau="prata",
        icone="[PERFEITO]",
    ),
    "arquiteto_destrutivo": Conquista(
        id="arquiteto_destrutivo",
        titulo="Arquiteto Destrutivo",
        descricao="Quebre 5 blocos do cenário usando a Picareta de Diamante.",
        grau="bronze",
        icone="[PICARETA]",
    ),
    "heroi_do_bairro": Conquista(
        id="heroi_do_bairro",
        titulo="Herói do Bairro",
        descricao="Dispare com sucesso a Teia do Homem-Aranha em um ponto de ancoragem.",
        grau="bronze",
        icone="[TEIA]",
    ),
    "zoologico_multiversal": Conquista(
        id="zoologico_multiversal",
        titulo="Zoológico Multiversal",
        descricao="Colete todos os 4 mascotes passivos pelo multiverso.",
        grau="ouro",
        icone="[MASCOTES]",
    ),
    "luz_no_escuro": Conquista(
        id="luz_no_escuro",
        titulo="Sobrevivente da Madrugada",
        descricao="Vença uma fase sob escuridão profunda.",
        grau="prata",
        icone="[LANTERNA]",
    ),
    "quero_arma_de_fogo": Conquista(
        id="quero_arma_de_fogo",
        titulo="Quero Uma Arma de Fogo!",
        descricao="Alcance a sala secreta de desenvolvimento na cena final.",
        grau="ouro",
        icone="[META]",
    ),
    "mclovin_supremo": Conquista(
        id="mclovin_supremo",
        titulo="McLovin Supremo",
        descricao="Derrote Shadow McLovin e restaure a integridade do multiverso.",
        grau="ouro",
        icone="[TROFEU]",
    ),
    "autoridade_havaiana": Conquista(
        id="autoridade_havaiana",
        titulo="Autoridade Havaiana",
        descricao="Ative a sobrecarga suprema do Fake ID contra uma horda dimensional.",
        grau="ouro",
        icone="[25 ANOS]",
    ),
}


class ToastConquista:
    """Notificação flutuante retrô de 3 segundos desenhada na base da tela."""
    DURACAO_TOTAL_FRAMES = 180  # 3 segundos a 60 FPS
    FRAMES_SLIDE = 18

    def __init__(self, conquista: Conquista) -> None:
        self.conquista = conquista
        self.tempo_vida = self.DURACAO_TOTAL_FRAMES
        self.ativo = True

    def atualizar(self) -> None:
        if self.tempo_vida > 0:
            self.tempo_vida -= 1
        else:
            self.ativo = False

    def obter_y_deslocamento(self) -> int:
        """Calcula o offset vertical com animação de slide-in e slide-out."""
        frames_decorridos = self.DURACAO_TOTAL_FRAMES - self.tempo_vida
        # Slide in (de baixo para cima)
        if frames_decorridos < self.FRAMES_SLIDE:
            progresso = frames_decorridos / self.FRAMES_SLIDE
            return int((1.0 - progresso) * 36)
        # Slide out (de volta para baixo nos últimos frames)
        elif self.tempo_vida < self.FRAMES_SLIDE:
            progresso = self.tempo_vida / self.FRAMES_SLIDE
            return int((1.0 - progresso) * 36)
        return 0


class GerenciadorConquistas:
    """Gerencia desbloqueios, persistência e fila de toasts."""
    def __init__(self) -> None:
        self.desbloqueadas: set[str] = set()
        self.fila_toasts: list[ToastConquista] = []
        self.toast_ativo: ToastConquista | None = None
        self.som_pendente: bool = False

    def carregar_do_save(self, conquistas_salvas: list[str]) -> None:
        self.desbloqueadas = set(conquistas_salvas)

    def obter_desbloqueadas(self) -> list[str]:
        return sorted(list(self.desbloqueadas))

    def esta_desbloqueada(self, id_conquista: str) -> bool:
        return id_conquista in self.desbloqueadas

    def desbloquear(self, id_conquista: str) -> bool:
        """Desbloqueia a conquista se ainda não obtida e enfileira toast retrô."""
        if id_conquista in CATALOGO_CONQUISTAS and id_conquista not in self.desbloqueadas:
            self.desbloqueadas.add(id_conquista)
            c = CATALOGO_CONQUISTAS[id_conquista]
            self.fila_toasts.append(ToastConquista(c))
            self.som_pendente = True
            return True
        return False

    def atualizar(self) -> None:
        if self.toast_ativo:
            self.toast_ativo.atualizar()
            if not self.toast_ativo.ativo:
                self.toast_ativo = None

        if self.toast_ativo is None and self.fila_toasts:
            self.toast_ativo = self.fila_toasts.pop(0)

    def desenhar_toast(self, surface: pygame.Surface, fonte: pygame.font.Font, fonte_bold: pygame.font.Font) -> None:
        if not self.toast_ativo or not self.toast_ativo.ativo:
            return

        c = self.toast_ativo.conquista
        offset_y = self.toast_ativo.obter_y_deslocamento()

        largura_toast = 320
        altura_toast = 32
        x = (LARGURA_LOGICA - largura_toast) // 2
        y = ALTURA_LOGICA - altura_toast - 10 + offset_y

        # Cores temáticas por grau da medalha
        if c.grau == "ouro":
            cor_borda = (255, 215, 0)
            cor_tag = (255, 230, 80)
            tag = f"★ {idiomas.t('conq_grau_ouro')}"
        elif c.grau == "prata":
            cor_borda = (200, 210, 225)
            cor_tag = (220, 230, 245)
            tag = f"◆ {idiomas.t('conq_grau_prata')}"
        else:
            cor_borda = (205, 127, 50)
            cor_tag = (230, 160, 90)
            tag = f"● {idiomas.t('conq_grau_bronze')}"

        # Caixa com efeito holográfico arcade
        caixa = pygame.Rect(x, y, largura_toast, altura_toast)
        pygame.draw.rect(surface, (12, 14, 24), caixa)
        pygame.draw.rect(surface, cor_borda, caixa, 1)
        pygame.draw.rect(surface, (40, 50, 75), caixa.inflate(-2, -2), 1)

        # Cabeçalho do Toast
        txt_cab = f"{idiomas.t('conq_toast_titulo')}  [{tag}]"
        sombra = fonte.render(txt_cab, False, (0, 0, 0))
        surface.blit(sombra, (x + 7, y + 4))
        texto_h = fonte.render(txt_cab, False, cor_tag)
        surface.blit(texto_h, (x + 6, y + 3))

        # Título da conquista
        txt_tit = c.obter_titulo()
        sombra_t = fonte_bold.render(txt_tit, False, (0, 0, 0))
        surface.blit(sombra_t, (x + 7, y + 15))
        texto_t = fonte_bold.render(txt_tit, False, (255, 255, 255))
        surface.blit(texto_t, (x + 6, y + 14))
