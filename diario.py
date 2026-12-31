"""Compara, todo dia, a conta dos notebooks com o que o site mostra.

    python diario.py                  o site no ar, em www.asymptora.com
    python diario.py --commit SHA     os arquivos calculados numa versão do asymptora/dados

O SIN no dia é conferido no último dia fechado, com os dados de quando ele fechou.

Cada notebook vale para uma data. Aqui a mesma conta roda para a data e a versão dos dados
que a página declara: só mudam `VERSAO_DOS_DADOS` e `DIA`, e só rodam as células de que a comparação
depende. As figuras, a sensibilidade e os números do texto ficam de fora, porque são da data
do notebook. Uma diferença acima da tolerância, ou uma conta que não termina, é falha.
"""

from __future__ import annotations

import argparse
import ast
import dis
import json
import os
import re
import sys
import tempfile
import types
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

import nbformat
from nbclient.exceptions import CellExecutionError

import executar
import leitura

SITE = "https://www.asymptora.com"
BRASILIA = timezone(timedelta(hours=-3))
#: Página de cada notebook: o nome do arquivo calculado e o endereço no site.
PAGINAS = {"preco": "preco", "operacao-e-rede": "operacao", "hidrologia": "hidrologia", "distribuicao": "distribuicao"}
#: Dois números de cada painel, os que a página Método mostra: item, nome e casas da tela.
NUMEROS = [
    ("preco", "pld_medio", "PLD médio, Nordeste, 30 dias", 2),
    ("preco", "preco_capturado_solar", "Preço capturado, solar, Nordeste, 30 dias", 2),
    ("operacao-e-rede", "menor_carga_liquida", "Menor carga líquida do dia", 1),
    ("operacao-e-rede", "corte_30_dias", "Corte eólico e solar em 30 dias", 0),
    ("hidrologia", "armazenamento_sin", "Energia armazenada do SIN", 1),
    ("hidrologia", "afluencia_se_co", "Afluência do SE/CO em 30 dias", 0),
    ("distribuicao", "dec", "DEC do Brasil em 12 meses", 1),
    ("distribuicao", "consumidores_acima_do_limite", "Consumidores acima do limite de DEC", 1),
]
COMPARA = re.compile(r"\bconferencia\.(indicadores|graficos)\(")


def nomes(codigo: str) -> tuple[set[str], set[str]]:
    """Os nomes que a célula define ou altera, e os que ela usa de outra célula.

    Lê as instruções já compiladas: variável local de função ou de compreensão não conta, nem
    nome que a própria célula define antes de usar.
    """
    define, usa = set(), set()
    arvore = ast.parse(codigo)
    pilha = [(compile(arvore, "celula", "exec"), True)]
    while pilha:
        bloco, principal = pilha.pop()
        for passo in dis.get_instructions(bloco):
            if passo.opname in ("STORE_NAME", "STORE_GLOBAL") and principal:
                define.add(passo.argval)
            elif passo.opname in ("LOAD_NAME", "LOAD_GLOBAL", "LOAD_FROM_DICT_OR_GLOBALS") and passo.argval not in define:
                usa.add(passo.argval)
        pilha += [(c, False) for c in bloco.co_consts if isinstance(c, types.CodeType)]
    # Escrever numa posição ou num atributo altera o objeto de outra célula.
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Subscript, ast.Attribute)) and not isinstance(no.ctx, ast.Load):
            alvo = no.value
            while isinstance(alvo, (ast.Subscript, ast.Attribute)):
                alvo = alvo.value
            if isinstance(alvo, ast.Name):
                define.add(alvo.id)
    return define, usa


def necessarias(codigos: list[str]) -> list[int]:
    """As células de comparação e, para trás, todas as que elas usam."""
    alvos = [i for i, c in enumerate(codigos) if COMPARA.search(c)]
    if not alvos:
        raise ValueError("nenhuma célula de comparação com o site")
    escolhidas, precisa = set(), set()
    for i in range(max(alvos), -1, -1):
        define, usa = nomes(codigos[i])
        if i in alvos or define & precisa or re.match(r"\s*(import|from)\s", codigos[i]):
            escolhidas.add(i)
            precisa |= usa
    return sorted(escolhidas)


def do_dia(n: nbformat.NotebookNode, commit: str, dia: str | None) -> nbformat.NotebookNode:
    """O notebook só com a conta e a comparação, na versão dos dados e na data pedidas."""
    codigos = [c.source for c in n.cells if c.cell_type == "code"]
    novo = nbformat.v4.new_notebook(cells=[nbformat.v4.new_code_cell(codigos[i]) for i in necessarias(codigos)])
    trocas = {r'^(VERSAO_DOS_DADOS = )"[0-9a-f]{40}"': rf'\g<1>"{commit}"'}
    if dia:
        trocas[r'^(DIA = pd\.Timestamp\()"\d{4}-\d\d-\d\d"'] = rf'\g<1>"{dia}"'
    for padrao, valor in trocas.items():
        feitas = 0
        for c in novo.cells:
            c.source, vezes = re.subn(padrao, valor, c.source, flags=re.M)
            feitas += vezes
        if feitas != 1:
            raise ValueError(f"esperava uma linha {padrao} no notebook, e há {feitas}")
    return novo


def conferir(nome: str, commit: str, dia: str | None, pasta_do_site: Path) -> dict:
    """Roda a conta de um notebook e devolve o que foi comparado."""
    linha = {"notebook": nome, "dia": dia, "commit_dos_dados": commit}
    with tempfile.TemporaryDirectory() as pasta:
        registro = Path(pasta) / "registro.jsonl"
        ambiente = {"METODOS_REGISTRO": str(registro), "METODOS_SITE": str(pasta_do_site)}
        antes = {c: os.environ.get(c) for c in ambiente}
        copia = executar.NOTEBOOKS / f"_diario-{nome}.ipynb"
        try:
            os.environ |= ambiente
            nbformat.write(do_dia(nbformat.read(executar.NOTEBOOKS / f"{nome}.ipynb", as_version=4), commit, dia), copia)
            executar.executar(copia)
        except (CellExecutionError, ValueError) as erro:
            ultima = re.sub(r"\x1b\[[0-9;]*m", "", str(erro)).strip().splitlines()[-1]
            return linha | {"situacao": "falha", "motivo": ultima[:300]}
        finally:
            copia.unlink(missing_ok=True)
            for c, v in antes.items():
                os.environ.pop(c, None) if v is None else os.environ.__setitem__(c, v)
        comparados = [json.loads(t) for t in registro.read_text(encoding="utf-8").splitlines()]
    return linha | {
        "situacao": "igual",
        "valores": sum(c["valores"] for c in comparados),
        "maior_diferenca": max(c["maior_diferenca"] for c in comparados if not c["sorteio"]),
        "_indicadores": {c["item"]: c["refeito"] for c in comparados if "refeito" in c},
    }


def baixar_do_site(pasta: Path, dia: str) -> None:
    """Os quatro painéis e a página do dia, como o leitor os baixa."""
    enderecos = {p: f"paineis/{p}" for p in PAGINAS.values()} | {dia: f"dados/{dia}"}
    for nome, endereco in enderecos.items():
        pedido = urllib.request.Request(f"{SITE}/{endereco}/dados.json", headers={"User-Agent": "asymptora-metodos (+https://github.com/asymptora/metodos)"})
        with urllib.request.urlopen(pedido, timeout=60) as resposta:
            (pasta / f"{nome}.json").write_bytes(resposta.read())


def principal(argumentos: list[str] | None = None) -> int:
    leitor = argparse.ArgumentParser(prog="diario.py", description="Compara a conta dos notebooks com o site.")
    leitor.add_argument("--commit", help="em vez do site no ar, os arquivos calculados neste commit do asymptora/dados")
    leitor.add_argument("--destino", type=Path, default=Path("conferencia/ultima.json"))
    o = leitor.parse_args(argumentos)
    with tempfile.TemporaryDirectory() as temporaria:
        pasta = Path(temporaria)
        raiz = leitura.baixar(o.commit or leitura.ultima_versao())
        dia = max(p.stem for p in (raiz / "dias").glob("[0-9]*.json"))
        if o.commit:
            for pagina in PAGINAS.values():
                (pasta / f"{pagina}.json").write_text(json.dumps(leitura.arquivo_do_site(raiz, pagina)), encoding="utf-8")
            (pasta / f"{dia}.json").write_text(json.dumps(leitura.dia_fechado(raiz, dia)), encoding="utf-8")
        else:
            baixar_do_site(pasta, dia)
        paginas = {nome: json.loads((pasta / f"{p}.json").read_text(encoding="utf-8")) for nome, p in (PAGINAS | {"sin-no-dia": dia}).items()}
        resultados = [conferir(nome, a["commit_dos_dados"], None if nome == "distribuicao" else a["dia"], pasta) for nome, a in paginas.items()]
    refeitos = {r["notebook"]: r.pop("_indicadores", {}) for r in resultados}
    numeros = []
    for nome, item, titulo, casas in NUMEROS:
        if item in refeitos[nome]:
            i = paginas[nome]["indicadores"][item]
            numeros.append({"notebook": nome, "nome": titulo, "na_tela": i["valor"], "refeito": refeitos[nome][item], "unidade": i["unidade"], "casas": casas, "fim": i["periodo"]["fim"]})
    saida = {
        "conferido_em": datetime.now(BRASILIA).isoformat(timespec="seconds"),
        "origem": "arquivos calculados" if o.commit else "site no ar",
        "tolerancia": 1e-6,
        "notebooks": resultados,
        "numeros": numeros,
    }
    o.destino.parent.mkdir(parents=True, exist_ok=True)
    o.destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for r in resultados:
        detalhe = r["motivo"] if r["situacao"] == "falha" else f"{r['valores']} valores, maior diferença {r['maior_diferenca']:.1e}"
        print(f"{r['notebook']}: {r['situacao']}, {detalhe}")
    return 1 if any(r["situacao"] == "falha" for r in resultados) else 0


if __name__ == "__main__":
    sys.exit(principal())
