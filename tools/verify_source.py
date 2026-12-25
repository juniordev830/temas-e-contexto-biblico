"""Verify independent source bundles and exercise the real CLI."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from package_source import FILES, build


def main():
    with TemporaryDirectory() as directory:
        root = Path(directory)
        a, b = root / "a.zip", root / "b.zip"
        build(a)
        build(b)
        data = a.read_bytes()
        if data != b.read_bytes():
            raise RuntimeError("source archives differ")
        src = root / "source"
        with ZipFile(a) as archive:
            if archive.testzip() is not None or archive.namelist() != sorted(FILES):
                raise RuntimeError("invalid source archive")
            archive.extractall(src)
        subprocess.run([sys.executable, "-m", "unittest", "discover", "-v"], cwd=src, check=True)
        fixture = src / "exemplo.json"
        original = fixture.read_bytes()
        def cli(*flags):
            return subprocess.check_output([sys.executable, "app.py", str(fixture), *flags], cwd=src)
        if json.loads(cli("--resumo")) != {"central": 1, "apoio": 1, "total": 2}:
            raise RuntimeError("unexpected summary")
        rows = list(csv.reader(io.StringIO(cli("--csv").decode()), delimiter=";"))
        if len(rows) != 3 or rows[0] != ["tema", "papel", "referencia", "contexto"]:
            raise RuntimeError("unexpected CSV")
        if not json.loads(cli("--catalogo"))["temas"] or fixture.read_bytes() != original:
            raise RuntimeError("unexpected catalog or source change")
        print(f"Source ZIP: {len(data)} bytes SHA-256 {sha256(data).hexdigest()}")


if __name__ == "__main__":
    main()
