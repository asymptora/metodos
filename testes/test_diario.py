"""A conferência diária: que células ela roda, o que ela troca e quando ela falha."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import nbformat
from nbformat import v4

import conferencia
import diario
import leitura

VERSAO = "a" * 40


class Celulas(unittest.TestCase):
    def test_nomes_de_outra_celula(self):
        define, usa = diario.nomes("total = sum(x * peso for x in valores)\ntotal += 1\ndef f(a):\n    local = a\n    return local + base")
        self.assertEqual(define, {"total", "f"})
        self.assertEqual(usa, {"sum", "peso", "valores", "base"})

    def test_escrever_numa_posicao_altera_o_objeto(self):
        self.assertIn("tabela", diario.nomes("tabela.loc[3, 'a'] = 1")[0])
        self.assertIn("quadro", diario.nomes("quadro['a']['b'] = 1")[0])

    def test_so_o_que_a_comparacao_usa(self):
        codigos = ["import pandas as pd", "dados = ler()", "figura = desenha(dados)", "conta = dados + 1", "conta[0] = 2", "sobra = conta * 9", "conferencia.graficos(site, conta)", "depois = 1"]
        self.assertEqual(diario.necessarias(codigos), [0, 1, 3, 4, 6])
        with self.assertRaises(ValueError):
            diario.necessarias(["a = 1"])

    def test_os_cinco_notebooks_aceitam_outra_versao_e_outra_data(self):
        for caminho in sorted(diario.executar.NOTEBOOKS.glob("[a-z]*.ipynb")):
            with self.subTest(caminho.stem):
                n = nbformat.read(caminho, as_version=4)
                dia = None if caminho.stem == "distribuicao" else "2027-06-15"
                codigo = "\n".join(c.source for c in diario.do_dia(n, VERSAO, dia).cells)
                self.assertIn(f'VERSAO_DOS_DADOS = "{VERSAO}"', codigo)
                self.assertNotIn("conferencia.texto(", codigo)
                if dia:
                    self.assertIn(f'DIA = pd.Timestamp("{dia}")', codigo)

    def test_notebook_sem_a_linha_da_versao_e_recusado(self):
        n = v4.new_notebook(cells=[v4.new_code_cell("conferencia.graficos(1, 2)")])
        with self.assertRaisesRegex(ValueError, "VERSAO_DOS_DADOS"):
            diario.do_dia(n, VERSAO, None)


class Registro(unittest.TestCase):
    def test_anota_o_que_comparou_e_marca_o_sorteio(self):
        site = {"indicadores": {"i": {"valor": 2.0}}, "graficos": {g: {"series": [{"id": "s", "valores": [1.0, None]}]} for g in ("a", "b")}}
        with tempfile.TemporaryDirectory() as pasta, mock.patch.dict("os.environ", {"METODOS_REGISTRO": f"{pasta}/r"}):
            conferencia.indicadores(site, {"i": {"valor": 2.0000001}})
            conferencia.graficos(site, {g: {"s": [1.0, None]} for g in ("a", "b")}, {("b", "s"): 0.1})
            linhas = [json.loads(t) for t in Path(pasta, "r").read_text().splitlines()]
        self.assertEqual([(x["item"], x["valores"], x["sorteio"]) for x in linhas], [("i", 1, False), ("a", 2, False), ("b", 2, True)])
        self.assertEqual(linhas[0]["refeito"], 2.0000001)

    def test_na_conferencia_diaria_o_arquivo_vem_da_pasta_do_site(self):
        with tempfile.TemporaryDirectory() as pasta, mock.patch.dict("os.environ", {"METODOS_SITE": pasta}):
            Path(pasta, "preco.json").write_text('{"dia": "x"}')
            self.assertEqual(leitura.arquivo_do_site(Path("nao-existe"), "preco"), {"dia": "x"})


class Resultado(unittest.TestCase):
    def test_conta_que_para_vira_falha_com_o_motivo(self):
        ruim = v4.new_notebook(cells=[v4.new_code_cell(f'VERSAO_DOS_DADOS = "{VERSAO}"\nassert False, "não bate"\nconferencia.graficos(1, 2)')])
        with tempfile.TemporaryDirectory() as pasta:
            with mock.patch.object(diario.executar, "NOTEBOOKS", Path(pasta)):
                nbformat.write(ruim, Path(pasta, "ruim.ipynb"))
                r = diario.conferir("ruim", VERSAO, None, Path(pasta))
            self.assertEqual((r["situacao"], r["motivo"]), ("falha", "AssertionError: não bate"))
            self.assertEqual([p.name for p in Path(pasta).iterdir()], ["ruim.ipynb"], "a cópia de trabalho sai")

    def test_os_numeros_da_pagina_metodo(self):
        self.assertEqual(len(diario.NUMEROS), 8)
        self.assertEqual({n for n, *_ in diario.NUMEROS}, set(diario.PAGINAS))


if __name__ == "__main__":
    unittest.main()
