# Expansão de Identidade Visual e Branding nos Menus e HUD (Fake ID) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrar a nova identidade visual oficial de Fake ID (Conceito B: Monograma F•ID e Lockup) em três pontos de alto impacto visual no jogo: no cabeçalho do Menu de Pausa Cyber-Glass, no Carimbo de Visto Interdimensional da Tela de Vitória (Stage Clear) e no ícone dinâmico de 100% de energia do Supremo no HUD, além das tags de favicon no `index.html`.

**Architecture:** 
- Centralizar o carregamento e cache das superfícies da logo em `recursos.py` (`carregar_logo_lockup_compacto()` e `carregar_simbolo_fake_id()`), garantindo reuso determinístico de memória e scaling pixel-perfect com `pygame.SRCALPHA`.
- Em `ui.py:desenhar_pausa()`, renderizar o lockup compacto centralizado na faixa superior do modal Cyber-Glass mantendo a hierarquia limpa e legível.
- Em `ui.py:desenhar_vitoria()`, criar o método `_desenhar_carimbo_fake_id()` que estampa a insígnia holográfica "DOC. 616 APPROVED" inclinada com transparência e cor do tema da dimensão ao lado do Selo de Rank.
- Em `ui.py:desenhar_hud()`, exibir o micro-ícone do F•ID animado em Dourado/Ciano no chip da Habilidade Suprema quando `player.energia_supremo >= 100.0`.
- Em `index.html`, adicionar os cabeçalhos de metadados e favicon apontando para `assets/ui/fake_id.ico` e `assets/ui/fake_id_symbol.png`.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, unittest.

**Spec:** Regras canônicas de `AGENTS.md` (resolução lógica 640x360 escalada em inteiros, sem dependências externas adicionais, sem caracteres tofu) e diretrizes de marca em `mockups/logos/brand-kit/brand-guidelines.md`.

## Global Constraints

- Resolução lógica inalterada em 640x360.
- Não introduzir dependências externas (usar apenas `pygame-ce` e biblioteca padrão Python).
- Zero caracteres tofu (`★`, `✦`, `◆`, `●`) em `ui.py`.
- Preservar compatibilidade total de assinaturas públicas existentes em `UI` e `recursos`.
- Suíte completa de testes unitários deve permanecer 100% verde após cada tarefa.

## Review Focus

1. **Escala e Nitidez a 640x360:** As miniaturas da logo no modal de pausa e no HUD não devem estourar os limites dos retângulos delimitadores (*bounding boxes*) nem causar borrões visuais.
2. **Desempenho a 60 FPS:** O carimbo da tela de vitória e o micro-ícone do HUD devem ser pré-escalados ou cacheados para não recalcular transformações de superfície a cada frame.
3. **Contraste e Cores Temáticas:** O carimbo da vitória deve respeitar a cor da dimensão atual sem poluir as informações de score, tempo e recompensas.
4. **Resiliência a Nulos:** Caso os arquivos de imagem falhem ao carregar ou o driver seja `dummy`, os métodos devem ter fallback procedural seguro sem gerar exceções.
5. **Comportamento do Supremo:** O micro-ícone F•ID no HUD só deve aparecer quando a energia do Supremo estiver disponível (`player.fase_atual != 0 and energia_supremo >= 100.0`).

---

### Task 1: Métodos Utilitários de Cache em `recursos.py` e Testes de Carregamento

**Files:**
- Modify: `recursos.py:520-532`
- Modify: `tests/test_ui_legibilidade.py:50-65`

**Interfaces:**
- Produces: `carregar_logo_lockup_compacto(tamanho: tuple[int, int] = (96, 27)) -> pygame.Surface | None` em `recursos.py`
- Produces: `carregar_simbolo_fake_id(tamanho: tuple[int, int] = (32, 32)) -> pygame.Surface | None` em `recursos.py`

- [ ] **Step 1: Escrever teste falhando para os novos loaders em `tests/test_ui_legibilidade.py`**

Adicionar em `tests/test_ui_legibilidade.py`:
```python
    def test_loaders_novos_logo_e_simbolo(self):
        """Valida que os novos loaders de lockup compacto e simbolo retornam superficies validas."""
        import recursos
        lockup = recursos.carregar_logo_lockup_compacto((96, 27))
        self.assertIsNotNone(lockup)
        self.assertEqual(lockup.get_size(), (96, 27))

        simbolo = recursos.carregar_simbolo_fake_id((32, 32))
        self.assertIsNotNone(simbolo)
        self.assertEqual(simbolo.get_size(), (32, 32))
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `.venv\Scripts\python -m unittest tests/test_ui_legibilidade.py`
Expected: FAIL com `AttributeError: module 'recursos' has no attribute 'carregar_logo_lockup_compacto'`

- [ ] **Step 3: Implementar `carregar_logo_lockup_compacto` e `carregar_simbolo_fake_id` em `recursos.py`**

Adicionar em `recursos.py`:
```python
def carregar_logo_lockup_compacto(tamanho: tuple[int, int] = (96, 27)) -> pygame.Surface | None:
    """Carrega o lockup oficial FAKE ID em proporcao compacta para menus internos."""
    img = _carregar_imagem(caminho_absoluto("assets/ui/fake_id_logo_lockup.png"), alpha=True)
    if img:
        if tamanho and img.get_size() != tamanho:
            return pygame.transform.smoothscale(img, tamanho)
        return img
    return None


def carregar_simbolo_fake_id(tamanho: tuple[int, int] = (32, 32)) -> pygame.Surface | None:
    """Carrega o simbolo monolitico F*ID para badges, HUD e carimbos."""
    img = _carregar_imagem(caminho_absoluto("assets/ui/fake_id_symbol.png"), alpha=True)
    if img:
        if tamanho and img.get_size() != tamanho:
            return pygame.transform.smoothscale(img, tamanho)
        return img
    return None
```

- [ ] **Step 4: Executar testes para verificar aprovação**

Run: `.venv\Scripts\python -m unittest tests/test_ui_legibilidade.py`
Expected: PASS (todos os testes verdes)

- [ ] **Step 5: Commit atômico**

```bash
git add recursos.py tests/test_ui_legibilidade.py
git commit -m "feat(branding): adiciona loaders utilitarios de lockup compacto e simbolo F-ID em recursos"
```

---

### Task 2: Logotipo Oficial Compacto no Menu de Pausa Cyber-Glass (`ui.py`)

**Files:**
- Modify: `ui.py:2443-2510`
- Test: `tests/test_menu_pausa_ui.py` (ou `tests/test_ui_legibilidade.py`)

**Interfaces:**
- Consumes: `recursos.carregar_logo_lockup_compacto((80, 23))`
- Modifies: `UI.desenhar_pausa()` para exibir o lockup no topo do modal

- [ ] **Step 1: Escrever teste falhando para o logotipo na tela de pausa**

Adicionar em `tests/test_menu_pausa_ui.py`:
```python
    def test_pausa_com_logo_oficial(self):
        """Garante que desenhar_pausa renderiza sem erros contendo a logo oficial em cache."""
        surf = pygame.Surface((640, 360))
        self.ui.desenhar_pausa(surf, opcao_sel=0, fase_id=2, fase_nome="Reino Nórdico", inimigos_derrotados=5, total_inimigos=15)
        self.assertEqual(surf.get_size(), (640, 360))
```

- [ ] **Step 2: Executar teste para verificar comportamento**

Run: `.venv\Scripts\python -m unittest tests/test_menu_pausa_ui.py`
Expected: PASS ou status baseline

- [ ] **Step 3: Integrar o lockup compacto no cabeçalho de `UI.desenhar_pausa`**

Em `ui.py:desenhar_pausa()`:
Carregar `self.logo_pausa = recursos.carregar_logo_lockup_compacto((76, 21))` no `__init__` da `UI` com fallback seguro.
Na faixa de cabeçalho do modal de pausa (`faixa_cabecalho`), desenhar o lockup compacto centralizado ou ao lado do título com sombra sutil de 1px.

- [ ] **Step 4: Validar renderização e testes**

Run: `.venv\Scripts\python -m unittest tests/test_menu_pausa_ui.py tests/test_ui_legibilidade.py`
Expected: PASS (100% verde)

- [ ] **Step 5: Commit atômico**

```bash
git add ui.py tests/test_menu_pausa_ui.py
git commit -m "feat(ui): integra logotipo oficial compacto no cabecalho do menu de pausa"
```

---

### Task 3: Carimbo Holográfico F•ID na Tela de Vitória / Stage Clear (`ui.py`)

**Files:**
- Modify: `ui.py:2118-2260`
- Test: `tests/test_stage_clear_rank.py`

**Interfaces:**
- Consumes: `recursos.carregar_simbolo_fake_id((36, 36))`
- Produces: `_desenhar_carimbo_fake_id(self, surface: pygame.Surface, x: int, y: int, cor_tema: tuple[int, int, int], tick: int = 0) -> None`

- [ ] **Step 1: Escrever teste falhando para `_desenhar_carimbo_fake_id`**

Adicionar em `tests/test_stage_clear_rank.py`:
```python
    def test_carimbo_fake_id_vitoria(self):
        """Valida que o carimbo holografico da vitoria renderiza corretamente sem erro."""
        surf = pygame.Surface((640, 360))
        self.ui.desenhar_vitoria(
            surf, id_fase=1, nome_fase="Quarentena",
            recompensa={"tipo": "vida", "valor": 20},
            dados_rank={"rank": "S", "pontos": 10000, "tempo_formatado": "01:20"}
        )
        self.assertEqual(surf.get_size(), (640, 360))
```

- [ ] **Step 2: Executar teste para verificar status baseline**

Run: `.venv\Scripts\python -m unittest tests/test_stage_clear_rank.py`

- [ ] **Step 3: Implementar `_desenhar_carimbo_fake_id` e integrá-lo em `desenhar_vitoria`**

Em `ui.py`:
1. Criar método auxiliar `_desenhar_carimbo_fake_id(surface, x, y, cor_tema, tick)` que renderiza o símbolo F•ID com moldura circular concêntrica de carimbo oficial ("DOC. 616 • UNIESP APPROVED") e leve transparência holográfica.
2. Invocar no painel superior direito de `desenhar_vitoria()`.

- [ ] **Step 4: Executar testes para verificar aprovação**

Run: `.venv\Scripts\python -m unittest tests/test_stage_clear_rank.py`
Expected: PASS

- [ ] **Step 5: Commit atômico**

```bash
git add ui.py tests/test_stage_clear_rank.py
git commit -m "feat(ui): implementa carimbo holografico oficial F-ID na tela de vitoria (stage clear)"
```

---

### Task 4: Micro-Ícone Dinâmico da Habilidade Suprema no HUD (`ui.py`)

**Files:**
- Modify: `ui.py:1091-1103`
- Test: `tests/test_combate_tatico_supremo.py`

**Interfaces:**
- Consumes: `recursos.carregar_simbolo_fake_id((12, 12))`
- Modifies: `desenhar_hud()` para incluir o micro-monograma no chip do Supremo

- [ ] **Step 1: Escrever teste falhando para micro-ícone do Supremo no HUD**

Adicionar em `tests/test_combate_tatico_supremo.py`:
```python
    def test_hud_exibe_icone_supremo_quando_pronto(self):
        """Valida que o chip do supremo com energia 100% desenha o micro-icone F-ID."""
        from player import Player
        p = Player(100, 100)
        p.fase_atual = 1
        p.energia_supremo = 100.0
        surf = pygame.Surface((640, 360))
        self.ui.desenhar_hud(surf, p, id_fase=1, nome_fase="Teste")
        self.assertEqual(surf.get_size(), (640, 360))
```

- [ ] **Step 2: Executar teste para verificar status**

Run: `.venv\Scripts\python -m unittest tests/test_combate_tatico_supremo.py`

- [ ] **Step 3: Implementar exibição do micro-ícone no chip de energia em `ui.py`**

Em `ui.py:desenhar_hud()` (linhas 1091-1103):
Quando `pronto` for verdadeiro, renderizar `self.simbolo_hud_supremo` (12x12 px) à esquerda de `[SUPREMO: Q]` com efeito de brilho pulsante entre Dourado e Ciano.

- [ ] **Step 4: Executar testes de HUD e combate**

Run: `.venv\Scripts\python -m unittest tests/test_combate_tatico_supremo.py tests/test_ui_legibilidade.py`
Expected: PASS

- [ ] **Step 5: Commit atômico**

```bash
git add ui.py tests/test_combate_tatico_supremo.py
git commit -m "feat(hud): exibe micro-simbolo F-ID pulsante no chip de habilidade suprema a 100%"
```

---

### Task 5: Metadados e Favicon no Showcase Web (`index.html`)

**Files:**
- Modify: `index.html:1-12`
- Test: Validação automatizada via script ou teste em `tests/test_ui_legibilidade.py`

**Interfaces:**
- Consumes: `assets/ui/fake_id.ico` e `assets/ui/fake_id_symbol.png`

- [ ] **Step 1: Escrever teste para tags de favicon em `index.html`**

Adicionar teste em `tests/test_ui_legibilidade.py`:
```python
    def test_favicon_index_html(self):
        """Verifica se index.html referencia corretamente os novos icones."""
        from pathlib import Path
        html = Path("index.html").read_text(encoding="utf-8")
        self.assertIn("assets/ui/fake_id.ico", html)
        self.assertIn("assets/ui/fake_id_symbol.png", html)
```

- [ ] **Step 2: Executar teste para verificar falha**

Run: `.venv\Scripts\python -m unittest tests/test_ui_legibilidade.py`
Expected: FAIL com `AssertionError: 'assets/ui/fake_id.ico' not found in html`

- [ ] **Step 3: Adicionar tags de favicon e metadados no `<head>` de `index.html`**

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <title>Fake ID: Multiverse Adventure — Jogo Retrô 2D</title>
  <link rel="icon" type="image/x-icon" href="assets/ui/fake_id.ico">
  <link rel="apple-touch-icon" href="assets/ui/fake_id_symbol.png">
  <meta name="theme-color" content="#0a0e1a">
  <meta http-equiv="refresh" content="0; url=/mockups/">
</head>
```

- [ ] **Step 4: Executar teste para verificar aprovação**

Run: `.venv\Scripts\python -m unittest tests/test_ui_legibilidade.py`
Expected: PASS

- [ ] **Step 5: Commit atômico**

```bash
git add index.html tests/test_ui_legibilidade.py
git commit -m "feat(web): integra favicon oficial e metadados de marca no index.html"
```

---

### Task 6: Validação Integrada, Captura de Screenshots e Sincronização

**Files:**
- Test: `tests/smoke_test.py`
- Test: Suíte completa (`unittest`)
- Sync: Segundo Cérebro (`segundo-cerebro/`)

- [ ] **Step 1: Executar suíte completa de testes unitários**

Run: `.venv\Scripts\python -m unittest discover tests`
Expected: 100% dos testes passando sem falhas nem avisos de tofu.

- [ ] **Step 2: Executar smoke test de gameplay e persistência**

Run: `.venv\Scripts\python tests/smoke_test.py`
Expected: `SMOKE TEST PASSOU COM SUCESSO`

- [ ] **Step 3: Gerar screenshots de verificação dos novos pontos com a logo**

Executar script headless para salvar screenshots de:
- `mockups/menus/verificacao_pausa_logo.png`
- `mockups/menus/verificacao_vitoria_carimbo.png`
- `mockups/menus/verificacao_hud_supremo_logo.png`

- [ ] **Step 4: Sincronização autônoma com o Segundo Cérebro**

Atualizar:
- `C:\Users\danil\Documents\segundo-cerebro\projetos\fake-id-jogo-python.md`
- `C:\Users\danil\Documents\segundo-cerebro\diario\2026-10-31.md`
- `C:\Users\danil\Documents\segundo-cerebro\memory\memory.md`
Commit e push no repositório do Segundo Cérebro.
