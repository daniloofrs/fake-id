# Dublagem Offline com VoiceStudio Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Integrar um pipeline offline de dublagem em `.ogg` gerado pelo `VoiceStudio` local (`C:\Users\danil\Documents\developer\projetos\VoiceStudio`) ao motor de áudio e diálogos do Fake ID (`ESTADO_CENA_FINAL`, `ESTADO_SAFE_ROOM` e `codec.py`), com canal dedicado `canal_voz`, ducking automático de BGM, corte limpo ao pular falas e fallback 100% retrocompatível para os bips procedurais quando o `.ogg` não existir.

**Architecture:** O `VoiceStudio` permanece totalmente fora do runtime do jogo (zero dependência de PyTorch/FastAPI no `FakeID.exe`). Um script offline (`scripts/gerar_dublagens_voicestudio.py`) consome a API HTTP local do `VoiceStudio` (`POST /generate` + `GET /audio/{audio_id}.ogg`) usando perfis de voz com `instruct` e `seed` fixos por personagem, exportando `.ogg` leves em `assets/sounds/vozes/<idioma>/<cena>/<chave>.ogg`. Em runtime, `GerenciadorAudio` (`audio.py`) reserva o canal 3 (`canal_voz`) via `pygame.mixer.set_reserved(4)`, gerencia cache sob demanda, aplica `duck_bgm` durante a fala e interrompe o áudio anterior instantaneamente ao avançar ou pular diálogos.

**Tech Stack:** Python 3.12, Pygame-CE 2.5.8, `urllib.request` / `httpx` (no script offline), `VoiceStudio` (FastAPI + OmniVoice em RTX 4050 6 GB), `unittest`.

**Spec:** Análise arquitetural da conversa (2026-11-26) + `AGENTS.md` + `README.md`.

## Global Constraints

- Respeitar integralmente `AGENTS.md` (640x360 lógico com escala 3x, 11 fases fixas declarativas, sem roguelike, recompensas canônicas intactas, zero dependências de IA no runtime/PyInstaller).
- Preservar todos os `498` testes `unittest` e `tests/smoke_test.py --max-fase 11` passando (incluindo execução headless `SDL_AUDIODRIVER=dummy` onde `pygame.mixer.get_init()` pode ser `None`).
- Zero alocação de `Surface` por frame e cache em memória de `pygame.mixer.Sound` por chave em `audio.py` (evitando I/O de disco repetido).
- Suporte bilíngue `pt` e `en` alinhado a `idiomas.obter_idioma_atual()`.
- Fallback silencioso e seguro para `tocar_voz_dialogo(locutor)` sempre que o arquivo `.ogg` não existir ou estiver corrompido.

## Review Focus

- **Sobreposição de falas ao spammar `Espaço`/`Enter`:** avançar ou pular a Cena Final (`_avancar_fala_cena_final`, `_pular_cena_final`, `_ir_para_creditos`) deve chamar `parar_dublagem()` antes de tocar a próxima fala ou ir para créditos/menu.
- **Conflito de `duck_bgm` entre dublagem e `slowmo_duck_timer`:** terminar uma dublagem não pode cancelar o ducking enquanto `slowmo_duck_timer > 0`, e terminar o slow-mo não pode cancelar o ducking enquanto `canal_voz.get_busy()` for `True`.
- **Bips de typewriter poluindo a dublagem:** em `ESTADO_CENA_FINAL` (`main.py:4797-4798`), quando `self.audio.dublagem_ativa()` for `True`, não disparar `tocar_voz_dialogo()` durante o typewriter.
- **Execução headless / sem áudio / arquivo `.ogg` ausente ou inválido:** `tocar_dublagem()` e `parar_dublagem()` nunca podem levantar exceção com `mixer.get_init() is None`, arquivo ausente ou `.ogg` corrompido, mantendo fallback para `tocar_voz_dialogo()`.
- **Idempotência e recuperação de rede no gerador offline (`scripts/gerar_dublagens_voicestudio.py`):** falhas parciais na API do `VoiceStudio` não podem corromper arquivos `.ogg` (escrita atômica `.tmp` -> `os.replace`) e reexecuções devem pular `.ogg` já existentes salvo com `--forcar`.

---

### Task 1: Canal Dedicado `canal_voz`, Cache e Ducking Seguro em `audio.py`

**Files:**
- Modify: `audio.py:309-332, 1198-1205, 1315-1395`
- Test: `tests/test_dublagens.py`

**Interfaces:**
- Consumes: `idiomas.obter_idioma_atual()`, `recursos.caminho_absoluto()`
- Produces:
  - `GerenciadorAudio.canal_voz: pygame.mixer.Channel | None` (reservado via `pygame.mixer.set_reserved(4)`, `Channel(3)`)
  - `GerenciadorAudio.obter_caminho_dublagem(chave: str, cena: str = "cena_final", idioma: str | None = None) -> str`
  - `GerenciadorAudio.tocar_dublagem(chave: str, locutor: str = "Narrador", cena: str = "cena_final", idioma: str | None = None) -> bool`
  - `GerenciadorAudio.parar_dublagem() -> None`
  - `GerenciadorAudio.dublagem_ativa() -> bool`

- [ ] **Step 1: Write the failing tests in `tests/test_dublagens.py`**

```python
import os
import tempfile
import unittest
from unittest.mock import MagicMock, patch
import pygame
from audio import GerenciadorAudio


class TestDublagensAudio(unittest.TestCase):
    def test_01_canal_voz_reservado_e_fallback_sem_arquivo(self):
        ga = GerenciadorAudio()
        with patch.object(ga, "tocar_voz_dialogo") as mock_bip:
            ok = ga.tocar_dublagem("chave_inexistente_999", "McLovin", cena="cena_final", idioma="pt")
        self.assertFalse(ok)
        mock_bip.assert_called_once_with("McLovin")

    def test_02_tocar_e_parar_dublagem_headless_e_ogg_corrompido(self):
        ga = GerenciadorAudio()
        with tempfile.TemporaryDirectory() as tmp:
            caminho_ruin = os.path.join(tmp, "corrompido.ogg")
            with open(caminho_ruin, "wb") as f:
                f.write(b"not-an-ogg")
            with patch.object(ga, "obter_caminho_dublagem", return_value=caminho_ruin), \
                 patch.object(ga, "tocar_voz_dialogo") as mock_bip:
                ok = ga.tocar_dublagem("fala_00", "Narrador")
            self.assertFalse(ok)
            mock_bip.assert_called_once_with("Narrador")
        ga.parar_dublagem()  # não deve levantar mesmo sem mixer init

    def test_03_ducking_preserva_slowmo_e_voz_ativa(self):
        ga = GerenciadorAudio()
        ga.disponivel = True
        ga.canal_voz = MagicMock()
        ga.canal_voz.get_busy.return_value = True
        ga._dublagem_duck_ativo = True
        ga.slowmo_duck_timer = 0.0
        ga.duck_bgm(True, 0.55)
        with patch("pygame.mixer.get_init", return_value=(44100, -16, 2)):
            ga.atualizar(0.5)
        self.assertTrue(ga.ducking_ativo)  # voz ainda tocando mantém duck

        ga.canal_voz.get_busy.return_value = False
        ga.slowmo_duck_timer = 1.0
        with patch("pygame.mixer.get_init", return_value=(44100, -16, 2)):
            ga.atualizar(0.1)
        self.assertTrue(ga.ducking_ativo)  # slowmo ainda ativo mantém duck
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_dublagens.py -v`
Expected: FAIL with `AttributeError: 'GerenciadorAudio' object has no attribute 'tocar_dublagem'`

- [ ] **Step 3: Implement `canal_voz`, cache `_cache_dublagens`, `obter_caminho_dublagem`, `tocar_dublagem`, `parar_dublagem`, `dublagem_ativa` e controle de ducking em `audio.py`**

- Em `GerenciadorAudio.__init__` (`audio.py:309-332`): inicializar `self.canal_voz = None`, `self._cache_dublagens: dict[str, pygame.mixer.Sound | None] = {}`, `self._dublagem_duck_ativo: bool = False`, atualizar `pygame.mixer.set_reserved(4)` e atribuir `self.canal_voz = pygame.mixer.Channel(3)`.
- Criar `_aplicar_volume_voz()` respeitando `_ganho_perceptual(self.volume_geral * self.volume_sfx)` e chamá-lo em `definir_volume_geral` e `definir_volume_sfx`.
- Em `atualizar(self, dt)`: só encerrar `duck_bgm(False)` quando `self.slowmo_duck_timer <= 0.0` **e** `not self.dublagem_ativa()`; ao encerrar a fala (`_dublagem_duck_ativo` e `not dublagem_ativa()`), restaurar `duck_bgm(False)` apenas se `slowmo_duck_timer <= 0.0`.
- Em `tocar_dublagem`: parar fala anterior (`parar_dublagem()`), resolver caminho `assets/sounds/vozes/<lang>/<cena>/<chave>.ogg` (usando `idiomas.obter_idioma_atual()` se `idioma is None`), carregar/cachear `pygame.mixer.Sound` em `self._cache_dublagens` (sem crash em arquivo ausente/corrompido), tocar no `self.canal_voz` com `duck_bgm(True, 0.55)` e retornar `True`; se falhar ou não existir, chamar `self.tocar_voz_dialogo(locutor)` e retornar `False`.

- [ ] **Step 4: Run tests to verify pass**

Run: `.venv\Scripts\python.exe -m unittest tests/test_dublagens.py tests/test_todos_os_sons.py tests/test_s2_audio.py -v`
Expected: PASS (`OK`)

- [ ] **Step 5: Commit**

```bash
git add audio.py tests/test_dublagens.py
git commit -m "feat(audio): adicionar canal_voz dedicado, cache de dublagens e ducking seguro"
```

---

### Task 2: Integração de Dublagem na Cena Final, Safe Room 5.5 e Codec

**Files:**
- Modify: `main.py:2060-2075, 2647-2708, 4790-4804`
- Modify: `codec.py` (opcional: garantir campo `chave_voz` ou usar `f"dim_{fase:02d}_{idx:02d}"` determinístico)
- Test: `tests/test_dublagens.py`

**Interfaces:**
- Consumes: `GerenciadorAudio.tocar_dublagem`, `GerenciadorAudio.parar_dublagem`, `GerenciadorAudio.dublagem_ativa`
- Produces: disparo de dublagem por `chave_texto` em `_entrar_cena_final` / `_avancar_fala_cena_final`, corte via `parar_dublagem()` em `_avancar_fala_cena_final` / `_ir_para_creditos` / `_pular_cena_final` / saída da Safe Room, disparo `safe_room_fala_{idx:02d}` na Safe Room opção 3, supressão dos bips de typewriter quando `self.audio.dublagem_ativa()` for `True`, e disparo opcional na ativação de falas do `GerenciadorCodec`.

- [ ] **Step 1: Write the failing integration tests in `tests/test_dublagens.py`**

```python
class TestDublagensIntegracao(unittest.TestCase):
    def test_04_cena_final_dispara_corta_e_suprime_bips_typewriter(self):
        from main import Jogo, ESTADO_CENA_FINAL
        jogo = Jogo()
        with patch.object(jogo.audio, "tocar_dublagem", return_value=True) as mock_dub, \
             patch.object(jogo.audio, "parar_dublagem") as mock_stop, \
             patch.object(jogo.audio, "dublagem_ativa", return_value=True), \
             patch.object(jogo.audio, "tocar_voz_dialogo") as mock_bip:
            jogo._entrar_cena_final()
            mock_dub.assert_called_with("cena_final_fala_00", "Narrador", cena="cena_final", idioma=jogo.idioma)

            # Typewriter não deve disparar bip se dublagem_ativa() == True
            jogo.typewriter_chars = 0
            for _ in range(10):
                jogo.atualizar()
            mock_bip.assert_not_called()

            # Avançar para próxima fala deve cortar dublagem anterior e tocar a nova
            jogo.typewriter_chars = 9999
            jogo._avancar_fala_cena_final()
            mock_stop.assert_called()
            mock_dub.assert_called_with("cena_final_fala_01", "McLovin", cena="cena_final", idioma=jogo.idioma)

            # Pular cena final deve cortar dublagem
            jogo._pular_cena_final()
            self.assertGreaterEqual(mock_stop.call_count, 2)

    def test_05_safe_room_dispara_dublagem_estranho(self):
        from main import Jogo, ESTADO_SAFE_ROOM
        jogo = Jogo()
        jogo.estado = ESTADO_SAFE_ROOM
        jogo.safe_room_opcao = 3
        with patch.object(jogo.audio, "tocar_dublagem", return_value=False) as mock_dub:
            jogo._executar_acao_safe_room()
        mock_dub.assert_called_once_with("safe_room_fala_00", "Dr. Estranho", cena="safe_room", idioma=jogo.idioma)
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_dublagens.py -v`
Expected: FAIL because `main.py` calls `tocar_voz_dialogo` directly instead of `tocar_dublagem`.

- [ ] **Step 3: Wire `tocar_dublagem`, `parar_dublagem` and `dublagem_ativa` into `main.py`**

- Em `_entrar_cena_final` (`main.py:2655-2656`): substituir `tocar_voz_dialogo(...)` por `self.audio.tocar_dublagem(fala_ini.get("chave_texto", "cena_final_fala_00"), fala_ini.get("locutor", "Narrador"), cena="cena_final", idioma=getattr(self, "idioma", "pt"))`.
- Em `_avancar_fala_cena_final` (`main.py:2676-2681`): chamar `self.audio.parar_dublagem()` ao avançar de fala e disparar `self.audio.tocar_dublagem(fala_nova.get("chave_texto", f"cena_final_fala_{self.indice_fala_final:02d}"), fala_nova.get("locutor", "Narrador"), cena="cena_final", idioma=getattr(self, "idioma", "pt"))`.
- Em `_ir_para_creditos` (`main.py:2658-2667`) e `_pular_cena_final` (`main.py:2704-2707`): chamar `self.audio.parar_dublagem()`.
- Em `Jogo.atualizar` (`main.py:4797-4798`): envolver `self.audio.tocar_voz_dialogo(...)` com `if not self.audio.dublagem_ativa():`.
- Em Safe Room opção 3 (`main.py:2068-2070`) e opção 4 (sair pela porta, `main.py:2074`): calcular `idx_sr = self._idx_fala_estranho % len(falas)`, chamar `self.audio.tocar_dublagem(f"safe_room_fala_{idx_sr:02d}", "Dr. Estranho", cena="safe_room", idioma=getattr(self, "idioma", "pt"))` e chamar `self.audio.parar_dublagem()` ao atravessar a porta.
- Em `GerenciadorCodec` / disparo de falas do Codec em `main.py`: chamar `self.audio.tocar_dublagem(f"codec_f{fase:02d}_{idx:02d}", nome_emissor, cena="codec", idioma=idioma)` (caindo em fallback silencioso se não houver `.ogg` do Codec).

- [ ] **Step 4: Run tests to verify pass**

Run: `.venv\Scripts\python.exe -m unittest tests/test_dublagens.py tests/test_cena_final_melhorias.py tests/test_cena_final_cinematica.py -v`
Expected: PASS (`OK`)

- [ ] **Step 5: Commit**

```bash
git add main.py tests/test_dublagens.py
git commit -m "feat(main): integrar dublagens na cena final, safe room e codec com corte limpo"
```

---

### Task 3: Script Gerador em Lote `scripts/gerar_dublagens_voicestudio.py` + Perfis de Voz

**Files:**
- Create: `scripts/gerar_dublagens_voicestudio.py`
- Test: `tests/test_gerador_dublagens.py`

**Interfaces:**
- Produces:
  - `PERFIS_VOZ: dict[str, dict]` (`Narrador`, `McLovin`, `Dr. Estranho`, `Gabriel`, `Danilo`, `João`, `Shadow McLovin` com `instruct`, `speed`, `seed`, `effect_preset`)
  - `coletar_falas(cena: str, idioma: str = "pt") -> list[dict]`
  - `gerar_audio_voicestudio(texto: str, perfil: dict, destino: str, base_url: str = "http://127.0.0.1:8000", idioma: str = "pt") -> str`
  - CLI: `--url`, `--cena` (`cena_final`, `safe_room`, `codec`, `todas`), `--idioma` (`pt`, `en`, `ambos`), `--dry-run`, `--forcar`

- [ ] **Step 1: Write the failing tests in `tests/test_gerador_dublagens.py`**

```python
import os
import tempfile
import unittest
from unittest.mock import patch
from scripts.gerar_dublagens_voicestudio import PERFIS_VOZ, coletar_falas, gerar_audio_voicestudio


class TestGeradorDublagens(unittest.TestCase):
    def test_01_perfis_e_coleta_falas_cena_final_e_safe_room(self):
        for loc in ("Narrador", "McLovin", "Dr. Estranho", "Gabriel", "Danilo", "João"):
            self.assertIn(loc, PERFIS_VOZ)
            self.assertIn("seed", PERFIS_VOZ[loc])
            self.assertIn("instruct", PERFIS_VOZ[loc])

        falas_cf = coletar_falas("cena_final", "pt")
        self.assertGreaterEqual(len(falas_cf), 21)
        self.assertEqual(falas_cf[0]["chave"], "cena_final_fala_00")

        falas_sr = coletar_falas("safe_room", "pt")
        self.assertGreaterEqual(len(falas_sr), 4)
        self.assertEqual(falas_sr[0]["chave"], "safe_room_fala_00")

    def test_02_escrita_atomica_e_skip_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = os.path.join(tmp, "fala_00.ogg")
            with patch("scripts.gerar_dublagens_voicestudio._requisitar_generate", return_value="abcd1234"), \
                 patch("scripts.gerar_dublagens_voicestudio._baixar_ogg", return_value=b"OggS_FAKE_DATA"):
                out = gerar_audio_voicestudio("Olá", PERFIS_VOZ["Narrador"], destino)
            self.assertEqual(out, destino)
            self.assertTrue(os.path.isfile(destino))
            self.assertFalse(os.path.isfile(destino + ".tmp"))
```

- [ ] **Step 2: Run test to verify it fails**

Run: `.venv\Scripts\python.exe -m unittest tests/test_gerador_dublagens.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'scripts.gerar_dublagens_voicestudio'`

- [ ] **Step 3: Implement `scripts/gerar_dublagens_voicestudio.py`**

- Definir `PERFIS_VOZ` com descrições vocais em inglês compatíveis com `VoiceStudio` (`instruct`), `speed`, `seed` determinística e `effect_preset` (`"broadcast"` para Codec/Narrador, `"studio"` ou `"broadcast"` para diálogos).
- Em `coletar_falas(cena, idioma)`: importar `FALAS_CENA_FINAL` de `main` (e `idiomas.TEXTOS` para `en`), falas da Safe Room (`safe_room_fala_00..03`) e `CONVERSAS_DIMENSOES` de `codec`.
- Em `gerar_audio_voicestudio(...)`: enviar `POST {base_url}/generate` (`multipart/form-data` usando apenas stdlib `urllib` para zero dependência extra), ler `audio_id` do JSON, baixar `GET {base_url}/audio/{audio_id}.ogg` e gravar atomicamente em `<destino>.tmp` seguido de `os.replace`.
- Suportar `--dry-run` (lista falas e caminhos de saída sem chamar a API) e pular arquivos já existentes salvo se `--forcar` for passado.

- [ ] **Step 4: Run tests to verify pass**

Run: `.venv\Scripts\python.exe -m unittest tests/test_gerador_dublagens.py -v`
Expected: PASS (`OK`)

- [ ] **Step 5: Commit**

```bash
git add scripts/gerar_dublagens_voicestudio.py tests/test_gerador_dublagens.py
git commit -m "feat(scripts): criar gerador offline em lote de dublagens via VoiceStudio"
```

---

### Task 4: Produção dos Áudios `.ogg` via `VoiceStudio` Local & Validação Final do Jogo

**Files:**
- Create: `assets/sounds/vozes/pt/cena_final/*.ogg` e `assets/sounds/vozes/pt/safe_room/*.ogg` (e `en/` se desejado)
- Verify: `build.py` (confirmar que `assets` empacota `assets/sounds/vozes` no PyInstaller), suíte completa e execução real do jogo.

- [ ] **Step 1: Validar `--dry-run` do gerador antes de subir o servidor**

Run: `.venv\Scripts\python.exe scripts/gerar_dublagens_voicestudio.py --cena cena_final --idioma pt --dry-run`
Expected: Lista as 21 falas da Cena Final com seus respectivos personagens e caminhos `assets/sounds/vozes/pt/cena_final/cena_final_fala_XX.ogg`.

- [ ] **Step 2: Iniciar o backend local do `VoiceStudio` e gerar as dublagens**

Run (em `C:\Users\danil\Documents\developer\projetos\VoiceStudio\backend`):
`uv run uvicorn main:app --host 127.0.0.1 --port 8000`
E depois executar no `Fake-id`:
`.venv\Scripts\python.exe scripts/gerar_dublagens_voicestudio.py --cena cena_final --idioma pt`
`.venv\Scripts\python.exe scripts/gerar_dublagens_voicestudio.py --cena safe_room --idioma pt`
Expected: Arquivos `.ogg` válidos (> 0 bytes) gerados em `assets/sounds/vozes/pt/cena_final/` e `assets/sounds/vozes/pt/safe_room/`.

- [ ] **Step 3: Rodar suíte completa, smoke test e boot real com os `.ogg` presentes**

Run:
`.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"`
`.venv\Scripts\python.exe tests/smoke_test.py --max-fase 11`
`.venv\Scripts\python.exe -c "import os, pygame; os.environ.setdefault('SDL_VIDEODRIVER','dummy'); os.environ.setdefault('SDL_AUDIODRIVER','dummy'); from main import Jogo; j = Jogo(); j._entrar_cena_final(); j.atualizar(); j.desenhar(); j._pular_cena_final(); pygame.quit(); print('DUBLAGEM_BOOT_OK')"`
Expected: Todos os testes passando, smoke test das 11 fases OK e `DUBLAGEM_BOOT_OK` sem exceções.

- [ ] **Step 4: Commit dos assets de dublagem**

```bash
git add assets/sounds/vozes/
git commit -m "feat(audio): adicionar dublagens ogg da cena final e safe room via VoiceStudio"
```
