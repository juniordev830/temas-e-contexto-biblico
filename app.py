'Filtre referências temáticas e veja o peso das passagens centrais e de apoio.'


from unicodedata import combining, normalize


def texto(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Use texto não vazio.")
    try:
        value.encode("utf-8")
    except UnicodeEncodeError:
        raise ValueError("O texto contém um caractere Unicode incompleto.") from None
    value = value.replace("\r\n", "\n")
    if any((ord(c) < 32 or 127 <= ord(c) <= 159) and c not in "\n\t" for c in value):
        raise ValueError("O texto contém caracteres de controle inválidos.")
    return value.strip()


def textos(items):
    if not isinstance(items, list):
        raise ValueError("Use uma lista de textos.")
    return [texto(item) for item in items]


def chave(value):
    return "".join(c for c in normalize("NFKD", texto(value).casefold()) if not combining(c))


def chave_tema(valor, campo):
    normalizado = chave(valor)
    if not normalizado.strip():
        raise ValueError(f"{campo}: use um tema não vazio após normalização.")
    return normalizado


def ler_passagens(data):
    if not isinstance(data, dict):
        raise ValueError("A entrada deve ser um objeto JSON.")
    passagens = data["passagens"]
    if not isinstance(passagens, list) or any(not isinstance(item, dict) for item in passagens):
        raise ValueError("O campo passagens deve ser uma lista de objetos.")
    return passagens


def run(data, *, sem_temas=()):
    passagens = ler_passagens(data)
    tema = chave_tema(data["tema"], "tema")
    adicionais = {chave_tema(x, "temas_adicionais") for x in textos(data.get("temas_adicionais", []))}
    excluidos = {chave_tema(termo, "--sem-tema") for termo in sem_temas}
    resultado = {"central": [], "apoio": []}
    for item in passagens:
        temas = {chave_tema(x, "temas") for x in textos(item["temas"])}
        if tema not in temas or not adicionais.issubset(temas) or not excluidos.isdisjoint(temas):
            continue
        funcao = chave(item["funcao"])
        if funcao not in resultado:
            raise ValueError("Classifique a passagem como central ou apoio.")
        resultado[funcao].append({"referencia": texto(item["referencia"]),
                                  "contexto": texto(item["contexto"])})
    return {"tema": texto(data["tema"]), **resultado,
            "total": sum(len(items) for items in resultado.values())}


def catalogo(data, *, min_passagens=1, ordem_total=False):
    temas = {}
    for passagem in ler_passagens(data):
        funcao = chave(passagem["funcao"])
        if funcao not in ("central", "apoio"):
            raise ValueError("Classifique a passagem como central ou apoio.")
        vistos = set()
        for tema in textos(passagem["temas"]):
            normalizado = chave_tema(tema, "temas")
            if normalizado in vistos:
                continue
            vistos.add(normalizado)
            item = temas.setdefault(normalizado, {
                "tema": tema, "central": 0, "apoio": 0, "total": 0,
            })
            item[funcao] += 1
            item["total"] += 1
    selecionados = [tema for tema, item in temas.items() if item["total"] >= min_passagens]
    if ordem_total:
        selecionados.sort(key=lambda tema: (-temas[tema]["total"], tema))
    else:
        selecionados.sort()
    return {"temas": [temas[tema] for tema in selecionados]}


import argparse
from contextlib import nullcontext
import sys
import os
import stat
from relatorio_csv import escrever_catalogo_csv, escrever_csv
import json
from pathlib import Path


def objeto_sem_campos_repetidos(pares):
    objeto = {}
    for chave, valor in pares:
        if chave in objeto:
            raise ValueError("Campo JSON repetido.")
        objeto[chave] = valor
    return objeto


def rejeitar_constante_json(constante):
    raise ValueError(f"Constante numérica inválida em JSON: {constante}.")


MAX_JSON_BYTES = 1_000_000


def abrir_arquivo_regular(path):
    """Recusa arquivos especiais antes de ler; verifica novamente após abrir."""
    if not stat.S_ISREG(path.lstat().st_mode):
        raise ValueError("Use um arquivo regular de entrada.")
    flags = os.O_RDONLY | getattr(os, "O_NONBLOCK", 0) | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_BINARY", 0)
    fd = os.open(path, flags)
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise ValueError("Use um arquivo regular de entrada.")
        return os.fdopen(fd, "rb")
    except BaseException:
        os.close(fd)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("entrada", help="Arquivo JSON com os dados ou - para a entrada padrão")
    formatos = parser.add_mutually_exclusive_group()
    formatos.add_argument("--catalogo", action="store_true", help="Listar todos os temas e suas contagens")
    formatos.add_argument("--catalogo-csv", action="store_true", help="Exportar o catálogo de temas em CSV")
    formatos.add_argument("--resumo", action="store_true", help="Mostrar somente contagens da seleção")
    formatos.add_argument("--csv", action="store_true", help="Exportar as passagens centrais e de apoio em CSV")
    parser.add_argument("--tema", help="Substituir o tema principal da entrada")
    parser.add_argument(
        "--com-tema", action="append", metavar="TEMA",
        help="Substituir os temas adicionais da entrada (pode ser repetido)",
    )
    parser.add_argument(
        "--sem-tema", action="append", metavar="TEMA",
        help="Excluir passagens com este tema (pode ser repetido)",
    )
    parser.add_argument(
        "--papel", choices=("central", "apoio"),
        help="Mostrar só as passagens centrais ou de apoio",
    )
    parser.add_argument("--min-passagens", type=int, metavar="N",
                        help="No catálogo, mostrar somente temas com pelo menos N passagens")
    parser.add_argument("--ordem-total", action="store_true",
                        help="No catálogo, ordenar do maior para o menor total de passagens")
    args = parser.parse_args()
    modo_catalogo = args.catalogo or args.catalogo_csv
    if modo_catalogo and any(valor is not None for valor in (args.tema, args.com_tema, args.papel)):
        parser.error("--catalogo ou --catalogo-csv não pode ser combinado com --tema, --com-tema ou --papel")
    if args.min_passagens is not None and (not modo_catalogo or args.min_passagens < 1):
        parser.error("--min-passagens exige um inteiro positivo e --catalogo ou --catalogo-csv")
    if args.ordem_total and not modo_catalogo:
        parser.error("--ordem-total exige --catalogo ou --catalogo-csv")
    if modo_catalogo and args.sem_tema is not None:
        parser.error("--catalogo ou --catalogo-csv não pode ser combinado com --sem-tema")

    try:
        entrada = nullcontext(sys.stdin.buffer) if args.entrada == "-" else abrir_arquivo_regular(Path(args.entrada))
        with entrada as source:
            raw = source.read(MAX_JSON_BYTES + 1)
        if len(raw) > MAX_JSON_BYTES:
            raise ValueError("JSON excede o limite de 1 MB.")
        data = json.loads(
            raw.decode("utf-8-sig"),
                object_pairs_hook=objeto_sem_campos_repetidos,
                parse_constant=rejeitar_constante_json,
            )
        if not isinstance(data, dict):
            raise ValueError("A entrada deve ser um objeto JSON.")
        if args.tema is not None:
            data["tema"] = args.tema
        if args.com_tema is not None:
            data["temas_adicionais"] = args.com_tema
        result = (catalogo(data, min_passagens=args.min_passagens or 1, ordem_total=args.ordem_total)
                  if modo_catalogo else run(data, sem_temas=args.sem_tema or ()))
        if args.papel is not None:
            outro_papel = "apoio" if args.papel == "central" else "central"
            result[outro_papel] = []
            result["total"] = len(result[args.papel])
    except RecursionError:
        parser.exit(2, "O JSON tem níveis de aninhamento demais.\n")
    except OSError:
        parser.exit(2, "Não foi possível ler o arquivo de entrada.\n")
    except (KeyError, TypeError, ValueError, UnicodeError) as exc:
        parser.exit(2, f"Erro nos dados ou na execução: {exc}\n")

    sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    if args.csv:
        escrever_csv(result, sys.stdout)
    elif args.catalogo_csv:
        escrever_catalogo_csv(result, sys.stdout)
    else:
        if args.resumo:
            result = {"central": len(result["central"]), "apoio": len(result["apoio"]),
                      "total": result["total"]}
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

