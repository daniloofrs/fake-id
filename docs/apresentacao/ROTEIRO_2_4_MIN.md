# Roteiro Oficial — Fake ID (8 Slides · Danilo, Gabriel & João)

**Formato:** Tópicos-guia curtos para fala natural em sala de aula (sem texto decorado).  
**Controle:** Aperte **apenas `→`** para avançar os slides (Coverflow e placas giram sozinhos).  
**Atalhos extras:** `[F]` Tela Cheia · `[N]` Abrir/fechar estas notas no palco · `Alt+Tab` para `python main.py`.

---

### Slide 01 · Capa — *Um Fake ID. Onze Dimensões.* (`DANILO` · `~15s`)
- Apresentar a equipe: **Danilo, Gabriel e João** (Ciência da Computação — UNIESP).
- **Gancho:** *“Todo mundo conhece o McLovin tentando comprar bebida com um ID falso do Havaí. No nosso jogo, essa mentira rasga 11 universos até a nossa própria sala na UNIESP.”*

### Slide 02 · O Dilema — *Fazer na mão ou dirigir agentes de IA?* (`GABRIEL` · `~25s`)
- Contar a decisão real do projeto: o dilema entre escrever tudo linha por linha na mão ou **trabalhar com agentes de IA**.
- Explicar **por que escolhemos agentes de IA**: para conseguir entregar um jogo completo do zero em Python + Pygame-CE no 2º período, mantendo a equipe no papel de arquitetos (definindo regras, revisando código e exigindo testes).

### Slide 03 · 11 Dimensões In-Game — *De The Last of Us até nossa sala.* (`GABRIEL` · `~35s`)
- Apontar o Coverflow rodando com **prints reais de dentro do jogo**.
- Mostrar que **cada um dos 11 universos tem uma mecânica única de arena**: esporos (TLoU), totem de gelo (GoW), blocos e TNT (Minecraft), fliperama (FNAF), molas supersônicas (Sonic), reator Stark (Vingadores)... até o chefe **Shadow McLovin** na Fase 11.

### Slide 04 · Combate 2.0 & Mascotes — *Devolva balas com `[Q]` e lute em grupo.* (`JOÃO` · `~35s`)
- **Arsenal:** troca rápida entre Lâmina do Caos, Picareta e Teia Stark `[E]`.
- **Supremo `[Q]`:** campo de autoridade que **reflete projéteis inimigos** em área e protege os aliados.
- **4 Mascotes passivos:** Freddy (Laser), Tails (Cinético), Woody (Precisão) e Mini Dino (Mordida) — lutam automaticamente ao seu lado.

### Slide 05 · Áudio 8-bit por Matemática — *Trilha 8-bit criada na hora — sem nenhum MP3.* (`JOÃO` · `~30s`)
- Apontar para a tela do **Sound Test & Equalizador 8-bit** rodando no monitor.
- **Curiosidade técnica:** não existe nenhum `.mp3` ou `.wav` na pasta do jogo — todas as trilhas e os 28 efeitos sonoros são **gerados matematicamente em RAM** (`22.050 Hz`) por código Python puro, com equalizador em tempo real.

### Slide 06 · Arquitetura — *Sem Unity, sem Godot. Código desacoplado.* (`DANILO` · `~25s`)
- Explicar que foi feito em **Python + Pygame-CE puro**, sem engine pronta.
- **Separação técnica limpa:** `levels/level_01..11.py` guarda **apenas dados puros** (sem lógica de jogo), isolado do motor principal de **18 estados** a 60 FPS e dos módulos de áudio/save.

### Slide 07 · Evolução & Qualidade — *173 commits e várias refatorações até 393 testes verdes.* (`DANILO` · `~25s`)
- Mostrar o **print real dos `173` commits** no monitor e contar a **história do desenvolvimento**: quantas rodadas de teste, auditoria de bugs e refatoração foram necessárias até chegar nos **`393` testes `unittest` verdes**.
- Apontar os números: **`173` commits**, **`393` testes**, **`60 FPS`** (`640×360 → 1080p`) e **`0` MP3s** + build `FakeID.exe` via CI.

### Slide 08 · Demo ao Vivo & QR Code — *Zere em 5 minutos. Bata o Rank Global.* (`DANILO / TODOS` · `~30s+`)
- Mostrar o teaser da **nossa sala da UNIESP** no monitor (com o Prof. Ravel e a equipe em pixel art).
- **Convite para a sala:** *“Escaneiem o QR Code aí no telão para baixar no GitHub e tentem bater o Rank Global em ~5 minutos!”*
- Dar **`Alt+Tab`** para `python main.py` (usando `F8` Imortal e `F9` Pular Fase para demonstrar ao vivo).
