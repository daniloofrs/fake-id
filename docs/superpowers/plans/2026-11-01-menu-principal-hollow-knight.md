# Menu Principal Estilo Hollow Knight Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transformar o menu principal do *Fake ID* em uma experiência imersiva e cinematográfica inspirada na obra-prima *Hollow Knight*: composição vertical centralizada e arejada, filigranas ornamentais simétricas com arabescos góticos ao redor do logo, feixes de luz verticais (god-rays), vinheta escura profunda, partículas de esporos flutuantes orgânicos, marcadores procedurais de diamante com asas (`◇── OPÇÃO ──◇`), charms circulares no canto inferior esquerdo e selo minimalista do desenvolvedor à direita, com alternância de tema em Configurações.

**Architecture:** Módulos visuais desacoplados em `ui.py` (`_desenhar_fundo_hollow_knight`, `_desenhar_filigrana_hollow_knight`, `_desenhar_menu_hollow_knight`), persistência da preferência de tema em `save.py` e controle no menu de configurações em `ui.py` e `main.py`, garantindo 100% de retrocompatibilidade com os 296 testes unitários existentes.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, `unittest`

**Spec:** Captura de tela canônica do menu de *Hollow Knight* (`media_1793529879073_d419d728.png`), manual de marca `mockups/logos/brand-kit/brand-guidelines.md` e `ui.py`.

## Global Constraints

- Resolução lógica nativa fixa de `640x360` pixels (`LARGURA = 640`, `ALTURA = 360`).
- Sem caracteres Unicode propensos a tofu (`★`, `✦`, `◆`, `●`) em código ou textos em `ui.py` (testado por `test_ui_legibilidade.py`). Todos os marcadores de diamante e asas devem ser renderizados proceduramente via `pygame.draw.polygon` ou `pygame.draw.lines`.
- Preservar compatibilidade total com os 296 testes unitários da suíte (`python -m unittest discover -s tests`).
- Respeitar suporte aos idiomas Português (`pt`) e Inglês (`en`) em todas as opções do menu.
- Manter acessibilidade e daltonismo sem quebrar o contraste do texto (branco luminoso sobre fundo escuro).

## Review Focus

1. **Desempenho e Alocação de Superfícies a 60 FPS**: Vinheta escura e feixes de luz volumétricos devem ser gerados/cacheados em superfícies persistentes em `UI.__init__`, sem alocar novas instâncias `pygame.Surface((640, 360), pygame.SRCALPHA)` a cada frame.
2. **Espaçamento e Bounds das 9 Opções em 360px**: A lista vertical de 9 opções deve caber perfeitamente entre o brasão inferior do título e o rodapé sem transbordar (`y_base ~ 118px`, altura útil por item `~ 21px`, totalizando `< 315px`).
3. **Navegação e Opções Desabilitadas**: A opção "Continuar" quando `tem_save == False` deve renderizar com visual atenuado/apagado sem impedir a navegação contínua por D-Pad ou Teclado.
4. **Persistência de Tema no Save**: Alterar entre o tema "Hollow Knight" e "Cyber-Glass" nas Configurações deve persistir em `save.json` e carregar de volta no arranque sem corromper schemas anteriores.
5. **Compatibilidade dos Testes Existentes de `desenhar_menu`**: `TestMenuVivoEBestiarioCCGS.test_04_desenhar_menu_vivo_contextual_todas_opcoes` e `TestUILegibilidade.test_desenhar_telas_sem_erros_de_renderizacao` devem continuar passando independentemente do tema selecionado.

---

### Task 1: Sistema Atmosférico de Fundo Hollow Knight (God-Rays, Vinheta e Esporos Flutuantes) em `ui.py`

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_hollow_knight.py`

**Interfaces:**
- Consumes: `UI.__init__`, `pygame.Surface`, `pygame.SRCALPHA`
- Produces:
  - `UI._inicializar_atmosfera_hollow_knight(self) -> None`: pré-renderiza a vinheta escura profunda e os feixes de god-rays em superfícies reutilizáveis; inicializa lista de 24 partículas de esporos com posições `(x, y)`, velocidade `vy`, amplitude senoidal e raios variados.
  - `UI._desenhar_fundo_hollow_knight(self, surface: pygame.Surface, tick: int) -> None`: desenha o gradiente de caverna abissal `(10, 14, 20)` -> `(4, 6, 10)`, blita os feixes de god-rays com pulso de luz, atualiza/renderiza as partículas de esporos flutuantes e aplica a vinheta nas bordas.

- [ ] **Step 1: Write the failing test**

Criar `tests/test_menu_hollow_knight.py` testando a inicialização de superfícies cacheadas de atmosfera e o desenho sem alocação dinâmica:

```python
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import pygame

from ui import UI, LARGURA, ALTURA


class TestMenuHollowKnight(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))
        cls.ui = UI()

    def test_01_atmosfera_hollow_knight_inicializada_e_cacheada(self) -> None:
        self.assertTrue(hasattr(self.ui, "_surf_vinheta_hk"))
        self.assertIsNotNone(self.ui._surf_vinheta_hk)
        self.assertEqual(self.ui._surf_vinheta_hk.get_size(), (LARGURA, ALTURA))

        self.assertTrue(hasattr(self.ui, "_surf_godrays_hk"))
        self.assertIsNotNone(self.ui._surf_godrays_hk)
        self.assertEqual(self.ui._surf_godrays_hk.get_size(), (LARGURA, ALTURA))

        self.assertTrue(hasattr(self.ui, "_esporos_hk"))
        self.assertGreaterEqual(len(self.ui._esporos_hk), 16)

    def test_02_desenhar_fundo_hollow_knight_executa_sem_erros(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        for tick in (0, 30, 60, 120):
            self.ui._desenhar_fundo_hollow_knight(surf, tick)
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: FAIL with `AttributeError: 'UI' object has no attribute '_surf_vinheta_hk'`

- [ ] **Step 3: Implement `_inicializar_atmosfera_hollow_knight` and `_desenhar_fundo_hollow_knight` in `ui.py`**

Em `ui.py`:
1. No `__init__` da classe `UI`, chamar `self._inicializar_atmosfera_hollow_knight()`.
2. Implementar `_inicializar_atmosfera_hollow_knight(self)`:
   - Cria `self._surf_vinheta_hk = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)`. Desenha gradientes radiais/elípticos escuros nos 4 cantos e bordas superiores/inferiores (`(0, 0, 0, alpha)`).
   - Cria `self._surf_godrays_hk = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)`. Desenha 4 feixes poligonais verticais translúcidos saindo do topo (`(220, 240, 255, 14)` a `(200, 230, 255, 0)`).
   - Cria lista determinística `self._esporos_hk` com 24 partículas contendo `x`, `y`, `vel_y`, `fase`, `raio` (1 a 3px) e `alpha` (80 a 200).
3. Implementar `_desenhar_fundo_hollow_knight(self, surface: pygame.Surface, tick: int)`:
   - Preenche com fundo gradiente `(11, 14, 22)`.
   - Aplica god-rays com pulso suave de transparência `math.sin(tick * 0.04)`.
   - Atualiza a posição das partículas de esporos (drift vertical para cima com leve oscilação horizontal `math.sin(tick * 0.03 + fase)`).
   - Blita a vinheta escura sobreposta.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: PASS (2 tests)

- [ ] **Step 5: Commit**

```powershell
git add ui.py tests/test_menu_hollow_knight.py
git commit -m "feat(ui): implementa atmosfera de fundo estilo Hollow Knight com god-rays, esporos e vinheta"
```

---

### Task 2: Brasão Ornamental e Filigranas do Título (Filigrana Superior, Logo Glow e Filigrana Inferior)

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_hollow_knight.py`

**Interfaces:**
- Consumes: `recursos.carregar_logo_lockup_compacto`, `recursos.carregar_simbolo_fake_id`, `pygame.draw.lines`
- Produces:
  - `UI._desenhar_cabecalho_hollow_knight(self, surface: pygame.Surface, tick: int) -> int`: desenha a filigrana superior com arabescos e volutas brancas com brilho translúcido, o logotipo oficial com aura luminescente suave e a filigrana inferior com o símbolo centralizado F•ID/Hawaiian Crest. Retorna a coordenada `y_fim` onde a lista de opções deve começar.

- [ ] **Step 1: Write the failing test**

Adicionar teste de renderização do cabeçalho com filigranas e proporções verticais em `tests/test_menu_hollow_knight.py`:

```python
    def test_03_cabecalho_filigrana_hollow_knight_retorna_y_fim_valido(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        y_fim = self.ui._desenhar_cabecalho_hollow_knight(surf, tick=45)
        self.assertGreaterEqual(y_fim, 90)
        self.assertLessEqual(y_fim, 120, "O cabeçalho não deve ocupar mais de 120px para garantir respiro às 9 opções")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: FAIL with `AttributeError: 'UI' object has no attribute '_desenhar_cabecalho_hollow_knight'`

- [ ] **Step 3: Implement `_desenhar_cabecalho_hollow_knight` in `ui.py`**

Em `ui.py`:
1. Implementar método procedural `_desenhar_arabesco_filigrana(self, surface: pygame.Surface, cx: int, cy: int, largura: int, invertido: bool = False, tick: int = 0) -> None`:
   - Desenha linhas simétricas suaves de filigrana (`cor_linha = (240, 245, 255)`, `sombra = (20, 25, 40)`) usando curvas espirais procedurais e volutas características de *Hollow Knight*.
   - Inclui pequenos círculos e nós ornamentais nas extremidades e centros simétricos.
2. Implementar `_desenhar_cabecalho_hollow_knight(self, surface: pygame.Surface, tick: int) -> int`:
   - Desenha o arabesco ornamental superior em `(LARGURA // 2, 20)`.
   - Renderiza o logotipo oficial "FAKE ID" centralizado em `(LARGURA // 2, 52)` com halo de glow luminoso prateado/dourado suave (`pulso_glow = 180 + int(45 * math.sin(tick * 0.06))`).
   - Desenha a filigrana inferior em `(LARGURA // 2, 86)` contendo o medalhão/monograma central F•ID estilizado em arte de linha branca no centro da filigrana.
   - Retorna `y_fim = 112`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: PASS (3 tests)

- [ ] **Step 5: Commit**

```powershell
git add ui.py tests/test_menu_hollow_knight.py
git commit -m "feat(ui): desenha filigranas e brasao ornamental estilo Hollow Knight no cabecalho"
```

---

### Task 3: Lista de Opções Centralizadas com Marcadores Procedurais de Diamante (`◇── OPÇÃO ──◇`)

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_hollow_knight.py`

**Interfaces:**
- Consumes: `idiomas.t`, `self.fonte_hud_bold`, `self._desenhar_marcador_hollow_knight`
- Produces:
  - `UI._desenhar_marcador_hollow_knight(self, surface: pygame.Surface, x: int, y: int, direcao: int, tick: int) -> None`: desenha o marcador ornamental de diamante e asa estilizada sem usar caracteres Unicode de risco tofu.
  - `UI._desenhar_menu_hollow_knight(self, surface: pygame.Surface, tick: int, opcao_selecionada: int, tem_save: bool, dados_save: dict | None) -> None`: renderiza as 9 opções centralizadas, desenhando os marcadores dinâmicos pulsantes e o texto em branco luminoso/prata.

- [ ] **Step 1: Write the failing test**

Adicionar teste validando a renderização centralizada de todas as 9 opções e a presença dos marcadores procedurais sem caracteres proibidos em `tests/test_menu_hollow_knight.py`:

```python
    def test_04_menu_hollow_knight_renderiza_todas_opcoes_com_marcadores(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        for opt in range(9):
            self.ui._desenhar_menu_hollow_knight(
                surf,
                tick=opt * 10,
                opcao_selecionada=opt,
                tem_save=(opt != 1),
                dados_save={"fase_atual": 4, "player": {"fragmentos": 3}},
            )
        self.assertEqual(surf.get_size(), (LARGURA, ALTURA))

    def test_05_marcador_procedural_diamante_sem_tofu(self) -> None:
        surf = pygame.Surface((64, 32))
        # Testa desenhar marcador para a esquerda (-1) e direita (1)
        self.ui._desenhar_marcador_hollow_knight(surf, 16, 16, direcao=-1, tick=30)
        self.ui._desenhar_marcador_hollow_knight(surf, 48, 16, direcao=1, tick=30)
        # Garante que pixels foram preenchidos
        pixels_acesos = sum(1 for x in range(64) for y in range(32) if surf.get_at((x, y))[0] > 0)
        self.assertGreater(pixels_acesos, 10, "Marcador procedural deve desenhar geometria na superfície")
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: FAIL with `AttributeError: 'UI' object has no attribute '_desenhar_marcador_hollow_knight'`

- [ ] **Step 3: Implement `_desenhar_marcador_hollow_knight` and `_desenhar_menu_hollow_knight` in `ui.py`**

Em `ui.py`:
1. Implementar `_desenhar_marcador_hollow_knight(self, surface: pygame.Surface, x: int, y: int, direcao: int, tick: int)`:
   - `direcao`: `-1` para esquerda, `1` para direita.
   - Desenha um diamante preenchido `(255, 255, 255)` e contorno `(200, 220, 245)` com vértices calculados por offset (`[(x, y - 4), (x + 4 * direcao, y), (x, y + 4), (x - 4 * direcao, y)]`).
   - Desenha uma asa / traço horizontal com voluta terminal estendendo-se em direção ao texto.
   - Aplica sutil oscilação horizontal com `pulso_x = int(math.sin(tick * 0.12) * 2.0) * direcao`.
2. Implementar `_desenhar_menu_hollow_knight(self, surface: pygame.Surface, tick: int, opcao_selecionada: int, tem_save: bool, dados_save: dict | None)`:
   - Renderiza a lista centralizada de 9 opções (`y_base = 118`, `espaco = 21`).
   - Para o item selecionado:
     - Texto em `BRANCO` (`(255, 255, 255)`) com leve brilho halo suave.
     - Marcadores procedurais desenhados à esquerda (`x_centro - metade_largura - 14`) e à direita (`x_centro + metade_largura + 14`).
   - Para itens não-selecionados:
     - Texto em prata suave `(170, 182, 198)`.
   - Para itens desabilitados (`tem_save == False`):
     - Texto em ardósia escuro `(75, 85, 100)`.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: PASS (5 tests)

- [ ] **Step 5: Commit**

```powershell
git add ui.py tests/test_menu_hollow_knight.py
git commit -m "feat(ui): adiciona lista de opcoes centralizadas e marcadores procedurais estilo Hollow Knight"
```

---

### Task 4: Detalhes de Rodapé (Charms/Medalhões e Selo do Criador) + Alternância de Tema em Configurações

**Files:**
- Modify: `ui.py`
- Modify: `main.py`
- Modify: `save.py`
- Test: `tests/test_menu_hollow_knight.py`

**Interfaces:**
- Consumes: `save.CONFIGURACOES_PADRAO`, `save.salvar_configuracoes`, `main.Jogo`
- Produces:
  - `tema_menu: str` persistido em `save.json` (valores: `"hollow_knight"` e `"cyber_glass"`, padrão `"hollow_knight"`).
  - Charms circulares desenhados no canto inferior esquerdo e selo no canto inferior direito.
  - Opção no menu de Configurações para ciclar entre os temas de menu.

- [ ] **Step 1: Write the failing test**

Adicionar testes em `tests/test_menu_hollow_knight.py` para a persistência do tema e renderização do rodapé com charms:

```python
    def test_06_tema_menu_configuracoes_e_save(self) -> None:
        import save
        from main import Jogo

        jogo = Jogo()
        self.assertIn("tema_menu", jogo.configuracoes)
        self.assertEqual(jogo.configuracoes["tema_menu"], "hollow_knight")

        # Testa alternância de tema
        jogo.configuracoes["tema_menu"] = "cyber_glass"
        save.salvar_configuracoes(jogo.configuracoes)
        carregadas = save.carregar_configuracoes()
        self.assertEqual(carregadas["tema_menu"], "cyber_glass")

        # Restaura padrão
        jogo.configuracoes["tema_menu"] = "hollow_knight"
        save.salvar_configuracoes(jogo.configuracoes)

    def test_07_desenhar_menu_completo_comuta_temas(self) -> None:
        surf = pygame.Surface((LARGURA, ALTURA))
        self.ui.tema_menu = "hollow_knight"
        self.ui.desenhar_menu(surf, tick=60, opcao_selecionada=0, tem_save=True)
        self.ui.tema_menu = "cyber_glass"
        self.ui.desenhar_menu(surf, tick=60, opcao_selecionada=0, tem_save=True)
        self.ui.tema_menu = "hollow_knight"
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: FAIL with `KeyError: 'tema_menu'` or `AttributeError`

- [ ] **Step 3: Implement Theme toggle, charms, and footer in `ui.py`, `main.py`, and `save.py`**

1. Em `save.py`:
   - Adicionar `"tema_menu": "hollow_knight"` em `CONFIGURACOES_PADRAO`.
   - Adicionar validação em `carregar_configuracoes()`: se `"tema_menu"` não estiver em `("hollow_knight", "cyber_glass")`, usar `"hollow_knight"`.
2. Em `ui.py`:
   - Em `UI.__init__`: definir `self.tema_menu: str = "hollow_knight"`.
   - Implementar `_desenhar_detalhes_rodape_hollow_knight(self, surface: pygame.Surface, tick: int, tem_save: bool, dados_save: dict | None)`:
     - No canto inferior esquerdo: desenha 4 charms circulares coloridos (Hawaii Palm, Sonic Ring, Freddy Hat, Cosmic Crystal) e texto discreto `v1.5.0`. Se houver save ativo, exibe resumo sutil da dimensão atual.
     - No canto inferior direito: desenha o selo circular do desenvolvedor (F•ID monocromático + texto "DANILO F. / UNIESP").
   - Em `desenhar_menu(...)`:
     - Se `getattr(self, "tema_menu", "hollow_knight") == "hollow_knight"`:
       Chama `_desenhar_fundo_hollow_knight()`, `_desenhar_cabecalho_hollow_knight()`, `_desenhar_menu_hollow_knight()` e `_desenhar_detalhes_rodape_hollow_knight()`.
     - Senão:
       Executa o layout clássico Cyber-Glass existente.
   - Em `desenhar_configuracoes(...)`:
     - Adicionar o item configurável "TEMA DO MENU: [HOLLOW KNIGHT / CYBER-GLASS]".
3. Em `main.py`:
   - Sincronizar `self.ui.tema_menu = self.configuracoes.get("tema_menu", "hollow_knight")`.
   - Permitir ciclar o tema do menu na tela de Configurações.

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m unittest tests/test_menu_hollow_knight.py -v`
Expected: PASS (7 tests)

- [ ] **Step 5: Run full test suite to guarantee 0 regressions**

Run: `python -m unittest discover -s tests`
Expected: PASS (303+ tests)

- [ ] **Step 6: Commit**

```powershell
git add save.py ui.py main.py tests/test_menu_hollow_knight.py
git commit -m "feat(ui): integra menu Hollow Knight completo com charms, selo e alternancia em configuracoes"
```
