# Planejamento e Prompts para Redesign dos Chãos Restantes

Este documento armazena o plano e os prompts aprovados para a conclusão do redesign visual dos pisos e arenas das 4 fases restantes que aguardam a renovação de cota do modelo de imagem (Google Nano Banana / Imagen):

- **Fase 3: Minecraft**
- **Fase 4: Five Nights at Freddy's (FNAF)**
- **Fase 5: Sonic the Hedgehog**
- **Fase 10: Jurassic Park**

*(A Fase 0 - Quarto de Fogell já foi gerada e integrada com sucesso ao jogo).*

---

## 1. Especificações Técnicas de Geração

- **Estilo:** Pixel art 16-bit com perspectiva top-down 3/4 (visão clássica de beat 'em up / RPG de SNES e Mega Drive, compatível com as Fases 9 e 11).
- **Proporção:** 16:9 widescreen (Resolução alvo: `640x360` ou `1280x720` downscaled preservando a nitidez dos pixels).
- **Enquadramento:** Centro limpo e desobstruído para a arena de combate, movimentação do jogador e das 3 hordas de inimigos, concentrando elementos verticais/paredes nas extremidades superiores e laterais.

---

## 2. Prompts Prontos para Execução

### 2.1. Fase 3: Minecraft
- **Destino do Arquivo:** `assets/fases/FASE-3-MINECRAFT.jpg`
- **Prompt:**
  ```text
  16-bit pixel art top-down 3/4 perspective Minecraft underground cavern combat arena, cubic voxel aesthetic, textured grass block patches and rich brown dirt terrain with subtle cobblestone pathway, stone brick perimeter walls with flickering wall-mounted torches casting warm light, a glowing square pool of bubbling orange lava in upper-center, pixelated coal and diamond ore veins embedded in stone walls, clean central walking floor, SNES retro beat 'em up vibe, vibrant colors, crisp pixels, 16:9 widescreen ratio.
  ```

### 2.2. Fase 4: Five Nights at Freddy's
- **Destino do Arquivo:** `assets/fases/fase-4-FNAF.jpg`
- **Prompt:**
  ```text
  16-bit pixel art top-down 3/4 perspective Freddy Fazbear's Pizzeria dining hall combat arena, worn classic black-and-white checkered linoleum tile floor with grime and grease stains, dark wooden animatronic performance stage on upper right with red velvet curtains and golden rim, party tables with party hats and pizza boxes, arcade cabinets tucked into dark brick walls, eerie dim party lighting with subtle neon glow, wide central open floor for combat, atmospheric 90s retro horror game vibe, crisp pixels, 16:9 widescreen ratio.
  ```

### 2.3. Fase 5: Sonic the Hedgehog
- **Destino do Arquivo:** `assets/fases/FASE-5-SONIC.jpg`
- **Prompt:**
  ```text
  16-bit pixel art top-down 3/4 perspective Green Hill Zone battle arena, iconic Sega Genesis 16-bit aesthetic, vibrant green checkerboard grass lawn floor with lush pixelated blades, warm terracotta brown cliff borders with geometric checker pattern, tropical palm tree canopies framing upper corners, sunflower patches and retro stone totems at the edges, bright clear blue sky accent along the top, wide open vibrant fighting field in the center, crisp pixel art, 16:9 widescreen ratio.
  ```

### 2.4. Fase 10: Jurassic Park
- **Destino do Arquivo:** `assets/fases/FASE-10-JURASSIC.jpg`
- **Prompt:**
  ```text
  16-bit pixel art top-down 3/4 perspective Isla Nublar raptor enclosure arena, dense dark tropical jungle terrain, muddy wet ground with giant three-toed dinosaur footprint indentations, muddy puddles reflecting damp canopy, weathered heavy concrete containment walls and steel fence posts along the borders, tropical prehistoric ferns and creeping vines encroaching from the sides, atmospheric moody lighting with fog patches, open central battleground, SNES / Genesis Jurassic Park aesthetic, crisp pixels, 16:9 widescreen ratio.
  ```

---

## 3. Próximos Passos de Integração (Quando a cota reabrir)

1. Disparar a geração para as Fases 3, 4, 5 e 10.
2. Redimensionar cada imagem para `640x360` com interpolação lanczos/nearest-neighbor.
3. Substituir os arquivos em `assets/fases/`.
4. Ajustar as renderizações procedurais em `main.py` (especialmente mesas/palco em `fase 4`).
5. Rodar a suíte completa de testes (`python -m unittest discover tests`).
