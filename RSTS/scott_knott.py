#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_bloco_salvar_grafico,
    montar_cabecalho_pacotes,
    montar_helpers_grafico_r,
    montar_helpers_pressupostos_r,
    montar_leitura_dados,
    montar_paleta_r,
    montar_rotulos_eixos_r,
    montar_titulo_grafico_r,
    obter_config_grafico,
    pacotes_exportacao_tabelas,
    pacotes_leitura_dados,
    txt_idioma,
    validar_alfa,
)


#========= 2. HELPER DE PONTOS INDIVIDUAIS ==============
def _montar_camadas_pontos_sk(cfg_graf: dict) -> tuple[list[str], list[str]]:
    if not cfg_graf["mostrar_pontos"]:
        return [], []

    forma = cfg_graf["ponto_forma"]
    modo_cor = cfg_graf["ponto_cor_modo"]
    cor_txt = cfg_graf["cor_texto"]

    if modo_cor == "paleta":
        camada_pts = [
            f"    geom_jitter(data = subdados, aes(x = Tratamento, y = Valor_Y, color = Tratamento), width = 0.14, shape = {forma}, size = 2.2, stroke = 0.85, alpha = 0.85, inherit.aes = FALSE) +"
        ]
        escala_pts = [
            '    scale_color_manual(values = cores_trat, guide = "none") +'
        ]
        return camada_pts, escala_pts

    cor_expr = (
        'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
        if modo_cor == "destaque"
        else f'"{cor_txt}"'
    )
    camada_pts = [
        f"    geom_jitter(data = subdados, aes(x = Tratamento, y = Valor_Y), width = 0.14, shape = {forma}, size = 2.2, stroke = 0.85, alpha = 0.80, color = {cor_expr}, inherit.aes = FALSE) +"
    ]
    return camada_pts, []


#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_scott_knott(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    tratamento = fatores.get("tratamento", "")
    bloco = fatores.get("bloco", "")
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not tratamento:
        raise ValueError("Coluna de tratamento não informada para o Scott-Knott.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = ["ScottKnott", "ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    tratamento_esc = escapar_texto_r(tratamento)
    bloco_esc = escapar_texto_r(bloco)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    expr_titulo = montar_titulo_grafico_r(cfg_graf, 'paste("Scott-Knott -", v)')
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_trat", "v")

    if barra_erro == "sd":
        expr_erro_agg = "if (length(x) > 1) sd(x) else 0"
    elif barra_erro == "ci":
        expr_erro_agg = "if (length(x) > 1) qt(0.975, df = length(x) - 1) * (sd(x) / sqrt(length(x))) else 0"
    elif barra_erro == "none":
        expr_erro_agg = "0"
    else:
        expr_erro_agg = "if (length(x) > 1) sd(x) / sqrt(length(x)) else 0"

    camada_erro = (
        [f'    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), width = 0.18, linewidth = 0.5, color = "{cor_txt}") +']
        if barra_erro != "none"
        else []
    )
    camada_letras = (
        [f'    geom_text(aes(y = Media + erro_vis + offset_letra, label = Grupo), fontface = "bold", size = 4, color = "{cor_txt}") +']
        if cfg_graf["mostrar_letras"]
        else []
    )
    camada_pontos, escala_pontos = _montar_camadas_pontos_sk(cfg_graf)
    tem_limite_y_manual = cfg_graf["y_min"] is not None or cfg_graf["y_max"] is not None

    if cfg_graf["mostrar_pontos"]:
        linhas_vals_y = [
            "  vals_min <- c(tabela$Media - erro_vis, subdados$Valor_Y)",
            "  vals_max <- c(tabela$Media + erro_vis, subdados$Valor_Y)",
        ]
    else:
        linhas_vals_y = [
            "  vals_min <- tabela$Media - erro_vis",
            "  vals_max <- tabela$Media + erro_vis",
        ]

    if cfg_graf["ancorar_zero"]:
        bloco_escala_y = [
            "  limite_inf <- min(0, min(vals_min, na.rm = TRUE) * 1.15)",
            "  limite_sup <- max(0.0001, max(vals_max, na.rm = TRUE) * 1.22)",
            "  offset_letra <- (limite_sup - limite_inf) * 0.04",
            "  escala_y <- scale_y_continuous(expand = c(0, 0))",
        ]
        camada_coord_auto = (
            []
            if tem_limite_y_manual
            else ["    coord_cartesian(ylim = c(limite_inf, limite_sup)) +"]
        )
    else:
        bloco_escala_y = [
            "  amplitude_y <- max(0.0001, max(vals_max, na.rm = TRUE) - min(vals_min, na.rm = TRUE))",
            "  offset_letra <- amplitude_y * 0.06",
            "  escala_y <- scale_y_continuous(expand = expansion(mult = c(0.08, 0.18)))",
        ]
        camada_coord_auto = []

    #========= 4. PREPARAÇÃO DE BLOCO E FÓRMULA ==============
    if bloco:
        bloco_prep = [
            f'col_bloco <- resolver_coluna_easyr(dados, "{bloco_esc}")',
            "dados$Bloco <- fator_ordenado_easyr(dados[[col_bloco]])",
        ]
        filtro_extra = " & !is.na(dados$Bloco)"
        bloco_sub = "Bloco = droplevels(dados$Bloco[validos]),"
        bloco_check = [
            "  if (nlevels(subdados$Bloco) < 2) {",
            f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 blocos validos):", "Variable skipped (fewer than 2 valid blocks):", "Variable omitida (menos de 2 bloques validos):", "Variable uebersprungen (weniger als 2 gueltige Bloecke):")}", v))',
            "    next",
            "  }",
        ]
        formula_r = "Valor_Y ~ Bloco + Tratamento"
        nota_desbalanceado = f'    cat("\\n{txt_idioma(config, "NOTA: DBC com parcelas desbalanceadas (ANOVA Tipo I sequencial; Scott-Knott aplicado via media harmonica das repeticoes).", "NOTE: Unbalanced RBD plots (sequential Type I ANOVA; Scott-Knott applied via harmonic mean of replications).", "NOTA: DBCA con parcelas desbalanceadas (ANOVA Tipo I secuencial; Scott-Knott aplicado via media armonica).", "HINWEIS: Unbalancierte RBD-Parzellen (sequentielle Typ-I-ANOVA; Scott-Knott ueber harmonisches Mittel).")}\\n")'
    else:
        bloco_prep = []
        filtro_extra = ""
        bloco_sub = ""
        bloco_check = []
        formula_r = "Valor_Y ~ Tratamento"
        nota_desbalanceado = f'    cat("\\n{txt_idioma(config, "NOTA: Numero de repeticoes desigual entre tratamentos (Scott-Knott aplicado via media harmonica das repeticoes).", "NOTE: Unequal sample sizes across treatments (Scott-Knott applied via harmonic mean of replications).", "NOTA: Numero desigual de repeticiones entre tratamientos (Scott-Knott aplicado via media armonica).", "HINWEIS: Ungleiche Stichprobengroessen (Scott-Knott ueber harmonisches Mittel angewendet).")}\\n")'

    #========= 5. CABEÇALHO R E INICIALIZAÇÃO ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: AGRUPAMENTO DE MEDIAS DE SCOTT-KNOTT",
            "# EASYR | ANALYSIS: SCOTT-KNOTT CLUSTERING TEST",
            "# EASYR | ANALISIS: AGRUPAMIENTO DE MEDIAS DE SCOTT-KNOTT",
            "# EASYR | ANALYSE: SCOTT-KNOTT-CLUSTER-TEST",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E FATORES ---------------------------------------", "# [02] DATA IMPORT AND FACTORS ------------------------------------------------", "# [02] IMPORTACION DE DATOS Y FACTORES ----------------------------------------", "# [02] DATENIMPORT UND FAKTOREN -----------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f'col_trat <- resolver_coluna_easyr(dados, "{tratamento_esc}")',
        "dados$Tratamento <- fator_ordenado_easyr(dados[[col_trat]])",
        *bloco_prep,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, "ScottKnott"),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_sk <- list()",
        "resultados_scott_knott <- list()",
        "graficos_scott_knott <- list()",
        "",

        #========= 6. LOOP POR VARIÁVEL: ANOVA E AGRUPAMENTO SCOTT-KNOTT ==============
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem e limpeza dos dados ----", "  # [05.1] Filtering and cleaning data ----", "  # [05.1] Filtrado y limpieza de datos ----", "  # [05.1] Filterung und Bereinigung der Daten ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  validos <- !is.na(y_num) & !is.na(dados$Tratamento){filtro_extra}",
        "  subdados <- data.frame(",
        "    Tratamento = droplevels(dados$Tratamento[validos]),",
        f"    {bloco_sub}",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (nlevels(subdados$Tratamento) < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 tratamentos validos):", "Variable skipped (fewer than 2 valid treatments):", "Variable omitida (menos de 2 tratamientos validos):", "Variable uebersprungen (weniger als 2 gueltige Behandlungen):")}", v))',
        "    next",
        "  }",
        *bloco_check,
        "",
        txt_idioma(config, "  # [05.2] ANOVA e pressupostos (Normalidade e Variancias) ----", "  # [05.2] ANOVA and assumptions (Normality and Variances) ----", "  # [05.2] ANOVA y supuestos (Normalidad y Varianzas) ----", "  # [05.2] ANOVA und Voraussetzungen (Normalitaet und Varianzen) ----"),
        f"  modelo <- aov({formula_r}, data = subdados)",
        f'  if (df.residual(modelo) == 0) stop("{txt_idioma(config, "Sem repeticoes suficientes para estimar o residuo.", "Insufficient replications to estimate residual error.", "Sin repeticiones suficientes para estimar el residuo.", "Unzureichende Wiederholungen zur Schaetzung des Restfehlers.")}")',
        "",
        "  tab_anova <- as.data.frame(anova(modelo))",
        '  qm_res <- tab_anova[nrow(tab_anova), "Mean Sq"]',
        '  p_trat <- tab_anova["Tratamento", "Pr(>F)"]',
        "  if (is.na(qm_res) || qm_res <= 1e-12) {",
        f'    warning(paste("{txt_idioma(config, "Variavel sem variancia residual (dados constantes):", "Variable has no residual variance (constant data):", "Variable sin varianza residual (datos constantes):", "Variable ohne Restvarianz (konstante Daten):")}", v))',
        "    next",
        "  }",
        "  resultados_anova_sk[[v]] <- tab_anova",
        "  cv_pct <- round((sqrt(qm_res) / mean(subdados$Valor_Y, na.rm = TRUE)) * 100, 2)",
        "",
        "  res_mod <- residuals(modelo)",
        "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
        "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  bt_teste <- if (all(table(subdados$Tratamento) >= 2)) {",
        "    tryCatch(bartlett.test(Valor_Y ~ Tratamento, data = subdados), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, subdados$Tratamento)",
        "",
        txt_idioma(
            config,
            "  # [05.3] Agrupamento de medias (Scott-Knott) ----",
            "  # [05.3] Mean clustering test (Scott-Knott) ----",
            "  # [05.3] Agrupamiento de medias (Scott-Knott) ----",
            "  # [05.3] Mittelwertgruppierung (Scott-Knott) ----",
        ),
        '  sk <- SK(modelo, which = "Tratamento", sig.level = alfa)',
        "  grupos_num <- sk$groups",
        "  trats_ord <- names(grupos_num)",
        '  letras_sk <- ifelse(grupos_num <= 26, letters[grupos_num], paste0("g", grupos_num))',
        "",
        f"  resumo <- aggregate(subdados$Valor_Y, by = list(Tratamento = subdados$Tratamento), FUN = function(x) c(rep = length(x), media = mean(x), ep = if (length(x) > 1) sd(x) / sqrt(length(x)) else NA_real_, erro = {expr_erro_agg}))",
        "  rownames(resumo) <- as.character(resumo$Tratamento)",
        "  mat_resumo <- resumo[trats_ord, 'x', drop = FALSE]",
        '  reps <- as.integer(mat_resumo[, "rep"])',
        "  desbalanceado <- length(unique(reps)) > 1",
        "",
        "  tabela <- data.frame(",
        "    Variavel = v,",
        "    Tratamento = factor(trats_ord, levels = levels(subdados$Tratamento)),",
        "    Rep = reps,",
        '    Media = round(mat_resumo[, "media"], 4),',
        '    EP = round(mat_resumo[, "ep"], 4),',
        '    Erro_Plot = mat_resumo[, "erro"],',
        "    Grupo = letras_sk,",
        "    CV_pct = cv_pct,",
        "    row.names = NULL",
        "  )",
        "  tabela <- tabela[order(tabela$Tratamento), ]",
        '  resultados_scott_knott[[v]] <- tabela[, c("Variavel", "Tratamento", "Rep", "Media", "EP", "Grupo", "CV_pct")]',
        "",
        txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "SCOTT-KNOTT - Variavel:", "SCOTT-KNOTT - Variable:", "SCOTT-KNOTT - Variable:", "SCOTT-KNOTT - Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
        '  cat("==============================================\\n")',
        "  print(tab_anova)",
        f'  cat("\\n{txt_idioma(config, "Pressupostos da ANOVA:", "ANOVA Assumptions:", "Supuestos del ANOVA:", "ANOVA-Voraussetzungen:")}\\n")',
        "  if (!is.null(sw_teste)) {",
        f'    cat(sprintf(" - {txt_idioma(config, "Normalidade dos residuos (Shapiro-Wilk)", "Residual normality (Shapiro-Wilk)", "Normalidad de residuos (Shapiro-Wilk)", "Residuennormalitaet (Shapiro-Wilk)")}: W = %.4f | p = %.4f (%s)\\n", sw_teste$statistic, sw_teste$p.value, ifelse(sw_teste$p.value > alfa, "Normal", "{txt_idioma(config, "Nao normal", "Non-normal", "No normal", "Nicht normal")}")))',
        "  }",
        "  if (!is.null(bt_teste)) {",
        f'    cat(sprintf(" - {txt_idioma(config, "Homogeneidade de variancias (Bartlett)", "Homogeneity of variances (Bartlett)", "Homogeneidad de varianzas (Bartlett)", "Varianzhomogenitaet (Bartlett)")}: K2 = %.4f | p = %.4f (%s)\\n", bt_teste$statistic, bt_teste$p.value, ifelse(bt_teste$p.value > alfa, "{txt_idioma(config, "Homogeneo", "Homogeneous", "Homogeneo", "Homogen")}", "{txt_idioma(config, "Heterogeneo", "Heterogeneous", "Heterogeneo", "Heterogen")}")))',
        "  }",
        "  if (!is.na(lev_teste$p)) {",
        f'    cat(sprintf(" - {txt_idioma(config, "Homogeneidade de variancias (Levene/Brown-Forsythe)", "Homogeneity of variances (Levene/Brown-Forsythe)", "Homogeneidad de varianzas (Levene/Brown-Forsythe)", "Varianzhomogenitaet (Levene/Brown-Forsythe)")}: F = %.4f | p = %.4f (%s)\\n", lev_teste$F_val, lev_teste$p, ifelse(lev_teste$p > alfa, "{txt_idioma(config, "Homogeneo", "Homogeneous", "Homogeneo", "Homogen")}", "{txt_idioma(config, "Heterogeneo", "Heterogeneous", "Heterogeneo", "Heterogen")}")))',
        "  }",
        "  if ((!is.null(sw_teste) && sw_teste$p.value <= alfa) || (!is.null(bt_teste) && bt_teste$p.value <= alfa) || (!is.na(lev_teste$p) && lev_teste$p <= alfa)) {",
        f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou teste nao-parametrico.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a non-parametric test.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o usar una prueba no parametrica.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation oder einen nichtparametrischen Test.")}\\n")',
        "    sugerir_boxcox_easyr(modelo)",
        "  }",
        "  if (desbalanceado) {",
        nota_desbalanceado,
        '    if ("Bloco" %in% names(subdados)) {',
        "      grid_ls <- expand.grid(Tratamento = levels(subdados$Tratamento), Bloco = levels(subdados$Bloco))",
        "      grid_ls$pred <- suppressWarnings(predict(modelo, newdata = grid_ls))",
        "      ls_means <- aggregate(pred ~ Tratamento, data = grid_ls, FUN = mean)",
        "      ls_means$pred <- round(ls_means$pred, 4)",
        '      names(ls_means)[2] <- "Media_Ajustada_LSMeans"',
        f'      cat("   -> {txt_idioma(config, "Medias Ajustadas (LS-Means, efeito de bloco equilibrado):", "Adjusted Means (LS-Means, balanced across blocks):", "Medias Ajustadas (LS-Means, efecto de bloque equilibrado):", "Adjustierte Mittelwerte (LS-Means, ueber Bloecke balanciert):")}\\n")',
        "      print(ls_means, row.names = FALSE)",
        "    }",
        "  }",
        "  if (!is.na(p_trat) && p_trat > alfa) {",
        f'    cat("{txt_idioma(config, "AVISO: Teste F da ANOVA nao significativo (p =", "WARNING: ANOVA F-test non-significant (p =", "AVISO: Prueba F del ANOVA no significativa (p =", "WARNUNG: ANOVA F-Test nicht signifikant (p =")}", round(p_trat, 4), "{txt_idioma(config, "> alfa). Agrupamento exibido apenas para referencia.", "> alpha). Grouping shown for reference only.", "> alfa). Agrupamiento mostrado solo como referencia.", "> Alpha). Gruppierung nur zur Referenz angezeigt.")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, "Agrupamento de Medias (Scott-Knott):", "Mean Clustering (Scott-Knott):", "Agrupamiento de Medias (Scott-Knott):", "Mittelwertgruppierung (Scott-Knott):")}\\n")',
        "  print(resultados_scott_knott[[v]], row.names = FALSE)",
        "",

        #========= 7. GRÁFICO DE COLUNAS E CONSOLIDAÇÃO FINAL ==============
        txt_idioma(config, "  # [05.5] Construcao do grafico (ggplot2) ----", "  # [05.5] Plot construction (ggplot2) ----", "  # [05.5] Construccion del grafico (ggplot2) ----", "  # [05.5] Erstellung des Plots (ggplot2) ----"),
        "  cores_trat <- colorRampPalette(paleta_base)(nlevels(tabela$Tratamento))",
        "  erro_vis <- ifelse(is.na(tabela$Erro_Plot), 0, tabela$Erro_Plot)",
        *linhas_vals_y,
        *bloco_escala_y,
        "",
        "  p <- ggplot(tabela, aes(x = Tratamento, y = Media, fill = Tratamento)) +",
        f'    geom_col(width = 0.62, color = "{cor_txt}", linewidth = 0.4) +',
        *camada_erro,
        *camada_pontos,
        *camada_letras,
        "    scale_fill_manual(values = cores_trat) +",
        *escala_pontos,
        "    escala_y +",
        *camada_coord_auto,
        f"    labs(title = {expr_titulo}, x = {expr_x}, y = {expr_y})",
        "  p <- aplicar_tema_easyr(p, tem_legenda = FALSE, girar_eixo_x = TRUE)",
        "",
        txt_idioma(config, "  # [05.6] Salvamento do grafico na pasta ----", "  # [05.6] Saving plot to folder ----", "  # [05.6] Guardado del grafico en carpeta ----", "  # [05.6] Speichern des Plots im Ordner ----"),
        "  graficos_scott_knott[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_scott_knott) > 0) {",
        "  tabela_final_scott_knott <- do.call(rbind, resultados_scott_knott)",
        "  rownames(tabela_final_scott_knott) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(config, "Scott_Knott", [("Medias_Scott_Knott", "tabela_final_scott_knott")]),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"