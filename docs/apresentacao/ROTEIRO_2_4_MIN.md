# Roteiro de Apresentação em Sala — Fake ID (Spatial 3D Keynote · 2–4 min)

> **Arquivos prontos para uso na sala:**
> - **Keynote Web Spatial 3D (recomendada):** `docs/apresentacao/apresentacao.html` (`F` tela cheia, `←` / `→` ou `1..5` transição Dolly Zoom 3D, `N` notas rápidas).
> - **Versão PowerPoint (backup offline):** `docs/apresentacao/Fake_ID_Apresentacao.pptx` (5 cenas Bento sem listas/tabelas + transições Zoom OOXML).

---

## Linha do Tempo (~1 min 30 s de slides + Demo ao Vivo)

| Tempo | Cena 3D | O que falar e mostrar no palco |
| :--- | :---: | :--- |
| **0:00 – 0:15** | **01 · Hero 3D Stage** | *"Bom dia! Somos Danilo, Gabriel e João. Este é o **Fake ID**, ação top-down 2D em Python + Pygame-CE a 60 FPS. Fogell falsifica uma carteira do Havaí dizendo ser feiticeiro da Terra-616 e rasga o multiverso."* *(clique na carteira 3D para virar frente/verso)* |
| **0:15 – 0:35** | **02 · Coverflow 3D** | *"Não é roguelike: são **11 dimensões fixas em ordem determinística**, sem morte permanente, cada uma com gimmick e recompensa até enfrentar Shadow McLovin."* *(clique nas arenas laterais para girar o carrossel 3D)* |
| **0:35 – 0:55** | **03 · Palco In-Game** | *"Aqui está o jogo real: troca de armas no `Tab`, Supremo no `Q` que reflete projéteis, **4 mascotes passivos** e extras como o Códice e a Sala de Som."* *(alterne Combate → Deflexão → Códice → Sound Test)* |
| **0:55 – 1:15** | **04 · Engenharia 3D** | *"Nos bastidores: fases são dicionários puros em `levels/` desacoplados da máquina de 18 estados; **0 MP3 externos** porque sintetizamos áudio a 22 kHz em RAM, coberto por **384 testes unitários**."* *(clique nas placas isométricas)* |
| **1:15 – 1:30** | **05 · Demo ao Vivo** | *"No final, a própria sala da UNIESP vira fase jogável! Agora vamos dar Alt+Tab e rodar o jogo ao vivo com o Modo Apresentação (`F8` Imortal, `F9` Pular Fase)."* |

---

## Checklist da Demo ao Vivo (90–120 segundos)

1. Deixe `python main.py` (ou `jogar.bat`) aberto em segundo plano.
2. Mostre rapidamente o menu e entre em combate.
3. Atalhos de palco integrados no jogo:
   - **`F8`** → Liga/desliga **Modo Imortal** (evita Game Over durante a fala).
   - **`F9`** → Pula na hora para a próxima dimensão (ex.: mostre **Fase 6** e pule para **Fase 11 · Shadow McLovin**).
   - **`M`** → Silencia/restaura a música chiptune.
   - **`F11`** → Tela cheia pixel-perfect (1920×1080).
