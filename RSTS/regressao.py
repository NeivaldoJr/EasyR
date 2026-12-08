#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_vetor_texto_r,
    montar_bloco_citacoes,
    montar_bloco_exportar_tabelas,
    montar_bloco_salvar_grafico,
    montar_cabecalho_pacotes,
    montar_formas_r,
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
def _montar_camadas_pontos_reg(cfg_graf: dict, agrupado: bool) -> list[str]:
    if not cfg_graf["mostrar_pontos"]:
        return []

    forma = cfg_graf["ponto_forma"]
    modo_cor = cfg_graf["ponto_cor_modo"]
    cor_txt = cfg_graf["cor_texto"]
    largura_jitter = "max(1e-9, max(df_pts$dose_num) - min(df_pts$dose_num)) * 0.015"

    if agrupado:
        if modo_cor == "paleta":
            return [
                f"    geom_jitter(data = subdados, aes(x = dose_num, y = Valor_Y, color = Grupo_Reg, shape = Grupo_Reg), width = {largura_jitter}, size = 2.0, stroke = 0.85, alpha = 0.55, inherit.aes = FALSE) +"
            ]
        cor_expr = (
            'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
            if modo_cor == "destaque"
            else f'"{cor_txt}"'
        )
        return [
            f"    geom_jitter(data = subdados, aes(x = dose_num, y = Valor_Y, shape = Grupo_Reg), width = {largura_jitter}, size = 2.0, stroke = 0.85, alpha = 0.55, color = {cor_expr}, inherit.aes = FALSE) +"
        ]

    if modo_cor == "destaque":
        cor_expr = 'ifelse(length(paleta_base) >= 2, paleta_base[length(paleta_base)], "#C84B31")'
    elif modo_cor == "paleta":
        cor_expr = "cor_ponto"
    else:
        cor_expr = f'"{cor_txt}"'

    return [
        f"    geom_jitter(data = subdados, aes(x = dose_num, y = Valor_Y), width = {largura_jitter}, shape = {forma}, size = 2.0, stroke = 0.85, alpha = 0.50, color = {cor_expr}, inherit.aes = FALSE) +"
    ]


#========= 3. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_regressao(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    dose = fatores.get("dose", "")
    bloco = fatores.get("bloco", "")
    agrupador = fatores.get("agrupador", "")
    delin_base = config.get("delineamento_base", "DIC")
    grau_forcar = str(
        config.get("grau_regressao") or config.get("grau_forcar") or config.get("grau_maximo") or "AUTO"
    ).strip().upper()
    if grau_forcar not in ("AUTO", "1", "2", "3", "PLATO", "LOGISTICO"):
        grau_forcar = "AUTO"
    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if not dose:
        raise ValueError("Coluna de fator quantitativo (doses) não informada.")
    if not respostas:
        raise ValueError("Nenhuma variável resposta selecionada.")

    pacotes = ["ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    dose_esc = escapar_texto_r(dose)
    bloco_esc = escapar_texto_r(bloco)
    agrupador_esc = escapar_texto_r(agrupador)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    formas_r = montar_formas_r(cfg_graf["ponto_formas"])
    barra_erro = cfg_graf["barra_erro"]
    forma_ponto_media = cfg_graf["ponto_forma"]
    expr_x, expr_y = montar_rotulos_eixos_r(cfg_graf, "col_dose", "v")
    expr_titulo_simples = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste("Regressao -", v)', 'paste("Regression -", v)', 'paste("Regresion -", v)', 'paste("Regression -", v)'),
    )
    expr_titulo_gp = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(config, 'paste("Regressao por", col_agrup, "-", v)', 'paste("Regression by", col_agrup, "-", v)', 'paste("Regresion por", col_agrup, "-", v)', 'paste("Regression nach", col_agrup, "-", v)'),
    )

    if barra_erro == "sd":
        expr_erro_agg = "if (length(x) > 1) sd(x) else 0"
    elif barra_erro == "ci":
        expr_erro_agg = "if (length(x) > 1) qt(0.975, df = length(x) - 1) * (sd(x) / sqrt(length(x))) else 0"
    elif barra_erro == "none":
        expr_erro_agg = "0"
    else:
        expr_erro_agg = "if (length(x) > 1) sd(x) / sqrt(length(x)) else 0"

    camada_zero = ["    expand_limits(y = 0) +"] if cfg_graf["ancorar_zero"] else []

    #========= 4. PREPARAÇÃO DE BLOCO E AGRUPADOR ==============
    preparo_bloco = []
    filtro_bloco = ""
    sub_bloco = ""
    usa_bloco = delin_base == "DBC" and bool(bloco)
    if usa_bloco:
        preparo_bloco = [
            f'col_bloco <- resolver_coluna_easyr(dados, "{bloco_esc}")',
            "dados$Bloco_Reg <- fator_ordenado_easyr(dados[[col_bloco]])",
        ]
        filtro_bloco = " & !is.na(dados$Bloco_Reg)"
        sub_bloco = "Bloco_Reg = droplevels(dados$Bloco_Reg[validos]),"

    preparo_grupo = []
    filtro_grupo = ""
    sub_grupo = ""
    if agrupador:
        preparo_grupo = [
            f'col_agrup <- resolver_coluna_easyr(dados, "{agrupador_esc}")',
            "dados$Grupo_Reg <- fator_ordenado_easyr(dados[[col_agrup]])",
        ]
        filtro_grupo = " & !is.na(dados$Grupo_Reg)"
        sub_grupo = "Grupo_Reg = droplevels(dados$Grupo_Reg[validos]),"

    #========= 5. CABEÇALHO R E CONFIGURAÇÃO DO LOOP ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: REGRESSAO POLINOMIAL (1o, 2o E 3o GRAUS)",
            "# EASYR | ANALYSIS: POLYNOMIAL REGRESSION (1st, 2nd & 3rd DEGREES)",
            "# EASYR | ANALISIS: REGRESION POLINOMICA (1er, 2o Y 3er GRADO)",
            "# EASYR | ANALYSE: POLYNOMIELLE REGRESSION (1., 2. & 3. GRAD)",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E FATORES ---------------------------------------", "# [02] DATA IMPORT AND FACTORS ------------------------------------------------", "# [02] IMPORTACION DE DATOS Y FACTORES ----------------------------------------", "# [02] DATENIMPORT UND FAKTOREN -----------------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f'col_dose <- resolver_coluna_easyr(dados, "{dose_esc}")',
        "dados$Dose_Num <- converter_numerico_easyr(dados[[col_dose]], col_dose)",
        *preparo_bloco,
        *preparo_grupo,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        f"formas_base <- {formas_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        *montar_helpers_pressupostos_r(config),
        "ajustar_nao_linear_easyr <- function(x_vec, y_vec, tipo, grade_x) {",
        "  df_nl <- data.frame(x = as.numeric(x_vec), y = as.numeric(y_vec))",
        "  df_nl <- df_nl[is.finite(df_nl$x) & is.finite(df_nl$y), , drop = FALSE]",
        "  sst <- sum((df_nl$y - mean(df_nl$y))^2)",
        "  if (nrow(df_nl) < 4 || length(unique(df_nl$x)) < 3 || sst <= 1e-12) return(list(ok = FALSE))",
        '  if (tipo == "PLATO") {',
        "    x_min <- min(df_nl$x); x_max <- max(df_nl$x)",
        "    eps <- (x_max - x_min) * 0.02",
        "    if (x_max - x_min <= 1e-12) return(list(ok = FALSE))",
        "    obj_plato <- function(x0) {",
        "      m <- lm(df_nl$y ~ pmin(df_nl$x, x0))",
        "      sum(residuals(m)^2)",
        "    }",
        "    opt <- tryCatch(optimize(obj_plato, interval = c(x_min + eps, x_max - eps)), error = function(e) NULL)",
        "    if (is.null(opt)) return(list(ok = FALSE))",
        "    x0 <- opt$minimum",
        "    m_pl <- lm(df_nl$y ~ pmin(df_nl$x, x0))",
        "    cf_pl <- coef(m_pl)",
        "    a_pl <- unname(cf_pl[1]); b_pl <- unname(cf_pl[2])",
        "    if (is.na(a_pl) || is.na(b_pl)) return(list(ok = FALSE))",
        "    y_plato <- a_pl + b_pl * x0",
        "    r2_pl <- max(0, round((1 - sum(residuals(m_pl)^2) / sst) * 100, 2))",
        "    y_pred <- a_pl + b_pl * pmin(grade_x, x0)",
        f'    eq_txt <- sprintf("y = %.4f %+.4fx (x <= %.4f) | {txt_idioma(config, "Plato", "Plateau", "Meseta", "Plateau")} = %.4f (R2 = %.2f%%)", a_pl, b_pl, x0, y_plato, r2_pl)',
        f'    ponto_crit <- sprintf("{txt_idioma(config, "Plato em", "Plateau at", "Meseta en", "Plateau bei")} x = %.4f (y = %.4f)", x0, y_plato)',
        '    return(list(ok = TRUE, grau = "PLATO", y_pred = y_pred, eq_txt = eq_txt, ponto_critico = ponto_crit))',
        "  }",
        '  if (tipo == "LOGISTICO") {',
        "    mod_log <- tryCatch(nls(y ~ SSlogis(x, Asym, xmid, scal), data = df_nl, control = nls.control(maxiter = 200)), error = function(e) NULL)",
        "    if (is.null(mod_log)) {",
        "      st_lg <- list(Asym = max(df_nl$y) * 1.05, xmid = mean(range(df_nl$x)), scal = max(1e-3, diff(range(df_nl$x)) / 6))",
        "      mod_log <- tryCatch(nls(y ~ Asym / (1 + exp((xmid - x) / scal)), data = df_nl, start = st_lg, control = nls.control(maxiter = 200)), error = function(e) NULL)",
        "    }",
        "    if (is.null(mod_log)) return(list(ok = FALSE))",
        "    cf_lg <- coef(mod_log)",
        '    asym <- unname(cf_lg["Asym"]); xmid <- unname(cf_lg["xmid"]); scal <- unname(cf_lg["scal"])',
        "    if (any(!is.finite(c(asym, xmid, scal))) || abs(scal) < 1e-12) return(list(ok = FALSE))",
        "    r2_lg <- max(0, round((1 - sum(residuals(mod_log)^2) / sst) * 100, 2))",
        "    y_pred <- as.numeric(predict(mod_log, newdata = data.frame(x = grade_x)))",
        '    eq_txt <- sprintf("y = %.4f / (1 + exp((%.4f - x) / %.4f)) (R2 = %.2f%%)", asym, xmid, scal, r2_lg)',
        f'    ponto_crit <- sprintf("{txt_idioma(config, "Inflexao (50%%) em", "Inflection (50%%) at", "Inflexion (50%%) en", "Wendepunkt (50%%) bei")} x = %.4f | {txt_idioma(config, "Assintota", "Asymptote", "Asintota", "Asymptote")} = %.4f", xmid, asym)',
        '    return(list(ok = TRUE, grau = "LOGISTICO", y_pred = y_pred, eq_txt = eq_txt, ponto_critico = ponto_crit))',
        "  }",
        "  list(ok = FALSE)",
        "}",
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "Regressao", "Regression", "Regresion", "Regression")),
        "",
        txt_idioma(config, "# [04] PARAMETROS DA ANALISE (VARIAVEIS, ALFA E GRAU) -------------------------", "# [04] ANALYSIS PARAMETERS (VARIABLES, ALPHA AND DEGREE) ----------------------", "# [04] PARAMETROS DEL ANALISIS (VARIABLES, ALFA Y GRADO) ----------------------", "# [04] ANALYSEPARAMETER (VARIABLEN, ALPHA UND GRAD) ---------------------------"),
        f"variaveis <- c({vetor_vars})",
        f"alfa <- {alfa}",
        f'grau_forcar <- "{escapar_texto_r(grau_forcar)}"',
        "resultados_regressao <- list()",
        "equacoes_regressao <- list()",
        "graficos_regressao <- list()",
        "",
        txt_idioma(config, "# [05] EXECUCAO DA ANALISE POR VARIAVEL ---------------------------------------", "# [05] PER-VARIABLE ANALYSIS EXECUTION ----------------------------------------", "# [05] EJECUCION DEL ANALISIS POR VARIABLE ------------------------------------", "# [05] AUSFUEHRUNG PRO VARIABLE -----------------------------------------------"),
        "for (v in variaveis) {",
        txt_idioma(config, "  # [05.1] Filtragem dos dados e definicao do grau maximo ----", "  # [05.1] Filtering data and setting maximum degree ----", "  # [05.1] Filtrado de datos y grado maximo ----", "  # [05.1] Filterung der Daten und Maximalgrad ----"),
        "  col_y <- resolver_coluna_easyr(dados, v)",
        "  y_num <- converter_numerico_easyr(dados[[col_y]], col_y)",
        f"  validos <- !is.na(y_num) & !is.na(dados$Dose_Num){filtro_bloco}{filtro_grupo}",
        "  subdados <- data.frame(",
        "    dose_num = dados$Dose_Num[validos],",
        f"    {sub_bloco}",
        f"    {sub_grupo}",
        "    Valor_Y = y_num[validos]",
        "  )",
        "  subdados$dose_fac <- fator_ordenado_easyr(subdados$dose_num)",
        "  k_doses <- nlevels(subdados$dose_fac)",
        "  if (k_doses < 2) {",
        f'    warning(paste("{txt_idioma(config, "Variavel ignorada (menos de 2 niveis quantitativos validos):", "Variable skipped (fewer than 2 valid quantitative levels):", "Variable omitida (menos de 2 niveles cuantitativos validos):", "Variable uebersprungen (weniger als 2 gueltige quantitative Stufen):")}", v))',
        "    next",
        "  }",
        "",
        "  grau_teto <- min(3, k_doses - 1)",
        '  if (grau_forcar %in% c("1", "2", "3")) grau_max <- min(as.integer(grau_forcar), k_doses - 1)',
        "  else grau_max <- grau_teto",
        "",
    ]

    expr_efeito_grau = txt_idioma(
        config,
        "paste0('Regressao ', g, 'o Grau')",
        "paste0('Degree ', g, ' Regression')",
        "paste0('Regresion Grado ', g)",
        "paste0('Regression ', g, '. Grad')",
    )

    #========= 6. REGRESSÃO POLINOMIAL GERAL (SEM AGRUPADOR) ==============
    if not agrupador:
        camada_ic_simples = (
            ["    geom_ribbon(data = df_curva, aes(x = dose_num, ymin = y_lwr, ymax = y_upr), fill = cor_linha, alpha = 0.16, inherit.aes = FALSE) +"]
            if cfg_graf["reg_ic"]
            else []
        )
        camada_erro_simples = (
            ["    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), width = max(1e-9, max(df_pts$dose_num) - min(df_pts$dose_num)) * 0.03, color = cor_ponto, linewidth = 0.55) +"]
            if barra_erro != "none"
            else []
        )
        camada_pontos_simples = _montar_camadas_pontos_reg(cfg_graf, agrupado=False)
        expr_subtitulo_simples = "eq_txt" if cfg_graf["reg_equacao"] else "NULL"

        linhas += [
            txt_idioma(
                config,
                "  # [05.2] ANOVA sequencial (1o, 2o e 3o graus) e pressupostos ----",
                "  # [05.2] Sequential polynomial ANOVA (1st, 2nd and 3rd degree) and assumptions ----",
                "  # [05.2] ANOVA secuencial (1.er, 2.o y 3.er grado) y supuestos ----",
                "  # [05.2] Sequentielle Polynom-ANOVA (1., 2. und 3. Grad) und Voraussetzungen ----",
            ),
            f"  tem_bloco_ativo <- {'TRUE' if usa_bloco else 'FALSE'} && ('Bloco_Reg' %in% names(subdados)) && (nlevels(subdados$Bloco_Reg) >= 2)",
            "  form_trat <- if (tem_bloco_ativo) Valor_Y ~ Bloco_Reg + dose_fac else Valor_Y ~ dose_fac",
            "  mod_trat <- aov(form_trat, data = subdados)",
            "  gl_res <- df.residual(mod_trat)",
            "  if (gl_res == 0) {",
            f'    warning(paste("{txt_idioma(config, "Variavel ignorada (sem repeticoes suficientes para estimar o residuo):", "Variable skipped (insufficient replications to estimate residual error):", "Variable omitida (sin repeticiones suficientes para estimar el residuo):", "Variable uebersprungen (unzureichende Wiederholungen fuer den Restfehler):")}", v))',
            "    next",
            "  }",
            "  tab_anova_trat <- anova(mod_trat)",
            '  sq_trat <- tab_anova_trat["dose_fac", "Sum Sq"]',
            '  sq_res <- tab_anova_trat["Residuals", "Sum Sq"]',
            '  qm_res <- tab_anova_trat["Residuals", "Mean Sq"]',
            "  if (is.na(qm_res) || qm_res <= 1e-12 || is.na(sq_trat) || sq_trat <= 1e-12) {",
            f'    warning(paste("{txt_idioma(config, "Variavel sem variancia suficiente para regressao:", "Variable has insufficient variance for regression:", "Variable sin varianza suficiente para regresion:", "Variable ohne ausreichende Varianz fuer Regression:")}", v))',
            "    next",
            "  }",
            "",
            "  res_mod <- residuals(mod_trat)",
            "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
            "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
            "  } else {",
            "    NULL",
            "  }",
            "  bt_teste <- if (all(table(subdados$dose_fac) >= 2)) {",
            "    tryCatch(bartlett.test(Valor_Y ~ dose_fac, data = subdados), error = function(e) NULL)",
            "  } else {",
            "    NULL",
            "  }",
            "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, subdados$dose_fac)",
            "",
            "  linhas_reg <- list()",
            "  sq_acum <- 0",
            "  for (g in seq_len(grau_max)) {",
            '    rhs_g <- if (g == 1) "dose_num" else if (g == 2) "dose_num + I(dose_num^2)" else "dose_num + I(dose_num^2) + I(dose_num^3)"',
            '    form_g <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_ativo) "Bloco_Reg + " else "", rhs_g))',
            "    mod_g <- lm(form_g, data = subdados)",
            "    tab_g <- anova(mod_g)",
            "    idx_poly <- if (tem_bloco_ativo) 2:(g + 1) else seq_len(g)",
            "    sq_modelo_g <- sum(tab_g[idx_poly, 'Sum Sq'])",
            "    sq_ef <- max(0, sq_modelo_g - sq_acum)",
            "    sq_acum <- sq_modelo_g",
            "    f_calc <- sq_ef / qm_res",
            "    p_val <- pf(f_calc, 1, gl_res, lower.tail = FALSE)",
            "    r2_val <- (sq_modelo_g / sq_trat) * 100",
            "    linhas_reg[[g]] <- data.frame(",
            f"      Variavel = v, Efeito = {expr_efeito_grau}, GL = 1,",
            "      SQ = round(sq_ef, 4), QM = round(sq_ef, 4), F_calc = round(f_calc, 4),",
            "      p_valor = round(p_val, 6), R2_pct = round(r2_val, 2), row.names = NULL",
            "    )",
            "  }",
            "",
            "  gl_desvio <- (k_doses - 1) - grau_max",
            "  if (gl_desvio > 0) {",
            "    sq_desv <- max(0, sq_trat - sq_acum)",
            "    qm_desv <- sq_desv / gl_desvio",
            "    f_desv <- qm_desv / qm_res",
            "    p_desv <- pf(f_desv, gl_desvio, gl_res, lower.tail = FALSE)",
            "    linhas_reg[[length(linhas_reg) + 1]] <- data.frame(",
            f"      Variavel = v, Efeito = '{txt_idioma(config, 'Desvio da Regressao', 'Lack of Fit', 'Falta de Ajuste', 'Lack of Fit')}', GL = gl_desvio,",
            "      SQ = round(sq_desv, 4), QM = round(qm_desv, 4), F_calc = round(f_desv, 4),",
            "      p_valor = round(p_desv, 6), R2_pct = NA, row.names = NULL",
            "    )",
            "  }",
            "",
            "  linhas_reg[[length(linhas_reg) + 1]] <- data.frame(",
            f"    Variavel = v, Efeito = '{txt_idioma(config, 'Residuo', 'Residuals', 'Residuo', 'Residuen')}', GL = gl_res,",
            "    SQ = round(sq_res, 4), QM = round(qm_res, 4), F_calc = NA, p_valor = NA, R2_pct = NA, row.names = NULL",
            "  )",
            "",
            txt_idioma(
                config,
                "  # [05.3] Selecao do modelo, equacao e ponto critico ----",
                "  # [05.3] Model selection, equation and critical point ----",
                "  # [05.3] Seleccion del modelo, ecuacion y punto critico ----",
                "  # [05.3] Modellauswahl, Gleichung und kritischer Punkt ----",
            ),
            "  tabela_reg <- do.call(rbind, linhas_reg)",
            "  resultados_regressao[[v]] <- tabela_reg",
            "  sig_graus <- which(!is.na(tabela_reg$p_valor[seq_len(grau_max)]) & tabela_reg$p_valor[seq_len(grau_max)] <= alfa)",
            '  if (grau_forcar %in% c("1", "2", "3")) {',
            "    grau_escolhido <- grau_max",
            "  } else {",
            "    grau_escolhido <- ifelse(length(sig_graus) > 0, max(sig_graus), 1)",
            "  }",
            '  rhs_final <- if (grau_escolhido == 1) "dose_num" else if (grau_escolhido == 2) "dose_num + I(dose_num^2)" else "dose_num + I(dose_num^2) + I(dose_num^3)"',
            '  form_final <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_ativo) "Bloco_Reg + " else "", rhs_final))',
            "",
            "  mod_final <- lm(form_final, data = subdados)",
            "  coefs <- coef(mod_final)",
            "  if (any(is.na(coefs))) {",
            "    grau_escolhido <- 1",
            '    form_final <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_ativo) "Bloco_Reg + " else "", "dose_num"))',
            "    mod_final <- lm(form_final, data = subdados)",
            "    coefs <- coef(mod_final)",
            "  }",
            "  idx_final <- if (tem_bloco_ativo) 2:(grau_escolhido + 1) else seq_len(grau_escolhido)",
            "  r2_final <- round((sum(anova(mod_final)[idx_final, 'Sum Sq']) / sq_trat) * 100, 2)",
            '  coefs_bloco <- coefs[grep("^Bloco_Reg", names(coefs))]',
            '  b0_raw <- unname(coefs["(Intercept)"])',
            "  b0 <- b0_raw + if (length(coefs_bloco) > 0) mean(c(0, coefs_bloco), na.rm = TRUE) else 0",
            '  b1 <- unname(coefs["dose_num"])',
            '  b2 <- if ("I(dose_num^2)" %in% names(coefs)) unname(coefs["I(dose_num^2)"]) else NA_real_',
            '  b3 <- if ("I(dose_num^3)" %in% names(coefs)) unname(coefs["I(dose_num^3)"]) else NA_real_',
            "",
            "  if (grau_escolhido == 1) {",
            "    eq_txt <- sprintf('y = %.4f %+.4fx  (R2 = %.2f%%)', b0, b1, r2_final)",
            f"    ponto_critico <- '{txt_idioma(config, 'Nao aplicavel (modelo linear)', 'Not applicable (linear model)', 'No aplicable (modelo lineal)', 'Nicht anwendbar (lineares Modell)')}'",
            "  } else if (grau_escolhido == 2 && !is.na(b2) && abs(b2) > 1e-12) {",
            "    eq_txt <- sprintf('y = %.4f %+.4fx %+.4fx2  (R2 = %.2f%%)', b0, b1, b2, r2_final)",
            "    x_crit <- -b1 / (2 * b2)",
            "    y_crit <- b0 + b1 * x_crit + b2 * (x_crit^2)",
            f"    tipo_crit <- ifelse(b2 < 0, '{txt_idioma(config, 'Maximo', 'Maximum', 'Maximo', 'Maximum')}', '{txt_idioma(config, 'Minimo', 'Minimum', 'Minimo', 'Minimum')}')",
            "    fora_faixa <- (x_crit < min(subdados$dose_num)) || (x_crit > max(subdados$dose_num))",
            f"    aviso_faixa <- ifelse(fora_faixa, ' {txt_idioma(config, '[fora da faixa experimental]', '[outside experimental range]', '[fuera del rango experimental]', '[ausserhalb des Versuchsbereichs]')}', '')",
            f"    ponto_critico <- sprintf('%s {txt_idioma(config, 'em', 'at', 'en', 'bei')} x = %.4f (y = %.4f)%s', tipo_crit, x_crit, y_crit, aviso_faixa)",
            "  } else {",
            "    eq_txt <- sprintf('y = %.4f %+.4fx %+.4fx2 %+.4fx3  (R2 = %.2f%%)', b0, b1, b2, b3, r2_final)",
            "    if (!is.na(b3) && abs(b3) > 1e-12) {",
            "      x_inf <- -b2 / (3 * b3)",
            "      y_inf <- b0 + b1 * x_inf + b2 * (x_inf^2) + b3 * (x_inf^3)",
            f"      ponto_critico <- sprintf('{txt_idioma(config, 'Inflexao cubica em', 'Cubic inflection at', 'Inflexion cubica en', 'Kubischer Wendepunkt bei')} x = %.4f (y = %.4f)', x_inf, y_inf)",
            "    } else {",
            f"      ponto_critico <- '{txt_idioma(config, 'Modelo cubico (avaliar inflexao na curva)', 'Cubic model (check curve inflection)', 'Modelo cubico (evaluar inflexion)', 'Kubisches Modell (Wendepunkt pruefen)')}'",
            "    }",
            "  }",
            "  equacoes_regressao[[v]] <- data.frame(Variavel = v, Grau = as.character(grau_escolhido), Equacao = eq_txt, Ponto_Critico = ponto_critico, row.names = NULL)",
            "  grade_x <- seq(min(subdados$dose_num), max(subdados$dose_num), length.out = 200)",
            "  df_curva <- data.frame(dose_num = grade_x)",
            "  ajuste_nl <- if (grau_forcar %in% c('PLATO', 'LOGISTICO')) ajustar_nao_linear_easyr(subdados$dose_num, subdados$Valor_Y, grau_forcar, grade_x) else list(ok = FALSE)",
            "  if (isTRUE(ajuste_nl$ok)) {",
            "    eq_txt <- ajuste_nl$eq_txt",
            "    ponto_critico <- ajuste_nl$ponto_critico",
            "    df_curva$y_pred <- ajuste_nl$y_pred",
            "    df_curva$y_lwr <- ajuste_nl$y_pred",
            "    df_curva$y_upr <- ajuste_nl$y_pred",
            "    equacoes_regressao[[v]] <- data.frame(Variavel = v, Grau = ajuste_nl$grau, Equacao = eq_txt, Ponto_Critico = ponto_critico, row.names = NULL)",
            "  } else {",
            "    if (grau_forcar %in% c('PLATO', 'LOGISTICO')) {",
            f'      warning(paste("{txt_idioma(config, "Ajuste nao-linear nao convergiu; exibindo modelo polinomial para:", "Non-linear fit did not converge; showing polynomial model for:", "El ajuste no lineal no convergio; mostrando modelo polinomico para:", "Nichtlineare Anpassung konvergierte nicht; Polynommodell fuer:")}", v))',
            "    }",
            "    if (tem_bloco_ativo) {",
            "      df_curva$Bloco_Reg <- factor(levels(subdados$Bloco_Reg)[1], levels = levels(subdados$Bloco_Reg))",
            "    }",
            "    pred_ci <- as.data.frame(suppressWarnings(predict(mod_final, newdata = df_curva, interval = 'confidence', level = 1 - alfa)))",
            "    ajuste_b0 <- b0 - b0_raw",
            "    df_curva$y_pred <- pred_ci$fit + ajuste_b0",
            "    df_curva$y_lwr <- pred_ci$lwr + ajuste_b0",
            "    df_curva$y_upr <- pred_ci$upr + ajuste_b0",
            "  }",
            "",
            txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
            '  cat("\\n==============================================\\n")',
            f'  cat("{txt_idioma(config, "REGRESSAO POLINOMIAL - Variavel:", "POLYNOMIAL REGRESSION - Variable:", "REGRESION POLINOMICA - Variable:", "POLYNOMIELLE REGRESSION - Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
            '  cat("==============================================\\n")',
            "  print(tabela_reg, row.names = FALSE)",
            f'  cat("\\n{txt_idioma(config, "Pressupostos do Modelo Base (ANOVA):", "Base Model Assumptions (ANOVA):", "Supuestos del Modelo Base (ANOVA):", "Voraussetzungen des Basismodells (ANOVA):")}\\n")',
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
            f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou ajuste robusto.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a robust fit.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o un ajuste robusto.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation.")}\\n")',
            "    sugerir_boxcox_easyr(mod_trat)",
            "  }",
            '  if (grau_forcar == "AUTO" && length(sig_graus) == 0) {',
            f'    cat("\\n{txt_idioma(config, "AVISO: Nenhum grau polinomial significativo (p > alfa). Modelo linear exibido apenas para referencia.", "WARNING: No polynomial degree was significant (p > alpha). Linear model shown for reference only.", "AVISO: Ningun grado polinomico fue significativo (p > alfa). Modelo lineal mostrado solo como referencia.", "WARNUNG: Kein Polynomgrad signifikant (p > Alpha). Lineares Modell nur zur Referenz.")}\\n")',
            "  }",
            '  if (grau_forcar == "AUTO" && grau_escolhido == 3) {',
            f'    cat("{txt_idioma(config, "NOTA: Modelo cubico (3o grau) selecionado automaticamente. Avalie se a curva possui interpretacao biologica ou se um ajuste quadratico/nao-linear e mais adequado.", "NOTE: Cubic model (3rd degree) selected automatically. Verify whether it has biological meaning or if a quadratic/non-linear model is preferable.", "NOTA: Modelo cubico (3.er grado) seleccionado automaticamente. Verifique si tiene sentido biologico o si un ajuste cuadratico es mas adecuado.", "HINWEIS: Kubisches Modell (3. Grad) automatisch gewaehlt. Pruefen Sie die biologische Plausibilitaet oder ein quadratisches Modell.")}\\n")',
            "  }",
            f'  cat("\\n{txt_idioma(config, "Modelo Selecionado:", "Selected Model:", "Modelo Seleccionado:", "Gewaehltes Modell:")}", eq_txt, "\\n")',
            f'  cat("{txt_idioma(config, "Ponto Critico:", "Critical Point:", "Punto Critico:", "Kritischer Punkt:")}", ponto_critico, "\\n")',
            "",
            txt_idioma(
                config,
                "  # [05.5] Construcao do grafico de regressao (ggplot2) ----",
                "  # [05.5] Regression curve plot construction (ggplot2) ----",
                "  # [05.5] Construccion del grafico de regresion (ggplot2) ----",
                "  # [05.5] Erstellung des Regressionsdiagramms (ggplot2) ----",
            ),
            f"  resumo_pts <- aggregate(subdados$Valor_Y, by = list(dose_num = subdados$dose_num), FUN = function(x) c(media = mean(x), erro = {expr_erro_agg}))",
            "  df_pts <- data.frame(dose_num = resumo_pts$dose_num, Media = resumo_pts$x[, 'media'], Erro_Plot = resumo_pts$x[, 'erro'])",
            "  cor_linha <- paleta_base[1]",
            "  cor_ponto <- ifelse(length(paleta_base) >= 2, paleta_base[2], paleta_base[1])",
            "  p <- ggplot(df_pts, aes(x = dose_num, y = Media)) +",
            *camada_ic_simples,
            *camada_pontos_simples,
            "    geom_line(data = df_curva, aes(x = dose_num, y = y_pred), color = cor_linha, linewidth = 1.1) +",
            *camada_erro_simples,
            f"    geom_point(color = cor_ponto, shape = {forma_ponto_media}, size = 3.1, stroke = 0.9) +",
            *camada_zero,
            f"    labs(title = {expr_titulo_simples}, subtitle = {expr_subtitulo_simples}, x = {expr_x}, y = {expr_y})",
            "  p <- aplicar_tema_easyr(p, tem_legenda = FALSE, girar_eixo_x = TRUE)",
            "",
            txt_idioma(
                config,
                "  # [05.6] Salvamento do grafico na pasta ----",
                "  # [05.6] Saving plot to folder ----",
                "  # [05.6] Guardado del grafico en carpeta ----",
                "  # [05.6] Speichern des Plots im Ordner ----",
            ),
            "  graficos_regressao[[v]] <- p",
            "  print(p)",
            "  salvar_grafico_easyr(p, v)",
            "}",
        ]

    #========= 7. REGRESSÃO POLINOMIAL POR GRUPO (COM AGRUPADOR E MULTI-MARCADORES) ==============
    else:
        camada_ic_gp = (
            [
                "    geom_ribbon(data = df_curvas, aes(x = dose_num, ymin = y_lwr, ymax = y_upr, fill = Grupo_Reg), alpha = 0.14, inherit.aes = FALSE) +",
                '    scale_fill_manual(values = cores_gp, guide = "none") +',
            ]
            if cfg_graf["reg_ic"]
            else []
        )
        camada_erro_gp = (
            ["    geom_errorbar(aes(ymin = Media - Erro_Plot, ymax = Media + Erro_Plot), width = max(1e-9, max(df_pts$dose_num) - min(df_pts$dose_num)) * 0.03, linewidth = 0.5) +"]
            if barra_erro != "none"
            else []
        )
        camada_pontos_gp = _montar_camadas_pontos_reg(cfg_graf, agrupado=True)

        if cfg_graf["reg_linetype"]:
            linha_curva_gp = "    geom_line(data = df_curvas, aes(x = dose_num, y = y_pred, color = Grupo_Reg, linetype = Grupo_Reg), linewidth = 1.05) +"
            labs_gp = f"    labs(title = {expr_titulo_gp}, subtitle = sub_eq_gp, x = {expr_x}, y = {expr_y}, color = col_agrup, shape = col_agrup, linetype = col_agrup)"
        else:
            linha_curva_gp = "    geom_line(data = df_curvas, aes(x = dose_num, y = y_pred, color = Grupo_Reg), linewidth = 1.05) +"
            labs_gp = f"    labs(title = {expr_titulo_gp}, subtitle = sub_eq_gp, x = {expr_x}, y = {expr_y}, color = col_agrup, shape = col_agrup)"

        linha_sub_eq = (
            '  sub_eq_gp <- paste(paste0(tab_eq$Grupo, ": ", tab_eq$Equacao), collapse = "\\n")'
            if cfg_graf["reg_equacao"]
            else "  sub_eq_gp <- NULL"
        )

        linhas += [
            txt_idioma(
                config,
                "  # [05.2] Pressupostos globais e ANOVA sequencial por grupo ----",
                "  # [05.2] Global assumptions and per-group sequential ANOVA ----",
                "  # [05.2] Supuestos globales y ANOVA secuencial por grupo ----",
                "  # [05.2] Globale Voraussetzungen und sequentielle ANOVA pro Gruppe ----",
            ),
            f"  tem_bloco_global <- {'TRUE' if usa_bloco else 'FALSE'} && ('Bloco_Reg' %in% names(subdados)) && (nlevels(subdados$Bloco_Reg) >= 2)",
            "  celulas_reg <- interaction(subdados$dose_fac, subdados$Grupo_Reg, drop = TRUE)",
            "  form_global <- if (tem_bloco_global) Valor_Y ~ Bloco_Reg + celulas_reg else Valor_Y ~ celulas_reg",
            "  mod_global <- tryCatch(aov(form_global, data = subdados), error = function(e) NULL)",
            "  res_mod <- if (!is.null(mod_global) && df.residual(mod_global) > 0) residuals(mod_global) else numeric(0)",
            "  sw_teste <- if (length(res_mod) >= 3 && length(res_mod) <= 5000) {",
            "    tryCatch(shapiro.test(res_mod), error = function(e) NULL)",
            "  } else {",
            "    NULL",
            "  }",
            "  bt_teste <- if (all(table(celulas_reg) >= 2)) {",
            "    tryCatch(bartlett.test(Valor_Y ~ celulas_reg, data = subdados), error = function(e) NULL)",
            "  } else {",
            "    NULL",
            "  }",
            "  lev_teste <- calc_levene_bf_easyr(subdados$Valor_Y, celulas_reg)",
            "",
            txt_idioma(
                config,
                "  # [05.3] Selecao do modelo, equacao e ponto critico por grupo ----",
                "  # [05.3] Per-group model selection, equation and critical point ----",
                "  # [05.3] Seleccion del modelo, ecuacion y punto critico por grupo ----",
                "  # [05.3] Modellauswahl, Gleichung und kritischer Punkt pro Gruppe ----",
            ),
            "  niveis_gp <- levels(subdados$Grupo_Reg)",
            "  lista_eq <- list()",
            "  lista_curvas <- list()",
            "  lista_anova_gp <- list()",
            "  grupos_nao_sig <- character(0)",
            "  for (gp in niveis_gp) {",
            "    fatia <- subdados[subdados$Grupo_Reg == gp, ]",
            "    fatia$dose_fac <- fator_ordenado_easyr(fatia$dose_num)",
            "    k_doses_gp <- nlevels(fatia$dose_fac)",
            "    if (k_doses_gp < 2) next",
            "    g_max_gp <- min(grau_max, k_doses_gp - 1)",
            f"    tem_bloco_gp <- {'TRUE' if usa_bloco else 'FALSE'} && ('Bloco_Reg' %in% names(fatia)) && (nlevels(droplevels(fatia$Bloco_Reg)) >= 2)",
            "    if (tem_bloco_gp) fatia$Bloco_Reg <- droplevels(fatia$Bloco_Reg)",
            "    form_trat_gp <- if (tem_bloco_gp) Valor_Y ~ Bloco_Reg + dose_fac else Valor_Y ~ dose_fac",
            "    mod_trat_gp <- aov(form_trat_gp, data = fatia)",
            "    gl_res_gp <- df.residual(mod_trat_gp)",
            "    tab_anova_gp <- anova(mod_trat_gp)",
            '    sq_trat_gp <- tab_anova_gp["dose_fac", "Sum Sq"]',
            '    sq_res_gp <- if (gl_res_gp > 0) tab_anova_gp["Residuals", "Sum Sq"] else 0',
            '    qm_res_gp <- if (gl_res_gp > 0) tab_anova_gp["Residuals", "Mean Sq"] else NA_real_',
            "",
            "    tem_erro_valido <- gl_res_gp > 0 && !is.na(qm_res_gp) && qm_res_gp > 1e-12 && !is.na(sq_trat_gp) && sq_trat_gp > 1e-12",
            "    if (tem_erro_valido) {",
            "      linhas_reg_gp <- list()",
            "      sq_acum_gp <- 0",
            "      for (g in seq_len(g_max_gp)) {",
            '        rhs_g <- if (g == 1) "dose_num" else if (g == 2) "dose_num + I(dose_num^2)" else "dose_num + I(dose_num^2) + I(dose_num^3)"',
            '        form_g <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_gp) "Bloco_Reg + " else "", rhs_g))',
            "        mod_g <- lm(form_g, data = fatia)",
            "        tab_g <- anova(mod_g)",
            "        idx_poly <- if (tem_bloco_gp) 2:(g + 1) else seq_len(g)",
            "        sq_modelo_g <- sum(tab_g[idx_poly, 'Sum Sq'])",
            "        sq_ef <- max(0, sq_modelo_g - sq_acum_gp)",
            "        sq_acum_gp <- sq_modelo_g",
            "        f_calc <- sq_ef / qm_res_gp",
            "        p_val <- pf(f_calc, 1, gl_res_gp, lower.tail = FALSE)",
            "        r2_val <- (sq_modelo_g / sq_trat_gp) * 100",
            "        linhas_reg_gp[[g]] <- data.frame(",
            f"          Variavel = v, Grupo = gp, Efeito = {expr_efeito_grau}, GL = 1,",
            "          SQ = round(sq_ef, 4), QM = round(sq_ef, 4), F_calc = round(f_calc, 4),",
            "          p_valor = round(p_val, 6), R2_pct = round(r2_val, 2), row.names = NULL",
            "        )",
            "      }",
            "      gl_desv_gp <- (k_doses_gp - 1) - g_max_gp",
            "      if (gl_desv_gp > 0) {",
            "        sq_desv_gp <- max(0, sq_trat_gp - sq_acum_gp)",
            "        qm_desv_gp <- sq_desv_gp / gl_desv_gp",
            "        f_desv_gp <- qm_desv_gp / qm_res_gp",
            "        p_desv_gp <- pf(f_desv_gp, gl_desv_gp, gl_res_gp, lower.tail = FALSE)",
            "        linhas_reg_gp[[length(linhas_reg_gp) + 1]] <- data.frame(",
            f"          Variavel = v, Grupo = gp, Efeito = '{txt_idioma(config, 'Desvio da Regressao', 'Lack of Fit', 'Falta de Ajuste', 'Lack of Fit')}', GL = gl_desv_gp,",
            "          SQ = round(sq_desv_gp, 4), QM = round(qm_desv_gp, 4), F_calc = round(f_desv_gp, 4),",
            "          p_valor = round(p_desv_gp, 6), R2_pct = NA, row.names = NULL",
            "        )",
            "      }",
            "      linhas_reg_gp[[length(linhas_reg_gp) + 1]] <- data.frame(",
            f"        Variavel = v, Grupo = gp, Efeito = '{txt_idioma(config, 'Residuo', 'Residuals', 'Residuo', 'Residuen')}', GL = gl_res_gp,",
            "        SQ = round(sq_res_gp, 4), QM = round(qm_res_gp, 4), F_calc = NA, p_valor = NA, R2_pct = NA, row.names = NULL",
            "      )",
            "      tab_anova_reg_gp <- do.call(rbind, linhas_reg_gp)",
            "      lista_anova_gp[[gp]] <- tab_anova_reg_gp",
            "      sig_gp <- which(!is.na(tab_anova_reg_gp$p_valor[seq_len(g_max_gp)]) & tab_anova_reg_gp$p_valor[seq_len(g_max_gp)] <= alfa)",
            '      if (grau_forcar %in% c("1", "2", "3")) {',
            "        g_gp <- g_max_gp",
            "      } else {",
            "        g_gp <- ifelse(length(sig_gp) > 0, max(sig_gp), 1)",
            "        if (length(sig_gp) == 0) grupos_nao_sig <- c(grupos_nao_sig, gp)",
            "      }",
            "    } else {",
            '      g_gp <- if (grau_forcar %in% c("1", "2", "3")) g_max_gp else 1',
            "    }",
            "",
            '    rhs_gp <- if (g_gp == 1) "dose_num" else if (g_gp == 2) "dose_num + I(dose_num^2)" else "dose_num + I(dose_num^2) + I(dose_num^3)"',
            '    form_gp <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_gp) "Bloco_Reg + " else "", rhs_gp))',
            "    mod_gp <- lm(form_gp, data = fatia)",
            "    cf <- coef(mod_gp)",
            "    if (any(is.na(cf))) {",
            "      g_gp <- 1",
            '      form_gp <- as.formula(paste0("Valor_Y ~ ", if (tem_bloco_gp) "Bloco_Reg + " else "", "dose_num"))',
            "      mod_gp <- lm(form_gp, data = fatia)",
            "      cf <- coef(mod_gp)",
            "    }",
            "    if (!is.na(sq_trat_gp) && sq_trat_gp > 1e-12) {",
            "      idx_final_gp <- if (tem_bloco_gp) 2:(g_gp + 1) else seq_len(g_gp)",
            "      r2_gp <- round((sum(anova(mod_gp)[idx_final_gp, 'Sum Sq']) / sq_trat_gp) * 100, 2)",
            "    } else {",
            "      r2_gp <- round(suppressWarnings(summary(mod_gp)$r.squared) * 100, 2)",
            "    }",
            "    if (is.na(r2_gp)) r2_gp <- 0",
            '    cf_bloco <- cf[grep("^Bloco_Reg", names(cf))]',
            '    b0_raw_gp <- unname(cf["(Intercept)"])',
            "    b0_gp <- b0_raw_gp + if (length(cf_bloco) > 0) mean(c(0, cf_bloco), na.rm = TRUE) else 0",
            '    b1_gp <- unname(cf["dose_num"])',
            '    b2_gp <- if ("I(dose_num^2)" %in% names(cf)) unname(cf["I(dose_num^2)"]) else NA_real_',
            '    b3_gp <- if ("I(dose_num^3)" %in% names(cf)) unname(cf["I(dose_num^3)"]) else NA_real_',
            "    if (g_gp == 1) {",
            "      eq_gp <- sprintf('y = %.4f %+.4fx (R2 = %.2f%%)', b0_gp, b1_gp, r2_gp)",
            f"      ponto_crit_gp <- '{txt_idioma(config, 'Nao aplicavel (linear)', 'Not applicable (linear)', 'No aplicable (lineal)', 'Nicht anwendbar (linear)')}'",
            "    } else if (g_gp == 2 && !is.na(b2_gp) && abs(b2_gp) > 1e-12) {",
            "      eq_gp <- sprintf('y = %.4f %+.4fx %+.4fx2 (R2 = %.2f%%)', b0_gp, b1_gp, b2_gp, r2_gp)",
            "      x_c <- -b1_gp / (2 * b2_gp)",
            "      y_c <- b0_gp + b1_gp * x_c + b2_gp * (x_c^2)",
            "      fora_f <- (x_c < min(fatia$dose_num)) || (x_c > max(fatia$dose_num))",
            f"      aviso_f <- ifelse(fora_f, ' {txt_idioma(config, '[fora da faixa]', '[out of range]', '[fuera de rango]', '[ausserhalb]')}', '')",
            f"      ponto_crit_gp <- sprintf('%s {txt_idioma(config, 'em', 'at', 'en', 'bei')} x = %.4f (y = %.4f)%s', ifelse(b2_gp < 0, '{txt_idioma(config, 'Maximo', 'Maximum', 'Maximo', 'Maximum')}', '{txt_idioma(config, 'Minimo', 'Minimum', 'Minimo', 'Minimum')}'), x_c, y_c, aviso_f)",
            "    } else {",
            "      eq_gp <- sprintf('y = %.4f %+.4fx %+.4fx2 %+.4fx3 (R2 = %.2f%%)', b0_gp, b1_gp, b2_gp, b3_gp, r2_gp)",
            "      if (!is.na(b3_gp) && abs(b3_gp) > 1e-12) {",
            "        x_inf_gp <- -b2_gp / (3 * b3_gp)",
            "        y_inf_gp <- b0_gp + b1_gp * x_inf_gp + b2_gp * (x_inf_gp^2) + b3_gp * (x_inf_gp^3)",
            f"        ponto_crit_gp <- sprintf('{txt_idioma(config, 'Inflexao cubica em', 'Cubic inflection at', 'Inflexion cubica en', 'Kubischer Wendepunkt bei')} x = %.4f (y = %.4f)', x_inf_gp, y_inf_gp)",
            "      } else {",
            f"        ponto_crit_gp <- '{txt_idioma(config, 'Modelo cubico (avaliar inflexao)', 'Cubic model (check inflection)', 'Modelo cubico (evaluar inflexion)', 'Kubisches Modell (Wendepunkt pruefen)')}'",
            "      }",
            "    }",
            "    gx <- seq(min(fatia$dose_num), max(fatia$dose_num), length.out = 150)",
            "    dfc <- data.frame(dose_num = gx, Grupo_Reg = factor(gp, levels = niveis_gp))",
            "    ajuste_nl_gp <- if (grau_forcar %in% c('PLATO', 'LOGISTICO')) ajustar_nao_linear_easyr(fatia$dose_num, fatia$Valor_Y, grau_forcar, gx) else list(ok = FALSE)",
            "    if (isTRUE(ajuste_nl_gp$ok)) {",
            "      eq_gp <- ajuste_nl_gp$eq_txt",
            "      ponto_crit_gp <- ajuste_nl_gp$ponto_critico",
            "      dfc$y_pred <- ajuste_nl_gp$y_pred",
            "      dfc$y_lwr <- ajuste_nl_gp$y_pred",
            "      dfc$y_upr <- ajuste_nl_gp$y_pred",
            "      lista_eq[[gp]] <- data.frame(Variavel = v, Grupo = gp, Grau = ajuste_nl_gp$grau, Equacao = eq_gp, Ponto_Critico = ponto_crit_gp, row.names = NULL)",
            "    } else {",
            "      lista_eq[[gp]] <- data.frame(Variavel = v, Grupo = gp, Grau = as.character(g_gp), Equacao = eq_gp, Ponto_Critico = ponto_crit_gp, row.names = NULL)",
            "      if (tem_bloco_gp) {",
            "        dfc$Bloco_Reg <- factor(levels(fatia$Bloco_Reg)[1], levels = levels(fatia$Bloco_Reg))",
            "      }",
            "      pred_ci <- as.data.frame(suppressWarnings(predict(mod_gp, newdata = dfc, interval = 'confidence', level = 1 - alfa)))",
            "      ajuste_b0_gp <- b0_gp - b0_raw_gp",
            "      dfc$y_pred <- pred_ci$fit + ajuste_b0_gp",
            "      dfc$y_lwr <- pred_ci$lwr + ajuste_b0_gp",
            "      dfc$y_upr <- pred_ci$upr + ajuste_b0_gp",
            "    }",
            "    lista_curvas[[gp]] <- dfc",
            "  }",
            "  if (length(lista_eq) == 0) next",
            "  if (length(lista_anova_gp) > 0) {",
            "    resultados_regressao[[v]] <- do.call(rbind, lista_anova_gp)",
            "    rownames(resultados_regressao[[v]]) <- NULL",
            "  }",
            "  tab_eq <- do.call(rbind, lista_eq)",
            "  df_curvas <- do.call(rbind, lista_curvas)",
            "  equacoes_regressao[[v]] <- tab_eq",
            linha_sub_eq,
            "",
            txt_idioma(config, "  # [05.4] Resultados no console ----", "  # [05.4] Console results ----", "  # [05.4] Resultados en consola ----", "  # [05.4] Konsolenausgabe ----"),
            '  cat("\\n==============================================\\n")',
            f'  cat("{txt_idioma(config, "REGRESSAO POR GRUPO (", "REGRESSION BY GROUP (", "REGRESION POR GRUPO (", "REGRESSION NACH GRUPPE (")}", col_agrup, ") - {txt_idioma(config, "Variavel:", "Variable:", "Variable:", "Variable:")}", v, "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
            '  cat("==============================================\\n")',
            "  if (length(lista_anova_gp) > 0) {",
            "    print(resultados_regressao[[v]], row.names = FALSE)",
            "  }",
            f'  cat("\\n{txt_idioma(config, "Pressupostos do Modelo Base (ANOVA):", "Base Model Assumptions (ANOVA):", "Supuestos del Modelo Base (ANOVA):", "Voraussetzungen des Basismodells (ANOVA):")}\\n")',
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
            f'    cat("{txt_idioma(config, "NOTA: Pelo menos um pressuposto apresentou p <= alfa. Avalie transformacao de dados ou ajuste robusto.", "NOTE: At least one assumption had p <= alpha. Consider data transformation or a robust fit.", "NOTA: Al menos un supuesto presento p <= alfa. Considere transformar los datos o un ajuste robusto.", "HINWEIS: Mindestens eine Voraussetzung hatte p <= Alpha. Erwaegen Sie eine Datentransformation.")}\\n")',
            "    if (!is.null(mod_global)) sugerir_boxcox_easyr(mod_global)",
            "  }",
            "  if (length(grupos_nao_sig) > 0) {",
            f'    cat("{txt_idioma(config, "AVISO: Sem grau polinomial significativo (p > alfa) para:", "WARNING: No significant polynomial degree (p > alpha) for:", "AVISO: Sin grado polinomico significativo (p > alfa) para:", "WARNUNG: Kein signifikanter Polynomgrad (p > Alpha) fuer:")}", paste(grupos_nao_sig, collapse = ", "), "{txt_idioma(config, "(reta linear exibida apenas para referencia).", "(linear line shown for reference only).", "(recta lineal mostrada solo como referencia).", "(lineare Gerade nur zur Referenz).")}\\n")',
            "  }",
            f'  cat("\\n{txt_idioma(config, "Equacoes e Pontos Criticos Selecionados:", "Selected Equations and Critical Points:", "Ecuaciones y Puntos Criticos Seleccionados:", "Gewaehlte Gleichungen und Kritische Punkte:")}\\n")',
            "  print(tab_eq, row.names = FALSE)",
            "",
            txt_idioma(
                config,
                "  # [05.5] Construcao do grafico de regressao (ggplot2) ----",
                "  # [05.5] Regression curve plot construction (ggplot2) ----",
                "  # [05.5] Construccion del grafico de regresion (ggplot2) ----",
                "  # [05.5] Erstellung des Regressionsdiagramms (ggplot2) ----",
            ),
            f"  resumo_pts <- aggregate(subdados$Valor_Y, by = list(dose_num = subdados$dose_num, Grupo_Reg = subdados$Grupo_Reg), FUN = function(x) c(media = mean(x), erro = {expr_erro_agg}))",
            "  df_pts <- data.frame(dose_num = resumo_pts$dose_num, Grupo_Reg = resumo_pts$Grupo_Reg, Media = resumo_pts$x[, 'media'], Erro_Plot = resumo_pts$x[, 'erro'])",
            "  cores_gp <- colorRampPalette(paleta_base)(length(niveis_gp))",
            "  formas_gp <- rep(formas_base, length.out = length(niveis_gp))",
            "  p <- ggplot(df_pts, aes(x = dose_num, y = Media, color = Grupo_Reg)) +",
            *camada_ic_gp,
            *camada_pontos_gp,
            linha_curva_gp,
            *camada_erro_gp,
            "    geom_point(aes(shape = Grupo_Reg), size = 3.1, stroke = 0.9) +",
            *camada_zero,
            "    scale_color_manual(values = cores_gp) +",
            "    scale_shape_manual(values = formas_gp) +",
            labs_gp,
            "  p <- aplicar_tema_easyr(p, tem_legenda = TRUE, girar_eixo_x = TRUE)",
            "",
            txt_idioma(
                config,
                "  # [05.6] Salvamento do grafico na pasta ----",
                "  # [05.6] Saving plot to folder ----",
                "  # [05.6] Guardado del grafico en carpeta ----",
                "  # [05.6] Speichern des Plots im Ordner ----",
            ),
            "  graficos_regressao[[v]] <- p",
            "  print(p)",
            "  salvar_grafico_easyr(p, v)",
            "}",
        ]

    linhas += [
        "",
        txt_idioma(
            config,
            "# [06] TABELAS FINAIS CONSOLIDADAS --------------------------------------------",
            "# [06] CONSOLIDATED SUMMARY TABLES --------------------------------------------",
            "# [06] TABLAS FINALES CONSOLIDADAS --------------------------------------------",
            "# [06] KONSOLIDIERTE ERGEBNISTABELLEN -----------------------------------------",
        ),
        "if (length(resultados_regressao) > 0) {",
        "  tabela_final_regressao <- do.call(rbind, resultados_regressao)",
        "  rownames(tabela_final_regressao) <- NULL",
        "}",
        "if (length(equacoes_regressao) > 0) {",
        "  tabela_equacoes_regressao <- do.call(rbind, equacoes_regressao)",
        "  rownames(tabela_equacoes_regressao) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Regressao", "Regression", "Regresion", "Regression"),
            [
                ("ANOVA_Regressao", "tabela_final_regressao"),
                ("Equacoes", "tabela_equacoes_regressao"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"