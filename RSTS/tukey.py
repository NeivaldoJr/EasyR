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
def _montar_camadas_pontos_tukey(cfg_graf: dict) -> tuple[list[str], list[str]]:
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
def gerar_script_tukey(config: dict) -> str:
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
        raise ValueError("Coluna de tratamento não informada para o Tukey.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = ["agricolae", "ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    tratamento_esc = escapar_texto_r(tratamento)
    bloco_esc = escapar_texto_r(bloco)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    expr_titulo = montar_titulo_grafico_r(cfg_graf, 'paste("Tukey -", v)')
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_trat", "v")

    if barra_erro == "sd":
        expr_erro_r = 'medias_info[trats, "std"]'
    elif barra_erro == "ci":
        expr_erro_r = 'ifelse(medias_info[trats, "r"] > 1, qt(0.975, df = medias_info[trats, "r"] - 1) * (medias_info[trats, "std"] / sqrt(medias_info[trats, "r"])), 0)'
    elif barra_erro == "none":
        expr_erro_r = "rep(0, length(trats))"
    else:
        expr_erro_r = 'medias_info[trats, "std"] / sqrt(medias_info[trats, "r"])'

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
    camada_pontos, escala_pontos = _montar_camadas_pontos_tukey(cfg_graf)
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
        nota_desbalanceado = f'    cat("\\n{txt_idioma(config, "NOTA: DBC com parcelas desbalanceadas (ANOVA Tipo I sequencial; Tukey-Kramer HSD aplicado; DMS de referencia via media harmonica).", "NOTE: Unbalanced RBD plots (sequential Type I ANOVA; Tukey-Kramer HSD applied; reference MSD via harmonic mean).", "NOTA: DBCA con parcelas desbalanceadas (ANOVA Tipo I secuencial; Tukey-Kramer HSD aplicado; DMS de referencia via media armonica).", "HINWEIS: Unbalancierte RBD-Parzellen (sequentielle Typ-I-ANOVA; Tukey-Kramer HSD angewendet; Referenz-HSD ueber harmonisches Mittel).")}\\n")'
    else:
        bloco_prep = []
        filtro_extra = ""
        bloco_sub = ""
        bloco_check = []
        formula_r = "Valor_Y ~ Tratamento"
        nota_desbalanceado = f'    cat("\\n{txt_idioma(config, "NOTA: Numero de repeticoes desigual entre tratamentos (Tukey-Kramer HSD aplicado; DMS de referencia via media harmonica).", "NOTE: Unequal sample sizes across treatments (Tukey-Kramer HSD applied; reference MSD via harmonic mean).", "NOTA: Numero desigual de repeticiones entre tratamientos (Tukey-Kramer HSD aplicado; DMS de referencia via media armonica).", "HINWEIS: Ungleiche Stichprobengroessen (Tukey-Kramer HSD angewendet; Referenz-HSD ueber harmonisches Mittel).")}\\n")'

    #========= 5. CABEÇALHO R E INICIALIZAÇÃO ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: TESTE DE TUKEY (HSD / TUKEY-KRAMER)",
            "# EASYR | ANALYSIS: TUKEY MULTIPLE COMPARISON TEST (HSD / TUKEY-KRAMER)",
            "# EASYR | ANALISIS: PRUEBA DE TUKEY (HSD / TUKEY-KRAMER)",
            "# EASYR | ANALYSE: TUKEY-MEHRFACHVERGLEICHSTEST (HSD / TUKEY-KRAMER)",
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
        *montar_bloco_salvar_grafico(config, "Tukey"),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_tukey <- list()",
        "resultados_tukey <- list()",
        "resultados_pares_tukey <- list()",
        "graficos_tukey <- list()",
        "",

        #========= 6. LOOP POR VARIÁVEL: ANOVA E TESTE DE TUKEY ==============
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
        "  resultados_anova_tukey[[v]] <- tab_anova",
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
            "  # [05.3] Teste de medias (Tukey HSD / Tukey-Kramer) ----",
            "  # [05.3] Mean comparison test (Tukey HSD / Tukey-Kramer) ----",
            "  # [05.3] Prueba de comparacion de medias (Tukey HSD / Tukey-Kramer) ----",
            "  # [05.3] Mittelwertvergleich (Tukey HSD / Tukey-Kramer) ----",
        ),
        '  teste <- HSD.test(modelo, "Tratamento", alpha = alfa, group = TRUE, unbalanced = TRUE, console = FALSE)',
        '  teste_pares <- HSD.test(modelo, "Tratamento", alpha = alfa, group = FALSE, unbalanced = TRUE, console = FALSE)$comparison',
        "  grupos <- teste$groups",
        "  medias_info <- teste$means",
        "  trats <- rownames(grupos)",
        '  reps <- medias_info[trats, "r"]',
        '  ep <- medias_info[trats, "std"] / sqrt(reps)',
        f"  erro_calc <- {expr_erro_r}",
        "  desbalanceado <- length(unique(reps)) > 1",
        "  if (!is.null(teste$statistics$MSD) && length(teste$statistics$MSD) > 0) {",
        "    dms_val <- round(teste$statistics$MSD, 4)",
        "  } else {",
        "    q_crit <- qtukey(1 - alfa, nmeans = length(trats), df = df.residual(modelo))",
        "    r_harm <- length(reps) / sum(1 / reps)",
        "    dms_val <- round(q_crit * sqrt(qm_res / r_harm), 4)",
        "  }",
        "",
        "  tabela <- data.frame(",
        "    Variavel = v,",
        "    Tratamento = factor(trats, levels = levels(subdados$Tratamento)),",
        "    Rep = reps,",
        "    Media = round(grupos[[1]], 4),",
        "    EP = round(ep, 4),",
        "    Erro_Plot = erro_calc,",
        '    Grupo = trimws(as.character(grupos[["groups"]])),',
        "    DMS = dms_val,",
        "    CV_pct = round(teste$statistics$CV, 2),",
        "    row.names = NULL",
        "  )",
        "  tabela <- tabela[order(tabela$Tratamento), ]",
        '  resultados_tukey[[v]] <- tabela[, c("Variavel", "Tratamento", "Rep", "Media", "EP", "Grupo", "DMS", "CV_pct")]',
        "  resultados_pares_tukey[[v]] <- teste_pares",
        "",
        txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "TUKEY HSD - Variavel:", "TUKEY HSD - Variable:", "TUKEY HSD - Variable:", "TUKEY HSD - Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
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
        f'    cat("{txt_idioma(config, "AVISO: Teste F da ANOVA nao significativo (p =", "WARNING: ANOVA F-test non-significant (p =", "AVISO: Prueba F del ANOVA no significativa (p =", "WARNUNG: ANOVA F-Test nicht signifikant (p =")}", round(p_trat, 4), "{txt_idioma(config, "> alfa). Letras exibidas apenas para referencia.", "> alpha). Letters shown for reference only.", "> alfa). Letras mostradas solo como referencia.", "> Alpha). Buchstaben nur zur Referenz angezeigt.")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, "Comparacao de Medias (Tukey HSD):", "Mean Comparison (Tukey HSD):", "Comparacion de Medias (Tukey HSD):", "Mittelwertvergleich (Tukey HSD):")}\\n")',
        "  print(resultados_tukey[[v]], row.names = FALSE)",
        "  if (!is.null(teste_pares) && nrow(teste_pares) > 0 && nrow(teste_pares) <= 28) {",
        f'    cat("\\n{txt_idioma(config, "Contrastes Par-a-Par (Diferenca, p-valor e IC):", "Pairwise Contrasts (Difference, p-value and CI):", "Contrastes por Pares (Diferencia, valor p e IC):", "Paarweise Kontraste (Differenz, p-Wert und KI):")}\\n")',
        "    print(round(teste_pares[, intersect(names(teste_pares), c(\"difference\", \"pvalue\", \"LCL\", \"UCL\"))], 4))",
        "  }",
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
        "  graficos_tukey[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_tukey) > 0) {",
        "  tabela_final_tukey <- do.call(rbind, resultados_tukey)",
        "  rownames(tabela_final_tukey) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(config, "Tukey", [("Medias_Tukey", "tabela_final_tukey")]),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"