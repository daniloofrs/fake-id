<div align="center">
  <img src="assets/banner_fake_id.png" alt="Fake ID: Multiverse Adventure" width="100%">
  <br><br>
  <img src="assets/ui/fake_id_logo_lockup.png" alt="Logotipo Oficial Fake ID" width="500">
  <br><br>
  <p><strong>McLovin usa uma identidade falsa mágica, rompe o multiverso e atravessa 11 dimensões para voltar para casa.</strong></p>

  [![Release](https://img.shields.io/badge/Release-v1.5.0-blueviolet?logo=github)](https://github.com/daniloofrs/Fake-id/releases)
  [![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue?logo=python&logoColor=white)](https://www.python.org/)
  [![Pygame-CE](https://img.shields.io/badge/Pygame--CE-2.5.8-green?logo=pygame&logoColor=white)](https://pyga.me/)
  [![Plataforma](https://img.shields.io/badge/Plataforma-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](https://github.com/daniloofrs/Fake-id)
  [![Build Standalone](https://img.shields.io/badge/Windows-Standalone%20EXE-orange)](https://github.com/daniloofrs/Fake-id/releases)
  [![CI](https://img.shields.io/badge/CI-Passing-brightgreen?logo=githubactions&logoColor=white)](https://github.com/daniloofrs/Fake-id/actions)
  [![Test Suite](https://img.shields.io/badge/Tests-304%20Passing-brightgreen)](tests/)
  [![Licença MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-purple.svg)](LICENSE)
</div>

---

## Início Rápido

Você pode jogar imediatamente sem precisar configurar ferramentas manualmente:

### 1. Executável Standalone para Windows (Recomendado)
Não requer instalação de Python:
- Baixe o pacote na [Página de Releases](https://github.com/daniloofrs/Fake-id/releases).
- Descompacte o arquivo ZIP e execute `FakeID.exe`.

### 2. Modo Rápido via Script (Windows com Python)
- Clone ou baixe o repositório.
- Dê dois cliques no arquivo `jogar.bat`. O script detecta o Python no computador, cria o ambiente virtual, instala as dependências e inicia o jogo.

### 3. Execução Manual via Terminal (Linux, macOS ou Windows)
```bash
# Clone o repositório
git clone https://github.com/daniloofrs/Fake-id.git
cd Fake-id

# Crie e ative o ambiente virtual
python -m venv .venv
# No Windows: .venv\Scripts\activate
# No Linux ou macOS: source .venv/bin/activate

# Instale os requisitos e jogue
pip install -r requirements.txt
python main.py
```

---

## Sobre o jogo

Fake ID é um jogo de ação top-down em pixel art 2D com progressão linear por 11 fases fixas, desenvolvido como projeto acadêmico nos cursos de Ciência da Computação e Game Design.

A trama acompanha McLovin (Fogell), personagem de *Superbad*. Ao tentar criar uma carteira de identidade falsa do Havaí, ele inclui dados exagerados afirmando ser um feiticeiro interdimensional residente na Terra-616. O artefato chama a atenção do Doutor Estranho, que tenta desfazer o feitiço e acidentalmente rasga o tecido dimensional.

Para fechar os portais e retornar para casa, McLovin precisa percorrer 11 dimensões inspiradas em clássicos dos games e do cinema, derrotar os inimigos de cada arena, juntar os 10 fragmentos dimensionais e vencer o Shadow McLovin no confronto final.

---

## Recursos e Destaques

- **11 Dimensões Temáticas:** Fases baseadas em The Last of Us, God of War, Minecraft, FNAF, Sonic, Vingadores, Slasher, Clube da Luta, Toy Story, Jurassic Park e Street Fighter.
- **Combate com Feedback Tátil:** Deformação elástica procedural (squash e stretch), recuo de impacto (knockback), esquiva com quadros de invulnerabilidade e números de dano balísticos.
- **Arsenal Mítico Interativo:** Empunhe a Lâmina do Caos, quebre paredes com a Picareta de Diamante e use a Teia do Homem-Aranha para locomoção tática.
- **Mascotes de Suporte Autônomos:** Desbloqueie Freddy, Tails, Woody e Mini Dino para disparos automáticos de cobertura.
- **Acessibilidade Completa:** Modos dedicados para daltônicos (Deuteranopia, Protanopia e Tritanopia), Assist Mode com redução de dano (25% ou 50%), suporte a vibração no gamepad e alternância de screenshake.
- **Áudio e Clima Dinâmico:** Mixer independente para música, efeitos e volume geral, além de 11 atmosferas climáticas com partículas rodando a 60 FPS.

---

## Regras de design e especificações técnicas

O projeto adota regras de desenvolvimento canônicas:

- **Identidade visual e branding oficial:** Logotipo vetorial retro-arcade com combinação do Dourado Havaiano (`#FFC000`) e Ciano Multiversal (`#00E5FF`), com proporções escaláveis para ícones (`assets/ui/fake_id.ico`) e telas de alta definição.
- **Resolução lógica fixa:** 640x360 pixels (proporção 16:9), escalada em múltiplos inteiros (3x = 1920x1080) na janela para manter nitidez pixel-perfect e visão ampla da arena.
- **Progressão linear determinística:** 11 fases fixas em ordem estrita. O jogo não é roguelike: não há permadeath nem geração procedural de mapas.
- **Separação estrita entre dados e lógica:** Cada fase é representada por um arquivo declarativo em `levels/level_XX.py` contendo apenas dados (cenário, lista de inimigos, ondas de spawn, perigos e recompensas), sem regras de execução no arquivo de dados.
- **Taxa de quadros e animação:** Game loop calibrado a 60 FPS com delta-time, animações procedurais e partículas dinâmicas em todas as fases.

<div align="center">
  <table>
    <tr>
      <td align="center" width="60%">
        <img src="assets/ui/fake_id_logo_lockup.png" alt="Logotipo Oficial Fake ID (Lockup)" width="380"><br>
        <sub><strong>Logotipo Oficial (Lockup Horizontal)</strong><br>Dourado Havaiano (<code>#FFC000</code>) e Ciano Multiversal (<code>#00E5FF</code>)</sub>
      </td>
      <td align="center" width="40%">
        <img src="assets/ui/fake_id_symbol.png" alt="Símbolo Monograma F•ID" width="130"><br>
        <sub><strong>Símbolo Monograma F•ID</strong><br>Ícone do executável, barra de tarefas e favicons</sub>
      </td>
    </tr>
  </table>
</div>

---

## Dimensões e recompensas

A progressão do jogo é linear, com recompensas permanentes concedidas ao fim de cada fase:

| Fase | Dimensão | Universo Inspirador | Perigo Principal | Recompensa Canônica Permanente |
| :---: | :--- | :--- | :--- | :--- |
| **01** | Zona de Quarentena | The Last of Us | Esporos fúngicos e corredores | ❤️ +20 Vida Máxima e +10% Resistência |
| **02** | Reino Nórdico | God of War | Guerreiros Draugr com machados | ⚔️ +10 Ataque & **Lâmina do Caos** |
| **03** | Mina Cúbica | Minecraft | Creepers instáveis explosivos | 🛡️ +15% Defesa & **Picareta de Diamante** |
| **04** | Pizzaria Abandonada | Five Nights at Freddy's | Animatrônicos em emboscada | 🐻 **Mascote do Freddy** (Laser sonoro) |
| **05** | Colina Verdejante | Sonic the Hedgehog | Badniks e molas de impulso | ⚡ +0.5 Vel. Máxima & **Mascote do Tails** |
| **06** | Batalha de Wakanda | Vingadores | Tropas alienígenas Chitauri | 🕸️ **Teia do Homem-Aranha** & +10 Ataque |
| **07** | Acampamento Sangrento | Slasher Retrô | Assassino da máscara de hóquei | 🏃 +0.3 Vel. & **Faca do Michael Myers** |
| **08** | Porão Subterrâneo | Clube da Luta | Pugilistas brutos na porrada | 👊 +15 Dano Físico |
| **09** | Quarto dos Brinquedos | Toy Story | Soldados de plástico militares | ❤️ +30 Vida Máxima & **Mascote do Woody** |
| **10** | Parque dos Dinossauros | Jurassic Park | Velociraptors em bando veloz | 🦖 +15% Resistência & **Mascote Mini Dino** |
| **11** | Torneio Multiversal | Street Fighter | Shadow McLovin & Hadoukens | 🏆 **Cena Final dos Criadores & Créditos** |

---

## Mecânicas de combate e exploração

### Combate e movimentação
- **Ataque direcional:** Desferido na direção do olhar com recuo (knockback). A área de acerto (hitbox) é de 20x20px e sobe para 28x28px com a Lâmina do Caos.
- **Esquiva (dash):** Impulso rápido acionado por `Espaço` ou gatilho do controle, com quadros de invulnerabilidade e recarga visível na interface.
- **Ondas de inimigos:** 15 oponentes por dimensão chegam em levas através de portais dimensionais animados, surgindo fora do alcance das paredes.
- **Feedback de impacto:** Números de dano balísticos, avisos de acerto crítico e partículas temáticas na derrota de cada tipo de inimigo (esporos, gelo, fagulhas elétricas, redstone, plasma cósmico, sangue e confetes).
- **Confronto final (fase 11):** Batalha contra o Shadow McLovin com Hadoukens dimensionais, investidas e barra inferior de chefe. A vitória dispara sequência com congelamento de tela, falha visual revelando o Fogell original e o Fake ID dourado no chão.

### Armas coletáveis
- **Lâmina do Caos (fase 2):** Eleva o dano base de 10 para 20 e produz faíscas a cada golpe.
- **Picareta de Diamante (fase 3):** Permite quebrar blocos e paredes rachadas do cenário.
- **Teia do Homem-Aranha (fase 6):** Acionada pela tecla `E` ou botão `B` do controle para puxar o personagem até pontos de fixação.
- **Faca do Michael Myers (fase 7):** Acelera a cadência de golpes, reduzindo o tempo de espera entre ataques de 22 para 10 quadros.

### Mascotes de suporte passivo
Os mascotes desbloqueados acompanham o jogador e atacam de forma autônoma:
- **Freddy (fase 4):** Dispara micro-lasers sonoros à distância.
- **Tails (fase 5):** Solta esferas de energia cinética contra ameaças.
- **Woody (fase 9):** Oferece cobertura com tiros de precisão.
- **Mini Dino (fase 10):** Corre perto do jogador e cospe projéteis repetidos.

### Consumíveis e destruição de props
- **Cerveja:** Restaura 25 pontos de vida.
- **Energético:** Concede 30% a mais de velocidade por 5 segundos, indicado por `[+VEL]` no topo da tela.
- **Distintivo havaiano:** Absorve o próximo dano sofrido sem perda de vida, indicado por `[ESC]`.
- **Objetos destrutíveis:** Caixas, urnas e barris liberam lanches de cura (+8 a +12 HP) ou pontos.

### Clima dinâmico
Todas as 11 fases têm partículas climáticas rodando a 60 FPS:
- *Fase 1:* Esporos flutuantes e névoa tóxica.
- *Fase 2:* Nevasca nórdica.
- *Fase 3:* Poeira de blocos e partículas de redstone.
- *Fase 4:* Estática e ruído de monitor de segurança.
- *Fase 5:* Linhas de vento em alta velocidade.
- *Fase 6:* Poeira cósmica violeta.
- *Fase 7:* Chuva noturna com relâmpagos.
- *Fase 8:* Fumaça densa de porão.
- *Fase 9:* Confetes coloridos caindo pela tela.
- *Fase 10:* Chuva tropical intensa.
- *Fase 11:* Brasas e distorções cósmicas.

---

## Modos de jogo e menus

<div align="center">
  <img src="assets/menu_abertura.png" alt="Tela de Menu Oficial do Fake ID" width="90%">
  <p><em>Tela de abertura oficial: logotipo vetorial, campo estelar com parallax e carteira holográfica do Havaí.</em></p>
</div>

O menu inicial oferece acesso aos seguintes recursos:

1. **Nova Campanha:** Inicia a história pela introdução em 4 quadros.
2. **Continuar:** Carrega o progresso salvo em `save.json`.
3. **Seleção de Fases:** Permite rejogar qualquer dimensão já desbloqueada.
4. **Códice Multiversal:** Enciclopédia com fichas de inimigos, história das dimensões, armas e mascotes.
5. **Galeria de Conquistas:** 8 objetivos secundários com avisos na tela ao serem alcançados.
6. **Sala de Som e Museu:** Reprodutor de faixas sonoras com visualizador gráfico animado e galeria de estátuas com curiosidades.
7. **Placar Arcade:** Quadro de pontuações e recordes de tempo por fase com registro clássico de 3 iniciais.
8. **Configurações e Acessibilidade:** Volumes independentes (Geral, Música e Efeitos), modos para daltônicos (Deuteranopia, Protanopia e Tritanopia), Assist Mode (redução de dano em 25% ou 50%), seleção de idioma (Português/Inglês) e opções para alternar tremor de tela e vibração no controle.
9. **Sala Segura (Capítulo 5.5):** Refúgio entre as fases 5 e 6 com máquina de escrever para salvar o jogo, café reconfortante (+15 HP) e conversas com o Doutor Estranho.
10. **Rádio Comunicador (Codec):** Transmissões de áudio durante as fases entre McLovin, Doutor Estranho e alertas da equipe de desenvolvimento.

---

## Controles

O jogo suporta teclado e controles USB ou Bluetooth (Xbox, PlayStation, 8BitDo e genéricos):

| Ação | Teclado | Controle (Xbox / PlayStation) |
| :--- | :--- | :--- |
| Mover McLovin | `W`, `A`, `S`, `D` ou Setas | Analógico esquerdo / Direcional |
| Golpear / Atacar | `Espaço` ou `J` | Botão `A` / `X` (Sul) |
| Esquiva (Dash) | `Shift` ou `K` | Gatilho `RT` / `R2` ou Botão `X` / `Quadrado` |
| Usar Teia de Aranha | `E` (Fase 6+) | Botão `B` / `Círculo` (Leste) |
| Pausar Jogo | `Esc` ou `P` | Botão `Start` / `Menu` |
| Navegar Menus | `W` / `S` ou Setas | Direcional vertical |
| Confirmar / Avançar Diálogo | `Enter` ou `Espaço` | Botão `A` / `X` (Sul) |
| Voltar / Cancelar | `Esc` | Botão `B` / `Círculo` (Leste) |
| Alternar Abas (Códice/Config) | `Q` e `E` | Botões de ombro `LB` e `RB` (L1 / R1) |
| Alternar Tela Cheia | `F11` | - |

---

## Arquitetura modular e estrutura de arquivos

O código-fonte é estruturado em módulos com separação de responsabilidades:

```text
Fake-id/
├── main.py              # Ponto de entrada, loop principal a 60 FPS e máquina de estados
├── player.py            # Controle do McLovin, física, esquiva, combate e inventário
├── enemy.py             # IA de perseguição vetorial, projéteis e comportamentos de chefe
├── mascote.py           # Sistema de mascotes de suporte com disparo autônomo
├── recursos.py          # Gerenciamento e cache centralizado de imagens, fontes e áudios
├── audio.py             # Mixer de canais de áudio, reprodução de BGM e efeitos sonoros
├── animacao.py          # Animações procedurais (squash and stretch) e quadros de sprite
├── efeitos.py           # Sistema de partículas, números de dano flutuantes e hit flash
├── clima.py             # Geradores de efeitos climáticos específicos para cada fase
├── props.py             # Elementos destrutíveis de cenário e drops de itens
├── ui.py                # Telas de menu, HUD de vida e itens, caixas de diálogo e transições
├── save.py              # Persistência atômica e sanitização de dados no save.json
├── codice.py            # Enciclopédia interativa (bestiário, lore das dimensões e arsenal)
├── conquistas.py        # Sistema de 8 conquistas desbloqueáveis e notificações em tela
├── rankings.py          # Quadro de recordes de pontuação e tempo por fase estilo arcade
├── codec.py             # Transmissões de rádio com diálogos narrativos durante o jogo
├── idiomas.py           # Suporte bilíngue completo (Português e Inglês)
├── build.py             # Script de compilação automatizada com PyInstaller
├── levels/              # Arquivos de dados puros das fases (level_01.py a level_11.py)
├── assets/              # Sprites, sons, nova identidade visual oficial (logo, ícones .ico)
└── tests/               # 304 testes automatizados cobrindo combate, IA de chefes e progressão
```

---

## Testes automatizados e QA

O projeto conta com 304 testes automatizados cobrindo combate, IA dos Campeões Alfa, cálculo de dano, integridade atômica de saves, transições de cena e conformidade das fases:

```bash
# Executa todos os 304 testes unitários
python -m unittest discover -s tests -p "test_*.py"

# Executa o teste de ponta a ponta nas 11 fases
python tests/smoke_test.py --max-fase 11
```

---

## Compilação do executável (Build Standalone)

O script [build.py](build.py) empacota o jogo com o PyInstaller, incluindo a resolução de caminhos (`sys._MEIPASS`) e as importações das 11 fases:

```bash
# Instala o PyInstaller
pip install pyinstaller

# Compila o executável na pasta distribuível 'dist/FakeID/'
python build.py --executar --onedir

# Ou gera um executável único consolidado
python build.py --executar
```

O binário final fica na pasta `dist/` e pode ser executado no Windows sem necessidade de Python instalado.

---

## Como Contribuir

Contribuições são bem-vindas. Para reportar bugs, sugerir melhorias ou colaborar com código:

1. Consulte o [Guia de Contribuição](CONTRIBUTING.md) para detalhes de configuração e padrões de código.
2. Confira as [Good First Issues](https://github.com/daniloofrs/Fake-id/issues?q=is%3Aissue+is%3Aopen+label%3A%22good+first+issue%22) para começar.
3. Utilize os [Modelos de Issue](.github/ISSUE_TEMPLATE/) ao abrir relatos de falhas ou sugestões.

---

## Equipe de desenvolvimento

Projeto acadêmico desenvolvido por:

- Danilo Marques
- Gabriel Costa
- João Marcelo

---

## Licença e aviso legal

Distribuído sob a licença MIT. Consulte o arquivo [LICENSE](LICENSE) para mais detalhes.

Este é um projeto acadêmico de cunho experimental e educacional, sem fins lucrativos ou comerciais. O jogo faz homenagens a obras da cultura pop, jogos retrô e cinema para estudo de arquitetura de software, computação gráfica 2D e game design.
