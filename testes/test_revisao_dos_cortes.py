"""O cálculo do registro segue a regra escrita, com dias inventados."""

import importlib.util
import unittest
from datetime import date, timedelta
from math import comb
from pathlib import Path

import pandas as pd

CAMINHO = Path(__file__).resolve().parent.parent / "registros" / "revisao_dos_cortes.py"
_molde = importlib.util.spec_from_file_location("revisao_dos_cortes", CAMINHO)
registro = importlib.util.module_from_spec(_molde)
_molde.loader.exec_module(registro)

DEPOSITO = date(2030, 1, 1)


def quando(dia: date, depois: int, hora: str = "13:07") -> pd.Timestamp:
    return pd.Timestamp(f"{dia + timedelta(days=depois)} {hora}", tz=registro.FUSO)


def tabela(mudancas: list[float], pular: tuple[int, ...] = ()) -> pd.DataFrame:
    """Um dia para cada mudança, com a eólica em 100 e a solar em 50 na primeira coleta."""
    linhas = []
    for i, mudanca in enumerate(mudancas, start=1):
        dia = DEPOSITO + timedelta(days=i)
        if i in pular:
            continue
        for fonte, valor in (("eolica", 100.0), ("solar", 50.0)):
            linhas.append((dia.isoformat(), fonte, quando(dia, 1), valor, valor))
        if mudanca:
            linhas.append((dia.isoformat(), "eolica", quando(dia, 8, "21:40"), 100 + mudanca, 100 + mudanca))
        linhas.append((dia.isoformat(), "eolica", quando(dia, 9), 999.0, 999.0))
    return pd.DataFrame(linhas, columns=["data", "fonte", "coletado_em", "valor_mwh", "valor_final_mwh"])


def revisoes(arquivos: list[tuple]) -> pd.DataFrame:
    """As linhas de revisoes/ para cada arquivo mudado: duas séries, com três grandezas cada uma."""
    linhas = [(momento, fonte, serie, arquivo, dias, grandeza) for momento, fonte, arquivo, dias in arquivos for serie in ("cortes-horario", "cortes-usina-diario") for grandeza in "abc"]
    return pd.DataFrame(linhas, columns=["detectada_em", "conjunto", "serie", "arquivo", "dias_alterados", "grandeza"])


DEPOIS = quando(DEPOSITO, 90)


class Registro(unittest.TestCase):
    def test_conta_so_a_alta_ate_o_setimo_dia(self):
        dias, fora = registro.amostra(tabela([1.0] * 20 + [0.0] * 5 + [-1.0] * 5), DEPOSITO, DEPOIS)
        self.assertEqual((len(dias), fora), (30, []))
        self.assertEqual(int(dias.total_subiu.sum()), 20, "o valor do oitavo dia não entra, e dia sem mudança não subiu")
        self.assertEqual(int(dias.solar_subiu.sum()), 0)

    def test_o_dia_do_deposito_fica_fora(self):
        dias, _ = registro.amostra(tabela([1.0] * 30), DEPOSITO, DEPOIS)
        self.assertEqual((dias.data.min(), dias.data.max()), (date(2030, 1, 2), date(2030, 1, 31)))

    def test_dia_sem_primeira_coleta_e_trocado_pelo_seguinte(self):
        dias, fora = registro.amostra(tabela([1.0] * 31, pular=(4,)), DEPOSITO, DEPOIS)
        self.assertEqual((len(dias), fora), (30, [date(2030, 1, 5)]))
        self.assertEqual(dias.data.max(), date(2030, 2, 1))

    def test_recusa_a_conta_antes_da_hora(self):
        with self.assertRaises(registro.AmostraIncompleta):
            registro.amostra(tabela([1.0] * 30), DEPOSITO, quando(date(2030, 1, 31), 8, "23:59"))
        registro.amostra(tabela([1.0] * 30), DEPOSITO, quando(date(2030, 1, 31), 9, "00:00"))

    def test_primeira_coleta_espera_o_valor_final_das_duas_fontes(self):
        dia = date(2030, 1, 2)
        valores = pd.DataFrame([
            (dia.isoformat(), "eolica", quando(dia, 1), 100.0, None),
            (dia.isoformat(), "solar", quando(dia, 1), 50.0, 50.0),
            (dia.isoformat(), "eolica", quando(dia, 1, "21:40"), 100.0, 90.0),
        ], columns=["data", "fonte", "coletado_em", "valor_mwh", "valor_final_mwh"])
        medido = registro.medir(valores, dia, DEPOIS)
        self.assertEqual((medido["primeira_coleta"], medido["total_primeiro"]), (quando(dia, 1, "21:40"), 140.0))
        self.assertFalse(medido["total_subiu"])

    def test_republicacao_geral_marca_so_os_dias_abertos(self):
        dias, _ = registro.amostra(tabela([1.0] * 30), DEPOSITO, DEPOIS)
        # O ONS publica um arquivo por mês e por fonte, e cada linha de revisoes/ é de um arquivo e de uma grandeza.
        geral = [(quando(date(2030, 1, 10), 0), fonte, f"{fonte}_2029_{mes:02d}", 20) for fonte in ("eolica", "solar") for mes in (11, 12)]
        marcados = dias.data[registro.com_republicacao_geral(dias, revisoes(geral))]
        self.assertEqual((marcados.min(), marcados.max()), (date(2030, 1, 2), date(2030, 1, 8)))

    def test_um_mes_inteiro_sozinho_nao_e_republicacao_geral(self):
        dias, _ = registro.amostra(tabela([1.0] * 30), DEPOSITO, DEPOIS)
        momento = quando(date(2030, 1, 10), 0)
        um_mes = revisoes([(momento, fonte, f"{fonte}_2029_12", 31) for fonte in ("eolica", "solar")])
        self.assertFalse(registro.com_republicacao_geral(dias, um_mes).any(), "as duas fontes, as duas grandezas e a série por usina repetem os mesmos dias")

    def test_a_regra_e_a_do_texto(self):
        self.assertEqual([registro.decidir(n) for n in (19, 20)], ["a hipótese não se sustenta", "a hipótese se sustenta"])
        texto = CAMINHO.with_name("revisao-dos-cortes.md").read_text(encoding="utf-8")

        def chance(minimo: int, p: float = 0.5) -> str:
            valor = sum(comb(30, k) * p**k * (1 - p) ** (30 - k) for k in range(minimo, 31))
            return f"{100 * valor:.1f}%".replace(".", ",")

        self.assertIn(f"ocorreria em {chance(20)} das vezes", texto)
        self.assertIn(f"Com 19, seriam {chance(19)}", texto)
        for p, escrito in ((0.8, "97%"), (0.7, "73%"), (0.6, "29%")):
            self.assertEqual(f"{float(chance(20, p)[:-1].replace(',', '.')):.0f}%", escrito)
            self.assertIn(escrito, texto)


if __name__ == "__main__":
    unittest.main()
