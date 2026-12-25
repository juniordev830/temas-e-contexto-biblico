import csv
import re


def celula(valor):
    """Mantém texto com aparência de fórmula como texto em planilhas."""
    if not isinstance(valor, str):
        return valor
    prefixos = ("=", "+", "-", "@", "＝", "＋", "－", "＠")
    inicio = re.match(r"[\s\ufeff]*", valor).group()
    if valor[len(inicio):].startswith(prefixos) or any(c in inicio for c in "\t\r\n"):
        return "'" + valor
    return valor


def linhas(relatorio):
    for papel in ("central", "apoio"):
        for passagem in relatorio[papel]:
            yield relatorio["tema"], papel, passagem["referencia"], passagem["contexto"]


def escrever_linhas(cabecalho, registros, destino):
    escritor = csv.writer(destino, delimiter=";", quoting=csv.QUOTE_ALL, lineterminator="\n")
    escritor.writerow(cabecalho)
    for linha in registros:
        escritor.writerow([celula(valor) for valor in linha])


def escrever_csv(relatorio, destino):
    escrever_linhas(("tema", "papel", "referencia", "contexto"), linhas(relatorio), destino)


def escrever_catalogo_csv(relatorio, destino):
    colunas = ("tema", "central", "apoio", "total")
    registros = (tuple(item[coluna] for coluna in colunas) for item in relatorio["temas"])
    escrever_linhas(colunas, registros, destino)
