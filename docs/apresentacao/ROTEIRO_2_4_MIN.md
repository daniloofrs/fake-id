# Roteiro Oficial — Fake ID (10 Slides · Gabriel → Danilo → João)

**Formato:** Alinhado exatamente à fala de cada integrante (`~3m35s` no total).  
**Controle:** Aperte **`→`** para avançar os slides (`[P]` trava abas/giro automático).  
**Atalhos extras:** `[F]` Tela Cheia · `[1]–[9], [0]` salto direto · `Alt+Tab` para `python main.py`.

---

### Bloco 1 · GABRIEL COSTA — A Jornada & O Dilema (`~1m35s`)

#### Slide 01 · Capa — *Fake ID. Uma identidade falsa. Várias dimensões.* (`~15s`)
> *“Boa tarde, pessoal. Eu sou o Gabriel, e meu grupo é formado por Danilo Fernandes e João Carvalho. Hoje vamos apresentar o **Fake ID** — eu conto como nasceu a ideia e o dilema de construção, o Danilo mostra a evolução prática, as IAs e o código, e o João joga ao vivo no telão.”*

#### Slide 02 · A Jornada — *Da biblioteca para 11 dimensões.* (`~35s`)
> *“Quando o Prof. Ravel apresentou o projeto extensionista, fomos pra biblioteca decidir o rumo. Escolhemos **Python** por ser a linguagem que mais dominamos e **2D top-down por fases** — ideia do João — porque um 3D não caberia no prazo. Mas ainda parecia um jogo comum, até surgir a virada: colocar o **McLovin** de Superbad viajando por **11 dimensões** inspiradas em filmes e jogos.”*

#### Slide 03 · 11 Dimensões In-Game — *Referências de vários filmes e jogos em todas as fases.* (`~20s`)
> *“Aqui estão capturas reais do jogo: The Last of Us, God of War, Minecraft, FNAF, Sonic, Vingadores, Halloween, Clube da Luta, Toy Story, Jurassic Park e Street Fighter — cada fase com sua regra e recompensa.”*

#### Slide 04 · O Dilema — *Fazer tudo na mão ou usar IA?* (`~25s`)
> *“Aí veio o nosso maior dilema: 11 arenas completas, chefes, sprites, áudio e testes não caberiam no prazo fazendo 100% na mão; por outro lado, usar IA sem critério quebraria a arquitetura. A decisão foi manter a **direção humana** — regras fixas em `AGENTS.md` e revisão nossa — usando a IA só como acelerador validado por testes. Passo pro Danilo mostrar como isso funcionou na prática.”*

---

### Bloco 2 · DANILO FERNANDES — Parte Prática: Antes vs Hoje, IAs & Códigos (`~1m20s`)

#### Slide 05 · Evolução — *Da 1ª versão até o jogo atual.* (`~20s`)
> *“Essa foi a nossa **1ª versão**: retângulos cinzas, HUD simples e zero iluminação. E aqui é o jogo **hoje**: sombras 2.5D, esporos animados, partículas, rádio Codec e efeitos rodando a 60 FPS.”*

#### Slide 06 · IAs no Antigravity — *Antigravity. Nós usamos esses modelos:* (`~20s`)
> *“Todo o projeto foi construído no **Antigravity**, combinando **Gemini 4** (Carbon, Argon, Neon e Hydrogen) e **Claude Opus 5.5** conforme o peso de cada tarefa, sempre presos às regras fixas do nosso `AGENTS.md`.”*

#### Slide 07 · Código & Arquitetura — *Código limpo em 3 camadas.* (`~20s`)
> *“A arquitetura é separada em três camadas: `levels/` guarda apenas dicionários puros de dados sem lógica; `main.py` controla 19 estados a 60 FPS; e `audio.py` sintetiza 14 trilhas e 38 efeitos direto em RAM, com save em JSON.”*

#### Slide 08 · Evolução & Qualidade — *204 commits. 414 testes verdes.* (`~20s`)
> *“No histórico do GitHub, fechamos **204 commits**, **414 testes automatizados** passando verdes no CI e empacotamento em um clique para `FakeID.exe` via `build.py`. Passo a palavra pro João mostrar o jogo rodando.”*

---

### Bloco 3 · JOÃO CARVALHO — O Jogo no Telão, Demo ao Vivo & QR Code (`~50s`)

#### Slide 09 · O Jogo no Telão — *Reflita balas com [Q]. Lute em grupo.* (`~20s`)
> *“No combate você alterna armas com **`[Tab]`**, usa a teia do Homem-Aranha com **`[E]`**, e quando enche o Supremo **`[Q]`** reflete projéteis em área e dispara junto com os **4 mascotes** — Freddy, Tails, Woody (que cura) e Mini Dino.”*

#### Slide 10 · Demo ao Vivo & QR Code — *Baixe FakeID.exe. Tire Rank S.* (`~30s`)
> *“Quem quiser testar no PC pode escanear o **QR Code** na tela para baixar o `FakeID.exe`. Vou abrir o jogo aqui ao vivo rapidinho pra vocês verem rodando.”* *(dar `Alt+Tab` para `python main.py`, jogar ~25s em `F11`; `Ctrl+Shift+P` + `F9` pula fase se precisar — voltar ao Slide 10 no final).*
