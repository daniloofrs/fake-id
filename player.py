"""
Módulo do Jogador (Player) para o jogo McLovin: Multiverso 8-Bit.
Segue estritamente o contrato definido na Seção 3 de INTERFACES.md (v2).
"""

from __future__ import annotations

import math
import pygame

from recursos import carregar_sprite

SPRITE_PADRAO = "assets/Personagens/mclovin_walk_0.png"
ALTURA_SPRITE = 44          # px na resolução lógica 640x360 (HD 16-bit)
ESCALA_QUARTO_PROLOGO = 1.85 # Fator de proporção visual indoor para o Quarto de Fogell (Fase 0)
TAMANHO_HITBOX_ATAQUE = 28
FORCA_KNOCKBACK = 6.0       # px por passo no instante do impacto
ATRITO_KNOCKBACK = 0.78     # fator de decaimento por passo
CORNER_SLIDE_MAX_OVERLAP = 8
CORNER_SLIDE_NUDGE = 2.2
DEADZONE_RADIAL_PADRAO = 0.22
FRAMES_ACELERACAO = 3
FRAMES_FRENAGEM = 4
AIM_ASSIST_ANGULO_GRAUS = 22.0
AIM_ASSIST_ALCANCE = 64.0
LEAN_ANGULO_GRAUS = 5

_CACHE_SOMBRA_PLAYER: dict[tuple[int, int], pygame.Surface] = {}


def aplicar_deadzone_radial(
    ax: float,
    ay: float,
    zona_morta: float = DEADZONE_RADIAL_PADRAO,
) -> tuple[float, float]:
    """Aplica deadzone radial ao vetor analógico e reescala suavemente de [zona_morta, 1] para [0, 1]."""
    mag = math.hypot(ax, ay)
    if mag < zona_morta or mag <= 0.0 or zona_morta >= 1.0:
        return (0.0, 0.0)
    mag_clamped = min(1.0, mag)
    nova_mag = (mag_clamped - zona_morta) / (1.0 - zona_morta)
    escala = nova_mag / mag
    return (ax * escala, ay * escala)


def _obter_sombra_player(largura: int, altura: int) -> pygame.Surface:
    """Retorna superfície de sombra de contato elíptica cacheada (zero-alloc pós-warmup)."""
    chave = (max(6, int(largura)), max(2, int(altura)))
    surf = _CACHE_SOMBRA_PLAYER.get(chave)
    if surf is None:
        if len(_CACHE_SOMBRA_PLAYER) >= 64:
            _CACHE_SOMBRA_PLAYER.clear()
        surf = pygame.Surface(chave, pygame.SRCALPHA)
        pygame.draw.ellipse(surf, (0, 0, 0, 110), surf.get_rect())
        _CACHE_SOMBRA_PLAYER[chave] = surf
    return surf


class Player:
    def __init__(self, x: float, y: float, sprite_path: str | None = SPRITE_PADRAO) -> None:
        """
        Inicializa o jogador na posição informada.

        Atributos de Dimensão e Posição:
        - rect: pygame.Rect (24x32 pixels, centrado em (x, y)) — hitbox do corpo
        - olhando_direcao: tuple[int, int] (inicia em (1, 0))
        - olhando_direita: bool (espelhamento do sprite)

        Atributos Base e Persistentes:
        - vida_max: int = 100
        - vida: int = 100
        - resistencia: float = 0.0  # Fração de redução de dano (teto aplicado: 0.60)
        - ataque: int = 15
        - vel: float = 1.5          # Pixels por passo lógico canônico
        - fragmentos: int = 0       # Quantidade de fragmentos (0 a 10)
        - itens: list[str] = []
        - mascotes: list[str] = []

        Atributos de Combate:
        - atacando, tempo_ataque, cooldown_ataque, hitbox_ataque, invulneravel_timer
        - inimigos_atingidos: set[int] (1 acerto por alvo a cada golpe)
        - kb_vx, kb_vy: float (knockback que decai a cada passo)
        """
        self.rect: pygame.Rect = pygame.Rect(0, 0, 24, 32)
        self.rect.center = (round(x), round(y))
        self.x: float = float(self.rect.centerx)
        self.y: float = float(self.rect.centery)

        self.olhando_direcao: tuple[int, int] = (1, 0)
        self.olhando_direita: bool = True
        self.vida_max: int = 100
        self.vida: int = 100
        self.vida_ghost: float = 100.0
        self.resistencia: float = 0.0
        self.ataque: int = 15
        self.vel: float = 1.5
        self.fragmentos: int = 0
        self.itens: list[str] = []
        self.mascotes: list[str] = []

        # Drops e Buffs Temporários de Combate
        self.escudo_ativo: bool = False
        self.boost_vel_timer: int = 0

        self.atacando: bool = False
        self.tempo_ataque: int = 0
        self.cooldown_ataque: int = 0
        self.hitbox_ataque: pygame.Rect = pygame.Rect(0, 0, 0, 0)
        self.buffer_ataque_timer: int = 0
        self.combo_golpe_atual: int = 1
        self.timer_combo_golpe: int = 0
        self.golpe_pesado: bool = False
        self.golpe_dash_strike: bool = False
        self._ultimas_paredes: list[pygame.Rect] = []
        self.invulneravel_timer: int = 0
        self.hit_flash_timer: int = 0
        self.inimigos_atingidos: set[int] = set()
        self.kb_vx: float = 0.0
        self.kb_vy: float = 0.0
        self.rastro_teia: tuple[tuple[float, float], tuple[float, float], int] | None = None

        # Dash / Esquiva Rápida com I-Frames
        self.dash_timer: int = 0
        self.dash_cooldown: int = 0
        self.dash_cooldown_max: int = 30
        self.dash_vx: float = 0.0
        self.dash_vy: float = 0.0
        self.sombras_dash: list[dict] = []
        self.perfect_dash_timer: int = 0
        self.perfect_dash_ativo: bool = False
        self.dash_just_started: bool = False
        self.buffer_dash_timer: int = 0
        self.vetor_movimento: tuple[float, float] = (0.0, 0.0)
        self._vel_ramp_x: float = 0.0
        self._vel_ramp_y: float = 0.0
        self.evento_poeira_frenagem: bool = False
        self._direcao_aim_ataque: tuple[float, float] | None = None

        # Troca Tática de Armas e Habilidade Suprema ("Autoridade Havaiana")
        self.arma_equipada: str | None = None
        self.energia_supremo: float = 0.0
        self.supremo_timer: int = 0

        # Sprint 2: Quick-Swap Cancel, Just-Frame Deflect e Febre Havaiana
        self.duracao_ataque: int = 10
        self.quick_swap_ativo: bool = False
        self.quick_swap_cd: int = 0
        self._golpe_quick_swap: bool = False
        self.combo_atual: int = 0
        self._febre_havaiana_forcar: bool = False

        # Habilidade Ativa de Assinatura ('I AM MCLOVIN!')
        self.cooldown_fake_id: int = 0
        self.cooldown_fake_id_max: int = 900  # 15s a 60 FPS
        self.timer_anim_fake_id: int = 0

        # Visual e Animação
        self.sprite: pygame.Surface | None = carregar_sprite(sprite_path, ALTURA_SPRITE)
        self._sprite_esq: pygame.Surface | None = (
            pygame.transform.flip(self.sprite, True, False) if self.sprite else None
        )
        from animacao import criar_animador_entidade, AnimadorSprite
        self.animador: AnimadorSprite = criar_animador_entidade(self.sprite, tipo="player")
        self.andando: bool = False
        self.anim_timer: int = 0
        self.escala_x: float = 1.0
        self.escala_y: float = 1.0
        self._sombra = pygame.Surface((24, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self._sombra, (0, 0, 0, 110), self._sombra.get_rect())
        self.ocluso_no_frame: bool = False
        self._cache_silhueta_oclusao: dict[tuple[int, int, int], pygame.Surface] = {}
        self._cache_afterimage_dash: dict[tuple[int, tuple[int, int, int], int], pygame.Surface] = {}
        self._cache_hit_flash: dict[tuple[int, int, int], pygame.Surface] = {}
        self._cache_lean_sprite: dict[tuple[int, int, int, int], pygame.Surface] = {}
        self.fase_atual: int = 1
        self._sprites_armas: dict[str, pygame.Surface] = {}
        self.timer_rosto_anim: int = 0

    # ------------------------------------------------------------------ movimento
    def _tentar_corner_slide(
        self,
        parede: pygame.Rect,
        eixo: str,
        paredes: list[pygame.Rect],
    ) -> None:
        """Aplica corner nudge quando há sobreposição rasa (<= 8 px) e espaço adjacente livre."""
        if eixo == "x":
            overlap_a = self.rect.bottom - parede.top
            overlap_b = parede.bottom - self.rect.top
            if 0 < overlap_a <= CORNER_SLIDE_MAX_OVERLAP and overlap_a <= overlap_b:
                nudge = -CORNER_SLIDE_NUDGE
            elif 0 < overlap_b <= CORNER_SLIDE_MAX_OVERLAP:
                nudge = CORNER_SLIDE_NUDGE
            else:
                return
            novo_y = self.y + nudge
            teste = self.rect.copy()
            teste.centery = round(novo_y)
            if not any(teste.colliderect(p) for p in paredes):
                self.y = novo_y
                self.rect.centery = teste.centery
        else:
            overlap_a = self.rect.right - parede.left
            overlap_b = parede.right - self.rect.left
            if 0 < overlap_a <= CORNER_SLIDE_MAX_OVERLAP and overlap_a <= overlap_b:
                nudge = -CORNER_SLIDE_NUDGE
            elif 0 < overlap_b <= CORNER_SLIDE_MAX_OVERLAP:
                nudge = CORNER_SLIDE_NUDGE
            else:
                return
            novo_x = self.x + nudge
            teste = self.rect.copy()
            teste.centerx = round(novo_x)
            if not any(teste.colliderect(p) for p in paredes):
                self.x = novo_x
                self.rect.centerx = teste.centerx

    def _mover(self, mx: float, my: float, paredes: list[pygame.Rect]) -> None:
        """Desloca resolvendo colisões separadamente em X e Y, com corner-sliding em quinas rasas."""
        if abs(self.x - self.rect.centerx) > 1.5:
            self.x = float(self.rect.centerx)
        if abs(self.y - self.rect.centery) > 1.5:
            self.y = float(self.rect.centery)
        if mx != 0.0:
            self.x += mx
            self.rect.centerx = round(self.x)
            colidiu_x = None
            for parede in paredes:
                if self.rect.colliderect(parede):
                    if mx > 0:
                        self.rect.right = parede.left
                    else:
                        self.rect.left = parede.right
                    self.x = float(self.rect.centerx)
                    colidiu_x = parede
            if colidiu_x is not None and (my == 0.0 or self.dash_timer > 0):
                self._tentar_corner_slide(colidiu_x, "x", paredes)

        if my != 0.0:
            self.y += my
            self.rect.centery = round(self.y)
            colidiu_y = None
            for parede in paredes:
                if self.rect.colliderect(parede):
                    if my > 0:
                        self.rect.bottom = parede.top
                    else:
                        self.rect.top = parede.bottom
                    self.y = float(self.rect.centery)
                    colidiu_y = parede
            if colidiu_y is not None and (mx == 0.0 or self.dash_timer > 0):
                self._tentar_corner_slide(colidiu_y, "y", paredes)

    def _atualizar_rampa_velocidade(self, alvo_x: float, alvo_y: float) -> tuple[float, float]:
        """Resposta imediata (1f) na aceleração com pivot snap + frenagem suave (4f) e poeira."""
        rx, ry = self._vel_ramp_x, self._vel_ramp_y
        if alvo_x != 0.0 or alvo_y != 0.0:
            mag_atual = math.hypot(rx, ry)
            if mag_atual > 0.0 and (rx * alvo_x + ry * alvo_y) < -0.1:
                if mag_atual >= 0.45:
                    self.evento_poeira_frenagem = True
            self._vel_ramp_x = alvo_x
            self._vel_ramp_y = alvo_y
            return (alvo_x, alvo_y)

        passo = 1.0 / FRAMES_FRENAGEM
        diff_x = -rx
        diff_y = -ry
        dist = math.hypot(diff_x, diff_y)
        if dist <= passo + 1e-6 or dist == 0.0:
            rx, ry = 0.0, 0.0
        else:
            escala = passo / dist
            rx += diff_x * escala
            ry += diff_y * escala

        self._vel_ramp_x = rx
        self._vel_ramp_y = ry
        return (rx, ry)

    def processar_input(
        self,
        teclas,
        paredes: list[pygame.Rect],
        input_gamepad: tuple[float, float, bool, bool] | None = None,
    ) -> None:
        """
        Lê teclas pressionadas e input opcional de gamepad:
        - W / S / A / D ou analógico/D-pad para movimentação.
        - ESPAÇO / J ou Botão A do gamepad para atacar.
        - LSHIFT / RSHIFT / K ou Botão B/X/RB do gamepad para esquiva (dash).
        """
        def _tecla(k: int) -> bool:
            try:
                return bool(teclas[k])
            except (KeyError, IndexError, TypeError):
                return False

        dx = 0.0
        dy = 0.0
        if _tecla(pygame.K_w) or _tecla(pygame.K_UP):
            dy -= 1.0
        if _tecla(pygame.K_s) or _tecla(pygame.K_DOWN):
            dy += 1.0
        if _tecla(pygame.K_a) or _tecla(pygame.K_LEFT):
            dx -= 1.0
        if _tecla(pygame.K_d) or _tecla(pygame.K_RIGHT):
            dx += 1.0

        self.evento_poeira_frenagem = False

        gp_ataque = False
        gp_dash = False
        if input_gamepad is not None:
            if len(input_gamepad) >= 4:
                gp_dx, gp_dy, gp_atk, gp_dsh = input_gamepad
                gp_dash = gp_dsh
            else:
                gp_dx, gp_dy, gp_atk = input_gamepad[:3]
            gp_dx, gp_dy = aplicar_deadzone_radial(gp_dx, gp_dy, DEADZONE_RADIAL_PADRAO)
            dx += gp_dx
            dy += gp_dy
            gp_ataque = gp_atk

        dx = max(-1.0, min(1.0, dx))
        dy = max(-1.0, min(1.0, dy))

        self.andando = dx != 0.0 or dy != 0.0
        if self.andando:
            self.olhando_direcao = (1 if dx > 0.1 else (-1 if dx < -0.1 else 0), 1 if dy > 0.1 else (-1 if dy < -0.1 else 0))
            if self.olhando_direcao == (0, 0):
                self.olhando_direcao = (1 if dx >= 0 else -1, 0)
            if dx != 0.0:
                self.olhando_direita = dx > 0

        if dx != 0.0 and dy != 0.0:
            mag_in = math.hypot(dx, dy)
            if mag_in > 1.0:
                dx /= mag_in
                dy /= mag_in

        # Resincroniza ponto flutuante se rect foi alterado externamente
        if abs(self.x - self.rect.centerx) > 1.5:
            self.x = float(self.rect.centerx)
        if abs(self.y - self.rect.centery) > 1.5:
            self.y = float(self.rect.centery)

        self.vetor_movimento = (dx, dy)
        ramp_dx, ramp_dy = self._atualizar_rampa_velocidade(dx, dy)

        # Acionamento da Esquiva / Dash com Input Buffer
        quer_dash = _tecla(pygame.K_LSHIFT) or _tecla(pygame.K_RSHIFT) or _tecla(pygame.K_k) or gp_dash
        if quer_dash:
            if self.dash_cooldown == 0 and self.dash_timer == 0 and not getattr(self, "atordoado", False):
                self.iniciar_dash(dx, dy)
            else:
                self.buffer_dash(8)

        if self.dash_timer > 0:
            mov_x = self.dash_vx
            mov_y = self.dash_vy
            img_atual = self.animador.obter_quadro_atual() if self.animador else self.sprite
            if img_atual is not None:
                cor_rastro = (255, 215, 0) if getattr(self, "perfect_dash_ativo", False) else (0, 235, 255)
                self.sombras_dash.append({
                    "surf": img_atual,
                    "pos": (self.rect.centerx, self.rect.bottom + 1),
                    "alpha": 170.0,
                    "cor": cor_rastro,
                })
        else:
            fator_vel = 1.0
            if self.boost_vel_timer > 0:
                fator_vel += 0.30
            if getattr(self, "perfect_dash_timer", 0) > 0:
                fator_vel += 0.15
            if self.febre_havaiana_ativa:
                fator_vel += 0.12
            vel_atual = self.vel * 2.0 * fator_vel
            mov_x = ramp_dx * vel_atual + self.kb_vx
            mov_y = ramp_dy * vel_atual + self.kb_vy

        self._mover(mov_x, mov_y, paredes)

        # Decaimento do knockback
        self.kb_vx *= ATRITO_KNOCKBACK
        self.kb_vy *= ATRITO_KNOCKBACK
        if abs(self.kb_vx) < 0.05:
            self.kb_vx = 0.0
        if abs(self.kb_vy) < 0.05:
            self.kb_vy = 0.0

        self._ultimas_paredes = paredes

        # Disparo de golpe/ataque com Input Buffer (skill input-systems) + Dash-Strike
        quer_atacar = _tecla(pygame.K_SPACE) or _tecla(pygame.K_j) or gp_ataque
        if quer_atacar:
            if self.dash_timer > 0 and not self.atacando:
                self.iniciar_ataque(dash_strike=True, obstaculos=paredes)
            elif self.cooldown_ataque == 0 and not self.atacando and self.dash_timer <= 0:
                self.iniciar_ataque(dash_strike=False, obstaculos=paredes)
            else:
                self.buffer_ataque(8)

        # Teia do Homem-Aranha (acionada com E se possuir o item)
        if _tecla(pygame.K_e) and "Teia do Homem-Aranha" in self.itens:
            pass

    def iniciar_dash(self, dir_x: float = 0.0, dir_y: float = 0.0) -> bool:
        """
        Executa uma esquiva rápida na direção do movimento (ou do olhar):
        - Imunidade a dano temporária (I-frames).
        - Impulso veloz (7.6 px/frame) por 8 frames.
        - Cooldown de 40 frames (~0.66s).
        """
        if self.dash_cooldown > 0 or self.dash_timer > 0:
            return False

        if dir_x == 0.0 and dir_y == 0.0:
            dir_x, dir_y = self.olhando_direcao
        dist = math.hypot(dir_x, dir_y)
        if dist > 0:
            dir_x /= dist
            dir_y /= dist
        else:
            dir_x, dir_y = 1.0, 0.0

        self.dash_vx = dir_x * 7.6
        self.dash_vy = dir_y * 7.6
        self.dash_timer = 10
        self.dash_cooldown = self.dash_cooldown_max
        self.dash_just_started = True
        self.invulneravel_timer = max(self.invulneravel_timer, 15)
        if abs(dir_x) >= abs(dir_y):
            self.escala_x = 1.24
            self.escala_y = 0.80
        else:
            self.escala_x = 0.82
            self.escala_y = 1.22

        img_dash = self.animador.obter_quadro_atual() if self.animador else self.sprite
        if img_dash is not None:
            cor_rastro = (255, 215, 0) if getattr(self, "perfect_dash_ativo", False) else (0, 235, 255)
            self.sombras_dash.append({
                "pos": (self.rect.centerx, self.rect.bottom + 1),
                "surf": img_dash,
                "alpha": 180.0,
                "cor": cor_rastro,
            })

        try:
            from audio import get_audio
            get_audio().tocar("dash")
        except Exception:
            pass
        return True

    # ------------------------------------------------------------------ combate
    def _buscar_direcao_aim_assist(
        self,
        alvos_aim: list | tuple | None,
    ) -> tuple[float, float] | None:
        """Retorna direção unitária ao alvo mais próximo no cone frontal (±22°, alcance 64 px)."""
        if not alvos_aim:
            return None
        fx, fy = self.olhando_direcao
        mag_f = math.hypot(fx, fy)
        if mag_f <= 0.0:
            fnx, fny = 1.0, 0.0
        else:
            fnx, fny = fx / mag_f, fy / mag_f

        cos_limite = math.cos(math.radians(AIM_ASSIST_ANGULO_GRAUS))
        melhor_dist = AIM_ASSIST_ALCANCE + 1e-6
        melhor_dir: tuple[float, float] | None = None
        cx, cy = float(self.rect.centerx), float(self.rect.centery)

        for alvo in alvos_aim:
            if hasattr(alvo, "vivo") and not alvo.vivo:
                continue
            if hasattr(alvo, "vida") and alvo.vida <= 0:
                continue
            if isinstance(alvo, pygame.Rect):
                tx, ty = float(alvo.centerx), float(alvo.centery)
            elif hasattr(alvo, "rect"):
                tx, ty = float(alvo.rect.centerx), float(alvo.rect.centery)
            elif isinstance(alvo, (tuple, list)) and len(alvo) >= 2:
                tx, ty = float(alvo[0]), float(alvo[1])
            elif hasattr(alvo, "x") and hasattr(alvo, "y"):
                tx, ty = float(alvo.x), float(alvo.y)
            else:
                continue

            vx, vy = tx - cx, ty - cy
            dist = math.hypot(vx, vy)
            if dist <= 0.0 or dist > AIM_ASSIST_ALCANCE:
                continue
            ux, uy = vx / dist, vy / dist
            if (fnx * ux + fny * uy) >= cos_limite and dist < melhor_dist:
                melhor_dist = dist
                melhor_dir = (ux, uy)

        return melhor_dir

    def iniciar_ataque(
        self,
        dash_strike: bool = False,
        obstaculos: list[pygame.Rect] | None = None,
        alvos_aim: list | tuple | None = None,
    ) -> None:
        """
        Ativa o estado de ataque com a animação expressiva do Nano Banana:
        - Combo de socos fluido: golpe 1 -> 2 -> 3 (Finalizador Pesado / Wall Splat).
        - Dash-Strike: atacar durante o Dash converte o impulso em investida expandida.
        - Micro-lunge ofensivo respeitando colisões de parede e aim-assist cônico opcional.
        """
        self.atacando = True
        self.duracao_ataque = 10
        self.tempo_ataque = self.duracao_ataque
        self.golpe_dash_strike = bool(dash_strike)
        if self.golpe_dash_strike:
            self.dash_timer = min(self.dash_timer, 2)

        usando_quick_swap = getattr(self, "quick_swap_ativo", False)
        if usando_quick_swap:
            self.quick_swap_ativo = False
            self._golpe_quick_swap = True
        else:
            self._golpe_quick_swap = False

        # Progressão de combo de golpes melee (1 -> 2 -> 3)
        if self.timer_combo_golpe > 0:
            self.combo_golpe_atual = (self.combo_golpe_atual % 3) + 1
        else:
            self.combo_golpe_atual = 1
        self.timer_combo_golpe = 35

        self.golpe_pesado = (
            self.golpe_dash_strike
            or (self.combo_golpe_atual == 3)
            or (self.obter_tipo_arma() == "picareta")
            or ("Martelo de Thor" in self.itens)
        )

        # Micro-lunge ofensivo seguro (com aim-assist cônico ±22°, 64 px quando alvos_aim é informado)
        self._direcao_aim_ataque = self._buscar_direcao_aim_assist(alvos_aim)
        avanco = 4.5 if self.golpe_dash_strike else (3.5 if self.golpe_pesado else 2.0)
        if usando_quick_swap:
            avanco *= 1.20
        if self._direcao_aim_ataque is not None:
            ux, uy = self._direcao_aim_ataque
        else:
            dx_dir, dy_dir = self.olhando_direcao
            mag_dir = math.hypot(dx_dir, dy_dir)
            ux, uy = (dx_dir / mag_dir, dy_dir / mag_dir) if mag_dir > 0 else (0.0, 0.0)
        if (ux != 0.0 or uy != 0.0) and avanco > 0:
            obs_lunge = obstaculos if obstaculos is not None else getattr(self, "_ultimas_paredes", [])
            self._mover(ux * avanco, uy * avanco, obs_lunge or [])

        if self.golpe_pesado:
            self.escala_x = 1.28  # Squash & stretch enérgico (skill game-feel)
            self.escala_y = 0.78
        elif self.combo_golpe_atual == 2:
            self.escala_x = 0.90  # Snap vertical do uppercut no Hit 2
            self.escala_y = 1.14
        else:
            self.escala_x = 1.0  # Startup esguio natural no Hit 1
            self.escala_y = 1.0

        if self.obter_tipo_arma() == "faca":
            self.cooldown_ataque = 8
        else:
            self.cooldown_ataque = 22
        if self.febre_havaiana_ativa:
            self.cooldown_ataque = max(2, self.cooldown_ataque - 2)
        if usando_quick_swap:
            self.cooldown_ataque = max(2, round(self.cooldown_ataque * 0.80))

        self.inimigos_atingidos.clear()
        self._posicionar_hitbox()

        # Áudio do golpe
        try:
            from audio import get_audio
            get_audio().tocar("golpe")
        except Exception:
            pass

    def obter_deflect_box(self) -> pygame.Rect:
        """
        Retorna uma caixa de interceptação frontal ampliada em 30% em relação à hitbox melee.
        Permite rebater projéteis inimigos no ar antes que atinjam a hurtbox do jogador.
        """
        if not self.atacando or self.hitbox_ataque.width <= 0:
            return pygame.Rect(0, 0, 0, 0)
        bw = int(self.hitbox_ataque.width * 1.30)
        bh = int(self.hitbox_ataque.height * 1.30)
        box = pygame.Rect(0, 0, bw, bh)
        offset_proj = 8
        dir_x, dir_y = self.olhando_direcao
        box.center = (
            round(self.hitbox_ataque.centerx + dir_x * offset_proj),
            round(self.hitbox_ataque.centery + dir_y * offset_proj),
        )
        return box

    def esta_em_just_frame_deflect(self) -> bool:
        """Retorna True nos primeiros 3 frames do ataque (janela de Just-Frame Deflect)."""
        return bool(self.atacando and self.tempo_ataque >= getattr(self, "duracao_ataque", 10) - 2)

    def registrar_just_frame_deflect(self) -> None:
        """Recompensa um Just-Frame Deflect zerando o cooldown_ataque."""
        self.cooldown_ataque = 0

    def _posicionar_hitbox(self) -> None:
        aim_dir = getattr(self, "_direcao_aim_ataque", None)
        dir_x, dir_y = aim_dir if aim_dir is not None else self.olhando_direcao
        # Área de ataque ampliada para 640x360: base 40x40 px (com Lâmina do Caos 56x56 px)
        if self.arma_equipada is not None:
            tamanho = 56 if self.arma_equipada == "lamina" else 40
        else:
            tamanho = 56 if "Lâmina do Caos" in self.itens else 40
        if getattr(self, "golpe_dash_strike", False):
            tamanho = round(tamanho * 1.25)
        if getattr(self, "_golpe_quick_swap", False):
            tamanho = round(tamanho * 1.20)
        hitbox = pygame.Rect(0, 0, tamanho, tamanho)

        # Ancoragem com sobreposição: cobre a frente e a área de contato a queima-roupa
        offset_dist = 14  # avanço suave na direção do golpe sem ponto cego
        centro_x = self.rect.centerx + dir_x * offset_dist
        centro_y = self.rect.centery + dir_y * offset_dist

        hitbox.center = (round(centro_x), round(centro_y))
        self.hitbox_ataque = hitbox

    def buffer_ataque(self, frames: int = 8) -> None:
        """Enfileira comando de ataque por uma janela de tolerância de frames (Input Buffer)."""
        self.buffer_ataque_timer = frames

    def buffer_dash(self, frames: int = 8) -> None:
        """Enfileira comando de dash/esquiva por uma janela de tolerância de frames (Input Buffer)."""
        self.buffer_dash_timer = frames

    def usar_teia(self, pontos_teia: list[tuple[int, int]], paredes: list[pygame.Rect]) -> bool:
        """
        Puxa o jogador na direção do ponto de teia marcado mais próximo dentro do alcance.
        """
        if "Teia do Homem-Aranha" not in self.itens or not pontos_teia:
            return False

        melhor_ponto = None
        menor_dist = 220.0  # alcance máximo da teia
        for px, py in pontos_teia:
            dist = math.hypot(px - self.x, py - self.y)
            if dist < menor_dist:
                menor_dist = dist
                melhor_ponto = (px, py)

        if melhor_ponto is not None:
            px, py = melhor_ponto
            # Puxa o jogador em direção ao ponto de teia
            dx = px - self.x
            dy = py - self.y
            dist = math.hypot(dx, dy)
            if dist > 0:
                self.kb_vx = (dx / dist) * 10.0
                self.kb_vy = (dy / dist) * 10.0
                self.rastro_teia = ((self.x, self.y), (px, py), 12)
                try:
                    from audio import get_audio
                    get_audio().tocar("teia")
                except Exception:
                    pass
                return True
        return False

    def registrar_acerto(self, alvo: object) -> bool:
        """True somente na primeira vez que 'alvo' é atingido no golpe atual."""
        if not self.atacando:
            return False
        chave = id(alvo)
        if chave in self.inimigos_atingidos:
            return False
        self.inimigos_atingidos.add(chave)
        self.combo_atual = getattr(self, "combo_atual", 0) + 1
        self.timer_rosto_anim = 35
        if not self.golpe_pesado and self.combo_golpe_atual == 1:
            self.escala_x = 1.14
            self.escala_y = 0.90
        return True

    def atualizar(self, obstaculos: list[pygame.Rect] | None = None) -> None:
        """
        Atualiza temporizadores por passo lógico:
        - Se atacando: a hitbox acompanha o jogador; ao terminar, é esvaziada.
        - Decrementa cooldown_ataque, invulneravel_timer e timer_rosto_anim.
        - Avança o timer de animação.
        """
        if self.timer_rosto_anim > 0:
            self.timer_rosto_anim -= 1

        if self.timer_combo_golpe > 0:
            self.timer_combo_golpe -= 1
            if self.timer_combo_golpe == 0:
                self.combo_golpe_atual = 1
                self.golpe_pesado = False

        if self.atacando:
            self.tempo_ataque -= 1
            if self.tempo_ataque <= 0:
                self.atacando = False
                self.golpe_dash_strike = False
                self._golpe_quick_swap = False
                self._direcao_aim_ataque = None
                self.hitbox_ataque = pygame.Rect(0, 0, 0, 0)
            else:
                self._posicionar_hitbox()

        if self.cooldown_ataque > 0:
            self.cooldown_ataque -= 1

        if getattr(self, "quick_swap_cd", 0) > 0:
            self.quick_swap_cd -= 1

        if self.invulneravel_timer > 0:
            self.invulneravel_timer -= 1

        if self.hit_flash_timer > 0:
            self.hit_flash_timer -= 1

        if self.dash_timer > 0:
            self.dash_timer -= 1

        if self.dash_cooldown > 0:
            self.dash_cooldown -= 1

        if self.boost_vel_timer > 0:
            self.boost_vel_timer -= 1

        if getattr(self, "perfect_dash_timer", 0) > 0:
            self.perfect_dash_timer -= 1
            if self.perfect_dash_timer <= 0:
                self.perfect_dash_ativo = False

        if getattr(self, "supremo_timer", 0) > 0:
            self.supremo_timer -= 1

        if getattr(self, "cooldown_fake_id", 0) > 0:
            self.cooldown_fake_id -= 1

        if getattr(self, "timer_anim_fake_id", 0) > 0:
            self.timer_anim_fake_id -= 1

        # Input Buffering de ataque (janela de tolerância para combos fluidos)
        if hasattr(self, "buffer_ataque_timer") and self.buffer_ataque_timer > 0:
            self.buffer_ataque_timer -= 1
            obs_usar = obstaculos if obstaculos is not None else getattr(self, "_ultimas_paredes", None)
            if not self.atacando and self.dash_timer > 0:
                self.iniciar_ataque(dash_strike=True, obstaculos=obs_usar)
                self.buffer_ataque_timer = 0
            elif not self.atacando and self.cooldown_ataque <= 0 and self.dash_timer <= 0:
                self.iniciar_ataque(dash_strike=False, obstaculos=obs_usar)
                self.buffer_ataque_timer = 0

        # Input Buffering de esquiva / dash
        if hasattr(self, "buffer_dash_timer") and self.buffer_dash_timer > 0:
            self.buffer_dash_timer -= 1
            if self.dash_cooldown == 0 and self.dash_timer == 0 and not getattr(self, "atordoado", False):
                v_mov = getattr(self, "vetor_movimento", (0.0, 0.0))
                dir_x, dir_y = v_mov if (v_mov[0] != 0.0 or v_mov[1] != 0.0) else self.olhando_direcao
                self.iniciar_dash(dir_x, dir_y)
                self.buffer_dash_timer = 0

        # Decaimento suave da Ghost Bar de vida (estilo beat em up / fighting game)
        if hasattr(self, 'vida_ghost'):
            if self.vida_ghost > self.vida:
                self.vida_ghost = max(float(self.vida), self.vida_ghost - 0.45)
            elif self.vida_ghost < self.vida:
                self.vida_ghost = float(self.vida)

        # Atenuação das sombras fantasma da esquiva
        for s in self.sombras_dash:
            s["alpha"] -= 20.0
        self.sombras_dash = [s for s in self.sombras_dash if s["alpha"] > 0]

        if self.rastro_teia is not None:
            orig, dest, timer = self.rastro_teia
            timer -= 1
            self.rastro_teia = (orig, dest, timer) if timer > 0 else None

        # Atualiza máquina de estados de animação
        if self.invulneravel_timer > 32:
            self.animador.definir_estado("hurt")
        elif self.atacando:
            self.animador.definir_estado("attack")
        elif self.andando:
            if self.olhando_direcao[0] != 0 and self.olhando_direcao[1] != 0:
                self.animador.definir_estado("walk_diagonal")
            else:
                self.animador.definir_estado("walk")
        else:
            self.animador.definir_estado("idle")
        self.animador.olhando_direita = self.olhando_direita
        self.animador.atualizar()
        self.anim_timer += 1

        # Recuperação elástica de squash & stretch procedural
        self.escala_x += (1.0 - self.escala_x) * 0.22
        self.escala_y += (1.0 - self.escala_y) * 0.22

    def ativar_perfect_dash(self) -> None:
        """Ativa o bônus de Perfect Dash: buff de +15% de velocidade por 2s e rastro estelar."""
        self.perfect_dash_timer = 120
        self.perfect_dash_ativo = True
        self.invulneravel_timer = max(self.invulneravel_timer, 20)
        for s in self.sombras_dash:
            s["cor"] = (255, 215, 0)

    @property
    def febre_havaiana_ativa(self) -> bool:
        """Retorna True quando o combo atual atinge 10+ acertos (estado 'Febre Havaiana')."""
        return bool(getattr(self, "_febre_havaiana_forcar", False) or getattr(self, "combo_atual", 0) >= 10)

    @febre_havaiana_ativa.setter
    def febre_havaiana_ativa(self, valor: bool) -> None:
        self._febre_havaiana_forcar = bool(valor)
        if not valor:
            self.combo_atual = 0

    def ganhar_energia_supremo(self, valor: float) -> float:
        """Acumula energia para a Habilidade Suprema (0 a 100). O Fake ID gera +50% de bônus."""
        if valor <= 0.0:
            return self.energia_supremo
        mult = 1.5 if self.obter_tipo_arma() == "fake_id" else 1.0
        if self.febre_havaiana_ativa:
            mult *= 1.15
        self.energia_supremo = min(100.0, round(self.energia_supremo + float(valor) * mult, 4))
        return self.energia_supremo

    def ativar_supremo(self) -> bool:
        """
        Ativa a Habilidade Suprema 'Autoridade Havaiana' se a energia estiver em 100%
        e não estiver no Prólogo (Fase 0).
        """
        if getattr(self, "fase_atual", 1) == 0 or self.energia_supremo < 100.0:
            return False
        self.energia_supremo = 0.0
        self.supremo_timer = 30
        self.invulneravel_timer = max(self.invulneravel_timer, 60)
        self.escala_x = 1.35
        self.escala_y = 0.72
        return True

    def ativar_habilidade_fake_id(self) -> bool:
        """
        Ativa a Habilidade de Assinatura 'I AM MCLOVIN!': ergue a carteira de identidade
        acima da cabeça gerando onda de espanto e atordoando inimigos da arena.
        """
        if getattr(self, "cooldown_fake_id", 0) > 0 or getattr(self, "vida", 0) <= 0:
            return False
        self.cooldown_fake_id = self.cooldown_fake_id_max
        self.timer_anim_fake_id = 40
        self.escala_x = 0.85
        self.escala_y = 1.35
        return True

    def aplicar_squash_stretch(self, sx: float, sy: float) -> None:
        """Aplica deformação elástica (ex: mola ou salto)."""
        self.escala_x = sx
        self.escala_y = sy

    def curar(self, quantidade: int) -> int:
        """Cura a vida do jogador respeitando vida_max. Retorna a quantidade efetiva curada."""
        vida_antiga = self.vida
        self.vida = min(self.vida_max, self.vida + max(0, quantidade))
        if hasattr(self, 'vida_ghost') and self.vida_ghost < self.vida:
            self.vida_ghost = float(self.vida)
        return self.vida - vida_antiga

    def tomar_dano(self, dano_base: int, knockback_vetor: tuple[float, float] | None = None) -> int:
        """
        Aplica dano ao jogador se invulneravel_timer == 0:
        - Se possuir escudo_ativo: consome o escudo, cancela 100% do dano e retorna -1.
        - Fórmula obrigatória:
            dano_final = max(1, round(dano_base * (1 - min(self.resistencia, 0.60))))
        - self.vida = max(0, self.vida - dano_final)
        - self.invulneravel_timer = 40
        - Squash vertical de impacto
        - Se knockback_vetor for informado, empurra o jogador nessa direção.
        - Retorna dano_final (ou 0 se estava invulnerável, ou -1 se bloqueado pelo escudo).
        """
        if self.invulneravel_timer > 0:
            return 0

        if self.escudo_ativo:
            self.escudo_ativo = False
            self.invulneravel_timer = 28
            self.escala_x = 0.90
            self.escala_y = 1.15
            if knockback_vetor is not None:
                kx, ky = knockback_vetor
                dist = math.hypot(kx, ky)
                if dist > 0:
                    self.kb_vx = kx / dist * (FORCA_KNOCKBACK * 0.5)
                    self.kb_vy = ky / dist * (FORCA_KNOCKBACK * 0.5)
            return -1

        dano_final = max(1, round(dano_base * (1.0 - min(self.resistencia, 0.60))))
        self.vida = max(0, self.vida - dano_final)
        self.combo_atual = 0
        self._febre_havaiana_forcar = False
        self.invulneravel_timer = 55
        self.hit_flash_timer = 12  # Flash vermelho estilo Minecraft
        self.escala_x = 0.80  # Squash no impacto
        self.escala_y = 1.25

        if knockback_vetor is not None:
            kx, ky = knockback_vetor
            dist = math.hypot(kx, ky)
            if dist > 0:
                self.kb_vx = kx / dist * FORCA_KNOCKBACK
                self.kb_vy = ky / dist * FORCA_KNOCKBACK

        return dano_final

    # ------------------------------------------------------------------ progressão
    def aplicar_recompensa(self, recompensa: dict) -> None:
        """
        Aplica os bônus da recompensa de fase concluída:
        - Soma atributos existentes (vida_max, resistencia, ataque, vel).
        - Estende self.itens e self.mascotes.
        - Incrementa self.fragmentos em 1 (até o máximo de 10).
        - Restaura self.vida = self.vida_max.
        """
        atributos = recompensa.get("atributos", {})
        if "vida_max" in atributos:
            self.vida_max += atributos["vida_max"]
        if "resistencia" in atributos:
            self.resistencia = round(self.resistencia + float(atributos["resistencia"]), 4)
        if "ataque" in atributos:
            self.ataque += atributos["ataque"]
        if "vel" in atributos:
            self.vel += float(atributos["vel"])

        self.itens.extend(recompensa.get("itens", []))
        self.mascotes.extend(recompensa.get("mascotes", []))

        self.fragmentos = min(10, self.fragmentos + 1)
        self.vida = self.vida_max
        if hasattr(self, 'vida_ghost'):
            self.vida_ghost = float(self.vida_max)

    def reset_fase(self, pos_spawn: tuple[int, int]) -> None:
        """
        Restaura o estado do jogador ao iniciar ou reiniciar uma fase, mantendo
        os atributos acumulados (vida = vida_max já com bônus).
        """
        self.rect.center = pos_spawn
        self.x = float(self.rect.centerx)
        self.y = float(self.rect.centery)
        self.vida = self.vida_max
        if hasattr(self, 'vida_ghost'):
            self.vida_ghost = float(self.vida_max)
        self.atacando = False
        self.tempo_ataque = 0
        self.cooldown_ataque = 0
        self.golpe_dash_strike = False
        self.invulneravel_timer = 0
        self.hit_flash_timer = 0
        self.hitbox_ataque = pygame.Rect(0, 0, 0, 0)
        self.inimigos_atingidos.clear()
        self.kb_vx = 0.0
        self.kb_vy = 0.0
        self.olhando_direcao = (1, 0)
        self.olhando_direita = True
        self.andando = False
        self.dash_timer = 0
        self.dash_cooldown = 0
        self.dash_just_started = False
        self.buffer_dash_timer = 0
        self.vetor_movimento = (0.0, 0.0)
        self._vel_ramp_x = 0.0
        self._vel_ramp_y = 0.0
        self.evento_poeira_frenagem = False
        self._direcao_aim_ataque = None
        self.sombras_dash.clear()
        self.supremo_timer = 0
        self.cooldown_fake_id = 0
        self.timer_anim_fake_id = 0
        self.quick_swap_ativo = False
        self.quick_swap_cd = 0
        self._golpe_quick_swap = False
        self.combo_atual = 0
        self._febre_havaiana_forcar = False
        if self.arma_equipada is not None and self.arma_equipada not in self.obter_armas_disponiveis():
            self.arma_equipada = None

    def obter_escala_visual(self) -> tuple[float, float]:
        """Retorna o multiplicador de escala visual do sprite, considerando a proporção indoor da Fase 0."""
        fator_fase = ESCALA_QUARTO_PROLOGO if getattr(self, "fase_atual", 1) == 0 else 1.0
        return (self.escala_x * fator_fase, self.escala_y * fator_fase)

    def _obter_afterimage_dash(
        self,
        surf_ref: pygame.Surface,
        cor: tuple[int, int, int],
        alpha: float,
    ) -> pygame.Surface:
        """Gera e cacheia silhueta tingida com alfa quantizado para afterimages de dash (zero-alloc pós-warmup)."""
        alpha_q = max(30, min(210, (int(round(alpha)) // 30) * 30))
        cor_rgb = (int(cor[0]), int(cor[1]), int(cor[2]))
        chave = (id(surf_ref), cor_rgb, alpha_q)
        cache = self._cache_afterimage_dash
        sil = cache.get(chave)
        if sil is None:
            if len(cache) >= 64:
                cache.clear()
            mask = pygame.mask.from_surface(surf_ref)
            sil = mask.to_surface(setcolor=(*cor_rgb, alpha_q), unsetcolor=(0, 0, 0, 0))
            cache[chave] = sil
        return sil

    def _obter_hit_flash_cache(self, img_base: pygame.Surface, w_dest: int, h_dest: int) -> pygame.Surface:
        """Retorna sprite com flash vermelho de dano em cache (zero-alloc pós-warmup)."""
        chave = (id(img_base), w_dest, h_dest)
        cache = self._cache_hit_flash
        surf_flash = cache.get(chave)
        if surf_flash is None:
            if len(cache) >= 32:
                cache.clear()
            base_escala = (
                img_base
                if (img_base.get_width() == w_dest and img_base.get_height() == h_dest)
                else pygame.transform.scale(img_base, (w_dest, h_dest))
            )
            mask = pygame.mask.from_surface(base_escala)
            overlay_vermelho = mask.to_surface(setcolor=(255, 45, 45, 195), unsetcolor=(0, 0, 0, 0))
            surf_flash = base_escala.copy()
            surf_flash.blit(overlay_vermelho, (0, 0))
            cache[chave] = surf_flash
        return surf_flash

    def _obter_angulo_lean(self) -> int:
        """Retorna ângulo discreto de inclinação (-5°/+5°/0°) conforme velocidade horizontal."""
        vx = self._vel_ramp_x
        if abs(vx) < 0.15 and self.dash_timer > 0:
            vx = self.dash_vx
        if vx > 0.15:
            return -LEAN_ANGULO_GRAUS
        if vx < -0.15:
            return LEAN_ANGULO_GRAUS
        return 0

    def _obter_sprite_lean_cache(
        self,
        img_base: pygame.Surface,
        w_dest: int,
        h_dest: int,
        angulo: int,
    ) -> pygame.Surface:
        """Retorna sprite escalado e inclinado (-5°/0°/+5°) em cache (zero-alloc pós-warmup)."""
        if angulo == 0 and img_base.get_width() == w_dest and img_base.get_height() == h_dest:
            return img_base
        chave = (id(img_base), w_dest, h_dest, angulo)
        cache = self._cache_lean_sprite
        surf = cache.get(chave)
        if surf is None:
            if len(cache) >= 128:
                cache.clear()
            base = (
                img_base
                if (img_base.get_width() == w_dest and img_base.get_height() == h_dest)
                else pygame.transform.scale(img_base, (w_dest, h_dest))
            )
            surf = pygame.transform.rotate(base, angulo) if angulo != 0 else base
            cache[chave] = surf
        return surf

    # ------------------------------------------------------------------ desenho
    def desenhar(self, surface: pygame.Surface) -> None:
        """
        Desenha sombra reativa, sprite (ou placeholder), afterimages bicolores do dash,
        efeito de piscar nos i-frames e o arco do golpe enquanto atacando.
        """
        fator_fase = ESCALA_QUARTO_PROLOGO if getattr(self, "fase_atual", 1) == 0 else 1.0
        sw = max(8, round(24 * self.escala_x * fator_fase))
        sh = max(3, round(8 * fator_fase))
        sombra = _obter_sombra_player(sw, sh)
        surface.blit(sombra, sombra.get_rect(center=(self.rect.centerx, self.rect.bottom)))

        # Desenha afterimages translúcidos bicolores da esquiva (Ciano Havaí / Ouro Perfect Dash)
        for s in self.sombras_dash:
            surf_ref = s.get("surf")
            if surf_ref is None:
                continue
            cor_sombra = tuple(s.get("cor", (0, 235, 255)))[:3]
            img_sombra = self._obter_afterimage_dash(surf_ref, cor_sombra, s.get("alpha", 150.0))
            surface.blit(img_sombra, img_sombra.get_rect(midbottom=s["pos"]))

        if self.rastro_teia is not None:
            orig, dest, _ = self.rastro_teia
            pygame.draw.line(surface, (240, 240, 255), (round(orig[0]), round(orig[1])), (round(dest[0]), round(dest[1])), 1)

        visivel = not (self.invulneravel_timer > 0 and (self.invulneravel_timer // 4) % 2 != 0)
        if visivel:
            if self.sprite is not None:
                img_base = self.animador.obter_quadro_atual()
                escala_vis_x, escala_vis_y = self.obter_escala_visual()
                tem_escala = abs(escala_vis_x - 1.0) > 0.02 or abs(escala_vis_y - 1.0) > 0.02
                if tem_escala:
                    nw = max(2, round(img_base.get_width() * escala_vis_x))
                    nh = max(2, round(img_base.get_height() * escala_vis_y))
                else:
                    nw, nh = img_base.get_width(), img_base.get_height()

                # Efeito clássico de dano estilo Minecraft: silhueta vermelha em cache
                angulo_lean = self._obter_angulo_lean()
                if self.hit_flash_timer > 0:
                    img_final = self._obter_hit_flash_cache(img_base, nw, nh)
                else:
                    img_final = self._obter_sprite_lean_cache(img_base, nw, nh, angulo_lean)

                surface.blit(img_final, img_final.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 1)))
            else:
                self._desenhar_placeholder(surface)

        if self.atacando:
            self._desenhar_golpe(surface)

        if getattr(self, "supremo_timer", 0) > 0:
            progresso = 1.0 - (self.supremo_timer / 30.0)
            raio_onda = max(8, int(20 + progresso * 145))
            espessura = max(1, int(4 * (1.0 - progresso * 0.6)))
            cor_onda = (255, 215, 0) if (self.supremo_timer // 2) % 2 == 0 else (0, 240, 255)
            pygame.draw.circle(surface, cor_onda, self.rect.center, raio_onda, espessura)

        if getattr(self, "timer_anim_fake_id", 0) > 0:
            # McLovin erguendo o Fake ID acima da cabeça com brilho dourado
            card_w, card_h = 16, 10
            card_x = self.rect.centerx - card_w // 2
            card_y = self.rect.top - 16 - min(3, (40 - self.timer_anim_fake_id) // 4)
            # Brilho radiante de fundo
            brilho_rect = pygame.Rect(card_x - 2, card_y - 2, card_w + 4, card_h + 4)
            pygame.draw.rect(surface, (255, 235, 120), brilho_rect, border_radius=2)
            # Carteira Fake ID (azul Havaí)
            pygame.draw.rect(surface, (50, 120, 220), (card_x, card_y, card_w, card_h), border_radius=1)
            # Foto miniatura do McLovin
            pygame.draw.rect(surface, (240, 200, 160), (card_x + 2, card_y + 2, 4, 6))
            # Linhas de texto simulando o documento do Havaí
            pygame.draw.line(surface, (255, 255, 255), (card_x + 7, card_y + 3), (card_x + 14, card_y + 3), 1)
            pygame.draw.line(surface, (255, 220, 0), (card_x + 7, card_y + 6), (card_x + 13, card_y + 6), 1)

    def _desenhar_placeholder(self, surface: pygame.Surface) -> None:
        cor_corpo = (220, 50, 50) if self.hit_flash_timer > 0 else (36, 112, 130)
        pygame.draw.rect(surface, cor_corpo, self.rect)
        pygame.draw.rect(surface, (18, 48, 56), self.rect, 1)
        pygame.draw.rect(surface, (235, 215, 180), (self.rect.x + 2, self.rect.y + 2, 8, 6))
        dir_x, dir_y = self.olhando_direcao
        pygame.draw.rect(surface, (20, 20, 20), (self.rect.x + 4 + dir_x * 2, self.rect.y + 4 + dir_y, 2, 2))

    def desenhar_silhueta_oclusao(self, surface: pygame.Surface) -> None:
        """Renderiza silhueta semitransparente ciano quando McLovin fica atrás de chefes, props ou obstáculos."""
        if self.sprite is not None:
            img = self.animador.obter_quadro_atual()
            escala_vis_x, escala_vis_y = self.obter_escala_visual()
            if abs(escala_vis_x - 1.0) > 0.02 or abs(escala_vis_y - 1.0) > 0.02:
                nw = max(2, round(img.get_width() * escala_vis_x))
                nh = max(2, round(img.get_height() * escala_vis_y))
                img = pygame.transform.scale(img, (nw, nh))
            chave = (id(img), img.get_width(), img.get_height())
            sil = self._cache_silhueta_oclusao.get(chave)
            if sil is None:
                if len(self._cache_silhueta_oclusao) >= 64:
                    self._cache_silhueta_oclusao.clear()
                mask = pygame.mask.from_surface(img)
                sil = mask.to_surface(setcolor=(0, 235, 255, 95), unsetcolor=(0, 0, 0, 0))
                self._cache_silhueta_oclusao[chave] = sil
            surface.blit(sil, sil.get_rect(midbottom=(self.rect.centerx, self.rect.bottom + 1)))
        else:
            pygame.draw.rect(surface, (0, 235, 255), self.rect, 1)

    def obter_armas_disponiveis(self) -> list[str]:
        """Retorna a lista ordenada de armas desbloqueadas pelo jogador."""
        armas = ["fake_id"]
        if "Lâmina do Caos" in self.itens:
            armas.append("lamina")
        if "Picareta de Diamante" in self.itens:
            armas.append("picareta")
        if "Faca do Michael Myers" in self.itens:
            armas.append("faca")
        return armas

    def alternar_arma(self) -> str:
        """
        Alterna ciclicamente entre as armas desbloqueadas e retorna a nova arma ativa.
        Quick-Swap Cancel: se acionado no fim do ataque (0 < tempo_ataque <= 4) ou durante
        cooldown_ataque > 0 (respeitando quick_swap_cd de 35 frames), zera cooldown_ataque,
        preserva timer_combo_golpe e ativa bônus de +20% velocidade/alcance no próximo golpe.
        """
        disponiveis = self.obter_armas_disponiveis()
        atual = self.obter_tipo_arma()
        if atual in disponiveis:
            idx = (disponiveis.index(atual) + 1) % len(disponiveis)
        else:
            idx = 0
        self.arma_equipada = disponiveis[idx]

        em_janela_cancel = (0 < self.tempo_ataque <= 4) or (self.cooldown_ataque > 0)
        if em_janela_cancel and getattr(self, "quick_swap_cd", 0) <= 0:
            self.quick_swap_ativo = True
            self.quick_swap_cd = 35
            self.cooldown_ataque = 0
            if self.atacando:
                self.atacando = False
                self.tempo_ataque = 0
                self.hitbox_ataque = pygame.Rect(0, 0, 0, 0)

        return self.arma_equipada

    def obter_tipo_arma(self) -> str:
        """Retorna o identificador da arma empunhada no golpe atual."""
        if getattr(self, "arma_equipada", None) in self.obter_armas_disponiveis():
            return str(self.arma_equipada)
        fase = getattr(self, "fase_atual", 1)
        if "Faca do Michael Myers" in self.itens and (fase in (7, 8) or "Lâmina do Caos" not in self.itens):
            return "faca"
        if "Picareta de Diamante" in self.itens and (fase == 3 or "Lâmina do Caos" not in self.itens):
            return "picareta"
        if "Lâmina do Caos" in self.itens:
            return "lamina"
        if "Faca do Michael Myers" in self.itens:
            return "faca"
        if "Picareta de Diamante" in self.itens:
            return "picareta"
        return "fake_id"

    def _obter_sprite_arma(self, tipo: str) -> pygame.Surface:
        """Gera ou obtém do cache o sprite pixel art 8-bit da arma."""
        if tipo in self._sprites_armas:
            return self._sprites_armas[tipo]

        if tipo == "lamina":
            # Lâmina do Caos (13x7 px): foice/espada curva de fogo e runas
            surf = pygame.Surface((13, 7), pygame.SRCALPHA)
            pygame.draw.polygon(surf, (70, 65, 75), [(2, 2), (10, 1), (12, 3), (8, 5), (3, 4)])
            pygame.draw.lines(surf, (255, 60, 0), False, [(2, 2), (10, 1), (12, 3)], 1)
            surf.set_at((6, 3), (255, 215, 0))
            surf.set_at((8, 3), (255, 230, 80))
            pygame.draw.line(surf, (65, 35, 20), (0, 3), (2, 3), 1)
            surf.set_at((0, 3), (220, 185, 50))
            surf.set_at((0, 4), (170, 175, 190))

        elif tipo == "picareta":
            # Picareta de Diamante (11x11 px): cabo de madeira diagonal e cabeça ciano
            surf = pygame.Surface((11, 11), pygame.SRCALPHA)
            for i in range(1, 8):
                surf.set_at((i, 10 - i), (135, 90, 45))
                surf.set_at((i, 9 - i), (110, 75, 35))
            for pt in [(5, 1), (6, 0), (7, 0), (8, 1), (9, 2), (10, 3), (9, 4), (7, 2), (6, 2), (5, 3), (4, 4), (3, 5)]:
                surf.set_at(pt, (0, 240, 245))
            surf.set_at((7, 1), (220, 255, 255))
            surf.set_at((9, 3), (220, 255, 255))

        elif tipo == "faca":
            # Faca do Michael Myers (12x5 px): lâmina afiada de açougueiro e cabo preto
            surf = pygame.Surface((12, 5), pygame.SRCALPHA)
            pygame.draw.polygon(surf, (220, 225, 235), [(3, 1), (10, 1), (11, 3), (3, 3)])
            pygame.draw.line(surf, (255, 255, 255), (3, 1), (10, 1), 1)
            surf.set_at((11, 3), (190, 15, 30))
            surf.set_at((10, 3), (160, 10, 20))
            pygame.draw.rect(surf, (35, 35, 40), (0, 1, 3, 3))
            surf.set_at((1, 2), (215, 175, 50))

        else:
            # Fake ID Hawaii (8x6 px): carteira de motorista plástica azul do McLovin
            surf = pygame.Surface((8, 6), pygame.SRCALPHA)
            surf.fill((45, 130, 225))
            pygame.draw.rect(surf, (240, 240, 255), (0, 0, 8, 6), 1)
            pygame.draw.line(surf, (255, 215, 0), (1, 1), (6, 1))
            surf.set_at((2, 2), (80, 50, 30))
            surf.set_at((2, 3), (240, 215, 180))
            surf.set_at((3, 3), (20, 20, 20))
            pygame.draw.line(surf, (220, 230, 245), (4, 3), (6, 3))
            pygame.draw.line(surf, (220, 230, 245), (4, 4), (6, 4))
            surf.set_at((1, 1), (255, 255, 240))

        surf = pygame.transform.scale_by(surf, 2)
        self._sprites_armas[tipo] = surf
        return surf

    def _desenhar_golpe(self, surface: pygame.Surface) -> None:
        """Arco de golpe centrado na direção do olhar, renderizando a arma equipada atual."""
        dir_x, dir_y = self.olhando_direcao
        angulo = math.atan2(-dir_y, dir_x)          # pygame: ângulo anti-horário, y para cima
        progresso = 1.0 - self.tempo_ataque / 10.0  # 0 -> 1
        abertura = math.radians(25 + 55 * progresso)
        
        # Se empunhar Lâmina do Caos: raio maior e efeito de fogo (escalado para 640x360)
        tem_lamina = (self.obter_tipo_arma() == "lamina")
        fator_fase = ESCALA_QUARTO_PROLOGO if getattr(self, "fase_atual", 1) == 0 else 1.0
        raio_base = 48 if tem_lamina else 32
        raio = max(8, round(raio_base * fator_fase))
        area = pygame.Rect(0, 0, raio * 2, raio * 2)
        area.center = self.rect.center

        # 1. Desenho do arco de corte (Padrão Hallmark: arco reforçado no combo finalizador)
        eh_pesado = getattr(self, "golpe_pesado", False)
        eh_dash_strike = getattr(self, "golpe_dash_strike", False)
        larg_arco = 3 if (eh_pesado or eh_dash_strike) else 2
        if eh_dash_strike:
            cor = (0, 240, 255) if progresso < 0.5 else (180, 255, 255)
            pygame.draw.arc(surface, cor, area, angulo - abertura, angulo + abertura, larg_arco)
            area_ext = area.inflate(8, 8)
            pygame.draw.arc(surface, (255, 230, 90), area_ext, angulo - abertura * 0.8, angulo + abertura * 0.8, 1)
        elif tem_lamina:
            cor = (255, 69, 0) if progresso < 0.5 else (255, 215, 0)
            pygame.draw.arc(surface, cor, area, angulo - abertura, angulo + abertura, larg_arco)
            area_ext = area.inflate(6 if eh_pesado else 4, 6 if eh_pesado else 4)
            pygame.draw.arc(surface, (220, 20, 60), area_ext, angulo - abertura * 0.7, angulo + abertura * 0.7, 1)
        else:
            cor = (255, 235, 80) if eh_pesado else ((255, 255, 255) if progresso < 0.5 else (255, 215, 80))
            pygame.draw.arc(surface, cor, area, angulo - abertura, angulo + abertura, larg_arco)
            area_ext = area.inflate(6 if eh_pesado else 4, 6 if eh_pesado else 4)
            pygame.draw.arc(surface, (255, 170, 40), area_ext, angulo - abertura * 0.7, angulo + abertura * 0.7, 1)

        # 2. Renderização da arma equipada ao longo do arco
        tipo_arma = self.obter_tipo_arma()
        sprite_arma = self._obter_sprite_arma(tipo_arma)
        if sprite_arma:
            ang_atual = angulo - abertura + (2.0 * abertura * progresso)
            dist_arma = raio - 2
            wx = self.rect.centerx + math.cos(ang_atual) * dist_arma
            wy = self.rect.centery - math.sin(ang_atual) * dist_arma

            graus = math.degrees(ang_atual)
            arma_rot = pygame.transform.rotate(sprite_arma, graus - 45)
            r_arma = arma_rot.get_rect(center=(round(wx), round(wy)))
            surface.blit(arma_rot, r_arma)

            # Faísca / brilho na ponta da arma
            ponta_x = self.rect.centerx + math.cos(ang_atual) * (raio + 1)
            ponta_y = self.rect.centery - math.sin(ang_atual) * (raio + 1)
            cor_brilho = {
                "lamina": (255, 180, 40),
                "faca": (255, 240, 240),
                "picareta": (0, 240, 255),
                "fake_id": (255, 230, 80),
            }.get(tipo_arma, (255, 255, 255))
            pygame.draw.rect(surface, cor_brilho, (round(ponta_x) - 1, round(ponta_y) - 1, 2, 2))
