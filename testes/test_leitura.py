"""A leitura precisa recusar versão imprecisa e arquivo mudado depois de baixado."""

import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import pandas as pd

import leitura


def git(pasta: Path, *argumentos: str) -> str:
    return subprocess.run(["git", "-C", str(pasta), "-c", "user.name=teste", "-c", "user.email=teste@exemplo.com", *argumentos], check=True, capture_output=True, text=True).stdout.strip()


class Leitura(unittest.TestCase):
    def setUp(self):
        temporaria = tempfile.TemporaryDirectory()
        self.addCleanup(temporaria.cleanup)
        origem, destino = Path(temporaria.name, "origem"), Path(temporaria.name, "versoes")
        self.serie = origem / "series" / "ons" / "exemplo" / "2026"
        self.serie.mkdir(parents=True)
        (self.serie / "2026-01.csv").write_text("# Fonte: teste\ninstante,valor,qualidade\n2026-01-01T00:00-03:00,1.5,completo\n2026-01-01T01:00-03:00,,completo\n", encoding="utf-8")
        git(origem, "init", "--quiet")
        git(origem, "config", "uploadpack.allowAnySHA1InWant", "true")
        git(origem, "add", ".")
        git(origem, "commit", "--quiet", "-m", "um")
        self.origem, self.commit = origem, git(origem, "rev-parse", "HEAD")
        for nome, valor in (("ENDERECO", str(origem)), ("PASTA", destino)):
            troca = mock.patch.object(leitura, nome, valor)
            troca.start()
            self.addCleanup(troca.stop)

    def test_le_a_versao_pedida_e_nao_a_mais_nova(self):
        (self.serie / "2026-01.csv").write_text("instante,valor,qualidade\n2026-01-01T00:00-03:00,9,completo\n", encoding="utf-8")
        git(self.origem, "commit", "--quiet", "-am", "dois")
        tabela = leitura.ler(leitura.baixar(self.commit), "ons/exemplo")
        self.assertEqual(tabela.valor[0], 1.5)
        self.assertTrue(pd.isna(tabela.valor[1]))
        self.assertEqual((tabela.dia[1], tabela.hora[1]), (pd.Timestamp("2026-01-01"), 1))

    def test_le_a_serie_com_um_arquivo_por_ano(self):
        anual = self.origem / "series" / "aneel" / "exemplo"
        anual.mkdir(parents=True)
        for ano in (2025, 2026):
            (anual / f"{ano}.csv").write_text(f"# Fonte: teste\nperiodo,uf,valor\n{ano}-01,NA,{ano}\n", encoding="utf-8")
        git(self.origem, "add", ".")
        git(self.origem, "commit", "--quiet", "-m", "anual")
        raiz = leitura.baixar(git(self.origem, "rev-parse", "HEAD"))
        self.assertEqual(list(leitura.ler(raiz, "aneel/exemplo").valor), [2025, 2026])
        self.assertEqual(list(leitura.ler(raiz, "aneel/exemplo", desde=2026).uf), ["NA"])

    def test_commit_curto_e_recusado(self):
        with self.assertRaisesRegex(ValueError, "40 caracteres"):
            leitura.baixar(self.commit[:7])

    def test_arquivo_mudado_depois_de_baixado_e_recusado(self):
        raiz = leitura.baixar(self.commit)
        arquivo = raiz / "series" / "ons" / "exemplo" / "2026" / "2026-01.csv"
        arquivo.write_text(arquivo.read_text(encoding="utf-8").replace("1.5", "1.6"), encoding="utf-8")
        with self.assertRaisesRegex(RuntimeError, "arquivo mudado"):
            leitura.baixar(self.commit)

    def test_instante_sem_o_fuso_de_brasilia_e_recusado(self):
        raiz = leitura.baixar(self.commit)
        (raiz / "series" / "ons" / "exemplo" / "2026" / "2026-02.csv").write_text("instante,valor\n2026-02-01T00:00Z,1\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "fora do horário"):
            leitura.ler(raiz, "ons/exemplo")


if __name__ == "__main__":
    unittest.main()
