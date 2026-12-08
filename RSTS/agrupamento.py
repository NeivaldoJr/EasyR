#========= 1. IMPORTAÇÕES ==============
from RSTS.base import (
    escapar_texto_r,
    formatar_par_limites_r,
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
def gerar_script_agrupamento(config: dict) -> str:
    caminho = config.get("caminho_arquivo", "")
    aba = config.get("aba", "")
    fatores = config.get("fatores", {})
    grupo = (
        fatores.get("tratamento")
        or fatores.get("grupo")
        or fatores.get("identificador")
        or ""
    )

    modo_entidade = str(config.get("modo_entidade", "amostras")).strip().lower()
    if modo_entidade not in ("amostras", "variaveis", "ambos"):
        modo_entidade = "amostras"

    metodo_agrup = str(config.get("metodo_agrupamento", "ward.D2")).strip()
    if metodo_agrup not in ("ward.D2", "ward.D", "average", "complete", "single", "mcquitty"):
        metodo_agrup = "ward.D2"

    metrica_dist = str(config.get("metrica_distancia", "euclidean")).strip().lower()
    if metrica_dist not in ("euclidean", "cor_pearson", "cor_spearman", "manhattan", "canberra"):
        metrica_dist = "euclidean"

    padronizar = str(config.get("padronizar_cluster", "zscore")).strip().lower()
    if padronizar not in ("zscore", "nenhuma"):
        padronizar = "zscore"

    k_clusters_cfg = str(config.get("k_clusters", "auto")).strip().lower()

    respostas = config.get("respostas", [])
    cores = config.get("cores_graficos", [])
    cfg_graf = obter_config_grafico(config)
    bruto_graf = config.get("grafico_config") if isinstance(config.get("grafico_config"), dict) else {}

    orientacao = str(bruto_graf.get("orientacao_dendro", "vertical")).strip().lower()
    if orientacao not in ("vertical", "vertical_espelhado", "horizontal", "horizontal_espelhado"):
        orientacao = "vertical"

    mostrar_corte = bool(bruto_graf.get("mostrar_corte_dendro", True))
    colorir_ramos = bool(bruto_graf.get("colorir_ramos_dendro", True))

    if len(respostas) < 2:
        raise ValueError("Selecione pelo menos 2 variáveis numéricas para o agrupamento hierárquico.")

    pacotes = ["ggplot2", "cluster", *pacotes_leitura_dados(caminho, aba), *pacotes_exportacao_tabelas(config)]

    grupo_esc = escapar_texto_r(grupo)
    vetor_vars = formatar_vetor_texto_r(respostas)
    paleta_r = montar_paleta_r(cores)
    formas_r = montar_formas_r(cfg_graf["ponto_formas"])
    cor_txt = cfg_graf["cor_texto"]
    expr_titulo = montar_titulo_grafico_r(cfg_graf, "titulo_dendro")
    expr_x_den, expr_y_den = montar_rotulos_eixos_r(
        cfg_graf, "NULL", "rotulo_distancia_padrao"
    )

    eh_horizontal = orientacao.startswith("horizontal")
    eh_espelhado = orientacao.endswith("espelhado")

    #========= 3. PREPARAÇÃO DA MATRIZ (MODO-Q AMOSTRAS VS MODO-R VARIÁVEIS) ==============
    if grupo:
        bloco_leitura_entidades = [
            f'col_grupo <- resolver_coluna_easyr(dados, "{grupo_esc}")',
            "dados$Grupo_Agrup <- fator_ordenado_easyr(dados[[col_grupo]])",
            "dados_validos <- dados[complete.cases(dados[, variaveis_cols, drop = FALSE]) & !is.na(dados$Grupo_Agrup), , drop = FALSE]",
            "medias_grupo <- aggregate(dados_validos[, variaveis_cols, drop = FALSE], by = list(Grupo = dados_validos$Grupo_Agrup), FUN = mean, na.rm = TRUE)",
            "rownames(medias_grupo) <- as.character(medias_grupo$Grupo)",
            "matriz_base <- as.matrix(medias_grupo[, variaveis_cols, drop = FALSE])",
            "colnames(matriz_base) <- variaveis_req",
            "nome_alvo_txt <- col_grupo",
        ]
    else:
        bloco_leitura_entidades = [
            "dados_validos <- dados[complete.cases(dados[, variaveis_cols, drop = FALSE]), , drop = FALSE]",
            'rownames(dados_validos) <- paste0("Obs_", seq_len(nrow(dados_validos)))',
            "matriz_base <- as.matrix(dados_validos[, variaveis_cols, drop = FALSE])",
            "colnames(matriz_base) <- variaveis_req",
            f'nome_alvo_txt <- "{txt_idioma(config, "Amostras", "Samples", "Muestras", "Proben")}"',
        ]

    bloco_limpeza_const = [
        "sds_base <- apply(matriz_base, 2, sd, na.rm = TRUE)",
        "var_zero <- is.na(sds_base) | sds_base <= 1e-12",
        "if (any(var_zero)) {",
        f'  warning(paste("{txt_idioma(config, "Variaveis com variancia zero removidas do agrupamento:", "Zero-variance variables removed from clustering:", "Variables con varianza cero eliminadas del agrupamiento:", "Variablen ohne Varianz aus Clustering entfernt:")}", paste(variaveis_req[var_zero], collapse = ", ")))',
        "  matriz_base <- matriz_base[, !var_zero, drop = FALSE]",
        "  variaveis_req <- variaveis_req[!var_zero]",
        "}",
        "if (ncol(matriz_base) < 2) {",
        f'  stop("{txt_idioma(config, "Sao necessarias pelo menos 2 variaveis com variancia nao nula para o agrupamento.", "At least 2 variables with non-zero variance are required for clustering.", "Se requieren al menos 2 variables con varianza distinta de cero.", "Mindestens 2 Variablen mit Varianz > 0 erforderlich.")}")',
        "}",
    ]

    if padronizar == "zscore":
        bloco_escala = [
            *bloco_limpeza_const,
            "matriz_padronizada <- scale(matriz_base)",
            f'info_escala <- "{txt_idioma(config, "Padronizada (Z-score)", "Standardized (Z-score)", "Estandarizada (Z-score)", "Standardisiert (Z-Score)")}"',
        ]
    else:
        bloco_escala = [
            *(bloco_limpeza_const if metrica_dist in ("cor_pearson", "cor_spearman") else []),
            "matriz_padronizada <- matriz_base",
            f'info_escala <- "{txt_idioma(config, "Dados Brutos", "Raw Data", "Datos Brutos", "Rohdaten")}"',
        ]

    if metrica_dist == "cor_pearson":
        bloco_dist = [
            '  cor_mat <- cor(t(matriz_cluster), method = "pearson")',
            "  dist_mat <- as.dist(1 - cor_mat)",
            f'  rotulo_distancia_padrao <- "{txt_idioma(config, "Distancia", "Distance", "Distancia", "Distanz")} (1 - r Pearson | {metodo_agrup})"',
        ]
    elif metrica_dist == "cor_spearman":
        bloco_dist = [
            '  cor_mat <- cor(t(matriz_cluster), method = "spearman")',
            "  dist_mat <- as.dist(1 - cor_mat)",
            f'  rotulo_distancia_padrao <- "{txt_idioma(config, "Distancia", "Distance", "Distancia", "Distanz")} (1 - rho Spearman | {metodo_agrup})"',
        ]
    else:
        nome_dist_lbl = {
            "euclidean": txt_idioma(config, "Distancia Euclidiana", "Euclidean Distance", "Distancia Euclidiana", "Euklidische Distanz"),
            "manhattan": txt_idioma(config, "Distancia Manhattan", "Manhattan Distance", "Distancia Manhattan", "Manhattan-Distanz"),
            "canberra": txt_idioma(config, "Distancia Canberra", "Canberra Distance", "Distancia Canberra", "Canberra-Distanz"),
        }.get(metrica_dist, txt_idioma(config, "Distancia", "Distance", "Distancia", "Distanz"))
        bloco_dist = [
            f'  dist_mat <- dist(matriz_cluster, method = "{metrica_dist}")',
            f'  rotulo_distancia_padrao <- "{nome_dist_lbl} ({metodo_agrup})"',
        ]

    if k_clusters_cfg == "auto":
        bloco_k = [
            "  n_unid <- nrow(matriz_cluster)",
            "  k_max_test <- min(6, n_unid - 1)",
            "  if (k_max_test >= 2) {",
            '    if ("cluster" %in% rownames(installed.packages()) && n_unid >= 4) {',
            "      sil_medias <- sapply(2:k_max_test, function(k_cand) {",
            "        cl_cand <- cutree(hc, k = k_cand)",
            "        mean(cluster::silhouette(cl_cand, dist_mat)[, 3])",
            "      })",
            "      k_grupos <- (2:k_max_test)[which.max(sil_medias)]",
            "    } else {",
            "      alt_desc <- sort(hc$height, decreasing = TRUE)",
            "      n_cand <- min(length(alt_desc) - 1, k_max_test - 1)",
            "      if (n_cand >= 1) {",
            "        saltos <- diff(-alt_desc[seq_len(n_cand + 1)])",
            "        k_grupos <- which.max(saltos) + 1",
            "      } else {",
            "        k_grupos <- 2",
            "      }",
            "    }",
            "  } else {",
            "    k_grupos <- 2",
            "  }",
        ]
    else:
        try:
            k_val = max(2, int(k_clusters_cfg))
        except ValueError:
            k_val = 3
        bloco_k = [
            f"  k_grupos <- min({k_val}, nrow(matriz_cluster) - 1)",
        ]

    if colorir_ramos:
        bloco_segmentos_fn = [
            "  df_seg_grupo <- df_seg[!is.na(df_seg$cluster_seg), , drop = FALSE]",
            "  df_seg_topo <- df_seg[is.na(df_seg$cluster_seg), , drop = FALSE]",
            "  camada_segmentos <- list(",
            "    geom_segment(data = df_seg_grupo, aes(x = x, y = y, xend = xend, yend = yend, color = cluster_seg), linewidth = 0.85, show.legend = FALSE),",
            f'    geom_segment(data = df_seg_topo, aes(x = x, y = y, xend = xend, yend = yend), color = "{cor_txt}", linewidth = 0.75)',
            "  )",
        ]
    else:
        bloco_segmentos_fn = [
            "  camada_segmentos <- list(",
            f'    geom_segment(data = df_seg, aes(x = x, y = y, xend = xend, yend = yend), color = "{cor_txt}", linewidth = 0.75)',
            "  )",
        ]

    camada_corte = (
        ['    geom_hline(yintercept = altura_corte, linetype = "dashed", color = "#C84B31", linewidth = 0.7) +']
        if mostrar_corte
        else []
    )

    if cfg_graf["multi_rotulos"]:
        if eh_horizontal:
            camada_rot_den = [
                '    geom_text(data = df_folhas, aes(x = x, y = -y_offset_lbl, label = rotulo, color = cluster), hjust = 1, vjust = 0.5, fontface = "bold", size = 3.5, show.legend = FALSE) +'
            ]
        else:
            camada_rot_den = [
                '    geom_text(data = df_folhas, aes(x = x, y = -y_offset_lbl, label = rotulo, color = cluster), angle = 45, hjust = 1, fontface = "bold", size = 3.5, show.legend = FALSE) +'
            ]
        limite_inf_den = "-max(hc$height) * 0.28"
    else:
        camada_rot_den = []
        limite_inf_den = "-max(hc$height) * 0.05"

    xlim_den = formatar_par_limites_r(cfg_graf["x_min"], cfg_graf["x_max"])
    ylim_den = formatar_par_limites_r(cfg_graf["y_min"], cfg_graf["y_max"])
    camada_coord = [f"    coord_flip(xlim = {xlim_den}, ylim = {ylim_den}) +"] if eh_horizontal else []

    if expr_titulo == "NULL":
        expr_titulo_fn = "NULL"
    elif expr_titulo == "titulo_dendro":
        expr_titulo_fn = "titulo_padrao"
    elif modo_entidade == "ambos":
        expr_titulo_fn = f'paste0({expr_titulo}, " (", sufixo_arq, ")")'
    else:
        expr_titulo_fn = expr_titulo

    chamadas_execucao = []
    if modo_entidade in ("amostras", "ambos"):
        chamadas_execucao.append(
            f'executar_cluster_easyr(matriz_padronizada, paste0("{txt_idioma(config, "Dendrograma - ", "Dendrogram - ", "Dendrograma - ", "Dendrogramm - ")}", nome_alvo_txt, " ({metodo_agrup})"), "{txt_idioma(config, "Amostras", "Samples", "Muestras", "Proben")}", "{txt_idioma(config, "MODO-Q (AMOSTRAS)", "Q-MODE (SAMPLES)", "MODO-Q (MUESTRAS)", "Q-MODUS (PROBEN)")}", matriz_bruta = matriz_base)'
        )
    if modo_entidade in ("variaveis", "ambos"):
        chamadas_execucao.append(
            f'executar_cluster_easyr(t(matriz_padronizada), "{txt_idioma(config, "Dendrograma de Variaveis / Elementos", "Variables / Elements Dendrogram", "Dendrograma de Variables / Elementos", "Dendrogramm der Variablen / Elemente")} ({metodo_agrup})", "{txt_idioma(config, "Variaveis", "Variables", "Variables", "Variablen")}", "{txt_idioma(config, "MODO-R (VARIAVEIS)", "R-MODE (VARIABLES)", "MODO-R (VARIABLES)", "R-MODUS (VARIABLEN)")}", matriz_bruta = NULL)'
        )

    #========= 4. MONTAGEM DO SCRIPT R ==============
    linhas = [
        "# ==============================================================================",
        txt_idioma(
            config,
            "# EASYR | ANALISE: AGRUPAMENTO HIERARQUICO (CLUSTER ANALYSIS / DENDROGRAMA)",
            "# EASYR | ANALYSIS: HIERARCHICAL CLUSTERING (CLUSTER ANALYSIS / DENDROGRAM)",
            "# EASYR | ANALISIS: AGRUPAMIENTO JERARQUICO (CLUSTER / DENDROGRAMA)",
            "# EASYR | ANALYSE: HIERARCHISCHES CLUSTERING (DENDROGRAMM)",
        ),
        "# ==============================================================================",
        "",
        txt_idioma(config, "# [01] PACOTES E BIBLIOTECAS --------------------------------------------------", "# [01] PACKAGES AND LIBRARIES --------------------------------------------------", "# [01] PAQUETES Y BIBLIOTECAS -------------------------------------------------", "# [01] PAKETE UND BIBLIOTHEKEN ------------------------------------------------"),
        *montar_cabecalho_pacotes(pacotes, config),
        "",
        txt_idioma(config, "# [02] IMPORTACAO DA PLANILHA E PREPARO DA MATRIZ -----------------------------", "# [02] DATA IMPORT AND MATRIX PREPARATION -------------------------------------", "# [02] IMPORTACION DE DATOS Y PREPARACION DE MATRIZ ---------------------------", "# [02] DATENIMPORT UND MATRIXVORBEREITUNG -------------------------------------"),
        *montar_leitura_dados(caminho, aba, config),
        f"variaveis_req <- c({vetor_vars})",
        "variaveis_cols <- sapply(variaveis_req, function(v) resolver_coluna_easyr(dados, v))",
        "",
        "for (col_y in variaveis_cols) {",
        "  dados[[col_y]] <- converter_numerico_easyr(dados[[col_y]], col_y)",
        "}",
        "",
        *bloco_leitura_entidades,
        *bloco_escala,
        "",
        txt_idioma(config, "# [03] CORES, TEMA VISUAL E PASTA DE EXPORTACAO -------------------------------", "# [03] COLORS, VISUAL THEME AND EXPORT FOLDER ---------------------------------", "# [03] COLORES, TEMA VISUAL Y CARPETA DE EXPORTACION --------------------------", "# [03] FARBEN, VISUELLES THEMA UND EXPORTORDNER -------------------------------"),
        f"paleta_base <- {paleta_r}",
        f"formas_base <- {formas_r}",
        txt_idioma(config, "# --- Tema, fontes e eixos (ggplot2) ---", "# --- Theme, fonts and axes (ggplot2) ---", "# --- Tema, fuentes y ejes (ggplot2) ---", "# --- Thema, Schriften und Achsen (ggplot2) ---"),
        *montar_helpers_grafico_r(config),
        "",
        txt_idioma(config, "# --- Pasta de saida dos graficos ---", "# --- Plot output folder ---", "# --- Carpeta de salida de graficos ---", "# --- Ausgabeordner fuer Plots ---"),
        *montar_bloco_salvar_grafico(config, txt_idioma(config, "Agrupamento", "Clustering", "Agrupamiento", "Clustering")),
        "",
        "resultados_agrupamento <- list()",
        "perfis_agrupamento <- list()",
        "fusoes_agrupamento <- list()",
        "graficos_agrupamento <- list()",
        "",
        txt_idioma(config, "# [04] FUNCAO DE AGRUPAMENTO HIERARQUICO E DENDROGRAMA ------------------------", "# [04] HIERARCHICAL CLUSTERING AND DENDROGRAM FUNCTION ------------------------", "# [04] FUNCION DE AGRUPAMIENTO JERARQUICO Y DENDROGRAMA -----------------------", "# [04] FUNKTION FUER HIERARCHISCHES CLUSTERING UND DENDROGRAMM ----------------"),
        "executar_cluster_easyr <- function(matriz_cluster, titulo_padrao, sufixo_arq, rotulo_modo, matriz_bruta = NULL) {",
        txt_idioma(config, "  # [04.1] Matriz de distancias e ligacao hierarquica ----", "  # [04.1] Distance matrix and hierarchical linkage ----", "  # [04.1] Matriz de distancias y enlace jerarquico ----", "  # [04.1] Distanzmatrix und hierarchische Kopplung ----"),
        f'  if (nrow(matriz_cluster) < 3) stop(paste("{txt_idioma(config, "Sao necessarias pelo menos 3 unidades/variaveis para o dendrograma em", "At least 3 units/variables are required for the dendrogram in", "Se requieren al menos 3 unidades/variables para el dendrograma en", "Mindestens 3 Einheiten/Variablen fuer das Dendrogramm erforderlich in")}", rotulo_modo))',
        *bloco_dist,
        f'  if (any(!is.finite(dist_mat))) stop("{txt_idioma(config, "Matriz de distancias contem valores invalidos (NA/Inf). Verifique variaveis constantes ou pares identicos.", "Distance matrix contains invalid values (NA/Inf). Check constant variables or identical pairs.", "La matriz de distancias contiene valores invalidos (NA/Inf).", "Distanzmatrix enthaelt ungueltige Werte (NA/Inf).")}")',
        f'  hc <- hclust(dist_mat, method = "{metodo_agrup}")',
        "  ccc_valor <- round(cor(dist_mat, cophenetic(hc)), 4)",
        *bloco_k,
        "  clusters_cut <- cutree(hc, k = k_grupos)",
        "",
        "  alturas_ord <- sort(hc$height, decreasing = TRUE)",
        "  altura_corte <- if (k_grupos >= 2 && k_grupos <= length(alturas_ord)) {",
        "    mean(c(alturas_ord[k_grupos - 1], alturas_ord[k_grupos]))",
        "  } else {",
        "    max(hc$height) * 0.5",
        "  }",
        "",
        "  tabela_agrupamento <- data.frame(",
        "    Unidade = names(clusters_cut),",
        "    Cluster = as.integer(clusters_cut),",
        "    row.names = NULL",
        "  )",
        "  tabela_agrupamento <- tabela_agrupamento[order(tabela_agrupamento$Cluster, tabela_agrupamento$Unidade), ]",
        "",
        "  historico_fusao <- data.frame(",
        "    Etapa = seq_along(hc$height),",
        "    No_Esq = hc$merge[, 1],",
        "    No_Dir = hc$merge[, 2],",
        "    Distancia_Fusao = round(hc$height, 4)",
        "  )",
        "",
        "  resultados_agrupamento[[sufixo_arq]] <<- tabela_agrupamento",
        "  fusoes_agrupamento[[sufixo_arq]] <<- historico_fusao",
        "",
        txt_idioma(config, "  # [04.2] Resultados e perfil medio dos clusters no console ----", "  # [04.2] Console results and cluster mean profile ----", "  # [04.2] Resultados y perfil medio de clusters en consola ----", "  # [04.2] Konsolenausgabe und Cluster-Mittelwertprofil ----"),
        '  cat("\\n==============================================================\\n")',
        f'  cat("{txt_idioma(config, "AGRUPAMENTO HIERARQUICO |", "HIERARCHICAL CLUSTERING |", "AGRUPAMIENTO JERARQUICO |", "HIERARCHISCHES CLUSTERING |")}", rotulo_modo, "| {txt_idioma(config, "Ligacao:", "Linkage:", "Enlace:", "Kopplung:")}", "{metodo_agrup}", "\\n")',
        f'  cat("{txt_idioma(config, "Metrica:", "Metric:", "Metrica:", "Metrik:")}", "{metrica_dist}", "| {txt_idioma(config, "Escala:", "Scaling:", "Escala:", "Skalierung:")}", info_escala, "| {txt_idioma(config, "Itens:", "Items:", "Elementos:", "Elemente:")}", nrow(matriz_cluster), "\\n")',
        f'  cat("{txt_idioma(config, "Coeficiente de Correlacao Cofenetica (CCC) =", "Cophenetic Correlation Coefficient (CCC) =", "Coeficiente de Correlacion Cofenetica (CCC) =", "Kophenetischer Korrelationskoeffizient (CCC) =")}", ccc_valor, "\\n")',
        f'  cat("{txt_idioma(config, "Altura de Corte (k =", "Cut Height (k =", "Altura de Corte (k =", "Schnitthoehe (k =")}", k_grupos, "{txt_idioma(config, "grupos) =", "clusters) =", "grupos) =", "Cluster) =")}", round(altura_corte, 4), "\\n")',
        '  cat("==============================================================\\n")',
        f'  cat("\\n{txt_idioma(config, "1. Classificacao por Grupos (cutree):", "1. Cluster Assignment (cutree):", "1. Clasificacion por Grupos (cutree):", "1. Clusterzuordnung (cutree):")}\\n")',
        "  print(tabela_agrupamento, row.names = FALSE)",
        "  if (!is.null(matriz_bruta)) {",
        "    tab_perfil <- aggregate(as.data.frame(matriz_bruta), by = list(Cluster = as.integer(clusters_cut)), FUN = mean, na.rm = TRUE)",
        "    tab_perfil[, -1] <- round(tab_perfil[, -1, drop = FALSE], 4)",
        "    perfis_agrupamento[[sufixo_arq]] <<- tab_perfil",
        f'    cat("\\n{txt_idioma(config, "2. Perfil Medio das Variaveis por Cluster (Escala Original):", "2. Cluster Mean Profile (Original Scale):", "2. Perfil Medio por Cluster (Escala Original):", "2. Cluster-Mittelwertprofil (Originalskala):")}\\n")',
        "    print(tab_perfil, row.names = FALSE)",
        f'    cat("\\n{txt_idioma(config, "3. Historico de Fusao dos Nos (Agglomeration Schedule):", "3. Agglomeration Schedule:", "3. Historial de Fusion (Agglomeration Schedule):", "3. Agglomerationsverlauf:")}\\n")',
        "  } else {",
        f'    cat("\\n{txt_idioma(config, "2. Historico de Fusao dos Nos (Agglomeration Schedule):", "2. Agglomeration Schedule:", "2. Historial de Fusion (Agglomeration Schedule):", "2. Agglomerationsverlauf:")}\\n")',
        "  }",
        "  print(historico_fusao, row.names = FALSE)",
        "",
        txt_idioma(
            config,
            "  # [04.3] Coordenadas geometricas do dendrograma ----",
            "  # [04.3] Dendrogram geometric coordinates ----",
            "  # [04.3] Coordenadas geometricas del dendrograma ----",
            "  # [04.3] Geometrische Koordinaten des Dendrogramms ----",
        ),
        "  n_itens <- length(hc$order)",
        f"  ordem_visual <- {'rev(hc$order)' if eh_espelhado else 'hc$order'}",
        "  pos_x <- numeric(n_itens)",
        "  pos_x[ordem_visual] <- seq_len(n_itens)",
        "",
        "  clust_folhas <- as.character(clusters_cut)",
        "  clust_nos <- rep(NA_character_, nrow(hc$merge))",
        "  alturas_nos <- numeric(nrow(hc$merge))",
        "  coord_x_nos <- numeric(nrow(hc$merge))",
        "  seg_list <- list()",
        "",
        "  for (m in seq_len(nrow(hc$merge))) {",
        "    esq <- hc$merge[m, 1]",
        "    dir <- hc$merge[m, 2]",
        "    x1 <- ifelse(esq < 0, pos_x[-esq], coord_x_nos[esq])",
        "    y1 <- ifelse(esq < 0, 0, alturas_nos[esq])",
        "    c1 <- ifelse(esq < 0, clust_folhas[-esq], clust_nos[esq])",
        "    x2 <- ifelse(dir < 0, pos_x[-dir], coord_x_nos[dir])",
        "    y2 <- ifelse(dir < 0, 0, alturas_nos[dir])",
        "    c2 <- ifelse(dir < 0, clust_folhas[-dir], clust_nos[dir])",
        "    ym <- hc$height[m]",
        "    alturas_nos[m] <- ym",
        "    coord_x_nos[m] <- (x1 + x2) / 2",
        "    c_topo <- if (!is.na(c1) && !is.na(c2) && c1 == c2) c1 else NA_character_",
        "    clust_nos[m] <- c_topo",
        "    seg_list[[m]] <- data.frame(",
        "      x = c(x1, x2, x1),",
        "      y = c(y1, y2, ym),",
        "      xend = c(x1, x2, x2),",
        "      yend = c(ym, ym, ym),",
        "      cluster_seg = c(c1, c2, c_topo),",
        "      stringsAsFactors = FALSE",
        "    )",
        "  }",
        "",
        "  df_seg <- do.call(rbind, seg_list)",
        "  df_folhas <- data.frame(",
        "    x = seq_len(n_itens),",
        "    rotulo = hc$labels[ordem_visual],",
        "    cluster = factor(clusters_cut[ordem_visual], levels = as.character(seq_len(k_grupos)))",
        "  )",
        "  cores_clust <- setNames(colorRampPalette(paleta_base)(k_grupos), as.character(seq_len(k_grupos)))",
        "  formas_clust <- setNames(rep(formas_base, length.out = k_grupos), as.character(seq_len(k_grupos)))",
        "  y_max_dendro <- max(hc$height) * 1.15",
        "  y_offset_lbl <- max(hc$height) * 0.04",
        *bloco_segmentos_fn,
        "",
        txt_idioma(config, "  # [04.4] Construcao e salvamento do dendrograma (ggplot2) ----", "  # [04.4] Dendrogram construction and export (ggplot2) ----", "  # [04.4] Construccion y guardado del dendrograma (ggplot2) ----", "  # [04.4] Erstellung und Export des Dendrogramms (ggplot2) ----"),
        "  grafico_dendrograma <- ggplot() +",
        "    camada_segmentos +",
        *camada_corte,
        "    geom_point(data = df_folhas, aes(x = x, y = 0, color = cluster, shape = cluster), size = 3.2, stroke = 0.9) +",
        *camada_rot_den,
        f'    scale_color_manual(values = cores_clust, name = "{txt_idioma(config, "Grupo", "Cluster", "Grupo", "Cluster")}") +',
        f'    scale_shape_manual(values = formas_clust, name = "{txt_idioma(config, "Grupo", "Cluster", "Grupo", "Cluster")}") +',
        f"    scale_y_continuous(limits = c({limite_inf_den}, y_max_dendro)) +",
        *camada_coord,
        f'    labs(title = {expr_titulo_fn}, subtitle = paste0("{txt_idioma(config, "Correlacao Cofenetica (CCC) = ", "Cophenetic Correlation (CCC) = ", "Correlacion Cofenetica (CCC) = ", "Kophenetische Korrelation (CCC) = ")}", ccc_valor, "{txt_idioma(config, " | Grupos (k) = ", " | Clusters (k) = ", " | Grupos (k) = ", " | Cluster (k) = ")}", k_grupos), x = {expr_x_den}, y = {expr_y_den})',
        f"  grafico_dendrograma <- aplicar_tema_easyr(grafico_dendrograma, tem_legenda = TRUE, girar_eixo_x = FALSE, mostrar_eixo_x = {'TRUE' if eh_horizontal else 'FALSE'}, aplicar_limites = {'FALSE' if eh_horizontal else 'TRUE'})",
        "",
        "  graficos_agrupamento[[sufixo_arq]] <<- grafico_dendrograma",
        "  print(grafico_dendrograma)",
        "  salvar_grafico_easyr(grafico_dendrograma, sufixo_arq)",
        "}",
        "",
        txt_idioma(config, "# [05] EXECUCAO DAS DIMENSOES SELECIONADAS ------------------------------------", "# [05] SELECTED DIMENSIONS EXECUTION ------------------------------------------", "# [05] EJECUCION DE DIMENSIONES SELECCIONADAS ---------------------------------", "# [05] AUSFUEHRUNG DER GEWAEHLTEN DIMENSIONEN ---------------------------------"),
        *chamadas_execucao,
        "if (length(resultados_agrupamento) > 0) {",
        "  tabela_final_agrupamento <- do.call(rbind, lapply(names(resultados_agrupamento), function(nm) cbind(Modo = nm, resultados_agrupamento[[nm]])))",
        "  rownames(tabela_final_agrupamento) <- NULL",
        "}",
        "if (length(fusoes_agrupamento) > 0) {",
        "  tabela_final_fusoes <- do.call(rbind, lapply(names(fusoes_agrupamento), function(nm) cbind(Modo = nm, fusoes_agrupamento[[nm]])))",
        "  rownames(tabela_final_fusoes) <- NULL",
        "}",
        *montar_bloco_exportar_tabelas(
            config,
            txt_idioma(config, "Agrupamento", "Clustering", "Agrupamiento", "Clustering"),
            [
                ("Clusters", "tabela_final_agrupamento"),
                ("Historico_Fusao", "tabela_final_fusoes"),
            ],
        ),
        *montar_bloco_citacoes(pacotes, config),
    ]
    return "\n".join(linhas) + "\n"