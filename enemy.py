"""
Módulo de Inimigos para o jogo McLovin: Multiverso 8-Bit.
Segue estritamente o contrato definido na Seção 4 de INTERFACES.md (v2).
"""

from __future__ import annotations

import math
import pygame

from efeitos import ProjetilInimigo, desenhar_halo_luz
from recursos import carregar_sprite, silhueta

ALTURA_SPRITE = 42
DISTANCIA_SEPARACAO = 22.0
FORCA_SEPARACAO = 0.6
FORCA_KNOCKBACK = 16.0

_CACHE_SOMBRA_INIMIGO: dict[tuple[int, int], pygame.Surface] = {}
_CACHE_ESCALA_INIMIGO: dict[tuple[int, int, int], pygame.Surface] = {}


def _obter_sombra_inimigo(largura: int, altura: int) -> pygame.Surface:
    """Retorna superfície de sombra de contato elíptica cacheada (zero-alloc pós-warmup)."""
    chave = (max(8, int(largura)), max(2, int(altura)))
    surf = _CACHE_SOMBRA_INIMIGO.get(chave)
    if surf is None:
        if len(_CACHE_SOMBRA_INIMIGO) >= 64:
            _CACHE_SOMBRA_INIMIGO.clear()
        surf = pygame.Surface(chave, pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 0, 0, 110), surf.get_rect())
        _CACHE_SOMBRA_INIMIGO[chave] = surf
    return surf


def _obter_escalado_inimigo(surf: pygame.Surface, nw: int, nh: int) -> pygame.Surface:
    """Retorna sprite ou contorno redimensionado a partir de cache limitado a 128 entradas."""
    if surf.get_width() == nw and surf.get_height() == nh:
        return surf
    chave = (id(surf), int(nw), int(nh))
    escalado = _CACHE_ESCALA_INIMIGO.get(chave)
    if escalado is None:
        if len(_CACHE_ESCALA_INIMIGO) >= 128:
            _CACHE_ESCALA_INIMIGO.clear()
        escalado = pygame.transform.scale(surf, (nw, nh))
        _CACHE_ESCALA_INIMIGO[chave] = escalado
    return escalado


class Enemy:
    def __init__(
        self,
        x: float,
        y: float,
        vida: int = 20,
        vel: float = 0.7,
        dano: int = 10,
        tipo: str = "infectado",
        sprite_path: str | None = None,
    ) -> None:
        """
        Inicializa um inimigo com rect 24x28 centrado em (x, y) e parâmetros de combate.
        'sprite_path' é opcional; sem ele (ou se o arquivo faltar) desenha um placeholder.
        """
        self.rect = pygame.Rect(0, 0, 24, 28)
        self.rect.center = (round(x), round(y))
        self.pos_x: float = float(self.rect.centerx)
        self.pos_y: float = float(self.rect.centery)

        self.vida_max: int = vida
        self.vida: int = vida
        self.vida_ghost: float = float(vida)
        self.vel: float = vel
        self.dano: int = dano
        self.tipo: str = tipo
        self.sprite_path: str | None = sprite_path
        self.eh_campeao_alfa: bool = False
        self.nome_campeao: str = ""
        self.subtitulo_campeao: str = ""
        self.ativo: bool = True
        self.dissipado: bool = False
        self.tempo_hit: int = 0
        self.olhando_direita: bool = True

        alt_sp = 54 if tipo == "shadow_mclovin" else (56 if tipo == "caixa_treino" else ALTURA_SPRITE)
        self.sprite: pygame.Surface | None = carregar_sprite(sprite_path, alt_sp)
        self._sprite_esq: pygame.Surface | None = (
            pygame.transform.flip(self.sprite, True, False) if self.sprite else None
        )
        from animacao import criar_animador_entidade, AnimadorSprite
        self.animador: AnimadorSprite = criar_animador_entidade(
            self.sprite,
            tipo="boss" if tipo == "shadow_mclovin" else "comum",
            sprite_path=sprite_path,
        )
        self._anim_timer: int = 0
        self.escala_x: float = 1.0
        self.escala_y: float = 1.0
        self._sombra = pygame.Surface((24, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self._sombra, (0, 0, 0, 110), self._sombra.get_rect())

        # IA Tática Avançada (Rushers, Shooters e Boss)
        self.cooldown_especial: int = 40
        self.estado_ia: str = "normal"  # 'normal', 'telegrafando', 'dash'
        self.timer_ia: int = 0
        self.vetor_dash: tuple[float, float] = (0.0, 0.0)
        self.alvo_mira_x: float = float(self.rect.centerx)
        self.alvo_mira_y: float = float(self.rect.centery)
        self.novos_projeteis: list[Any] = []
        self._boss_alternar_ataque: bool = False

        self.ponto_escape: tuple[float, float] | None = None
        self.timer_escape: int = 0

        # Mecânica de Batalha Final (Escudo Dimensional & Estado Enfraquecido)
        self.escudo_boss_ativo: bool = False
        self.timer_enfraquecido: int = 0

        # IA Temática Especializada (Creeper, Slasher, Velociraptor)
        self.timer_fusivel: int = 0
        self.explodindo: bool = False
        self.flanco_angulo: float = 0.0

        # Animação de Ataque Dedicada (Google Nano Banana 4-frames)
        self.timer_ataque_anim: int = 0

        # Física de Knockback Pesado & Wall Splat
        self.voando_knockback: bool = False
        self.vx_kb: float = 0.0
        self.vy_kb: float = 0.0
        self.stun_timer: int = 0
        self.timer_confuso_fake_id: int = 0
        self.evento_carimbada_civica: dict | None = None
        self.evento_wall_splat: dict | None = None

        # Janela segura de materialização dimensional no spawn de reforços
        self.timer_materializando: int = 0
        self.duracao_materializando: int = 22

    def disparar_animacao_ataque(self, duracao: int = 14) -> None:
        '''Aciona o ciclo de ataque ativo do animador e squash ofensivo pelo tempo especificado.'''
        self.timer_ataque_anim = max(self.timer_ataque_anim, duracao)
        self.escala_x = 1.18
        self.escala_y = 0.85
        if self.animador:
            self.animador.definir_estado("attack")

    def obter_cor_contorno(self) -> tuple[int, int, int]:
        """Retorna a cor semântica do contorno do inimigo conforme seu estado tático."""
        if (
            getattr(self, "timer_enfraquecido", 0) > 0
            or getattr(self, "stun_timer", 0) > 0
            or getattr(self, "timer_confuso_fake_id", 0) > 0
        ):
            return (0, 235, 255)
        if self.tipo == "shadow_mclovin" and self.vida <= self.vida_max * 0.5:
            return (210, 45, 255)
        if getattr(self, "eh_campeao_alfa", False):
            return (255, 200, 35)
        return (235, 35, 35)

    def obter_escala_campeao(self) -> float:
        """
        Retorna o multiplicador de escala visual do inimigo.
        Campeões Alfa (Horda 3) recebem escala 1.22x para destaque de Mini-Boss.
        """
        if getattr(self, "eh_campeao_alfa", False) and self.tipo != "shadow_mclovin":
            return 1.22
        return 1.0

    def aplicar_knockback_pesado(self, vx: float, vy: float) -> None:
        """
        Arremessa o inimigo em alta velocidade. Se colidir com uma parede sólida,
        sofre 'Wall Splat' (dano bônus, atordoamento e efeito boliche).
        """
        if getattr(self, "escudo_boss_ativo", False):
            return
        self.voando_knockback = True
        self.vx_kb = float(vx)
        self.vy_kb = float(vy)
        self.tempo_hit = 10
        self.escala_x = 0.70
        self.escala_y = 1.30

    def _mover_e_colidir(
        self,
        dx: float,
        dy: float,
        paredes: list[pygame.Rect],
        alvo_rect: pygame.Rect | None = None,
    ) -> None:
        """
        Desloca o inimigo resolvendo colisões com paredes separadamente nos eixos X e Y.
        Quando bloqueado por um obstáculo, calcula automaticamente o ponto de escape da quina
        para contornar suavemente em direção ao jogador sem ficar preso.
        """
        colidiu_x = False
        obstaculo_x: pygame.Rect | None = None
        if dx != 0:
            self.pos_x += dx
            self.rect.centerx = round(self.pos_x)
            for p in paredes:
                if self.rect.colliderect(p):
                    colidiu_x = True
                    obstaculo_x = p
                    if dx > 0:
                        self.rect.right = p.left
                    else:
                        self.rect.left = p.right
                    self.pos_x = float(self.rect.centerx)

        colidiu_y = False
        obstaculo_y: pygame.Rect | None = None
        if dy != 0:
            self.pos_y += dy
            self.rect.centery = round(self.pos_y)
            for p in paredes:
                if self.rect.colliderect(p):
                    colidiu_y = True
                    obstaculo_y = p
                    if dy > 0:
                        self.rect.bottom = p.top
                    else:
                        self.rect.top = p.bottom
                    self.pos_y = float(self.rect.centery)

        # Se colidiu e não há waypoint de contorno ativo, gera o waypoint de quina mais próximo
        if alvo_rect is not None and self.ponto_escape is None:
            if colidiu_y and obstaculo_y:
                p = obstaculo_y
                dist_esq = abs(self.rect.centerx - p.left)
                dist_dir = abs(self.rect.centerx - p.right)
                cand_x = (p.left - 20) if dist_esq < dist_dir else (p.right + 20)
                cand_y = (p.bottom + 20) if alvo_rect.centery > p.centery else (p.top - 20)
                cand_x = max(32.0, min(608.0, float(cand_x)))
                cand_y = max(48.0, min(328.0, float(cand_y)))
                self.ponto_escape = (cand_x, cand_y)
                self.timer_escape = 50

            elif colidiu_x and obstaculo_x:
                p = obstaculo_x
                dist_topo = abs(self.rect.centery - p.top)
                dist_base = abs(self.rect.centery - p.bottom)
                cand_y = (p.top - 20) if dist_topo < dist_base else (p.bottom + 20)
                cand_x = (p.right + 20) if alvo_rect.centerx > p.centerx else (p.left - 20)
                cand_x = max(32.0, min(608.0, float(cand_x)))
                cand_y = max(48.0, min(328.0, float(cand_y)))
                self.ponto_escape = (cand_x, cand_y)
                self.timer_escape = 50

    def _atualizar_estado_investida(
        self,
        alvo_rect: pygame.Rect,
        paredes: list[pygame.Rect],
        vel_efetiva: float,
        cooldown_pos_dash: int = 90,
        mult_vel: float | None = None,
    ) -> bool:
        """
        Executa a máquina de estados de investida (telegrafia -> dash) compartilhada entre Rushers e Boss.
        Retorna True caso o estado tenha sido tratado ('dash' ou 'telegrafando'), permitindo retorno antecipado.
        """
        if self.estado_ia == "dash":
            vx, vy = self.vetor_dash
            self._mover_e_colidir(vx, vy, paredes)
            self.timer_ia -= 1
            if self.timer_ia <= 0:
                self.estado_ia = "normal"
                self.cooldown_especial = cooldown_pos_dash
            return True

        if self.estado_ia == "telegrafando":
            self.alvo_mira_x = float(alvo_rect.centerx)
            self.alvo_mira_y = float(alvo_rect.centery)
            if self.timer_ia > 3 or self.vetor_dash == (0.0, 0.0):
                dx_t = alvo_rect.centerx - self.pos_x
                dy_t = alvo_rect.centery - self.pos_y
                dist_t = math.hypot(dx_t, dy_t)
                if dist_t > 0:
                    self.vetor_dash = (dx_t / dist_t, dy_t / dist_t)
                elif self.vetor_dash == (0.0, 0.0):
                    self.vetor_dash = (1.0 if self.olhando_direita else -1.0, 0.0)
            self.timer_ia -= 1
            if self.timer_ia <= 0:
                self.estado_ia = "dash"
                self.timer_ia = 14  # Duração da investida
                if mult_vel is None:
                    eh_camp = getattr(self, "eh_campeao_alfa", False) and self.tipo != "shadow_mclovin"
                    mult_vel = 3.0 if eh_camp else 2.8
                vel_dash = vel_efetiva * mult_vel
                dx = alvo_rect.centerx - self.pos_x
                dy = alvo_rect.centery - self.pos_y
                dist = math.hypot(dx, dy)
                if dist > 0:
                    self.vetor_dash = (dx / dist * vel_dash, dy / dist * vel_dash)
                else:
                    self.vetor_dash = (vel_dash, 0.0)
            return True

        return False

    def atualizar(
        self,
        alvo_rect: pygame.Rect,
        paredes: list[pygame.Rect],
        alvo_olhando_direita: bool | None = None,
    ) -> None:
        """
        Persegue alvo_rect.center com suporte a IA tática (investida telegrafada, tiros,
        fusível do Creeper, flanqueamento do Velociraptor e modo stalker do Slasher).
        Enquanto tempo_hit > 0 o inimigo fica atordoado (parado).
        """
        if not self.ativo:
            return

        # Recuperação elástica de squash & stretch
        self.escala_x += (1.0 - self.escala_x) * 0.22
        self.escala_y += (1.0 - self.escala_y) * 0.22

        if getattr(self, "timer_materializando", 0) > 0:
            self.timer_materializando -= 1
            if self.vida_ghost > self.vida:
                self.vida_ghost = max(float(self.vida), self.vida_ghost - max(0.35, (self.vida_ghost - self.vida) * 0.12))
            else:
                self.vida_ghost = float(self.vida)
            if self.tempo_hit > 0:
                self.tempo_hit -= 1
                self.animador.definir_estado("hurt")
            else:
                self.animador.definir_estado("idle")
            self.animador.atualizar()
            return

        # 0. Atualização de Knockback Pesado & Detecção de Wall Splat
        if self.voando_knockback:
            # Deslocamento e teste de colisão contra paredes no eixo X
            if self.vx_kb != 0:
                self.pos_x += self.vx_kb
                self.rect.centerx = round(self.pos_x)
                for p in paredes:
                    if self.rect.colliderect(p):
                        if abs(self.vx_kb) >= 2.0:
                            # WALL SPLAT no eixo X!
                            normal_x = -1.0 if self.vx_kb > 0 else 1.0
                            dano_splat = 15
                            self.vida = max(0, self.vida - dano_splat)
                            self.stun_timer = 55
                            self.tempo_hit = 14
                            self.escala_x = 1.45
                            self.escala_y = 0.65
                            self.evento_wall_splat = {
                                "x": float(self.rect.centerx),
                                "y": float(self.rect.centery),
                                "nx": normal_x,
                                "ny": 0.0,
                                "dano": dano_splat,
                            }
                            # Recuo suave anti-entalamento para longe da parede
                            if self.vx_kb > 0:
                                self.rect.right = p.left - 6
                            else:
                                self.rect.left = p.right + 6
                            self.pos_x = float(self.rect.centerx)
                            self.voando_knockback = False
                            self.vx_kb = 0.0
                            self.vy_kb = 0.0
                            if self.vida <= 0:
                                self.ativo = False
                            break
                        else:
                            if self.vx_kb > 0:
                                self.rect.right = p.left
                            else:
                                self.rect.left = p.right
                            self.pos_x = float(self.rect.centerx)
                            self.vx_kb = 0.0

            # Deslocamento e teste de colisão contra paredes no eixo Y
            if self.voando_knockback and self.vy_kb != 0:
                self.pos_y += self.vy_kb
                self.rect.centery = round(self.pos_y)
                for p in paredes:
                    if self.rect.colliderect(p):
                        if abs(self.vy_kb) >= 2.0:
                            # WALL SPLAT no eixo Y!
                            normal_y = -1.0 if self.vy_kb > 0 else 1.0
                            dano_splat = 15
                            self.vida = max(0, self.vida - dano_splat)
                            self.stun_timer = 55
                            self.tempo_hit = 14
                            self.escala_x = 0.65
                            self.escala_y = 1.45
                            self.evento_wall_splat = {
                                "x": float(self.rect.centerx),
                                "y": float(self.rect.centery),
                                "nx": 0.0,
                                "ny": normal_y,
                                "dano": dano_splat,
                            }
                            # Recuo suave anti-entalamento para longe da parede
                            if self.vy_kb > 0:
                                self.rect.bottom = p.top - 6
                            else:
                                self.rect.top = p.bottom + 6
                            self.pos_y = float(self.rect.centery)
                            self.voando_knockback = False
                            self.vx_kb = 0.0
                            self.vy_kb = 0.0
                            if self.vida <= 0:
                                self.ativo = False
                            break
                        else:
                            if self.vy_kb > 0:
                                self.rect.bottom = p.top
                            else:
                                self.rect.top = p.bottom
                            self.pos_y = float(self.rect.centery)
                            self.vy_kb = 0.0

            # Desaceleração contínua por atrito
            if self.voando_knockback:
                self.vx_kb *= 0.88
                self.vy_kb *= 0.88
                if abs(self.vx_kb) < 0.35 and abs(self.vy_kb) < 0.35:
                    self.voando_knockback = False
                    self.vx_kb = 0.0
                    self.vy_kb = 0.0

        if getattr(self, "timer_confuso_fake_id", 0) > 0:
            self.timer_confuso_fake_id -= 1
            if self.animador:
                self.animador.definir_estado("idle")
                self.animador.atualizar()
            return

        if self.stun_timer > 0:
            self.stun_timer -= 1
            self.animador.definir_estado("hurt")
            self.animador.atualizar()
            return

        if self.timer_enfraquecido > 0:
            self.timer_enfraquecido -= 1
            self.animador.definir_estado("idle")
            self.animador.atualizar()
            return

        if self.tempo_hit > 0:
            self.tempo_hit -= 1
            self.animador.definir_estado("hurt")
            self.animador.atualizar()
            return

        dx = alvo_rect.centerx - self.pos_x
        dy = alvo_rect.centery - self.pos_y
        dist = math.hypot(dx, dy)
        if abs(dx) > 0.5:
            self.olhando_direita = dx > 0

        # Identificação de Arquétipos
        eh_rusher = self.tipo in ("velociraptor", "dilofossauro", "carnotauro_jovem", "robo_pilhas", "stalker_noturno", "foxy")
        eh_shooter = self.tipo in ("soldado_plastico", "chitauri", "soldado_thanos", "buzz_bomber")
        eh_boss = self.tipo == "shadow_mclovin"
        eh_creeper = self.tipo in ("creeper", "creeper_pixel")
        eh_slasher = self.tipo in ("slasher", "stalker_noturno", "fantasma_panico")
        eh_velociraptor = self.tipo in ("velociraptor", "dilofossauro")
        eh_campeao = getattr(self, "eh_campeao_alfa", False) and not eh_boss
        eh_campeao_shooter = (
            eh_campeao
            and self.timer_fusivel == 0
            and self.estado_ia not in ("telegrafando", "dash")
            and (self.vida <= self.vida_max * 0.65 or self.estado_ia == "telegrafando_tiro")
        )
        eh_campeao_rusher = (
            (eh_rusher or eh_campeao)
            and not eh_campeao_shooter
            and self.timer_fusivel == 0
        )

        # 0. Comportamento: Creeper (Fusível, inchaço e detonação)
        if eh_creeper:
            if dist < 55.0:
                self.timer_fusivel += 1
                progresso_fusivel = min(1.0, self.timer_fusivel / 55.0)
                tremor = 0.05 if (self.timer_fusivel % 4 < 2) else -0.05
                self.escala_x = 1.0 + progresso_fusivel * 0.35 + tremor
                self.escala_y = 1.0 + progresso_fusivel * 0.35
                if self.timer_fusivel >= 55:
                    self.explodindo = True
                    self.ativo = False
                    return
            elif dist > 75.0 and self.timer_fusivel > 0:
                self.timer_fusivel = max(0, self.timer_fusivel - 2)

        # Modificador de velocidade tático para Slasher (perseguição pelas costas)
        vel_efetiva = self.vel
        if eh_slasher and alvo_olhando_direita is not None:
            # Jogador está virado para o lado do inimigo?
            # Se alvo_olhando_direita é True, jogador olha para x positivo (à direita dele).
            # Se dx < 0, o inimigo está à esquerda do jogador.
            jogador_olhando_inimigo = (alvo_olhando_direita and dx < 0) or ((not alvo_olhando_direita) and dx > 0)
            if jogador_olhando_inimigo:
                vel_efetiva = self.vel * 0.7  # Hesita quando encarado de frente
            else:
                vel_efetiva = self.vel * 1.45  # Bote acelerado ao atacar pelas costas!

        # 1. Comportamento: Rusher / Charger (Investida Telegrafada)
        if eh_campeao_rusher:
            if self._atualizar_estado_investida(alvo_rect, paredes, vel_efetiva, cooldown_pos_dash=90):
                return
            else:
                self.cooldown_especial -= 1
                # Se estiver a média distância (70 a 240 px), inicia telegrafia de investida
                if self.cooldown_especial <= 0 and 70.0 < dist < 240.0:
                    self.estado_ia = "telegrafando"
                    self.timer_ia = 15  # Telegrafa por 15 frames (~0.25s)
                    self.alvo_mira_x = float(alvo_rect.centerx)
                    self.alvo_mira_y = float(alvo_rect.centery)
                    self.vetor_dash = (dx / dist, dy / dist) if dist > 0 else (1.0 if self.olhando_direita else -1.0, 0.0)
                    return

        # 2. Comportamento: Shooter (Disparo com telegrafia de fairness - skill game-ai)
        if eh_shooter or eh_campeao_shooter:
            if self.estado_ia == "telegrafando_tiro":
                if self.timer_ia > 3:
                    self.alvo_mira_x = float(alvo_rect.centerx)
                    self.alvo_mira_y = float(alvo_rect.centery)
                self.timer_ia -= 1
                if self.timer_ia <= 0:
                    self.estado_ia = "normal"
                    self.cooldown_especial = 110
                    if dist > 0:
                        if eh_campeao_shooter:
                            v_proj = 3.5
                            self.disparar_animacao_ataque(14)
                            self.novos_projeteis.append(
                                ProjetilInimigo(self.pos_x, self.pos_y, (dx / dist) * v_proj, (dy / dist) * v_proj, dano=16, cor=(255, 185, 40), raio=6)
                            )
                        else:
                            v_proj = 3.2
                            self.disparar_animacao_ataque(12)
                            self.novos_projeteis.append(
                                ProjetilInimigo(self.pos_x, self.pos_y, (dx / dist) * v_proj, (dy / dist) * v_proj, dano=14, cor=(80, 220, 80))
                            )
                return
            elif self.estado_ia == "normal":
                self.cooldown_especial -= 1
                raio_alcance = 320.0 if eh_campeao_shooter else 280.0
                if self.cooldown_especial <= 0 and dist < raio_alcance:
                    self.estado_ia = "telegrafando_tiro"
                    self.timer_ia = 14  # Telegrafa tiro por 14 frames
                    self.alvo_mira_x = float(alvo_rect.centerx)
                    self.alvo_mira_y = float(alvo_rect.centery)
                    return

        # 3. Shadow McLovin (Fase 2: Modo Fúria com Hadouken sombrio telegrafado e investida alternada)
        if eh_boss and self.vida <= self.vida_max * 0.5:
            if self._atualizar_estado_investida(alvo_rect, paredes, vel_efetiva, cooldown_pos_dash=90):
                return

            elif self.estado_ia == "telegrafando_boss":
                if self.timer_ia > 3:
                    self.alvo_mira_x = float(alvo_rect.centerx)
                    self.alvo_mira_y = float(alvo_rect.centery)
                self.timer_ia -= 1
                if self.timer_ia <= 0:
                    self.estado_ia = "normal"
                    self.cooldown_especial = 130
                    if dist > 0:
                        v_proj = 3.6
                        self.disparar_animacao_ataque(16)
                        self.novos_projeteis.append(
                            ProjetilInimigo(self.pos_x, self.pos_y, (dx / dist) * v_proj, (dy / dist) * v_proj, dano=20, cor=(180, 30, 220), raio=8)
                        )
                return

            elif self.estado_ia == "normal":
                self.cooldown_especial -= 1
                if self.cooldown_especial <= 0:
                    self._boss_alternar_ataque = not self._boss_alternar_ataque
                    self.alvo_mira_x = float(alvo_rect.centerx)
                    self.alvo_mira_y = float(alvo_rect.centery)
                    if 70.0 < dist < 240.0 and self._boss_alternar_ataque:
                        self.estado_ia = "telegrafando"
                        self.timer_ia = 15
                        self.vetor_dash = (dx / dist, dy / dist) if dist > 0 else (1.0 if self.olhando_direita else -1.0, 0.0)
                    else:
                        self.estado_ia = "telegrafando_boss"
                        self.timer_ia = 16
                    return

        # Componente tangencial para Velociraptor (flanqueamento lateral)
        tang_x, tang_y = 0.0, 0.0
        if eh_velociraptor and self.estado_ia == "normal" and 65.0 < dist < 200.0:
            self.flanco_angulo += 0.06
            tang_x = -dy / dist * math.sin(self.flanco_angulo) * 0.6
            tang_y = dx / dist * math.sin(self.flanco_angulo) * 0.6

        # Movimentação padrão de perseguição
        if self.ponto_escape is not None:
            self.timer_escape -= 1
            edx = self.ponto_escape[0] - self.pos_x
            edy = self.ponto_escape[1] - self.pos_y
            edist = math.hypot(edx, edy)
            if edist < 4.0 or self.timer_escape <= 0:
                self.ponto_escape = None
                if dist > 0:
                    self._mover_e_colidir(dx / dist * vel_efetiva, dy / dist * vel_efetiva, paredes, alvo_rect)
            else:
                self._mover_e_colidir(edx / edist * vel_efetiva, edy / edist * vel_efetiva, paredes, alvo_rect)
        elif dist > 0:
            mx = (dx / dist + tang_x) * vel_efetiva
            my = (dy / dist + tang_y) * vel_efetiva
            self._mover_e_colidir(mx, my, paredes, alvo_rect)
            self._anim_timer += 1

        # Atualização do motor de animação
        if self.tempo_hit > 0:
            self.animador.definir_estado("hurt")
        elif self.timer_ataque_anim > 0:
            self.timer_ataque_anim -= 1
            self.animador.definir_estado("attack")
        elif self.estado_ia == "dash":
            self.animador.definir_estado("attack")
        elif self.estado_ia.startswith("telegrafando") or self.timer_fusivel > 0:
            self.animador.definir_estado("idle")
        else:
            self.animador.definir_estado("walk")
        if self.vida_ghost > self.vida:
            self.vida_ghost = max(float(self.vida), self.vida_ghost - max(0.35, (self.vida_ghost - self.vida) * 0.12))
        else:
            self.vida_ghost = float(self.vida)
        self.animador.olhando_direita = self.olhando_direita
        self.animador.atualizar()

    def separar(self, outros: list["Enemy"], paredes: list[pygame.Rect]) -> None:
        """Empurra suavemente para longe de inimigos ativos muito próximos (evita empilhar)."""
        if not self.ativo:
            return
        empurrao_x = 0.0
        empurrao_y = 0.0
        for outro in outros:
            if outro is self or not outro.ativo:
                continue
            dx = self.pos_x - outro.pos_x
            dy = self.pos_y - outro.pos_y
            dist = math.hypot(dx, dy)
            if dist >= DISTANCIA_SEPARACAO:
                continue
            if dist == 0:
                # Exatamente sobrepostos: desempata de forma determinística
                dx, dy, dist = (1.0 if id(self) > id(outro) else -1.0), 0.0, 1.0
            intensidade = (DISTANCIA_SEPARACAO - dist) / DISTANCIA_SEPARACAO * FORCA_SEPARACAO
            empurrao_x += dx / dist * intensidade
            empurrao_y += dy / dist * intensidade
        if empurrao_x or empurrao_y:
            self._mover_e_colidir(empurrao_x, empurrao_y, paredes)

    def aplicar_carimbada_civica(
        self,
        qtd: int,
        golpe_pesado: bool = False,
        dash_strike: bool = False,
    ) -> tuple[int, bool]:
        """
        Carimbada Cívica: ao atingir inimigo atordoado (stun_timer > 0) ou confuso
        (timer_confuso_fake_id > 0) com golpe pesado/dash-strike ou com HP <= 35%:
        - Comuns: 1.8x de dano (execução instantânea se HP <= 35%).
        - Campeões Alfa / Boss: +25% de dano.
        Retorna (dano_ajustado, ocorreu_carimbada).
        """
        em_estado_vulneravel = (
            getattr(self, "stun_timer", 0) > 0
            or getattr(self, "timer_confuso_fake_id", 0) > 0
        )
        hp_baixo = self.vida <= self.vida_max * 0.35
        if not (em_estado_vulneravel and (golpe_pesado or dash_strike or hp_baixo)):
            return qtd, False

        eh_campeao_ou_boss = (self.tipo == "shadow_mclovin") or getattr(self, "eh_campeao_alfa", False)
        if eh_campeao_ou_boss:
            dano_final = round(qtd * 1.25)
        elif hp_baixo:
            dano_final = max(round(qtd * 1.8), self.vida)
        else:
            dano_final = round(qtd * 1.8)
        return dano_final, True

    def tomar_dano(
        self,
        qtd: int,
        knockback_vetor: tuple[float, float] = (0.0, 0.0),
        paredes: list[pygame.Rect] | None = None,
        golpe_pesado: bool = False,
        dash_strike: bool = False,
    ) -> bool:
        """
        Aplica dano ao inimigo, ativa o flash/atordoamento e aplica deslocamento de
        knockback com verificação de colisão com paredes.
        Se golpe_pesado for True, arremessa o inimigo em alta velocidade com física de Wall Splat.
        Retorna True caso a Carimbada Cívica tenha sido ativada no golpe.
        """
        if paredes is None:
            paredes = []

        if getattr(self, "escudo_boss_ativo", False):
            # Barreira Dimensional ativa: reflete ataque sem sofrer dano
            self.tempo_hit = 3
            self.escala_x = 1.15
            self.escala_y = 0.90
            self.evento_carimbada_civica = None
            return False

        if getattr(self, "timer_enfraquecido", 0) > 0:
            # Estado enfraquecido: dano crítico amplificado (+50%)
            qtd = round(qtd * 1.5)

        qtd, carimbada_ocorreu = self.aplicar_carimbada_civica(
            qtd,
            golpe_pesado=golpe_pesado,
            dash_strike=dash_strike,
        )
        if carimbada_ocorreu:
            self.evento_carimbada_civica = {
                "dano": qtd,
                "executado": (self.vida - qtd) <= 0,
                "x": self.pos_x,
                "y": self.pos_y,
            }
        else:
            self.evento_carimbada_civica = None

        self.vida = max(0, self.vida - qtd)
        self.tempo_hit = 6
        self.escala_x = 1.30 if carimbada_ocorreu else 0.80  # Squash de impacto
        self.escala_y = 0.72 if carimbada_ocorreu else 1.25

        kx, ky = knockback_vetor
        dist = math.hypot(kx, ky)
        if dist > 0:
            if golpe_pesado:
                self.aplicar_knockback_pesado(kx / dist * 8.5, ky / dist * 8.5)
            else:
                self._mover_e_colidir(kx / dist * FORCA_KNOCKBACK, ky / dist * FORCA_KNOCKBACK, paredes)

        if self.vida <= 0:
            self.ativo = False

        return carimbada_ocorreu

    def checar_colisao_jogador(self, player_rect: pygame.Rect) -> bool:
        """
        Retorna True se o inimigo estiver ativo, já materializado e seu rect colidir com o jogador.
        """
        if getattr(self, "timer_materializando", 0) > 0:
            return False
        return bool(self.ativo and self.rect.colliderect(player_rect))

    def desenhar_telegrafo_chao(self, tela: pygame.Surface) -> None:
        """
        Projeta a geometria exata da ameaça no chão antes do golpe (padrão Hades / TMNT:SR).
        Zero alocação de pygame.Surface por frame.
        """
        if not self.ativo or getattr(self, "dissipado", False) or getattr(self, "timer_materializando", 0) > 0:
            return

        cx, cy = self.rect.centerx, self.rect.centery + 4

        # 1. Faixa direcional de investida (Rusher / Campeão / Chefe)
        if self.estado_ia == "telegrafando":
            vx, vy = self.vetor_dash
            mag = math.hypot(vx, vy)
            if mag < 1e-4:
                vx = self.alvo_mira_x - self.pos_x
                vy = self.alvo_mira_y - self.pos_y
                mag = math.hypot(vx, vy)
            nx, ny = (vx / mag, vy / mag) if mag > 1e-4 else (1.0 if self.olhando_direita else -1.0, 0.0)
            px, py = -ny, nx

            eh_elite = (self.tipo == "shadow_mclovin") or getattr(self, "eh_campeao_alfa", False)
            comp = 72.0 if eh_elite else 54.0
            hw = 7.0
            sx, sy = float(cx), float(cy)
            ex, ey = sx + nx * comp, sy + ny * comp

            pts_ext = [
                (round(sx + px * hw), round(sy + py * hw)),
                (round(sx - px * hw), round(sy - py * hw)),
                (round(ex - px * (hw * 0.55)), round(ey - py * (hw * 0.55))),
                (round(ex + nx * 6.0), round(ey + ny * 6.0)),
                (round(ex + px * (hw * 0.55)), round(ey + py * (hw * 0.55))),
            ]
            pygame.draw.polygon(tela, (95, 18, 28), pts_ext)
            pygame.draw.polygon(tela, (215, 55, 65), pts_ext, 1)

            prog = max(0.15, min(1.0, 1.0 - (self.timer_ia / 16.0)))
            comp_in = comp * prog
            ix, iy = sx + nx * comp_in, sy + ny * comp_in
            pts_in = [
                (round(sx + px * (hw * 0.55)), round(sy + py * (hw * 0.55))),
                (round(sx - px * (hw * 0.55)), round(sy - py * (hw * 0.55))),
                (round(ix - px * (hw * 0.35)), round(iy - py * (hw * 0.35))),
                (round(ix + px * (hw * 0.35)), round(iy + py * (hw * 0.35))),
            ]
            pygame.draw.polygon(tela, (235, 65, 75), pts_in)

        # 2. Zona circular de explosão do Creeper (espelha raio real de 62px)
        elif self.tipo in ("creeper", "creeper_pixel") and self.timer_fusivel > 0:
            raio_max = 62
            prog = max(0.05, min(1.0, self.timer_fusivel / 55.0))
            cor_anel = (255, 70, 60) if (self.timer_fusivel // 4) % 2 == 0 else (255, 185, 55)
            pygame.draw.circle(tela, (215, 55, 50), (cx, cy), raio_max, 1)
            raio_prog = max(2, int(raio_max * prog))
            pygame.draw.circle(tela, cor_anel, (cx, cy), raio_prog, 1)

        # 3. Linha de mira laser para projéteis telegrafados
        elif self.estado_ia in ("telegrafando_tiro", "telegrafando_boss"):
            tx, ty = round(self.alvo_mira_x), round(self.alvo_mira_y)
            cor_mira = (255, 220, 110) if self.timer_ia <= 4 else ((215, 85, 255) if self.estado_ia == "telegrafando_boss" else (255, 90, 70))
            pygame.draw.line(tela, cor_mira, (self.rect.centerx, self.rect.centery + 2), (tx, ty), 1)
            pygame.draw.circle(tela, cor_mira, (tx, ty), 5, 1)

    def desenhar(self, surface: pygame.Surface) -> None:
        """
        Renderiza sombra reativa, sprite (ou placeholder), silhueta cacheada,
        contorno semântico reativo, squash & stretch e barra de vida quando ferido.
        """
        if not self.ativo:
            return

        t_mat = getattr(self, "timer_materializando", 0)
        escala_warp = 1.0
        if t_mat > 0:
            dur_mat = max(1, getattr(self, "duracao_materializando", 22))
            prog_mat = 1.0 - (t_mat / float(dur_mat))
            escala_warp = 0.45 + 0.55 * prog_mat
            cor_warp = (0, 235, 255) if (t_mat // 3) % 2 == 0 else (210, 75, 245)
            raio_warp = max(6, int(18 * (1.0 - prog_mat * 0.45)))
            pygame.draw.ellipse(surface, cor_warp, (self.rect.centerx - raio_warp, self.rect.bottom - 5, raio_warp * 2, 10), 1)
        if getattr(self, "eh_campeao_alfa", False):
            pulso_c = (self._anim_timer // 4) % 2
            cor_anel_c = (255, 215, 40) if pulso_c == 0 else (255, 120, 40)
            pygame.draw.ellipse(surface, cor_anel_c, (self.rect.centerx - 16, self.rect.bottom - 5, 32, 9), 1)

        fator_campeao = self.obter_escala_campeao()
        larg_sombra = max(10, min(44, round(24 * self.escala_x * fator_campeao * escala_warp)))
        sombra = _obter_sombra_inimigo(larg_sombra, 8)
        surface.blit(sombra, sombra.get_rect(center=(self.rect.centerx, self.rect.bottom)))

        em_antecipacao_final = self.estado_ia.startswith("telegrafando") and 0 < self.timer_ia <= 6
        cor_contorno = (255, 240, 120) if em_antecipacao_final else self.obter_cor_contorno()
        offset_recuo_x = (-2 if self.olhando_direita else 2) if em_antecipacao_final else 0
        if self.sprite is not None:
            img_base = self.animador.obter_quadro_atual()
            sx = self.escala_x * fator_campeao * escala_warp
            sy = self.escala_y * fator_campeao * escala_warp
            if em_antecipacao_final:
                sx *= 1.12
                sy *= 0.86
            tem_escala = abs(sx - 1.0) > 0.02 or abs(sy - 1.0) > 0.02
            if tem_escala:
                nw = max(2, round(img_base.get_width() * sx))
                nh = max(2, round(img_base.get_height() * sy))
            else:
                nw, nh = img_base.get_width(), img_base.get_height()

            if self.tempo_hit > 0:
                img_tint = silhueta(img_base, (255, 255, 255))
            elif self.estado_ia.startswith("telegrafando") and not em_antecipacao_final and (self.timer_ia // 3) % 2 == 0:
                img_tint = silhueta(img_base, (255, 50, 50))  # Flash vermelho de telegrafia inicial
            else:
                img_tint = img_base

            img = _obter_escalado_inimigo(img_tint, nw, nh) if tem_escala else img_tint
            destino = img.get_rect(midbottom=(self.rect.centerx + offset_recuo_x, self.rect.bottom + 1))

            # Borda / contorno semântico tático em cache para leitura instantânea no combate
            borda_base = silhueta(img_base, cor_contorno)
            borda_final = _obter_escalado_inimigo(borda_base, nw, nh) if tem_escala else borda_base
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                surface.blit(borda_final, (destino.x + ox, destino.y + oy))

            surface.blit(img, destino)
            if em_antecipacao_final:
                olho_y = destino.top + max(4, round(destino.height * 0.28))
                olho_cx = destino.centerx + (3 if self.olhando_direita else -3)
                pygame.draw.rect(surface, (255, 250, 160), (olho_cx - 3, olho_y, 2, 2))
                pygame.draw.rect(surface, (255, 250, 160), (olho_cx + 1, olho_y, 2, 2))
            topo = destino.top
        else:
            # Borda semântica ao redor do placeholder
            rect_desenho = self.rect.move(offset_recuo_x, 0)
            pygame.draw.rect(surface, cor_contorno, rect_desenho.inflate(2, 2), 1)
            self._desenhar_placeholder(surface)
            if em_antecipacao_final:
                olho_y = rect_desenho.top + max(4, round(rect_desenho.height * 0.28))
                olho_cx = rect_desenho.centerx + (3 if self.olhando_direita else -3)
                pygame.draw.rect(surface, (255, 250, 160), (olho_cx - 3, olho_y, 2, 2))
                pygame.draw.rect(surface, (255, 250, 160), (olho_cx + 1, olho_y, 2, 2))
            topo = rect_desenho.top

        # Barreira Dimensional ativa no Chefe
        if getattr(self, "escudo_boss_ativo", False):
            desenhar_halo_luz(surface, self.rect.centerx, self.rect.centery, 30, (180, 65, 255), alpha_max=45)
            raio_escudo = 28 + (self._anim_timer % 6)
            pygame.draw.circle(surface, (160, 40, 230), self.rect.center, raio_escudo, 2)
            pygame.draw.circle(surface, (220, 110, 255), self.rect.center, raio_escudo - 3, 1)
            pygame.draw.arc(surface, (255, 255, 255), (self.rect.centerx - raio_escudo, self.rect.centery - raio_escudo, raio_escudo * 2, raio_escudo * 2), (self._anim_timer * 0.1) % 6.28, ((self._anim_timer * 0.1) % 6.28) + 1.2, 2)

        # Efeito de perplexidade comica do Fake ID ('?' pulsante)
        if getattr(self, "timer_confuso_fake_id", 0) > 0:
            pulso_q = (self._anim_timer // 6) % 2
            qy = topo - 16 - pulso_q
            qx = self.rect.centerx
            pygame.draw.circle(surface, (15, 15, 20), (qx, qy + 4), 6)
            cor_q = (255, 235, 60) if pulso_q == 0 else (255, 180, 40)
            pygame.draw.rect(surface, cor_q, (qx - 2, qy, 4, 2))
            pygame.draw.rect(surface, cor_q, (qx + 1, qy + 2, 2, 2))
            pygame.draw.rect(surface, cor_q, (qx - 1, qy + 4, 2, 2))
            pygame.draw.rect(surface, cor_q, (qx - 1, qy + 7, 2, 2))

        # Efeito de atordoado / enfraquecido / Wall Splat stun (estrelas orbitando)
        if getattr(self, "timer_enfraquecido", 0) > 0 or getattr(self, "stun_timer", 0) > 0:
            ang = self._anim_timer * 0.18
            for delta, cor_star in [(0, (255, 235, 60)), (3.14, (60, 220, 255))]:
                sx = round(self.rect.centerx + math.cos(ang + delta) * 16)
                sy = round(topo - 6 + math.sin(ang + delta) * 5)
                pygame.draw.circle(surface, cor_star, (sx, sy), 3)

        # Coroa Pixel Art de Campeão Alfa (Horda 3)
        if getattr(self, "eh_campeao_alfa", False) and not (self.estado_ia.startswith("telegrafando") or self.timer_fusivel > 0):
            cx_coroa = self.rect.centerx
            cy_coroa = topo - 12 - (1 if (self._anim_timer // 10) % 2 == 0 else 0)
            pts_coroa = [
                (cx_coroa - 5, cy_coroa + 4),
                (cx_coroa - 5, cy_coroa),
                (cx_coroa - 2, cy_coroa + 2),
                (cx_coroa, cy_coroa - 1),
                (cx_coroa + 2, cy_coroa + 2),
                (cx_coroa + 5, cy_coroa),
                (cx_coroa + 5, cy_coroa + 4),
            ]
            pygame.draw.polygon(surface, (255, 215, 0), pts_coroa)
            pygame.draw.polygon(surface, (40, 25, 5), pts_coroa, 1)

        # Aura de fúria no Shadow McLovin quando HP <= 50%
        if self.tipo == "shadow_mclovin" and self.vida <= self.vida_max * 0.5:
            desenhar_halo_luz(surface, self.rect.centerx, self.rect.centery, 26, (210, 45, 255), alpha_max=50)
            raio_aura = 20 + (self._anim_timer % 6)
            pygame.draw.circle(surface, (150, 30, 200), self.rect.center, raio_aura, 1)

        # Indicador de telegrafia em placeholder (fora dos últimos 6 frames de antecipação)
        if self.estado_ia.startswith("telegrafando") and not em_antecipacao_final and self.sprite is None:
            pygame.draw.rect(surface, (255, 50, 50), self.rect, 2)

        # Alerta telegrafado de perigo / Perfect Dash window ('!')
        if self.estado_ia.startswith("telegrafando") or self.timer_fusivel > 0:
            alerta_x = self.rect.centerx
            alerta_y = topo - 14
            cor_alerta = (255, 50, 50) if self.timer_fusivel > 0 else (255, 235, 40)
            pygame.draw.rect(surface, (15, 15, 20), (alerta_x - 3, alerta_y - 2, 7, 11))
            pygame.draw.rect(surface, cor_alerta, (alerta_x - 1, alerta_y, 3, 5))
            pygame.draw.rect(surface, cor_alerta, (alerta_x - 1, alerta_y + 6, 3, 2))

        if self.vida < self.vida_max:
            largura = 40 if self.tipo == "shadow_mclovin" else 28
            altura = 4
            topo_barra = topo - 8
            bx = self.rect.centerx - largura // 2
            by = topo_barra

            # Moldura escura de 1px para contraste absoluto em qualquer terreno
            pygame.draw.rect(surface, (8, 10, 15), (bx - 1, by - 1, largura + 2, altura + 2))
            pygame.draw.rect(surface, (35, 12, 15), (bx, by, largura, altura))

            # Gradiente de saúde 8-bit reativo
            pct = max(0.0, min(1.0, self.vida / self.vida_max))
            preenchido = max(1, round(largura * pct))
            if self.tipo == "shadow_mclovin":
                cor_barra = (190, 50, 230)  # Púrpura cósmico do chefe
            elif pct > 0.50:
                cor_barra = (60, 225, 90)   # Verde vibrante
            elif pct > 0.25:
                cor_barra = (255, 195, 45)  # Amarelo/âmbar de alerta
            else:
                cor_barra = (235, 50, 50)   # Vermelho crítico

            pygame.draw.rect(surface, cor_barra, (bx, by, preenchido, altura))

    def _desenhar_placeholder(self, surface: pygame.Surface) -> None:
        if self.tempo_hit > 0:
            pygame.draw.rect(surface, (255, 255, 255), self.rect)
            return

        # Shadow McLovin: versão sombria com olhos vermelhos brilhantes e aura escura
        if self.tipo == "shadow_mclovin":
            pygame.draw.rect(surface, (25, 20, 35), self.rect)
            pygame.draw.rect(surface, (75, 20, 110), self.rect, 1)
            # Olhos vermelhos brilhantes
            pygame.draw.rect(surface, (255, 30, 60), (self.rect.x + 2, self.rect.y + 3, 2, 2))
            pygame.draw.rect(surface, (255, 30, 60), (self.rect.right - 4, self.rect.y + 3, 2, 2))
            # Jaqueta rasgada sombria
            pygame.draw.rect(surface, (15, 10, 20), (self.rect.x + 1, self.rect.bottom - 4, self.rect.width - 2, 3))
            return

        pygame.draw.rect(surface, (145, 42, 42), self.rect)
        pygame.draw.rect(surface, (90, 25, 25), (self.rect.x, self.rect.bottom - 2, self.rect.width, 2))
        pygame.draw.rect(surface, (245, 215, 45), (self.rect.x + 2, self.rect.y + 3, 2, 2))
        pygame.draw.rect(surface, (245, 215, 45), (self.rect.right - 4, self.rect.y + 3, 2, 2))

