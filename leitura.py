"""Leitura das séries públicas do asymptora/dados em uma versão exata.

A versão é um commit. O git confere o conteúdo pelo próprio hash do commit: se um byte
de um arquivo for outro, a leitura falha. Nenhuma conta de indicador mora aqui: as
fórmulas ficam escritas em cada notebook.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ENDERECO = "https://github.com/asymptora/dados"
#: Onde as versões baixadas ficam. Fora do git.
PASTA = Path(os.environ.get("METODOS_DADOS", Path(__file__).resolve().parent / ".dados"))
FUSO = "-03:00"


def _git(pasta: Path, *argumentos: str) -> str:
    return subprocess.run(["git", "-C", str(pasta), *argumentos], check=True, capture_output=True, text=True).stdout.strip()


def baixar(commit: str) -> Path:
    """A pasta com o asymptora/dados no commit pedido, escrito com os 40 caracteres."""
    if len(commit) != 40:
        raise ValueError("escreva o commit inteiro, com 40 caracteres")
    raiz = PASTA / commit
    if not (raiz / ".git").is_dir():
        raiz.mkdir(parents=True, exist_ok=True)
        _git(raiz, "init", "--quiet")
    try:
        atual = _git(raiz, "rev-parse", "HEAD")
    except subprocess.CalledProcessError:
        atual = ""
    if atual != commit:
        _git(raiz, "fetch", "--quiet", "--depth", "1", ENDERECO, commit)
        _git(raiz, "checkout", "--quiet", "--detach", commit)
    if _git(raiz, "rev-parse", "HEAD") != commit:
        raise RuntimeError(f"a pasta {raiz} não está no commit {commit}")
    if mudados := _git(raiz, "status", "--porcelain"):
        raise RuntimeError(f"há arquivo mudado em {raiz}; apague a pasta e rode de novo:\n{mudados}")
    return raiz


def ultima_versao() -> str:
    """O commit mais novo da main do asymptora/dados."""
    saida = subprocess.run(["git", "ls-remote", ENDERECO, "refs/heads/main"], check=True, capture_output=True, text=True).stdout
    return saida.split()[0]


def ler(raiz: Path, serie: str, desde: int | None = None) -> pd.DataFrame:
    """As linhas de uma série ("ons/cmo-horario"), do ano `desde` em diante.

    As séries do ONS e da CCEE têm um arquivo por mês, e as da ANEEL, um por ano. `instante`
    e `data` viram data e hora de Brasília. Só a célula vazia é falta de dado.
    """
    pasta = raiz / "series" / serie
    arquivos = sorted(p for p in [*pasta.glob("[0-9]*/*.csv"), *pasta.glob("[0-9]*.csv")] if desde is None or int(p.name[:4]) >= desde)
    if not arquivos:
        raise FileNotFoundError(f"não há arquivo de {serie} a partir de {desde}")
    tabela = pd.concat((pd.read_csv(p, comment="#", keep_default_na=False, na_values=[""], low_memory=False) for p in arquivos), ignore_index=True)
    if "instante" in tabela:
        if not tabela["instante"].str.endswith(FUSO).all():
            raise ValueError(f"{serie}: há instante fora do horário de Brasília")
        tabela["instante"] = pd.to_datetime(tabela["instante"].str.removesuffix(FUSO), format="%Y-%m-%dT%H:%M")
        tabela["dia"], tabela["hora"] = tabela["instante"].dt.normalize(), tabela["instante"].dt.hour
    if "data" in tabela:
        tabela["dia"] = pd.to_datetime(tabela.pop("data"), format="%Y-%m-%d")
    return tabela


def ler_csv(raiz: Path, caminho: str, **opcoes) -> pd.DataFrame:
    """Uma tabela avulsa do repositório, como referencias/limites-pld.csv."""
    return pd.read_csv(raiz / caminho, comment="#", **opcoes)


def qualidade(raiz: Path, conjunto: str) -> pd.DataFrame:
    """O que a conferência da coleta marcou num conjunto da fonte, corrigido ou não."""
    tabela = pd.concat((ler_csv(raiz, f"qualidade/{p.name}", parse_dates=["data"]) for p in sorted((raiz / "qualidade").glob("[0-9]*.csv"))), ignore_index=True)
    return tabela[tabela.conjunto == conjunto].reset_index(drop=True)


def arquivo_do_site(raiz: Path, pagina: str) -> dict:
    """O arquivo que o site mostra em uma página ("preco"), nesta versão dos dados.

    Ele é gerado em outro processo, pelo mesmo comando da montagem do site. O notebook
    só lê o resultado, para comparar: não importa nem lê o código daquele cálculo.
    """
    if pasta := os.environ.get("METODOS_SITE"):  # a conferência diária traz o arquivo do site no ar
        return json.loads((Path(pasta) / f"{pagina}.json").read_text(encoding="utf-8"))
    destino = raiz.parent / f"site-{raiz.name}"
    if not (destino / f"{pagina}.json").exists():
        subprocess.run(
            [sys.executable, "-m", "indicadores", "montar", "--destino", str(destino)],
            cwd=raiz, check=True, capture_output=True, text=True, env=os.environ | {"PYTHONDONTWRITEBYTECODE": "1"},
        )
    conteudo = json.loads((destino / f"{pagina}.json").read_text(encoding="utf-8"))
    if conteudo["commit_dos_dados"] != raiz.name:
        raise RuntimeError(f"o arquivo de {pagina} é de outra versão dos dados")
    return conteudo


def dia_fechado(raiz: Path, dia: str) -> dict:
    """O arquivo publicado da página de um dia, dias/AAAA-MM-DD.json."""
    if pasta := os.environ.get("METODOS_SITE"):
        return json.loads((Path(pasta) / f"{dia}.json").read_text(encoding="utf-8"))
    return json.loads((raiz / "dias" / f"{dia}.json").read_text(encoding="utf-8"))
