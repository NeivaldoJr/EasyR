import os
import shutil
import subprocess
import sys
import unittest

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import RSTS
from tests.r_helper import DADOS_EXEMPLO_DIR, encontrar_rscript, pacotes_r_disponiveis


class TestGoldenR(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rscript = encontrar_rscript()
        if not cls.rscript:
            raise unittest.SkipTest("Rscript não encontrado na máquina.")
        cls.pacotes_ok = pacotes_r_disponiveis(
            cls.rscript, ["agricolae", "ggplot2", "ScottKnott", "multcomp"]
        )
        cls.pasta_tmp = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_tmp_golden")
        os.makedirs(cls.pasta_tmp, exist_ok=True)

    @classmethod
    def tearDownClass(cls):
        if hasattr(cls, "pasta_tmp"):
            shutil.rmtree(cls.pasta_tmp, ignore_errors=True)

    def _rodar_script_r(self, nome: str, script: str, checagem_extra: str = "") -> subprocess.CompletedProcess:
        arq = os.path.join(self.pasta_tmp, f"{nome}.R")
        with open(arq, "w", encoding="utf-8") as f:
            f.write(script)
            if checagem_extra:
                f.write("\n" + checagem_extra + "\n")
        return subprocess.run([self.rscript, arq], capture_output=True, text=True)

    def test_golden_descritiva_csv_base_r(self):
        csv_path = os.path.join(DADOS_EXEMPLO_DIR, "dbc_dic_exemplo.csv")
        script = RSTS.gerar_script_r({
            "analise_id": "DESCRITIVA",
            "caminho_arquivo": csv_path,
            "fatores": {"tratamento": "Tratamento"},
            "respostas": ["Produtividade"],
            "alfa": 0.05,
            "idioma": "pt",
        })
        checagem = (
            'tab <- resultados_descritiva[["Produtividade"]]\n'
            'm_ctrl <- tab$Media[tab$Grupo == "Controle"]\n'
            'm_t2 <- tab$Media[tab$Grupo == "T2"]\n'
            'stopifnot(abs(m_ctrl - 12.55) < 1e-3)\n'
            'stopifnot(abs(m_t2 - 24.825) < 1e-3)\n'
            'cat("GOLDEN_DESCRITIVA_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_descritiva", script, checagem)
        self.assertEqual(res.returncode, 0, f"Erro no R:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_DESCRITIVA_OK", res.stdout)

    def test_golden_levene_e_boxcox_base_r(self):
        from RSTS.base import montar_helpers_pressupostos_r
        helpers_r = "\n".join(montar_helpers_pressupostos_r({"idioma": "pt"}))
        script = (
            helpers_r
            + "\nset.seed(42)\n"
            + "g <- factor(rep(c('T1', 'T2', 'T3'), each = 6))\n"
            + "y <- c(exp(rnorm(6, 1, 0.2)), exp(rnorm(6, 2, 0.2)), exp(rnorm(6, 3, 0.2)))\n"
            + "lev <- calc_levene_bf_easyr(y, g)\n"
            + "stopifnot(is.finite(lev$F_val) && is.finite(lev$p))\n"
            + "mod <- aov(y ~ g)\n"
            + "lam <- sugerir_boxcox_easyr(mod)\n"
            + "stopifnot(is.numeric(lam) && lam >= -2 && lam <= 2)\n"
            + 'cat("GOLDEN_PRESSUPOSTOS_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_pressupostos", script)
        self.assertEqual(res.returncode, 0, f"Erro Levene/Box-Cox:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_PRESSUPOSTOS_OK", res.stdout)
        self.assertIn("Box-Cox", res.stdout)

    def test_golden_scott_knott_base_r(self):
        from RSTS.base import montar_helper_scott_knott_r

        sk_r = "\n".join(montar_helper_scott_knott_r())
        script = (
            sk_r
            + "\ntrt <- factor(rep(c('T1', 'T2', 'T3', 'T4'), each = 5))\n"
            + "y <- c(10.1, 10.4, 9.8, 10.2, 10.0, 10.5, 10.2, 9.9, 10.3, 10.1, 25.2, 25.6, 24.9, 25.4, 25.1, 25.5, 25.0, 25.3, 24.8, 25.2)\n"
            + "mod <- aov(y ~ trt)\n"
            + "an <- anova(mod)\n"
            + "res <- sk_agrupamento_easyr(y, trt, an['Residuals', 'Df'], an['Residuals', 'Mean Sq'], alfa = 0.05)\n"
            + "gp <- res$groups\n"
            + "stopifnot(gp['T3', 'groups'] == 'a' && gp['T4', 'groups'] == 'a')\n"
            + "stopifnot(gp['T1', 'groups'] == 'b' && gp['T2', 'groups'] == 'b')\n"
            + 'cat("GOLDEN_SK_BASE_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_sk_base", script)
        self.assertEqual(res.returncode, 0, f"Erro Scott-Knott base R:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_SK_BASE_OK", res.stdout)

    def test_golden_regressao_plato_e_logistico_base_r(self):
        script = (
            "x_p <- rep(c(0, 25, 50, 75, 100, 125, 150), each = 3)\n"
            "y_p <- 20 + 0.5 * pmin(x_p, 80) + rep(c(-0.3, 0.0, 0.3), 7)\n"
            "obj_plato <- function(x0) sum(residuals(lm(y_p ~ pmin(x_p, x0)))^2)\n"
            "opt <- optimize(obj_plato, interval = c(5, 145))\n"
            "stopifnot(abs(opt$minimum - 80) < 1.5)\n"
            "x_l <- rep(c(0, 10, 20, 30, 40, 50, 60, 70, 80), each = 2)\n"
            "y_l <- 100 / (1 + exp((40 - x_l) / 8)) + rep(c(-0.2, 0.2), 9)\n"
            "df_nl <- data.frame(x = x_l, y = y_l)\n"
            "mod_l <- tryCatch(nls(y ~ SSlogis(x, Asym, xmid, scal), data = df_nl, control = nls.control(maxiter = 200)), error = function(e) NULL)\n"
            "if (is.null(mod_l)) {\n"
            "  st_lg <- list(Asym = max(df_nl$y) * 1.05, xmid = mean(range(df_nl$x)), scal = max(1e-3, diff(range(df_nl$x)) / 6))\n"
            "  mod_l <- nls(y ~ Asym / (1 + exp((xmid - x) / scal)), data = df_nl, start = st_lg, control = nls.control(maxiter = 200))\n"
            "}\n"
            "cf <- coef(mod_l)\n"
            "stopifnot(abs(cf['Asym'] - 100) < 1.0 && abs(cf['xmid'] - 40) < 1.0)\n"
            'cat("GOLDEN_NAO_LINEAR_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_nao_linear", script)
        self.assertEqual(res.returncode, 0, f"Erro Regressao Nao-Linear:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_NAO_LINEAR_OK", res.stdout)

    def test_golden_lsmeans_e_exportacao_csv_timestamp_base_r(self):
        csv_path = os.path.join(DADOS_EXEMPLO_DIR, "dbc_parcela_perdida.csv")
        pasta_exp = os.path.join(self.pasta_tmp, "exp_csv_teste")
        script_desc = RSTS.gerar_script_r({
            "analise_id": "DESCRITIVA",
            "caminho_arquivo": csv_path,
            "fatores": {"tratamento": "Tratamento"},
            "respostas": ["Produtividade"],
            "alfa": 0.05,
            "idioma": "pt",
            "grafico_config": {
                "exportar_tabelas": "csv",
                "pasta_graficos": pasta_exp,
            },
        })
        checagem = (
            'dados$Tratamento <- factor(dados$Tratamento)\n'
            'dados$Bloco <- factor(dados$Bloco)\n'
            'sub <- dados[!is.na(dados$Produtividade), ]\n'
            'mod <- aov(Produtividade ~ Bloco + Tratamento, data = sub)\n'
            'grid_ls <- expand.grid(Tratamento = levels(sub$Tratamento), Bloco = levels(sub$Bloco))\n'
            'grid_ls$pred <- predict(mod, newdata = grid_ls)\n'
            'ls_m <- aggregate(pred ~ Tratamento, data = grid_ls, FUN = mean)\n'
            'stopifnot(nrow(ls_m) == nlevels(sub$Tratamento) && all(is.finite(ls_m$pred)))\n'
            'cat("GOLDEN_LSMEANS_CSV_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_lsmeans_csv", script_desc, checagem)
        self.assertEqual(res.returncode, 0, f"Erro LS-Means/CSV:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_LSMEANS_CSV_OK", res.stdout)
        arqs_csv = [f for f in os.listdir(pasta_exp) if f.endswith(".csv")]
        self.assertEqual(len(arqs_csv), 1, f"Esperava 1 CSV exportado, achou: {arqs_csv}")
        self.assertRegex(arqs_csv[0], r"_\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}\.csv$")

    def test_golden_dbc_completo_com_pacotes(self):
        if not {"agricolae", "ggplot2"}.issubset(self.pacotes_ok):
            self.skipTest("Pacotes R 'agricolae' e 'ggplot2' não instalados neste ambiente.")

        csv_path = os.path.join(DADOS_EXEMPLO_DIR, "dbc_parcela_perdida.csv")
        script = RSTS.gerar_script_r({
            "analise_id": "DBC",
            "caminho_arquivo": csv_path,
            "fatores": {"tratamento": "Tratamento", "bloco": "Bloco"},
            "respostas": ["Produtividade"],
            "alfa": 0.05,
            "idioma": "pt",
            "grafico_config": {"salvar_graficos": False},
        })
        checagem = (
            'an <- resultados_anova_dbc[["Produtividade"]]\n'
            'stopifnot(rownames(an)[1] == "Bloco")\n'
            'stopifnot(rownames(an)[2] == "Tratamento")\n'
            'stopifnot(an["Tratamento", "Pr(>F)"] < 0.001)\n'
            'cat("GOLDEN_DBC_OK\\n")\n'
        )
        res = self._rodar_script_r("golden_dbc", script, checagem)
        self.assertEqual(res.returncode, 0, f"Erro no R:\n{res.stderr}\n{res.stdout}")
        self.assertIn("GOLDEN_DBC_OK", res.stdout)

    def test_golden_fatorial_e_subdividida_com_pacotes(self):
        if not {"agricolae", "ggplot2"}.issubset(self.pacotes_ok):
            self.skipTest("Pacotes R 'agricolae' e 'ggplot2' não instalados neste ambiente.")

        csv_path = os.path.join(DADOS_EXEMPLO_DIR, "fatorial_subdividida_exemplo.csv")
        script_fat = RSTS.gerar_script_r({
            "analise_id": "FATORIAL",
            "delineamento_base": "DBC",
            "caminho_arquivo": csv_path,
            "fatores": {"fator_a": "Cultivar", "fator_b": "Adubacao", "bloco": "Bloco"},
            "respostas": ["Massa_g"],
            "alfa": 0.05,
            "idioma": "pt",
            "grafico_config": {"salvar_graficos": False},
        })
        res_fat = self._rodar_script_r(
            "golden_fatorial",
            script_fat,
            'stopifnot(length(resultados_desdobramento_fat) >= 2); cat("GOLDEN_FAT_OK\\n")',
        )
        self.assertEqual(res_fat.returncode, 0, f"Erro Fatorial:\n{res_fat.stderr}")
        self.assertIn("GOLDEN_FAT_OK", res_fat.stdout)

        script_sub = RSTS.gerar_script_r({
            "analise_id": "SUBDIVIDIDA",
            "caminho_arquivo": csv_path,
            "fatores": {"parcela": "Cultivar", "subparcela": "Adubacao", "bloco": "Bloco"},
            "respostas": ["Massa_g"],
            "alfa": 0.05,
            "idioma": "pt",
            "grafico_config": {"salvar_graficos": False},
        })
        res_sub = self._rodar_script_r(
            "golden_subdividida",
            script_sub,
            'stopifnot(nrow(resultados_anova_sub[["Massa_g"]]) == 6); cat("GOLDEN_SUB_OK\\n")',
        )
        self.assertEqual(res_sub.returncode, 0, f"Erro Subdividida:\n{res_sub.stderr}")
        self.assertIn("GOLDEN_SUB_OK", res_sub.stdout)


if __name__ == "__main__":
    unittest.main()
