# Fake ID: Multiverse Adventure — Manual de Identidade Visual

> Guia oficial de aplicação da marca, tipografia e paleta de cores para telas, documentação e executáveis.

---

## 1. O Logotipo (Conceito B — Monogram F•ID / Dimensional Glitch)
- **Conceito:** A fusão monolítica das letras **F** e **ID** cortada por uma fenda dimensional a 45° que desloca o topo no espaço-tempo, unindo a licença falsa do Havaí (Superbad / McLovin) com a magia multiversal (Doutor Estranho / Earth-616).
- **Versões Oficiais:**
  - `fake-id-lockup-color.svg`: Lockup horizontal mestre colorido (Dourado + Ciano + Faíscas Brancas).
  - `fake-id-symbol-color.svg`: Símbolo quadrado mestre para avatares, adesivos e badges.
  - `fake-id-symbol-small.svg`: Corte otimizado para pequenos tamanhos (16px a 32px), sem micro-partículas.
  - `fake-id-lockup-white.svg` / `fake-id-symbol-white.svg`: Versão monocromática branca para fundos escuros.
  - `fake-id-lockup-black.svg` / `fake-id-symbol-black.svg`: Versão monocromática preta para materiais impressos ou claros.

---

## 2. Área de Respiro (Clear Space)
- A área de respiro mínima ao redor do logotipo é equivalente a **1x a espessura da barra horizontal do 'F'** (`~28px` no canvas mestre de 256px).
- Nenhum elemento de interface (botão, texto ou vida do jogador) deve invadir essa margem.

---

## 3. Tamanhos Mínimos Recomendados
| Versão | Mínimo em Tela (UI/Web) | Arquivo Recomendado |
|---|---|---|
| **Lockup Horizontal** | 156 × 44 px | `fake-id-lockup-color.svg` ou PNG @2x (`312×89`) |
| **Símbolo / Badge** | 32 × 32 px | `fake-id-symbol-color.svg` |
| **Favicon / App Icon** | 16 × 16 px | `favicon.ico` / `fake-id-symbol-small.svg` |

---

## 4. Paleta Cromática Canônica
| Papel | Nome | HEX | RGB | Uso Principal |
|---|---|---|---|---|
| **Primária 1** | Dourado Havaiano | `#FFC000` | `rgb(255, 192, 0)` | Base ancorada da identidade, texto principal FAKE ID e licença de Honolulu |
| **Primária 2** | Ciano Multiversal | `#00E5FF` | `rgb(0, 229, 255)` | Fenda dimensional deslocada, portais e energia mística |
| **Acento** | Branco Puro Retrô | `#FFFFFF` | `rgb(255, 255, 255)` | Faíscas de impacto, brilho das estrelas e fendas de luz |
| **Fundo** | Vácuo Cyber-Space | `#0A0E1A` | `rgb(10, 14, 26)` | Fundo da tela de abertura, dock neon e painéis translúcidos |

---

## 5. Aplicações no Código do Jogo
1. **Menu Principal (`ui.py`):**
   - Substituição de `assets/ui/logo_fake_id_superbad.png` pelo novo lockup oficial `fake-id-lockup-color-312.png` renderizado com antialiasing a 156×44 px no topo da tela 640x360.
2. **Ícone do Executável Standalone (`build.py` / `.spec`):**
   - Utilização de `mockups/logos/brand-kit/export-symbol/favicon.ico` contendo as camadas nativas de 16, 32 e 48 pixels.
3. **Documentação e README:**
   - Integração do lockup vetorial em alta definição no cabeçalho do projeto.

---

## 6. O que NÃO Fazer (Don'ts)
- ❌ Não distorcer a proporção do logotipo (manter proporção dimensional fixa).
- ❌ Não inverter a direção da fratura dimensional (o corte deve ser sempre diagonal a 45° subindo da esquerda para a direita).
- ❌ Não aplicar gradientes multicoloridos fora da paleta canônica (Dourado `#FFC000` e Ciano `#00E5FF`).
- ❌ Não aplicar sombra difusa pesada que oculte a silhueta da fenda.
