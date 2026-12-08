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


#========= 2. HELPER DE PONTOS INDIVIDUAIS ==============
def _montar_camadas_pontos_sub(cfg_graf: dict) -> list[str]:
    if not cfg_graf["mostrar_pontos"]:
        return []

    forma = cfg_graf["ponto_forma"]
    modo_cor = cfg_graf["ponto_cor_modo"]
    cor_txt = cfg_graf["cor_texto"]

    if modo_cor == "paleta":
        return [
            f"    geom_jitter(data = subdados, aes(x = Subparcela, y = Valor_Y, color = Parcela), width = 0.12, shape = {forma}, size = 2.0, stroke = 0.85, alpha = 0.55, show.legend = FALSE, inherit.aes = FALSE) +"
        ]

    cor_expr = (
        'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
        if modo_cor == "destaque"
        else f'"{cor_txt}"'
    )
    return [
        f"    geom_jitter(data = subdados, aes(x = Subparcela, y = Valor_Y), width = 0.12, shape = {forma}, size = 2.0, stroke = 0.85, alpha = 0.55, color = {cor_expr}, inherit.aes = FALSE) +"
    ]

#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_subdividida(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    parcela = fatores.get("parcela", "")
    subparcela = fatores.get("subparcela", "")
    bloco = fatores.get("bloco", "")
    delin_base = str(config.get("delineamento_base", "DBC")).strip().upper()
    if delin_base not in ("DIC", "DBC"):
        delin_base = "DBC"
    teste_medias = str(config.get("teste_medias", "tukey")).strip().lower()
    if teste_medias not in ("tukey", "scott_knott"):
        teste_medias = "tukey"
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not parcela:
        raise ValueError("Coluna de parcela (tratamento principal) não informada.")
    if not subparcela:
        raise ValueError("Coluna de subparcela (tempo/época/fator B) não informada.")
    if not bloco:
        raise ValueError("Coluna de bloco/repetição não informada.")
    if len({parcela, subparcela, bloco}) < 3:
        raise ValueError("Parcela, subparcela e bloco devem ser colunas distintas.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = [
        *(["agricolae"] if teste_medias == "tukey" else []),
        "ggplot2",
        *pacotes_leitura_dados(caminho, aba),
        *pacotes_exportacao_tabelas(config),
    ]

    parcela_esc = escapar_texto_r(parcela)
    subparcela_esc = escapar_texto_r(subparcela)
    bloco_esc = escapar_texto_r(bloco)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    formas_r = montar_formas_r(cfg_graf["ponto_formas"])
    usa_multi_formas = len(cfg_graf["ponto_formas"]) > 1
    cor_txt = cfg_graf["cor_texto"]
    barra_erro = cfg_graf["barra_erro"]
    forma_ponto_media = cfg_graf["ponto_forma"]
    expr_titulo = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste("Parcela Subdividida -", v)', 'paste("Split-Plot -", v)', 'paste("Parcelas Divididas -", v)', 'paste("Spaltanlage -", v)'),
    )
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_sub", "v")

    if barra_erro == "sd":
        expr_erro_agg = "if (length(x) > 1) sd(x) else 0"
    elif barra_erro == "ci":
        expr_erro_agg = "if (length(x) > 1) qt(0.975, df = length(x) - 1) * (sd(x) / sqrt(length(x))) else 0"
    elif barra_erro == "none":
        expr_erro_agg = "0"
    else:
        expr_erro_agg = "if (length(x) > 1) sd(x) / sqrt(length(x)) else 0"

    camada_erro = (
        ["    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), width = 0.14, linewidth = 0.5) +"]
        if barra_erro != "none"
        else []
    )
    camada_letras = (
        [f'    geom_text(aes(y = Media + erro_vis + offset_letra, label = Letra_Plot), fontface = "bold", size = 3.4, color = "{cor_txt}", show.legend = FALSE) +']
        if cfg_graf["mostrar_letras"]
        else []
    )
    camada_pontos = _montar_camadas_pontos_sub(cfg_graf)

    if usa_multi_formas:
        aes_p = "aes(x = Tempo, y = Media, color = Parcela, shape = Parcela, group = Parcela)"
        camada_ponto_media = ["    geom_point(size = 3.0, stroke = 0.9) +"]
        camada_escala_forma = ["    scale_shape_manual(values = formas_parc) +"]
        labs_extra = ", color = col_parc, shape = col_parc"
    else:
        aes_p = "aes(x = Tempo, y = Media, color = Parcela, group = Parcela)"
        camada_ponto_media = [f"    geom_point(shape = {forma_ponto_media}, size = 3.0, stroke = 0.9) +"]
        camada_escala_forma = []
        labs_extra = ", color = col_parc"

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
        camadas_escala_y = [
            "    expand_limits(y = 0) +",
            "    scale_y_continuous(expand = expansion(mult = c(0, 0.16))) +",
        ]
    else:
        camadas_escala_y = [
            "    scale_y_continuous(expand = expansion(mult = c(0.06, 0.16))) +",
        ]

    #========= 4. CABEÇALHO R E PREPARAÇÃO DOS FATORES ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: PARCELA SUBDIVIDIDA (DBC / SPLIT-PLOT)",
            "# EASYR | ANALYSIS: SPLIT-PLOT DESIGN (RBD)",
            "# EASYR | ANALISIS: PARCELAS DIVIDIDAS (DBCA / SPLIT-PLOT)",
            "# EASYR | ANALYSE: SPALTANLAGE (RBD / SPLIT-PLOT)",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E FATORES ---------------------------------------", "# [02] DATA IMPORT AND FACTORS ------------------------------------------------", "# [02] IMPORTACION DE DATOS Y FACTORES ----------------------------------------", "# [02] DATENIMPORT UND FAKTOREN -----------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f'col_parc <- resolver_coluna_easyr(dados, "{parcela_esc}")',
        f'col_sub <- resolver_coluna_easyr(dados, "{subparcela_esc}")',
        f'col_bloco <- resolver_coluna_easyr(dados, "{bloco_esc}")',
        "",
        "dados$Parcela <- fator_ordenado_easyr(dados[[col_parc]])",
        "dados$Subparcela <- fator_ordenado_easyr(dados[[col_sub]])",
        "dados$Bloco <- fator_ordenado_easyr(dados[[col_bloco]])",
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        f"formas_base <- {formas_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        *(montar_helper_scott_knott_r() if teste_medias == "scott_knott" else []),
        (
            "comparar_medias_sub_easyr <- function(y, trt, gl_e, qm_e, alfa_v) sk_agrupamento_easyr(y, trt, gl_e, qm_e, alfa = alfa_v)"
            if teste_medias == "scott_knott"
            else "comparar_medias_sub_easyr <- function(y, trt, gl_e, qm_e, alfa_v) HSD.test(y, trt, gl_e, qm_e, alpha = alfa_v, group = TRUE, unbalanced = TRUE, console = FALSE)"
        ),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "Subdividida", "SplitPlot", "ParcelasDivididas", "Spaltanlage")),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS E ALFA) -------------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES AND ALPHA) ------------------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES Y ALFA) -----------------------------", "# [04] ANALYSEPARAMETER (VARIABLEN UND ALPHA) ---------------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        "resultados_anova_sub <- list()",
        "resultados_parcela <- list()",
        "resultados_tempo <- list()",
        "resultados_interacao <- list()",
        "graficos_subdividida <- list()",
        "",

        #========= 5. LOOP POR VARIÁVEL: QUADRO DA ANOVA EM PARCELA SUBDIVIDIDA ==============
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem e limpeza dos dados ----", "  # [05.1] Filtering and cleaning data ----", "  # [05.1] Filtrado y limpieza de datos ----", "  # [05.1] Filterung und Bereinigung der Daten ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        "  validos <- !is.na(y_num) & !is.na(dados$Parcela) & !is.na(dados$Subparcela) & !is.na(dados$Bloco)",
        "  subdados <- data.frame(",
        "    Parcela = droplevels(dados$Parcela[validos]),",
        "    Subparcela = droplevels(dados$Subparcela[validos]),",
        "    Bloco = droplevels(dados$Bloco[validos]),",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  if (nlevels(subdados$Parcela) < 2 || nlevels(subdados$Subparcela) < 2 || nlevels(subdados$Bloco) < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (Parcela, Subparcela ou Bloco com menos de 2 niveis validos):", "Variable skipped (Main plot, Sub-plot or Block has fewer than 2 valid levels):", "Variable omitida (Parcela, Subparcela o Bloque con menos de 2 niveles validos):", "Variable uebersprungen (Haupt-, Kleinparzelle oder Block hat < 2 gueltige Stufen):")}", v))',
        "    next",
        "  }",
        "  desbalanceado <- length(unique(as.vector(table(subdados$Parcela, subdados$Subparcela)))) > 1",
        "",
        txt_idioma(config, "  # [05.2] Quadro da ANOVA em Parcela Subdividida e pressupostos ----", "  # [05.2] Split-Plot ANOVA table and assumptions ----", "  # [05.2] Tabla ANOVA en Parcelas Divididas y supuestos ----", "  # [05.2] Split-Plot-ANOVA-Tabelle und Voraussetzungen ----"),
        *(
            [
                "  modelo <- aov(Valor_Y ~ Parcela + Parcela:Bloco + Subparcela + Parcela:Subparcela, data = subdados)",
                "  tab_bruta <- as.data.frame(anova(modelo))",
                "",
                '  gl_parc <- tab_bruta["Parcela", "Df"]',
                '  sq_parc <- tab_bruta["Parcela", "Sum Sq"]',
                '  qm_parc <- tab_bruta["Parcela", "Mean Sq"]',
                '  gl_res_a <- tab_bruta["Parcela:Bloco", "Df"]',
                '  sq_res_a <- tab_bruta["Parcela:Bloco", "Sum Sq"]',
                '  qm_res_a <- tab_bruta["Parcela:Bloco", "Mean Sq"]',
                '  gl_sub <- tab_bruta["Subparcela", "Df"]',
                '  sq_sub <- tab_bruta["Subparcela", "Sum Sq"]',
                '  qm_sub <- tab_bruta["Subparcela", "Mean Sq"]',
                '  gl_int <- tab_bruta["Parcela:Subparcela", "Df"]',
                '  sq_int <- tab_bruta["Parcela:Subparcela", "Sum Sq"]',
                '  qm_int <- tab_bruta["Parcela:Subparcela", "Mean Sq"]',
                '  gl_res_b <- tab_bruta["Residuals", "Df"]',
                '  sq_res_b <- tab_bruta["Residuals", "Sum Sq"]',
                '  qm_res_b <- tab_bruta["Residuals", "Mean Sq"]',
            ]
            if delin_base == "DIC"
            else [
                "  modelo <- aov(Valor_Y ~ Bloco + Parcela + Bloco:Parcela + Subparcela + Parcela:Subparcela, data = subdados)",
                "  tab_bruta <- as.data.frame(anova(modelo))",
                "",
                '  gl_bloco <- tab_bruta["Bloco", "Df"]',
                '  sq_bloco <- tab_bruta["Bloco", "Sum Sq"]',
                '  qm_bloco <- tab_bruta["Bloco", "Mean Sq"]',
                '  gl_parc <- tab_bruta["Parcela", "Df"]',
                '  sq_parc <- tab_bruta["Parcela", "Sum Sq"]',
                '  qm_parc <- tab_bruta["Parcela", "Mean Sq"]',
                '  gl_res_a <- tab_bruta["Bloco:Parcela", "Df"]',
                '  sq_res_a <- tab_bruta["Bloco:Parcela", "Sum Sq"]',
                '  qm_res_a <- tab_bruta["Bloco:Parcela", "Mean Sq"]',
                '  gl_sub <- tab_bruta["Subparcela", "Df"]',
                '  sq_sub <- tab_bruta["Subparcela", "Sum Sq"]',
                '  qm_sub <- tab_bruta["Subparcela", "Mean Sq"]',
                '  gl_int <- tab_bruta["Parcela:Subparcela", "Df"]',
                '  sq_int <- tab_bruta["Parcela:Subparcela", "Sum Sq"]',
                '  qm_int <- tab_bruta["Parcela:Subparcela", "Mean Sq"]',
                '  gl_res_b <- tab_bruta["Residuals", "Df"]',
                '  sq_res_b <- tab_bruta["Residuals", "Sum Sq"]',
                '  qm_res_b <- tab_bruta["Residuals", "Mean Sq"]',
            ]
        ),
        "",
        "  if (is.na(gl_res_a) || gl_res_a == 0 || is.na(gl_res_b) || gl_res_b == 0) {",
        f'    stop("{txt_idioma(config, "Graus de liberdade insuficientes nos residuos da parcela subdividida.", "Insufficient residual degrees of freedom in split-plot ANOVA.", "Grados de libertad insuficientes en los residuos de parcelas divididas.", "Unzureichende Restfreiheitsgrade in der Split-Plot-ANOVA.")}")',
        "  }",
        "  if (is.na(qm_res_a) || qm_res_a <= 1e-12 || is.na(qm_res_b) || qm_res_b <= 1e-12) {",
        f'    warning(paste("{txt_idioma(config, "Variavel sem variancia residual (dados constantes):", "Variable has no residual variance (constant data):", "Variable sin varianza residual (datos constantes):", "Variable ohne Restvarianz (konstante Daten):")}", v))',
        "    next",
        "  }",
        "",
        *(
            [
                "  f_parc <- qm_parc / qm_res_a",
                "  p_parc <- pf(f_parc, gl_parc, gl_res_a, lower.tail = FALSE)",
                "  f_sub <- qm_sub / qm_res_b",
                "  p_sub <- pf(f_sub, gl_sub, gl_res_b, lower.tail = FALSE)",
                "  f_int <- qm_int / qm_res_b",
                "  p_int <- pf(f_int, gl_int, gl_res_b, lower.tail = FALSE)",
                "",
                "  quadro_anova <- data.frame(",
                f'    Fonte = c(col_parc, "{txt_idioma(config, "Residuo (a)", "Error (a)", "Error (a)", "Fehler (a)")}", col_sub, paste0(col_parc, ":", col_sub), "{txt_idioma(config, "Residuo (b)", "Error (b)", "Error (b)", "Fehler (b)")}"),',
                "    GL = c(gl_parc, gl_res_a, gl_sub, gl_int, gl_res_b),",
                "    SQ = round(c(sq_parc, sq_res_a, sq_sub, sq_int, sq_res_b), 4),",
                "    QM = round(c(qm_parc, qm_res_a, qm_sub, qm_int, qm_res_b), 4),",
                "    F_calc = round(c(f_parc, NA, f_sub, f_int, NA), 4),",
                "    p_valor = round(c(p_parc, NA, p_sub, p_int, NA), 6),",
                "    row.names = NULL",
                "  )",
            ]
            if delin_base == "DIC"
            else [
                "  f_bloco <- qm_bloco / qm_res_a",
                "  p_bloco <- pf(f_bloco, gl_bloco, gl_res_a, lower.tail = FALSE)",
                "  f_parc <- qm_parc / qm_res_a",
                "  p_parc <- pf(f_parc, gl_parc, gl_res_a, lower.tail = FALSE)",
                "  f_sub <- qm_sub / qm_res_b",
                "  p_sub <- pf(f_sub, gl_sub, gl_res_b, lower.tail = FALSE)",
                "  f_int <- qm_int / qm_res_b",
                "  p_int <- pf(f_int, gl_int, gl_res_b, lower.tail = FALSE)",
                "",
                "  quadro_anova <- data.frame(",
                f'    Fonte = c(col_bloco, col_parc, "{txt_idioma(config, "Residuo (a)", "Error (a)", "Error (a)", "Fehler (a)")}", col_sub, paste0(col_parc, ":", col_sub), "{txt_idioma(config, "Residuo (b)", "Error (b)", "Error (b)", "Fehler (b)")}"),',
                "    GL = c(gl_bloco, gl_parc, gl_res_a, gl_sub, gl_int, gl_res_b),",
                "    SQ = round(c(sq_bloco, sq_parc, sq_res_a, sq_sub, sq_int, sq_res_b), 4),",
                "    QM = round(c(qm_bloco, qm_parc, qm_res_a, qm_sub, qm_int, qm_res_b), 4),",
                "    F_calc = round(c(f_bloco, f_parc, NA, f_sub, f_int, NA), 4),",
                "    p_valor = round(c(p_bloco, p_parc, NA, p_sub, p_int, NA), 6),",
                "    row.names = NULL",
                "  )",
            ]
        ),
        "  resultados_anova_sub[[v]] <- quadro_anova",
        "",
        "  res_mod <- residuals(modelo)",
        "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
        "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  celulas_int <- interaction(subdados$Parcela, subdados$Subparcela, drop = TRUE)",
        "  bt_teste <- if (all(table(celulas_int) >= 2)) {",
        "    tryCatch(bartlett.test(Valor_Y ~ celulas_int, data = subdados), error = function(e) NULL)",
        "  } else {",
        "    NULL",
        "  }",
        "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, celulas_int)",
        "",
        "  media_geral <- mean(subdados$Valor_Y, na.rm = TRUE)",
        "  cv_a <- round((sqrt(qm_res_a) / media_geral) * 100, 2)",
        "  cv_b <- round((sqrt(qm_res_b) / media_geral) * 100, 2)",
        "",

        #========= 6. TESTES DE MÉDIAS (EFEITOS PRINCIPAIS E DESDOBRAMENTO) ==============
        txt_idioma(
            config,
            "  # [05.3] Testes de medias dos efeitos principais (Parcela e Subparcela) ----",
            "  # [05.3] Main effects mean comparison tests (Main plot and Sub-plot) ----",
            "  # [05.3] Pruebas de medias de efectos principales (Parcela y Subparcela) ----",
            "  # [05.3] Haupteffekt-Mittelwertvergleiche (Haupt- und Kleinparzelle) ----",
        ),
        "  tukey_p <- comparar_medias_sub_easyr(subdados$Valor_Y, subdados$Parcela, gl_res_a, qm_res_a, alfa)",
        "  gp_p <- tukey_p$groups",
        "  mi_p <- tukey_p$means",
        "  niveis_p <- rownames(gp_p)",
        '  reps_p <- mi_p[niveis_p, "r"]',
        '  ep_p <- mi_p[niveis_p, "std"] / sqrt(reps_p)',
        "  dms_p <- if (!is.null(tukey_p$statistics$MSD) && length(tukey_p$statistics$MSD) > 0 && is.finite(tukey_p$statistics$MSD)) {",
        "    round(tukey_p$statistics$MSD, 4)",
        "  } else {",
        "    round(qtukey(1 - alfa, nmeans = length(niveis_p), df = gl_res_a) * sqrt(qm_res_a / (length(reps_p) / sum(1 / reps_p))), 4)",
        "  }",
        "  tab_p <- data.frame(",
        "    Variavel = v,",
        "    Parcela = factor(niveis_p, levels = levels(subdados$Parcela)),",
        "    Rep = reps_p,",
        "    Media = round(gp_p[[1]], 4),",
        "    EP = round(ep_p, 4),",
        '    Grupo = trimws(as.character(gp_p[["groups"]])),',
        "    DMS = dms_p,",
        "    CV_a_pct = cv_a,",
        "    row.names = NULL",
        "  )",
        "  tab_p <- tab_p[order(tab_p$Parcela), ]",
        "  resultados_parcela[[v]] <- tab_p",
        "",
        "  tukey_t <- comparar_medias_sub_easyr(subdados$Valor_Y, subdados$Subparcela, gl_res_b, qm_res_b, alfa)",
        "  gp_t <- tukey_t$groups",
        "  mi_t <- tukey_t$means",
        "  niveis_t <- rownames(gp_t)",
        '  reps_t <- mi_t[niveis_t, "r"]',
        '  ep_t <- mi_t[niveis_t, "std"] / sqrt(reps_t)',
        "  dms_t <- if (!is.null(tukey_t$statistics$MSD) && length(tukey_t$statistics$MSD) > 0 && is.finite(tukey_t$statistics$MSD)) {",
        "    round(tukey_t$statistics$MSD, 4)",
        "  } else {",
        "    round(qtukey(1 - alfa, nmeans = length(niveis_t), df = gl_res_b) * sqrt(qm_res_b / (length(reps_t) / sum(1 / reps_t))), 4)",
        "  }",
        "  tab_t <- data.frame(",
        "    Variavel = v,",
        "    Subparcela = factor(niveis_t, levels = levels(subdados$Subparcela)),",
        "    Rep = reps_t,",
        "    Media = round(gp_t[[1]], 4),",
        "    EP = round(ep_t, 4),",
        '    Grupo = trimws(as.character(gp_t[["groups"]])),',
        "    DMS = dms_t,",
        "    CV_b_pct = cv_b,",
        "    row.names = NULL",
        "  )",
        "  tab_t <- tab_t[order(tab_t$Subparcela), ]",
        "  resultados_tempo[[v]] <- tab_t",
        "",
        txt_idioma(
            config,
            "  # [05.4] Desdobramento da interacao (Erro Combinado de Satterthwaite) ----",
            "  # [05.4] Interaction unfolding (Satterthwaite Pooled Error) ----",
            "  # [05.4] Desdoblamiento de la interaccion (Error Combinado de Satterthwaite) ----",
            "  # [05.4] Interaktionsaufspaltung (Kombinierter Satterthwaite-Fehler) ----",
        ),
        "  mapa_p_em_t <- character(0)",
        "  mapa_t_em_p <- character(0)",
        "  tab_p_em_t <- NULL",
        "  tab_t_em_p <- NULL",
        "",
        "  if (!is.na(p_int) && p_int <= alfa) {",
        "    n_sub <- nlevels(subdados$Subparcela)",
        "    qm_comb <- (qm_res_a + (n_sub - 1) * qm_res_b) / n_sub",
        "    gl_comb <- ((qm_res_a + (n_sub - 1) * qm_res_b)^2) / ((qm_res_a^2 / gl_res_a) + (((n_sub - 1) * qm_res_b)^2 / gl_res_b))",
        "",
        "    lista_p_em_t <- list()",
        "    for (nv_t in levels(subdados$Subparcela)) {",
        "      fatia <- subdados[subdados$Subparcela == nv_t, ]",
        "      if (nlevels(droplevels(fatia$Parcela)) < 2) next",
        "      tk_fatia <- tryCatch(comparar_medias_sub_easyr(fatia$Valor_Y, fatia$Parcela, gl_comb, qm_comb, alfa), error = function(e) NULL)",
        "      if (is.null(tk_fatia)) next",
        "      gf <- tk_fatia$groups",
        "      lista_p_em_t[[nv_t]] <- setNames(",
        '        data.frame(v, nv_t, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
        '        c("Variavel", col_sub, col_parc, "Media", "Grupo_no_Nivel")',
        "      )",
        '      mapa_p_em_t[paste0(rownames(gf), "||", nv_t)] <- trimws(as.character(gf[["groups"]]))',
        "    }",
        "    if (length(lista_p_em_t) > 0) {",
        "      tab_p_em_t <- do.call(rbind, lista_p_em_t)",
        "      rownames(tab_p_em_t) <- NULL",
        "      resultados_interacao[[paste0(v, '_Parc_em_Sub')]] <- tab_p_em_t",
        "    }",
        "",
        "    lista_t_em_p <- list()",
        "    for (nv_p in levels(subdados$Parcela)) {",
        "      fatia <- subdados[subdados$Parcela == nv_p, ]",
        "      if (nlevels(droplevels(fatia$Subparcela)) < 2) next",
        "      tk_fatia <- tryCatch(comparar_medias_sub_easyr(fatia$Valor_Y, fatia$Subparcela, gl_res_b, qm_res_b, alfa), error = function(e) NULL)",
        "      if (is.null(tk_fatia)) next",
        "      gf <- tk_fatia$groups",
        "      lista_t_em_p[[nv_p]] <- setNames(",
        '        data.frame(v, nv_p, rownames(gf), round(gf[[1]], 4), trimws(as.character(gf[["groups"]])), row.names = NULL),',
        '        c("Variavel", col_parc, col_sub, "Media", "Grupo_no_Nivel")',
        "      )",
        '      mapa_t_em_p[paste0(nv_p, "||", rownames(gf))] <- toupper(trimws(as.character(gf[["groups"]])))',
        "    }",
        "    if (length(lista_t_em_p) > 0) {",
        "      tab_t_em_p <- do.call(rbind, lista_t_em_p)",
        "      rownames(tab_t_em_p) <- NULL",
        "      resultados_interacao[[paste0(v, '_Sub_em_Parc')]] <- tab_t_em_p",
        "    }",
        "  }",
        "",
        txt_idioma(config, "  # [05.5] Resultados no console ----", "  # [05.5] Console results ----", "  # [05.5] Resultados en consola ----", "  # [05.5] Konsolenausgabe ----"),
        '  cat("\\n==============================================\\n")',
        f'  cat("{txt_idioma(config, "PARCELA SUBDIVIDIDA - Variavel:", "SPLIT-PLOT - Variable:", "PARCELAS DIVIDIDAS - Variable:", "SPALTANLAGE - Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
        '  cat("CV (a) =", cv_a, "% | CV (b) =", cv_b, "%\\n")',
        '  cat("==============================================\\n")',
        "  print(quadro_anova, row.names = FALSE)",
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
        f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou abordagem robusta.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a robust approach.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o un enfoque robusto.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation.")}\\n")',
        "    sugerir_boxcox_easyr(modelo)",
        "  }",
        "  if (desbalanceado) {",
        f'    cat("{txt_idioma(config, "NOTA: Experimento com parcelas/subparcelas desbalanceadas (ANOVA Tipo I sequencial; Tukey-Kramer aplicado).", "NOTE: Unbalanced split-plot cell sizes (sequential Type I ANOVA; Tukey-Kramer applied).", "NOTA: Parcelas/subparcelas desbalanceadas (ANOVA Tipo I secuencial; Tukey-Kramer aplicado).", "HINWEIS: Unbalancierte Spaltanlage (sequentielle Typ-I-ANOVA; Tukey-Kramer angewendet).")}\\n")',
        "  }",
        "  if (!is.na(p_parc) && p_parc > alfa) {",
        f'    cat("{txt_idioma(config, "AVISO: Efeito principal de Parcela nao significativo (p =", "WARNING: Main-plot effect non-significant (p =", "AVISO: Efecto principal de Parcela no significativo (p =", "WARNUNG: Hauptparzelleneffekt nicht signifikant (p =")}", round(p_parc, 4), "{txt_idioma(config, "> alfa). Letras abaixo apenas para referencia.", "> alpha). Letters below for reference only.", "> alfa). Letras mostradas solo como referencia.", "> Alpha). Buchstaben nur zur Referenz.")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, "Medias Principais - Parcela (", "Main Plot Means (", "Medias Principales - Parcela (", "Hauptparzellen-Mittelwerte (")}", col_parc, "):\\n")',
        "  print(tab_p, row.names = FALSE)",
        "  if (!is.na(p_sub) && p_sub > alfa) {",
        f'    cat("\\n{txt_idioma(config, "AVISO: Efeito principal de Subparcela nao significativo (p =", "WARNING: Sub-plot effect non-significant (p =", "AVISO: Efecto principal de Subparcela no significativo (p =", "WARNUNG: Kleinparzelleneffekt nicht signifikant (p =")}", round(p_sub, 4), "{txt_idioma(config, "> alfa). Letras abaixo apenas para referencia.", "> alpha). Letters below for reference only.", "> alfa). Letras mostradas solo como referencia.", "> Alpha). Buchstaben nur zur Referenz.")}\\n")',
        "  }",
        f'  cat("\\n{txt_idioma(config, "Medias Principais - Subparcela (", "Sub-Plot Means (", "Medias Principales - Subparcela (", "Kleinparzellen-Mittelwerte (")}", col_sub, "):\\n")',
        "  print(tab_t, row.names = FALSE)",
        "  if (!is.na(p_int) && p_int <= alfa) {",
        "    if (!is.null(tab_p_em_t)) {",
        f'      cat("\\n{txt_idioma(config, "Desdobramento (", "Simple effects (", "Desdoblamiento (", "Einfache Effekte (")}", col_parc, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_sub, "{txt_idioma(config, "- Erro Combinado):", "- Satterthwaite Error):", "- Error Combinado):", "- Satterthwaite-Fehler):")}\\n")',
        "      print(tab_p_em_t, row.names = FALSE)",
        "    }",
        "    if (!is.null(tab_t_em_p)) {",
        f'      cat("\\n{txt_idioma(config, "Desdobramento (", "Simple effects (", "Desdoblamiento (", "Einfache Effekte (")}", col_sub, "{txt_idioma(config, "dentro de cada nivel de", "within each level of", "dentro de cada nivel de", "innerhalb jeder Stufe von")}", col_parc, "{txt_idioma(config, "- Residuo b):", "- Error b):", "- Error b):", "- Fehler b):")}\\n")',
        "      print(tab_t_em_p, row.names = FALSE)",
        "    }",
        f'    cat("{txt_idioma(config, "Legenda das letras no grafico: minusculas comparam Parcelas dentro de cada Subparcela; MAIUSCULAS comparam Subparcelas dentro de cada Parcela.", "Letter legend in plot: lowercase compares Main Plots within each Sub-Plot; UPPERCASE compares Sub-Plots within each Main Plot.", "Leyenda de letras: minusculas comparan Parcelas en cada Subparcela; MAYUSCULAS comparan Subparcelas en cada Parcela.", "Buchstabenlegende: Kleinbuchstaben vergleichen Hauptparzellen; GROSSBUCHSTABEN vergleichen Kleinparzellen.")}\\n")',
        "  } else {",
        f'    cat("\\n{txt_idioma(config, "NOTA: Interacao nao significativa (p =", "NOTE: Interaction non-significant (p =", "NOTA: Interaccion no significativa (p =", "HINWEIS: Interaktion nicht signifikant (p =")}", round(p_int, 4), "{txt_idioma(config, "> alfa); desdobramento e letras no grafico omitidos.", "> alpha); simple effects and plot letters omitted.", "> alfa); desdoblamiento y letras omitidos.", "> Alpha); einfache Effekte und Buchstaben weggelassen.")}\\n")',
        "  }",
        "",

        #========= 7. GRÁFICO DE LINHAS E CONSOLIDAÇÃO FINAL ==============
        txt_idioma(
            config,
            "  # [05.6] Construcao do grafico de linhas/interacao (ggplot2) ----",
            "  # [05.6] Line/interaction plot construction (ggplot2) ----",
            "  # [05.6] Construccion del grafico de lineas/interaccion (ggplot2) ----",
            "  # [05.6] Erstellung des Linien-/Interaktionsdiagramms (ggplot2) ----",
        ),
        f"  resumo_plot <- aggregate(subdados$Valor_Y, by = list(Parcela = subdados$Parcela, Tempo = subdados$Subparcela), FUN = function(x) c(media = mean(x), erro = {expr_erro_agg}))",
        "  df_plot <- data.frame(",
        "    Parcela = resumo_plot$Parcela,",
        "    Tempo = resumo_plot$Tempo,",
        '    Media = resumo_plot$x[, "media"],',
        '    Erro_Plot = resumo_plot$x[, "erro"]',
        "  )",
        '  chaves_pt <- paste0(as.character(df_plot$Parcela), "||", as.character(df_plot$Tempo))',
        "  if (!is.na(p_int) && p_int <= alfa) {",
        '    lp <- ifelse(chaves_pt %in% names(mapa_p_em_t), mapa_p_em_t[chaves_pt], "")',
        '    lt <- ifelse(chaves_pt %in% names(mapa_t_em_p), mapa_t_em_p[chaves_pt], "")',
        "    df_plot$Letra_Plot <- paste0(lp, lt)",
        "  } else {",
        '    df_plot$Letra_Plot <- ""',
        "  }",
        "  erro_vis <- ifelse(is.na(df_plot$Erro_Plot), 0, df_plot$Erro_Plot)",
        *linhas_vals_y,
        "  amplitude_y <- max(0.0001, max(vals_max, na.rm = TRUE) - min(vals_min, na.rm = TRUE))",
        "  offset_letra <- amplitude_y * 0.05",
        "  cores_parc <- colorRampPalette(paleta_base)(nlevels(df_plot$Parcela))",
        "  formas_parc <- rep(formas_base, length.out = nlevels(df_plot$Parcela))",
        "",
        f"  p <- ggplot(df_plot, {aes_p}) +",
        *camada_pontos,
        "    geom_line(linewidth = 0.9) +",
        *camada_ponto_media,
        *camada_erro,
        *camada_letras,
        *camadas_escala_y,
        "    scale_color_manual(values = cores_parc) +",
        *camada_escala_forma,
        f'    labs(title = {expr_titulo}, subtitle = paste0("p(", col_parc, ") = ", round(p_parc, 4), " | p(", col_sub, ") = ", round(p_sub, 4), " | {txt_idioma(config, "p(Interacao)", "p(Interaction)", "p(Interaccion)", "p(Interaktion)")} = ", round(p_int, 4)), x = {expr_x}, y = {expr_y}{labs_extra})',
        "  p <- aplicar_tema_easyr(p, tem_legenda = TRUE, girar_eixo_x = TRUE)",
        "",
        txt_idioma(config, "  # [05.7] Salvamento do grafico na pasta ----", "  # [05.7] Saving plot to folder ----", "  # [05.7] Guardado del grafico en carpeta ----", "  # [05.7] Speichern des Plots im Ordner ----"),
        "  graficos_subdividida[[v]] <- p",
        "  print(p)",
        "  salvar_grafico_easyr(p, v)",
        "}",
        "",
        txt_idioma(config, "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------", "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------", "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------", "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------"),
        "if (length(resultados_parcela) > 0) {",
        "  tabela_parcelas_sub <- do.call(rbind, resultados_parcela)",
        "  tabela_tempos_sub <- do.call(rbind, resultados_tempo)",
        "  rownames(tabela_parcelas_sub) <- NULL",
        "  rownames(tabela_tempos_sub) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Subdividida", "SplitPlot", "Subdividida", "SplitPlot"),
            [
                ("ANOVA", "resultados_anova_sub"),
                ("Medias_Parcela", "tabela_parcelas_sub"),
                ("Medias_Subparcela", "tabela_tempos_sub"),
                ("Interacao", "resultados_interacao"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"