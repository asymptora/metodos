"""Executa os notebooks do zero, um núcleo novo para cada um.

    python executar.py             confere: o que sai é igual ao que está guardado
    python executar.py --gravar    guarda os resultados novos no próprio notebook

Uma célula que falha para a execução: diferença contra o site, dado fora do esperado ou
número do texto que não bate com a conta. As duas formas gravam o HTML em html/.
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError
from nbconvert import HTMLExporter

RAIZ = Path(__file__).resolve().parent
NOTEBOOKS = RAIZ / "notebooks"
#: A célula que imprime as versões muda com a máquina, e não com o cálculo.
AMBIENTE = "platform.python_version()"


def executar(caminho: Path) -> nbformat.NotebookNode:
    """O notebook executado, sem nenhuma saída antiga e sem horários de execução."""
    n = nbformat.read(caminho, as_version=4)
    for celula in n.cells:
        celula.metadata = {}
        if celula.cell_type == "code":
            celula.outputs, celula.execution_count = [], None
    NotebookClient(n, timeout=900, kernel_name="python3", record_timing=False, resources={"metadata": {"path": str(caminho.parent)}}).execute()
    n.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}
    return n


def textos(n: nbformat.NotebookNode) -> list[str]:
    """O texto de cada saída. As figuras ficam de fora: os pixels mudam com as fontes da máquina.

    O que a célula imprime pode chegar em um pedaço ou em vários, conforme a máquina: os
    pedaços seguidos são um texto só.
    """
    saidas = []
    for i, celula in enumerate(n.cells):
        if celula.cell_type != "code" or AMBIENTE in celula.source:
            continue
        anterior = None
        for s in celula.outputs:
            impresso = s.name if s.output_type == "stream" else None
            if impresso and impresso == anterior:
                saidas[-1] += s.text
            elif impresso:
                saidas.append(f"célula {i}, {impresso}: {s.text}")
            elif "image/png" not in s.get("data", {}):
                saidas.append(f"célula {i}: {s['data'].get('text/plain', '')}")
            anterior = impresso
    return saidas


def primeira_diferenca(guardado: nbformat.NotebookNode, novo: nbformat.NotebookNode) -> str | None:
    antes, agora = textos(guardado), textos(novo)
    if len(antes) != len(agora):
        return f"{len(antes)} saídas guardadas e {len(agora)} nesta execução"
    return next((f"Guardado: {a}\nAgora: {b}" for a, b in zip(antes, agora) if a != b), None)


def gravar_html(n: nbformat.NotebookNode, nome: str) -> Path:
    destino = RAIZ / "html" / f"{nome}.html"
    destino.parent.mkdir(exist_ok=True)
    titulo = re.search(r"^# (.+)$", n.cells[0].source, re.M).group(1)
    corpo, _ = HTMLExporter(language_code="pt-BR").from_notebook_node(n, resources={"metadata": {"name": f"{titulo} | Asymptora"}})
    # Linha longa de código quebra, em vez de ficar cortada na tela e no papel.
    corpo = corpo.replace("</head>", "<style>.jp-InputArea pre, .jp-OutputArea pre { white-space: pre-wrap; overflow-wrap: anywhere; }</style></head>", 1)
    destino.write_text(corpo, encoding="utf-8")
    return destino


def principal(argumentos: list[str] | None = None) -> int:
    leitor = argparse.ArgumentParser(prog="executar.py", description="Executa os notebooks do zero e confere os resultados.")
    leitor.add_argument("nomes", nargs="*", help="sem nomes, todos: preco, hidrologia, sin-no-dia")
    leitor.add_argument("--gravar", action="store_true", help="guarda os resultados novos no notebook")
    o = leitor.parse_args(argumentos)
    caminhos = [NOTEBOOKS / f"{nome}.ipynb" for nome in o.nomes] or sorted(NOTEBOOKS.glob("*.ipynb"))
    falhas = 0
    for caminho in caminhos:
        inicio = time.monotonic()
        try:
            novo = executar(caminho)
        except CellExecutionError as erro:
            print(f"{caminho.stem}: parou.\n{erro}", file=sys.stderr)
            falhas += 1
            continue
        if o.gravar:
            nbformat.write(novo, caminho)
        elif diferenca := primeira_diferenca(nbformat.read(caminho, as_version=4), novo):
            print(f"{caminho.stem}: o resultado guardado não é o desta execução.\n{diferenca}", file=sys.stderr)
            falhas += 1
            continue
        gravar_html(novo, caminho.stem)
        print(f"{caminho.stem}: ok, em {time.monotonic() - inicio:.0f} s")
    return 1 if falhas else 0


if __name__ == "__main__":
    sys.exit(principal())
