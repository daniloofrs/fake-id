# SCHEMA.md — Especificação e Schema de Fases (`LEVEL_DATA`)

Este documento define a especificação canônica e formal para todos os arquivos de fases (`levels/level_01.py` até `levels/level_11.py`) do jogo **"McLovin: Multiverso 8-Bit"**.

---

## 1. Princípios de Design

1. **Separação Estrita de Dados e Lógica:** Arquivos de fases são **puramente declarativos**. Eles exportam um único dicionário chamado `LEVEL_DATA`. Não deve haver importações de pygame, funções de controle, classes ou execução de código dentro de nenhum arquivo de fase.
2. **Resolução Lógica Fixa:** O sistema de coordenadas opera estritamente na resolução interna de **320 x 180** pixels (proporção 16:9). Todos os retângulos, coordenadas de spawn, inimigos e objetivos devem respeitar esses limites.
3. **Progressão Linear Fixa:** As fases são executadas em sequência estrita (01 a 11), sem geração procedural ou ramificações aleatórias.
4. **Acúmulo de Recompensas:** Conforme definido no `README.md`, cada fase concluída concede fragmentos dimensionais e recompensas permanentes (atributos, itens ou mascotes).

---

## 2. Estrutura Raiz do Dicionário `LEVEL_DATA`

| Campo | Tipo | Obrigatório | Descrição / Propósito |
| :--- | :--- | :---: | :--- |
| `id` | `int` | Sim | Identificador numérico da fase (de `1` a `11`). |
| `nome` | `str` | Sim | Nome temático do universo da fase (ex: `"The Last of Us"`). |
| `background_color` | `tuple[int, int, int]` | Sim | Cor de fundo em formato RGB (0-255) usada na tela 8-bit. |
| `background_image` | `str` | Não | Caminho relativo da imagem de fundo (ex: `"assets/fases/FASE-1-TLOU.jpg"`). É ajustada para 320x180 cortando o centro. Se faltar, usa `background_color`. |
| `paredes` | `list[tuple[int, int, int, int]]` | Sim | Lista de tuplas `(x, y, w, h)` definindo caixas de colisão sólida (bordas da tela e obstáculos). |
| `spawn_jogador` | `tuple[int, int]` | Sim | Posição inicial `(x, y)` do centro do jogador na fase. |
| `objetivo` | `dict` | Sim | Dados do objetivo/fragmento necessário para concluir a fase. |
| `inimigos` | `list[dict]` | Sim | Lista contendo a configuração inicial de cada inimigo presente na fase. |
| `recompensa` | `dict` | Sim | Estrutura de bônus concedidos ao jogador após a coleta do fragmento. |

---

## 3. Especificação Detalhada dos Campos

### 3.1 `paredes`
Lista de retângulos `(x, y, largura, altura)` em pixels.
- **Bordas Obrigatórias:** Para impedir que o jogador e inimigos saiam do campo de visão 320x180, recomenda-se incluir as 4 paredes periféricas:
  * Borda superior: `(0, 0, 320, 16)` — 16px para cobrir a faixa do HUD (a área jogável começa em y=16)
  * Borda inferior: `(0, 172, 320, 8)`
  * Borda esquerda: `(0, 0, 8, 180)`
  * Borda direita: `(312, 0, 8, 180)`
- **Obstáculos Internos:** Barricadas, mesas, blocos ou rochas temáticas do universo. Devem permitir rotas navegáveis entre o ponto de spawn e o objetivo.

### 3.2 `spawn_jogador`
Tupla `(x, y)` indicando a coordenada central inicial do jogador.
- Não deve sobrepor nenhuma das `paredes`.
- Deve manter distância segura do ponto de spawn dos inimigos.

### 3.3 `objetivo`
Dicionário contendo as propriedades do fragmento dimensional:

| Subcampo | Tipo | Obrigatório | Descrição |
| :--- | :--- | :---: | :--- |
| `tipo` | `str` | Sim | Identificador do tipo de objetivo (ex: `"coletar_fragmento"`). |
| `x` | `int` | Sim | Coordenada X do canto superior esquerdo ou centro do fragmento. |
| `y` | `int` | Sim | Coordenada Y do canto superior esquerdo ou centro do fragmento. |
| `largura` | `int` | Sim | Largura em pixels (padrão: `10`). |
| `altura` | `int` | Sim | Altura em pixels (padrão: `10`). |
| `cor` | `tuple[int, int, int]` | Sim | Cor RGB de renderização (ex: `(0, 230, 255)` para ciano dimensional). |
| `nome` | `str` | Sim | Nome descritivo da relíquia (ex: `"Fragmento Dimensional 1"`). |

### 3.4 `inimigos`
Lista de dicionários, onde cada item define um inimigo:

| Subcampo | Tipo | Obrigatório | Descrição |
| :--- | :--- | :---: | :--- |
| `tipo` | `str` | Sim | Identificador do tipo (ex: `"infectado"`, `"creeper"`, `"animatronico"`, `"shadow_mclovin"`). |
| `x` | `float` ou `int` | Sim | Posição X inicial. |
| `y` | `float` ou `int` | Sim | Posição Y inicial. |
| `vida` | `int` | Sim | Quantidade de pontos de vida iniciais (HP). |
| `vel` | `float` | Sim | Velocidade de perseguição em pixels por frame (ex: `0.60` a `1.50`). |
| `dano` | `int` | Sim | Dano bruto desferido contra o jogador ao colidir. |
| `sprite` | `str` | Não | Caminho relativo do PNG do inimigo (ex: `"assets/Personagens/Infectado - Fase 1.png"`). Se faltar ou não existir, é desenhado um placeholder retangular. |

### 3.5 `recompensa`
Dicionário concedido permanentemente ao `Player` ao recuperar o fragmento:

| Subcampo | Tipo | Obrigatório | Descrição |
| :--- | :--- | :---: | :--- |
| `atributos` | `dict[str, Any]` | Sim | Dicionário de melhorias cumulativas nos atributos base. |
| `itens` | `list[str]` | Sim | Lista de strings com os nomes dos itens especiais desbloqueados. |
| `mascotes` | `list[str]` | Sim | Lista de strings com os nomes dos mascotes adquiridos. |

#### Atributos Suportados em `recompensa["atributos"]`:
- `vida_max` (`int`): Aumento na vida máxima do jogador (ex: `20`).
- `resistencia` (`float`): Adição na redução percentual de dano (ex: `0.10` para +10%). Nota: O teto máximo de resistência no jogador é `0.60` (60%).
- `ataque` (`int`): Aumento no dano de ataque do jogador (ex: `5`).
- `vel` (`float`): Aumento na velocidade de locomoção (ex: `0.3`).

### 3.6 `hazards` (Opcional)
Lista de dicionários declarativos representando perigos interativos de cenário:
- `tipo` (`str`): Identificador temático (ex: `"esporos"`, `"fogo"`, `"lava"`, `"eletricidade"`, `"mola"`, `"armadilha"`).
- `x`, `y` (`int`): Coordenadas em pixels.
- `largura`, `altura` (`int`): Dimensões do obstáculo interativo.
- `dano` (`int`): Dano aplicado ao jogador ao entrar na área (ou 0 se for elemento mecânico como mola).
- `efeito` (`str`): `"dano_imediato"`, `"dano_continuo"` ou `"impulso"`.
- `cor` (`tuple[int, int, int]`): Cor 8-bit usada na renderização.

---

## 4. Tabela Canônica de Recompensas por Fase

Conforme especificado no `README.md`, as recompensas de cada fase são pré-determinadas:

| Fase | Universo | Recompensa Canônica | Atributos / Itens / Mascotes Mapeados |
| :---: | :--- | :--- | :--- |
| **01** | The Last of Us | Vida e resistência | `{"atributos": {"vida_max": 20, "resistencia": 0.10}, "itens": [], "mascotes": []}` |
| **02** | God of War | Ataque + Lâmina do Caos | `{"atributos": {"ataque": 10}, "itens": ["Lâmina do Caos"], "mascotes": []}` |
| **03** | Minecraft | Defesa + Picareta de Diamante | `{"atributos": {"resistencia": 0.15}, "itens": ["Picareta de Diamante"], "mascotes": []}` |
| **04** | Five Nights at Freddy's | Mascote do Freddy | `{"atributos": {}, "itens": [], "mascotes": ["Mascote do Freddy"]}` |
| **05** | Sonic | Vel. máxima + Mascote do Tails | `{"atributos": {"vel": 0.5}, "itens": [], "mascotes": ["Mascote do Tails"]}` |
| **06** | Vingadores | Teia do Homem-Aranha + Força | `{"atributos": {"ataque": 10}, "itens": ["Teia do Homem-Aranha"], "mascotes": []}` |
| **07** | Slasher | Esquiva + Faca do Michael Myers | `{"atributos": {"vel": 0.3}, "itens": ["Faca do Michael Myers"], "mascotes": []}` |
| **08** | Clube da Luta | Dano físico | `{"atributos": {"ataque": 15}, "itens": [], "mascotes": []}` |
| **09** | Toy Story | Vida máxima + Mascote do Woody | `{"atributos": {"vida_max": 30}, "itens": [], "mascotes": ["Mascote do Woody"]}` |
| **10** | Jurassic Park | Resistência + Mascote de Dinossauro | `{"atributos": {"resistencia": 0.15}, "itens": [], "mascotes": ["Mascote de Dinossauro"]}` |
| **11** | Street Fighter | Batalha Final (Restaurar Multiverso) | `{"atributos": {}, "itens": [], "mascotes": []}` |

---

## 5. Exemplo Completo em Python

> A fonte da verdade é sempre o próprio arquivo `levels/level_01.py`. O exemplo abaixo é resumido
> (2 inimigos em vez de 5) para mostrar todos os campos, obrigatórios e opcionais.

```python
"""
Fase 1: The Last of Us
Arquivo de dados puro (sem lógica de jogo) conforme levels/SCHEMA.md.
"""

LEVEL_DATA = {
    "id": 1,
    "nome": "The Last of Us",
    "background_color": (32, 38, 30),
    "background_image": "assets/fases/FASE-1-TLOU.jpg",     # opcional
    "paredes": [
        (0, 0, 320, 16),      # Borda superior (cobre a faixa do HUD)
        (0, 172, 320, 8),     # Borda inferior
        (0, 0, 8, 180),       # Borda esquerda
        (312, 0, 8, 180),     # Borda direita
        (80, 40, 24, 60),     # Obstáculo
    ],
    "spawn_jogador": (40, 90),
    "objetivo": {
        "tipo": "coletar_fragmento",
        "x": 280, "y": 90, "largura": 10, "altura": 10,
        "cor": (0, 230, 255),
        "nome": "Fragmento Dimensional 1",
    },
    "inimigos": [
        {"tipo": "infectado", "x": 140, "y": 45, "vida": 20, "vel": 0.65, "dano": 15,
         "sprite": "assets/Personagens/Infectado - Fase 1.png"},          # sprite opcional
        {"tipo": "infectado", "x": 190, "y": 145, "vida": 20, "vel": 0.60, "dano": 15},
    ],
    "recompensa": {
        "atributos": {"vida_max": 20, "resistencia": 0.10},
        "itens": [],
        "mascotes": [],
    },
}
```

---

## 6. Equivalência em Formato JSON

Tuplas viram listas; o restante é idêntico.

```json
{
  "id": 1,
  "nome": "The Last of Us",
  "background_color": [32, 38, 30],
  "background_image": "assets/fases/FASE-1-TLOU.jpg",
  "paredes": [[0, 0, 320, 16], [0, 172, 320, 8], [0, 0, 8, 180], [312, 0, 8, 180], [80, 40, 24, 60]],
  "spawn_jogador": [40, 90],
  "objetivo": {"tipo": "coletar_fragmento", "x": 280, "y": 90, "largura": 10, "altura": 10,
               "cor": [0, 230, 255], "nome": "Fragmento Dimensional 1"},
  "inimigos": [
    {"tipo": "infectado", "x": 140, "y": 45, "vida": 20, "vel": 0.65, "dano": 15,
     "sprite": "assets/Personagens/Infectado - Fase 1.png"},
    {"tipo": "infectado", "x": 190, "y": 145, "vida": 20, "vel": 0.6, "dano": 15}
  ],
  "recompensa": {"atributos": {"vida_max": 20, "resistencia": 0.1}, "itens": [], "mascotes": []}
}
```

---

## 7. Checklist de Validação para Novas Fases

Ao criar `levels/level_XX.py`:
- [ ] O arquivo exporta `LEVEL_DATA` como `dict` de primeira linha?
- [ ] `id` corresponde ao número sequencial da fase (1 a 11)?
- [ ] As paredes cobrem os limites `(320 x 180)`?
- [ ] O spawn do jogador não colide com nenhuma parede?
- [ ] O objetivo está em coordenadas navegáveis e possui as dimensões corretas?
- [ ] Todos os inimigos possuem `tipo`, `x`, `y`, `vida`, `vel` e `dano` numéricos válidos?
- [ ] As recompensas correspondem com fidelidade à tabela do `README.md`?
- [ ] Não há nenhum `import pygame` ou lógica de execução no arquivo?
