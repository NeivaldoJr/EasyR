#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_bloco_salvar_grafico,
    montar_cabecalho_pacotes,
    montar_helpers_grafico_r,
    montar_leitura_dados,
    montar_paleta_r,
    montar_rotulos_eixos_r,
    montar_titulo_grafico_r,
    obter_config_grafico,
    pacotes_exportacao_tabelas,
    pacotes_leitura_dados,
    txt_idioma,
)


#========= 2. HELPER DE PONTOS INDIVIDUAIS ==============
def _montar_camadas_pontos_box(cfg_graf: dict) -> tuple[list[str], list[str]]:
    if not cfg_graf["mostrar_pontos"]:
        return [], []

    forma = cfg_graf["ponto_forma"]
    modo_cor = cfg_graf["ponto_cor_modo"]
    cor_txt = cfg_graf["cor_texto"]

    if modo_cor == "paleta":
        camada_pts = [
            f"    geom_jitter(aes(color = Grupo_Box), width = 0.14, shape = {forma}, size = 2.2, stroke = 0.85, alpha = 0.85) +"
        ]
        escala_pts = [
            '    scale_color_manual(values = cores_box, guide = "none") +'
        ]
        return camada_pts, escala_pts

    cor_expr = (
        'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
        if modo_cor == "destaque"
        else f'"{cor_txt}"'
    )
    camada_pts = [
        f"    geom_jitter(width = 0.14, shape = {forma}, size = 2.2, stroke = 0.85, alpha = 0.80, color = {cor_expr}) +"
    ]
    return camada_pts, []


#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_boxplot(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    grupo = fatores.get("tratamento") or fatores.get("grupo") or ""
    respostas = config.get("respostas", [])
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada para o Boxplot.")

    pacotes = ["ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    grupo_esc = escapar_texto_r(grupo)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    forma_outlier = "NA" if cfg_graf["mostrar_pontos"] else str(cfg_graf["ponto_forma"])
    expr_titulo = montar_titulo_grafico_r(cfg_graf, 'paste("Boxplot -", v)')
    expr_x, expr_y = montar_rotulos_eixos_r(
        cfg_graf, "col_grupo" if grupo else txt_idioma(config, '"Amostras"', '"Samples"', '"Muestras"', '"Proben"'), "v"
    )

    camada_pontos, escala_pontos = _montar_camadas_pontos_box(cfg_graf)
    camada_zero = ["    expand_limits(y = 0) +"] if cfg_graf["ancorar_zero"] else []

    if grupo:
        prep_grupo = [
            f'col_grupo <- resolver_coluna_easyr(dados, "{grupo_esc}")',
            "dados$Grupo_Raw <- fator_ordenado_easyr(dados[[col_grupo]])",
        ]
        filtro_grupo = " & !is.na(dados$Grupo_Raw)"
        sub_grupo = "Grupo_Box = droplevels(dados$Grupo_Raw[validos]),"
    else:
        prep_grupo = []
        filtro_grupo = ""
        sub_grupo = f'Grupo_Box = factor(rep("{txt_idioma(config, "Geral", "Overall", "General", "Gesamt")}", sum(validos))),'

    #========= 4. CABEÇALHO R E INICIALIZAÇÃO ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: BOXPLOT, QUARTIS E DISPERSAO",
            "# EASYR | ANALYSIS: BOXPLOT, QUARTILES AND DISPERSION",
            "# EASYR | ANALISIS: BOXPLOT, CUARTILES Y DISPERSION",
            "# EASYR | ANALYSE: BOXPLOT, QUARTILE UND STREUUNG",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E AGRUPAMENTO -----------------------------------", "# [02] DATA IMPORT AND GROUPING -----------------------------------------------", "# [02] IMPORTACION DE DATOS Y AGRUPACION --------------------------------------", "# [02] DATENIMPORT UND GRUPPIERUNG --------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        *prep_grupo,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, "Boxplot"),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS) --------------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES) ----------------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES) ------------------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN) -------------------------------------------"),
        f"variaveis <- c({vetor_vars})",
        "resultados_boxplot <- list()",
        "graficos_boxplot <- list()",
        "",

        #========= 5. LOOP POR VARIÁVEL: QUARTIS, MÉDIA E BOXPLOT ==============
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem dos dados validos ----", "  # [05.1] Filtering valid observations ----", "  # [05.1] Filtrado de datos validos ----", "  # [05.1] Filterung gueltiger Beobachtungen ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  validos <- !is.na(y_num){filtro_grupo}",
        "  subdados <- data.frame(",
        f"    {sub_grupo}",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (nrow(subdados) == 0) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem observacoes numericas validas):", "Variable skipped (no valid numeric observations):", "Variable omitida (sin observaciones numericas validas):", "Variable uebersprungen (keine gueltigen numerischen Werte):")}", v))',
        "    next",
        "  }",
        "",
        txt_idioma(config, "  # [05.2] Calculo de quartis, IQR, media e outliers ----", "  # [05.2] Quartiles, IQR, mean and outliers calculation ----", "  # [05.2] Calculo de cuartiles, RIC, media y atipicos ----", "  # [05.2] Berechnung von Quartilen, IQR, Mittelwert und Ausreissern ----"),
        "  lista_stats <- lapply(levels(subdados$Grupo_Box), function(gp) {",
        "    vals <- subdados$Valor_Y[subdados$Grupo_Box == gp]",
        "    n <- length(vals)",
        "    q <- quantile(vals, probs = c(0.25, 0.50, 0.75), na.rm = TRUE)",
        "    iqr_val <- unname(q[3] - q[1])",
        "    lim_inf <- unname(q[1]) - 1.5 * iqr_val",
        "    lim_sup <- unname(q[3]) + 1.5 * iqr_val",
        "    n_out <- sum(vals < lim_inf | vals > lim_sup, na.rm = TRUE)",
        "    med <- mean(vals, na.rm = TRUE)",
        "    dp <- if (n > 1) sd(vals, na.rm = TRUE) else 0",
        "    ep <- if (n > 1) dp / sqrt(n) else 0",
        "    data.frame(",
        "      Variavel = v,",
        "      Grupo = gp,",
        "      n = n,",
        "      Minimo = round(min(vals, na.rm = TRUE), 4),",
        "      Q1 = round(unname(q[1]), 4),",
        "      Mediana = round(unname(q[2]), 4),",
        "      Media = round(med, 4),",
        "      Q3 = round(unname(q[3]), 4),",
        "      Maximo = round(max(vals, na.rm = TRUE), 4),",
        "      IQR = round(iqr_val, 4),",
        "      Outliers = n_out,",
        "      EP = round(ep, 4),",
        "      DP = round(dp, 4),",
        "      CV_pct = round(ifelse(abs(med) > 1e-12, (dp / med) * 100, NA_real_), 2),",
        "      row.names = NULL",
        "    )",
        "  })",
        "  tab_box <- do.call(rbind, lista_stats)",
        "  resultados_boxplot[[v]] <- tab_box",
        "",
        txt_idioma(config, "  # [05.3] Resultados no console ----", "  # [05.3] Console results ----", "  # [05.3] Resultados en consola ----", "  # [05.3] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "BOXPLOT E QUARTIS - Variavel:", "BOXPLOT AND QUARTILES - Variable:", "BOXPLOT Y CUARTILES - Variable:", "BOXPLOT UND QUARTILE - Variable:")}", v, "\\n")',
        '  cat("==============================================\\n")',
        "  print(tab_box, row.names = FALSE)",
        "  if (nlevels(subdados$Grupo_Box) == 2) {",
        "    wx <- suppressWarnings(tryCatch(wilcox.test(Valor_Y ~ Grupo_Box, data = subdados), error = function(e) NULL))",
        "    if (!is.null(wx)) {",
        f'      cat(sprintf("\\n{txt_idioma(config, "Referencia Nao-Parametrica (Mann-Whitney / Wilcoxon)", "Non-Parametric Reference (Mann-Whitney / Wilcoxon)", "Referencia No Parametrica (Mann-Whitney / Wilcoxon)", "Nichtparametrische Referenz (Mann-Whitney / Wilcoxon)")}: W = %.4f | p = %.4f\\n", unname(wx$statistic), wx$p.value))',
        "    }",
        "  } else if (nlevels(subdados$Grupo_Box) > 2) {",
        "    kw <- suppressWarnings(tryCatch(kruskal.test(Valor_Y ~ Grupo_Box, data = subdados), error = function(e) NULL))",
        "    if (!is.null(kw)) {",
        f'      cat(sprintf("\\n{txt_idioma(config, "Referencia Nao-Parametrica (Kruskal-Wallis)", "Non-Parametric Reference (Kruskal-Wallis)", "Referencia No Parametrica (Kruskal-Wallis)", "Nichtparametrische Referenz (Kruskal-Wallis)")}: H = %.4f | p = %.4f\\n", unname(kw$statistic), kw$p.value))',
        "    }",
        "  }",
        "",
        txt_idioma(config, "  # [05.4] Construcao e salvamento do boxplot (ggplot2) ----", "  # [05.4] Boxplot construction and export (ggplot2) ----", "  # [05.4] Construccion y guardado del boxplot (ggplot2) ----", "  # [05.4] Erstellung und Export des Boxplots (ggplot2) ----"),
        "  cores_box <- colorRampPalette(paleta_base)(nlevels(subdados$Grupo_Box))",
        "  p <- ggplot(subdados, aes(x = Grupo_Box, y = Valor_Y, fill = Grupo_Box)) +",
        f'    geom_boxplot(width = 0.52, color = "{cor_txt}", linewidth = 0.45, alpha = 0.85, outlier.shape = {forma_outlier}, outlier.color = "{cor_txt}", outlier.size = 2.2) +',
        *camada_pontos,
        f'    stat_summary(fun = mean, geom = "point", shape = 23, size = 2.8, fill = "#FFFFFF", color = "{cor_txt}", stroke = 0.8) +',
        "    scale_fill_manual(values = cores_box) +",
        *escala_pontos,
        *camada_zero,
        f"    labs(title = {expr_titulo}, x = {expr_x}, y = {expr_y})",
        f"  p <- aplicar_tema_easyr(p, tem_legenda = FALSE, girar_eixo_x = {'TRUE' if grupo else 'FALSE'})",
        "",
        "  graficos_boxplot[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",
        txt_idioma(config, "# [06] TABELA FINAL CONSOLIDADA -----------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLE ---------------------------------------------", "# [06] TABLA FINAL CONSOLIDADA ------------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLE ------------------------------------------"),
        "if (length(resultados_boxplot) > 0) {",
        "  tabela_final_boxplot <- do.call(rbind, resultados_boxplot)",
        "  rownames(tabela_final_boxplot) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(config, "Boxplot", [("Resumo_Boxplot", "tabela_final_boxplot")]),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"