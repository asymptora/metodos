"""Aparência das tabelas e das figuras. Nenhuma conta."""

from __future__ import annotations

import matplotlib as mpl
import pandas as pd

PRINCIPAL, CONTEXTO, FAIXA = "#1f6f63", "#6b7d79", "#d3e5e0"
EOLICA, SOLAR = "#2b66c4", "#a86c00"
TEXTO, GRADE = "#16211f", "#e3e8e5"
MESES = ("jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez")


def estilo() -> None:
    mpl.rcParams.update({
        "figure.figsize": (7.6, 3.4), "figure.dpi": 110, "savefig.dpi": 160, "figure.constrained_layout.use": True,
        "font.family": "DejaVu Sans", "font.size": 10, "axes.titlesize": 11, "axes.labelsize": 10,
        "xtick.labelsize": 9, "ytick.labelsize": 9, "legend.fontsize": 9, "legend.frameon": False,
        "text.color": TEXTO, "axes.labelcolor": TEXTO, "axes.edgecolor": CONTEXTO, "xtick.color": TEXTO, "ytick.color": TEXTO,
        "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
        "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True, "grid.color": GRADE, "grid.linewidth": 0.8,
        "lines.linewidth": 2.0, "svg.hashsalt": "asymptora",
        "axes.formatter.use_locale": False,
    })
    mpl.rcParams["axes.formatter.useoffset"] = False
    pd.set_option("display.max_colwidth", None)


def br(valor: float | None, casas: int = 2, sinal: bool = False) -> str:
    """Número em português: 1.234,56. Vazio vira "sem dado"."""
    if valor is None or pd.isna(valor):
        return "sem dado"
    return f"{valor:{'+' if sinal else ''},.{casas}f}".translate(str.maketrans(",.", ".,"))


def eixo_br(eixo, casas: int = 0) -> None:
    eixo.set_major_formatter(lambda v, _: br(v, casas))


def tabela(dados: pd.DataFrame, casas: int | dict[str, int] = 2) -> pd.DataFrame:
    """A mesma tabela, com os números escritos em português, para mostrar."""
    saida = dados.copy().astype(object)
    for coluna in dados.columns:
        n = casas.get(coluna, 2) if isinstance(casas, dict) else casas
        if pd.api.types.is_bool_dtype(dados[coluna]):
            saida[coluna] = ["sim" if v else "não" for v in dados[coluna]]
        elif pd.api.types.is_integer_dtype(dados[coluna]):
            saida[coluna] = [br(v, 0) for v in dados[coluna]]
        elif pd.api.types.is_numeric_dtype(dados[coluna]):
            saida[coluna] = [br(v, n) for v in dados[coluna]]
    return saida


def mes(chave: str) -> str:
    """"2026-01" vira "jan/26"."""
    return f"{MESES[int(chave[5:7]) - 1]}/{chave[2:4]}"
