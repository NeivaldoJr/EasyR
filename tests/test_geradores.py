import os
import re
import shutil
import subprocess
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import RSTS
from GUI.catalogo_analises import CATALOGO_ANALISES
from RSTS.base import montar_paleta_r, obter_config_grafico, validar_alfa
from tests.r_helper import encontrar_rscript


FATORES_PADRAO = {
    "tratamento": "Tratamento",
    "bloco": "Bloco",
    "linha": "Linha",
    "coluna": "Coluna",
    "fator_a": "Cultivar",
    "fator_b": "Adubacao",
    "parcela": "Cultivar",
    "subparcela": "Adubacao",
    "dose": "Dose",
    "controle": "Controle",
}


class TestValidacoesESeguranca(unittest.TestCase):
    def test_validar_alfa_rejeita_valores_invalidos_e_injecao(self):
        for invalido in ('0.05; system("calc")', 0, -0.05, 0.51, True, False, float("nan"), float("inf"), "abc"):
            with self.subTest(alfa=invalido):
                with self.assertRaises(ValueError):
                    validar_alfa(invalido)

    def test_validar_alfa_aceita_valores_validos(self):
        self.assertEqual(validar_alfa("0,05"), 0.05)
        self.assertEqual(validar_alfa(0.01), 0.01)
        self.assertEqual(validar_alfa(0.10), 0.10)
        self.assertEqual(validar_alfa(None), 0.05)

    def test_paleta_e_cor_texto_bloqueiam_injecao(self):
        pal = montar_paleta_r(['#112233"); system("calc', "#AABBCC", "invalido"])
        self.assertEqual(pal, 'c("#AABBCC")')
        cfg = obter_config_grafico({"grafico_config": {"cor_texto": '#000000"); quit("no'}})
        self.assertEqual(cfg["cor_texto"], "#000000")


class TestRegrasEstatisticasEGeracao(unittest.TestCase):
    def test_formula_bloco_antes_de_tratamento_em_dbc(self):
        for aid in ("DBC", "TUKEY", "SCOTT_KNOTT", "SCHEFFE"):
            with self.subTest(analise=aid):
                script = RSTS.gerar_script_r({
                    "analise_id": aid,
                    "caminho_arquivo": "C:/dados/teste.xlsx",
                    "respostas": ["Produtividade"],
                    "fatores": FATORES_PADRAO,
                })
                self.assertIn("Valor_Y ~ Bloco + Tratamento", script)
                self.assertNotIn("Tratamento + Bloco", script)

        script_dun = RSTS.gerar_script_r({
            "analise_id": "DUNNETT",
            "caminho_arquivo": "C:/dados/teste.xlsx",
            "respostas": ["Produtividade"],
            "fatores": FATORES_PADRAO,
        })
        self.assertIn("Valor_Y ~ Bloco + Trat_Dunnett", script_dun)
        self.assertNotIn("Trat_Dunnett + Bloco", script_dun)

    def test_dunnett_reprodutivel_e_estrelas_condicionadas_ao_alfa(self):
        script = RSTS.gerar_script_r({
            "analise_id": "DUNNETT",
            "caminho_arquivo": "C:/dados/teste.xlsx",
            "respostas": ["Produtividade"],
            "fatores": FATORES_PADRAO,
        })
        self.assertIn("set.seed(2026)", script)
        self.assertIn('ifelse(p_vals > alfa, "ns"', script)

    def test_sem_dependencies_true_e_com_data_hora_local_no_salvamento(self):
        for aid in RSTS.GERADORES:
            with self.subTest(analise=aid):
                script = RSTS.gerar_script_r({
                    "analise_id": aid,
                    "caminho_arquivo": "C:/dados/teste.xlsx",
                    "respostas": ["V1", "V2"],
                    "fatores": FATORES_PADRAO,
                })
                self.assertNotIn("dependencies = TRUE", script)
                self.assertIn("citation()", script)
                if aid != "DESCRITIVA":
                    self.assertIn('format(Sys.time(), "%Y-%m-%d_%H-%M-%S")', script)
                    self.assertIn("if (file.exists(arq))", script)

    def test_novos_recursos_estatisticos_completos(self):
        for aid in ("DIC", "DBC", "TUKEY", "SCOTT_KNOTT", "SCHEFFE", "DUNNETT", "FATORIAL", "SUBDIVIDIDA", "REGRESSAO"):
            with self.subTest(analise=aid):
                script = RSTS.gerar_script_r({
                    "analise_id": aid,
                    "caminho_arquivo": "C:/dados/teste.xlsx",
                    "respostas": ["Produtividade"],
                    "fatores": FATORES_PADRAO,
                })
                self.assertIn("calc_levene_bf_easyr", script)
                self.assertIn("sugerir_boxcox_easyr", script)

        sc_dic = RSTS.gerar_script_r({"analise_id": "DIC", "caminho_arquivo": "C:/d/t.xlsx", "respostas": ["Y"], "fatores": FATORES_PADRAO})
        self.assertIn("kruskal.test", sc_dic)

        sc_dbc = RSTS.gerar_script_r({"analise_id": "DBC", "caminho_arquivo": "C:/d/t.xlsx", "respostas": ["Y"], "fatores": FATORES_PADRAO})
        self.assertIn("friedman.test", sc_dbc)

        sc_fat = RSTS.gerar_script_r({"analise_id": "FATORIAL", "caminho_arquivo": "C:/d/t.xlsx", "respostas": ["Y"], "fatores": FATORES_PADRAO})
        self.assertIn("resultados_anova_desdobramento_fat", sc_fat)

        sc_sub_dic = RSTS.gerar_script_r({
            "analise_id": "SUBDIVIDIDA",
            "delineamento_base": "DIC",
            "caminho_arquivo": "C:/d/t.xlsx",
            "respostas": ["Y"],
            "fatores": FATORES_PADRAO,
        })
        self.assertIn("Valor_Y ~ Parcela + Parcela:Bloco + Subparcela + Parcela:Subparcela", sc_sub_dic)

        sc_reg = RSTS.gerar_script_r({"analise_id": "REGRESSAO", "caminho_arquivo": "C:/d/t.xlsx", "respostas": ["Y"], "fatores": FATORES_PADRAO})
        self.assertIn('grau_forcar == "AUTO" && grau_escolhido == 3', sc_reg)
        self.assertIn("ajustar_nao_linear_easyr", sc_reg)

        sc_dql = RSTS.gerar_script_r({"analise_id": "DQL", "caminho_arquivo": "C:/d/t.xlsx", "respostas": ["Y"], "fatores": FATORES_PADRAO})
        self.assertIn("Valor_Y ~ Linha + Coluna + Tratamento", sc_dql)
        self.assertIn("Media_Ajustada_LSMeans", sc_dql)

        for aid in ("DQL", "FATORIAL", "SUBDIVIDIDA"):
            sc_sk = RSTS.gerar_script_r({
                "analise_id": aid,
                "teste_medias": "scott_knott",
                "caminho_arquivo": "C:/d/t.xlsx",
                "respostas": ["Y"],
                "fatores": FATORES_PADRAO,
            })
            self.assertIn("sk_agrupamento_easyr", sc_sk)

        for aid in ("DIC", "DESCRITIVA", "DQL"):
            sc_xlsx = RSTS.gerar_script_r({
                "analise_id": aid,
                "caminho_arquivo": "C:/d/t.xlsx",
                "respostas": ["Y"],
                "fatores": FATORES_PADRAO,
                "grafico_config": {"exportar_tabelas": "xlsx"},
            })
            self.assertIn("writexl", sc_xlsx)
            self.assertIn("write_xlsx", sc_xlsx)

            sc_csv = RSTS.gerar_script_r({
                "analise_id": aid,
                "caminho_arquivo": "C:/d/t.xlsx",
                "respostas": ["Y"],
                "fatores": FATORES_PADRAO,
                "grafico_config": {"exportar_tabelas": "csv"},
            })
            self.assertNotIn("writexl", sc_csv)
            self.assertIn("write.csv2", sc_csv)

    def test_planilha_modelo_todas_as_analises(self):
        from GUI.api import gerar_dataframe_modelo

        pasta_tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tmp_modelos")
        os.makedirs(pasta_tmp, exist_ok=True)
        try:
            for item in CATALOGO_ANALISES:
                aid = item["id"]
                with self.subTest(analise=aid):
                    df = gerar_dataframe_modelo(aid)
                    self.assertGreaterEqual(len(df), 12)
                    self.assertGreaterEqual(len(df.columns), 3)
            arq_xlsx = os.path.join(pasta_tmp, "modelo_dql.xlsx")
            gerar_dataframe_modelo("DQL").to_excel(arq_xlsx, index=False, sheet_name="Dados")
            self.assertTrue(os.path.isfile(arq_xlsx))
        finally:
            shutil.rmtree(pasta_tmp, ignore_errors=True)

    def test_catalogo_e_dicas_interface_completos_nos_4_idiomas(self):
        for item in CATALOGO_ANALISES:
            for campo in ("categoria", "nome", "subtitulo", "descricao"):
                for suf in ("", "_en", "_es", "_de"):
                    self.assertTrue(item.get(campo + suf), f"Faltando {campo}{suf} em {item['id']}")

        caminho_html = os.path.join(ROOT_DIR, "GUI", "interface.html")
        with open(caminho_html, "r", encoding="utf-8") as f:
            html = f.read()
        tips = re.findall(r'<span class="help-tip"[^>]*>', html)
        self.assertGreaterEqual(len(tips), 40)
        for tip in tips:
            self.assertIn("data-help=", tip)
            self.assertIn("data-help-en=", tip)
            self.assertIn("data-help-es=", tip)
            self.assertIn("data-help-de=", tip)

    def test_parse_r_todos_os_geradores_em_4_idiomas(self):
        rscript = encontrar_rscript()
        if not rscript:
            self.skipTest("Rscript não encontrado na máquina para validação de parse R.")

        variantes = [(aid, dict(FATORES_PADRAO), {}) for aid in RSTS.GERADORES]
        variantes.append(("DQL_SK", dict(FATORES_PADRAO), {"analise_id": "DQL", "teste_medias": "scott_knott", "grafico_config": {"exportar_tabelas": "xlsx"}}))
        variantes.append(("FATORIAL_3", dict(FATORES_PADRAO, fator_c="C"), {"analise_id": "FATORIAL", "delineamento_base": "DBC", "teste_medias": "scott_knott"}))
        variantes.append(("SUBDIVIDIDA_DIC", dict(FATORES_PADRAO), {"analise_id": "SUBDIVIDIDA", "delineamento_base": "DIC", "teste_medias": "scott_knott"}))
        variantes.append(("REGRESSAO_GRP", dict(FATORES_PADRAO, agrupador="Cultivar"), {"analise_id": "REGRESSAO", "delineamento_base": "DBC"}))
        variantes.append(("REGRESSAO_PLATO", dict(FATORES_PADRAO), {"analise_id": "REGRESSAO", "grau_regressao": "plato", "grafico_config": {"exportar_tabelas": "csv"}}))
        variantes.append(("REGRESSAO_LOGISTICO", dict(FATORES_PADRAO), {"analise_id": "REGRESSAO", "grau_regressao": "logistico", "grafico_config": {"exportar_tabelas": "xlsx"}}))
        variantes.append(("AGRUP_AMBOS", dict(FATORES_PADRAO), {"analise_id": "AGRUPAMENTO", "modo_entidade": "ambos"}))
        variantes.append(("NORM_PAREADO", dict(FATORES_PADRAO), {"analise_id": "NORMALIDADE", "modo_teste_t": "pareado"}))

        pasta_tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tmp_parse")
        os.makedirs(pasta_tmp, exist_ok=True)
        try:
            for tag, fat, extra in variantes:
                aid = extra.get("analise_id", tag)
                for lang in ("pt", "en", "es", "de"):
                    cfg = {
                        "analise_id": aid,
                        "caminho_arquivo": "C:/dados/teste.xlsx",
                        "aba": "Plan1",
                        "respostas": ["Produtividade", 'Altura "cm"'],
                        "alfa": 0.05,
                        "fatores": fat,
                        "cores_graficos": ["#F2A33A", "#2E7D6B"],
                        "idioma": lang,
                        **extra,
                    }
                    script = RSTS.gerar_script_r(cfg)
                    arq = os.path.join(pasta_tmp, f"{tag}_{lang}.R")
                    with open(arq, "w", encoding="utf-8") as f:
                        f.write(script)

            pasta_r = pasta_tmp.replace("\\", "/")
            r_cmd = (
                f'arqs <- list.files("{pasta_r}", pattern = "\\\\.R$", full.names = TRUE); '
                'for (a in arqs) parse(file = a, encoding = "UTF-8"); '
                'cat(length(arqs))'
            )
            res = subprocess.run([rscript, "-e", r_cmd], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, f"Erro de parse no R: {res.stderr}")
            self.assertEqual(res.stdout.strip(), str(len(variantes) * 4))
        finally:
            shutil.rmtree(pasta_tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main()
