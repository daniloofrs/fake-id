<div align="center">
  <img src="assets/banner_fake_id.png" alt="Fake ID" width="100%">

  # 🎮 Fake ID

  > **Um simples documento falso. Um multiverso destruído. Onze fases para voltar para casa.**

  [![Release](https://img.shields.io/badge/Release-v1.5.0-blueviolet?logo=github)](https://github.com/daniloofrs/Fake-id/releases)
  [![Python](https://img.shields.io/badge/Python-3.11%20%7C%203.12-blue?logo=python&logoColor=white)](https://www.python.org/)
  [![Pygame-CE](https://img.shields.io/badge/Pygame--CE-2.5.8-green?logo=pygame&logoColor=white)](https://pyga.me/)
  [![Build Standalone](https://img.shields.io/badge/Windows-Standalone%20EXE-orange)](https://github.com/daniloofrs/Fake-id/releases)
  [![Test Suite](https://img.shields.io/badge/Tests-222%20Passing-brightgreen)](tests/)
</div>

---

## 📖 Sobre o Jogo

**Fake ID** é um jogo de ação e aventura **top-down 2D em pixel art 8-bit retrô**, com **progressão linear por fases canônicas fixas**, desenvolvido como projeto acadêmico de Ciência da Computação / Game Design.

O jogo acompanha **McLovin (Fogell)**, clássico personagem de *Superbad*, em uma odisseia dimensional através de universos icônicos de jogos e filmes da cultura pop.

Tudo começa quando McLovin resolve criar uma identidade falsa do Havaí um pouco mais elaborada do que deveria. No documento, ele afirma categoricamente ser um **doutor e mago especializado em feitiçaria e viagens interdimensionais**, declarando domicílio cósmico no universo **Terra-616**.

O documento mágico acaba interceptado pelo verdadeiro **Doutor Estranho**. Ao tentar revogar o documento falso usando encantamentos místicos, o Doutor Estranho causa uma fissura catastrófica no tecido do multiverso.

Para fechar as fendas e conseguir voltar para casa, McLovin precisa atravessar **11 dimensões**, derrotar hordas de inimigos, coletar os 10 fragmentos dimensionais e triunfar no torneio cósmico final contra sua própria versão sombria: o temível **Shadow McLovin**.

---

## 🕹️ Características & Mecânicas Principais

### 🎨 Pixel Art e Sprites Autênticos (100% das 11 Fases)
- **Elenco Completo de Personagens**: Todas as 11 dimensões contam com sprites dedicados com silhueta e contorno retrô 8-bit:
  - *Infectado TLOU*, *Draugr Nórdico*, *Creeper Cúbico*, *Animatrônico Freddy*, *Badnik Moto Bug*, *Guerreiro Chitauri*, *Slasher Mascarado*, *Lutador Clandestino*, *Soldadinho de Plástico*, *Velociraptor Voraz* e o próprio *Shadow McLovin* com olhos rubros e casaco de couro sombrio.
- **Animações Procedurais de Squash & Stretch**: Deformação elástica no passo, corrida, ataque com espada/punhos e impacto de dano com silhueta translúcida (hit flash).

### ⚔️ Combate e Movimento Fluido
- **Ataque Direcional com Squash & Stretch**: Golpe dinâmico na direção do olhar com arco visual pixel-art, impacto com recuo (knockback) e hitbox aprimorada (`20x20px` base e `28x28px` com a Lâmina do Caos).
- **Esquiva Rápida (Dash)**: Mecânica de impulso tático (`ESPAÇO` / `Gatilho`) com quadros de invulnerabilidade (I-frames), rastro de sombras e cooldown visual.
- **Spawn Progressivo em Ondas**: Os 15 inimigos de cada dimensão invadem a arena em levas através de **portais dimensionais animados** com efeito sonoro de fenda e inteligência de posicionamento livre de paredes.
- **Game Feel & Feedback de Combate**: Números de dano com arco balístico parabólico, faíscas dinâmicas, números em destaque para golpes críticos e partículas temáticas exclusivas de dissipação para cada inimigo (esporos fúngicos, gelo nórdico, fagulhas elétricas, faíscas de redstone, plasma cósmico, sangue de slasher e confetes).
- **Combate de Chefe Épico & K.O. Cinematográfico (Fase 11)**: Enfrente o Shadow McLovin com Hadoukens dimensionais, investidas ágeis e barra inferior estilo Street Fighter. Ao levar o golpe fatal, o jogo aciona uma **sequência cinematográfica de K.O.** com banner arcade, freeze dramático, glitch dimensional revelando o Fogell original sob a sombra, onda de choque 360° dupla, colapso de partículas cósmicas e o Fake ID dourado reluzindo no chão antes da transição para a cena final.

### 🎁 Drops de Combate em Tempo Real (Loot 8-Bit)
- 🍺 **Cerveja Gelada**: Recupera instantaneamente +25 HP para manter McLovin vivo no calor da batalha.
- ⚡ **Energético Tático**: Concede +30% de velocidade de locomoção por 5 segundos com indicador `[+VEL]` no HUD superior.
- 🛡️ **Distintivo Havaiano (Escudo)**: Absorve 100% do próximo dano recebido sem perda de vida, exibindo indicador `[ESC]` no HUD e feedback de bloqueio sonoro/visual.

### 🌧️ Clima & Atmosfera Dinâmica para as 11 Dimensões
- Partículas climáticas procedurais em 100% dos cenários:
  - *Fase 1*: Esporos flutuantes e névoa tóxica.
  - *Fase 2*: Nevasca nórdica gélida de Midgard.
  - *Fase 3*: Poeira cúbica e partículas de redstone.
  - *Fase 4*: Estática CRT e ruído de câmeras de segurança.
  - *Fase 5*: Rajadas aerodinâmicas de velocidade hipersônica.
  - *Fase 6*: Poeira cósmica violeta e resíduos de portal.
  - *Fase 7*: Chuva pesada noturna de terror com relâmpagos dinâmicos.
  - *Fase 8*: Fumaça densa de porão clandestino.
  - *Fase 9*: Confetes coloridos de brinquedo flutuando suavemente.
  - *Fase 10*: Chuva torrencial tropical da selva com relâmpagos estroboscópicos.
  - *Fase 11*: Brasas cósmicas e distorção do vazio multiversal.

### 🎒 Arsenal Mítico Interativo
- **Lâmina do Caos (God of War)**: Aumenta o dano base de 10 para 20 e gera faíscas incandescentes em cada golpe.
- **Picareta de Diamante (Minecraft)**: Permite esmagar e demolir blocos e paredes rachadas do cenário.
- **Teia do Homem-Aranha (Vingadores)**: Disparada com a tecla `E` / botão `B`, puxa o jogador instantaneamente até pontos de ancoragem para reposicionamento ágil.
- **Faca do Michael Myers (Slasher)**: Ataque de cadência acelerada (cooldown cortado de 22 para 10 frames).

### 🐾 Mascotes de Suporte Passivo (Simultâneos)
- **Mascote do Freddy (FNAF)**: Orbita o jogador e dispara micro-lasers sonoros automáticos à distância.
- **Mascote do Tails (Sonic)**: Voa com caudas giratórias e projeta esferas de energia cinética contra ameaças.
- **Mascote do Woody (Toy Story)**: Xerife em miniatura que protege o perímetro com disparos de precisão.
- **Mascote Mini Dino (Jurassic Park)**: Pequeno velociraptor carnívoro voraz que cospe projéteis dentados contínuos.

---

## 🏛️ Modos de Jogo, Telas e Salas Retrô

O menu principal oferece opções navegáveis e modos retrô completos via teclado e controle:

1. **Nova Campanha**: Inicia a jornada dimensional a partir da cinemática de introdução estilo NES em 4 atos.
2. **Continuar**: Retoma imediatamente o progresso a partir do arquivo persistente `save.json`.
3. **Seleção de Fases**: Escolha qualquer uma das dimensões já desbloqueadas para jogar novamente.
4. **Códice Multiversal**: Enciclopédia interativa completa com 3 abas temáticas:
   - *Bestiário*: Fichas técnicas de todos os tipos de inimigos.
   - *Dimensões*: Lore detalhada de cada uma das 11 fases e perigos.
   - *Arsenal & Mascotes*: Efeitos passivos e curiosidades dos itens coletados.
5. **Galeria de Conquistas 8-Bit**: 8 conquistas desbloqueáveis (Primeiro Sangue, Intocável, Speedrunner, Herói do Bairro, etc.) com notificações *toast* animadas na tela.
6. **Sala Retrô (Sound Test & Museu)**:
   - *Jukebox*: Tocador de todas as trilhas e efeitos sonoros chiptune com equalizador de áudio procedural animado em tempo real.
   - *Museu do Multiverso*: Estátuas e pedestais com curiosidades históricas dos personagens.
7. **Hall da Fama Arcade**: Placar de líderes por dimensão com registro de iniciais clássico de fliperama (3 letras), pontuação e tempo recorde.
8. **Configurações & Acessibilidade**:
   - Ajuste de volume de Áudio Mixer independente (Geral, BGM e SFX).
   - Modo Daltônico com paletas calibradas (Padrão, Deuteranopia, Protanopia e Tritanopia).
   - Assist Mode (redução de dano recebido em 25% ou 50%).
   - Idioma Bilíngue completo (Português / Inglês).
   - Alternância de Tremor de Tela (Screenshake) e Vibração Hática (Gamepad Rumble).
9. **Safe Room Multiversal (Capítulo 5.5)**: Refúgio aconchegante inspirado em Resident Evil, Alan Wake e Silent Hill, com Máquina de Escrever para gravação em fita de tinta, Café Expresso reconfortante (+15 HP), Jukebox multiversal e diálogos com o Doutor Estranho.
10. **Cenários Vivos & Props Destrutíveis**: Caixotes, urnas e barris temáticos em cada dimensão que se quebram em estilhaços pixelados e liberam snacks retrô de cura (+8 a +12 HP) e bônus de pontuação.
11. **Transmissões Dinâmicas em Tempo Real (Codec)**: Sistema de rádio em 2 atos durante o gameplay (sem congelar o jogador) onde o Doutor Estranho estabelece o perigo cósmico e o McLovin responde com humor, além de alertas dos criadores (Danilo, Gabriel e João).
12. **Sistemas de Clima Dinâmico**: 11 atmosferas personalizadas (esporos fúngicos, cinzas de Midgard, chuva tropical, névoa densa, poeira mágica e centelhas de energia) a 60 FPS.
13. **Créditos & Agradecimentos**: Homenagem aos desenvolvedores, equipe, professores, monitores e ferramentas acadêmicas.

---

## 📈 Tabela Canônica de Dimensões e Recompensas

A progressão do jogo é estritamente linear, sem permadeath e sem geração procedural de layout:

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

## 🎮 Controles

O jogo conta com suporte nativo a Teclado e Gamepads USB/Bluetooth (Xbox, PlayStation, 8BitDo e genéricos):

| Ação | Teclado | Gamepad (Xbox / PlayStation) |
| :--- | :--- | :--- |
| **Mover McLovin** | `W`, `A`, `S`, `D` ou Setas | Analógico Esquerdo / D-Pad |
| **Golpear / Atacar** | `Espaço` ou `J` | Botão `A` / `X` (Sul) |
| **Esquiva (Dash)** | `Shift` ou `K` | Gatilho `RT` / `R2` ou Botão `X` / `Quadrado` |
| **Usar Teia de Aranha** | `E` (Fase 6+) | Botão `B` / `Círculo` (Leste) |
| **Pausar Jogo** | `Esc` ou `P` | Botão `Start` / `Menu` |
| **Navegar Menus** | `W`/`S` ou Setas | D-Pad Vertical |
| **Confirmar / Avançar Diálogo**| `Enter` ou `Espaço` | Botão `A` / `X` (Sul) |
| **Voltar / Cancelar** | `Esc` | Botão `B` / `Círculo` (Leste) |
| **Alternar Abas (Códice/Config)**| `Q` e `E` | Bumpers `LB` e `RB` (L1/R1) |
| **Alternar Tela Cheia** | `F11` | — |

---

## 💻 Requisitos e Instalação

### Pré-requisitos
- **Python 3.10+** (recomendado Python 3.11 ou 3.12)
- **Git** (ou apenas baixar o ZIP do repositório)

---

### 🚀 Modo Rápido (Recomendado para Windows - 2 Cliques)
Não quer digitar comandos? É só dar dois cliques:

1. Baixe ou clone a pasta do jogo.
2. Dê **dois cliques no arquivo `jogar.bat`**.
   - **Na 1ª vez**: O script detecta o Python no seu computador, configura o ambiente e baixa as bibliotecas necessárias sozinho.
   - **Nas próximas vezes**: Abre o jogo **instantaneamente** em 1 segundo!

---

### 🐧 Modo Manual via Terminal (Linux / macOS / Devs)
```bash
# 1. Clone o repositório
git clone https://github.com/daniloofrs/Fake-id.git

# 2. Acesse a pasta do projeto
cd Fake-id

# 3. Crie e ative o ambiente virtual
python -m venv .venv
# No Windows:
.venv\Scripts\activate
# No Linux ou Mac:
source .venv/bin/activate

# 4. Instale as dependências
pip install -r requirements.txt

# 5. Inicie o jogo
python main.py
```

---

## 🧪 Suíte de Testes Automatizados

O projeto conta com uma robusta suíte de 222 testes automatizados cobrindo combate, cálculos de dano, integridade atômica de saves, transições de cena e conformidade de dimensões:

```bash
# Executa todos os 222 testes unitários
python -m unittest discover -s tests -p "test_*.py"

# Executa o smoke test ponta-a-ponta em todas as 11 fases
python tests/smoke_test.py --max-fase 11
```

---

## 📦 Compilação do Executável Standalone (Build)

O script [build.py](build.py) automatiza o empacotamento com o **PyInstaller**, incluindo resolução resiliente de caminhos (`sys._MEIPASS`), hidden-imports de todas as 11 fases e inclusão de dados:

```bash
# Instala o PyInstaller
pip install pyinstaller

# Compila o executável na pasta distribuível 'dist/FakeID/'
python build.py --executar --onedir

# Ou gera um executável único consolidado
python build.py --executar
```

O binário final é gerado na pasta `dist/` e pode ser distribuído para execução em qualquer computador Windows sem necessidade de Python instalado.

---

## 👥 Equipe de Desenvolvimento

Projeto acadêmico desenvolvido por:

- **Danilo Marques**
- **Gabriel Costa**
- **João Marcelo**

---

## ⚖️ Licença e Aviso Legal

Este é um projeto acadêmico de cunho experimental e educacional, sem qualquer fim lucrativo ou comercial. O jogo homenageia obras clássicas da cultura pop, jogos retrô e o cinema como parte do aprendizado de arquitetura de software, computação gráfica 2D e game design.
