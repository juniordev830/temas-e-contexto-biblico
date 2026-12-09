import csv
import io
import json
from pathlib import Path
import subprocess
import sys
import unittest

APP = Path(__file__).with_name("app.py")
PASSAGEM = dict(temas=["Café ★", "42", "★"], funcao="central", referencia="Ref. fictícia",
                contexto="Contexto inventado.")


class TemasNormalizadosCliTest(unittest.TestCase):
    def cli(self, dados, *flags):
        return subprocess.run(
            [sys.executable, str(APP), "-", *flags],
            input=json.dumps(dados).encode("ascii"), capture_output=True, timeout=5,
        )

    def verificar_erro(self, result, campo, valor):
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        erro = result.stderr.decode("utf-8")
        self.assertIn(campo, erro)
        self.assertIn("após normalização", erro)
        self.assertNotIn(valor, erro)
        self.assertNotIn("Traceback", erro)

    def test_consulta_recusa_filtros_sem_chave(self):
        invalido = "\u0301\u00a0\u0302"
        dados = dict(tema="Café ★", passagens=[PASSAGEM])
        filtros = [
            (dict(dados, tema=invalido), [], "tema"),
            (dados, ["--tema", invalido], "tema"),
            (dict(dados, temas_adicionais=[invalido]), [], "temas_adicionais"),
            (dados, ["--com-tema", invalido], "temas_adicionais"),
            (dados, ["--sem-tema", invalido], "--sem-tema"),
        ]
        for entrada, flags, campo in filtros:
            for formato in ((), ("--csv",)):
                with self.subTest(campo=campo, modo=formato):
                    self.verificar_erro(self.cli(entrada, *flags, *formato), campo, invalido)

    def test_rotulo_invalido_e_recusado_em_todos_os_formatos(self):
        invalido = "\u0301\u0302"
        dados = dict(tema="Café ★", passagens=[PASSAGEM, dict(PASSAGEM, temas=[invalido])])
        for args in ((), ("--csv",), ("--catalogo",), ("--catalogo-csv",)):
            with self.subTest(formato=args):
                self.verificar_erro(self.cli(dados, *args), "temas", invalido)

    def test_acentos_simbolos_e_numeros_preservam_correspondencia(self):
        dados = dict(tema="cafe ★", passagens=[PASSAGEM])
        resultado = self.cli(dados, "--com-tema", "42", "--com-tema", "★", "--sem-tema", "Outro")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout)["total"], 1)
        resultado = self.cli(dados, "--catalogo-csv")
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.DictReader(io.StringIO(resultado.stdout.decode("utf-8")), delimiter=";"))
        self.assertEqual([linha["tema"] for linha in linhas], ["42", "Café ★", "★"])
