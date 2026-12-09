import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")
PASSAGEM = dict(temas=["Fé ☀"], funcao="central", referencia="Ref. fictícia",
                contexto="Ilustração 🕊")


class SaidaUtf8CliTest(unittest.TestCase):
    def cli(self, dados, *flags):
        return subprocess.run(
            [sys.executable, str(APP), "-", *flags],
            input=json.dumps(dados).encode("ascii"), capture_output=True, timeout=5,
        )

    def verificar_erro(self, result):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertIn("Unicode incompleto", result.stderr.decode("utf-8"))
        self.assertNotIn(b"Traceback", result.stderr)
        self.assertNotIn(b"rascunho particular", result.stderr)

    def test_consulta_recusa_texto_incompleto_sem_saida_parcial(self):
        for campo in ("referencia", "contexto"):
            ruim = dict(PASSAGEM, **{campo: "rascunho particular \ud800"})
            dados = dict(tema="Fé ☀", passagens=[PASSAGEM, ruim])
            for flags in ((), ("--csv",)):
                with self.subTest(campo=campo, formato=flags):
                    self.verificar_erro(self.cli(dados, *flags))

    def test_catalogo_recusa_rotulo_incompleto_sem_saida_parcial(self):
        ruim = dict(PASSAGEM, temas=["Z rascunho particular \udfff"])
        dados = dict(passagens=[PASSAGEM, ruim])
        for modo in ("--catalogo", "--catalogo-csv"):
            with self.subTest(modo=modo):
                self.verificar_erro(self.cli(dados, modo))

    def test_preserva_unicode_completo_nos_formatos_de_consulta(self):
        dados = dict(tema="Fé ☀", passagens=[PASSAGEM])
        consulta = self.cli(dados)
        self.assertEqual(consulta.returncode, 0, consulta.stderr)
        self.assertEqual(json.loads(consulta.stdout)["central"][0]["contexto"], PASSAGEM["contexto"])
        planilha = self.cli(dados, "--csv")
        self.assertEqual(planilha.returncode, 0, planilha.stderr)
        linhas = list(csv.DictReader(io.StringIO(planilha.stdout.decode("utf-8")), delimiter=";"))
        self.assertEqual(linhas[0]["contexto"], PASSAGEM["contexto"])
