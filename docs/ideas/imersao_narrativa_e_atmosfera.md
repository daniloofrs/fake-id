# 📻 Imersão Narrativa & Atmosfera Viva — Fake ID

## Problem Statement
Como podemos transformar a campanha principal de *Fake ID* em uma experiência viva, cinematográfica e memorável através de um sistema de comunicação situacional (Codec Multiversal) e efeitos atmosféricos/climáticos dedicados para cada uma das 11 dimensões, sem quebrar o ritmo ágil do combate nem a resolução canônica de 640x360?

---

## Recommended Direction
**O Pacote Completo de Imersão Multiversal (Codec Situacional + Clima Temático Vivo)**

1. **Codec Multiversal 8-Bit (Rádio Comunicador Estilo Metal Gear / Star Fox)**:
   - Um painel retrô compacto que surge no topo da tela com o retrato do interlocutor (Dr. Estranho, McLovin, ou os criadores Danilo, Gabriel e João).
   - Efeito sonoro de "bipe de frequência de rádio" chiptune e efeito datilógrafo de texto rápido.
   - **Gatilhos situacionais não-intrusivos**:
     - *Início da Dimensão*: Dr. Estranho sintoniza e alerta sobre a fissura dimensional e a regra do mundo.
     - *Alerta de Perigo*: Se a vida cair para menos de 30%, Danilo surge com a cobra Python lembrando de quebrar caixotes para achar snacks de cura.
     - *Encontro com o Chefe*: Gabriel ou João comentam o padrão absurdo do chefe (ex: Michael Myers ou Shadow McLovin).
     - *Chamada Opcional Manual*: Tecla de atalho `[C]` permite ao jogador sintonizar o rádio para ouvir uma curiosidade ou piada sobre a dimensão atual.

2. **Sistemas de Clima & Efeitos Atmosféricos por Dimensão**:
   - Um gerenciador visual leve e performático que simula o ambiente vivo de cada universo:
     - **Dimensão 01 (The Last of Us)**: Esporos fúngicos flutuantes luminescentes com leve derivação de vento.
     - **Dimensão 02 (God of War)**: Brasas e faíscas vulcânicas subindo com brilho avermelhado.
     - **Dimensão 03 (Minecraft)**: Partículas de poeira e respingos de lava cavernosa.
     - **Dimensão 04 (Five Nights at Freddy's)**: Oscilação sutil de luz fluorescente (flicker) e ruído retrô de câmera analógica.
     - **Dimensão 05 (Sonic)**: Folhas verdes e linhas de vento veloz passando pela tela.
     - **Dimensão 06 (Vingadores / Wakanda)**: Névoa de batalha cósmica e faíscas de energia azul alienígena.
     - **Dimensão 07 (Halloween / Slasher)**: Névoa rasteira densa noturna e flashes ocasionais de relâmpago distante.
     - **Dimensão 08 (Clube da Luta)**: Fumaça de porão e vapor de tubulações enferrujadas.
     - **Dimensão 09 (Toy Story)**: Poeira mágica dourada refletindo raios de sol do quarto.
     - **Dimensão 10 (Jurassic Park)**: Gotas de chuva tropical em diagonal com ondulações d'água no solo.
     - **Dimensão 11 (Street Fighter)**: Rajadas crepusculares e partículas de Hadouken cósmico.

---

## Key Assumptions to Validate
- [ ] **Não travar o combate**: Transmissões situacionais não devem pausar a movimentação do jogador nem bloquear a visão central da arena de 640x360.
- [ ] **Performance estável a 60 FPS**: Partículas atmosféricas devem ser geradas com cálculo procedural simples em listas reutilizáveis sem alocação pesada de memória a cada frame.
- [ ] **Carisma & Humor**: O tom dos diálogos deve manter a comédia irreverente de McLovin (*Superbad*) contrastada com a seriedade mágica do Dr. Estranho e os toques descontraídos dos desenvolvedores.

---

## MVP Scope
- **Módulo `codec.py`**:
  - Classe `TransmissaoCodec` e `GerenciadorCodec`.
  - Caixa de rádio estilizada com avatar pixel art animado, texto progressivo e bipes sonoros.
  - Banco de dados de diálogos situacionais para todas as 11 fases (Entrada, Vida Baixa, Chefe, Curiosidade no `[C]`).
- **Módulo `clima.py`**:
  - Classe `SistemaClima` gerenciando partículas e iluminação ambiente de acordo com a dimensão ativa (1 a 11).
  - Suporte a toggles nas Configurações (ex: `Efeitos Climáticos: LIGADO / DESLIGADO`) para acessibilidade total.
- **Integração no `main.py` e `ui.py`**:
  - Renderização da camada de clima antes do HUD e do Codec sobreposto de forma limpa.

---

## Not Doing (and Why)
- **Vozes gravadas reais**: Não faremos áudio dublado por atores para não inflar o tamanho do jogo nem destoar da estética chiptune retrô 8-bit. Usaremos sintetizadores de bipes clássicos (estilo *Undertale* / *Celeste* / *Metal Gear*).
- **Cutscenes longas que tiram o controle do jogador**: As mensagens serão compactas e dinâmicas (toasts de 3 a 5 segundos que podem ser dispensados com `[ESPAÇO]` ou lidos sem soltar o analógico).
- **Mini-jogos paralelos complexos**: Manter o foco absoluto na qualidade da campanha principal sem dispersar o escopo.

---

## Open Questions
- O Codec deve pausar o jogo durante a mensagem inicial da fase, ou sempre fluir em tempo real no canto da tela? (Recomendado: fluir em tempo real sem travar a ação, exceto se o jogador apertar `[C]` deliberadamente para ouvir o rádio).
- Adicionar opção nas Configurações para ativar/desativar o Clima Dinâmico? (Sim, padrão para manter o compromisso de acessibilidade do jogo).
