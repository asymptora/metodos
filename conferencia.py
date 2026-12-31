"""Comparação do que o notebook calcula com o que o site mostra, e com o próprio texto.

Não há fórmula de indicador aqui. Uma diferença acima da tolerância para a execução.
"""

from __future__ import annotations

import json
import os
from collections.abc import Iterable
from pathlib import Path

import numpy as np
import pandas as pd

#: O arquivo do site guarda seis casas. A maior diferença possível entre um valor e ele
#: mesmo arredondado é de meia unidade da sexta casa; o resto é folga de ponto flutuante.
TOLERANCIA = 1e-6
_CAMPOS = ("minimo", "mediana", "maximo", "amostra")


def _registrar(linhas: list[dict]) -> None:
    """Anota o que foi comparado, quando a conferência diária (diario.py) pede."""
    if arquivo := os.environ.get("METODOS_REGISTRO"):
        with Path(arquivo).open("a", encoding="utf-8") as destino:
            destino.writelines(json.dumps(linha, ensure_ascii=False) + "\n" for linha in linhas)


def _vetor(valores: Iterable) -> np.ndarray:
    return np.array([np.nan if v is None else float(v) for v in valores], dtype=float)


def _linha(nome: str, refeitos: Iterable, publicados: Iterable, tolerancia: float = TOLERANCIA) -> dict:
    a, b = _vetor(refeitos), _vetor(publicados)
    if len(a) != len(b):
        raise AssertionError(f"{nome}: {len(a)} valores refeitos e {len(b)} no site")
    if (falta := np.isnan(a) != np.isnan(b)).any():
        raise AssertionError(f"{nome}: vazio de um lado só em {falta.sum()} posições")
    maior = float(np.nanmax(np.abs(a - b))) if (~np.isnan(a)).any() else 0.0
    if maior > tolerancia:
        raise AssertionError(f"{nome}: diferença de {maior:.9f}, acima de {tolerancia}")
    return {"item": nome, "valores": len(a), "vazios": int(np.isnan(a).sum()), "maior diferença": maior}


def indicadores(site: dict, refeitos: dict[str, dict]) -> pd.DataFrame:
    """Cada indicador da página: valor, mínimo, mediana, máximo, amostra e percentil.

    Todo indicador do site precisa estar em `refeitos`: esquecer um também é falha.
    """
    if faltam := set(site["indicadores"]) ^ set(refeitos):
        raise AssertionError(f"indicadores só de um lado: {sorted(faltam)}")
    linhas = []
    for nome, r in refeitos.items():
        s = site["indicadores"][nome]
        ref = s.get("referencia") or {}
        campos = [c for c in _CAMPOS if c in ref]
        publicados = [s["valor"], *(ref[c] for c in campos)]
        meus = [r["valor"], *(r[c] for c in campos)]
        if ref.get("posicao"):
            publicados.append(ref["posicao"]["percentil"])
            meus.append(r["percentil"])
        linhas.append({"indicador": nome, "refeito": r["valor"], "no site": s["valor"]} | {k: v for k, v in _linha(nome, meus, publicados).items() if k != "item"})
    _registrar([{"item": l["indicador"], "refeito": float(l["refeito"]), "valores": l["valores"], "maior_diferenca": l["maior diferença"], "sorteio": False} for l in linhas])
    return pd.DataFrame(linhas).set_index("indicador")


def graficos(site: dict, refeitos: dict[str, dict[str, Iterable]], tolerancias: dict[tuple[str, str], float] | None = None) -> pd.DataFrame:
    """Cada ponto de cada série de cada gráfico da página.

    `tolerancias` afrouxa uma série, por (gráfico, série), e só serve para o que sai de
    sorteio, como um intervalo. O notebook explica o valor usado.
    """
    tolerancias = tolerancias or {}
    if sobram := {c for c in tolerancias if c[1] not in {s["id"] for s in site["graficos"].get(c[0], {"series": []})["series"]}}:
        raise AssertionError(f"tolerância para série que não existe: {sorted(sobram)}")
    if faltam := set(site["graficos"]) ^ set(refeitos):
        raise AssertionError(f"gráficos só de um lado: {sorted(faltam)}")
    linhas = []
    for nome, series in refeitos.items():
        publicadas = {s["id"]: s["valores"] for s in site["graficos"][nome]["series"]}
        if set(publicadas) != set(series):
            raise AssertionError(f"{nome}: séries {sorted(series)} aqui e {sorted(publicadas)} no site")
        partes = [_linha(f"{nome}, {i}", series[i], publicadas[i], tolerancias.get((nome, i), TOLERANCIA)) for i in publicadas]
        linhas.append({"gráfico": nome, "séries": len(partes), "valores": sum(p["valores"] for p in partes), "vazios": sum(p["vazios"] for p in partes), "maior diferença": max(p["maior diferença"] for p in partes)})
    com_sorteio = {g for g, _ in tolerancias}
    _registrar([{"item": l["gráfico"], "valores": l["valores"], "maior_diferenca": l["maior diferença"], "sorteio": l["gráfico"] in com_sorteio} for l in linhas])
    return pd.DataFrame(linhas).set_index("gráfico")


def texto(citados: list[tuple[str, float, float, int]]) -> pd.DataFrame:
    """Cada número escrito no texto contra o calculado: (o que é, no texto, calculado, casas)."""
    linhas = []
    for nome, escrito, calculado, casas in citados:
        if round(float(calculado), casas) != round(float(escrito), casas):
            raise AssertionError(f"{nome}: o texto diz {escrito}, e a conta dá {calculado}")
        linhas.append({"número no texto": nome, "escrito": escrito, "calculado": float(calculado)})
    return pd.DataFrame(linhas).set_index("número no texto")
