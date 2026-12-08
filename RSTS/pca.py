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
    montar_leitura_dados,
    montar_paleta_r,
    montar_rotulos_eixos_r,
    montar_titulo_grafico_r,
    obter_config_grafico,
    pacotes_exportacao_tabelas,
    pacotes_leitura_dados,
    txt_idioma,
)


#========= 2. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_pca(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    grupo = (
        fatores.get("tratamento")
        or fatores.get("grupo")
        or fatores.get("identificador")
        or ""
    )
    respostas = config.get("respostas", [])
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if len(respostas) < 2:
        raise ValueError("Selecione pelo menos 2 variáveis numéricas para a PCA.")

    pacotes = ["ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    grupo_esc = escapar_texto_r(grupo)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    formas_r = montar_formas_r(cfg_graf["ponto_formas"])
    cor_txt = cfg_graf["cor_texto"]
    forma_ponto = cfg_graf["ponto_forma"]
    expr_titulo_biplot = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(
            config,
            '"PCA - Biplot (Componentes Principais 1 e 2)"',
            '"PCA - Biplot (Principal Components 1 & 2)"',
            '"PCA - Biplot (Componentes Principales 1 y 2)"',
            '"PCA - Biplot (Hauptkomponenten 1 & 2)"',
        ),
    )

    titulo_custom = cfg_graf.get("titulo_grafico", "").strip()
    if not titulo_custom:
        expr_titulo_scree = txt_idioma(
            config,
            '"PCA - Variancia Explicada por Componente (Scree Plot)"',
            '"PCA - Explained Variance per Component (Scree Plot)"',
            '"PCA - Varianza Explicada por Componente (Scree Plot)"',
            '"PCA - Erklaerte Varianz pro Komponente (Scree-Plot)"',
        )
    elif titulo_custom.lower() in ("none", "sem_titulo", "ocultar", "-"):
        expr_titulo_scree = "NULL"
    else:
        expr_titulo_scree = f'"{escapar_texto_r(titulo_custom)} (Scree Plot)"'

    expr_x_biplot, expr_y_biplot = montar_rotulos_eixos_r(
        cfg_graf,
        'paste0("PC1 (", round(var_explicada[1], 2), "%)")',
        'paste0("PC2 (", round(var_explicada[2], 2), "%)")',
    )

    camada_rot_scree = (
        [f'  geom_text(aes(label = paste0(Variancia_pct, "%")), vjust = -0.5, fontface = "bold", size = 3.6, color = "{cor_txt}") +']
        if cfg_graf["multi_rotulos"]
        else []
    )
    camada_rot_vetores = (
        [
            "  geom_text(",
            "    data = df_vetores,",
            "    aes(x = x_fim * 1.08, y = y_fim * 1.08, label = Variavel),",
            "    inherit.aes = FALSE,",
            "    color = cor_seta,",
            '    fontface = "bold",',
            "    size = 3.7",
            "  ) +",
        ]
        if cfg_graf["multi_rotulos"]
        else []
    )
    camada_rot_obs = (
        [f'  geom_text(aes(label = Rotulo), vjust = -0.75, size = 3.0, color = "{cor_txt}", show.legend = FALSE) +']
        if (cfg_graf["multi_rotulos"] and not grupo)
        else []
    )

    #========= 3. DEFINIÇÃO DE AGRUPAMENTO E LIMPEZA DE VARIÁVEIS ==============
    if grupo:
        bloco_grupo = [
            f'col_grupo <- resolver_coluna_easyr(dados, "{grupo_esc}")',
            "dados$Grupo_PCA <- fator_ordenado_easyr(dados[[col_grupo]])",
            "linhas_validas <- complete.cases(dados[, variaveis_cols, drop = FALSE]) & !is.na(dados$Grupo_PCA)",
            "dados_pca <- dados[linhas_validas, , drop = FALSE]",
            "grupos_pca <- droplevels(dados_pca$Grupo_PCA)",
            "rotulos_obs <- as.character(dados_pca$Grupo_PCA)",
            "nome_grupo <- col_grupo",
        ]
    else:
        bloco_grupo = [
            "linhas_validas <- complete.cases(dados[, variaveis_cols, drop = FALSE])",
            "dados_pca <- dados[linhas_validas, , drop = FALSE]",
            f'grupos_pca <- factor(rep("{txt_idioma(config, "Amostras", "Samples", "Muestras", "Proben")}", nrow(dados_pca)))',
            "rotulos_obs <- as.character(seq_len(nrow(dados_pca)))",
            f'nome_grupo <- "{txt_idioma(config, "Grupo", "Group", "Grupo", "Gruppe")}"',
        ]

    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: ANALISE DE COMPONENTES PRINCIPAIS (PCA)",
            "# EASYR | ANALYSIS: PRINCIPAL COMPONENT ANALYSIS (PCA)",
            "# EASYR | ANALISIS: ANALISIS DE COMPONENTES PRINCIPALES (PCA)",
            "# EASYR | ANALYSE: HAUPTKOMPONENTENANALYSE (PCA)",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E PREPARO DAS VARIAVEIS -------------------------", "# [02] DATA IMPORT AND VARIABLE PREPARATION -----------------------------------", "# [02] IMPORTACION DE DATOS Y PREPARACION DE VARIABLES ------------------------", "# [02] DATENIMPORT UND VARIABLENVORBEREITUNG ----------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f"variaveis_req <- c({vetor_vars})",
        "variaveis_cols <- sapply(variaveis_req, function(v) resolver_coluna_easyr(dados, v))",
        "",
        "for (col_y in variaveis_cols) {",
        "  dados[[col_y]] <- converter_numerico_easyr(dados[[col_y]], col_y)",
        "}",
        "",
        *bloco_grupo,
        f'if (nrow(dados_pca) < 3) stop("{txt_idioma(config, "Sao necessarias pelo menos 3 observacoes completas para executar a PCA.", "At least 3 complete observations are required to run PCA.", "Se requieren al menos 3 observaciones completas para ejecutar el PCA.", "Mindestens 3 vollstaendige Beobachtungen fuer PCA erforderlich.")}")',
        "",
        "matriz_x <- as.matrix(dados_pca[, variaveis_cols, drop = FALSE])",
        "colnames(matriz_x) <- variaveis_req",
        "sds_x <- apply(matriz_x, 2, sd, na.rm = TRUE)",
        "variancia_zero <- is.na(sds_x) | sds_x <= 1e-12",
        "if (any(variancia_zero)) {",
        f'  warning(paste("{txt_idioma(config, "Variaveis com variancia zero removidas da PCA:", "Zero-variance variables removed from PCA:", "Variables con varianza cero eliminadas del PCA:", "Variablen ohne Varianz aus PCA entfernt:")}", paste(variaveis_req[variancia_zero], collapse = ", ")))',
        "  matriz_x <- matriz_x[, !variancia_zero, drop = FALSE]",
        "  variaveis_req <- variaveis_req[!variancia_zero]",
        "}",
        "if (ncol(matriz_x) < 2) {",
        f'  stop("{txt_idioma(config, "Sao necessarias pelo menos 2 variaveis com variancia nao nula para executar a PCA.", "At least 2 variables with non-zero variance are required to run PCA.", "Se requieren al menos 2 variables con varianza distinta de cero para el PCA.", "Mindestens 2 Variablen mit Varianz > 0 fuer PCA erforderlich.")}")',
        "}",
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        f"formas_base <- {formas_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, "PCA"),
        "",

        #========= 4. CÁLCULO DA PCA, AUTOVALORES E CARGAS ==============
        txt_idioma(config, "# [04] CALCULO DA PCA (MATRIZ DE CORRELACAO) ----------------------------------", "# [04] PCA COMPUTATION (CORRELATION MATRIX) -----------------------------------", "# [04] CALCULO DEL PCA (MATRIZ DE CORRELACION) --------------------------------", "# [04] PCA-BERECHNUNG (KORRELATIONSMATRIX) ------------------------------------"),
        txt_idioma(config, "# [04.1] Autovalores, variancia explicada e criterio de Kaiser ----", "# [04.1] Eigenvalues, explained variance and Kaiser criterion ----", "# [04.1] Autovalores, varianza explicada y criterio de Kaiser ----", "# [04.1] Eigenwerte, erklaerte Varianz und Kaiser-Kriterium ----"),
        "modelo_pca <- prcomp(matriz_x, center = TRUE, scale. = TRUE)",
        "autovalores <- modelo_pca$sdev^2",
        "var_explicada <- (autovalores / sum(autovalores)) * 100",
        "var_acumulada <- cumsum(var_explicada)",
        "n_kaiser <- sum(autovalores > 1)",
        "",
        "tabela_autovalores_pca <- data.frame(",
        '  Componente = paste0("PC", seq_along(autovalores)),',
        "  Autovalor = round(autovalores, 4),",
        "  Variancia_pct = round(var_explicada, 2),",
        "  Variancia_Acumulada_pct = round(var_acumulada, 2),",
        "  row.names = NULL",
        ")",
        "",
        txt_idioma(
            config,
            "# [04.2] Autovetores (cargas), correlacoes e contribuicao percentual ----",
            "# [04.2] Eigenvectors (loadings), correlations and percentage contribution ----",
            "# [04.2] Autovectores (cargas), correlaciones y contribucion porcentual ----",
            "# [04.2] Eigenvektoren (Ladungen), Korrelationen und prozentualer Beitrag ----",
        ),
        "cargas_mat <- modelo_pca$rotation",
        'cor_vars_pcs <- sweep(cargas_mat, 2, modelo_pca$sdev, FUN = "*")',
        "contrib_pcs <- (cargas_mat^2) * 100",
        "tabela_cargas_pca <- data.frame(",
        "  Variavel = rownames(cargas_mat),",
        "  round(cargas_mat, 4),",
        "  check.names = FALSE,",
        "  row.names = NULL",
        ")",
        "tabela_correlacao_pcs <- data.frame(",
        "  Variavel = rownames(cor_vars_pcs),",
        "  round(cor_vars_pcs, 4),",
        "  check.names = FALSE,",
        "  row.names = NULL",
        ")",
        "tabela_contribuicao_pcs <- data.frame(",
        "  Variavel = rownames(contrib_pcs),",
        "  round(contrib_pcs, 2),",
        "  check.names = FALSE,",
        "  row.names = NULL",
        ")",
        "",
        "scores_pca <- as.data.frame(modelo_pca$x)",
        "scores_pca$Grupo <- grupos_pca",
        "scores_pca$Rotulo <- rotulos_obs",
        "",
        txt_idioma(config, "# [04.3] Resultados no console ----", "# [04.3] Console results ----", "# [04.3] Resultados en consola ----", "# [04.3] Konsolenausgabe ----"),
        'cat("\\n==============================================\\n")',
        f'cat("{txt_idioma(config, "ANALISE DE COMPONENTES PRINCIPAIS (PCA)", "PRINCIPAL COMPONENT ANALYSIS (PCA)", "ANALISIS DE COMPONENTES PRINCIPALES (PCA)", "HAUPTKOMPONENTENANALYSE (PCA)")}\\n")',
        f'cat("{txt_idioma(config, "Observacoes:", "Observations:", "Observaciones:", "Beobachtungen:")}", nrow(dados_pca), "| {txt_idioma(config, "Variaveis:", "Variables:", "Variables:", "Variablen:")}", length(variaveis_req), "| {txt_idioma(config, "PCs com autovalor > 1 (Kaiser):", "PCs with eigenvalue > 1 (Kaiser):", "PCs con autovalor > 1 (Kaiser):", "PCs mit Eigenwert > 1 (Kaiser):")}", n_kaiser, "\\n")',
        'cat("==============================================\\n")',
        f'cat("\\n{txt_idioma(config, "Autovalores e Variancia Explicada:", "Eigenvalues and Explained Variance:", "Autovalores y Varianza Explicada:", "Eigenwerte und Erklaerte Varianz:")}\\n")',
        "print(tabela_autovalores_pca, row.names = FALSE)",
        f'cat("\\n{txt_idioma(config, "Autovetores (Cargas / Loadings):", "Eigenvectors (Loadings):", "Autovectores (Cargas / Loadings):", "Eigenvektoren (Ladungen / Loadings):")}\\n")',
        "print(tabela_cargas_pca, row.names = FALSE)",
        f'cat("\\n{txt_idioma(config, "Correlacao entre Variaveis e Componentes Principais:", "Correlation between Variables and Principal Components:", "Correlacion entre Variables y Componentes Principales:", "Korrelation zwischen Variablen und Hauptkomponenten:")}\\n")',
        "print(tabela_correlacao_pcs, row.names = FALSE)",
        f'cat("\\n{txt_idioma(config, "Contribuicao Percentual das Variaveis em cada PC (%):", "Percentage Contribution of Variables per PC (%):", "Contribucion Porcentual de Variables por PC (%):", "Prozentualer Beitrag der Variablen pro PC (%):")}\\n")',
        "print(tabela_contribuicao_pcs, row.names = FALSE)",
        "",

        #========= 5. GRÁFICO SCREE PLOT (GGPLOT2) ==============
        txt_idioma(config, "# [05] GRAFICO SCREE PLOT (VARIANCIA EXPLICADA) -------------------------------", "# [05] SCREE PLOT (EXPLAINED VARIANCE) ----------------------------------------", "# [05] GRAFICO SCREE PLOT (VARIANZA EXPLICADA) --------------------------------", "# [05] SCREE-PLOT (ERKLAERTE VARIANZ) -----------------------------------------"),
        "cores_grupos <- colorRampPalette(paleta_base)(nlevels(scores_pca$Grupo))",
        "formas_grupos <- rep(formas_base, length.out = nlevels(scores_pca$Grupo))",
        "",
        "grafico_scree_pca <- ggplot(tabela_autovalores_pca, aes(x = factor(Componente, levels = Componente), y = Variancia_pct)) +",
        f'  geom_col(fill = paleta_base[1], color = "{cor_txt}", width = 0.6, linewidth = 0.4) +',
        "  geom_line(aes(group = 1), color = paleta_base[length(paleta_base)], linewidth = 0.8) +",
        f"  geom_point(color = paleta_base[length(paleta_base)], shape = {forma_ponto}, size = 2.8, stroke = 0.9) +",
        *camada_rot_scree,
        "  scale_y_continuous(limits = c(0, max(tabela_autovalores_pca$Variancia_pct) * 1.18), expand = c(0, 0)) +",
        f'  labs(title = {expr_titulo_scree}, x = "{txt_idioma(config, "Componente Principal", "Principal Component", "Componente Principal", "Hauptkomponente")}", y = "{txt_idioma(config, "Variancia Explicada (%)", "Explained Variance (%)", "Varianza Explicada (%)", "Erklaerte Varianz (%)")}")',
        "grafico_scree_pca <- aplicar_tema_easyr(grafico_scree_pca, tem_legenda = FALSE, girar_eixo_x = nrow(tabela_autovalores_pca) > 8, mostrar_eixo_x = TRUE)",
        "",
        "print(grafico_scree_pca)",
        'salvar_grafico_easyr(grafico_scree_pca, "ScreePlot")',
        "",

        #========= 6. GRÁFICO BIPLOT COM MULTI-MARCADORES (GGPLOT2) ==============
        txt_idioma(
            config,
            "# [06] GRAFICO BIPLOT (PC1 x PC2 E VETORES) -----------------------------------",
            "# [06] BIPLOT CHART (PC1 x PC2 AND VECTORS) -----------------------------------",
            "# [06] GRAFICO BIPLOT (PC1 x PC2 Y VECTORES) ----------------------------------",
            "# [06] BIPLOT-DIAGRAMM (PC1 x PC2 UND VEKTOREN) -------------------------------",
        ),
        "escala_x <- max(abs(scores_pca$PC1), na.rm = TRUE)",
        "escala_y <- max(abs(scores_pca$PC2), na.rm = TRUE)",
        "max_carga_x <- max(abs(cargas_mat[, 1]), na.rm = TRUE)",
        "max_carga_y <- max(abs(cargas_mat[, 2]), na.rm = TRUE)",
        "fator_seta <- 0.82 * min(ifelse(max_carga_x > 0, escala_x / max_carga_x, 1), ifelse(max_carga_y > 0, escala_y / max_carga_y, 1))",
        "",
        "df_vetores <- data.frame(",
        "  Variavel = rownames(cargas_mat),",
        "  x_fim = cargas_mat[, 1] * fator_seta,",
        "  y_fim = cargas_mat[, 2] * fator_seta",
        ")",
        "",
        f'cor_seta <- ifelse(length(paleta_base) >= 2, paleta_base[2], "{cor_txt}")',
        "grafico_biplot_pca <- ggplot(scores_pca, aes(x = PC1, y = PC2, color = Grupo, shape = Grupo)) +",
        '  geom_hline(yintercept = 0, linetype = "dashed", color = "grey65", linewidth = 0.45) +',
        '  geom_vline(xintercept = 0, linetype = "dashed", color = "grey65", linewidth = 0.45) +',
        "  geom_point(size = 3.2, stroke = 0.95, alpha = 0.9) +",
        *camada_rot_obs,
        "  geom_segment(",
        "    data = df_vetores,",
        "    aes(x = 0, y = 0, xend = x_fim, yend = y_fim),",
        "    inherit.aes = FALSE,",
        '    arrow = arrow(length = unit(0.22, "cm"), type = "closed"),',
        "    color = cor_seta,",
        "    linewidth = 0.75",
        "  ) +",
        *camada_rot_vetores,
        "  scale_color_manual(values = cores_grupos) +",
        "  scale_shape_manual(values = formas_grupos) +",
        "  scale_x_continuous(expand = expansion(mult = 0.14)) +",
        "  scale_y_continuous(expand = expansion(mult = 0.14)) +",
        "  labs(",
        f"    title = {expr_titulo_biplot},",
        f'    subtitle = paste0("{txt_idioma(config, "Variancia acumulada (PC1 + PC2): ", "Cumulative variance (PC1 + PC2): ", "Varianza acumulada (PC1 + PC2): ", "Kumulierte Varianz (PC1 + PC2): ")}", round(var_acumulada[2], 2), "%"),',
        f"    x = {expr_x_biplot},",
        f"    y = {expr_y_biplot},",
        "    color = nome_grupo,",
        "    shape = nome_grupo",
        "  )",
    ]

    if grupo and cfg_graf["pca_elipse"]:
        linhas.extend([
            "tab_grupos <- table(scores_pca$Grupo)",
            "grupos_elipse <- names(tab_grupos)[tab_grupos >= 3]",
            "if (length(grupos_elipse) > 0) {",
            "  dados_elipse <- scores_pca[scores_pca$Grupo %in% grupos_elipse, , drop = FALSE]",
            "  grafico_biplot_pca <- grafico_biplot_pca +",
            '    stat_ellipse(data = dados_elipse, level = 0.95, linewidth = 0.65, linetype = "dashed", show.legend = FALSE)',
            "}",
        ])

    linhas.extend([
        f"grafico_biplot_pca <- aplicar_tema_easyr(grafico_biplot_pca, tem_legenda = {'TRUE' if grupo else 'FALSE'}, girar_eixo_x = FALSE, mostrar_eixo_x = TRUE)",
        "",
        "print(grafico_biplot_pca)",
        'salvar_grafico_easyr(grafico_biplot_pca, "Biplot")',
        *montar_bloco_exportar_tabelas(
            config,
            "PCA",
            [
                ("Autovalores", "tabela_autovalores_pca"),
                ("Cargas_Loadings", "tabela_cargas_pca"),
                ("Correlacao_PCs", "tabela_correlacao_pcs"),
                ("Contribuicao_pct", "tabela_contribuicao_pcs"),
                ("Scores", "scores_pca"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ])
    return "\n".join(linhas) + "\n"