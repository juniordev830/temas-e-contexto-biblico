"""Synthetic domain benchmark, no external data."""
import sys
from pathlib import Path
from statistics import median
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import run, catalogo

for count in (10, 1000, 5000):
    dataset = {"tema": "Fictício", "passagens": [
        {"temas": ["Fictício", "Outro"], "funcao": "central",
         "referencia": f"Ref {n}", "contexto": "Nota sintética"}
        for n in range(count)
    ]}
    samples = []
    for _ in range(4):
        start = perf_counter()
        assert run(dataset)["total"] == count
        middle = perf_counter()
        assert catalogo(dataset)["temas"][0]["total"] == count
        stop = perf_counter()
        samples.append(((middle-start)*1000, (stop-middle)*1000))
    print(count, *(round(median(x[i] for x in samples[1:]),3) for i in range(2)))
