#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_bloco_salvar_grafico,
    montar_cabecalho_pacotes,
    montar_formas_r,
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


#========= 2. HELPER DE PONTOS INDIVIDUAIS (MULTI-MARCADORES POR FATOR B) ==============
def _montar_camadas_pontos_fat(cfg_graf: dict) -> tuple[list[str], list[str]]:
    if not cfg_graf["mostrar_pontos"]:
        return [], []

    modo_cor = cfg_graf["ponto_cor_modo"]
    cor_txt = cfg_graf["cor_texto"]

    if modo_cor == "paleta":
        camada_pts = [
            "    geom_point(data = subdados, aes(x = FatA, y = Valor_Y, color = FatB, shape = FatB, group = FatB), position = position_jitterdodge(jitter.width = 0.12, dodge.width = 0.72), size = 2.0, stroke = 0.85, alpha = 0.85, inherit.aes = FALSE) +"
        ]
        escala_pts = [
            '    scale_color_manual(values = cores_b, guide = "none") +',
            '    scale_shape_manual(values = formas_b, guide = "none") +',
        ]
        return camada_pts, escala_pts

    cor_expr = (
        'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
        if modo_cor == "destaque"
        else f'"{cor_txt}"'
    )
    camada_pts = [
        f"    geom_point(data = subdados, aes(x = FatA, y = Valor_Y, shape = FatB, group = FatB), position = position_jitterdodge(jitter.width = 0.12, dodge.width = 0.72), size = 2.0, stroke = 0.85, alpha = 0.75, color = {cor_expr}, inherit.aes = FALSE) +"
    ]
    escala_pts = [
        '    scale_shape_manual(values = formas_b, guide = "none") +'
    ]
    return camada_pts, escala_pts


#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_fatorial(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    fator_a = fatores.get("fator_a", "")
    fator_b = fatores.get("fator_b", "")
    fator_c = fatores.get("fator_c", "")
    bloco = fatores.get("bloco", "")
    delin_base = config.get("delineamento_base", "DIC")
    teste_medias = str(config.get("teste_medias", "tukey")).strip().lower()
    if teste_medias not in ("tukey", "scott_knott"):
        teste_medias = "tukey"
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not fator_a or not fator_b:
        raise ValueError("Informe ao menos o Fator A e o Fator B.")
    if fator_a == fator_b or (fator_c and fator_c in (fator_a, fator_b)):
        raise ValueError("Os fatores selecionados devem ser colunas distintas.")
    if delin_base == "DBC" and not bloco:
        raise ValueError("Selecione a coluna de bloco para Fatorial em DBC.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = [
        *(["agricolae"] if teste_medias == "tukey" else []),
        "ggplot2",
        *pacotes_leitura_dados(caminho, aba),
        *pacotes_exportacao_tabelas(config),
    ]

    eh_triplo = bool(fator_c)
    fator_a_esc = escapar_texto_r(fator_a)
    fator_b_esc = escapar_texto_r(fator_b)
    fator_c_esc = escapar_texto_r(fator_c)
    bloco_esc = escapar_texto_r(bloco)
    delin_label = txt_idioma(config, delin_base, "CRD" if delin_base == "DIC" else "RBD", "DCA" if delin_base == "DIC" else "DBCA", "CRD" if delin_base == "DIC" else "RBD")
    titulo_analise = (
        txt_idioma(config, "FATORIAL TRIPLO (A x B x C)", "3-WAY FACTORIAL (A x B x C)", "FACTORIAL TRIPLE (A x B x C)", "3-FACH FAKTORIELL (A x B x C)")
        if eh_triplo
        else txt_idioma(config, "FATORIAL DUPLO (A x B)", "2-WAY FACTORIAL (A x B)", "FACTORIAL DOBLE (A x B)", "2-FACH FAKTORIELL (A x B)")
    )
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    formas_r = montar_formas_r(cfg_graf["ponto_formas"])
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_a", "v")
    expr_titulo_duplo = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste("Fatorial Duplo -", v)', 'paste("2-Way Factorial -", v)', 'paste("Factorial Doble -", v)', 'paste("2-fach Faktoriell -", v)'),
    )
    expr_titulo_triplo = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste0("Fatorial Triplo (", col_c, ") - ", v)', 'paste0("3-Way Factorial (", col_c, ") - ", v)', 'paste0("Factorial Triple (", col_c, ") - ", v)', 'paste0("3-fach Faktoriell (", col_c, ") - ", v)'),
    )

    if barra_erro == "sd":
        expr_erro_agg = "if (length(x) > 1) sd(x) else 0"
    elif barra_erro == "ci":
        expr_erro_agg = "if (length(x) > 1) qt(0.975, df = length(x) - 1) * (sd(x) / sqrt(length(x))) else 0"
    elif barra_erro == "none":
        expr_erro_agg = "0"
    else:
        expr_erro_agg = "if (length(x) > 1) sd(x) / sqrt(length(x)) else 0"

    camada_erro = (
        [f'    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), position = position_dodge(width = 0.72), width = 0.2, linewidth = 0.45, color = "{cor_txt}") +']
        if barra_erro != "none"
        else []
    )
    camada_letras = (
        [f'    geom_text(aes(y = Media + erro_vis + offset_letra, label = Letra_Plot), position = position_dodge(width = 0.72), fontface = "bold", size = 3.4, color = "{cor_txt}") +']
        if cfg_graf["mostrar_letras"]
        else []
    )
    camada_pontos, escala_pontos = _montar_camadas_pontos_fat(cfg_graf)
    tem_limite_y_manual = cfg_graf["y_min"] is not None or cfg_graf["y_max"] is not None

    if cfg_graf["mostrar_pontos"]:
        linhas_vals_y = [
            "  vals_min <- c(df_plot$Media - erro_vis, subdados$Valor_Y)",
            "  vals_max <- c(df_plot$Media + erro_vis, subdados$Valor_Y)",
        ]
    else:
        linhas_vals_y = [
            "  vals_min <- df_plot$Media - erro_vis",
            "  vals_max <- df_plot$Media + erro_vis",
        ]

    if cfg_graf["ancorar_zero"]:
        bloco_escala_y = [
            "  limite_inf <- min(0, min(vals_min, na.rm = TRUE) * 1.15)",
            "  limite_sup <- max(0.0001, max(vals_max, na.rm = TRUE) * 1.24)",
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
            "  escala_y <- scale_y_continuous(expand = expansion(mult = c(0.08, 0.20)))",
        ]
        camada_coord_auto = []

    #========= 4. PREPARAÇÃO DINÂMICA DOS FATORES ==============
    prep_fatores = [
        f'col_a <- resolver_coluna_easyr(dados, "{fator_a_esc}")',
        f'col_b <- resolver_coluna_easyr(dados, "{fator_b_esc}")',
        "dados$FatA <- fator_ordenado_easyr(dados[[col_a]])",
        "dados$FatB <- fator_ordenado_easyr(dados[[col_b]])",
    ]
    filtros_validos = ["!is.na(y_num)", "!is.na(dados$FatA)", "!is.na(dados$FatB)"]
    campos_subdados = [
        "    FatA = droplevels(dados$FatA[validos]),",
        "    FatB = droplevels(dados$FatB[validos]),",
    ]
    checks_niveis = [
        "  if (nlevels(subdados$FatA) < 2 || nlevels(subdados$FatB) < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 niveis validos em FatA ou FatB):", "Variable skipped (fewer than 2 valid levels in Factor A or B):", "Variable omitida (menos de 2 niveles validos en Factor A o B):", "Variable uebersprungen (weniger als 2 gueltige Stufen in Faktor A oder B):")}", v))',
        "    next",
        "  }",
    ]
    termos_formula = ["FatA", "FatB"]
    termos_celula = ["subdados$FatA", "subdados$FatB"]

    if eh_triplo:
        prep_fatores.extend([
            f'col_c <- resolver_coluna_easyr(dados, "{fator_c_esc}")',
            "dados$FatC <- fator_ordenado_easyr(dados[[col_c]])",
        ])
        filtros_validos.append("!is.na(dados$FatC)")
        campos_subdados.append("    FatC = droplevels(dados$FatC[validos]),")
        checks_niveis.extend([
            "  if (nlevels(subdados$FatC) < 2) {",
            f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 niveis validos em FatC):", "Variable skipped (fewer than 2 valid levels in Factor C):", "Variable omitida (menos de 2 niveles validos en Factor C):", "Variable uebersprungen (weniger als 2 gueltige Stufen in Faktor C):")}", v))',
            "    next",
            "  }",
        ])
        termos_formula.append("FatC")
        termos_celula.append("subdados$FatC")

    if delin_base == "DBC":
        prep_fatores.extend([
            f'col_bloco <- resolver_coluna_easyr(dados, "{bloco_esc}")',
            "dados$Bloco <- fator_ordenado_easyr(dados[[col_bloco]])",
        ])
        filtros_validos.append("!is.na(dados$Bloco)")
        campos_subdados.append("    Bloco = droplevels(dados$Bloco[validos]),")
        checks_niveis.extend([
            "  if (nlevels(subdados$Bloco) < 2) {",
            f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 blocos validos):", "Variable skipped (fewer than 2 valid blocks):", "Variable omitida (menos de 2 bloques validos):", "Variable uebersprungen (weniger als 2 gueltige Bloecke):")}", v))',
            "    next",
            "  }",
        ])
        prefixo_bloco = "Bloco + "
    else:
        prefixo_bloco = ""

    campos_subdados.append("    Valor_Y = y_num[validos]")
    formula_r = f"Valor_Y ~ {prefixo_bloco}{' * '.join(termos_formula)}"
    condicao_validos = " & ".join(filtros_validos)
    expr_celulas = f"interaction({', '.join(termos_celula)}, drop = TRUE)"

    #========= 5. CABEÇALHO R E INICIALIZAÇÃO ==============
    linhas = [
        "# ==============================================================================",
        f"# EASYR | {txt_idioma(config, 'ANALISE: EXPERIMENTO', 'ANALYSIS:', 'ANALISIS: EXPERIMENTO', 'ANALYSE:')} {titulo_analise} ({delin_label})",
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E FATORES ---------------------------------------", "# [02] DATA IMPORT AND FACTORS ------------------------------------------------", "# [02] IMPORTACION DE DATOS Y FACTORES ----------------------------------------", "# [02] DATENIMPORT UND FAKTOREN -----------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        *prep_fatores,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        f"formas_base <- {formas_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        *(montar_helper_scott_knott_r() if teste_medias == "scott_knott" else []),
        (
            "comparar_medias_fat_easyr <- function(y, trt, gl_e, qm_e, alfa_v) sk_agrupamento_easyr(y, trt, gl_e, qm_e, alfa = alfa_v)"
            if teste_medias == "scott_knott"
            else "comparar_medias_fat_easyr <- function(y, trt, gl_e, qm_e, alfa_v) HSD.test(y, trt, gl_e, qm_e, alpha = alfa_v, group = TRUE, unbalanced = TRUE, console = FALSE)"
        ),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "Fatorial", "Factorial", "Factorial", "Faktoriell")),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_fat <- list()",
        "resultados_principais_fat <- list()",
        "resultados_anova_desdobramento_fat <- list()",
        "resultados_desdobramento_fat <- list()",
        "graficos_fatorial <- list()",
        "",

        #========= 6. LOOP POR VARIÁVEL: ANOVA E EFEITOS PRINCIPAIS ==============
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem e validacao dos niveis fatoriais ----", "  # [05.1] Filtering and validating factorial levels ----", "  # [05.1] Filtrado y validacion de niveles factoriales ----", "  # [05.1] Filterung und Pruefung der Faktorstufen ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  validos <- {condicao_validos}",
        "  subdados <- data.frame(",
        *campos_subdados,
        "  )",
        *checks_niveis,
        "",
        txt_idioma(config, "  # [05.2] ANOVA fatorial e pressupostos (Normalidade e Variancias) ----", "  # [05.2] Factorial ANOVA and assumptions (Normality and Variances) ----", "  # [05.2] ANOVA factorial y supuestos (Normalidad y Varianzas) ----", "  # [05.2] Faktorielle ANOVA und Voraussetzungen ----"),
        f"  modelo <- aov({formula_r}, data = subdados)",
        "  gl_res <- df.residual(modelo)",
        "  if (gl_res == 0) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem repeticoes suficientes para estimar o residuo):", "Variable skipped (insufficient replications to estimate residual error):", "Variable omitida (sin repeticiones suficientes para el residuo):", "Variable uebersprungen (unzureichende Wiederholungen fuer den Restfehler):")}", v))',
        "    next",
        "  }",
        "",
        "  tab_anova <- as.data.frame(anova(modelo))",
        '  qm_res <- tab_anova["Residuals", "Mean Sq"]',
        "  if (is.na(qm_res) || qm_res <= 1e-12) {",
        f'    warning(paste("{txt_idioma(config, "Variavel sem variancia residual (dados constantes):", "Variable has no residual variance (constant data):", "Variable sin varianza residual (datos constantes):", "Variable ohne Restvarianz (konstante Daten):")}", v))',
        "    next",
        "  }",
        "  resultados_anova_fat[[v]] <- tab_anova",
        "  cv_pct <- round((sqrt(qm_res) / mean(subdados$Valor_Y, na.rm = TRUE)) * 100, 2)",
        "",
        "  res_mod <- residuals(modelo)",
        "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
        "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        f"  celulas_fat <- {expr_celulas}",
        "  tab_cel <- table(celulas_fat)",
        "  desbalanceado <- length(unique(as.integer(tab_cel))) > 1",
        "  bt_teste <- if (all(tab_cel >= 2)) {",
        "    tryCatch(bartlett.test(Valor_Y ~ celulas_fat, data = subdados), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, celulas_fat)",
        "",
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "FATORIAL - Variavel:", "FACTORIAL - Variable:", "FACTORIAL - Variable:", "FAKTORIELL - Variable:")}", v, "| CV% =", cv_pct, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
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
        f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou ajuste robusto.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a robust approach.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o un ajuste robusto.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation.")}\\n")',
        "    sugerir_boxcox_easyr(modelo)",
        "  }",
        "  if (desbalanceado) {",
        f'    cat("{txt_idioma(config, "NOTA: Parcelas desbalanceadas entre combinacoes fatoriais (ANOVA Tipo I sequencial e media harmonica).", "NOTE: Unbalanced factorial cell sizes (sequential Type I ANOVA and harmonic mean).", "NOTA: Parcelas desbalanceadas entre combinaciones factoriales (ANOVA Tipo I secuencial y media armonica).", "HINWEIS: Unbalancierte faktorielle Zellen (sequentielle Typ-I-ANOVA und harmonisches Mittel).")}\\n")',
        '    cols_ls <- intersect(c("FatA", "FatB", "FatC", "Bloco"), names(subdados))',
        "    grid_ls <- expand.grid(lapply(subdados[, cols_ls, drop = FALSE], levels))",
        "    names(grid_ls) <- cols_ls",
        "    grid_ls$pred <- suppressWarnings(predict(modelo, newdata = grid_ls))",
        '    cols_fat_ls <- setdiff(cols_ls, "Bloco")',
        "    ls_means <- aggregate(grid_ls$pred, by = grid_ls[, cols_fat_ls, drop = FALSE], FUN = mean, na.rm = TRUE)",
        "    ls_means$x <- round(ls_means$x, 4)",
        '    names(ls_means)[ncol(ls_means)] <- "Media_Ajustada_LSMeans"',
        f'    cat("   -> {txt_idioma(config, "Medias Ajustadas (LS-Means, efeito equilibrado):", "Adjusted Means (LS-Means, balanced effects):", "Medias Ajustadas (LS-Means, efecto equilibrado):", "Adjustierte Mittelwerte (LS-Means, balancierte Effekte):")}\\n")',
        "    print(ls_means, row.names = FALSE)",
        "  }",
        "",
        txt_idioma(config, "  # [05.3] Comparacao de medias dos efeitos principais (Tukey) ----", "  # [05.3] Main effects mean comparison (Tukey) ----", "  # [05.3] Comparacion de medias de efectos principales (Tukey) ----", "  # [05.3] Haupteffekt-Mittelwertvergleich (Tukey) ----"),
        '  for (fac_nome in c("FatA", "FatB"' + (', "FatC"' if eh_triplo else "") + ")) {",
        '    nome_real <- if (fac_nome == "FatA") col_a else if (fac_nome == "FatB") col_b else col_c',
        "    tk <- comparar_medias_fat_easyr(subdados$Valor_Y, subdados[[fac_nome]], gl_res, qm_res, alfa)",
        "    gp <- tk$groups",
        "    mi <- tk$means",
        "    niveis <- rownames(gp)",
        '    reps_fac <- mi[niveis, "r"]',
        '    ep <- mi[niveis, "std"] / sqrt(reps_fac)',
        "    tab_p <- data.frame(",
        "      Variavel = v,",
        "      Fator = nome_real,",
        "      Nivel = factor(niveis, levels = levels(subdados[[fac_nome]])),",
        "      Rep = reps_fac,",
        "      Media = round(gp[[1]], 4),",
        "      EP = round(ep, 4),",
        '      Grupo = trimws(as.character(gp[["groups"]])),',
        "      row.names = NULL",
        "    )",
        "    tab_p <- tab_p[order(tab_p$Nivel), ]",
        "    resultados_principais_fat[[paste0(v, '_', nome_real)]] <- tab_p",
        f'    cat("\\n{txt_idioma(config, "Efeito Principal -", "Main Effect -", "Efecto Principal -", "Haupteffekt -")}", nome_real, ":\\n")',
        "    print(tab_p, row.names = FALSE)",
        "  }",
        "",
    ]

    #========= 7A. DESDOBRAMENTO E GRÁFICO PARA FATORIAL DUPLO ==============
    if not eh_triplo:
        linhas += [
            txt_idioma(
                config,
                "  # [05.4] Desdobramento da interacao dupla (se p <= alfa) ----",
                "  # [05.4] 2-way interaction unfolding (if p <= alpha) ----",
                "  # [05.4] Desdoblamiento de la interaccion doble (si p <= alfa) ----",
                "  # [05.4] Aufspaltung der 2-fach-Interaktion (falls p <= Alpha) ----",
            ),
            '  p_ab <- tab_anova["FatA:FatB", "Pr(>F)"]',
            "  mapa_a_em_b <- character(0)",
            "  mapa_b_em_a <- character(0)",
            "",
            "  if (!is.na(p_ab) && p_ab <= alfa) {",
            f'    cat("\\n{txt_idioma(config, "NOTA: Interacao", "NOTE: Interaction", "NOTA: Interaccion", "HINWEIS: Interaktion")}", col_a, "x", col_b, "{txt_idioma(config, "significativa (p =", "significant (p =", "significativa (p =", "signifikant (p =")}", round(p_ab, 4), "{txt_idioma(config, "<= alfa). Priorize a interpretacao dos desdobramentos abaixo.", "<= alpha). Prioritize interpreting the simple effects below.", "<= alfa). Priorice la interpretacion de los desdoblamientos.", "<= Alpha). Interpretieren Sie vorrangig die einfachen Effekte.")}\\n")',
            "    lista_a_em_b <- list()",
            "    lista_aov_a_em_b <- list()",
            "    for (nv_b in levels(subdados$FatB)) {",
            "      fatia <- subdados[subdados$FatB == nv_b, ]",
            "      if (nlevels(droplevels(fatia$FatA)) < 2) next",
            "      aov_f <- anova(aov(Valor_Y ~ FatA, data = fatia))",
            '      gl_f <- aov_f["FatA", "Df"]; sq_f <- aov_f["FatA", "Sum Sq"]; qm_f <- aov_f["FatA", "Mean Sq"]',
            "      f_desd <- qm_f / qm_res; p_desd <- pf(f_desd, gl_f, gl_res, lower.tail = FALSE)",
            "      lista_aov_a_em_b[[nv_b]] <- data.frame(",
            '        Fonte = paste0(col_a, " / ", col_b, "=", nv_b), GL = gl_f, SQ = round(sq_f, 4),',
            "        QM = round(qm_f, 4), F_calc = round(f_desd, 4), p_valor = round(p_desd, 6), row.names = NULL",
            "      )",
            "      tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatA, gl_res, qm_res, alfa)",
            "      gf <- tk_f$groups",
            "      lista_a_em_b[[nv_b]] <- setNames(",
            '        data.frame(v, nv_b, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '        c("Variavel", col_b, col_a, "Media", "Grupo_no_Nivel")',
            "      )",
            '      mapa_a_em_b[paste0(rownames(gf), "||", nv_b)] <- trimws(as.character(gf[["groups"]]))',
            "    }",
            "    if (length(lista_aov_a_em_b) > 0) {",
            "      tab_aov_a_em_b <- do.call(rbind, lista_aov_a_em_b)",
            "      rownames(tab_aov_a_em_b) <- NULL",
            "      resultados_anova_desdobramento_fat[[paste0(v, '_A_em_B')]] <- tab_aov_a_em_b",
            f'      cat("\\n{txt_idioma(config, "ANOVA do Desdobramento (", "Simple-Effects ANOVA (", "ANOVA del Desdoblamiento (", "Einfache-Effekte-ANOVA (")}", col_a, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_b, "):\\n")',
            "      print(tab_aov_a_em_b, row.names = FALSE)",
            "    }",
            "    if (length(lista_a_em_b) > 0) {",
            "      tab_a_em_b <- do.call(rbind, lista_a_em_b)",
            "      rownames(tab_a_em_b) <- NULL",
            "      resultados_desdobramento_fat[[paste0(v, '_A_em_B')]] <- tab_a_em_b",
            f'      cat("\\n{txt_idioma(config, "Desdobramento (", "Simple effects (", "Desdoblamiento (", "Einfache Effekte (")}", col_a, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_b, "):\\n")',
            "      print(tab_a_em_b, row.names = FALSE)",
            "    }",
            "",
            "    lista_b_em_a <- list()",
            "    lista_aov_b_em_a <- list()",
            "    for (nv_a in levels(subdados$FatA)) {",
            "      fatia <- subdados[subdados$FatA == nv_a, ]",
            "      if (nlevels(droplevels(fatia$FatB)) < 2) next",
            "      aov_f <- anova(aov(Valor_Y ~ FatB, data = fatia))",
            '      gl_f <- aov_f["FatB", "Df"]; sq_f <- aov_f["FatB", "Sum Sq"]; qm_f <- aov_f["FatB", "Mean Sq"]',
            "      f_desd <- qm_f / qm_res; p_desd <- pf(f_desd, gl_f, gl_res, lower.tail = FALSE)",
            "      lista_aov_b_em_a[[nv_a]] <- data.frame(",
            '        Fonte = paste0(col_b, " / ", col_a, "=", nv_a), GL = gl_f, SQ = round(sq_f, 4),',
            "        QM = round(qm_f, 4), F_calc = round(f_desd, 4), p_valor = round(p_desd, 6), row.names = NULL",
            "      )",
            "      tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatB, gl_res, qm_res, alfa)",
            "      gf <- tk_f$groups",
            "      lista_b_em_a[[nv_a]] <- setNames(",
            '        data.frame(v, nv_a, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '        c("Variavel", col_a, col_b, "Media", "Grupo_no_Nivel")',
            "      )",
            '      mapa_b_em_a[paste0(nv_a, "||", rownames(gf))] <- toupper(trimws(as.character(gf[["groups"]])))',
            "    }",
            "    if (length(lista_aov_b_em_a) > 0) {",
            "      tab_aov_b_em_a <- do.call(rbind, lista_aov_b_em_a)",
            "      rownames(tab_aov_b_em_a) <- NULL",
            "      resultados_anova_desdobramento_fat[[paste0(v, '_B_em_A')]] <- tab_aov_b_em_a",
            f'      cat("\\n{txt_idioma(config, "ANOVA do Desdobramento (", "Simple-Effects ANOVA (", "ANOVA del Desdoblamiento (", "Einfache-Effekte-ANOVA (")}", col_b, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_a, "):\\n")',
            "      print(tab_aov_b_em_a, row.names = FALSE)",
            "    }",
            "    if (length(lista_b_em_a) > 0) {",
            "      tab_b_em_a <- do.call(rbind, lista_b_em_a)",
            "      rownames(tab_b_em_a) <- NULL",
            "      resultados_desdobramento_fat[[paste0(v, '_B_em_A')]] <- tab_b_em_a",
            f'      cat("\\n{txt_idioma(config, "Desdobramento (", "Simple effects (", "Desdoblamiento (", "Einfache Effekte (")}", col_b, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_a, "):\\n")',
            "      print(tab_b_em_a, row.names = FALSE)",
            "    }",
            "  }",
            "",
            txt_idioma(
                config,
                "  # [05.5] Construcao do grafico de colunas agrupadas (ggplot2) ----",
                "  # [05.5] Grouped column chart construction (ggplot2) ----",
                "  # [05.5] Construccion del grafico de columnas agrupadas (ggplot2) ----",
                "  # [05.5] Erstellung des gruppierten Saeulendiagramms (ggplot2) ----",
            ),
            f"  resumo_plot <- aggregate(subdados$Valor_Y, by = list(FatA = subdados$FatA, FatB = subdados$FatB), FUN = function(x) c(media = mean(x), erro = {expr_erro_agg}))",
            "  df_plot <- data.frame(",
            "    FatA = resumo_plot$FatA,",
            "    FatB = resumo_plot$FatB,",
            '    Media = resumo_plot$x[, "media"],',
            '    Erro_Plot = resumo_plot$x[, "erro"]',
            "  )",
            '  chaves_ab <- paste0(as.character(df_plot$FatA), "||", as.character(df_plot$FatB))',
            "  if (!is.na(p_ab) && p_ab <= alfa) {",
            '    la <- ifelse(chaves_ab %in% names(mapa_a_em_b), mapa_a_em_b[chaves_ab], "")',
            '    lb <- ifelse(chaves_ab %in% names(mapa_b_em_a), mapa_b_em_a[chaves_ab], "")',
            "    df_plot$Letra_Plot <- paste0(la, lb)",
            f'    sub_fat <- paste0("{txt_idioma(config, "p(Interacao ", "p(Interaction ", "p(Interaccion ", "p(Interaktion ")}", col_a, " x ", col_b, ") = ", round(p_ab, 4), "{txt_idioma(config, " | minusculas: ", " | lowercase: ", " | minusculas: ", " | Kleinbuchstaben: ")}", col_a, "{txt_idioma(config, " em ", " within ", " en ", " in ")}", col_b, "{txt_idioma(config, " | maiusculas: ", " | UPPERCASE: ", " | MAYUSCULAS: ", " | GROSSBUCHSTABEN: ")}", col_b, "{txt_idioma(config, " em ", " within ", " en ", " in ")}", col_a)',
            "  } else {",
            '    df_plot$Letra_Plot <- ""',
            f'    sub_fat <- paste0("{txt_idioma(config, "p(Interacao ", "p(Interaction ", "p(Interaccion ", "p(Interaktion ")}", col_a, " x ", col_b, ") = ", round(p_ab, 4), " (ns)")',
            "  }",
            "",
            "  cores_b <- colorRampPalette(paleta_base)(nlevels(df_plot$FatB))",
            "  formas_b <- rep(formas_base, length.out = nlevels(df_plot$FatB))",
            "  erro_vis <- ifelse(is.na(df_plot$Erro_Plot), 0, df_plot$Erro_Plot)",
            *linhas_vals_y,
            *bloco_escala_y,
            "",
            "  p <- ggplot(df_plot, aes(x = FatA, y = Media, fill = FatB)) +",
            f'    geom_col(position = position_dodge(width = 0.72), width = 0.68, color = "{cor_txt}", linewidth = 0.4) +',
            *camada_erro,
            *camada_pontos,
            *camada_letras,
            "    scale_fill_manual(values = cores_b) +",
            *escala_pontos,
            "    escala_y +",
            *camada_coord_auto,
            f'    labs(title = {expr_titulo_duplo}, subtitle = sub_fat, x = {expr_x}, y = {expr_y}, fill = col_b)',
            "  p <- aplicar_tema_easyr(p, tem_legenda = TRUE, girar_eixo_x = TRUE)",
            "",
            txt_idioma(
                config,
                "  # [05.6] Salvamento do grafico na pasta ----",
                "  # [05.6] Saving plot to folder ----",
                "  # [05.6] Guardado del grafico en carpeta ----",
                "  # [05.6] Speichern des Plots im Ordner ----",
            ),
            "  graficos_fatorial[[v]] <- p",
            "  print(p)",
            "  salvar_grafico_easyr(p, v)",
            "}",
        ]

    #========= 7B. DESDOBRAMENTO E GRÁFICO FACETADO PARA FATORIAL TRIPLO ==============
    else:
        linhas += [
            txt_idioma(
                config,
                "  # [05.4] Desdobramento da interacao tripla ou duplas (se p <= alfa) ----",
                "  # [05.4] 3-way or 2-way interaction unfolding (if p <= alpha) ----",
                "  # [05.4] Desdoblamiento de interaccion triple o dobles (si p <= alfa) ----",
                "  # [05.4] Aufspaltung der 3-fach- oder 2-fach-Interaktionen (falls p <= Alpha) ----",
            ),
            '  p_ab <- tab_anova["FatA:FatB", "Pr(>F)"]',
            '  p_ac <- tab_anova["FatA:FatC", "Pr(>F)"]',
            '  p_bc <- tab_anova["FatB:FatC", "Pr(>F)"]',
            '  p_abc <- tab_anova["FatA:FatB:FatC", "Pr(>F)"]',
            "  mapa_a_em_bc <- character(0)",
            "  mapa_b_em_ac <- character(0)",
            "",
            "  if (!is.na(p_abc) && p_abc <= alfa) {",
            f'    cat("\\n{txt_idioma(config, "NOTA: Interacao tripla significativa (p =", "NOTE: Significant 3-way interaction (p =", "NOTA: Interaccion triple significativa (p =", "HINWEIS: Signifikante 3-fach-Interaktion (p =")}", round(p_abc, 4), "{txt_idioma(config, "<= alfa). Priorize a interpretacao dos desdobramentos triplos abaixo.", "<= alpha). Prioritize interpreting the 3-way simple effects below.", "<= alfa). Priorice los desdoblamientos triples siguientes.", "<= Alpha). Interpretieren Sie vorrangig die 3-fach-Effekte.")}\\n")',
            "    lista_a_bc <- list()",
            "    for (nv_b in levels(subdados$FatB)) {",
            "      for (nv_c in levels(subdados$FatC)) {",
            "        fatia <- subdados[subdados$FatB == nv_b & subdados$FatC == nv_c, ]",
            "        if (nlevels(droplevels(fatia$FatA)) < 2) next",
            "        tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatA, gl_res, qm_res, alfa)",
            "        gf <- tk_f$groups",
            "        chave_lst <- paste0(nv_b, '_', nv_c)",
            "        lista_a_bc[[chave_lst]] <- setNames(",
            '          data.frame(v, nv_b, nv_c, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '          c("Variavel", col_b, col_c, col_a, "Media", "Grupo_no_Nivel")',
            "        )",
            '        mapa_a_em_bc[paste0(rownames(gf), "||", nv_b, "||", nv_c)] <- trimws(as.character(gf[["groups"]]))',
            "      }",
            "    }",
            "    if (length(lista_a_bc) > 0) {",
            "      tab_a_bc <- do.call(rbind, lista_a_bc)",
            "      rownames(tab_a_bc) <- NULL",
            "      resultados_desdobramento_fat[[paste0(v, '_A_em_BC')]] <- tab_a_bc",
            f'      cat("\\n{txt_idioma(config, "Desdobramento Triplo (", "3-Way Simple Effects (", "Desdoblamiento Triple (", "3-fach Einfache Effekte (")}", col_a, "{txt_idioma(config, "dentro de", "within", "dentro de", "innerhalb")}", col_b, "x", col_c, "):\\n")',
            "      print(tab_a_bc, row.names = FALSE)",
            "    }",
            "",
            "    lista_b_ac <- list()",
            "    for (nv_a in levels(subdados$FatA)) {",
            "      for (nv_c in levels(subdados$FatC)) {",
            "        fatia <- subdados[subdados$FatA == nv_a & subdados$FatC == nv_c, ]",
            "        if (nlevels(droplevels(fatia$FatB)) < 2) next",
            "        tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatB, gl_res, qm_res, alfa)",
            "        gf <- tk_f$groups",
            "        chave_lst <- paste0(nv_a, '_', nv_c)",
            "        lista_b_ac[[chave_lst]] <- setNames(",
            '          data.frame(v, nv_a, nv_c, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '          c("Variavel", col_a, col_c, col_b, "Media", "Grupo_no_Nivel")',
            "        )",
            '        mapa_b_em_ac[paste0(nv_a, "||", rownames(gf), "||", nv_c)] <- toupper(trimws(as.character(gf[["groups"]])))',
            "      }",
            "    }",
            "    if (length(lista_b_ac) > 0) {",
            "      tab_b_ac <- do.call(rbind, lista_b_ac)",
            "      rownames(tab_b_ac) <- NULL",
            "      resultados_desdobramento_fat[[paste0(v, '_B_em_AC')]] <- tab_b_ac",
            f'      cat("\\n{txt_idioma(config, "Desdobramento Triplo (", "3-Way Simple Effects (", "Desdoblamiento Triple (", "3-fach Einfache Effekte (")}", col_b, "{txt_idioma(config, "dentro de", "within", "dentro de", "innerhalb")}", col_a, "x", col_c, "):\\n")',
            "      print(tab_b_ac, row.names = FALSE)",
            "    }",
            "  } else {",
            "    if ((!is.na(p_ab) && p_ab <= alfa) || (!is.na(p_ac) && p_ac <= alfa) || (!is.na(p_bc) && p_bc <= alfa)) {",
            f'      cat("\\n{txt_idioma(config, "NOTA: Interacao dupla significativa detectada (p <= alfa). Priorize a interpretacao dos desdobramentos abaixo.", "NOTE: Significant 2-way interaction detected (p <= alpha). Prioritize interpreting the simple effects below.", "NOTA: Interaccion doble significativa detectada (p <= alfa). Priorice los desdoblamientos.", "HINWEIS: Signifikante 2-fach-Interaktion erkannt (p <= Alpha). Interpretieren Sie die einfachen Effekte.")}\\n")',
            "    }",
            "    if (!is.na(p_ab) && p_ab <= alfa) {",
            "      lista_ab <- list()",
            "      for (nv_b in levels(subdados$FatB)) {",
            "        fatia <- subdados[subdados$FatB == nv_b, ]",
            "        if (nlevels(droplevels(fatia$FatA)) < 2) next",
            "        tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatA, gl_res, qm_res, alfa)",
            "        gf <- tk_f$groups",
            "        lista_ab[[nv_b]] <- setNames(",
            '          data.frame(v, nv_b, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '          c("Variavel", col_b, col_a, "Media", "Grupo_no_Nivel")',
            "        )",
            "      }",
            "      if (length(lista_ab) > 0) {",
            "        tab_ab <- do.call(rbind, lista_ab)",
            "        rownames(tab_ab) <- NULL",
            "        resultados_desdobramento_fat[[paste0(v, '_A_em_B')]] <- tab_ab",
            f'        cat("\\n{txt_idioma(config, "Desdobramento Duplo (", "2-Way Simple Effects (", "Desdoblamiento Doble (", "2-fach Einfache Effekte (")}", col_a, "{txt_idioma(config, "dentro de", "within", "dentro de", "innerhalb")}", col_b, "):\\n")',
            "        print(tab_ab, row.names = FALSE)",
            "      }",
            "    }",
            "    if (!is.na(p_ac) && p_ac <= alfa) {",
            "      lista_ac <- list()",
            "      for (nv_c in levels(subdados$FatC)) {",
            "        fatia <- subdados[subdados$FatC == nv_c, ]",
            "        if (nlevels(droplevels(fatia$FatA)) < 2) next",
            "        tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatA, gl_res, qm_res, alfa)",
            "        gf <- tk_f$groups",
            "        lista_ac[[nv_c]] <- setNames(",
            '          data.frame(v, nv_c, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '          c("Variavel", col_c, col_a, "Media", "Grupo_no_Nivel")',
            "        )",
            "      }",
            "      if (length(lista_ac) > 0) {",
            "        tab_ac <- do.call(rbind, lista_ac)",
            "        rownames(tab_ac) <- NULL",
            "        resultados_desdobramento_fat[[paste0(v, '_A_em_C')]] <- tab_ac",
            f'        cat("\\n{txt_idioma(config, "Desdobramento Duplo (", "2-Way Simple Effects (", "Desdoblamiento Doble (", "2-fach Einfache Effekte (")}", col_a, "{txt_idioma(config, "dentro de", "within", "dentro de", "innerhalb")}", col_c, "):\\n")',
            "        print(tab_ac, row.names = FALSE)",
            "      }",
            "    }",
            "    if (!is.na(p_bc) && p_bc <= alfa) {",
            "      lista_bc <- list()",
            "      for (nv_c in levels(subdados$FatC)) {",
            "        fatia <- subdados[subdados$FatC == nv_c, ]",
            "        if (nlevels(droplevels(fatia$FatB)) < 2) next",
            "        tk_f <- comparar_medias_fat_easyr(fatia$Valor_Y, fatia$FatB, gl_res, qm_res, alfa)",
            "        gf <- tk_f$groups",
            "        lista_bc[[nv_c]] <- setNames(",
            '          data.frame(v, nv_c, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
            '          c("Variavel", col_c, col_b, "Media", "Grupo_no_Nivel")',
            "        )",
            "      }",
            "      if (length(lista_bc) > 0) {",
            "        tab_bc <- do.call(rbind, lista_bc)",
            "        rownames(tab_bc) <- NULL",
            "        resultados_desdobramento_fat[[paste0(v, '_B_em_C')]] <- tab_bc",
            f'        cat("\\n{txt_idioma(config, "Desdobramento Duplo (", "2-Way Simple Effects (", "Desdoblamiento Doble (", "2-fach Einfache Effekte (")}", col_b, "{txt_idioma(config, "dentro de", "within", "dentro de", "innerhalb")}", col_c, "):\\n")',
            "        print(tab_bc, row.names = FALSE)",
            "      }",
            "    }",
            "  }",
            "",
            txt_idioma(
                config,
                "  # [05.5] Construcao do grafico facetado (ggplot2) ----",
                "  # [05.5] Faceted chart construction (ggplot2) ----",
                "  # [05.5] Construccion del grafico facetado (ggplot2) ----",
                "  # [05.5] Erstellung des facettierten Diagramms (ggplot2) ----",
            ),
            f"  resumo_plot <- aggregate(subdados$Valor_Y, by = list(FatA = subdados$FatA, FatB = subdados$FatB, FatC = subdados$FatC), FUN = function(x) c(media = mean(x), erro = {expr_erro_agg}))",
            "  df_plot <- data.frame(",
            "    FatA = resumo_plot$FatA,",
            "    FatB = resumo_plot$FatB,",
            "    FatC = resumo_plot$FatC,",
            '    Media = resumo_plot$x[, "media"],',
            '    Erro_Plot = resumo_plot$x[, "erro"]',
            "  )",
            '  chaves_abc <- paste0(as.character(df_plot$FatA), "||", as.character(df_plot$FatB), "||", as.character(df_plot$FatC))',
            "  if (!is.na(p_abc) && p_abc <= alfa) {",
            '    la <- ifelse(chaves_abc %in% names(mapa_a_em_bc), mapa_a_em_bc[chaves_abc], "")',
            '    lb <- ifelse(chaves_abc %in% names(mapa_b_em_ac), mapa_b_em_ac[chaves_abc], "")',
            "    df_plot$Letra_Plot <- paste0(la, lb)",
            f'    sub_fat <- paste0("{txt_idioma(config, "Painel por ", "Faceted by ", "Panel por ", "Facettiert nach ")}", col_c, "{txt_idioma(config, " | p(Interacao Tripla) = ", " | p(3-Way Interaction) = ", " | p(Interaccion Triple) = ", " | p(3-fach-Interaktion) = ")}", round(p_abc, 4))',
            "  } else {",
            '    df_plot$Letra_Plot <- ""',
            f'    sub_fat <- paste0("{txt_idioma(config, "Painel por ", "Faceted by ", "Panel por ", "Facettiert nach ")}", col_c, " | p(AxB) = ", round(p_ab, 4), " | p(AxC) = ", round(p_ac, 4), " | p(BxC) = ", round(p_bc, 4), " | p(AxBxC) = ", round(p_abc, 4))',
            "  }",
            "",
            "  cores_b <- colorRampPalette(paleta_base)(nlevels(df_plot$FatB))",
            "  formas_b <- rep(formas_base, length.out = nlevels(df_plot$FatB))",
            "  erro_vis <- ifelse(is.na(df_plot$Erro_Plot), 0, df_plot$Erro_Plot)",
            *linhas_vals_y,
            *bloco_escala_y,
            "",
            "  p <- ggplot(df_plot, aes(x = FatA, y = Media, fill = FatB)) +",
            f'    geom_col(position = position_dodge(width = 0.72), width = 0.68, color = "{cor_txt}", linewidth = 0.4) +',
            *camada_erro,
            *camada_pontos,
            *camada_letras,
            "    facet_wrap(~ FatC) +",
            "    scale_fill_manual(values = cores_b) +",
            *escala_pontos,
            "    escala_y +",
            *camada_coord_auto,
            f'    labs(title = {expr_titulo_triplo}, subtitle = sub_fat, x = {expr_x}, y = {expr_y}, fill = col_b)',
            "  p <- aplicar_tema_easyr(p, tem_legenda = TRUE, girar_eixo_x = TRUE) +",
            f'    theme(strip.background = element_rect(fill = "#F3E8D2", color = "{cor_txt}", linewidth = 0.4), strip.text = element_text(face = "bold", color = "{cor_txt}"))',
            "",
            txt_idioma(
                config,
                "  # [05.6] Salvamento do grafico na pasta ----",
                "  # [05.6] Saving plot to folder ----",
                "  # [05.6] Guardado del grafico en carpeta ----",
                "  # [05.6] Speichern des Plots im Ordner ----",
            ),
            "  graficos_fatorial[[v]] <- p",
            "  print(p)",
            "  salvar_grafico_easyr(p, v)",
            "}",
        ]

    linhas += [
        "",
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_principais_fat) > 0) {",
        "  tabela_final_principais_fat <- do.call(rbind, resultados_principais_fat)",
        "  rownames(tabela_final_principais_fat) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Fatorial", "Factorial", "Factorial", "Faktoriell"),
            [
                ("ANOVA", "resultados_anova_fat"),
                ("Efeitos_Principais", "tabela_final_principais_fat"),
                ("ANOVA_Desdobramento", "resultados_anova_desdobramento_fat"),
                ("Desdobramento", "resultados_desdobramento_fat"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"