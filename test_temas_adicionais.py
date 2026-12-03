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
