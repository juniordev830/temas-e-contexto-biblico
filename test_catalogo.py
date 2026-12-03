import json
import subprocess
import sys
import unittest
from pathlib import Path

APP = Path(__file__).with_name("app.py")


class CatalogoTest(unittest.TestCase):
    def executar(self, passagens):
        return subprocess.run(
            [sys.executable, str(APP), "-", "--catalogo"],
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
