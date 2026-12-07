import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest


APP = Path(__file__).with_name("app.py")
DADOS = {
    "tema": "fé",
    "temas_adicionais": ["união"],
    "passagens": [
        {"referencia": referencia, "funcao": funcao, "temas": temas,
         "contexto": f"Contexto sintético {referencia}"}
        for referencia, funcao, temas in (
            ("A", "central", ["fé", "união", "oração"]),
            ("B", "apoio", ["fé", "união", "PERDÃO"]),
            ("C", "central", ["fé", "união", "oratório"]),
            ("D", "apoio", ["fé", "união"]),
            ("E", "central", ["fé"]),
        )
    ],
}


def executar(*flags):
    return subprocess.run(
        [sys.executable, str(APP), "-", *flags], input=json.dumps(DADOS),
        encoding="utf-8", capture_output=True, check=False, timeout=10,
    )


class TemasExcluidosTest(unittest.TestCase):
    def test_exclui_qualquer_dos_temas_sem_confundir_nomes_parecidos(self):
        processo = executar("--sem-tema", "  ORACAO ", "--sem-tema", "perdao")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(json.loads(processo.stdout), {
            "tema": "fé",
            "central": [{"referencia": "C", "contexto": "Contexto sintético C"}],
            "apoio": [{"referencia": "D", "contexto": "Contexto sintético D"}],
            "total": 2,
        })

    def test_combina_filtros_e_preserva_colunas_csv(self):
        processo = executar("--tema", "FE", "--com-tema", "UNIAO",
                             "--sem-tema", "ORACAO", "--papel", "central", "--csv")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(list(csv.DictReader(io.StringIO(processo.stdout), delimiter=";")), [
            {"tema": "FE", "papel": "central", "referencia": "C",
             "contexto": "Contexto sintético C"},
        ])

    def test_excluir_tema_exigido_resulta_em_lista_vazia(self):
        processo = executar("--sem-tema", "UNIAO")
        self.assertEqual(processo.returncode, 0, processo.stderr)
        self.assertEqual(json.loads(processo.stdout), {
            "tema": "fé", "central": [], "apoio": [], "total": 0,
        })

    def test_catalogos_e_tema_vazio_sao_incompativeis(self):
        for flags, mensagem in (
            (("--catalogo", "--sem-tema", "fé"), "não pode ser combinado"),
            (("--catalogo-csv", "--sem-tema", "fé"), "não pode ser combinado"),
            (("--sem-tema", " "), "Use texto não vazio"),
        ):
            with self.subTest(flags=flags):
                processo = executar(*flags)
                self.assertEqual(processo.returncode, 2)
                self.assertEqual(processo.stdout, "")
                self.assertIn(mensagem, processo.stderr)
