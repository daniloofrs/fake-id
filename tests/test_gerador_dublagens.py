import os
import tempfile
import unittest
from unittest.mock import patch

from scripts.gerar_dublagens_voicestudio import (
    PERFIS_VOZ,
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


if __name__ == "__main__":
    unittest.main()
