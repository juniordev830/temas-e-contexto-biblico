"""Build a deterministic source-only ZIP from explicitly selected files."""
import argparse
from pathlib import Path
from zipfile import ZIP_STORED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
FILES = (
    '.github/workflows/testes.yml',
    '.gitignore',
    'CHANGELOG.md',
    'README.md',
    'VERSION',
    'app.py',
    'docs/ENGENHARIA_REVERSA.md',
    'docs/specs/catalogo-csv.md',
    'docs/specs/saida-utf8-completa.md',
    'docs/specs/temas-excluidos.md',
    'docs/specs/temas-normalizados.md',
    'exemplo.json',
    'relatorio_csv.py',
    'test_app.py',
    'test_catalogo.py',
    'test_integridade.py',
    'test_json_size_limit.py',
    'test_resumo.py',
    'test_saida_csv.py',
    'test_saida_utf8.py',
    'test_stdin.py',
    'test_temas_adicionais.py',
    'test_temas_excluidos.py',
    'test_temas_normalizados.py',
    'test_validation.py',
    'tools/benchmark.py',
    'tools/package_source.py',
    'tools/verify_source.py',
)
VERSION = "0.1.0"


def build(output):
    if (ROOT / "VERSION").read_text().strip() != VERSION:
        raise ValueError("unexpected version")
    assets = []
    for name in FILES:
        path = ROOT / name
        if not path.is_file() or path.resolve() != path:
            raise ValueError(f"expected a regular source file: {name}")
        assets.append((name, path.read_bytes()))
    output.parent.mkdir(parents=True, exist_ok=True)
    with ZipFile(output, "x", compression=ZIP_STORED) as archive:
        for name, data in assets:
            info = ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "dist/temas-e-contexto-biblico-0.1.0-source.zip")
    build(parser.parse_args().output)
