import json
import subprocess
import sys
import unittest
from pathlib import Path

APP = Path(__file__).with_name("app.py")


class CatalogoTest(unittest.TestCase):
    def executar(self, passagens, *args, formato="--catalogo"):
        return subprocess.run(
            [sys.executable, str(APP), "-", formato, *args],
            input=json.dumps({"passagens": passagens}).encode(),
            capture_output=True, check=False,
        )

    def test_agrupa_temas_e_conta_cada_passagem_uma_vez(self):
        resultado = self.executar([
            {"temas": ["Oração", "ORACAO", "Fé"], "funcao": "central"},
            {"temas": ["oracao"], "funcao": "apoio"},
        ])
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), {"temas": [
            {"tema": "Fé", "central": 1, "apoio": 0, "total": 1},
            {"tema": "Oração", "central": 1, "apoio": 1, "total": 2},
        ]})

    def test_catalogo_vazio(self):
        resultado = self.executar([])
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        self.assertEqual(json.loads(resultado.stdout), {"temas": []})

    def test_rejeita_funcao_invalida(self):
        resultado = self.executar([{"temas": ["Fé"], "funcao": "desconhecida"}])
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"central ou apoio", resultado.stderr)

    def test_catalogo_csv_usa_as_mesmas_contagens_e_ordem(self):
        import csv
        passagens = [
            {"temas": ["Oração", "ORACAO", "Fé"], "funcao": "central"},
            {"temas": ["oração"], "funcao": "apoio"},
        ]
        dados = json.dumps({"passagens": passagens}).encode()
        resultado = subprocess.run([sys.executable, str(APP), "-", "--catalogo-csv"],
                                   input=dados, capture_output=True, check=False)
        self.assertEqual(resultado.returncode, 0, resultado.stderr)
        linhas = list(csv.DictReader(resultado.stdout.decode().splitlines(), delimiter=";"))
        esperado = json.loads(self.executar(passagens).stdout)["temas"]
        self.assertEqual(linhas, [{k: str(v) for k, v in item.items()} for item in esperado])

    def test_catalogo_csv_vazio_e_sem_filtros(self):
        def executar(*args):
            return subprocess.run([sys.executable, str(APP), "-", "--catalogo-csv", *args],
                                  input=b'{"passagens":[]}', capture_output=True, check=False)
        vazio = executar()
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(vazio.stdout, b'"tema";"central";"apoio";"total"\n')
        for args in [("--tema", "Fé"), ("--com-tema", "Fé"), ("--papel", "apoio"), ("--csv",)]:
            with self.subTest(args=args):
                erro = executar(*args)
                self.assertEqual(erro.returncode, 2)
                self.assertEqual(erro.stdout, b"")

    def test_catalogo_filtra_pelo_total_sem_mudar_ordem(self):
        import csv
        dados = [
            {"temas": ["Perdão", "Oração", "ORACAO", "Fé"], "funcao": "central"},
            {"temas": ["oracao", "fé"], "funcao": "apoio"},
            {"temas": ["graça"], "funcao": "apoio"},
        ]
        normal = self.executar(dados, "--min-passagens", "2")
        self.assertEqual(normal.returncode, 0, normal.stderr)
        esperado = [
            {"tema": "Fé", "central": 1, "apoio": 1, "total": 2},
            {"tema": "Oração", "central": 1, "apoio": 1, "total": 2},
        ]
        self.assertEqual(json.loads(normal.stdout), {"temas": esperado})
        csv_result = self.executar(dados, "--min-passagens", "2", formato="--catalogo-csv")
        self.assertEqual(csv_result.returncode, 0, csv_result.stderr)
        linhas = list(csv.DictReader(csv_result.stdout.decode().splitlines(), delimiter=";"))
        self.assertEqual(linhas, [{k: str(v) for k, v in item.items()} for item in esperado])
        vazio = self.executar(dados, "--min-passagens", "3", formato="--catalogo-csv")
        self.assertEqual(vazio.returncode, 0, vazio.stderr)
        self.assertEqual(vazio.stdout, b'"tema";"central";"apoio";"total"\n')

    def test_catalogo_rejeita_limites_invalidos_e_modo_passagens(self):
        for valor in ("-1", "0", "1.5"):
            with self.subTest(valor=valor):
                resultado = self.executar([], "--min-passagens", valor)
                self.assertEqual(resultado.returncode, 2)
                self.assertEqual(resultado.stdout, b"")
                self.assertIn(b"--min-passagens", resultado.stderr)
        resultado = self.executar([], "--min-passagens", "2", formato="--csv")
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"--min-passagens", resultado.stderr)

    def test_catalogo_ordena_por_total_com_desempate_alfabetico(self):
        import csv
        dados = [
            {"temas": ["oração", "Graça", "Fé", "Paz"], "funcao": "central"},
            {"temas": ["ORACAO", "oração", "Paz", "Fé"], "funcao": "apoio"},
            {"temas": ["oração"], "funcao": "apoio"},
        ]
        for formato in ("--catalogo", "--catalogo-csv"):
            with self.subTest(formato=formato):
                resultado = self.executar(dados, "--ordem-total", "--min-passagens", "2", formato=formato)
                self.assertEqual(resultado.returncode, 0, resultado.stderr)
                if formato == "--catalogo":
                    linhas = json.loads(resultado.stdout)["temas"]
                else:
                    linhas = list(csv.DictReader(resultado.stdout.decode().splitlines(), delimiter=";"))
                self.assertEqual([(item["tema"], int(item["total"])) for item in linhas],
                                 [("oração", 3), ("Fé", 2), ("Paz", 2)])

    def test_ordem_total_exige_catalogo(self):
        resultado = self.executar([], "--ordem-total", formato="--resumo")
        self.assertEqual(resultado.returncode, 2)
        self.assertEqual(resultado.stdout, b"")
        self.assertIn(b"--catalogo", resultado.stderr)
