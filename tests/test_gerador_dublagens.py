import json
import os
import tempfile
import unittest
from unittest.mock import patch

from scripts.gerar_dublagens_voicestudio import (
    PERFIS_VOZ,
    _requisitar_generate,
    coletar_falas,
    gerar_audio_voicestudio,
    main as cli_main,
)


class TestGeradorDublagens(unittest.TestCase):
    def test_01_perfis_e_coleta_falas_cena_final_e_safe_room(self):
        for loc in (
            "Narrador",
            "McLovin",
            "Dr. Estranho",
            "Gabriel",
            "Danilo",
            "João",
            "Shadow McLovin",
        ):
            self.assertIn(loc, PERFIS_VOZ)
            self.assertIn("seed", PERFIS_VOZ[loc])
            self.assertIn("instruct", PERFIS_VOZ[loc])
            self.assertIn("speed", PERFIS_VOZ[loc])
            self.assertIn("effect_preset", PERFIS_VOZ[loc])

        falas_cf_pt = coletar_falas("cena_final", "pt")
        self.assertGreaterEqual(len(falas_cf_pt), 21)
        self.assertEqual(falas_cf_pt[0]["chave"], "cena_final_fala_00")
        self.assertEqual(falas_cf_pt[0]["cena"], "cena_final")

        falas_cf_en = coletar_falas("cena_final", "en")
        self.assertEqual(len(falas_cf_en), len(falas_cf_pt))
        self.assertNotEqual(falas_cf_en[0]["texto"], falas_cf_pt[0]["texto"])

        falas_sr = coletar_falas("safe_room", "pt")
        self.assertGreaterEqual(len(falas_sr), 4)
        self.assertEqual(falas_sr[0]["chave"], "safe_room_fala_00")
        self.assertEqual(falas_sr[0]["locutor"], "Dr. Estranho")

        falas_codec = coletar_falas("codec", "pt")
        self.assertGreaterEqual(len(falas_codec), 11)
        self.assertTrue(falas_codec[0]["chave"].startswith("codec_f"))

    def test_02_escrita_atomica_e_skip_idempotente(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = os.path.join(tmp, "fala_00.ogg")
            with patch(
                "scripts.gerar_dublagens_voicestudio._requisitar_generate",
                return_value="abcd1234",
            ) as mock_gen, patch(
                "scripts.gerar_dublagens_voicestudio._baixar_ogg",
                return_value=b"OggS_FAKE_DATA",
            ) as mock_dl:
                out = gerar_audio_voicestudio("Olá", PERFIS_VOZ["Narrador"], destino)
            self.assertEqual(out, destino)
            self.assertTrue(os.path.isfile(destino))
            self.assertFalse(os.path.isfile(destino + ".tmp"))
            self.assertEqual(mock_gen.call_count, 1)
            self.assertEqual(mock_dl.call_count, 1)

            # Reexecução sem --forcar deve pular sem chamar a API
            with patch(
                "scripts.gerar_dublagens_voicestudio._requisitar_generate",
            ) as mock_gen2, patch(
                "scripts.gerar_dublagens_voicestudio._baixar_ogg",
            ) as mock_dl2:
                out2 = gerar_audio_voicestudio("Olá", PERFIS_VOZ["Narrador"], destino, forcar=False)
            self.assertEqual(out2, destino)
            mock_gen2.assert_not_called()
            mock_dl2.assert_not_called()

    def test_03_dry_run_e_falha_rede_sem_corromper_destino(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch(
                "scripts.gerar_dublagens_voicestudio._requisitar_generate",
            ) as mock_gen, patch(
                "scripts.gerar_dublagens_voicestudio._baixar_ogg",
            ) as mock_dl:
                rc = cli_main(
                    [
                        "--cena",
                        "safe_room",
                        "--idioma",
                        "pt",
                        "--saida",
                        tmp,
                        "--dry-run",
                    ]
                )
            self.assertEqual(rc, 0)
            mock_gen.assert_not_called()
            mock_dl.assert_not_called()
            self.assertEqual(os.listdir(tmp), [])

            # Falha de rede durante download não deve corromper destino pré-existente nem deixar .tmp
            destino = os.path.join(tmp, "fala_safe.ogg")
            conteudo_original = b"OggS_ORIGINAL"
            with open(destino, "wb") as f:
                f.write(conteudo_original)

            with patch(
                "scripts.gerar_dublagens_voicestudio._requisitar_generate",
                return_value="deadbeef",
            ), patch(
                "scripts.gerar_dublagens_voicestudio._baixar_ogg",
                side_effect=OSError("Connection reset"),
            ):
                with self.assertRaises(OSError):
                    gerar_audio_voicestudio(
                        "Teste",
                        PERFIS_VOZ["Dr. Estranho"],
                        destino,
                        forcar=True,
                    )

            with open(destino, "rb") as f:
                self.assertEqual(f.read(), conteudo_original)
            self.assertFalse(os.path.isfile(destino + ".tmp"))

    def test_04_clonagem_ref_audio_multipart_e_omissao_instruct(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref_path = os.path.join(tmp, "danilo.ogg")
            with open(ref_path, "wb") as f:
                f.write(b"OggS_REF_BYTES")

            chamadas: list[tuple[bytes, str]] = []

            class _RespFake:
                headers = {"X-Audio-Id": "clone123"}

                def __enter__(self):
                    return self

                def __exit__(self, *args):
                    return False

                def read(self):
                    return b""

            def _fake_urlopen(req, timeout=300):
                chamadas.append((req.data, req.headers.get("Content-type", "")))
                return _RespFake()

            perfil_com_txt = {
                **PERFIS_VOZ["Danilo"],
                "ref_audio": ref_path,
                "ref_text": "Fala galera, beleza?",
            }
            with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
                aid1 = _requisitar_generate("Teste 1", perfil_com_txt)
            self.assertEqual(aid1, "clone123")
            body1, ctype1 = chamadas[0]
            self.assertIn("multipart/form-data; boundary=", ctype1)
            self.assertIn(b'name="ref_audio"; filename="danilo.ogg"', body1)
            self.assertIn(b"OggS_REF_BYTES", body1)
            self.assertIn(b'name="ref_text"', body1)
            self.assertIn(b"Fala galera, beleza?", body1)
            self.assertNotIn(b'name="instruct"', body1)

            perfil_sem_txt = {
                **PERFIS_VOZ["Gabriel"],
                "ref_audio": ref_path,
            }
            with patch("urllib.request.urlopen", side_effect=_fake_urlopen):
                aid2 = _requisitar_generate("Teste 2", perfil_sem_txt)
            self.assertEqual(aid2, "clone123")
            body2, _ = chamadas[1]
            self.assertIn(b'name="ref_audio"; filename="danilo.ogg"', body2)
            self.assertNotIn(b'name="ref_text"', body2)
            self.assertNotIn(b'name="instruct"', body2)

    def test_05_filtro_personagem_e_ref_config_cli(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref_danilo = os.path.join(tmp, "danilo.ogg")
            ref_joao = os.path.join(tmp, "joao.ogg")
            txt_danilo = os.path.join(tmp, "danilo.txt")
            for p in (ref_danilo, ref_joao):
                with open(p, "wb") as f:
                    f.write(b"OggS_AUDIO")
            with open(txt_danilo, "w", encoding="utf-8") as f:
                f.write("Fala galera!\n")

            cfg_path = os.path.join(tmp, "refs.json")
            with open(cfg_path, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "Danilo": {
                            "ref_audio": ref_danilo,
                            "ref_text_file": txt_danilo,
                        },
                        "João": {
                            "ref_audio": ref_joao,
                        },
                    },
                    f,
                    ensure_ascii=False,
                )

            perfis_enviados: list[dict] = []

            def _fake_req(texto, perfil, base_url="http://127.0.0.1:8000", idioma="pt"):
                perfis_enviados.append(dict(perfil))
                return "id123"

            out_dir = os.path.join(tmp, "saida")
            with patch(
                "scripts.gerar_dublagens_voicestudio._requisitar_generate",
                side_effect=_fake_req,
            ), patch(
                "scripts.gerar_dublagens_voicestudio._baixar_ogg",
                return_value=b"OggS_OUT",
            ):
                rc = cli_main(
                    [
                        "--cena",
                        "cena_final",
                        "--idioma",
                        "pt",
                        "--ref-config",
                        cfg_path,
                        "--personagem",
                        "Danilo",
                        "--personagem",
                        "Joao",
                        "--saida",
                        out_dir,
                    ]
                )

            self.assertEqual(rc, 0)
            self.assertEqual(len(perfis_enviados), 5)
            danilo_perfis = [p for p in perfis_enviados if p.get("ref_audio") == ref_danilo]
            joao_perfis = [p for p in perfis_enviados if p.get("ref_audio") == ref_joao]
            self.assertEqual(len(danilo_perfis), 3)
            self.assertEqual(len(joao_perfis), 2)
            self.assertEqual(danilo_perfis[0].get("ref_text"), "Fala galera!")
            self.assertNotIn("ref_text", joao_perfis[0])


if __name__ == "__main__":
    unittest.main()
