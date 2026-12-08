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
    validar_alfa,
)


#========= 2. LEITURA E VALIDAÇÃO DOS PARÂMETROS ==============
def gerar_script_correlacao(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    metodo_cor = str(config.get("metodo_correlacao", "pearson")).lower().strip()
    if metodo_cor not in ("pearson", "spearman"):
        metodo_cor = "pearson"
    nome_metodo = "Pearson" if metodo_cor == "pearson" else "Spearman"

    respostas = config.get("respostas", [])
    alfa = validar_alfa(config.get("alfa", 0.05))
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)

    if len(respostas) < 2:
        raise ValueError("Selecione pelo menos 2 variáveis numéricas para a matriz de correlação.")

    pacotes = ["ggplot2", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    cor_txt = cfg_graf["cor_texto"]
    expr_titulo = montar_titulo_grafico_r(
        cfg_graf,
        txt_idioma(
            config,
            f'"Matriz de Correlacao de {nome_metodo} (* p <= {alfa})"',
            f'"{nome_metodo} Correlation Matrix (* p <= {alfa})"',
            f'"Matriz de Correlacion de {nome_metodo} (* p <= {alfa})"',
            f'"{nome_metodo}-Korrelationsmatrix (* p <= {alfa})"',
        ),
    )
    expr_x_cor, expr_y_cor = montar_rotulos_eixos_r(cfg_graf, "NULL", "NULL")

    camada_rot_cor = (
        [f'  geom_text(aes(label = rotulo), fontface = "bold", size = 3.8, color = "{cor_txt}") +']
        if cfg_graf["multi_rotulos"]
        else []
    )

    #========= 3. CABEÇALHO R E LIMPEZA DE VARIÁVEIS ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            f"# EASYR | ANALISE: MATRIZ DE CORRELACAO ({nome_metodo.upper()}) E CORRELOGRAMA",
            f"# EASYR | ANALYSIS: CORRELATION MATRIX ({nome_metodo.upper()}) AND CORRELOGRAM",
            f"# EASYR | ANALISIS: MATRIZ DE CORRELACION ({nome_metodo.upper()}) Y CORRELOGRAMA",
            f"# EASYR | ANALYSE: KORRELATIONSMATRIX ({nome_metodo.upper()}) UND KORRELOGRAMM",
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
        f"alfa <- {alfa}",
        "",
        "for (col_y in variaveis_cols) {",
        "  dados[[col_y]] <- converter_numerico_easyr(dados[[col_y]], col_y)",
        "}",
        "",
        "dados_validos <- dados[complete.cases(dados[, variaveis_cols, drop = FALSE]), , drop = FALSE]",
        f'if (nrow(dados_validos) < 3) stop("{txt_idioma(config, "Sao necessarias pelo menos 3 observacoes completas para calcular correlacoes.", "At least 3 complete observations are required to compute correlations.", "Se requieren al menos 3 observaciones completas para calcular correlaciones.", "Mindestens 3 vollstaendige Beobachtungen fuer Korrelationen erforderlich.")}")',
        "",
        "mat_num <- as.matrix(dados_validos[, variaveis_cols, drop = FALSE])",
        "colnames(mat_num) <- variaveis_req",
        "sds_cor <- apply(mat_num, 2, sd, na.rm = TRUE)",
        "var_zero <- is.na(sds_cor) | sds_cor <= 1e-12",
        "if (any(var_zero)) {",
        f'  warning(paste("{txt_idioma(config, "Variaveis com variancia zero removidas da correlacao:", "Zero-variance variables removed from correlation:", "Variables con varianza cero eliminadas de la correlacion:", "Variablen ohne Varianz aus Korrelation entfernt:")}", paste(variaveis_req[var_zero], collapse = ", ")))',
        "  mat_num <- mat_num[, !var_zero, drop = FALSE]",
        "  variaveis_req <- variaveis_req[!var_zero]",
        "}",
        "if (ncol(mat_num) < 2) {",
        f'  stop("{txt_idioma(config, "Sao necessarias pelo menos 2 variaveis com variancia nao nula para calcular correlacoes.", "At least 2 variables with non-zero variance are required to compute correlations.", "Se requieren al menos 2 variables con varianza distinta de cero.", "Mindestens 2 Variablen mit Varianz > 0 erforderlich.")}")',
        "}",
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "Correlacao", "Correlation", "Correlacion", "Korrelation")),
        "",

        #========= 4. MATRIZ DE CORRELAÇÃO E TESTES DE SIGNIFICÂNCIA ==============
        txt_idioma(config, "# [04] MATRIZ DE CORRELACAO E TESTES DE SIGNIFICANCIA -------------------------", "# [04] CORRELATION MATRIX AND SIGNIFICANCE TESTS ------------------------------", "# [04] MATRIZ DE CORRELACION Y PRUEBAS DE SIGNIFICANCIA -----------------------", "# [04] KORRELATIONSMATRIX UND SIGNIFIKANZTESTS --------------------------------"),
        txt_idioma(config, "# [04.1] Calculo dos coeficientes e p-valores par-a-par ----", "# [04.1] Pairwise coefficients and p-values ----", "# [04.1] Coeficientes y valores p por pares ----", "# [04.1] Paarweise Koeffizienten und p-Werte ----"),
        f'mat_cor <- cor(mat_num, method = "{metodo_cor}")',
        "n_vars <- length(variaveis_req)",
        "mat_p <- matrix(NA_real_, nrow = n_vars, ncol = n_vars, dimnames = list(variaveis_req, variaveis_req))",
        "pares_cor <- list()",
        "idx_par <- 1",
        "",
        "for (i in seq_len(n_vars)) {",
        "  mat_p[i, i] <- 0",
        "  if (i < n_vars) {",
        "    for (j in (i + 1):n_vars) {",
        f'      teste_c <- suppressWarnings(cor.test(mat_num[, i], mat_num[, j], method = "{metodo_cor}", conf.level = 1 - alfa))',
        "      mat_p[i, j] <- teste_c$p.value",
        "      mat_p[j, i] <- teste_c$p.value",
        '      sig_txt <- ifelse(teste_c$p.value <= 0.001, "***", ifelse(teste_c$p.value <= 0.01, "**", ifelse(teste_c$p.value <= alfa, "*", "ns")))',
        "      ic_inf <- if (!is.null(teste_c$conf.int)) round(teste_c$conf.int[1], 4) else NA_real_",
        "      ic_sup <- if (!is.null(teste_c$conf.int)) round(teste_c$conf.int[2], 4) else NA_real_",
        "      pares_cor[[idx_par]] <- data.frame(",
        "        Var_1 = variaveis_req[i],",
        "        Var_2 = variaveis_req[j],",
        "        n = nrow(mat_num),",
        "        Coef_r = round(unname(teste_c$estimate), 4),",
        "        IC_Inf = ic_inf,",
        "        IC_Sup = ic_sup,",
        "        p_valor = round(teste_c$p.value, 6),",
        "        Significancia = sig_txt,",
        "        row.names = NULL",
        "      )",
        "      idx_par <- idx_par + 1",
        "    }",
        "  }",
        "}",
        "",
        "matriz_correlacao <- round(mat_cor, 4)",
        "matriz_pvalor <- round(mat_p, 6)",
        "tabela_pares_correlacao <- do.call(rbind, pares_cor)",
        "tabela_pares_correlacao$p_adj_holm <- round(p.adjust(tabela_pares_correlacao$p_valor, method = 'holm'), 6)",
        "",
        txt_idioma(config, "# [04.2] Resultados no console ----", "# [04.2] Console results ----", "# [04.2] Resultados en consola ----", "# [04.2] Konsolenausgabe ----"),
        'cat("\\n==============================================\\n")',
        f'cat("{txt_idioma(config, f"MATRIZ DE CORRELACAO ({nome_metodo.upper()})", f"CORRELATION MATRIX ({nome_metodo.upper()})", f"MATRIZ DE CORRELACION ({nome_metodo.upper()})", f"KORRELATIONSMATRIX ({nome_metodo.upper()})")}", "| n =", nrow(mat_num), "| {txt_idioma(config, "alfa", "alpha", "alfa", "Alpha")} =", alfa, "\\n")',
        'cat("==============================================\\n")',
        f'cat("\\n{txt_idioma(config, f"Coeficientes ({nome_metodo}):", f"Coefficients ({nome_metodo}):", f"Coeficientes ({nome_metodo}):", f"Koeffizienten ({nome_metodo}):")}\\n")',
        "print(matriz_correlacao)",
        f'cat("\\n{txt_idioma(config, "Matriz de p-valores (nominais):", "P-value matrix (nominal):", "Matriz de valores p (nominales):", "p-Wert-Matrix (nominal):")}\\n")',
        "print(matriz_pvalor)",
        f'cat("\\n{txt_idioma(config, "Pares de Correlacao e Significancia:", "Correlation Pairs and Significance:", "Pares de Correlacion y Significancia:", "Korrelationspaare und Signifikanz:")}\\n")',
        "print(tabela_pares_correlacao, row.names = FALSE)",
        "",

        #========= 5. GRÁFICO CORRELOGRAMA (GGPLOT2) ==============
        txt_idioma(config, "# [05] GRAFICO CORRELOGRAMA (GGPLOT2) -----------------------------------------", "# [05] CORRELOGRAM PLOT (GGPLOT2) ---------------------------------------------", "# [05] GRAFICO CORRELOGRAMA (GGPLOT2) -----------------------------------------", "# [05] KORRELOGRAMM-PLOT (GGPLOT2) --------------------------------------------"),
        "grid_cor <- expand.grid(Var1 = factor(variaveis_req, levels = variaveis_req), Var2 = factor(variaveis_req, levels = rev(variaveis_req)))",
        "grid_cor$r <- mapply(function(a, b) mat_cor[as.character(a), as.character(b)], grid_cor$Var1, grid_cor$Var2)",
        "grid_cor$p <- mapply(function(a, b) mat_p[as.character(a), as.character(b)], grid_cor$Var1, grid_cor$Var2)",
        "r_exib <- ifelse(abs(grid_cor$r) < 0.005, 0, grid_cor$r)",
        "grid_cor$rotulo <- ifelse(",
        "  as.character(grid_cor$Var1) == as.character(grid_cor$Var2),",
        '  "1.00",',
        '  paste0(sprintf("%.2f", r_exib), ifelse(grid_cor$p <= alfa, "*", ""))',
        ")",
        "",
        "cor_alta <- paleta_base[1]",
        'cor_baixa <- ifelse(length(paleta_base) >= 3, paleta_base[3], "#3B6998")',
        "grafico_correlacao <- ggplot(grid_cor, aes(x = Var1, y = Var2, fill = r)) +",
        '  geom_tile(color = "#FFFFFF", linewidth = 0.8) +',
        *camada_rot_cor,
        '  scale_fill_gradient2(low = cor_baixa, mid = "#F7F3EB", high = cor_alta, midpoint = 0, limits = c(-1, 1), name = "r") +',
        f'  labs(title = {expr_titulo}, subtitle = paste0("{txt_idioma(config, "Metodo", "Method", "Metodo", "Methode")}: {nome_metodo} | n = ", nrow(mat_num), " | * p <= ", alfa), x = {expr_x_cor}, y = {expr_y_cor})',
        "grafico_correlacao <- aplicar_tema_easyr(grafico_correlacao, tem_legenda = TRUE, girar_eixo_x = TRUE, negrito_eixos = TRUE)",
        "",
        "print(grafico_correlacao)",
        f'salvar_grafico_easyr(grafico_correlacao, "{txt_idioma(config, "Correlograma", "Correlogram", "Correlograma", "Korrelogramm")}")',
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Correlacao", "Correlation", "Correlacion", "Korrelation"),
            [
                ("Matriz_r", "matriz_correlacao"),
                ("Matriz_p", "matriz_pvalor"),
                ("Pares", "tabela_pares_correlacao"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"