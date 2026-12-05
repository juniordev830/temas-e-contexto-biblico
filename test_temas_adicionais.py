import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

from app import run

ROOT = Path(__file__).resolve().parent


class TemasAdicionaisTest(unittest.TestCase):
    def setUp(self):
        self.data = {
            "tema": " Fé ",
            "passagens": [
                {"temas": ["FÉ", "Esperança", "Perdão"], "funcao": "central",
                 "referencia": "João 3:16", "contexto": "Primeira"},
                {"temas": ["fé", "esperanca"], "funcao": "apoio",
                 "referencia": "Hebreus 11:1", "contexto": "Segunda"},
                {"temas": ["esperança", "perdão"], "funcao": "apoio",
                 "referencia": "Romanos 5:5", "contexto": "Terceira"},
            ],
        }

    def test_exige_todos_os_temas_e_normaliza_acentos_caixa_e_espacos(self):
        self.data["temas_adicionais"] = [" ESPERANCA ", "perdao", "FÉ", "esperança"]
        self.assertEqual(run(self.data), {
            "tema": "Fé", "central": [{"referencia": "João 3:16", "contexto": "Primeira"}],
            "apoio": [], "total": 1,
        })

    def test_sem_temas_adicionais_preserva_resultado(self):
        original = run(self.data)
        self.assertEqual(original["total"], 2)
        self.data["temas_adicionais"] = []
        self.assertEqual(run(self.data), original)

    def test_rejeita_lista_invalida_mesmo_sem_passagens(self):
        self.data["passagens"] = []
        for invalido in (None, "fé", [5], ["  "]):
            with self.subTest(valor=invalido), self.assertRaises(ValueError):
                run({**self.data, "temas_adicionais": invalido})

    def test_filtra_csv_via_cli_e_mantem_o_cabecalho_quando_vazio(self):
        for criterio, referencias in ((["perdao"], ["João 3:16"]), (["inexistente"], [])):
            with self.subTest(criterio=criterio):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", "--csv"],
                    input=json.dumps({**self.data, "temas_adicionais": criterio}),
                    capture_output=True, encoding="utf-8", check=True,
                )
                rows = csv.DictReader(io.StringIO(result.stdout), delimiter=";")
                self.assertIn("referencia", rows.fieldnames)
                self.assertEqual([row["referencia"] for row in rows], referencias)

    def test_cli_escolhe_tema_sem_exigir_tema_no_arquivo(self):
        entrada = {"passagens": self.data["passagens"]}
        result = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--tema", "Esperança"],
            input=json.dumps(entrada), capture_output=True, encoding="utf-8", check=True,
        )
        self.assertEqual(json.loads(result.stdout)["tema"], "Esperança")
        self.assertEqual(json.loads(result.stdout)["total"], 3)

    def test_cli_substitui_lista_do_json_e_reune_flags_repetidas(self):
        self.data["temas_adicionais"] = ["inexistente"]
        result = subprocess.run(
            [sys.executable, str(ROOT / "app.py"), "-", "--csv",
             "--com-tema", "ESPERANCA", "--com-tema", "PERDÃO"],
            input=json.dumps(self.data), capture_output=True, encoding="utf-8", check=True,
        )
        rows = csv.DictReader(io.StringIO(result.stdout), delimiter=";")
        self.assertEqual([row["referencia"] for row in rows], ["João 3:16"])

    def test_cli_papel_filtra_json_sem_mudar_o_formato(self):
        for papel, referencia, outro in (
            ("central", "João 3:16", "apoio"),
            ("apoio", "Hebreus 11:1", "central"),
        ):
            with self.subTest(papel=papel):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", "--papel", papel, "--com-tema", "esperanca"],
                    input=json.dumps(self.data), capture_output=True, encoding="utf-8", check=True,
                )
                saida = json.loads(result.stdout)
                self.assertEqual([p["referencia"] for p in saida[papel]], [referencia])
                self.assertEqual(saida[outro], [])
                self.assertEqual(saida["total"], 1)

    def test_cli_papel_csv_combinado_preserva_cabecalho_sem_resultados(self):
        for papel, referencias in (("central", ["João 3:16"]), ("apoio", [])):
            with self.subTest(papel=papel):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", "--csv", "--papel", papel, "--com-tema", "perdao"],
                    input=json.dumps(self.data), capture_output=True, encoding="utf-8", check=True,
                )
                rows = csv.DictReader(io.StringIO(result.stdout), delimiter=";")
                self.assertEqual(rows.fieldnames, ["tema", "papel", "referencia", "contexto"])
                self.assertEqual([(row["papel"], row["referencia"]) for row in rows],
                                 [(papel, ref) for ref in referencias])

    def test_cli_rejeita_filtros_com_catalogo_e_temas_vazios(self):
        for args, mensagem in (
            (["--catalogo", "--tema", "fé"], "não pode ser combinado"),
            (["--catalogo", "--com-tema", "fé"], "não pode ser combinado"),
            (["--catalogo", "--papel", "central"], "não pode ser combinado"),
            (["--papel", "outro"], "invalid choice"),
            (["--tema", " "], "Use texto não vazio"),
            (["--com-tema", " "], "Use texto não vazio"),
        ):
            with self.subTest(args=args):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "app.py"), "-", *args],
                    input=json.dumps(self.data), capture_output=True, encoding="utf-8",
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn(mensagem, result.stderr)
                self.assertEqual(result.stdout, "")
