# PROGRESS.md — Progresso de Desenvolvimento do Multiverso 8-Bit

Este documento registra o avanço linear de implementação das 11 fases de **"McLovin: Multiverso 8-Bit"**, documentando as mecânicas introduzidas, os testes realizados (e o que não foi coberto) e a curva de balanceamento.

---

## 📊 Tabela Geral de Fases e Recompensas

| Fase | Universo | Recompensa Canônica | Mecânica Introduzida | Status |
|:---:|---|---|---|:---:|
| **01** | The Last of Us | ❤️ +20 Vida Máx., +10% Resistência | Motor base, WASD, combate básico | **Concluída** |
| **02** | God of War | ⚔️ +10 Ataque + Lâmina do Caos | Ataque com alcance estendido | **Concluída** |
| **03** | Minecraft | 🛡️ +15% Resistência + Picareta de Diamante | Destruição de obstáculos marcados | **Concluída** |
| **04** | Five Nights at Freddy's | 🐻 Mascote do Freddy | Suporte passivo: disparo à distância | **Concluída** |
| **05** | Sonic | ⚡ +0.5 Vel. + Mascote do Tails | Suporte passivo: bônus de velocidade | **Concluída** |
| **06** | Vingadores | 🕸️ +10 Ataque + Teia do Homem-Aranha | Mobilidade: puxão com teia em âncoras | **Concluída** |
| **07** | Slasher | 🏃 +0.3 Vel. + Faca do Michael Myers | Ataque ágil com cooldown reduzido | **Concluída** |
| **08** | Clube da Luta | 👊 +15 Ataque | Combate intenso corpo a corpo | **Concluída** |
| **09** | Toy Story | ❤️ +30 Vida Máx. + Mascote do Woody | Suporte passivo: regeneração de HP | **Concluída** |
| **10** | Jurassic Park | 🦖 +15% Resistência + Mascote de Dinossauro | Suporte passivo: mordida de curto alcance | **Concluída** |
| **11** | Street Fighter | 🥊 Batalha Final (Restaurar Multiverso) | Chefe Shadow McLovin + Cena Final | **Concluída** |

---

## ⚖️ Curva de Balanceamento e Escala dos Inimigos

- **Resistência do Jogador:**
  - Base: `0%`
  - F1 (+10%): `10%`
  - F3 (+15%): `25%`
  - F10 (+15%): `40%` (Teto fixo respeitado: máximo `60%`)
- **Vida Máxima do Jogador:**
  - Base: `100` -> F1 (+20): `120` -> F9 (+30): `150`
- **Ataque do Jogador:**
  - Base: `15` -> F2 (+10): `25` -> F6 (+10): `35` -> F8 (+15): `50`
- **Escala de Inimigos:**
  - Inimigos básicos iniciam com `20-25 HP`, `0.60-0.70 vel`, `15 dano`.
  - Escalarão gradualmente até `60-80 HP`, `0.90-1.10 vel`, `25-35 dano` nas fases intermediárias e finais, mantendo a curva desafiadora conforme os atributos do jogador sobem.
  - Chefe Final (Fase 11): `250 HP`, `1.15 vel`, `25 dano`.

---

## 📝 Registro Detalhado por Fase

### Fase 01: The Last of Us
- **Mecânica:** Motor base top-down, movimentação WASD com normalização diagonal, ataque com barra de espaço, colisão por eixos contra paredes e infectados, HUD com HP, fase e fragmentos 0/10.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 1`: inicialização headless, carregamento de `level_01.py`, simulação de 30 frames, coleta forçada de fragmento, aplicação exata de recompensa (`+20 vida_max`, `+0.10 resistencia`), restauração de HP para `vida_max` e transição para o estado de vitória.
  - Execução gráfica em janela real a 60 FPS estáveis.
- **O que NÃO foi testado:**
  - Ajuste fino da cadência de spawn manual e percepção visual de dificuldade em partidas prolongadas.

### Fase 02: God of War
- **Mecânica:** Lâmina do Caos concedida como item de recompensa permanente. Ao equipar, a hitbox de ataque expande de 14x14 para 24x24 px e o arco visual ganha efeito e raio de fogo nórdico (20 px).
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 2`: avanço da Fase 1 para Fase 2, carregamento de `level_02.py`, simulação de frames, coleta do fragmento, acúmulo de bônus (`+10 ataque` totalizando 25 de ataque e adição de `Lâmina do Caos` ao inventário).
  - Teste unitário confirmando a expansão da hitbox de 14px para 24px com o item no inventário.
- **O que NÃO foi testado:**
  - Sensação tátil e ritmo do golpe de fogo com controle de teclado em tempo real.

### Fase 03: Minecraft
- **Mecânica:** Picareta de Diamante concedida como recompensa permanente; permite ao jogador quebrar obstáculos/paredes marcadas como destrutíveis (`paredes_destrutiveis` no `LEVEL_DATA`) ao desferir ataques contra eles. Defesa acumulada atinge +25% de redução percentual de dano.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 3`: avanço sequencial da Fase 1 à 3, verificação de `level_03.py`, 30 frames de simulação, coleta de fragmento, bônus de `+0.15 resistencia` (resistência acumulada em 0.25) e adição da `Picareta de Diamante`.
  - Teste unitário confirmando destruição física do bloco destrutível ao ser golpeado com a Picareta de Diamante no inventário.
- **O que NÃO foi testado:**
  - Colisão dos blocos destrutíveis quando atingidos em ângulos extremos ou cantos diagonais.

### Fase 04: Five Nights at Freddy's
- **Mecânica:** Mascote do Freddy concedido como recompensa permanente. O mascote orbita suavemente atrás do jogador e realiza disparos automáticos a cada 90 frames contra o inimigo mais próximo, causando 8 de dano.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 4`: progressão até a fase 4, carregamento de `level_04.py`, 30 frames de simulação, coleta de fragmento e adição de `Mascote do Freddy` na lista de mascotes do jogador.
  - Teste unitário confirmando disparo de projéteis do mascote em direção aos inimigos.
- **O que NÃO foi testado:**
  - Desempenho e comportamento de mira do mascote com 10+ projéteis e múltiplos alvos em tela cheia.

### Fase 05: Sonic
- **Mecânica:** Mascote do Tails concedido junto com bônus de velocidade máxima (+0.5 vel no jogador, totalizando velocidade base 2.0). O Mascote do Tails orbita o jogador com suporte passivo de agilidade.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 5`: progressão encadeada da fase 1 até 5, carregamento de `level_05.py`, 30 frames de simulação, coleta de fragmento, incremento de vel e adição do `Mascote do Tails`.
- **O que NÃO foi testado:**
  - Deslize ou overshoot em curvas estreitas com velocidade aumentada de 2.0 em hardware com taxas variáveis de atualização de tela.

### Fase 06: Vingadores
- **Mecânica:** Teia do Homem-Aranha concedida como item de recompensa permanente (+10 ataque, acumulando 35 de ataque no total). Ao pressionar a tecla `E`, o jogador dispara teia que o puxa rapidamente para o ponto de ancoragem marcado mais próximo (`pontos_teia` no `LEVEL_DATA`) com rastro visual de teia.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 6`: avanço sequencial até a fase 6, carregamento de `level_06.py`, 30 frames de simulação, coleta de fragmento, incremento de ataque para 35 e adição da `Teia do Homem-Aranha` ao inventário.
  - Teste unitário confirmando disparo da teia, cálculo de vetor de impulso e criação do rastro visual.
- **O que NÃO foi testado:**
  - Colisão durante o deslocamento de teia se o jogador estiver em linha com quinas de obstáculos complexos.

### Fase 07: Slasher
- **Mecânica:** Faca do Michael Myers concedida como item (+0.3 vel acumulando 2.3 de velocidade). Ataque com corte acelerado (cooldown de ataque cai para 10 frames), permitindo combos velozes contra assassinos mascarados.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 7`: fluxo ponta a ponta até a fase 7, simulação de 30 frames, coleta de fragmento, verificação do acréscimo de vel e recebimento da Faca no inventário.
  - Teste unitário confirmando cooldown reduzido de ataque (10 frames vs 16 frames padrão).
- **O que NÃO foi testado:**
  - Balanceamento de dificuldade sob ritmo de esquiva rápida em cantos fechados com múltiplos inimigos cercando.

### Fase 08: Clube da Luta
- **Mecânica:** Combate físico puro no porão clandestino. Recompensa canônica de aumento de dano físico (+15 de ataque), elevando o dano base do golpe de McLovin para 50 por acerto.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 8`: progressão sequencial F1->F8, carregamento de `level_08.py`, 30 frames de simulação, coleta de fragmento e incremento de ataque para 50.
- **O que NÃO foi testado:**
  - Tempo médio de combate (TTK) com socos de 50 dano contra inimigos pesados (65 HP) sem uso de armas brancas.

### Fase 09: Toy Story
- **Mecânica:** Mascote do Woody concedido como recompensa permanente junto a +30 de Vida Máxima (elevando HP total para 150). O Mascote do Woody fornece suporte passivo de regeneração de vida (cura periódica de HP).
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 9`: avanço encadeado da fase 1 até a 9, carregamento de `level_09.py`, 30 frames de simulação, coleta de fragmento, verificação do novo teto de 150 HP e adição do `Mascote do Woody`.
- **O que NÃO foi testado:**
  - Eficácia da taxa de cura passiva em combate sustentado contra 5 inimigos simultâneos.

### Fase 10: Jurassic Park
- **Mecânica:** Mascote de Dinossauro concedido como recompensa permanente junto a +0.15 de resistência (atingindo 40% de redução percentual de dano). O Mascote de Dinossauro fornece mordida passiva automática contra inimigos em raio curto (32px), infligindo 12 de dano com recuo.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 10`: percurso integral F1->F10, carregamento de `level_10.py`, 30 frames de simulação, coleta de fragmento, verificação de resistência acumulada em 0.40 e presença dos 4 mascotes ativos.
- **O que NÃO foi testado:**
  - Interação de recuo de mordida do dinossauro contra inimigos que já estejam atordoados pelo golpe de McLovin.

### Fase 11: Street Fighter
- **Mecânica:** Batalha final contra o chefe Shadow McLovin (250 HP, velocidade rápida, visual sombrio com olhos vermelhos e barra de vida de chefe no topo da tela). Ao derrotar o chefe, o jogo avança diretamente para a Cena Final interativa contendo diálogos entre McLovin, Gabriel, Danilo, João e Doutor Estranho, retornando ao Menu Principal ao término.
- **O que foi testado:**
  - `tests/smoke_test.py --max-fase 11`: fluxo completo de ponta a ponta pelas 11 fases em ordem linear.
  - Carregamento de `level_11.py`, combate e simulação de 30 frames, derrota do chefe, transição para o estado `cena_final`.
  - Passagem de todos os diálogos da cena final com `ESPAÇO` e retorno validado ao `ESTADO_MENU`.
- **O que NÃO foi testado:**
  - Padrão de esquiva do jogador contra os golpes rápidos do chefe em cantos da arena durante jogatina em tempo real.



