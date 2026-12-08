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
def _montar_camadas_pontos_dunnett(cfg_graf: dict) -> tuple[list[str], list[str]]:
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
            '    scale_color_manual(values = cores_pts_trat, guide = "none") +'
        ]
        return camada_pts, escala_pts

    cor_expr = (
        'ifelse(length(paleta_base) >= 3, paleta_base[3], "#C84B31")'
        if modo_cor == "destaque"
        else f'"{cor_txt}"'
    )
    camada_pts = [
        f"    geom_jitter(data = subdados, aes(x = Tratamento, y = Valor_Y), width = 0.14, shape = {forma}, size = 2.2, stroke = 0.85, alpha = 0.80, color = {cor_expr}, inherit.aes = FALSE) +"
    ]
    return camada_pts, []


#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_dunnett(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    tratamento = fatores.get("tratamento", "")
    controle = str(fatores.get("controle", "")).strip()
    bloco = fatores.get("bloco", "")
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not tratamento:
        raise ValueError("Coluna de tratamento não informada para o Dunnett.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = ["multcomp", "ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    tratamento_esc = escapar_texto_r(tratamento)
    bloco_esc = escapar_texto_r(bloco)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    label_ctrl_modo = cfg_graf["dunnett_label_ctrl"]
    expr_titulo = montar_titulo_grafico_r(cfg_graf, 'paste("Dunnett -", v)')
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_trat", "v")

    if barra_erro == "sd":
        expr_erro_agg = "if (length(x) > 1) sd(x) else 0"
    elif barra_erro == "ci":
        expr_erro_agg = "if (length(x) > 1) qt(0.975, df = length(x) - 1) * (sd(x) / sqrt(length(x))) else 0"
    elif barra_erro == "none":
        expr_erro_agg = "0"
    else:
        expr_erro_agg = "if (length(x) > 1) sd(x) / sqrt(length(x)) else 0"

    if label_ctrl_modo == "controle":
        expr_rotulo_ctrl = txt_idioma(config, '"Controle"', '"Control"', '"Control"', '"Kontrolle"')
    elif label_ctrl_modo == "vazio":
        expr_rotulo_ctrl = '""'
    else:
        expr_rotulo_ctrl = "tratamento_controle"

    camada_erro = (
        [f'    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), width = 0.18, linewidth = 0.5, color = "{cor_txt}") +']
        if barra_erro != "none"
        else []
    )
    camada_letras = (
        [f'    geom_text(aes(y = Media + erro_vis + offset_lbl, label = Status_vs_Controle), fontface = "bold", size = 3.8, color = "{cor_txt}") +']
        if cfg_graf["mostrar_letras"]
        else []
    )
    camada_pontos, escala_pontos = _montar_camadas_pontos_dunnett(cfg_graf)
    tem_limite_y_manual = cfg_graf["y_min"] is not None or cfg_graf["y_max"] is not None

    if cfg_graf["mostrar_pontos"]:
        linhas_vals_y = [
            "  vals_min <- c(tabela_m$Media - erro_vis, subdados$Valor_Y)",
            "  vals_max <- c(tabela_m$Media + erro_vis, subdados$Valor_Y)",
        ]
    else:
        linhas_vals_y = [
            "  vals_min <- tabela_m$Media - erro_vis",
            "  vals_max <- tabela_m$Media + erro_vis",
        ]

    if cfg_graf["ancorar_zero"]:
        bloco_escala_y = [
            "  limite_inf <- min(0, min(vals_min, na.rm = TRUE) * 1.15)",
            "  limite_sup <- max(0.0001, max(vals_max, na.rm = TRUE) * 1.22)",
            "  offset_lbl <- (limite_sup - limite_inf) * 0.04",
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
            "  offset_lbl <- amplitude_y * 0.06",
            "  escala_y <- scale_y_continuous(expand = expansion(mult = c(0.08, 0.18)))",
        ]
        camada_coord_auto = []

    #========= 4. PREPARAÇÃO DE BLOCO E TRATAMENTO CONTROLE ==============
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
        formula_r = "Valor_Y ~ Bloco + Trat_Dunnett"
        nota_desbalanceado = f'    cat("{txt_idioma(config, "NOTA: DBC com parcelas desbalanceadas (ANOVA Tipo I sequencial).", "NOTE: Unbalanced RBD plots (sequential Type I ANOVA).", "NOTA: DBCA con parcelas desbalanceadas (ANOVA Tipo I secuencial).", "HINWEIS: Unbalancierte RBD-Parzellen (sequentielle Typ-I-ANOVA).")}\\n")'
    else:
        bloco_prep = []
        filtro_extra = ""
        bloco_sub = ""
        bloco_check = []
        formula_r = "Valor_Y ~ Trat_Dunnett"
        nota_desbalanceado = f'    cat("{txt_idioma(config, "NOTA: Numero de repeticoes desigual entre tratamentos.", "NOTE: Unequal sample sizes across treatments.", "NOTA: Numero desigual de repeticiones entre tratamientos.", "HINWEIS: Ungleiche Stichprobengroessen zwischen Behandlungen.")}\\n")'

    if controle:
        ctrl_esc = escapar_texto_r(controle)
        msg_ctrl1 = txt_idioma(config, "Controle '", "Control '", "Control '", "Kontrolle '")
        msg_ctrl2 = txt_idioma(config, "' nao encontrado nos tratamentos da planilha. Niveis lidos: ", "' not found among spreadsheet treatments. Available levels: ", "' no encontrado en los tratamientos de la hoja. Niveles leidos: ", "' nicht in den Behandlungen gefunden. Verfuegbare Stufen: ")
        bloco_controle = [
            f'tratamento_controle <- trimws("{ctrl_esc}")',
            "niveis_disponiveis <- levels(dados$Tratamento)",
            "if (!(tratamento_controle %in% niveis_disponiveis)) {",
            "  idx_ci <- which(tolower(niveis_disponiveis) == tolower(tratamento_controle))",
            "  if (length(idx_ci) > 0) {",
            "    tratamento_controle <- niveis_disponiveis[idx_ci[1]]",
            "  } else {",
            f'    stop(paste0("{msg_ctrl1}", tratamento_controle, "{msg_ctrl2}", paste(niveis_disponiveis, collapse = ", ")))',
            "  }",
            "}",
        ]
    else:
        bloco_controle = [
            "tratamento_controle <- levels(dados$Tratamento)[1]",
        ]

    #========= 5. CABEÇALHO R E INICIALIZAÇÃO ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: TESTE DE COMPARACAO COM CONTROLE (DUNNETT)",
            "# EASYR | ANALYSIS: DUNNETT COMPARISON AGAINST CONTROL TEST",
            "# EASYR | ANALISIS: PRUEBA DE COMPARACION CON CONTROL (DUNNETT)",
            "# EASYR | ANALYSE: DUNNETT-VERGLEICH GEGEN KONTROLLE",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA, FATORES E CONTROLE -----------------------------", "# [02] DATA IMPORT, FACTORS AND CONTROL ---------------------------------------", "# [02] IMPORTACION DE DATOS, FACTORES Y CONTROL -------------------------------", "# [02] DATENIMPORT, FAKTOREN UND KONTROLLE ------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f'col_trat <- resolver_coluna_easyr(dados, "{tratamento_esc}")',
        "dados$Tratamento <- fator_ordenado_easyr(dados[[col_trat]])",
        *bloco_prep,
        *bloco_controle,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, "Dunnett"),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_dunnett <- list()",
        "resultados_dunnett <- list()",
        "medias_dunnett <- list()",
        "graficos_dunnett <- list()",
        "",

        #========= 6. LOOP POR VARIÁVEL: ANOVA E CONTRASTES DE DUNNETT ==============
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem e validacao do controle e tratamentos ----", "  # [05.1] Filtering and validating control and treatments ----", "  # [05.1] Filtrado y validacion del control y tratamientos ----", "  # [05.1] Filterung und Pruefung von Kontrolle und Behandlungen ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  validos <- !is.na(y_num) & !is.na(dados$Tratamento){filtro_extra}",
        "  subdados <- data.frame(",
        "    Tratamento = droplevels(dados$Tratamento[validos]),",
        f"    {bloco_sub}",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (!(tratamento_controle %in% levels(subdados$Tratamento))) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (controle sem dados validos):", "Variable skipped (control has no valid observations):", "Variable omitida (control sin datos validos):", "Variable uebersprungen (Kontrolle ohne gueltige Daten):")}", v))',
        "    next",
        "  }",
        "  if (nlevels(subdados$Tratamento) < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 tratamentos validos):", "Variable skipped (fewer than 2 valid treatments):", "Variable omitida (menos de 2 tratamientos validos):", "Variable uebersprungen (weniger als 2 gueltige Behandlungen):")}", v))',
        "    next",
        "  }",
        *bloco_check,
        "",
        txt_idioma(config, "  # [05.2] ANOVA e pressupostos (Normalidade e Variancias) ----", "  # [05.2] ANOVA and assumptions (Normality and Variances) ----", "  # [05.2] ANOVA y supuestos (Normalidad y Varianzas) ----", "  # [05.2] ANOVA und Voraussetzungen (Normalitaet und Varianzen) ----"),
        "  subdados$Trat_Dunnett <- relevel(subdados$Tratamento, ref = tratamento_controle)",
        f"  modelo <- aov({formula_r}, data = subdados)",
        "  if (df.residual(modelo) == 0) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem repeticoes suficientes para estimar o residuo):", "Variable skipped (insufficient replications to estimate residual error):", "Variable omitida (sin repeticiones suficientes para estimar el residuo):", "Variable uebersprungen (unzureichende Wiederholungen fuer den Restfehler):")}", v))',
        "    next",
        "  }",
        "",
        "  tab_anova <- as.data.frame(anova(modelo))",
        '  qm_res <- tab_anova[nrow(tab_anova), "Mean Sq"]',
        '  p_trat <- tab_anova["Trat_Dunnett", "Pr(>F)"]',
        "  if (is.na(qm_res) || qm_res <= 1e-12) {",
        f'    warning(paste("{txt_idioma(config, "Variavel sem variancia residual (dados constantes):", "Variable has no residual variance (constant data):", "Variable sin varianza residual (datos constantes):", "Variable ohne Restvarianz (konstante Daten):")}", v))',
        "    next",
        "  }",
        "  resultados_anova_dunnett[[v]] <- tab_anova",
        "  cv_pct <- round((sqrt(qm_res) / mean(subdados$Valor_Y, na.rm = TRUE)) * 100, 2)",
        "",
        "  res_mod <- residuals(modelo)",
        "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
        "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  tab_trats <- table(subdados$Trat_Dunnett)",
        "  desbalanceado <- length(unique(as.integer(tab_trats))) > 1",
        "  bt_teste <- if (all(tab_trats >= 2)) {",
        "    tryCatch(bartlett.test(Valor_Y ~ Trat_Dunnett, data = subdados), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, subdados$Trat_Dunnett)",
        "",
        txt_idioma(
            config,
            "  # [05.3] Contrastes simultaneos contra o controle (Dunnett) ----",
            "  # [05.3] Simultaneous contrasts against control (Dunnett) ----",
            "  # [05.3] Contrastes simultaneos frente al control (Dunnett) ----",
            "  # [05.3] Simultane Kontraste gegen Kontrolle (Dunnett) ----",
        ),
        '  dun <- glht(modelo, linfct = mcp(Trat_Dunnett = "Dunnett"))',
        "  set.seed(2026)",
        '  res_dun <- summary(dun, test = adjusted("single-step"))',
        "  set.seed(2026)",
        "  ci_dun <- confint(dun, level = 1 - alfa)$confint",
        "  p_vals <- as.numeric(res_dun$test$pvalues)",
        '  sig_vec <- ifelse(p_vals > alfa, "ns", ifelse(p_vals <= 0.001, "***", ifelse(p_vals <= 0.01, "**", "*")))',
        "",
        "  tab_contrastes <- data.frame(",
        "    Variavel = v,",
        "    Contraste = names(res_dun$test$coefficients),",
        "    Diferenca = round(as.numeric(res_dun$test$coefficients), 4),",
        '    IC_Inf = round(ci_dun[, "lwr"], 4),',
        '    IC_Sup = round(ci_dun[, "upr"], 4),',
        "    t_calc = round(as.numeric(res_dun$test$tstat), 4),",
        "    p_valor = round(p_vals, 6),",
        "    Significancia = sig_vec,",
        "    row.names = NULL",
        "  )",
        "  resultados_dunnett[[v]] <- tab_contrastes",
        "",
        f"  resumo <- aggregate(subdados$Valor_Y, by = list(Tratamento = subdados$Trat_Dunnett), FUN = function(x) c(rep = length(x), media = mean(x), ep = if (length(x) > 1) sd(x) / sqrt(length(x)) else NA_real_, erro = {expr_erro_agg}))",
        "  niveis_ord <- as.character(resumo$Tratamento)",
        f"  rotulos_sig <- c({expr_rotulo_ctrl}, sig_vec)",
        "  tabela_m <- data.frame(",
        "    Variavel = v,",
        "    Tratamento = factor(niveis_ord, levels = niveis_ord),",
        '    Rep = as.integer(resumo$x[, "rep"]),',
        '    Media = round(resumo$x[, "media"], 4),',
        '    EP = round(resumo$x[, "ep"], 4),',
        '    Erro_Plot = resumo$x[, "erro"],',
        "    Status_vs_Controle = rotulos_sig,",
        "    row.names = NULL",
        "  )",
        '  medias_dunnett[[v]] <- tabela_m[, c("Variavel", "Tratamento", "Rep", "Media", "EP", "Status_vs_Controle")]',
        "",
        txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "DUNNETT - Variavel:", "DUNNETT - Variable:", "DUNNETT - Variable:", "DUNNETT - Variable:")}", v, "| {txt_idioma(config, "Controle:", "Control:", "Control:", "Kontrolle:")}", tratamento_controle, "| CV% =", cv_pct, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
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
        "      grid_ls <- expand.grid(Trat_Dunnett = levels(subdados$Trat_Dunnett), Bloco = levels(subdados$Bloco))",
        "      grid_ls$pred <- suppressWarnings(predict(modelo, newdata = grid_ls))",
        "      ls_means <- aggregate(pred ~ Trat_Dunnett, data = grid_ls, FUN = mean)",
        "      ls_means$pred <- round(ls_means$pred, 4)",
        '      names(ls_means) <- c("Tratamento", "Media_Ajustada_LSMeans")',
        f'      cat("   -> {txt_idioma(config, "Medias Ajustadas (LS-Means, efeito de bloco equilibrado):", "Adjusted Means (LS-Means, balanced across blocks):", "Medias Ajustadas (LS-Means, efecto de bloque equilibrado):", "Adjustierte Mittelwerte (LS-Means, ueber Bloecke balanciert):")}\\n")',
        "      print(ls_means, row.names = FALSE)",
        "    }",
        "  }",
        "  if (!is.na(p_trat) && p_trat > alfa) {",
        f'    cat("{txt_idioma(config, "AVISO: Teste F da ANOVA nao significativo (p =", "WARNING: ANOVA F-test non-significant (p =", "AVISO: Prueba F del ANOVA no significativa (p =", "WARNUNG: ANOVA F-Test nicht signifikant (p =")}", round(p_trat, 4), "{txt_idioma(config, "> alfa).", "> alpha).", "> alfa).", "> Alpha).")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, "Contrastes vs Controle (Dunnett):", "Contrasts vs Control (Dunnett):", "Contrastes vs Control (Dunnett):", "Kontraste vs Kontrolle (Dunnett):")}\\n")',
        "  print(tab_contrastes, row.names = FALSE)",
        f'  cat("\\n{txt_idioma(config, "Medias e Significancia vs Controle:", "Means and Significance vs Control:", "Medias y Significancia vs Control:", "Mittelwerte und Signifikanz vs Kontrolle:")}\\n")',
        "  print(medias_dunnett[[v]], row.names = FALSE)",
        "",

        #========= 7. GRÁFICO DE COMPARAÇÃO PERSONALIZADO (GGPLOT2) ==============
        txt_idioma(config, "  # [05.5] Construcao do grafico de comparacao (ggplot2) ----", "  # [05.5] Comparison chart construction (ggplot2) ----", "  # [05.5] Construccion del grafico de comparacion (ggplot2) ----", "  # [05.5] Erstellung des Vergleichsdiagramms (ggplot2) ----"),
        '  cor_ctrl <- ifelse(length(paleta_base) >= 2, paleta_base[2], "#503C2C")',
        "  cor_trat <- paleta_base[1]",
        "  cores_pts_trat <- colorRampPalette(paleta_base)(nlevels(tabela_m$Tratamento))",
        f'  rotulo_leg_ctrl <- paste0("{txt_idioma(config, "Controle (", "Control (", "Control (", "Kontrolle (")}", tratamento_controle, ")")',
        f'  rotulo_leg_trat <- "{txt_idioma(config, "Tratamentos", "Treatments", "Tratamientos", "Behandlungen")}"',
        "  tabela_m$Tipo <- ifelse(as.character(tabela_m$Tratamento) == tratamento_controle, rotulo_leg_ctrl, rotulo_leg_trat)",
        "  tabela_m$Tipo <- factor(tabela_m$Tipo, levels = c(rotulo_leg_ctrl, rotulo_leg_trat))",
        "  cores_fill_dun <- setNames(c(cor_ctrl, cor_trat), c(rotulo_leg_ctrl, rotulo_leg_trat))",
        "  erro_vis <- ifelse(is.na(tabela_m$Erro_Plot), 0, tabela_m$Erro_Plot)",
        *linhas_vals_y,
        *bloco_escala_y,
        "",
        "  p <- ggplot(tabela_m, aes(x = Tratamento, y = Media, fill = Tipo)) +",
        f'    geom_col(width = 0.62, color = "{cor_txt}", linewidth = 0.4) +',
        *camada_erro,
        *camada_pontos,
        *camada_letras,
        "    scale_fill_manual(values = cores_fill_dun) +",
        *escala_pontos,
        "    escala_y +",
        *camada_coord_auto,
        f'    labs(title = {expr_titulo}, subtitle = paste("{txt_idioma(config, "Referencia:", "Reference:", "Referencia:", "Referenz:")}", tratamento_controle), x = {expr_x}, y = {expr_y}, fill = NULL)',
        "  p <- aplicar_tema_easyr(p, tem_legenda = TRUE, girar_eixo_x = TRUE)",
        "",
        txt_idioma(config, "  # [05.6] Salvamento do grafico na pasta ----", "  # [05.6] Saving plot to folder ----", "  # [05.6] Guardado del grafico en carpeta ----", "  # [05.6] Speichern des Plots im Ordner ----"),
        "  graficos_dunnett[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",

        #========= 8. CONSOLIDAÇÃO DA TABELA FINAL ==============
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_dunnett) > 0) {",
        "  tabela_final_dunnett <- do.call(rbind, resultados_dunnett)",
        "  rownames(tabela_final_dunnett) <- NULL",
        "}",
        "if (length(medias_dunnett) > 0) {",
        "  tabela_final_medias_dunnett <- do.call(rbind, medias_dunnett)",
        "  rownames(tabela_final_medias_dunnett) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            "Dunnett",
            [
                ("Contrastes_Dunnett", "tabela_final_dunnett"),
                ("Medias_Dunnett", "tabela_final_medias_dunnett"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"