# Plano de Implementação: HUD Cyber-Glass e Tela de Intermissão STAGE CLEAR

> **Para agentes autônomos:** SUB-HABILIDADE OBRIGATÓRIA: Utilize `superpowers:subagent-driven-development` (recomendado) ou `superpowers:executing-plans` para implementar este plano passo a passo. Os passos utilizam a sintaxe de caixa de seleção (`- [ ]`) para rastreamento.

**Objetivo:** Modernizar profundamente a experiência de gameplay e encerramento de fase no *Fake ID*:
1. **Frente 2 (HUD Cyber-Glass):** Evolução das Três Ilhas superiores com estética translúcida de vidro fumê e neon, adicionando medidor de Dash/Esquiva, Slot de Arma equipada com cooldown de golpe e Chip de Mascote Passivo ativo.
2. **Frente 3 (Tela de Intermissão STAGE CLEAR):** Transformação da tela de vitória (`desenhar_vitoria`) em uma experiência arcade vibrante de "STAGE CLEAR" com grande selo de avaliação de Rank (S/A/B/C), discriminação detalhada de métricas (tempo vs par time, bônus No-Damage, eliminações) e Card Cyber-Glass de desbloqueio da recompensa canônica conforme o `README.md`.

**Arquitetura:**
- Extensão não-destrutiva de `UI.desenhar_hud()` em `ui.py` com renderização de sub-módulos `_desenhar_modulo_dash_cyber_glass()`, `_desenhar_slot_arma_cyber_glass()` e `_desenhar_badge_mascote_cyber_glass()`.
- Redesenho completo de `UI.desenhar_vitoria()` em `ui.py`, incorporando selo dimensional de Rank com tipografia arcade, layout em 2 colunas ópticas (herói/vitória à esquerda, estatísticas e recompensa à direita) e botões de ação com botões concêntricos.
- Integração refinada no loop de transição de fase em `main.py` para alimentar todas as métricas detalhadas de `rankings.calcular_rank()` e garantir que as recompensas do `README.md` sejam exibidas com clareza.

**Tech Stack:** Python 3.12, Pygame-ce 2.5+, unittest.
**Restrições Canônicas (`AGENTS.md`):** Resolução lógica 640x360 escalada em inteiros, sem roguelike, dados em `levels/level_XX.py` intocados, recompensas canônicas fiéis à tabela do README, zero caracteres tofu (`★`, `✦`, `◆`, `●`).

---

## Arquivos Afetados

- **Modificação:**
  - `ui.py`: Novos componentes do HUD Cyber-Glass e redesenho da tela de STAGE CLEAR (`desenhar_vitoria`).
  - `main.py`: Ajuste na alimentação de parâmetros de rank e estatísticas da fase para a tela de vitória.
- **Novos Testes:**
  - `tests/test_hud_cyberglass.py`: Testes unitários para a barra de dash, slots de armas e chips de mascotes no HUD.
  - `tests/test_stage_clear_rank.py`: Testes unitários para renderização dos ranks S/A/B/C, bônus No-Damage e cards de recompensa.
- **Testes Existentes a Preservar (100% OK):**
  - `tests/test_vitoria_e_pets.py`
  - `tests/test_expansoes_arcade_fullhd.py`
  - `tests/test_4_melhorias_essenciais.py`

---

### Task 1: HUD Cyber-Glass — Dash Gauge, Slot de Arma e Chip de Mascote

**Arquivos:**
- Modificar: `ui.py`
- Criar teste: `tests/test_hud_cyberglass.py`

**Interfaces e Contratos:**
- `_desenhar_gauge_dash(self, surface: pygame.Surface, player: Any, x: int, y: int, w: int, h: int) -> None`:
  - Se `player.dash_cooldown == 0`: Renderiza barra cheia em ciano neon `(0, 240, 255)` com brilho e texto micro `[DASH]`.
  - Se `player.dash_cooldown > 0`: Renderiza recarga progressiva em azul escuro/âmbar com indicador proporcional.
- `_desenhar_slot_arma_cyber_glass(self, surface: pygame.Surface, player: Any, x: int, y: int) -> None`:
  - Caixa arredondada compacta ($r=4$) com o sprite/ícone da arma ativa (`Fake ID`, `Lâmina do Caos`, `Picareta de Diamante`, `Teia`, `Faca do Michael Myers`) e indicador de cooldown de ataque.
- `_desenhar_badge_mascote_cyber_glass(self, surface: pygame.Surface, player: Any, x: int, y: int) -> None`:
  - Se `player.mascotes` contiver itens, exibe chip translúcido elegante com ícone do pet (`Freddy`, `Tails`, `Woody`, `Mini Dino`) e nome do suporte passivo.

- [ ] **Passo 1.1: Criar teste falhando para os novos elementos do HUD Cyber-Glass**

Criar `tests/test_hud_cyberglass.py`:
```python
import unittest
import pygame
from ui import UI
from config import LARGURA, ALTURA

class PlayerMock:
    def __init__(self):
        self.vida = 100
        self.vida_max = 100
        self.vida_ghost = 100.0
        self.dash_cooldown = 0
        self.dash_cooldown_max = 30
        self.dash_timer = 0
        self.cooldown_ataque = 0
        self.itens = ["Lâmina do Caos"]
        self.mascotes = ["Mascote do Tails"]
        self.fragmentos = 5
        self.x = 320.0
        self.y = 180.0
        self.escudo_ativo = False
        self.boost_vel_timer = 0
        self.perfect_dash_timer = 0

    def obter_tipo_arma(self):
        return "lamina"

class TestHUDCyberGlass(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA), pygame.HIDDEN)

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))
        self.player = PlayerMock()

    def test_hud_renderiza_com_dash_pronto_e_em_cooldown(self):
        """Valida que o HUD renderiza sem erros com dash pronto e em cooldown."""
        self.player.dash_cooldown = 0
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.player.dash_cooldown = 15
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_hud_renderiza_slot_de_arma_e_mascote(self):
        """Valida exibição do slot de arma ativa e chip de mascote no HUD."""
        self.ui.desenhar_hud(self.surface, self.player, id_fase=5, nome_fase="Colina Verdejante")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_hud_sem_mascote_e_sem_arma_especial(self):
        """Valida fallback limpo quando o jogador não possui armas nem mascotes."""
        self.player.itens = []
        self.player.mascotes = []
        self.ui.desenhar_hud(self.surface, self.player, id_fase=1, nome_fase="Zona de Quarentena")
        self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Passo 1.2: Executar o teste unitário**
Executar: `python -m unittest tests/test_hud_cyberglass.py -v`
Verificar o comportamento atual.

- [ ] **Passo 1.3: Implementar os métodos auxiliares e integrar ao `desenhar_hud` em `ui.py`**
- Adicionar calha translúcida de dash logo abaixo da barra de vida na Ilha 1 (`rx=38, ry=29, rw=168, rh=4`).
- Desenhar slot de arma compacta e chip de mascote flutuante ou integrado à margem da Ilha 1.
- Modernizar o acabamento das 3 Ilhas para estética Cyber-Glass com bordas neon e cantos concêntricos ($r=6$, inner $r=4$).
- Garantir 0 caracteres tofu.

- [ ] **Passo 1.4: Re-executar os testes unitários**
Executar: `python -m unittest tests/test_hud_cyberglass.py -v`
Resultado esperado: 100% OK.

---

### Task 2: Tela de Intermissão Arcade & Avaliação de Rank STAGE CLEAR

**Arquivos:**
- Modificar: `ui.py` (`desenhar_vitoria`), `main.py`
- Criar teste: `tests/test_stage_clear_rank.py`

**Interfaces e Contratos:**
- `desenhar_vitoria(self, surface: pygame.Surface, id_fase: int, nome_fase: str, recompensa: dict, recompensa_aplicada: bool = True, dados_rank: dict | None = None, tick: int = 0) -> None`:
  - Banner superior: `[DIMENSÃO XX]` + `STAGE CLEAR!` em tipografia arcade neo-retrô.
  - Selo de Rank Monumental ($64\times64$ ou $48\times48$): Placa com chanfro neon, letra grande [S/A/B/C] estilizada e badge textual (`LENDÁRIO`, `EXCELENTE`, `BOM`, `REGULAR`).
  - Breakdown de Performance:
    - `TEMPO DA RUN`: formatado `MM:SS.ms` comparado com o `PAR TIME`.
    - `DANO SOFRIDO`: destaque para `NO DAMAGE BONUS (+3.000 pts)` em dourado brilhante.
    - `INIMIGOS DERROTADOS`: destaque para `ALL CLEAR (+1.500 pts)` em ciano.
    - `SCORE FINAL`: pontuação formatada com separador de milhar.
  - Card Cyber-Glass de Recompensa Canônica:
    - Apresentação destacada da recompensa canônica da dimensão conforme o `README.md`.
    - Indicação de destino do portal (Fase 5 -> Sala Segura; Fase 11 -> Cena Final).
  - Animação do McLovin Vitorioso com feixe de luz e partículas douradas ao redor.
  - Botões de navegação concêntricos: `[ESPAÇO/ENTER] CONTINUAR JORNADA` e `[ESC] MENU`.

- [ ] **Passo 2.1: Criar teste falhando para a tela de STAGE CLEAR**

Criar `tests/test_stage_clear_rank.py`:
```python
import unittest
import pygame
from ui import UI
from config import LARGURA, ALTURA

class TestStageClearRank(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pygame.init()
        pygame.display.set_mode((LARGURA, ALTURA), pygame.HIDDEN)

    def setUp(self):
        self.ui = UI()
        self.surface = pygame.Surface((LARGURA, ALTURA))

    def test_desenhar_vitoria_ranks_s_a_b_c(self):
        """Valida que a tela de vitória renderiza corretamente para todos os ranks."""
        recompensa = {
            "atributos": {"vida_max": 20, "ataque": 10},
            "itens": ["Lâmina do Caos"],
            "mascotes": ["Mascote do Tails"],
        }
        for rank in ("S", "A", "B", "C"):
            dados_rank = {
                "rank": rank,
                "pontos": 14500 if rank == "S" else 8000,
                "tempo_formatado": "00:28.40",
                "tempo_segundos": 28.4,
                "par_time": 30.0,
                "dano_sofrido": 0 if rank == "S" else 45,
                "no_damage": (rank == "S"),
                "abate_completo": True,
            }
            self.ui.desenhar_vitoria(
                self.surface,
                id_fase=2,
                nome_fase="Reino Nórdico",
                recompensa=recompensa,
                recompensa_aplicada=True,
                dados_rank=dados_rank,
                tick=60,
            )
            self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))

    def test_desenhar_vitoria_fases_especiais_5_e_11(self):
        """Valida mensagens de portal para Safe Room (Fase 5) e Cena Final (Fase 11)."""
        recompensa = {"atributos": {}, "itens": [], "mascotes": []}
        for fase, nome in [(5, "Colina Verdejante"), (11, "Torneio Multiversal")]:
            self.ui.desenhar_vitoria(
                self.surface,
                id_fase=fase,
                nome_fase=nome,
                recompensa=recompensa,
                recompensa_aplicada=True,
                dados_rank={"rank": "S", "pontos": 15000, "tempo_formatado": "00:22.10", "no_damage": True},
                tick=30,
            )
            self.assertEqual(self.surface.get_size(), (LARGURA, ALTURA))
```

- [ ] **Passo 2.2: Implementar redesenho de `desenhar_vitoria` em `ui.py`**
- Substituir o modal antigo por modal amplo $440\times240$ com bordas duplas neon e rebites estilizados.
- Renderizar o selo de Rank arcade proeminente com fundo chanfrado e cores temáticas de prestígio.
- Renderizar coluna de estatísticas e card de recompensas canônicas unificado.
- Atualizar chamadas em `main.py` se necessário para garantir que `dados_rank` contenha todos os campos de pontuação e tempo.

- [ ] **Passo 2.3: Executar a suíte de testes de vitória e ranks**
Executar: `python -m unittest tests/test_stage_clear_rank.py tests/test_vitoria_e_pets.py -v`
Resultado esperado: 100% OK.

---

### Task 3: Verificação Visual In-Game e Regressão Geral

- [ ] **Passo 3.1: Criar script scratch para capturar screenshots in-game**
- Capturar:
  1. `screenshot_hud_cyberglass.png`: HUD em gameplay ativo (com HP, Ghost Bar, Dash carregado, Slot de Arma e Pet).
  2. `screenshot_stage_clear_rank_s.png`: Tela de STAGE CLEAR com Rank S, bônus No-Damage e card de recompensa da Fase 2.
  3. `screenshot_stage_clear_fase_5.png`: Tela de STAGE CLEAR da Fase 5 com portal para a Sala Segura Retrô.

- [ ] **Passo 3.2: Executar todos os testes do repositório (239+ testes)**
Executar: `python -m unittest discover tests -v`
Resultado esperado: 240+ testes passando sem nenhuma regressão.

---

## Critérios de Sucesso

1. **HUD Cyber-Glass:**
   - Dash gauge visível e responsivo com cooldown em tempo real.
   - Slot de arma ativa e chip de mascote exibidos com acabamento de vidro fumê concêntrico.
   - Nenhuma poluição visual ou sobreposição na resolução 640x360.
2. **STAGE CLEAR:**
   - Selo de Rank S/A/B/C com alto impacto visual retrô arcade.
   - Discriminação cristalina de tempo vs par time, dano sofrido e pontuação.
   - Recompensas canônicas 100% fiéis à tabela do `README.md`.
3. **Qualidade de Código:**
   - Zero caracteres tofu (`★`, `✦`, `◆`, `●`).
   - 100% dos testes unitários passando.
   - Verificação visual comprovada via screenshots in-game.
