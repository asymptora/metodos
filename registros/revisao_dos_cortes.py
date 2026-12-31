"""Cálculo do registro "A primeira publicação dos cortes subestima o valor consolidado?".

Fica pronto antes do primeiro dado. As regras estão em revisao-dos-cortes.md.

    python registros/revisao_dos_cortes.py PASTA_DO_DADOS DATA_DO_DEPOSITO
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

DIAS = 30
MINIMO_DE_ALTAS = 20
PRAZO_DA_PRIMEIRA = pd.Timedelta(hours=48)
DIAS_ATE_O_CONSOLIDADO = 7
REPUBLICACAO_GERAL = 31
FONTES = ("eolica", "solar")
FUSO = "America/Sao_Paulo"


class AmostraIncompleta(Exception):
    """Ainda falta dado para os 30 dias, com sete de revisão cada um."""


def ler(pasta: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.Timestamp]:
    """Os valores de cada dia, as revisões registradas e a hora da última verificação."""
    valores = pd.read_csv(pasta / "revisoes" / "cortes-por-dia.csv", comment="#", dtype={"data": str})
    valores["coletado_em"] = pd.to_datetime(valores.coletado_em, utc=True).dt.tz_convert(FUSO)
    arquivos = sorted((pasta / "revisoes").glob("[0-9][0-9][0-9][0-9].csv"))
    revisoes = pd.concat([pd.read_csv(a, comment="#") for a in arquivos], ignore_index=True)
    revisoes["detectada_em"] = pd.to_datetime(revisoes.detectada_em, utc=True).dt.tz_convert(FUSO)
    estado = json.loads((pasta / "estado" / "coleta.json").read_text(encoding="utf-8"))
    return valores, revisoes, pd.Timestamp(estado["coleta"]["verificada_em"]).tz_convert(FUSO)


def valor_em(linhas: pd.DataFrame, momento: pd.Timestamp, campo: str, fontes=FONTES) -> float | None:
    """A soma das fontes que valia em um momento, ou None se faltava alguma."""
    total = 0.0
    for fonte in fontes:
        ate = linhas[(linhas.fonte == fonte) & (linhas.coletado_em <= momento)]
        if ate.empty or pd.isna(ate[campo].iloc[-1]):
            return None
        total += ate[campo].iloc[-1]
    return round(total, 3)


def primeira(linhas: pd.DataFrame, campo: str) -> pd.Timestamp | None:
    return next((t for t in sorted(linhas.coletado_em.unique()) if valor_em(linhas, t, campo) is not None), None)


def medir(valores: pd.DataFrame, dia: date, verificado_em: pd.Timestamp, campo: str = "valor_final_mwh") -> dict | None:
    """O dia medido, ou None se ele sai da amostra por falta da primeira coleta no prazo."""
    linhas = valores[valores.data == dia.isoformat()].sort_values("coletado_em", kind="stable")
    prazo = pd.Timestamp(dia + timedelta(days=1), tz=FUSO) + PRAZO_DA_PRIMEIRA
    inicio = primeira(linhas, campo)
    if inicio is None or inicio > prazo:
        if verificado_em <= prazo:
            raise AmostraIncompleta(f"{dia}: o prazo da primeira coleta ainda não passou")
        return None
    fim = pd.Timestamp(inicio.date() + timedelta(days=DIAS_ATE_O_CONSOLIDADO + 1), tz=FUSO)
    if verificado_em < fim:
        raise AmostraIncompleta(f"{dia}: os sete dias de revisão ainda não passaram")
    fim -= pd.Timedelta(seconds=1)
    medido = {"data": dia, "primeira_coleta": inicio, "fim": fim}
    for nome, fontes in (("total", FONTES), ("eolica", ("eolica",)), ("solar", ("solar",))):
        antes, depois = valor_em(linhas, inicio, campo, fontes), valor_em(linhas, fim, campo, fontes)
        if depois is None:
            raise ValueError(f"{dia}: o valor de {nome} deixou de existir na fonte")
        medido |= {f"{nome}_primeiro": antes, f"{nome}_consolidado": depois, f"{nome}_subiu": depois > antes}
    medido["revisao_pct"] = 100 * (medido["total_consolidado"] / medido["total_primeiro"] - 1) if medido["total_primeiro"] else None
    return medido


def amostra(valores: pd.DataFrame, deposito: date, verificado_em: pd.Timestamp, campo: str = "valor_final_mwh") -> tuple[pd.DataFrame, list[date]]:
    """Os 30 dias depois do depósito e os que saíram por falta da primeira coleta."""
    dias, fora, dia = [], [], deposito
    while len(dias) < DIAS:
        dia += timedelta(days=1)
        medido = medir(valores, dia, verificado_em, campo)
        if medido is None:
            fora.append(dia)
        else:
            dias.append(medido)
    return pd.DataFrame(dias), fora


def com_republicacao_geral(dias: pd.DataFrame, revisoes: pd.DataFrame) -> pd.Series:
    """Quais dias tiveram uma republicação geral entre a primeira coleta e o sétimo dia.

    O ONS publica um arquivo por mês e por fonte, e cada linha de revisoes/ é de um arquivo e de uma
    grandeza. Os dias de uma coleta são a soma dos arquivos de uma fonte, com a maior grandeza de cada
    arquivo. A série por usina fica fora, porque repete os mesmos dias.
    """
    cortes = revisoes[revisoes.serie == "cortes-horario"]
    por_arquivo = cortes.groupby(["detectada_em", "conjunto", "arquivo"]).dias_alterados.max()
    por_coleta = por_arquivo.groupby(level=["detectada_em", "conjunto"]).sum().groupby(level="detectada_em").max()
    momentos = list(por_coleta[por_coleta > REPUBLICACAO_GERAL].index)
    return dias.apply(lambda d: any(d.primeira_coleta < m <= d.fim for m in momentos), axis=1)


def decidir(altas: int) -> str:
    return "a hipótese se sustenta" if altas >= MINIMO_DE_ALTAS else "a hipótese não se sustenta"


def main(pasta: str, deposito: str) -> int:
    valores, revisoes, verificado_em = ler(Path(pasta))
    try:
        dias, fora = amostra(valores, date.fromisoformat(deposito), verificado_em)
    except AmostraIncompleta as falta:
        print(f"A amostra não está completa. {falta}.")
        return 1
    altas = int(dias.total_subiu.sum())
    print(f"O valor subiu em {altas} de {DIAS} dias: {decidir(altas)}.")
    print(f"Amostra: {dias.data.min()} a {dias.data.max()}. Dias fora: {', '.join(map(str, fora)) or 'nenhum'}.")
    print(f"Revisão: mediana {dias.revisao_pct.median():.1f}%, de {dias.revisao_pct.min():.1f}% a {dias.revisao_pct.max():.1f}%.")
    print(f"Altas na eólica: {int(dias.eolica_subiu.sum())}. Na solar: {int(dias.solar_subiu.sum())}.")
    geral = com_republicacao_geral(dias, revisoes)
    print(f"Sem os {int(geral.sum())} dias com republicação geral: {int(dias.total_subiu[~geral].sum())} de {int((~geral).sum())}.")
    das_13h = dias.primeira_coleta.dt.hour.between(13, 16)
    print(f"Só com a primeira coleta das 13h: {int(dias.total_subiu[das_13h].sum())} de {int(das_13h.sum())}.")
    outra = [medir(valores, d, verificado_em, "valor_mwh") for d in dias.data]
    print(f"Com a energia não gerada que não é a final: {sum(m['total_subiu'] for m in outra if m)} de {sum(m is not None for m in outra)}.")
    return 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
