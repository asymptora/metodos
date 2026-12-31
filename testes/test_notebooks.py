"""A forma dos notebooks: o modelo aprovado, a independência do cálculo e a execução guardada."""

import re
import unittest
from pathlib import Path

import nbformat

NOTEBOOKS = sorted((Path(__file__).resolve().parent.parent / "notebooks").glob("*.ipynb"))
SECOES = ["Pergunta", "Leitura dos dados", "Checagem dos dados", "Fórmulas e cálculo", "Resultados", "Comparação com o site", "Sensibilidade", "Limites", "Ambiente e referências"]


class Notebooks(unittest.TestCase):
    def cada(self):
        self.assertTrue(NOTEBOOKS)
        for caminho in NOTEBOOKS:
            with self.subTest(caminho.stem):
                n = nbformat.read(caminho, as_version=4)
                nbformat.validate(n)
                yield n, "\n".join(c.source for c in n.cells if c.cell_type == "code"), "\n".join(c.source for c in n.cells if c.cell_type == "markdown")

    def test_as_nove_secoes_na_ordem(self):
        for _, _, texto in self.cada():
            self.assertEqual(re.findall(r"^## \d\. (.+)$", texto, re.M), SECOES)

    def test_responsavel_versao_e_resumo_no_comeco(self):
        for n, _, _ in self.cada():
            for parte in ("Responsáve", "Versão dos dados", "Versão do notebook", "**Objetivo.**", "**Método.**", "**Resultados.**", "**Conclusão.**"):
                self.assertIn(parte, n.cells[0].source)

    def test_nao_usa_o_calculo_do_site(self):
        for _, codigo, _ in self.cada():
            self.assertNotRegex(codigo, r"(?m)^\s*(import|from)\s+indicadores|import_module|runpy|\bexec\(")

    def test_versao_exata_dos_dados(self):
        for _, codigo, _ in self.cada():
            self.assertRegex(codigo, r'VERSAO_DOS_DADOS = "[0-9a-f]{40}"')

    def test_compara_com_o_site_e_confere_o_texto(self):
        for _, codigo, _ in self.cada():
            for conta in ("conferencia.indicadores(", "conferencia.graficos(", "conferencia.texto("):
                self.assertIn(conta, codigo)

    def test_foi_executado_inteiro_e_na_ordem(self):
        for n, _, _ in self.cada():
            celulas = [c for c in n.cells if c.cell_type == "code"]
            self.assertEqual([c.execution_count for c in celulas], list(range(1, len(celulas) + 1)))
            self.assertFalse([s for c in celulas for s in c.outputs if s.output_type == "error" or s.get("name") == "stderr"])

    def test_sem_travessao_nem_caminho_da_maquina(self):
        for n, _, _ in self.cada():
            escrito = nbformat.writes(n)
            self.assertNotIn("\u2014", escrito)
            self.assertNotIn("\\u2014", escrito)
            self.assertNotRegex(escrito, r"/home/|/Users/|C:\\\\")


if __name__ == "__main__":
    unittest.main()
