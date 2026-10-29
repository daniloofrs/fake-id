# Animação de Ataque dos Inimigos com Google Nano Banana Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Implementar animações dedicadas de ataque em 4 quadros (telegrafia -> golpe ativo -> impacto/extensão -> recuperação) para todos os 11 tipos de inimigos de Fake ID, geradas via Google Nano Banana com base nos sprites originais existentes para consistência visual absoluta, integradas na máquina de estados de combate de `enemy.py`, carregadas dinamicamente via `recursos.py`/`animacao.py`, e inspecionáveis no Códice/Bestiário.

**Architecture:** O pipeline de animação expande a infraestrutura já estabelecida no ciclo de caminhada (`walk`), adicionando um diretório dedicado `assets/Personagens/attack/` onde cada inimigo possui 4 frames (`<inimigo>_attack_0.png` a `_attack_3.png`). O módulo `recursos.py` ganha `carregar_frames_attack_inimigo`, e `animacao.py` consome esses frames no estado `"attack"`. A IA de combate em `enemy.py` sincroniza a janela de golpe (corpo a corpo, tiros e investidas) com o ciclo de animação ativo (`timer_ataque_anim`).

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, PIL/Pillow + NumPy (processamento e remoção de fundo dos spritesheets), Google Nano Banana (subagente `image-generator` com imagem de referência base).

**Spec:** Diretrizes CCGS (Claude Code Game Studios), resolução lógica 640x360 a 16:9, zero artefatos ou caracteres tofu, preservação integral dos 268 testes unitários existentes.

---

## Global Constraints

- **Resolução:** Resolução lógica estrita de 640x360 retro arcade em escala inteira.
- **Visual:** Pixel art flat 2D com contorno escuro e sem efeito blur/anti-aliasing embaçado.
- **Base Visual Concreta:** O Google Nano Banana DEVE receber a imagem de referência existente de cada inimigo em `assets/Personagens/` para preservar vestimentas, paleta e silhueta sem alucinações desconexas.
- **Fallback Garantido:** Se os arquivos PNG de ataque não forem encontrados ou estiverem corrompidos, a engine deve recorrer elegantemente aos frames procedurais de `gerar_frames_ataque`, garantindo zero quebra de execução.
- **Regressão Zero:** Todos os 268 testes existentes devem permanecer 100% verdes a cada etapa.

---

## Review Focus

1. **Inimigos corpo a corpo golpeando:** O estado `"attack"` deve disparar ao colidir ou ao entrar em alcance de golpe (`dist < 32`), permanecendo tempo suficiente para o frame ativo ser visível sem travar o movimento do inimigo indefinidamente.
2. **Atiradores telegrafando e disparando:** Chitauri, Badnik e Shadow McLovin devem exibir o frame de disparo no instante em que o projétil é emitido.
3. **Creeper inchando e detonando:** O Creeper deve reproduzir a transição de tensão e pavio aceso com expansão nos frames de ataque.
4. **Espelhamento horizontal:** O `AnimadorSprite` deve espelhar corretamente os frames de ataque para esquerda e direita (`olhando_direita`) sem distorcer o ponto de rotação ou âncora inferior dos pés.
5. **Pré-visualização no Bestiário:** O Códice/Bestiário deve permitir inspecionar tanto o ciclo de caminhada quanto o ciclo de ataque através de um botão ou tecla de alternância (`[A]`), sem conflitar com a navegação existente.

---

## Task Decomposition

### Task 1: Engine & Resources Foundation para Frames de Ataque (`recursos.py` e `animacao.py`)

**Files:**
- Modify: `recursos.py`
- Modify: `animacao.py`
- Test: `tests/test_animacao_inimigos_attack.py`

**Interfaces:**
- Produces: `recursos.carregar_frames_attack_inimigo(caminho_base: str | None, altura: int = 42, max_frames: int = 4) -> list[pygame.Surface] | None`
- Consumes: `recursos.carregar_sprite`, `recursos.caminho_absoluto`, `animacao.Animacao`, `animacao.AnimadorSprite`

- [ ] **Step 1: Escrever teste unitário inicial de falha para carregamento de frames de ataque**
```python
# tests/test_animacao_inimigos_attack.py
import unittest
import pygame
from recursos import carregar_frames_attack_inimigo
from animacao import criar_animador_entidade

class TestAnimacaoInimigosAttack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((640, 360), pygame.HIDDEN)

    def test_carregar_frames_attack_com_fallback(self):
        # Quando caminho_base é None ou inválido, deve retornar None sem exceção
        res = carregar_frames_attack_inimigo(None)
        self.assertIsNone(res)
        res_invalido = carregar_frames_attack_inimigo("caminho/inexistente/inimigo.png")
        self.assertIsNone(res_invalido)

    def test_animador_possui_estado_attack(self):
        animador = criar_animador_entidade(None, tipo="comum")
        self.assertIn("attack", animador.animacoes)
        animador.definir_estado("attack")
        self.assertEqual(animador.estado_atual, "attack")
        quadro = animador.obter_quadro_atual()
        self.assertIsInstance(quadro, pygame.Surface)
```

- [ ] **Step 2: Rodar o teste para confirmar falha esperada (`carregar_frames_attack_inimigo` inexistente)**
Run: `python -m unittest tests/test_animacao_inimigos_attack.py`
Expected: FAIL com ImportError ou AttributeError

- [ ] **Step 3: Implementar `carregar_frames_attack_inimigo` em `recursos.py` e plugar em `animacao.py`**
Implementar busca em `assets/Personagens/attack/<pref>_attack_{i}.png` com prefixos normalizados (infectado, draugr, creeper, etc.).
No método `criar_animador_entidade` em `animacao.py`, se `sprite_path` for fornecido e `tipo != "player"`, tentar carregar via `carregar_frames_attack_inimigo` e atribuir à animação `"attack"`.

- [ ] **Step 4: Rodar os testes para confirmar que passam**
Run: `python -m unittest tests/test_animacao_inimigos_attack.py`
Expected: PASS

- [ ] **Step 5: Commit atômico**
```bash
git add recursos.py animacao.py tests/test_animacao_inimigos_attack.py
git commit -m "feat(animacao): implementar carregador de frames de ataque dedicado e integracao com animador"
```

---

### Task 2: Máquina de Estados de Ataque e Sincronização em `enemy.py`

**Files:**
- Modify: `enemy.py`
- Modify: `main.py`
- Test: `tests/test_animacao_inimigos_attack.py`

**Interfaces:**
- Produces: `Enemy.timer_ataque_anim: int`, `Enemy.disparar_animacao_ataque(duracao: int = 14) -> None`
- Consumes: `Enemy.animador.definir_estado("attack")`, `Enemy.estado_ia`

- [ ] **Step 1: Adicionar testes de estado de ataque e disparo de animação**
Adicionar métodos de teste em `tests/test_animacao_inimigos_attack.py`:
- `test_enemy_transicao_para_estado_attack()`: Testa se `disparar_animacao_ataque` coloca o animador em `"attack"`.
- `test_enemy_atualizar_reseta_para_walk_apos_ataque()`: Testa se após decorrido o timer, o estado volta para `"walk"`.
- `test_enemy_disparo_projeteis_aciona_ataque()`: Atiradores acionam ataque ao disparar tiro.

- [ ] **Step 2: Rodar teste para verificar falha**
Run: `python -m unittest tests/test_animacao_inimigos_attack.py`
Expected: FAIL com `disparar_animacao_ataque` não implementado.

- [ ] **Step 3: Implementar `timer_ataque_anim` e gatilhos em `enemy.py`**
- Adicionar `self.timer_ataque_anim = 0` no `__init__` do `Enemy`.
- Adicionar método `disparar_animacao_ataque(self, duracao: int = 14) -> None`.
- Na perseguição de combate:
  - Quando em investida (`dash`), manter `"attack"`.
  - Quando shooter dispara projétil, chamar `disparar_animacao_ataque(12)`.
  - Quando boss dispara projétil/hadouken, chamar `disparar_animacao_ataque(16)`.
  - Quando corpo a corpo atinge o jogador (`checar_colisao_jogador`), chamar `disparar_animacao_ataque(14)`.
  - Quando `self.timer_ataque_anim > 0`: decrementar e priorizar `self.animador.definir_estado("attack")`.

- [ ] **Step 4: Rodar todos os testes de unidade**
Run: `python -m unittest discover tests`
Expected: PASS (268+ testes)

- [ ] **Step 5: Commit atômico**
```bash
git add enemy.py main.py tests/test_animacao_inimigos_attack.py
git commit -m "feat(combat): integrar gatilhos e temporizacao de animacao de ataque na IA dos inimigos"
```

---

### Task 3: Produção de Spritesheets de Ataque via Google Nano Banana (Lotes 1 e 2)

**Files:**
- Create: subagentes `image-generator` (Google Nano Banana)
- Reference Images:
  - `assets/Personagens/Infectado - Fase 1.png`
  - `assets/Personagens/Draugr - Fase 2.png`
  - `assets/Personagens/Creeper - Fase 3.png`
  - `assets/Personagens/Freddy - Fase 4.png`
  - `assets/Personagens/Badnik - Fase 5.png`
  - `assets/Personagens/Chitauri - Fase 6.png`
  - `assets/Personagens/Slasher - Fase 7.png`
  - `assets/Personagens/Lutador - Fase 8.png`
  - `assets/Personagens/Soldadinho - Fase 9.png`
  - `assets/Personagens/Velociraptor - Fase 10.png`
  - `assets/Personagens/Shadow McLovin - Fase 11.png`

**Interfaces:**
- Produces: 11 imagens de spritesheet em faixa horizontal de 4 quadros (fundo sólido branco `#ffffff`) na pasta do artifact/brain.

- [ ] **Step 1: Despachar Lote 1 (Inimigos 1 a 6) via subagente Nano Banana**
  - Prompt com imagem de referência direta para cada personagem.
  - Especificação: Faixa horizontal de exatamente 4 frames de ação de ataque com telegrafia -> golpe -> extensão -> recuperação.
  - Personagens:
    1. Infectado (Mordida e arranhão feroz)
    2. Draugr (Machado nórdico erguido e descida com força)
    3. Creeper (Tensão, inchaço pulsante e faíscas)
    4. Freddy (Mandíbula aberta jumpscare e golpe frontal)
    5. Badnik (Centelha nas garras e giro mecânico)
    6. Chitauri (Lança alienígena disparando raio de energia)

- [ ] **Step 2: Despachar Lote 2 (Inimigos 7 a 11) via subagente Nano Banana**
  - Prompt com imagem de referência direta para cada personagem.
  - Personagens:
    7. Slasher (Golpe com facão/machete afiado)
    8. Lutador (Jab veloz e soco cruzado no queixo)
    9. Soldadinho (Coronhada de plástico e baioneta)
    10. Velociraptor (Salto com garras afiadas e mordida)
    11. Shadow McLovin (Disparo cósmico sombrio / Hadouken)

- [ ] **Step 3: Verificar geração e integridade de todos os spritesheets no diretório de artefatos**

---

### Task 4: Script de Fatiamento, Remoção de Fundo e Ingestão de Assets

**Files:**
- Create: `scratch/fatiar_spritesheets_attack.py`
- Create: `assets/Personagens/attack/*.png` (44 arquivos PNG: 11 inimigos x 4 frames)

**Interfaces:**
- Produces: `assets/Personagens/attack/<enemy_prefix>_attack_{0..3}.png` com transparência PNG limpa e dimensões alinhadas.

- [ ] **Step 1: Criar script de fatiamento automático `scratch/fatiar_spritesheets_attack.py`**
Adaptar o algoritmo testado de `scratch/fatiar_spritesheets.py` para detecção de 4 colunas horizontais, remoção de fundo branco/cinza (`remove_background`), corte de silhueta (trim) e normalização de proporção.

- [ ] **Step 2: Executar o script para gerar os 44 frames em `assets/Personagens/attack/`**
Run: `python scratch/fatiar_spritesheets_attack.py`
Expected: 4 frames gerados para cada um dos 11 inimigos.

- [ ] **Step 3: Verificar existência e validade de todos os arquivos gerados**
Executar verificação com script Python garantindo que cada PNG possui canal alfa válido e resolução compatível.

- [ ] **Step 4: Commit atômico de todos os assets e script**
```bash
git add assets/Personagens/attack/ scratch/fatiar_spritesheets_attack.py
git commit -m "feat(assets): adicionar 44 sprites de ataque dos 11 inimigos gerados via Nano Banana"
```

---

### Task 5: Pré-visualização Interativa no Códice / Bestiário (`codice.py` e `ui.py`)

**Files:**
- Modify: `codice.py`
- Modify: `ui.py`
- Test: `tests/test_codice.py`

**Interfaces:**
- Produces: Suporte à alternância de visualização `[MODO: CAMINHADA]` vs `[MODO: ATAQUE]` no Bestiário / Museu de Inimigos via tecla `[A]` ou `[TAB]`.

- [ ] **Step 1: Adicionar teste unitário para alternância de modo de animação no Códice**
Garantir que a estrutura de dados do Códice ou do visualizador armazena o modo de animação selecionado (`modo_animacao = "walk" | "attack"`) e renderiza os quadros correspondentes.

- [ ] **Step 2: Implementar a chave de alternância no Códice e UI do Bestiário**
- Na tela do Bestiário (`ui.py` / `codice.py`), exibir indicador elegante Cyber-Glass: `[A] MODO: ATAQUE / CAMINHADA`.
- Carregar os quadros de ataque via `carregar_frames_attack_inimigo` para visualização em looping a 4 quadros.

- [ ] **Step 3: Testar e verificar renderização**
Run: `python -m unittest tests/test_codice.py`
Expected: PASS

- [ ] **Step 4: Commit atômico**
```bash
git add codice.py ui.py tests/test_codice.py
git commit -m "feat(bestiario): adicionar alternancia interativa entre animacao de caminhada e ataque no Códice"
```

---

### Task 6: Verificação Completa E2E, Captura de Screenshots e Push

**Files:**
- Create: `scratch/captura_ataque_inimigos.py`
- Create: Artefatos de screenshot e walkthrough
- Test: Suíte completa (`python -m unittest discover tests`)

- [ ] **Step 1: Criar e rodar script de captura das animações de ataque**
Capturar screenshots comparativos (Caminhada vs Ataque) dos 11 inimigos no Bestiário e em combate real.

- [ ] **Step 2: Executar suíte completa de testes de regressão**
Run: `python -m unittest discover tests`
Expected: 100% PASS (270+ testes sem nenhuma falha).

- [ ] **Step 3: Commit final e push para o repositório no GitHub**
```bash
git add .
git commit -m "feat(combat): suite completa de animacao de ataque para os 11 inimigos integrada com sucesso"
git push origin main
```
