#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_bloco_salvar_grafico,
    montar_cabecalho_pacotes,
    montar_helper_scott_knott_r,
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
def _montar_camadas_pontos_dql(cfg_graf: dict) -> tuple[list[str], list[str]]:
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
def gerar_script_dql(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    tratamento = fatores.get("tratamento", "")
    linha = fatores.get("linha", "")
    coluna = fatores.get("coluna", "")
    teste_medias = str(config.get("teste_medias", "tukey")).strip().lower()
    if teste_medias not in ("tukey", "scott_knott"):
        teste_medias = "tukey"
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not tratamento:
        raise ValueError("Coluna de tratamento não informada para o DQL.")
    if not linha or not coluna:
        raise ValueError("Informe as colunas de Linha e Coluna para o Quadrado Latino (DQL).")
    if len({tratamento, linha, coluna}) < 3:
        raise ValueError("Tratamento, Linha e Coluna devem ser colunas distintas no DQL.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = [
        *(["agricolae"] if teste_medias == "tukey" else []),
        "ggplot2",
        *pacotes_leitura_dados(caminho, aba),
        *pacotes_exportacao_tabelas(config),
    ]

    tratamento_esc = escapar_texto_r(tratamento)
    linha_esc = escapar_texto_r(linha)
    coluna_esc = escapar_texto_r(coluna)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    nome_teste = "Scott-Knott" if teste_medias == "scott_knott" else "Tukey HSD"

    expr_titulo = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste("DQL -", v)', 'paste("LSD -", v)', 'paste("DCL -", v)', 'paste("LSD -", v)'),
    )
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
    camada_pontos, escala_pontos = _montar_camadas_pontos_dql(cfg_graf)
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
        camada_coord_auto = [] if tem_limite_y_manual else ["    coord_cartesian(ylim = c(limite_inf, limite_sup)) +"]
    else:
        bloco_escala_y = [
            "  amplitude_y <- max(0.0001, max(vals_max, na.rm = TRUE) - min(vals_min, na.rm = TRUE))",
            "  offset_letra <- amplitude_y * 0.06",
            "  escala_y <- scale_y_continuous(expand = expansion(mult = c(0.08, 0.18)))",
        ]
        camada_coord_auto = []

    if teste_medias == "scott_knott":
        bloco_pos_hoc = [
            "  teste <- sk_agrupamento_easyr(subdados$Valor_Y, subdados$Tratamento, df.residual(modelo), qm_res, alfa = alfa)",
            "  grupos <- teste$groups",
            "  medias_info <- teste$means",
            "  trats <- rownames(grupos)",
            '  reps <- medias_info[trats, "r"]',
            '  ep <- medias_info[trats, "std"] / sqrt(reps)',
            f"  erro_calc <- {expr_erro_r}",
            "  desbalanceado <- length(unique(reps)) > 1 || nrow(subdados) < (nlevels(subdados$Linha) * nlevels(subdados$Coluna))",
            "  cv_pct <- round((sqrt(qm_res) / mean(subdados$Valor_Y, na.rm = TRUE)) * 100, 2)",
            "  tabela <- data.frame(",
            "    Variavel = v,",
            "    Tratamento = factor(trats, levels = levels(subdados$Tratamento)),",
            "    Rep = reps,",
            "    Media = round(grupos[[1]], 4),",
            "    EP = round(ep, 4),",
            "    Erro_Plot = erro_calc,",
            '    Grupo = trimws(as.character(grupos[["groups"]])),',
            "    CV_pct = cv_pct,",
            "    row.names = NULL",
            "  )",
            "  tabela <- tabela[order(tabela$Tratamento), ]",
            '  resultados_medias_dql[[v]] <- tabela[, c("Variavel", "Tratamento", "Rep", "Media", "EP", "Grupo", "CV_pct")]',
        ]
    else:
        bloco_pos_hoc = [
            '  teste <- HSD.test(modelo, "Tratamento", alpha = alfa, group = TRUE, unbalanced = TRUE, console = FALSE)',
            "  grupos <- teste$groups",
            "  medias_info <- teste$means",
            "  trats <- rownames(grupos)",
            '  reps <- medias_info[trats, "r"]',
            '  ep <- medias_info[trats, "std"] / sqrt(reps)',
            f"  erro_calc <- {expr_erro_r}",
            "  desbalanceado <- length(unique(reps)) > 1 || nrow(subdados) < (nlevels(subdados$Linha) * nlevels(subdados$Coluna))",
            "  if (!is.null(teste$statistics$MSD) && length(teste$statistics$MSD) == 1 && is.finite(teste$statistics$MSD)) {",
            "    dms_val <- round(teste$statistics$MSD, 4)",
            "  } else {",
            "    q_crit <- qtukey(1 - alfa, nmeans = length(trats), df = df.residual(modelo))",
            "    r_harm <- length(reps) / sum(1 / reps)",
            "    dms_val <- round(q_crit * sqrt(qm_res / r_harm), 4)",
            "  }",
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
            '  resultados_medias_dql[[v]] <- tabela[, c("Variavel", "Tratamento", "Rep", "Media", "EP", "Grupo", "DMS", "CV_pct")]',
        ]

    #========= 4. CABEÇALHO R E PREPARAÇÃO DOS FATORES ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            f"# EASYR | ANALISE: DELINEAMENTO EM QUADRADO LATINO (DQL - {nome_teste.upper()})",
            f"# EASYR | ANALYSIS: LATIN SQUARE DESIGN (LSD - {nome_teste.upper()})",
            f"# EASYR | ANALISIS: DISENO CUADRADO LATINO (DCL - {nome_teste.upper()})",
            f"# EASYR | ANALYSE: LATEINISCHES QUADRAT (LSD - {nome_teste.upper()})",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E FATORES ---------------------------------------", "# [02] DATA IMPORT AND FACTORS ------------------------------------------------", "# [02] IMPORTACION DE DATOS Y FACTORES ----------------------------------------", "# [02] DATENIMPORT UND FAKTOREN -----------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f'col_trat <- resolver_coluna_easyr(dados, "{tratamento_esc}")',
        f'col_linha <- resolver_coluna_easyr(dados, "{linha_esc}")',
        f'col_coluna <- resolver_coluna_easyr(dados, "{coluna_esc}")',
        "dados$Tratamento <- fator_ordenado_easyr(dados[[col_trat]])",
        "dados$Linha <- fator_ordenado_easyr(dados[[col_linha]])",
        "dados$Coluna <- fator_ordenado_easyr(dados[[col_coluna]])",
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        *(montar_helper_scott_knott_r() if teste_medias == "scott_knott" else []),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "DQL", "LSD", "DCL", "LSD")),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_dql <- list()",
        "pressupostos_dql <- list()",
        "resultados_medias_dql <- list()",
        "medias_ajustadas_dql <- list()",
        "graficos_dql <- list()",
        "",
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem e limpeza dos dados validos ----", "  # [05.1] Filtering and cleaning valid observations ----", "  # [05.1] Filtrado y limpieza de datos validos ----", "  # [05.1] Filterung und Bereinigung gueltiger Daten ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        "  validos <- !is.na(y_num) & !is.na(dados$Tratamento) & !is.na(dados$Linha) & !is.na(dados$Coluna)",
        "  subdados <- data.frame(",
        "    Tratamento = droplevels(dados$Tratamento[validos]),",
        "    Linha = droplevels(dados$Linha[validos]),",
        "    Coluna = droplevels(dados$Coluna[validos]),",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (nlevels(subdados$Tratamento) < 2 || nlevels(subdados$Linha) < 2 || nlevels(subdados$Coluna) < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (niveis insuficientes de Tratamento, Linha ou Coluna):", "Variable skipped (insufficient Treatment, Row, or Column levels):", "Variable omitida (niveles insuficientes de Tratamiento, Fila o Columna):", "Variable uebersprungen (unzureichende Stufen fuer Behandlung, Zeile oder Spalte):")}", v))',
        "    next",
        "  }",
        "",
        txt_idioma(config, "  # [05.2] Analise de Variancia (ANOVA - DQL) e pressupostos ----", "  # [05.2] Analysis of Variance (ANOVA - LSD) and assumptions ----", "  # [05.2] Analisis de Varianza (ANOVA - DCL) y supuestos ----", "  # [05.2] Varianzanalyse (ANOVA - LSD) und Voraussetzungen ----"),
        "  modelo <- aov(Valor_Y ~ Linha + Coluna + Tratamento, data = subdados)",
        "  if (df.residual(modelo) == 0) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem graus de liberdade suficientes para estimar o residuo):", "Variable skipped (insufficient residual degrees of freedom):", "Variable omitida (sin grados de libertad suficientes para el residuo):", "Variable uebersprungen (unzureichende Restfreiheitsgrade):")}", v))',
        "    next",
        "  }",
        "  tab_anova <- as.data.frame(anova(modelo))",
        '  qm_res <- tab_anova[nrow(tab_anova), "Mean Sq"]',
        "  if (is.na(qm_res) || qm_res <= 1e-12) {",
        f'    warning(paste("{txt_idioma(config, "Variavel sem variancia residual (dados constantes):", "Variable has no residual variance (constant data):", "Variable sin varianza residual (datos constantes):", "Variable ohne Restvarianz (konstante Daten):")}", v))',
        "    next",
        "  }",
        '  p_trat <- tab_anova["Tratamento", "Pr(>F)"]',
        '  p_linha <- tab_anova["Linha", "Pr(>F)"]',
        '  p_coluna <- tab_anova["Coluna", "Pr(>F)"]',
        "  res_mod <- residuals(modelo)",
        "  p_shapiro <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) tryCatch(shapiro.test(res_mod)$p.value, error = function(e) NA_real_) else NA_real_",
        "  p_bartlett <- if (all(table(subdados$Tratamento) >= 2)) tryCatch(bartlett.test(Valor_Y ~ Tratamento, data = subdados)$p.value, error = function(e) NA_real_) else NA_real_",
        "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, subdados$Tratamento)",
        "  p_levene <- lev_teste$p",
        "  pressupostos_dql[[v]] <- data.frame(",
        "    Variavel = v,",
        '    F_trat = round(tab_anova["Tratamento", "F value"], 4),',
        "    p_trat = round(p_trat, 6),",
        "    p_linha = round(p_linha, 6),",
        "    p_coluna = round(p_coluna, 6),",
        "    Shapiro_p = round(p_shapiro, 4),",
        "    Bartlett_p = round(p_bartlett, 4),",
        "    Levene_BF_p = round(p_levene, 4),",
        "    row.names = NULL",
        "  )",
        "  resultados_anova_dql[[v]] <- tab_anova",
        "",
        txt_idioma(config, f"  # [05.3] Comparacao de medias ({nome_teste}) ----", f"  # [05.3] Mean comparison ({nome_teste}) ----", f"  # [05.3] Comparacion de medias ({nome_teste}) ----", f"  # [05.3] Mittelwertvergleich ({nome_teste}) ----"),
        *bloco_pos_hoc,
        "  if (desbalanceado) {",
        "    grade_ls <- expand.grid(Tratamento = levels(subdados$Tratamento), Linha = levels(subdados$Linha), Coluna = levels(subdados$Coluna))",
        "    grade_ls$pred <- suppressWarnings(predict(modelo, newdata = grade_ls))",
        "    ls_tab <- aggregate(pred ~ Tratamento, data = grade_ls, FUN = mean, na.rm = TRUE)",
        '    names(ls_tab)[2] <- "Media_Ajustada_LSMeans"',
        "    ls_tab$Media_Ajustada_LSMeans <- round(ls_tab$Media_Ajustada_LSMeans, 4)",
        "    medias_ajustadas_dql[[v]] <- ls_tab",
        "  }",
        "",
        txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "DQL - Variavel:", "LSD - Variable:", "DCL - Variable:", "LSD - Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
        '  cat("==============================================\\n")',
        "  print(tab_anova)",
        f'  cat("\\n{txt_idioma(config, "Pressupostos (Normalidade e Homocedasticidade):", "Assumptions (Normality and Homoscedasticity):", "Supuestos (Normalidad y Homocedasticidad):", "Voraussetzungen (Normalitaet und Homoskedastizitaet):")}\\n")',
        "  print(pressupostos_dql[[v]], row.names = FALSE)",
        "  if ((!is.na(p_shapiro) && p_shapiro <= alfa) || (!is.na(p_bartlett) && p_bartlett <= alfa) || (!is.na(p_levene) && p_levene <= alfa)) {",
        f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou abordagem robusta.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a robust approach.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o un enfoque robusto.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation.")}\\n")',
        "    sugerir_boxcox_easyr(modelo)",
        "  }",
        "  if (desbalanceado && !is.null(medias_ajustadas_dql[[v]])) {",
        f'    cat("\\n{txt_idioma(config, "NOTA: DQL com parcelas perdidas — Medias Ajustadas (LS-Means):", "NOTE: Unbalanced LSD — Adjusted Means (LS-Means):", "NOTA: DCL desbalanceado — Medias Ajustadas (LS-Means):", "HINWEIS: Unbalanciertes LSD — Adjustierte Mittelwerte (LS-Means):")}\\n")',
        "    print(medias_ajustadas_dql[[v]], row.names = FALSE)",
        "  }",
        "  if (!is.na(p_trat) && p_trat > alfa) {",
        f'    cat("{txt_idioma(config, "AVISO: Teste F da ANOVA nao significativo (p =", "WARNING: ANOVA F-test non-significant (p =", "AVISO: Prueba F del ANOVA no significativa (p =", "WARNUNG: ANOVA F-Test nicht signifikant (p =")}", round(p_trat, 4), "{txt_idioma(config, "> alfa). Letras exibidas apenas para referencia.", "> alpha). Letters shown for reference only.", "> alfa). Letras mostradas solo como referencia.", "> Alpha). Buchstaben nur zur Referenz angezeigt.")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, f"Comparacao de Medias ({nome_teste}):", f"Mean Comparison ({nome_teste}):", f"Comparacion de Medias ({nome_teste}):", f"Mittelwertvergleich ({nome_teste}):")}\\n")',
        "  print(resultados_medias_dql[[v]], row.names = FALSE)",
        "",
        txt_idioma(config, "  # [05.5] Construcao do grafico de colunas (ggplot2) ----", "  # [05.5] Column chart construction (ggplot2) ----", "  # [05.5] Construccion del grafico de columnas (ggplot2) ----", "  # [05.5] Erstellung des Saeulendiagramms (ggplot2) ----"),
        "  cores_trat <- colorRampPalette(paleta_base)(nlevels(tabela$Tratamento))",
        "  erro_vis <- ifelse(is.na(tabela$Erro_Plot), 0, tabela$Erro_Plot)",
        *linhas_vals_y,
        *bloco_escala_y,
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
        "  graficos_dql[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_medias_dql) > 0) {",
        "  tabela_final_dql <- do.call(rbind, resultados_medias_dql)",
        "  resumo_anova_dql <- do.call(rbind, pressupostos_dql)",
        "  rownames(tabela_final_dql) <- NULL",
        "  rownames(resumo_anova_dql) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "DQL", "LSD", "DCL", "LSD"),
            [("ANOVA", "resultados_anova_dql"), ("Pressupostos", "resumo_anova_dql"), ("Medias", "tabela_final_dql"), ("LS_Means", "medias_ajustadas_dql")],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"
