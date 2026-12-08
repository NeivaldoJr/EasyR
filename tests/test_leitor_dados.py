import os
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from GUI.leitor_dados import LeitorPlanilha, _chave_ordenacao_natural
from tests.r_helper import DADOS_EXEMPLO_DIR


class TestLeitorPlanilha(unittest.TestCase):
    def test_leitura_csv_virgula_decimal_e_colunas_numericas(self):
        leitor = LeitorPlanilha()
        caminho = os.path.join(DADOS_EXEMPLO_DIR, "dbc_dic_exemplo.csv")
        leitor.carregar_arquivo(caminho)
        info = leitor.exportar_para_interface(incluir_linhas=True)

        self.assertTrue(info["ok"])
        self.assertEqual(info["total_linhas"], 16)
        self.assertEqual(info["total_colunas"], 4)

        mapa_cols = {c["nome"]: c for c in info["colunas"]}
        self.assertFalse(mapa_cols["Tratamento"]["numerica"])
        self.assertTrue(mapa_cols["Produtividade"]["numerica"])
        self.assertTrue(mapa_cols["Altura_cm"]["numerica"])
        self.assertEqual(mapa_cols["Produtividade"]["nulos"], 0)

    def test_deteccao_celulas_vazias_em_parcela_perdida(self):
        leitor = LeitorPlanilha()
        caminho = os.path.join(DADOS_EXEMPLO_DIR, "dbc_parcela_perdida.csv")
        leitor.carregar_arquivo(caminho)
        info = leitor.exportar_para_interface(incluir_linhas=False)

        mapa_cols = {c["nome"]: c for c in info["colunas"]}
        self.assertEqual(mapa_cols["Produtividade"]["nulos"], 2)
        self.assertTrue(mapa_cols["Produtividade"]["numerica"])

    def test_ordenacao_natural(self):
        brutos = ["T10", "T2", "T1", "T11", "Controle"]
        ordenados = sorted(brutos, key=_chave_ordenacao_natural)
        self.assertEqual(ordenados, ["Controle", "T1", "T2", "T10", "T11"])


if __name__ == "__main__":
    unittest.main()
