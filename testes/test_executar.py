"""Um resultado guardado que não é o da execução precisa ser percebido."""

import copy
import unittest

from nbformat import v4

import executar


def notebook(*saidas):
    return v4.new_notebook(cells=[v4.new_code_cell("conta", outputs=list(saidas))])


class Diferenca(unittest.TestCase):
    TABELA = v4.new_output("execute_result", {"text/plain": "PLD médio  65,96"})

    def test_igual_passa(self):
        self.assertIsNone(executar.primeira_diferenca(notebook(self.TABELA), notebook(copy.deepcopy(self.TABELA))))

    def test_numero_mudado_e_percebido(self):
        outra = v4.new_output("execute_result", {"text/plain": "PLD médio  65,97"})
        self.assertIn("65,97", executar.primeira_diferenca(notebook(self.TABELA), notebook(outra)))

    def test_saida_que_sumiu_e_percebida(self):
        self.assertIn("1 saídas guardadas e 0", executar.primeira_diferenca(notebook(self.TABELA), notebook()))

    def test_impresso_em_dois_pedacos_e_o_mesmo_texto(self):
        def sai(texto, nome="stdout"):
            return v4.new_output("stream", name=nome, text=texto)

        inteiro, partido = notebook(sai("um\ndois\n")), notebook(sai("um\n"), sai("dois\n"))
        self.assertIsNone(executar.primeira_diferenca(inteiro, partido))
        self.assertIn("três", executar.primeira_diferenca(inteiro, notebook(sai("um\n"), sai("três\n"))))
        # Aviso no meio é outra saída, e não se mistura com o texto.
        self.assertEqual(len(executar.textos(notebook(sai("um\n"), sai("aviso", "stderr"), sai("dois\n")))), 3)

    def test_figura_e_versoes_da_maquina_nao_contam(self):
        figura = v4.new_output("display_data", {"image/png": "abc", "text/plain": "<Figure size 836x352>"})
        self.assertEqual(executar.textos(notebook(figura)), [])
        ambiente = v4.new_notebook(cells=[v4.new_code_cell(f"print({executar.AMBIENTE})", outputs=[v4.new_output("stream", name="stdout", text="Python 3.12")])])
        self.assertEqual(executar.textos(ambiente), [])


if __name__ == "__main__":
    unittest.main()
