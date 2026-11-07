# Arquitetura de Gimmicks Interativos Polimórficos para as 10 Fases do Fake-ID

* **Author:** Danilo Fernandes
* **Date:** 2026-11-07

## Overview

O projeto possui uma restrição temporal crítica e inegociável: **zerar todas as 10 fases (+ boss final) ao vivo em aproximadamente 5 minutos** (tempo estrito da apresentação perante a banca examinadora). 

Isso estabelece um orçamento temporal de **25 a 30 segundos por fase**. O sistema de combate e os novos gimmicks interativos polimórficos (`GimmickInterativo`) em `props.py` devem atuar não como distrações lentas, mas como **armas de impacto em massa da arena**. O jogador atrai o grupo de inimigos para o gimmick temático da fase, aciona-o com tiro, golpe ou dash, e limpa hordas inteiras em segundos, garantindo uma demonstração eletrizante, técnica e compatível com o cronômetro da banca.

---

## Orçamento Temporal e Calibração dos 5 Minutos (30s / Fase)

| Métrica | Cenário Tradicional (Inviável) | Cenário Calibrado para Banca (5 Minutos) |
| :--- | :--- | :--- |
| **Duração Total da Run** | 18 a 22 minutos | **~5 minutos cravados (300s)** |
| **Tempo Médio por Fase** | 110 a 130 segundos | **25 a 30 segundos** |
| **Pacing de Inimigos** | Spawns lentos espaçados nas bordas | **Hordas densas e imediatas convergindo para a arena central** |
| **Papel dos Gimmicks** | Efeitos pontuais de suporte | **Multiplicadores de força em área (abates em massa imediatos)** |
| **Transição entre Fases** | Telas de espera / contadores longos | **Portal / transição dinâmica quase instantânea** |

---

## Catálogo de Gimmicks de Alto Impacto para as 10 Fases Canônicas

Cada gimmick é projetado para eliminar ou incapacitar múltiplos inimigos simultaneamente, permitindo que a fase seja superada em 25-30s com maestria visual:

| Fase | Dimensão Canônica | Classe (`props.py`) | Gimmick Interativo de Alta Letalidade | Resolução Rápida na Banca (30s) |
| :---: | :--- | :--- | :--- | :--- |
| **01** | *The Last of Us* | `GimmickEsporosTLOU` | **Bolsas de Esporos Cordyceps** | Golpe/tiro explode em nuvem corrosiva de 65px que dissolve infectados comuns em 2s. |
| **02** | *God of War* | `GimmickRunaMidgard` | **Totem Rúnico de Gelo** | Impacto libera pulso criogênico em toda a arena; inimigos congelados quebram com 1 acerto. |
| **03** | *Minecraft* | `GimmickBlocoTNT` | **Bloco de TNT Empurrável** | Chutado com o dash até o centro do grupo de zumbis/creepers; explosão massiva limpa o grupo. |
| **04** | *FNAF* | `GimmickFliperamaFNAF` | **Gabinete Fazbear em Curto** | Atrai todos os animatrônicos para o arco elétrico central, aplicando choque em cadeia letal. |
| **05** | *Sonic* | `GimmickMolaRetro` | **Mola Vermelha Direcional** | Arremessa McLovin em rotação supersônica invulnerável, atropelando toda a linha de robôs. |
| **06** | *Vingadores* | `GimmickReatorStark` | **Núcleo de Reator Arc** | Pulso repulsor omnidirecional instantâneo que reflete todos os projéteis e joga Chitauris nas paredes. |
| **07** | *Halloween* | `GimmickArmadilhaSlasher` | **Armadilha Mecânica de Urso** | Mandíbula de aço que esmaga o mini-boss/slasher no piso, cortando 50% do tempo de luta. |
| **08** | *Clube da Luta* | `GimmickTamborQuimico` | **Tambor de Lixívia Cáustica** | Derrama poça ácida de reação química que derrete a armadura de todos os lutadores na sala. |
| **09** | *Toy Story* | `GimmickBlocoLego` | **Blocos Lego Fragmentáveis** | Barricada que se despedaça em chuva de estilhaços perfurantes, dizimando brinquedos em tela. |
| **10** | *Jurassic Park* | `GimmickBobinaInGen` | **Cerca de Contenção Raptor** | Alta voltagem contínua; empurrar raptors na cerca causa eletrocussão instantânea. |
| *11* | *Street Fighter* | `GimmickGongoDojo` | **Gongo Sagrado do Dojo** *(Boss)* | Golpe sônico expande onda dourada que aniquila todos os clones do Shadow McLovin de uma só vez. |

---

## Arquitetura Técnica e Engenharia de Software

1. **Polimorfismo Modular em `props.py`:**
   - Classe base `GimmickInterativo(pygame.sprite.Sprite)` com contrato único: `ao_atingir()`, `ao_colidir()` e `atualizar()`.
   - Limpeza de ~180 linhas de `if/elif` procedurais em `main.py`.
2. **Calibração de Ritmo ("Modo Apresentação / Turbo Pacing"):**
   - Transição acelerada pós-abates e balanceamento da vida de inimigos para encaixar no teto de 30s por fase.
3. **Qualidade e Estabilidade:**
   - Zero dependência externa, 60 FPS cravados e expansão da suíte automatizada de testes de 327 para ~345 testes unitários 100% verdes.

---

## Goals vs. Non-Goals

* **In-Scope Goals:**
  - Garantir que a run completa (Fases 1 a 11) termine em **~5 minutos**.
  - Tornar os gimmicks intuitivos e altamente eficientes para limpar grupos em segundos.
  - Implementar arquitetura limpa em `props.py` orientada a objetos com cobertura de testes unitários.

* **Out-of-Scope Non-Goals:**
  - Mecânicas lentas ou com tempo de espera/carregamento prolongado.
  - Menus secundários ou inventários de itens.
