"""A comparação só vale se perceber o erro. Cada teste põe um erro de propósito."""

import copy
import unittest

import conferencia

SITE = {
    "indicadores": {
        "a": {"valor": 1.5, "referencia": {"minimo": 1.0, "mediana": 2.0, "maximo": 3.0, "amostra": 3, "posicao": {"percentil": 33.333333}}},
        "b": {"valor": 7.0},
    },
    "graficos": {"g": {"series": [{"id": "x", "valores": [1.0, None, 3.0]}]}},
}
CERTO = {"a": {"valor": 1.5, "minimo": 1.0, "mediana": 2.0, "maximo": 3.0, "amostra": 3, "percentil": 100 / 3}, "b": {"valor": 7.0}}


class Indicadores(unittest.TestCase):
    def test_iguais_passam(self):
        quadro = conferencia.indicadores(SITE, CERTO)
        self.assertEqual(list(quadro["valores"]), [6, 1])

    def test_cada_campo_errado_para(self):
        for campo in CERTO["a"]:
            errado = copy.deepcopy(CERTO)
            errado["a"][campo] += 0.00001
            with self.subTest(campo), self.assertRaisesRegex(AssertionError, "diferença"):
                conferencia.indicadores(SITE, errado)

    def test_indicador_esquecido_para(self):
        with self.assertRaisesRegex(AssertionError, "só de um lado"):
            conferencia.indicadores(SITE, {"a": CERTO["a"]})


class Graficos(unittest.TestCase):
    def test_iguais_passam(self):
        self.assertEqual(conferencia.graficos(SITE, {"g": {"x": [1.0, float("nan"), 3.0]}}).loc["g", "vazios"], 1)

    def test_erros_param(self):
        casos = {
            "um ponto": ({"g": {"x": [1.0, None, 3.00001]}}, "diferença"),
            "vazio que virou zero": ({"g": {"x": [1.0, 0.0, 3.0]}}, "vazio de um lado só"),
            "valor que sumiu": ({"g": {"x": [1.0, None, None]}}, "vazio de um lado só"),
            "um ponto a menos": ({"g": {"x": [1.0, None]}}, "2 valores refeitos e 3"),
            "série esquecida": ({"g": {}}, "séries"),
            "gráfico esquecido": ({}, "só de um lado"),
        }
        for nome, (refeitos, motivo) in casos.items():
            with self.subTest(nome), self.assertRaisesRegex(AssertionError, motivo):
                conferencia.graficos(SITE, refeitos)


    def test_tolerancia_vale_so_para_a_serie_pedida(self):
        site = {"indicadores": {}, "graficos": {"g": {"series": [{"id": "x", "valores": [1.0]}, {"id": "y", "valores": [1.0]}]}}}
        conferencia.graficos(site, {"g": {"x": [1.2], "y": [1.0]}}, {("g", "x"): 0.3})
        with self.assertRaisesRegex(AssertionError, "g, y"):
            conferencia.graficos(site, {"g": {"x": [1.2], "y": [1.2]}}, {("g", "x"): 0.3})
        with self.assertRaisesRegex(AssertionError, "não existe"):
            conferencia.graficos(site, {"g": {"x": [1.0], "y": [1.0]}}, {("g", "z"): 0.3})


class Texto(unittest.TestCase):
    def test_numero_que_arredonda_igual_passa(self):
        self.assertEqual(len(conferencia.texto([("n", 57.59, 57.5939, 2)])), 1)

    def test_numero_errado_para(self):
        with self.assertRaisesRegex(AssertionError, "o texto diz 57.6"):
            conferencia.texto([("n", 57.6, 57.5939, 2)])


if __name__ == "__main__":
    unittest.main()
