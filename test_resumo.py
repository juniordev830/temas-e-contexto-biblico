import json
from pathlib import Path
import subprocess
import sys
import unittest


class ResumoCliTest(unittest.TestCase):
    def executar(self, *opcoes):
        return subprocess.run(
            [sys.executable, "app.py", "exemplo.json", "--resumo", *opcoes],
            cwd=Path(__file__).parent, capture_output=True, text=True, timeout=10,
        )

    def test_conta_apenas_resultados_dos_filtros(self):
        r = self.executar("--com-tema", "oração", "--papel", "apoio")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"central": 0, "apoio": 1, "total": 1})

    def test_resumo_vazio_e_formatos_exclusivos(self):
        r = self.executar("--sem-tema", "união")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(json.loads(r.stdout), {"central": 0, "apoio": 0, "total": 0})
        for formato in ("--csv", "--catalogo", "--catalogo-csv"):
            with self.subTest(formato=formato):
                r = self.executar(formato)
                self.assertEqual((r.returncode, r.stdout), (2, ""))
