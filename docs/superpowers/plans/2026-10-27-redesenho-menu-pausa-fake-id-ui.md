# Redesenho de UI: Menu Principal e Tela de Pausa (Fake ID) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar o novo padrão visual Arcade Cyber-Glass para o Menu Principal e a Tela de Pausa do Fake ID: Menu com a CNH do McLovin em dock neon físico com recorte perfeito do brilho holográfico, opções em cápsulas arredondadas com micro-ícones e micro-deslocamento tátil de 2px; e Tela de Pausa minimalista compacta centralizada sobre o jogo translúcido.

**Architecture:** 
- Modularizar o desenho da CNH física em `_desenhar_cartao_fake_id()` com máscara de recorte estrita (`surface.set_clip(rect)` ou `Surface` dedicada) para garantir contenção total do feixe reflexivo (*sheen*).
- Implementar componente de botão refinado `_desenhar_botao_cyber_glass()` com cantos arredondados concêntricos (`better-ui`), suporte a micro-ícones pixel art, pílula de acento neon e deslocamento tátil de 2px no item ativo.
- Redesenhar `desenhar_menu()` eliminando a moldura ciano de debug de 1px e adicionando logotipo arcade 3D em camadas de degradê amarelo-ouro com sombra profunda.
- Redesenhar `desenhar_pausa()` como um modal minimalista compacto centralizado, eliminando a CNH da pausa conforme decisão do `/grill-me` e focando nos chips de status da fase e nas 3 ações rápidas.

**Tech Stack:** Python 3.12, Pygame-ce 2.5+, unittest.

**Spec:** Baseado nas decisões alinhadas no `/grill-me` e nas regras canônicas do `AGENTS.md` (640x360 lógico escalado em inteiros, sem dependências externas, sem caracteres tofu).

## Global Constraints

- Resolução lógica inalterada em 640x360.
- Manter 100% de compatibilidade com as assinaturas de `desenhar_menu` e `desenhar_pausa`.
- Proibição estrita de caracteres tofu (`★`, `✦`, `◆`, `●`) em `ui.py`.
- Sem quebra de navegação por teclado ou gamepad.

## Review Focus

1. **Contenção Estrita do Feixe Holográfico**: Nenhum pixel do reflexo pode ser renderizado fora do retângulo da CNH (resolvendo a barra branca da screenshot do usuário).
2. **Pausa Minimalista Desobstruída**: O modal de pausa centralizado não deve ultrapassar 300px de largura, mantendo a visualização da arena do jogo com escurecimento translúcido suave.
3. **Micro-Deslocamento Tátil dos Botões**: O deslocamento de 2px no eixo X para o item selecionado não deve gerar flickering ou cortes de texto.
4. **Legibilidade e Contraste**: Todos os textos de botões, chips e títulos devem atender aos critérios de contraste WCAG sobre os fundos translúcidos escuros.
5. **Robustez sem Save/Player**: `desenhar_menu` e `desenhar_pausa` devem funcionar perfeitamente com valores nulos ou padrão.

---

### Task 1: Componente de Botão Cyber-Glass (`_desenhar_botao_cyber_glass`) e Ícones Pixel Art

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_pausa_ui.py`

**Interfaces:**
- Produces: `_desenhar_botao_cyber_glass(self, surface: pygame.Surface, rect: pygame.Rect, texto: str, selecionado: bool = False, habilitado: bool = True, icone: str | None = None, tick: int = 0, fonte: pygame.font.Font | None = None) -> None`

- [ ] **Step 1: Escrever teste falhando para `_desenhar_botao_cyber_glass`**

Criar `tests/test_menu_pausa_ui.py`:
```python
import unittest
import pygame
from ui import UI
from config import LARGURA, ALTURA

class TestMenuPausaUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA), pygame.HIDDEN)

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))

    def test_botao_cyber_glass_renderizacao(self):
        """Testa desenho do botao cyber glass em estados ativo, inativo e desabilitado."""
        rect = pygame.Rect(100, 100, 180, 24)
        for sel in (True, False):
            for hab in (True, False):
                self.ui._desenhar_botao_cyber_glass(self.surface, rect, "TESTE", selecionado=sel, habilitado=hab, icone="espada", tick=15)
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Executar o teste para verificar a falha**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: FAIL com `AttributeError: 'UI' object has no attribute '_desenhar_botao_cyber_glass'`

- [ ] **Step 3: Implementar `_desenhar_botao_cyber_glass` em `ui.py`**

- Formato de cápsula arredondada concêntrica ($r=5$).
- Micro-deslocamento tátil de 2px no eixo X quando selecionado (`dx = 2 if selecionado else 0`).
- Pílula lateral luminosa neon (3px de largura) em amarelo-ouro/âmbar na margem esquerda do botão selecionado.
- Preenchimento translúcido elegante: `(18, 28, 48)` para padrão, `(26, 52, 92)` com brilho sutil para selecionado, `(12, 16, 24)` para desabilitado.
- Suporte a micro-ícones pixel art desenhados proceduralmente (espada, disquete, mapa, livro, troféu, fliperama, engrenagem, pergaminho, porta de saída, seta continuar).

- [ ] **Step 4: Executar o teste para confirmar aprovação**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: PASS

- [ ] **Step 5: Commit parcial da Task 1**

```bash
git add ui.py tests/test_menu_pausa_ui.py
git commit -m "feat(ui): implementar componente de botao cyber glass com micro-icones e feedback tatil"
```

---

### Task 2: Componente da CNH com Dock de Neon e Recorte Estrito de Brilho

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_pausa_ui.py`

**Interfaces:**
- Produces: `_desenhar_cartao_fake_id(self, surface: pygame.Surface, rect: pygame.Rect, player: Any = None, tick: int = 0) -> None`

- [ ] **Step 1: Adicionar teste de contenção estrita do reflexo holográfico (*sheen*)**

Em `tests/test_menu_pausa_ui.py`:
```python
    def test_cartao_fake_id_sem_vazamento_de_pixels(self):
        """Garante que nenhum pixel do efeito sheen seja desenhado fora dos limites do cartao."""
        rect_card = pygame.Rect(40, 50, 160, 240)
        self.surface.fill((0, 0, 0))
        for tick in range(0, 160, 10):
            self.ui._desenhar_cartao_fake_id(self.surface, rect_card, player=None, tick=tick)
            adjacente_dir = self.surface.get_at((rect_card.right + 4, rect_card.centery))
            self.assertEqual(adjacente_dir[:3], (0, 0, 0), f"Vazamento detectado no tick {tick}: {adjacente_dir}")
```

- [ ] **Step 2: Executar o teste**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: FAIL com `AttributeError: 'UI' object has no attribute '_desenhar_cartao_fake_id'`

- [ ] **Step 3: Implementar `_desenhar_cartao_fake_id` em `ui.py`**

- Proporções e cantos arredondados físicos de cartão de crédito ($r=6$).
- Cabeçalho com o autêntico arco-íris tricolor havaiano suavemente integrado ao plástico.
- Foto de McLovin em moldura rebaixada com cantos chanfrados metálicos.
- Detalhes de documento de segurança: selo circular oficial do Havaí em marca d'água translúcida, chip EMV de ouro, código de barras e quote cômica.
- **Contenção estrita**: aplicar `surface.set_clip(rect)` antes de renderizar o feixe holográfico e restaurar `surface.set_clip(None)` imediatamente após.
- Dock físico de neon: suporte com chanfro e luz na base onde o cartão repousa.

- [ ] **Step 4: Executar o teste para confirmar aprovação**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: PASS

- [ ] **Step 5: Commit parcial da Task 2**

```bash
git add ui.py tests/test_menu_pausa_ui.py
git commit -m "feat(ui): implementar cnh mclovin com dock fisico neon e corte estrito de brilho"
```

---

### Task 3: Redesenho do Menu Principal (`desenhar_menu`)

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_pausa_ui.py`

**Interfaces:**
- Modifica: `desenhar_menu(self, surface: pygame.Surface, fundo: pygame.Surface | None = None, tick: int = 0, player: Any = None, opcao_selecionada: int = 0, tem_save: bool = False, dados_save: dict | None = None) -> None`

- [ ] **Step 1: Adicionar teste do Menu Principal**

Em `tests/test_menu_pausa_ui.py`:
```python
    def test_desenhar_menu_completo(self):
        """Menu principal deve desenhar todos os botoes, logotipo e cartao sem erros."""
        self.ui.desenhar_menu(self.surface, tick=15, opcao_selecionada=0, tem_save=True, dados_save={"fase_atual": 3, "player": {"fragmentos": 2}})
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Executar o teste**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: PASS

- [ ] **Step 3: Redesenhar o Menu Principal em `ui.py`**

- Remover a moldura ciano de debug de 1px com cantos pontilhados brancos.
- Desenhar novo Logotipo Arcade 3D "FAKE ID": extrusão de camadas de pixels em degradê amarelo-ouro e sombra azul-marinho profundo com subtítulo "MULTIVERSE ADVENTURE".
- Desenhar Badge "DOC. 616" com cantos arredondados concêntricos e borda dourada.
- Posicionar a CNH à esquerda no dock de neon via `_desenhar_cartao_fake_id()`.
- Painel direito de vidro translúcido ($r=8$) com as 9 opções em botões `_desenhar_botao_cyber_glass` com ícones específicos.
- Rodapé com badge de save em formato de memory card retrô e atalhos com teclas estéticas `[W/S]` e `[ENTER]`.

- [ ] **Step 4: Executar testes de legibilidade e de UI**

Run: `python -m unittest tests/test_menu_pausa_ui.py tests/test_ui_legibilidade.py -v`
Expected: PASS

- [ ] **Step 5: Commit parcial da Task 3**

```bash
git add ui.py tests/test_menu_pausa_ui.py
git commit -m "feat(ui): redesenhar menu principal no estilo arcade cyber-glass"
```

---

### Task 4: Redesenho da Tela de Pausa Minimalista Compacta (`desenhar_pausa`)

**Files:**
- Modify: `ui.py`
- Test: `tests/test_menu_pausa_ui.py`

**Interfaces:**
- Modifica: `desenhar_pausa(self, surface: pygame.Surface, opcao_sel: int = 0, fase_id: int = 1, fase_nome: str = "", inimigos_derrotados: int = 0, total_inimigos: int = 15, fragmento_bloqueado: bool = False, tick: int = 0, player: Any = None) -> None`

- [ ] **Step 1: Adicionar teste da Pausa Minimalista**

Em `tests/test_menu_pausa_ui.py`:
```python
    def test_desenhar_pausa_minimalista(self):
        """Pausa minimalista compacta centralizada deve renderizar com e sem player."""
        self.ui.desenhar_pausa(self.surface, opcao_sel=0, fase_id=3, fase_nome="Minecraft", inimigos_derrotados=15, total_inimigos=15, fragmento_bloqueado=False, tick=20)
        self.ui.desenhar_pausa(self.surface, opcao_sel=1, fase_id=1, fase_nome="The Last of Us", inimigos_derrotados=2, total_inimigos=10, fragmento_bloqueado=True, tick=20)
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Executar o teste**

Run: `python -m unittest tests/test_menu_pausa_ui.py -v`
Expected: PASS

- [ ] **Step 3: Redesenhar a Tela de Pausa em `ui.py`**

- Escurecimento translúcido suave sobre o jogo em segundo plano (`(6, 10, 18, 170)`).
- Modal centralizado compacto de 280x210px com cantos arredondados ($r=8$) e borda neon temática baseada em `CORES_TEMAS_FASES[fase_id]`.
- Cabeçalho com título `|| JOGO PAUSADO ||` e nome da fase em neon.
- Chips de status da missão: `Inimigos: X/Total` e `Portal: ABERTO / SELADO` com LED indicador.
- Três botões cyber-glass com ícones temáticos: `CONTINUAR`, `REINICIAR FASE`, `MENU PRINCIPAL`.
- Rodapé com dica de atalhos compacta.

- [ ] **Step 4: Executar testes de pausa e regressão**

Run: `python -m unittest tests/test_pause_e_healthbar.py tests/test_menu_pausa_ui.py -v`
Expected: PASS

- [ ] **Step 5: Commit parcial da Task 4**

```bash
git add ui.py tests/test_menu_pausa_ui.py
git commit -m "feat(ui): transformar tela de pausa em modal minimalista compacto e elegante"
```

---

### Task 5: Validação Visual no Jogo Real e Execução da Suíte Completa

**Files:**
- Create: `scratch/testar_telas_menu_pausa.py`
- Verify: Captura real de telas do Menu Principal e da Tela de Pausa.

- [ ] **Step 1: Criar e executar script de teste visual com screenshots**

Executar script que instancia o Menu Principal e a Tela de Pausa e salva imagens PNG em `scratch/screenshot_novo_menu.png` e `scratch/screenshot_nova_pausa.png`.

- [ ] **Step 2: Executar a suíte completa de 230+ testes automatizados**

Run: `python -m unittest discover tests/ -p "test_*.py"`
Expected: Todos os testes aprovados com 100% de sucesso.

- [ ] **Step 3: Copiar screenshots para os artefatos e atualizar walkthrough**
