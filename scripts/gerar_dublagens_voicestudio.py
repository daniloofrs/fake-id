"""Gerador offline em lote de dublagens .ogg via API HTTP local do VoiceStudio."""

from __future__ import annotations

import argparse
import json
import mimetypes
import os
import sys
import unicodedata
import urllib.error
import urllib.request
import uuid
from pathlib import Path

_ROOT_DIR = Path(__file__).resolve().parent.parent
if str(_ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(_ROOT_DIR))

PERFIS_VOZ: dict[str, dict] = {
    "Narrador": {
        "instruct": "Deep warm cinematic male narrator voice, calm steady pacing, clear articulation",
        "speed": 0.96,
        "seed": 1001,
        "effect_preset": "broadcast",
    },
    "McLovin": {
        "instruct": "Young nerdy anxious male teenager voice, slightly nasal and energetic, fast expressive delivery",
        "speed": 1.06,
        "seed": 2002,
        "effect_preset": "podcast",
    },
    "Dr. Estranho": {
        "instruct": "Composed authoritative male baritone voice, mystical calm tone, measured cadence",
        "speed": 0.98,
        "seed": 3003,
        "effect_preset": "broadcast",
    },
    "Gabriel": {
        "instruct": "Young male college student voice, enthusiastic friendly tone, conversational pace",
        "speed": 1.02,
        "seed": 4004,
        "effect_preset": "podcast",
    },
    "Danilo": {
        "instruct": "Young male developer voice, confident clear tone, natural steady pacing",
        "speed": 1.00,
        "seed": 5005,
        "effect_preset": "podcast",
    },
    "João": {
        "instruct": "Young male friend voice, warm relaxed tone, clear and upbeat delivery",
        "speed": 1.00,
        "seed": 6006,
        "effect_preset": "podcast",
    },
    "Shadow McLovin": {
        "instruct": "Dark menacing male villain voice, gravelly intense whisper-to-growl tone, slow ominous pacing",
        "speed": 0.94,
        "seed": 7007,
        "effect_preset": "broadcast",
    },
}

_SAFE_ROOM_FALAS: dict[str, list[str]] = {
    "pt": [
        "Um conselho, McLovin: use a esquiva (DASH) para passar por projéteis ileso.",
        "Falsificar identidade no Havaí é crime. No Sanctum Sanctorum, é burrice cósmica.",
        "Destrua caixotes e urnas pelo caminho. Você pode achar comida e recuperar vida.",
        "O Shadow McLovin espera você na Dimensão 11. Esteja preparado para o pior.",
    ],
    "en": [
        "A word of advice, McLovin: use your dash to pass through projectiles unharmed.",
        "Faking an ID in Hawaii is a crime. In the Sanctum Sanctorum, it is cosmic stupidity.",
        "Smash crates and urns along the way. You can find food and recover health.",
        "Shadow McLovin awaits you in Dimension 11. Be prepared for the worst.",
    ],
}

_MAPA_EMISSOR_LOCUTOR: dict[str, str] = {
    "dr_estranho": "Dr. Estranho",
    "mclovin": "McLovin",
    "shadow_mclovin": "Shadow McLovin",
    "narrador": "Narrador",
    "gabriel": "Gabriel",
    "danilo": "Danilo",
    "joao": "João",
}


def coletar_falas(cena: str, idioma: str = "pt") -> list[dict]:
    """Coleta a lista estruturada de falas para a cena e idioma informados."""
    lang = "en" if idioma == "en" else "pt"
    cenas_alvo = ("cena_final", "safe_room", "codec") if cena == "todas" else (cena,)
    falas: list[dict] = []

    if "cena_final" in cenas_alvo:
        from idiomas import TEXTOS
        from main import FALAS_CENA_FINAL

        textos_lang = TEXTOS.get(lang, {})
        for idx, item in enumerate(FALAS_CENA_FINAL):
            chave = item.get("chave_texto", f"cena_final_fala_{idx:02d}")
            texto = textos_lang.get(chave, item["texto"]) if lang == "en" else item["texto"]
            falas.append(
                {
                    "cena": "cena_final",
                    "chave": chave,
                    "locutor": item.get("locutor", "Narrador"),
                    "texto": texto,
                }
            )

    if "safe_room" in cenas_alvo:
        for idx, texto in enumerate(_SAFE_ROOM_FALAS[lang]):
            falas.append(
                {
                    "cena": "safe_room",
                    "chave": f"safe_room_fala_{idx:02d}",
                    "locutor": "Dr. Estranho",
                    "texto": texto,
                }
            )

    if "codec" in cenas_alvo:
        from codec import CONVERSAS_DIMENSOES

        for fase_id in sorted(CONVERSAS_DIMENSOES):
            for idx, item in enumerate(CONVERSAS_DIMENSOES[fase_id]):
                emissor = str(item.get("emissor", "dr_estranho")).lower()
                locutor = _MAPA_EMISSOR_LOCUTOR.get(emissor, "Dr. Estranho")
                texto = item.get("texto_en", item["texto"]) if lang == "en" else item["texto"]
                falas.append(
                    {
                        "cena": "codec",
                        "chave": f"codec_f{fase_id:02d}_{idx:02d}",
                        "locutor": locutor,
                        "texto": texto,
                    }
                )

    return falas


def _normalizar_nome(nome: str) -> str:
    """Normaliza nome de personagem removendo acentos e espaços extras."""
    decomposed = unicodedata.normalize("NFKD", nome.strip().lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def carregar_ref_config(caminho: str) -> dict[str, dict]:
    """Carrega JSON de referências vocais por locutor (indexado por nome normalizado)."""
    with open(caminho, "r", encoding="utf-8") as f:
        bruto = json.load(f)
    resultado: dict[str, dict] = {}
    for locutor, cfg in bruto.items():
        if not isinstance(cfg, dict):
            continue
        item = dict(cfg)
        ref_text_file = item.get("ref_text_file")
        if ref_text_file and not str(item.get("ref_text") or "").strip():
            with open(ref_text_file, "r", encoding="utf-8") as tf:
                item["ref_text"] = tf.read().strip()
        resultado[_normalizar_nome(locutor)] = item
    return resultado


def _codificar_multipart(
    campos: dict[str, str],
    arquivos: dict[str, tuple[str, bytes, str]] | None = None,
) -> tuple[bytes, str]:
    """Codifica campos de formulário e arquivos em multipart/form-data usando apenas stdlib."""
    boundary = f"----FakeIdVoiceStudio{uuid.uuid4().hex}"
    partes: list[bytes] = []
    for nome, valor in campos.items():
        partes.append(f"--{boundary}\r\n".encode("utf-8"))
        partes.append(
            f'Content-Disposition: form-data; name="{nome}"\r\n\r\n'.encode("utf-8")
        )
        partes.append(f"{valor}\r\n".encode("utf-8"))
    if arquivos:
        for nome, (filename, conteudo, content_type) in arquivos.items():
            partes.append(f"--{boundary}\r\n".encode("utf-8"))
            partes.append(
                (
                    f'Content-Disposition: form-data; name="{nome}"; '
                    f'filename="{filename}"\r\n'
                    f"Content-Type: {content_type}\r\n\r\n"
                ).encode("utf-8")
            )
            partes.append(conteudo)
            partes.append(b"\r\n")
    partes.append(f"--{boundary}--\r\n".encode("utf-8"))
    return b"".join(partes), f"multipart/form-data; boundary={boundary}"


def _requisitar_generate(
    texto: str,
    perfil: dict,
    base_url: str = "http://127.0.0.1:8000",
    idioma: str = "pt",
    timeout: int = 300,
) -> str:
    """Envia POST /generate para o VoiceStudio e retorna o audio_id gerado."""
    campos = {
        "text": texto,
        "language": "en" if idioma == "en" else "pt",
        "speed": str(perfil.get("speed", 1.0)),
        "seed": str(perfil.get("seed", 42)),
        "effect_preset": str(perfil.get("effect_preset", "broadcast")),
        "stream": "false",
    }
    arquivos: dict[str, tuple[str, bytes, str]] | None = None
    ref_audio = perfil.get("ref_audio")
    if ref_audio:
        if not os.path.isfile(ref_audio):
            raise FileNotFoundError(f"Áudio de referência não encontrado: {ref_audio}")
        with open(ref_audio, "rb") as rf:
            dados_ref = rf.read()
        mime = mimetypes.guess_type(ref_audio)[0] or "application/octet-stream"
        arquivos = {"ref_audio": (os.path.basename(ref_audio), dados_ref, mime)}
        ref_text = str(perfil.get("ref_text") or "").strip()
        if ref_text:
            campos["ref_text"] = ref_text
    else:
        campos["instruct"] = str(perfil["instruct"])

    body, content_type = _codificar_multipart(campos, arquivos=arquivos)
    url = f"{base_url.rstrip('/')}/generate"
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": content_type},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        audio_id = resp.headers.get("X-Audio-Id")
        if audio_id:
            return audio_id.strip()
        raw = resp.read()
        try:
            payload = json.loads(raw.decode("utf-8"))
            audio_id = payload.get("audio_id") or payload.get("id")
            if audio_id:
                return str(audio_id).strip()
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass
    raise RuntimeError("Resposta de /generate não trouxe X-Audio-Id nem JSON com id/audio_id")


def _baixar_ogg(
    audio_id: str,
    base_url: str = "http://127.0.0.1:8000",
    timeout: int = 120,
) -> bytes:
    """Baixa os bytes .ogg do endpoint /audio/{audio_id}.ogg do VoiceStudio."""
    url = f"{base_url.rstrip('/')}/audio/{audio_id}.ogg"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dados = resp.read()
    if not dados:
        raise RuntimeError(f"Arquivo .ogg vazio retornado para audio_id={audio_id}")
    return dados


def gerar_audio_voicestudio(
    texto: str,
    perfil: dict,
    destino: str,
    base_url: str = "http://127.0.0.1:8000",
    idioma: str = "pt",
    forcar: bool = False,
) -> str:
    """Gera e grava atomicamente um arquivo .ogg via VoiceStudio (idempotente por padrão)."""
    if not forcar and os.path.isfile(destino) and os.path.getsize(destino) > 0:
        return destino

    pasta = os.path.dirname(destino)
    if pasta:
        os.makedirs(pasta, exist_ok=True)

    audio_id = _requisitar_generate(texto, perfil, base_url=base_url, idioma=idioma)
    dados_ogg = _baixar_ogg(audio_id, base_url=base_url)

    tmp_path = f"{destino}.tmp"
    try:
        with open(tmp_path, "wb") as f:
            f.write(dados_ogg)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, destino)
    except Exception:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass
        raise
    return destino


def _construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Gera arquivos .ogg de dublagem offline usando a API local do VoiceStudio."
    )
    parser.add_argument(
        "--url",
        default="http://127.0.0.1:8000",
        help="URL base do servidor local do VoiceStudio (padrão: http://127.0.0.1:8000)",
    )
    parser.add_argument(
        "--cena",
        choices=("cena_final", "safe_room", "codec", "todas"),
        default="cena_final",
        help="Conjunto de falas a gerar",
    )
    parser.add_argument(
        "--idioma",
        choices=("pt", "en", "ambos"),
        default="pt",
        help="Idioma alvo das dublagens",
    )
    parser.add_argument(
        "--saida",
        default=str(_ROOT_DIR / "assets" / "sounds" / "vozes"),
        help="Diretório raiz de saída dos .ogg",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Lista as falas e caminhos de destino sem chamar a API",
    )
    parser.add_argument(
        "--forcar",
        action="store_true",
        help="Regenera arquivos .ogg mesmo que já existam no destino",
    )
    parser.add_argument(
        "--ref-config",
        default=None,
        help="Caminho para JSON com ref_audio/ref_text por personagem",
    )
    parser.add_argument(
        "--personagem",
        action="append",
        default=None,
        help="Filtra geração para um ou mais personagens (pode repetir a flag)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _construir_parser()
    args = parser.parse_args(argv)
    idiomas = ("pt", "en") if args.idioma == "ambos" else (args.idioma,)
    refs_por_locutor = carregar_ref_config(args.ref_config) if args.ref_config else {}
    filtro_personagens = (
        {_normalizar_nome(p) for p in args.personagem} if args.personagem else None
    )

    for lang in idiomas:
        falas = coletar_falas(args.cena, lang)
        for fala in falas:
            locutor = fala["locutor"]
            locutor_norm = _normalizar_nome(locutor)
            if filtro_personagens is not None and locutor_norm not in filtro_personagens:
                continue

            perfil = dict(PERFIS_VOZ.get(locutor, PERFIS_VOZ["Narrador"]))
            if locutor_norm in refs_por_locutor:
                perfil.update(refs_por_locutor[locutor_norm])
            destino = os.path.join(args.saida, lang, fala["cena"], f"{fala['chave']}.ogg")

            if args.dry_run:
                tag = " [CLONE]" if perfil.get("ref_audio") else ""
                print(
                    f"[DRY-RUN]{tag} {lang}/{fala['cena']}/{fala['chave']}.ogg "
                    f"({locutor}): {fala['texto'][:60]}"
                )
                continue

            ja_existia = os.path.isfile(destino) and os.path.getsize(destino) > 0
            if ja_existia and not args.forcar:
                print(f"[SKIP] {destino}")
                continue

            try:
                gerar_audio_voicestudio(
                    fala["texto"],
                    perfil,
                    destino,
                    base_url=args.url,
                    idioma=lang,
                    forcar=args.forcar,
                )
                print(f"[OK] {destino} ({locutor})")
            except (urllib.error.URLError, OSError, RuntimeError) as exc:
                print(f"[ERRO] {destino}: {exc}", file=sys.stderr)
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
