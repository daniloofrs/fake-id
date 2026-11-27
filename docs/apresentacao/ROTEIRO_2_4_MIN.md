# Roteiro Oficial — Fake ID (8 Slides · Gabriel → Danilo → João)

**Formato:** Alinhado exatamente à fala de cada integrante.  
**Controle:** Aperte **apenas `→`** para avançar os slides (`[P]` ou clique pausa/trava abas e giro interno).  
**Atalhos extras:** `[F]` Tela Cheia · `[N]` Notas no palco · `Alt+Tab` para `python main.py`.

---

### Bloco 1 · GABRIEL — A Jornada na Biblioteca (`~1m10s`)

#### Slide 01 · Capa — *Fake ID. Onze Dimensões.* (`~15s`)
- *“Boa tarde gente, meu nome é Gabriel, e o meu grupo é composto por João Marcelo e Danilo Marques e hoje vamos apresentar nosso jogo Fake ID!”*
- Contar que vamos mostrar a jornada de criação, depois Danilo entra na prática (IAs, código, antes vs hoje) e João mostra o jogo no telão.

#### Slide 02 · A Jornada — *Da biblioteca para 11 dimensões.* (`~35s`)
- Dia em que o **Prof. Ravel** apresentou o projeto extensionista → reunião na biblioteca.
- Decisões: **Python** (linguagem que dominam mais) + **2D** (3D daria muito trabalho pelo tempo) + **ação top-down de fases** (ideia do João).
- A virada: parecia um jogo comum até surgir a ideia de **fases com referências de jogos e filmes** e **McLovin como protagonista**.

#### Slide 03 · 11 Dimensões In-Game — *Referências de filmes e jogos em 11 fases.* (`~20s`)
- Mostrar as capturas reais das 11 dimensões no Coverflow.
- **Deixa para o Danilo:** *“Diante tudo isso, Danilo vai falar agora sobre a criação em prática com códigos e IAs.”*

---

### Bloco 2 · DANILO — Parte Prática: Antes vs Hoje, IAs & Códigos (`~1m15s`)

#### Slide 04 · Evolução — *Da 1ª versão feia até o jogo de hoje.* (`~25s`)
- Começa na **1ª versão bem feia (`af891f3`)** no monitor (retângulos cinzas, HUD simples, quadrado azul) e alterna para **Hoje (Fase 01)** com sombras 2.5D, esporos e Codec.

#### Slide 05 · IAs no Antigravity — *Só Antigravity: os modelos que usamos.* (`~20s`)
- **Só usamos o Antigravity**, combinando **Gemini 4 Carbon**, **Gemini 4 Argon**, **Gemini 4 Neon**, **Gemini 4 Hydrogen** e **Claude Opus 5.5**.
- Tudo guiado por regras fixas em `AGENTS.md`, com revisão humana e testes reais.

#### Slide 06 · Código & Arquitetura — *Código limpo em 3 camadas.* (`~25s`)
- Mostrar o print real de `levels/level_03.py` (`LEVEL_DATA`) no monitor: **dados puros sem lógica**.
- **3 pontos:** `levels/` guarda só dados · `main.py` roda 19 estados a 60 FPS · `audio.py` gera 14 BGM + 38 SFX em RAM + Save JSON.

#### Slide 07 · Evolução & Qualidade — *204 commits. 414 testes verdes.* (`~20s`)
- Mostrar o histórico de commits no monitor: **204 commits**, **414 testes `unittest`** verdes no CI e **build `FakeID.exe`** em 1 clique via `build.py`.

---

### Bloco 3 · JOÃO — O Jogo no Telão, Demo ao Vivo & QR Code (`~50s`)

#### Slide 08 · O Jogo no Telão — *Reflita balas com [Q]. Lute em grupo.* (`~25s`)
- João mostra as mecânicas antes de abrir o jogo: troca de armas (`[Tab]`), Teia do Homem-Aranha (`[E]`), Supremo (`[Q]`) refletindo balas e os **4 mascotes** (Freddy, Tails, Woody = Cura, Mini Dino).

#### Slide 09 · Demo ao Vivo & QR Code — *Baixe FakeID.exe. Tire Rank S.* (`~15s + 35s demo`)
- Convidar a sala a escanear o **QR Code gigante** (`/releases` para baixar `FakeID.exe`).
- **`Alt+Tab`** para `python main.py` com o **João jogando ao vivo no telão** (`Ctrl+Shift+P` libera `F8` Imortal, `F9` Pular Fase e `M` Mute; `F11` Tela Cheia) e voltar ao Slide 9 no final.
