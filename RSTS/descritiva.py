#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_cabecalho_pacotes,
    montar_leitura_dados,
    pacotes_exportacao_tabelas,
    pacotes_leitura_dados,
    txt_idioma,
    validar_alfa,
)


#========= 2. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_descritiva(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    grupo = fatores.get("tratamento") or fatores.get("grupo") or ""
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))

    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada para a Estatística Descritiva.")

    pacotes = [*pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]
    grupo_esc = escapar_texto_r(grupo)
    vetor_vars = formatar_vetor_texto_r(respostas)

    if grupo:
        prep_grupo = [
            f'col_grupo <- resolver_coluna_easyr(dados, "{grupo_esc}")',
            "dados$Grupo_Desc <- fator_ordenado_easyr(dados[[col_grupo]])",
        ]
        filtro_grupo = "!is.na(dados$Grupo_Desc)"
        sub_grupo = "Grupo = droplevels(dados$Grupo_Desc[validos]),"
    else:
        prep_grupo = []
        filtro_grupo = "rep(TRUE, length(y_num))"
        sub_grupo = f'Grupo = factor(rep("{txt_idioma(config, "Geral", "Overall", "General", "Gesamt")}", sum(validos))),'

    #========= 3. CABEÇALHO R E CÁLCULO DE MÉTRICAS ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: ESTATISTICA DESCRITIVA EXPLORATORIA",
            "# EASYR | ANALYSIS: EXPLORATORY DESCRIPTIVE STATISTICS",
            "# EASYR | ANALISIS: ESTADISTICA DESCRIPTIVA EXPLORATORIA",
            "# EASYR | ANALYSE: EXPLORATIVE DESKRIPTIVE STATISTIK",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *(montar_cabecalho_pacotes(pacotes, config) if pacotes else [txt_idioma(config, "# Pacotes base do R utilizados", "# Base R packages used", "# Paquetes base de R utilizados", "# Basis-R-Pakete verwendet")]),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E AGRUPAMENTO -----------------------------------", "# [02] DATA IMPORT AND GROUPING -----------------------------------------------", "# [02] IMPORTACION DE DATOS Y AGRUPACION --------------------------------------", "# [02] DATENIMPORT UND GRUPPIERUNG --------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        *prep_grupo,
        "",
        txt_idioma(config, "# [03] FUNCOES AUXILIARES E PARAMETROS DA ANALISE -----------------------------", "# [03] HELPER FUNCTIONS AND ANALYSIS PARAMETERS -------------------------------", "# [03] FUNCIONES AUXILIARES Y PARAMETROS DEL ANALISIS -------------------------", "# [03] HILFSFUNKTIONEN UND ANALYSEPARAMETER -----------------------------------"),
        "calc_forma_desc_easyr <- function(x) {",
        "  n <- length(x)",
        "  s <- if (n > 1) sd(x) else 0",
        "  if (n < 3 || is.na(s) || s <= 1e-12) {",
        "    return(list(assimetria = NA_real_, curtose = NA_real_))",
        "  }",
        "  z <- (x - mean(x)) / s",
        "  list(assimetria = mean(z^3), curtose = mean(z^4) - 3)",
        "}",
        "",
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_descritiva <- list()",
        "",
        txt_idioma(config, "# [04] CALCULO DAS METRICAS DESCRITIVAS POR VARIAVEL --------------------------", "# [04] DESCRIPTIVE METRICS PER VARIABLE ---------------------------------------", "# [04] CALCULO DE METRICAS DESCRIPTIVAS POR VARIABLE --------------------------", "# [04] DESKRIPTIVE KENNZAHLEN PRO VARIABLE ------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [04.1] Filtragem dos dados validos e contagem de NAs ----", "  # [04.1] Filtering valid observations and NA count ----", "  # [04.1] Filtrado de datos validos y conteo de NAs ----", "  # [04.1] Filterung gueltiger Werte und NA-Zaehlung ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  base_grupo_ok <- {filtro_grupo}",
        "  validos <- !is.na(y_num) & base_grupo_ok",
        "  subdados <- data.frame(",
        f"    {sub_grupo}",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (nrow(subdados) == 0) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem observacoes numericas validas):", "Variable skipped (no valid numeric observations):", "Variable omitida (sin observaciones numericas validas):", "Variable uebersprungen (keine gueltigen numerischen Werte):")}", v))',
        "    next",
        "  }",
        "",
        txt_idioma(config, "  # [04.2] Posicao, dispersao, intervalo de confianca e forma ----", "  # [04.2] Location, dispersion, confidence interval and shape ----", "  # [04.2] Posicion, dispersion, intervalo de confianza y forma ----", "  # [04.2] Lage, Streuung, Konfidenzintervall und Form ----"),
        "  lista_res <- lapply(levels(subdados$Grupo), function(gp) {",
        "    vals <- subdados$Valor_Y[subdados$Grupo == gp]",
        "    n <- length(vals)",
    ]

    if grupo:
        linhas.append("    n_na <- sum(is.na(y_num) & !is.na(dados$Grupo_Desc) & as.character(dados$Grupo_Desc) == gp)")
    else:
        linhas.append("    n_na <- sum(is.na(y_num))")

    linhas.extend([
        "    med <- mean(vals, na.rm = TRUE)",
        "    dp <- if (n > 1) sd(vals, na.rm = TRUE) else 0",
        "    ep <- if (n > 1) dp / sqrt(n) else 0",
        "    erro_ic <- if (n > 1) qt(1 - alfa / 2, df = n - 1) * ep else 0",
        "    q <- quantile(vals, probs = c(0.25, 0.50, 0.75), na.rm = TRUE)",
        "    v_min <- min(vals, na.rm = TRUE)",
        "    v_max <- max(vals, na.rm = TRUE)",
        "    forma <- calc_forma_desc_easyr(vals)",
        "    p_shap <- if (n >= 3 && n <= 5000 && dp > 1e-12) tryCatch(shapiro.test(vals)$p.value, error = function(e) NA_real_) else NA_real_",
        "    data.frame(",
        "      Variavel = v,",
        "      Grupo = gp,",
        "      n = n,",
        "      NAs = n_na,",
        "      Media = round(med, 4),",
        "      EP = round(ep, 4),",
        "      DP = round(dp, 4),",
        "      CV_pct = round(ifelse(abs(med) > 1e-12, (dp / med) * 100, NA_real_), 2),",
        "      Mediana = round(unname(q[2]), 4),",
        "      Minimo = round(v_min, 4),",
        "      Q1 = round(unname(q[1]), 4),",
        "      Q3 = round(unname(q[3]), 4),",
        "      Maximo = round(v_max, 4),",
        "      Amplitude = round(v_max - v_min, 4),",
        "      IQR = round(unname(q[3] - q[1]), 4),",
        "      Assimetria = round(forma$assimetria, 4),",
        "      Curtose_Exc = round(forma$curtose, 4),",
        "      IC_Inf = round(med - erro_ic, 4),",
        "      IC_Sup = round(med + erro_ic, 4),",
        "      Shapiro_p = round(p_shap, 4),",
        "      row.names = NULL",
        "    )",
        "  })",
        "",
        txt_idioma(config, "  # [04.3] Impressao da tabela descritiva no console ----", "  # [04.3] Console descriptive table output ----", "  # [04.3] Impresion de tabla descriptiva en consola ----", "  # [04.3] Konsolenausgabe der deskriptiven Tabelle ----"),
        "  tab_v <- do.call(rbind, lista_res)",
        "  resultados_descritiva[[v]] <- tab_v",
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "ESTATISTICA DESCRITIVA - Variavel:", "DESCRIPTIVE STATISTICS - Variable:", "ESTADISTICA DESCRIPTIVA - Variable:", "DESKRIPTIVE STATISTIK - Variable:")}", v, "| {txt_idioma(config, "IC", "CI", "IC", "KI")} =", (1 - alfa) * 100, "%\\n")',
        '  cat("==============================================\\n")',
        "  print(tab_v, row.names = FALSE)",
        "}",
        "",
        txt_idioma(config, "# [05] TABELA FINAL CONSOLIDADA -----------------------------------------------", "# [05] CONSOLIDATED SUMMARY TABLE ---------------------------------------------", "# [05] TABLA FINAL CONSOLIDADA ------------------------------------------------", "# [05] KONSOLIDIERTE ERGEBNISTABELLE ------------------------------------------"),
        "if (length(resultados_descritiva) > 0) {",
        "  tabela_final_descritiva <- do.call(rbind, resultados_descritiva)",
        "  rownames(tabela_final_descritiva) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Descritiva", "Descriptive", "Descriptiva", "Deskriptiv"),
            [("Resumo_Descritivo", "tabela_final_descritiva")],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ])
    return "\n".join(linhas) + "\n"