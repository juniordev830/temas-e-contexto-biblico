"""Regressões de segurança de arquivos e de exportação (dados fictícios)."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from relatorio_csv import celula

APP = Path(__file__).with_name("app.py")


class IntegrityTest(unittest.TestCase):
    def cli(self, raw, *args):
        return subprocess.run([sys.executable, str(APP), "-", *args],
                              input=raw, capture_output=True, timeout=5)

    def test_duplicate_private_key_is_not_echoed(self):
        result = self.cli(b'{"PRIVATE_FIXTURE_MARKER":1,"PRIVATE_FIXTURE_MARKER":2}')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, b"")
        self.assertNotIn(b"PRIVATE_FIXTURE_MARKER", result.stderr)
        self.assertIn(b"Campo JSON repetido", result.stderr)

    def test_invalid_controls_and_valid_multiline(self):
        passage = dict(temas=["Fictício"], funcao="central", referencia="Ref X",
                       contexto="Linha 1\nLinha 2\t📚")
        data = dict(tema="Fictício", passagens=[passage])
        result = self.cli(json.dumps(data).encode())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["central"][0]["contexto"], passage["contexto"])
        crlf = dict(passage, contexto="Linha 1\r\nLinha 2")
        result = self.cli(json.dumps(dict(data, passagens=[crlf])).encode())
        self.assertEqual(json.loads(result.stdout)["central"][0]["contexto"], "Linha 1\nLinha 2")
        for field, content in (("contexto", "PRIVATE_FIXTURE_MARKER\x1b[31m"),
                               ("referencia", "Ref X\x9b31m"), ("contexto", "Linha\rOutro")):
            with self.subTest(field=field):
                bad = dict(passage, **{field: content})
                result = self.cli(json.dumps(dict(data, passagens=[bad])).encode(), "--csv")
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertNotIn(b"PRIVATE_FIXTURE_MARKER", result.stderr)

    @unittest.skipUnless(hasattr(os, "mkfifo"), "requires POSIX FIFO")
    def test_fifo_is_rejected_without_waiting(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "special"
            os.mkfifo(path)
            result = subprocess.run([sys.executable, str(APP), str(path)], capture_output=True, timeout=1)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(result.stdout, b"")

    def test_limits_and_symlink_preserve_source(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            data = b'{"tema":"Ficticio","passagens":[]}'
            for size in (999999, 1000000, 1000001):
                raw = data + b" " * (size - len(data))
                path.write_bytes(raw)
                for result in (self.cli(raw), subprocess.run(
                    [sys.executable, str(APP), str(path)], capture_output=True, timeout=5
                )):
                    self.assertEqual(result.returncode, 0 if size <= 1000000 else 2)
                    if size > 1000000:
                        self.assertEqual(result.stdout, b"")
                self.assertEqual(path.read_bytes(), raw)
            if hasattr(os, "symlink") and os.name == "posix":
                path.write_bytes(data)
                link = Path(directory) / "link.json"
                link.symlink_to(path)
                result = subprocess.run([sys.executable, str(APP), str(link)], capture_output=True, timeout=5)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, b"")
                self.assertEqual(path.read_bytes(), data)

    def test_csv_bom_and_whitespace(self):
        for value in ("\ufeff =A1", " \ufeff＝A1", " \ttexto"):
            self.assertEqual(celula(value), "'" + value)
