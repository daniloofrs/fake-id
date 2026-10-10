# INTERFACES.md — Contrato de Arquitetura e Assinaturas (v2)

Este arquivo define o **contrato estrito** de classes, métodos, atributos, tipos e formatos de dados para o jogo **"McLovin: Multiverso 8-Bit"**.
Nenhum subagente ou implementação pode alterar este contrato sem alinhamento prévio.

> **Histórico**
> - v1 — motor base e Fase 1 com placeholders, escala 3×.
> - v2 — Full HD (escala 6×), DPI-aware, tela cheia (F11), sprites com fallback, knockback no jogador,
>   1 acerto por golpe, separação entre inimigos, pausa, recompensa aplicada só 1× por fase,
>   módulo `recursos.py`. Todas as mudanças de v2 são **aditivas** (parâmetros novos têm valor padrão).

---

## 1. Configurações Globais e Resolução

- **Resolução Lógica Interna:** `320 x 180` (16:9). Todo o jogo (mundo, HUD e telas) é desenhado nessa superfície.
- **Escala de Janela:** Multiplicador inteiro `6×` (`1920 x 1080`, Full HD). Se o monitor não comportar, usa o maior inteiro que caiba.
- **DPI:** o processo se declara *DPI-aware* no Windows antes de `pygame.init()` (evita a ampliação/borrão do Windows).
- **Tela cheia:** `F11` alterna para janela sem borda no tamanho do desktop, com o maior multiplicador inteiro e tarjas pretas.
- **Taxa de Quadros:** lógica em passo fixo de `1/60 s` (acumulador), independente do FPS de renderização.
- **Total de Fragmentos:** `10` (HUD: `0/10` a `10/10`).
- **Biblioteca:** `pygame-ce` (importado como `pygame`).

---

## 2. Contrato: `recursos.py` (novo em v2)

```python
def caminho_absoluto(rel: str) -> str: ...
    # Resolve caminhos relativos à pasta do projeto (independe do diretório de execução).

def carregar_sprite(caminho: str | None, altura: int, min_alpha: int = 64, contorno: bool = True) -> pygame.Surface | None: ...
    # Carrega PNG, recorta pela área com alpha >= min_alpha, reduz para 'altura' px,
    # binariza o alpha (bordas duras 8-bit) e adiciona contorno escuro de 1px.
    # Retorna None se o arquivo não existir ou não houver display (o chamador usa placeholder).

def silhueta(sprite: pygame.Surface, cor: tuple[int, int, int]) -> pygame.Surface: ...
    # Versão chapada do sprite numa cor (flash de dano).

def carregar_fundo(caminho: str | None, tamanho: tuple[int, int] = (320, 180), escurecer: int = 0) -> pygame.Surface | None: ...
    # Carrega imagem, cobre 'tamanho' mantendo proporção (corte central) e opcionalmente escurece.
```

---

## 3. Contrato: `Player` (`player.py`)

```python
class Player:
    def __init__(self, x: float, y: float, sprite_path: str | None = SPRITE_PADRAO) -> None:
        # Posição / dimensão
        rect: pygame.Rect                 # 12 x 16, centrado em (x, y). É a hitbox (pés/corpo).
        olhando_direcao: tuple[int, int]  # Vetor da última direção, ex: (1, 0), (-1, 1)
        olhando_direita: bool             # Para espelhar o sprite

        # Atributos persistentes
        vida_max: int = 100
        vida: int = 100
        resistencia: float = 0.0          # Redução percentual de dano (teto aplicado: 0.6)
        ataque: int = 15
        vel: float = 1.5                  # px por passo lógico (1/60 s)
        fragmentos: int = 0               # 0 a 10
        itens: list[str] = []
        mascotes: list[str] = []

        # Combate
        atacando: bool = False
        tempo_ataque: int = 0             # 10 passos
        cooldown_ataque: int = 0          # 22 passos
        hitbox_ataque: pygame.Rect        # 14 x 14 à frente do jogador
        invulneravel_timer: int = 0       # 40 passos após dano
        inimigos_atingidos: set[int]      # ids dos alvos já atingidos no golpe atual
        kb_vx: float; kb_vy: float        # Velocidade de knockback (decai a cada passo)

        # Visual
        sprite: pygame.Surface | None     # None => placeholder retangular
        andando: bool; anim_timer: int

    def processar_input(self, teclas, paredes: list[pygame.Rect]) -> None: ...
        # WASD (setas também), diagonal normalizada (×0.7071), soma knockback,
        # colisão separada em X e Y contra 'paredes'. ESPAÇO inicia ataque se possível.

    def iniciar_ataque(self) -> None: ...
        # atacando=True, tempo_ataque=10, cooldown_ataque=22, limpa inimigos_atingidos,
        # posiciona hitbox_ataque à frente conforme olhando_direcao.

    def registrar_acerto(self, alvo: object) -> bool: ...
        # True apenas na PRIMEIRA vez que 'alvo' é atingido no golpe atual (1 acerto por golpe).

    def atualizar(self) -> None: ...
        # Decrementa tempo_ataque, cooldown_ataque, invulneravel_timer; avança anim_timer.

    def tomar_dano(self, dano_base: int, knockback_vetor: tuple[float, float] | None = None) -> int: ...
        # Se invulnerável: retorna 0.
        # dano_final = max(1, round(dano_base * (1 - min(self.resistencia, 0.6))))
        # vida = max(0, vida - dano_final); invulneravel_timer = 40;
        # se knockback_vetor: empurrão na direção do vetor. Retorna dano_final.

    def aplicar_recompensa(self, recompensa: dict) -> None: ...
        # recompensa = {"atributos": {...}, "itens": [...], "mascotes": [...]}
        # Soma atributos conhecidos (vida_max, resistencia, ataque, vel), estende itens/mascotes,
        # fragmentos = min(10, fragmentos + 1), vida = vida_max.
        # OBS: quem chama (main.py) garante que cada fase só aplique a recompensa uma vez.

    def reset_fase(self, pos_spawn: tuple[int, int]) -> None: ...
        # Reposiciona, vida = vida_max (com bônus), zera ataque/cooldown/i-frames/knockback.

    def desenhar(self, surface: pygame.Surface) -> None: ...
        # Sombra, sprite (espelhado e com balanço ao andar) ou placeholder; pisca nos i-frames;
        # arco de golpe enquanto atacando.
```

---

## 4. Contrato: `Enemy` (`enemy.py`)

```python
class Enemy:
    def __init__(self, x: float, y: float, vida: int = 20, vel: float = 0.7, dano: int = 10,
                 tipo: str = "infectado", sprite_path: str | None = None) -> None:
        rect: pygame.Rect      # 12 x 14, centrado em (x, y)
        pos_x: float; pos_y: float
        vida_max: int; vida: int; vel: float; dano: int; tipo: str
        ativo: bool = True
        tempo_hit: int = 0     # Flash + atordoamento (não anda) após levar golpe
        olhando_direita: bool
        sprite: pygame.Surface | None

    def atualizar(self, alvo_rect: pygame.Rect, paredes: list[pygame.Rect]) -> None: ...
        # Se tempo_hit > 0: decrementa e fica parado (atordoado). Senão persegue alvo_rect.center
        # com colisão separada em X e Y.

    def separar(self, outros: list["Enemy"], paredes: list[pygame.Rect]) -> None: ...
        # Empurra suavemente para longe de outros inimigos ativos próximos (evita empilhar).

    def tomar_dano(self, qtd: int, knockback_vetor: tuple[float, float], paredes: list[pygame.Rect]) -> None: ...
        # vida -= qtd; tempo_hit = 6; knockback de 8px com colisão; ativo=False se vida <= 0.

    def checar_colisao_jogador(self, player_rect: pygame.Rect) -> bool: ...

    def desenhar(self, surface: pygame.Surface) -> None: ...
        # Sombra, sprite (espelhado, balanço) ou placeholder; silhueta branca em tempo_hit;
        # mini barra de vida quando ferido.
```

---

## 5. Contrato: `UI` (`ui.py`)

Todo texto é renderizado **sem antialias** (Tahoma, com fallback para a fonte padrão do pygame).

```python
class UI:
    def __init__(self) -> None: ...   # fonte_pequena, fonte_media, fonte_grande, fonte_titulo

    def desenhar_hud(self, surface, player, id_fase: int, nome_fase: str,
                     inimigos_derrotados: int = 0, inimigos_total: int = 0) -> None: ...
        # Barra de vida (verde >50%, amarelo >25%, vermelho <=25%) + 'HP: v/max',
        # 'Fase N: Nome', 'Fragmentos: X/10' e contador de inimigos (se inimigos_total > 0).

    def desenhar_menu(self, surface, fundo: pygame.Surface | None = None, tick: int = 0,
                      player=None) -> None: ...
        # Título, instrução piscando, controles; mostra atributos acumulados se player tiver progresso.

    def desenhar_vitoria(self, surface, id_fase: int, nome_fase: str, recompensa: dict,
                         recompensa_aplicada: bool = True) -> None: ...
        # Se recompensa_aplicada=False: informa que a recompensa já tinha sido obtida.

    def desenhar_game_over(self, surface) -> None: ...   # 'VOCÊ MORREU' + 'Pressione R...'

    def desenhar_pausa(self, surface) -> None: ...       # 'PAUSADO' + ESC continuar / Q menu
```

---

## 6. Contrato: `LEVEL_DATA` (`levels/level_XX.py`)

Especificação completa em `levels/SCHEMA.md`. Campos novos (opcionais) em v2:
- `background_image: str` — caminho relativo de uma imagem de fundo (cai para `background_color` se faltar).
- `inimigos[i]["sprite"]: str` — caminho relativo do sprite do inimigo (cai para placeholder se faltar).

---

## 7. Fluxo de Estados em `main.py`

| Estado | Entrada | Saída |
|---|---|---|
| `menu` | início / após vitória | ESPAÇO/ENTER → `fase`; ESC → sair |
| `fase` | — | fragmento coletado → `vitoria`; vida 0 → `game_over`; ESC → `pausa` |
| `pausa` | ESC na fase | ESC → `fase`; Q → `menu` |
| `vitoria` | coletou fragmento | ESPAÇO/ENTER → `menu` |
| `game_over` | vida 0 | R → `fase` (inimigos e fragmento resetados, atributos mantidos) |

- Ao entrar na fase: `player.reset_fase(spawn)` ⇒ `vida = vida_max` com bônus.
- `main.py` mantém `fases_concluidas: set[int]`; a recompensa só é aplicada na **primeira** conclusão de cada fase.
- `F11` alterna tela cheia em qualquer estado.
