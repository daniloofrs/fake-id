# Cena Final Cinematográfica: Revelação Multiversal da UNIESP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Transformar a Cena Final do jogo em uma cutscene cinematográfica épica em 3 Atos (Ato 1: O Vácuo Dimensional pós-Shadow McLovin; Ato 2: A Sala de Desenvolvimento da UNIESP com os criadores Danilo, Gabriel e João; Ato 3: O Portal Definitivo de retorno para a BR-230/Intermares), combinando cenários em pixel art 16-bit gerados pelo Nano Banana (`image-generator`) com elementos interativos vivos via código, efeito de diálogo typewriter e caixa de diálogo no estilo Arcade Cyber-Glass (`better-ui`).

**Architecture:** 
- **Cenários de Fundo (Nano Banana / `image-generator`)**:
  - Gerar `assets/backgrounds/cena_final_uniesp_lab.png`: Laboratório universitário de Ciência da Computação da UNIESP em pixel art 16-bit em proporção 16:9, com quadro branco do Prof. Ravel Vasconcelos, estações de computadores com iluminação neon, mesinha com pizza e janela para a noite paraibana.
  - Gerar `assets/backgrounds/cena_final_vacuo_multiversal.png`: Vácuo cósmico dimensional com nebulosas e fenda estelar se fechando após a queda de Shadow McLovin.
- **Camada de Interatividade e Efeitos (Pygame / Código)**:
  - Carregar os fundos via `recursos.py` com fallback procedural robusto.
  - Renderizar por cima os personagens oficiais (Danilo, Gabriel, João, McLovin, Dr. Estranho), com reações corporais dinâmicas (brinde com caneca de café, aceno, joinha com prancheta de nota 10, tremores e balões cômicos `!?` do McLovin).
  - Portal místico de faíscas incandescentes em rotação contínua e vapor térmico saindo da pizza do Sanctum.
- **Efeito Typewriter e Caixa Arcade Cyber-Glass**:
  - Revelação de texto progressiva caractere a caractere, com skip instantâneo no primeiro toque de [ESPAÇO/ENTER] e avanço de fala no segundo.
  - Caixa inferior em estilo Cyber-Glass ($r=8$) com badge do locutor iluminada e retratos expressivos dos criadores e do elenco.

**Tech Stack:** Python 3.12, Pygame-ce 2.5+, subagente Nano Banana (`image-generator`), unittest.

**Spec:** Diretrizes do `README.md` (narrativa canônica do projeto acadêmico de Sistemas Operacionais da UNIESP, Prof. Ravel Vasconcelos, 11 fases concluídas), conformidade estrita com `AGENTS.md` (640x360 lógico escalado em inteiros, sem caracteres tofu) e princípios de game feel e interface do `better-ui`.

## Global Constraints

- Resolução lógica 640x360 mantida e inalterada.
- Fallback procedural 100% preservado caso as imagens do Nano Banana não estejam disponíveis no disco.
- Não quebrar o fluxo de encerramento que transita da cena final para os Créditos (`ESTADO_CREDITOS`).
- Proibição estrita de caracteres tofu (`★`, `✦`, `◆`, `●`) em `ui.py` e `main.py`.
- Sem travamento no loop de eventos (suporte fluido a Teclado e Gamepad).

## Review Focus

1. **Qualidade e Estilo dos Fundos do Nano Banana**: Os backgrounds gerados devem respeitar o estilo pixel art 16-bit retro indie e o enquadramento 16:9 sem personagens desenhados no fundo (apenas a sala e o vácuo).
2. **Pacing e Compreensão do Typewriter**: O texto deve rolar em velocidade agradável (~1 caractere a cada 2 frames a 60 FPS), com cancelamento imediato ao pressionar botão.
3. **Coerência Visual dos 3 Atos**: A transição do Ato 1 (vácuo) para o Ato 2 (laboratório da UNIESP) ocorre exatamente na fala 4 ("Mas ao cruzar a fenda..."), preservando o impacto da quebra de quarta parede.
4. **Alinhamento dos Sprites sobre o Cenário**: A linha do chão do background do Nano Banana deve coincidir com o ponto Y de apoio dos pés dos personagens (Y ≈ 154 a 180).
5. **Transição Suave para os Créditos**: Ao final da fala 20, a transição para a tela de créditos deve tocar a fanfarra de vitória sem descompasso de áudio.

---

### Task 0: Geração dos Cenários Cinematográficos com o Nano Banana (`image-generator`)

**Files:**
- Create: `assets/backgrounds/cena_final_uniesp_lab.png` (via `image-generator`)
- Create: `assets/backgrounds/cena_final_vacuo_multiversal.png` (via `image-generator`)
- Modify: `recursos.py`
- Test: `tests/test_cena_final_cinematica.py`

**Interfaces:**
- Produces: `recursos.carregar_fundo_cena_final_uniesp() -> pygame.Surface | None`, `recursos.carregar_fundo_cena_final_vacuo() -> pygame.Surface | None`

- [ ] **Step 1: Invocar o Nano Banana para gerar o background do Laboratório da UNIESP**

Acionar o subagente `image-generator` com o brief detalhado do cenário do laboratório de Ciência da Computação da UNIESP (estilo pixel art 16-bit, 16:9, lousa com diagramas de SO e NOTA 10, bancadas com PCs, sem pessoas). Salvar em `assets/backgrounds/cena_final_uniesp_lab.png`.

- [ ] **Step 2: Invocar o Nano Banana para gerar o background do Vácuo Multiversal**

Acionar o subagente `image-generator` com o brief detalhado do vácuo cósmico com fenda dimensional se fechando. Salvar em `assets/backgrounds/cena_final_vacuo_multiversal.png`.

- [ ] **Step 3: Implementar funções de carregamento em `recursos.py`**

Adicionar métodos com cache e redimensionamento suave para `(640, 360)`.

- [ ] **Step 4: Escrever e rodar teste validando o carregamento dos backgrounds**

Criar `tests/test_cena_final_cinematica.py`:
```python
import os
import sys
import unittest
import pygame

sys.path.insert(0, os.path.abspath("."))
os.environ["SDL_VIDEODRIVER"] = "dummy"

import recursos
from config import LARGURA, ALTURA

class TestCenaFinalCinematica(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA))

    def test_carregamento_backgrounds_cena_final(self):
        """Valida que os backgrounds da cena final sao carregados com tamanho 640x360."""
        bg_uniesp = recursos.carregar_fundo_cena_final_uniesp()
        bg_vacuo = recursos.carregar_fundo_cena_final_vacuo()
        if bg_uniesp:
            self.assertEqual(bg_uniesp.get_size(), (LARGURA, ALTURA))
        if bg_vacuo:
            self.assertEqual(bg_vacuo.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 5: Commit parcial da Task 0**

```bash
git add assets/backgrounds/ recursos.py tests/test_cena_final_cinematica.py
git commit -m "feat(assets): gerar cenarios de fundo da cena final com nano banana e funcoes de carga"
```

---

### Task 1: Sistema de Diálogo Typewriter e Caixa Arcade Cyber-Glass

**Files:**
- Modify: `main.py:2103-2115`, `main.py:2338-2350`, `main.py:4300-4315`
- Modify: `ui.py:2600-2675`
- Test: `tests/test_cena_final_cinematica.py`

**Interfaces:**
- Produces: `jogo.typewriter_chars: int`, `jogo.typewriter_concluido: bool`
- Modifies: `ui.desenhar_cena_final(self, surface: pygame.Surface, fala: dict, indice: int, total: int, tick: int, chars_visiveis: int = -1) -> None`

- [ ] **Step 1: Adicionar teste para o Typewriter e Caixa Cyber-Glass**

Em `tests/test_cena_final_cinematica.py`:
```python
    def test_desenhar_cena_final_com_chars_visiveis(self):
        """Testa renderizacao parcial por efeito typewriter sem excecao."""
        fala = FALAS_CENA_FINAL[0]
        self.ui.desenhar_cena_final(self.surface, fala, 0, len(FALAS_CENA_FINAL), tick=10, chars_visiveis=20)
        self.ui.desenhar_cena_final(self.surface, fala, 0, len(FALAS_CENA_FINAL), tick=10, chars_visiveis=-1)
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Implementar suporte a `chars_visiveis` e caixa Cyber-Glass em `ui.desenhar_cena_final`**

- Caixa inferior de diálogo em vidro escuro translúcido com cantos arredondados concêntricos ($r=8$).
- Badge do locutor estilizada com relevo e cor temática.
- Subfatiamento do texto pelo número de caracteres visíveis.
- Prompt interativo: `[ESPAÇO] Pular ▶` durante a digitação e `[ESPAÇO] Próximo ▶ [X/Total]` quando completa.

- [ ] **Step 3: Integrar lógica de typewriter no loop de eventos de `main.py`**

- Controle de `typewriter_chars` em tempo real com skip instantâneo ao apertar o botão.

- [ ] **Step 4: Executar testes de Typewriter**

Run: `python -m unittest tests/test_cena_final_cinematica.py -v`
Expected: PASS

- [ ] **Step 5: Commit parcial da Task 1**

```bash
git add ui.py main.py tests/test_cena_final_cinematica.py
git commit -m "feat(cutscene): implementar dialogo typewriter e caixa cyber-glass na cena final"
```

---

### Task 2: Estruturação Visual dos 3 Atos com Backgrounds do Nano Banana

**Files:**
- Modify: `ui.py:2192-2600`
- Test: `tests/test_cena_final_cinematica.py`

**Interfaces:**
- Integra os backgrounds do Nano Banana como base de renderização:
  - **Ato 1 (`indice in (0, 1, 2, 3)`)**: Fundo `bg_vacuo` do Nano Banana + fenda estelar e McLovin vitorioso.
  - **Ato 2 (`4 <= indice <= 18`)**: Fundo `bg_uniesp` do Nano Banana + estações com Danilo, Gabriel e João animados.
  - **Ato 3 (`indice >= 19`)**: Despedida no portal místico de retorno à BR-230.

- [ ] **Step 1: Adicionar testes para os 3 Atos da cena final**

Em `tests/test_cena_final_cinematica.py`:
```python
    def test_renderizacao_dos_tres_atos(self):
        """Garante que todos os 3 atos cinematograficos sejam renderizados sem quebras."""
        for idx in (1, 5, 12, len(FALAS_CENA_FINAL) - 1):
            fala = FALAS_CENA_FINAL[idx]
            self.ui.desenhar_cena_final(self.surface, fala, idx, len(FALAS_CENA_FINAL), tick=30, chars_visiveis=-1)
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Step 2: Implementar renderização dos 3 Atos em `ui.desenhar_cena_final`**

- Blit do fundo apropriado com fallback procedural gracioso.
- Efeito de flash branco na transição entre a fala 3 e a fala 4.

- [ ] **Step 3: Executar testes de UI**

Run: `python -m unittest tests/test_cena_final_cinematica.py tests/test_ui_legibilidade.py -v`
Expected: PASS

- [ ] **Step 4: Commit parcial da Task 2**

```bash
git add ui.py tests/test_cena_final_cinematica.py
git commit -m "feat(cutscene): estruturar cena final em 3 atos integrando backgrounds do nano banana"
```

---

### Task 3: Monitores Vivos, Reações Corporais dos Criadores e Efeitos Místicos

**Files:**
- Modify: `ui.py:2370-2590`
- Test: `tests/test_cena_final_cinematica.py`

**Interfaces:**
- Sprites animados dos personagens sobrepostos aos cenários do Nano Banana.

- [ ] **Step 1: Implementar reações corporais dinâmicas e monitores vivos em `ui.py`**

- Danilo erguendo a caneca de café no brinde e terminal verde com testes OK.
- Gabriel gesticulando animado e minigame pixel art do Fake ID rodando.
- João com prancheta de nota 10 do Prof. Ravel e joinha.
- McLovin com tremor cômico, balões `!?` e sendo puxado em gravidade zero.
- Dr. Estranho com faíscas místicas e pizza do Sanctum fumegante.

- [ ] **Step 2: Executar testes de validação**

Run: `python -m unittest tests/test_cena_final_cinematica.py -v`
Expected: PASS

- [ ] **Step 3: Commit parcial da Task 3**

```bash
git add ui.py tests/test_cena_final_cinematica.py
git commit -m "feat(cutscene): enriquecer cena final com monitores vivos reacoes corporais e efeitos de magia"
```

---

### Task 4: Validação no Jogo Real com Captura de Screenshots e Execução da Suíte Completa

**Files:**
- Create: `scratch/testar_cena_final_completa.py`
- Verify: Captura real de telas dos 3 Atos e suíte completa de regressão.

- [ ] **Step 1: Criar e rodar script de teste visual automatizado**

Gerar capturas de tela dos 3 Atos da cena final em `scratch/cena_final_ato1.png`, `scratch/cena_final_ato2.png` e `scratch/cena_final_ato3.png`.

- [ ] **Step 2: Executar toda a suíte de testes do projeto**

Run: `python -m unittest discover tests/ -p "test_*.py"`
Expected: 236+ testes aprovados com 100% de sucesso.

- [ ] **Step 3: Copiar capturas de tela para artefatos e documentar walkthrough**

---
