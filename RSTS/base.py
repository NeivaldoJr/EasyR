#========= 1. IMPORTAÇÕES ==============
import math
import os
import re

_RE_COR_HEX = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
_RE_COR_HEX_6 = re.compile(r"^#(?:[0-9A-Fa-f]{3}|[0-9A-Fa-f]{6})$")


def validar_alfa(valor, padrao: float = 0.05) -> float:
    if valor is None:
        return padrao
    if isinstance(valor, bool):
        raise ValueError("Nível de significância (alfa) inválido.")
    try:
        num = float(str(valor).strip().replace(",", "."))
    except (TypeError, ValueError) as exc:
        raise ValueError("Nível de significância (alfa) inválido.") from exc
    if not math.isfinite(num) or num <= 0 or num > 0.5:
        raise ValueError("Nível de significância (alfa) deve estar entre 0 e 0.5.")
    return round(num, 6)


#========= 2. GERENCIAMENTO DE PACOTES E IDIOMA ==============
def obter_idioma_config(config: dict | None) -> str:
    if not isinstance(config, dict):
        return "pt"
    idioma = str(config.get("idioma", "pt")).strip().lower()
    return idioma if idioma in ("pt", "en", "es", "de") else "pt"


def eh_ingles(config: dict | None) -> bool:
    return obter_idioma_config(config) == "en"


def txt_idioma(
    config: dict | None,
    pt: str,
    en: str,
    es: str | None = None,
    de: str | None = None,
) -> str:
    idioma = obter_idioma_config(config)
    if idioma == "en":
        return en
    if idioma == "es":
        return es if es is not None else en
    if idioma == "de":
        return de if de is not None else en
    return pt


def pacotes_leitura_dados(caminho: str, aba: str = "") -> list[str]:
    ext = os.path.splitext(str(caminho or "").strip())[1].lower()
    if ext == ".ods":
        return ["readODS"]
    if aba or ext in (".xlsx", ".xls"):
        return ["readxl"]
    return []


def pacotes_exportacao_tabelas(config: dict | None) -> list[str]:
    if not isinstance(config, dict):
        return []
    cfg = obter_config_grafico(config)
    return ["writexl"] if cfg.get("exportar_tabelas") == "xlsx" else []


def formatar_vetor_texto_r(itens: list[str]) -> str:
    return ", ".join(f'"{escapar_texto_r(item)}"' for item in itens)


def montar_cabecalho_pacotes(pacotes: list[str], config: dict | None = None) -> list[str]:
    itens = ", ".join(f'"{p}"' for p in pacotes)
    aviso_pkg = txt_idioma(
        config,
        "# Nota: Pacotes ausentes serao instalados automaticamente via CRAN na biblioteca do usuario.",
        "# Note: Missing packages will be installed automatically from CRAN into your user library.",
        "# Nota: Los paquetes faltantes se instalaran automaticamente desde CRAN en la biblioteca del usuario.",
        "# Hinweis: Fehlende Pakete werden automatisch ueber CRAN in der Benutzerbibliothek installiert.",
    )
    return [
        aviso_pkg,
        'lib_usuario <- Sys.getenv("R_LIBS_USER")',
        'if (nzchar(lib_usuario) && !dir.exists(lib_usuario)) {',
        "  try(dir.create(lib_usuario, recursive = TRUE, showWarnings = FALSE), silent = TRUE)",
        "}",
        'if (nzchar(lib_usuario) && dir.exists(lib_usuario)) {',
        "  .libPaths(unique(c(lib_usuario, .libPaths())))",
        "}",
        f"pacotes <- c({itens})",
        "instalar <- pacotes[!(pacotes %in% rownames(installed.packages()))]",
        "if (length(instalar) > 0) {",
        '  install.packages(instalar, repos = "https://cloud.r-project.org")',
        "}",
        "invisible(lapply(pacotes, library, character.only = TRUE))",
    ]


#========= 3. LEITURA DE PLANILHA E RESOLUÇÃO DE COLUNAS ==============
def montar_leitura_dados(caminho: str, aba: str, config: dict | None = None) -> list[str]:
    caminho_esc = escapar_texto_r(caminho.replace("\\", "/"))
    aba_esc = escapar_texto_r(aba)
    ext = os.path.splitext(str(caminho or "").strip())[1].lower()
    msg_col_nao_enc = txt_idioma(
        config,
        "Coluna nao encontrada: '",
        "Column not found: '",
        "Columna no encontrada: '",
        "Spalte nicht gefunden: '",
    )
    msg_disp = txt_idioma(
        config,
        "'. Disponiveis: ",
        "'. Available: ",
        "'. Disponibles: ",
        "'. Verfuegbar: ",
    )
    linhas = []
    if ext == ".ods":
        if aba:
            linhas.append(
                f'dados <- as.data.frame(read_ods("{caminho_esc}", sheet = "{aba_esc}"))'
            )
        else:
            linhas.append(
                f'dados <- as.data.frame(read_ods("{caminho_esc}", sheet = 1))'
            )
    elif aba or ext in (".xlsx", ".xls"):
        if aba:
            linhas.append(
                f'dados <- as.data.frame(read_excel("{caminho_esc}", sheet = "{aba_esc}", .name_repair = "minimal"))'
            )
        else:
            linhas.append(
                f'dados <- as.data.frame(read_excel("{caminho_esc}", sheet = 1, .name_repair = "minimal"))'
            )
    else:
        linhas.extend([
            f'linhas_amostra_csv <- tryCatch(readLines("{caminho_esc}", n = 5, warn = FALSE, encoding = "UTF-8"), error = function(e) character(0))',
            'enc_csv <- if (length(linhas_amostra_csv) > 0 && all(!is.na(iconv(linhas_amostra_csv, from = "UTF-8", to = "UTF-8")))) "UTF-8" else "latin1"',
            f'linhas_amostra_csv <- tryCatch(readLines("{caminho_esc}", n = 5, warn = FALSE, encoding = enc_csv), error = function(e) character(0))',
            "linhas_amostra_csv <- trimws(linhas_amostra_csv)",
            "linhas_amostra_csv <- linhas_amostra_csv[nzchar(linhas_amostra_csv)]",
            'primeira_linha <- if (length(linhas_amostra_csv) > 0) sub("^\\ufeff", "", linhas_amostra_csv[1]) else ""',
            "skip_csv <- 0L",
            'if (nchar(primeira_linha) >= 5 && tolower(substr(primeira_linha, 1, 4)) == "sep=") {',
            "  sep_csv <- substr(primeira_linha, 5, 5)",
            "  skip_csv <- 1L",
            "} else {",
            '  cont_sep <- c(";" = lengths(regmatches(primeira_linha, gregexpr(";", primeira_linha, fixed = TRUE))), "\\t" = lengths(regmatches(primeira_linha, gregexpr("\\t", primeira_linha, fixed = TRUE))), "," = lengths(regmatches(primeira_linha, gregexpr(",", primeira_linha, fixed = TRUE))))',
            '  sep_csv <- if (any(cont_sep > 0)) names(which.max(cont_sep)) else ";"',
            "}",
            'dec_csv <- ifelse(sep_csv == ";", ",", ".")',
            f'dados <- read.csv("{caminho_esc}", sep = sep_csv, dec = dec_csv, skip = skip_csv, fileEncoding = enc_csv, check.names = FALSE, stringsAsFactors = FALSE, na.strings = c("", "NA", "N/A", "na", "null", "NULL"))',
        ])

    msg_na_num = txt_idioma(
        config,
        "AVISO EasyR: Na coluna '%s', %d valor(es) nao numerico(s) (ex.: texto ou separador de milhar) foram convertidos em NA e ignorados.",
        "EasyR WARNING: In column '%s', %d non-numeric value(s) (e.g., text or thousand separators) were coerced to NA and skipped.",
        "AVISO EasyR: En la columna '%s', %d valor(es) no numerico(s) (p. ej., texto o separador de miles) se convirtieron en NA y se omitieron.",
        "EasyR WARNUNG: In Spalte '%s' wurden %d nicht-numerische Werte (z. B. Text oder Tausendertrennzeichen) in NA umgewandelt und ignoriert.",
    )

    linhas.extend([
        "dados <- as.data.frame(dados)",
        'names(dados) <- trimws(sub("^\\ufeff", "", names(dados)))',
        "resolver_coluna_easyr <- function(df, alvo) {",
        "  alvo <- trimws(alvo)",
        "  if (alvo %in% names(df)) return(alvo)",
        "  idx_ci <- which(tolower(trimws(names(df))) == tolower(alvo))",
        "  if (length(idx_ci) > 0) return(names(df)[idx_ci[1]])",
        "  idx_mn <- which(make.names(names(df)) == make.names(alvo))",
        "  if (length(idx_mn) > 0) return(names(df)[idx_mn[1]])",
        f'  stop(paste0("{msg_col_nao_enc}", alvo, "{msg_disp}", paste(names(df), collapse = ", ")))',
        "}",
        "converter_numerico_easyr <- function(x, nome_col = '') {",
        "  txt <- trimws(as.character(x))",
        '  vazio <- is.na(txt) | txt == "" | tolower(txt) %in% c("na", "n/a", "null", "nan")',
        '  num <- suppressWarnings(as.numeric(gsub(",", ".", txt)))',
        "  perdidos <- sum(!vazio & is.na(num))",
        "  if (perdidos > 0 && nzchar(nome_col)) {",
        f'    warning(sprintf("{msg_na_num}", nome_col, perdidos))',
        "  }",
        "  num",
        "}",
        "fator_ordenado_easyr <- function(x) {",
        "  txt <- trimws(as.character(x))",
        '  txt[txt == ""] <- NA_character_',
        "  niveis <- unique(txt[!is.na(txt)])",
        "  if (length(niveis) == 0) return(factor(txt))",
        '  nums <- suppressWarnings(as.numeric(gsub(",", ".", niveis)))',
        "  if (!any(is.na(nums))) {",
        "    niveis <- niveis[order(nums, niveis)]",
        "  } else {",
        '    chave_num <- suppressWarnings(as.numeric(gsub(",", ".", sub("^[^0-9.-]*(-?[0-9]+(?:[.,][0-9]+)?).*$", "\\\\1", niveis))))',
        "    if (!any(is.na(chave_num))) {",
        "      niveis <- niveis[order(chave_num, niveis)]",
        "    } else {",
        "      niveis <- sort(niveis)",
        "    }",
        "  }",
        "  factor(txt, levels = niveis)",
        "}",
    ])
    return linhas


#========= 4. FORMATAÇÃO DA PALETA, MARCADORES E CONFIGURAÇÃO GRÁFICA ==============
FORMAS_PONTO_VALIDAS = {16, 1, 17, 2, 15, 0, 18, 5, 4, 3}


def montar_paleta_r(cores: list[str]) -> str:
    cores_validas = [
        c.strip()
        for c in (cores or [])
        if isinstance(c, str) and _RE_COR_HEX.match(c.strip())
    ]
    if not cores_validas:
        cores_validas = ["#F2A33A", "#503C2C", "#2E7D6B", "#3B6998", "#C84B31"]
    itens = ", ".join(f'"{c}"' for c in cores_validas)
    return f"c({itens})"


def montar_formas_r(formas: list[int]) -> str:
    validas = []
    for f in (formas or []):
        try:
            val = int(f)
            if val in FORMAS_PONTO_VALIDAS and val not in validas:
                validas.append(val)
        except (TypeError, ValueError):
            continue
    if not validas:
        validas = [16]
    return f"c({', '.join(str(v) for v in validas)})"


def escapar_texto_r(texto: str) -> str:
    return (
        str(texto)
        .replace("\\", "\\\\")
        .replace('"', '\\"')
        .replace("\r", "")
        .replace("\n", "\\n")
    )


def _parse_limite_eixo(valor) -> float | None:
    if valor is None or isinstance(valor, bool):
        return None
    txt = str(valor).strip().replace(",", ".")
    if not txt:
        return None
    try:
        num = float(txt)
        return num if num == num and abs(num) != float("inf") else None
    except ValueError:
        return None


def _parse_passo_eixo(valor) -> float | None:
    """Converte o intervalo/passo dos ticks (0 ou vazio = None -> Automatico)."""
    num = _parse_limite_eixo(valor)
    if num is None or num <= 0:
        return None
    return num


def formatar_par_limites_r(v_min: float | None, v_max: float | None) -> str:
    if v_min is None and v_max is None:
        return "NULL"
    s_min = "NA" if v_min is None else f"{v_min:g}"
    s_max = "NA" if v_max is None else f"{v_max:g}"
    return f"c({s_min}, {s_max})"


def obter_config_grafico(config: dict) -> dict:
    bruto = config.get("grafico_config")
    if not isinstance(bruto, dict):
        bruto = {}

    tema = str(bruto.get("tema", "classic")).strip().lower()
    if tema not in ("classic", "bw", "minimal", "light"):
        tema = "classic"

    grid = str(bruto.get("grid", "none")).strip().lower()
    if grid not in ("none", "major_y", "major", "both"):
        grid = "none"

    fundo = str(bruto.get("fundo", "white")).strip().lower()
    if fundo not in ("white", "transparent"):
        fundo = "white"

    fonte_familia = str(bruto.get("fonte_familia", "sans")).strip().lower()
    if fonte_familia not in ("sans", "serif"):
        fonte_familia = "sans"

    try:
        fonte_tamanho = int(bruto.get("fonte_tamanho", 12))
    except (TypeError, ValueError):
        fonte_tamanho = 12
    fonte_tamanho = max(8, min(24, fonte_tamanho))

    cor_texto = str(bruto.get("cor_texto", "#000000")).strip()
    if not _RE_COR_HEX_6.match(cor_texto):
        cor_texto = "#000000"

    try:
        angulo_x = int(bruto.get("angulo_x", 0))
    except (TypeError, ValueError):
        angulo_x = 0
    if angulo_x not in (0, 45, 90):
        angulo_x = 0

    barra_erro = str(bruto.get("barra_erro", "se")).strip().lower()
    if barra_erro not in ("se", "sd", "ci", "none"):
        barra_erro = "se"

    try:
        ponto_forma = int(bruto.get("ponto_forma", 16))
    except (TypeError, ValueError):
        ponto_forma = 16
    if ponto_forma not in FORMAS_PONTO_VALIDAS:
        ponto_forma = 16

    formas_brutas = bruto.get("ponto_formas")
    ponto_formas = []
    if isinstance(formas_brutas, list):
        for item in formas_brutas:
            try:
                val = int(item)
                if val in FORMAS_PONTO_VALIDAS and val not in ponto_formas:
                    ponto_formas.append(val)
            except (TypeError, ValueError):
                continue
    if not ponto_formas:
        ponto_formas = [ponto_forma]
    else:
        ponto_forma = ponto_formas[0]

    ponto_cor_modo = str(bruto.get("ponto_cor_modo", "texto")).strip().lower()
    if ponto_cor_modo not in ("texto", "paleta", "destaque"):
        ponto_cor_modo = "texto"

    dunnett_label_ctrl = str(
        bruto.get("dunnett_label_ctrl") or bruto.get("rotulo_dunnett_controle") or "excel"
    ).strip().lower()
    if dunnett_label_ctrl not in ("excel", "controle", "vazio"):
        dunnett_label_ctrl = "excel"

    legenda = str(bruto.get("legenda", "top")).strip().lower()
    if legenda not in ("top", "bottom", "left", "right", "none"):
        legenda = "top"

    exportacao = str(bruto.get("exportacao", "300_png")).strip().lower()
    if exportacao not in ("300_png", "600_png", "600_tiff", "pdf"):
        exportacao = "300_png"

    exportar_tabelas = str(
        bruto.get("exportar_tabelas") or config.get("exportar_tabelas") or "none"
    ).strip().lower()
    if exportar_tabelas not in ("none", "xlsx", "csv"):
        exportar_tabelas = "none"

    pasta_graficos = str(
        bruto.get("pasta_graficos") or config.get("pasta_graficos") or "Graficos_EasyR"
    ).strip()
    if not pasta_graficos:
        pasta_graficos = "Graficos_EasyR"

    salvar_graficos = bruto.get("salvar_graficos")
    if salvar_graficos is None:
        salvar_graficos = config.get("salvar_graficos", True)

    sem_titulo = bool(bruto.get("sem_titulo", False))
    titulo_raw = "none" if sem_titulo else str(bruto.get("titulo_grafico", "")).strip()

    return {
        "tema": tema,
        "grid": grid,
        "fundo": fundo,
        "ancorar_zero": bool(bruto.get("ancorar_zero", True)),
        "fonte_familia": fonte_familia,
        "fonte_tamanho": fonte_tamanho,
        "cor_texto": cor_texto,
        "angulo_x": angulo_x,
        "barra_erro": barra_erro,
        "mostrar_letras": bool(bruto.get("mostrar_letras", True)),
        "mostrar_pontos": bool(bruto.get("mostrar_pontos", False)),
        "ponto_forma": ponto_forma,
        "ponto_formas": ponto_formas,
        "ponto_cor_modo": ponto_cor_modo,
        "dunnett_label_ctrl": dunnett_label_ctrl,
        "reg_equacao": bool(bruto.get("reg_equacao", True)),
        "reg_ic": bool(bruto.get("reg_ic", True)),
        "reg_linetype": bool(bruto.get("reg_linetype", True)),
        "multi_rotulos": bool(bruto.get("multi_rotulos", True)),
        "pca_elipse": bool(bruto.get("pca_elipse", True)),
        "legenda": legenda,
        "salvar_graficos": bool(salvar_graficos),
        "pasta_graficos": pasta_graficos,
        "exportacao": exportacao,
        "exportar_tabelas": exportar_tabelas,
        "titulo_grafico": titulo_raw,
        "rotulo_x": str(bruto.get("rotulo_x", "")).strip(),
        "rotulo_y": str(bruto.get("rotulo_y", "")).strip(),
        "x_min": _parse_limite_eixo(bruto.get("x_min")),
        "x_max": _parse_limite_eixo(bruto.get("x_max")),
        "y_min": _parse_limite_eixo(bruto.get("y_min")),
        "y_max": _parse_limite_eixo(bruto.get("y_max")),
        "passo_x": _parse_passo_eixo(
            bruto.get("passo_x") if "passo_x" in bruto else bruto.get("intervalo_x")
        ),
        "passo_y": _parse_passo_eixo(
            bruto.get("passo_y") if "passo_y" in bruto else bruto.get("intervalo_y")
        ),
    }


def montar_titulo_grafico_r(cfg_graf: dict, expr_padrao: str) -> str:
    titulo = cfg_graf.get("titulo_grafico", "").strip()
    if not titulo:
        return expr_padrao
    if titulo.lower() in ("none", "sem_titulo", "ocultar", "-"):
        return "NULL"
    return f'"{escapar_texto_r(titulo)}"'


def montar_rotulos_eixos_r(cfg_graf: dict, expr_x_padrao: str, expr_y_padrao: str) -> tuple[str, str]:
    rx = cfg_graf.get("rotulo_x", "").strip()
    ry = cfg_graf.get("rotulo_y", "").strip()
    expr_x = f'"{escapar_texto_r(rx)}"' if rx else expr_x_padrao
    expr_y = f'"{escapar_texto_r(ry)}"' if ry else expr_y_padrao
    return expr_x, expr_y


#========= 5. MOTOR DE ESTILO CIENTÍFICO GGPLOT2 ==============
def montar_helpers_grafico_r(config: dict) -> list[str]:
    cfg = obter_config_grafico(config)
    tema = cfg["tema"]
    grid = cfg["grid"]
    fundo = cfg["fundo"]
    familia = cfg["fonte_familia"]
    tam = cfg["fonte_tamanho"]
    cor_txt = cfg["cor_texto"]
    angulo_x = cfg["angulo_x"]
    legenda = cfg["legenda"]

    mapa_temas = {
        "classic": f'theme_classic(base_size = {tam}, base_family = "{familia}")',
        "bw": f'theme_bw(base_size = {tam}, base_family = "{familia}")',
        "minimal": f'theme_minimal(base_size = {tam}, base_family = "{familia}")',
        "light": f'theme_light(base_size = {tam}, base_family = "{familia}")',
    }
    chamada_tema = mapa_temas[tema]

    if grid == "none":
        linhas_grid = [
            "    panel.grid.major = element_blank(),",
            "    panel.grid.minor = element_blank(),",
        ]
    elif grid == "major_y":
        linhas_grid = [
            "    panel.grid.major.x = element_blank(),",
            '    panel.grid.major.y = element_line(color = "#D9D9D9", linewidth = 0.35),',
            "    panel.grid.minor = element_blank(),",
        ]
    elif grid == "major":
        linhas_grid = [
            '    panel.grid.major = element_line(color = "#D9D9D9", linewidth = 0.35),',
            "    panel.grid.minor = element_blank(),",
        ]
    else:
        linhas_grid = [
            '    panel.grid.major = element_line(color = "#D0D0D0", linewidth = 0.35),',
            '    panel.grid.minor = element_line(color = "#EAEAEA", linewidth = 0.2),',
        ]

    fill_bg = '"transparent"' if fundo == "transparent" else '"white"'
    borda_painel = (
        f'element_rect(fill = {fill_bg}, color = "{cor_txt}", linewidth = 0.5)'
        if tema in ("bw", "light")
        else f"element_rect(fill = {fill_bg}, color = NA)"
    )

    tam_tick = max(8, tam - 1)
    if angulo_x == 45:
        estilo_rotado = f'element_text(angle = 45, hjust = 1, vjust = 1, color = "{cor_txt}", size = {tam_tick})'
    elif angulo_x == 90:
        estilo_rotado = f'element_text(angle = 90, hjust = 1, vjust = 0.5, color = "{cor_txt}", size = {tam_tick})'
    else:
        estilo_rotado = f'element_text(angle = 0, hjust = 0.5, color = "{cor_txt}", size = {tam_tick})'

    estilo_reto = f'element_text(angle = 0, hjust = 0.5, color = "{cor_txt}", size = {tam_tick})'
    linha_ang_x = f"    axis.text.x = if (!mostrar_eixo_x) element_blank() else if (girar_eixo_x) {estilo_rotado} else {estilo_reto},"

    linha_eixo_x = (
        f'    axis.line.x = if (mostrar_eixo_x) element_line(color = "{cor_txt}", linewidth = 0.5) else element_blank(),'
        if tema == "classic"
        else "    axis.line.x = if (mostrar_eixo_x) element_line() else element_blank(),"
    )
    linha_ticks_x = (
        f'    axis.ticks.x = if (mostrar_eixo_x) element_line(color = "{cor_txt}", linewidth = 0.45) else element_blank(),'
    )

    xlim_r = formatar_par_limites_r(cfg["x_min"], cfg["x_max"])
    ylim_r = formatar_par_limites_r(cfg["y_min"], cfg["y_max"])
    passo_x_r = "NULL" if cfg["passo_x"] is None else f"{cfg['passo_x']:g}"
    passo_y_r = "NULL" if cfg["passo_y"] is None else f"{cfg['passo_y']:g}"

    msg_eixo_muitas = txt_idioma(
        config,
        "AVISO EasyR: O intervalo do eixo %s (%g) geraria %d marcas para a faixa atual (%.4g a %.4g) e deixaria os numeros sobrepostos. Lembre-se que o intervalo depende da unidade da variavel no grafico. Usando divisao automatica (0).",
        "EasyR WARNING: Axis %s step (%g) would generate %d ticks for the current range (%.4g to %.4g), causing overlapping labels. Remember that the step depends on the plotted variable unit. Falling back to automatic breaks (0).",
        "AVISO EasyR: El paso del eje %s (%g) generaria %d marcas para el rango actual (%.4g a %.4g) y superpondria los numeros. Recuerde que el paso depende de la unidad de la variable. Usando division automatica (0).",
        "EasyR WARNUNG: Die Schrittweite der Achse %s (%g) wuerde %d Marken fuer den Bereich (%.4g bis %.4g) erzeugen und Beschriftungen ueberlappen. Automatische Skalierung (0) wird verwendet.",
    )
    msg_eixo_maior = txt_idioma(
        config,
        "AVISO EasyR: O intervalo do eixo %s (%g) e maior que a faixa do grafico (%.4g a %.4g), pois depende da unidade da variavel. Usando divisao automatica (0).",
        "EasyR WARNING: Axis %s step (%g) is larger than the plot range (%.4g to %.4g), as it depends on the variable unit. Falling back to automatic breaks (0).",
        "AVISO EasyR: El paso del eje %s (%g) es mayor que el rango del grafico (%.4g a %.4g), ya que depende de la unidad de la variable. Usando division automatica (0).",
        "EasyR WARNUNG: Die Schrittweite der Achse %s (%g) ist groesser als der Wertebereich (%.4g bis %.4g). Automatische Skalierung (0) wird verwendet.",
    )
    msg_ymin_inv = txt_idioma(
        config,
        "AVISO EasyR: Limite minimo de Y >= maximo. Usando escala automatica.",
        "EasyR WARNING: Minimum Y limit >= maximum. Using automatic scale.",
        "AVISO EasyR: Limite minimo de Y >= maximo. Usando escala automatica.",
        "EasyR WARNUNG: Minimales Y-Limit >= Maximum. Automatische Skala wird verwendet.",
    )
    msg_ymax_corte = txt_idioma(
        config,
        "AVISO EasyR: O limite superior de Y (%g) e menor que o valor maximo dos dados/barras (%.4g). Parte do grafico foi cortada; deixe em branco (Automatico) para ajuste ideal.",
        "EasyR WARNING: Upper Y limit (%g) is below the data/bar maximum (%.4g). Part of the plot was clipped; leave blank (Auto) for optimal fit.",
        "AVISO EasyR: El limite superior de Y (%g) es menor que el maximo de los datos (%.4g). Parte del grafico fue recortada; deje en blanco (Automatico) para ajuste ideal.",
        "EasyR WARNUNG: Oberes Y-Limit (%g) liegt unter dem Datenmaximum (%.4g). Ein Teil des Plots wurde abgeschnitten; fuer optimale Anpassung leer lassen (Auto).",
    )
    msg_ymin_corte = txt_idioma(
        config,
        "AVISO EasyR: O limite inferior de Y (%g) e maior que o valor minimo dos dados (%.4g). Parte inferior foi cortada.",
        "EasyR WARNING: Lower Y limit (%g) is above the data minimum (%.4g). Lower part was clipped.",
        "AVISO EasyR: El limite inferior de Y (%g) es mayor que el minimo de los datos (%.4g). La parte inferior fue recortada.",
        "EasyR WARNUNG: Unteres Y-Limit (%g) liegt ueber dem Datenminimum (%.4g). Der untere Teil wurde abgeschnitten.",
    )
    msg_xmin_inv = txt_idioma(
        config,
        "AVISO EasyR: Limite minimo de X >= maximo. Usando escala automatica.",
        "EasyR WARNING: Minimum X limit >= maximum. Using automatic scale.",
        "AVISO EasyR: Limite minimo de X >= maximo. Usando escala automatica.",
        "EasyR WARNUNG: Minimales X-Limit >= Maximum. Automatische Skala wird verwendet.",
    )
    msg_xmax_corte = txt_idioma(
        config,
        "AVISO EasyR: O limite superior de X (%g) e menor que o maximo dos dados (%.4g). Parte do grafico foi cortada.",
        "EasyR WARNING: Upper X limit (%g) is below the data maximum (%.4g). Part of the plot was clipped.",
        "AVISO EasyR: El limite superior de X (%g) es menor que el maximo de los datos (%.4g). Parte del grafico fue recortada.",
        "EasyR WARNUNG: Oberes X-Limit (%g) liegt unter dem Datenmaximum (%.4g). Ein Teil des Plots wurde abgeschnitten.",
    )
    msg_xmin_corte = txt_idioma(
        config,
        "AVISO EasyR: O limite inferior de X (%g) e maior que o minimo dos dados (%.4g). Parte do grafico foi cortada.",
        "EasyR WARNING: Lower X limit (%g) is above the data minimum (%.4g). Part of the plot was clipped.",
        "AVISO EasyR: El limite inferior de X (%g) es mayor que el minimo de los datos (%.4g). Parte del grafico fue recortada.",
        "EasyR WARNUNG: Unteres X-Limit (%g) liegt ueber dem Datenminimum (%.4g). Ein Teil des Plots wurde abgeschnitten.",
    )

    return [
        "calcular_sequencia_eixo_easyr <- function(vals, lim_usr, passo, nome_eixo) {",
        "  if (is.null(passo) || !is.finite(passo) || passo <= 0) return(NULL)",
        "  v_min_dado <- if (length(vals) > 0) min(vals) else 0",
        "  v_max_dado <- if (length(vals) > 0) max(vals) else passo",
        "  inicio <- if (!is.null(lim_usr) && !is.na(lim_usr[1])) lim_usr[1] else floor(v_min_dado / passo) * passo",
        "  fim <- if (!is.null(lim_usr) && !is.na(lim_usr[2])) lim_usr[2] else ceiling(v_max_dado / passo) * passo",
        "  if (!is.finite(inicio) || !is.finite(fim) || fim <= inicio) return(NULL)",
        "  n_marcas <- floor((fim - inicio) / passo + 1e-9) + 1",
        "  if (n_marcas > 40) {",
        f'    warning(sprintf("{msg_eixo_muitas}", nome_eixo, passo, n_marcas, inicio, fim))',
        "    return(NULL)",
        "  }",
        "  if (n_marcas < 2) {",
        f'    warning(sprintf("{msg_eixo_maior}", nome_eixo, passo, inicio, fim))',
        "    return(NULL)",
        "  }",
        "  round(seq(from = inicio, to = fim, by = passo), 10)",
        "}",
        "aplicar_tema_easyr <- function(grafico, tem_legenda = TRUE, girar_eixo_x = TRUE, mostrar_eixo_x = TRUE, negrito_eixos = FALSE, aplicar_limites = TRUE) {",
        f'  pos_legenda <- if (tem_legenda) "{legenda}" else "none"',
        "  g <- grafico +",
        f"    {chamada_tema} +",
        "    theme(",
        *linhas_grid,
        f"      plot.background = element_rect(fill = {fill_bg}, color = NA),",
        f"      panel.background = {borda_painel},",
        f"      legend.background = element_rect(fill = {fill_bg}, color = NA),",
        f"      legend.key = element_rect(fill = {fill_bg}, color = NA),",
        f'      text = element_text(color = "{cor_txt}", family = "{familia}"),',
        f'      plot.title = element_text(face = "bold", hjust = 0.5, color = "{cor_txt}", size = {tam + 2}),',
        f'      plot.subtitle = element_text(hjust = 0.5, color = "{cor_txt}", size = {max(8, tam - 2)}),',
        f'      axis.title = element_text(face = "bold", color = "{cor_txt}", size = {tam}),',
        f'      axis.text.y = element_text(color = "{cor_txt}", size = {tam_tick}),',
        linha_ang_x,
        linha_eixo_x,
        linha_ticks_x,
        f'      axis.ticks.y = element_line(color = "{cor_txt}", linewidth = 0.45),',
        f'      legend.title = element_text(face = "bold", color = "{cor_txt}", size = {tam_tick}),',
        f'      legend.text = element_text(color = "{cor_txt}", size = {max(8, tam - 2)}),',
        "      legend.position = pos_legenda",
        "    )",
        "  if (negrito_eixos) {",
        '    g <- g + theme(axis.text.x = element_text(face = "bold"), axis.text.y = element_text(face = "bold"))',
        "  }",
        f"  xlim_usr <- {xlim_r}",
        f"  ylim_usr <- {ylim_r}",
        f"  passo_x_usr <- {passo_x_r}",
        f"  passo_y_usr <- {passo_y_r}",
        "  precisa_build <- (aplicar_limites && (!is.null(xlim_usr) || !is.null(ylim_usr))) || !is.null(passo_x_usr) || !is.null(passo_y_usr)",
        "  if (precisa_build) {",
        "    gb_easyr <- tryCatch(ggplot_build(g), error = function(e) NULL)",
        "    vals_y <- numeric(0)",
        "    vals_x <- numeric(0)",
        "    if (!is.null(gb_easyr)) {",
        '      vals_y <- suppressWarnings(as.numeric(unlist(lapply(gb_easyr$data, function(d) unlist(d[intersect(names(d), c("y", "ymax", "yend", "ymin"))])))))',
        "      vals_y <- vals_y[is.finite(vals_y)]",
        '      vals_x <- suppressWarnings(as.numeric(unlist(lapply(gb_easyr$data, function(d) unlist(d[intersect(names(d), c("x", "xmax", "xend", "xmin"))])))))',
        "      vals_x <- vals_x[is.finite(vals_x)]",
        "    }",
        "    if (!is.null(passo_y_usr)) {",
        "      sc_y <- g$scales$get_scales('y')",
        "      if (is.null(sc_y) || !sc_y$is_discrete()) {",
        '        seq_y <- calcular_sequencia_eixo_easyr(vals_y, ylim_usr, passo_y_usr, "Y")',
        "        if (!is.null(seq_y)) {",
        "          if (!is.null(sc_y)) sc_y$breaks <- seq_y else g <- g + scale_y_continuous(breaks = seq_y)",
        "        }",
        "      }",
        "    }",
        "    if (!is.null(passo_x_usr)) {",
        "      sc_x <- g$scales$get_scales('x')",
        "      if (is.null(sc_x) || !sc_x$is_discrete()) {",
        '        seq_x <- calcular_sequencia_eixo_easyr(vals_x, xlim_usr, passo_x_usr, "X")',
        "        if (!is.null(seq_x)) {",
        "          if (!is.null(sc_x)) sc_x$breaks <- seq_x else g <- g + scale_x_continuous(breaks = seq_x)",
        "        }",
        "      }",
        "    }",
        "    if (aplicar_limites && (!is.null(xlim_usr) || !is.null(ylim_usr))) {",
        "      if (!is.null(ylim_usr)) {",
        "        if (!is.na(ylim_usr[1]) && !is.na(ylim_usr[2]) && ylim_usr[1] >= ylim_usr[2]) {",
        f'          warning("{msg_ymin_inv}")',
        "          ylim_usr <- NULL",
        "        } else if (length(vals_y) > 0) {",
        "          if (!is.na(ylim_usr[2]) && ylim_usr[2] < max(vals_y)) {",
        f'            warning(sprintf("{msg_ymax_corte}", ylim_usr[2], max(vals_y)))',
        "          }",
        "          if (!is.na(ylim_usr[1]) && ylim_usr[1] > min(vals_y)) {",
        f'            warning(sprintf("{msg_ymin_corte}", ylim_usr[1], min(vals_y)))',
        "          }",
        "        }",
        "      }",
        "      if (!is.null(xlim_usr)) {",
        "        if (!is.na(xlim_usr[1]) && !is.na(xlim_usr[2]) && xlim_usr[1] >= xlim_usr[2]) {",
        f'          warning("{msg_xmin_inv}")',
        "          xlim_usr <- NULL",
        "        } else if (length(vals_x) > 0) {",
        "          if (!is.na(xlim_usr[2]) && xlim_usr[2] < max(vals_x)) {",
        f'            warning(sprintf("{msg_xmax_corte}", xlim_usr[2], max(vals_x)))',
        "          }",
        "          if (!is.na(xlim_usr[1]) && xlim_usr[1] > min(vals_x)) {",
        f'            warning(sprintf("{msg_xmin_corte}", xlim_usr[1], min(vals_x)))',
        "          }",
        "        }",
        "      }",
        "      if (!is.null(xlim_usr) || !is.null(ylim_usr)) {",
        "        g <- g + coord_cartesian(xlim = xlim_usr, ylim = ylim_usr)",
        "      }",
        "    }",
        "  }",
        "  g",
        "}",
    ]


#========= 6. EXPORTAÇÃO AUTOMÁTICA DE GRÁFICOS (GGSAVE) ==============
def montar_bloco_salvar_grafico(config: dict, prefixo: str) -> list[str]:
    cfg = obter_config_grafico(config)
    if not cfg["salvar_graficos"]:
        return [
            txt_idioma(
                config,
                "# Salvamento automatico em pasta desativado pelo usuario (exibicao apenas no RStudio)",
                "# Automatic folder export disabled by user (display only in R/RStudio)",
                "# Guardado automatico en carpeta desactivado por el usuario (solo visualizacion en RStudio)",
                "# Automatisches Speichern im Ordner deaktiviert (nur Anzeige in R/RStudio)",
            ),
            "salvar_grafico_easyr <- function(grafico, sufixo) {",
            "  invisible(NULL)",
            "}",
        ]

    exportacao = cfg["exportacao"]
    fundo = cfg["fundo"]
    bg_save = "transparent" if fundo == "transparent" else "white"

    mapa_export = {
        "300_png": ("png", 300, ""),
        "600_png": ("png", 600, ""),
        "600_tiff": ("tiff", 600, ', compression = "lzw"'),
        "pdf": ("pdf", 300, ""),
    }
    ext, dpi, extra_args = mapa_export.get(exportacao, ("png", 300, ""))

    pasta = cfg["pasta_graficos"].replace("\\", "/")
    caminho_arq = str(config.get("caminho_arquivo", "")).replace("\\", "/").strip()
    eh_absoluto = os.path.isabs(pasta) or (len(pasta) >= 2 and pasta[1] == ":")

    if eh_absoluto:
        linha_dir = f'pasta_saida_graficos <- "{escapar_texto_r(pasta)}"'
    elif caminho_arq:
        linha_dir = f'pasta_saida_graficos <- file.path(dirname("{escapar_texto_r(caminho_arq)}"), "{escapar_texto_r(pasta)}")'
    else:
        linha_dir = f'pasta_saida_graficos <- file.path(getwd(), "{escapar_texto_r(pasta)}")'

    msg_salvo = txt_idioma(config, "Grafico salvo em:", "Plot saved to:", "Grafico guardado en:", "Plot gespeichert unter:")
    msg_erro_save1 = txt_idioma(config, "Nao foi possivel salvar o grafico '", "Could not save plot '", "No se pudo guardar el grafico '", "Plot konnte nicht gespeichert werden '")
    msg_erro_save2 = txt_idioma(config, "' (feche o arquivo se estiver aberto): ", "' (close the file if it is open): ", "' (cierre el archivo si esta abierto): ", "' (schliessen Sie die Datei, falls geoeffnet): ")

    return [
        linha_dir,
        "dir.create(pasta_saida_graficos, recursive = TRUE, showWarnings = FALSE)",
        "salvar_grafico_easyr <- function(grafico, sufixo) {",
        '  nome_limpo <- gsub("[^A-Za-z0-9_-]+", "_", sufixo)',
        '  data_hora_pc <- format(Sys.time(), "%Y-%m-%d_%H-%M-%S")',
        f'  base_arq <- paste0("{escapar_texto_r(prefixo)}_", nome_limpo, "_", data_hora_pc)',
        f'  arq <- file.path(pasta_saida_graficos, paste0(base_arq, ".{ext}"))',
        "  if (file.exists(arq)) {",
        "    idx_arq <- 2L",
        "    repeat {",
        f'      arq_cand <- file.path(pasta_saida_graficos, paste0(base_arq, "_", idx_arq, ".{ext}"))',
        "      if (!file.exists(arq_cand)) {",
        "        arq <- arq_cand",
        "        break",
        "      }",
        "      idx_arq <- idx_arq + 1L",
        "    }",
        "  }",
        "  tryCatch({",
        f'    ggsave(filename = arq, plot = grafico, width = 8.5, height = 5.5, units = "in", dpi = {dpi}, bg = "{bg_save}"{extra_args})',
        f'    cat("{msg_salvo}", arq, "\\n")',
        "  }, error = function(e) {",
        f'    warning(paste0("{msg_erro_save1}", arq, "{msg_erro_save2}", conditionMessage(e)))',
        "  })",
        "}",
    ]


#========= 7. HELPERS DE PRESSUPOSTOS (LEVENE / BOX-COX) E CITAÇÕES ==============
def montar_helpers_pressupostos_r(config: dict | None = None) -> list[str]:
    lbl_inv = txt_idioma(config, "1/Y (inversa)", "1/Y (inverse)", "1/Y (inversa)", "1/Y (Invers)")
    lbl_inv_sqrt = txt_idioma(config, "1/sqrt(Y)", "1/sqrt(Y)", "1/sqrt(Y)", "1/sqrt(Y)")
    lbl_log = txt_idioma(config, "log(Y) (logaritmica)", "log(Y) (logarithmic)", "log(Y) (logaritmica)", "log(Y) (logarithmisch)")
    lbl_sqrt = txt_idioma(config, "sqrt(Y) (raiz quadrada)", "sqrt(Y) (square root)", "sqrt(Y) (raiz cuadrada)", "sqrt(Y) (Quadratwurzel)")
    lbl_nenhuma = txt_idioma(config, "Y (sem transformacao / lambda ~ 1)", "Y (no transformation / lambda ~ 1)", "Y (sin transformacion / lambda ~ 1)", "Y (keine Transformation / Lambda ~ 1)")
    lbl_quad = txt_idioma(config, "Y^2 (quadratica)", "Y^2 (quadratic)", "Y^2 (cuadratica)", "Y^2 (quadratisch)")
    lbl_desloc = txt_idioma(
        config,
        " (com deslocamento +%.2f por haver valores <= 0)",
        " (with +%.2f shift due to values <= 0)",
        " (con desplazamiento +%.2f por valores <= 0)",
        " (mit Verschiebung +%.2f wegen Werten <= 0)",
    )
    msg_bc = txt_idioma(
        config,
        "   -> Sugestao Box-Cox: lambda otimo = %.2f | Transformacao sugerida: %s%s\\n",
        "   -> Box-Cox suggestion: optimal lambda = %.2f | Suggested transform: %s%s\\n",
        "   -> Sugerencia Box-Cox: lambda optimo = %.2f | Transformacion sugerida: %s%s\\n",
        "   -> Box-Cox-Vorschlag: optimales Lambda = %.2f | Empfohlene Transformation: %s%s\\n",
    )
    return [
        "calc_levene_bf_easyr <- function(y, g) {",
        "  tryCatch({",
        "    g <- droplevels(as.factor(g))",
        "    if (nlevels(g) < 2 || any(table(g) < 2)) return(list(F_val = NA_real_, p = NA_real_))",
        "    meds <- tapply(y, g, median, na.rm = TRUE)",
        "    desvios <- abs(y - meds[as.character(g)])",
        "    tab_aov <- anova(lm(desvios ~ g))",
        '    list(F_val = tab_aov[["F value"]][1], p = tab_aov[["Pr(>F)"]][1])',
        "  }, error = function(e) list(F_val = NA_real_, p = NA_real_))",
        "}",
        "sugerir_boxcox_easyr <- function(modelo) {",
        "  tryCatch({",
        "    y <- as.numeric(model.response(model.frame(modelo)))",
        "    X <- model.matrix(modelo)",
        "    n <- length(y)",
        "    if (n < 5) return(invisible(NULL))",
        "    desloc <- 0",
        "    if (any(y <= 0)) {",
        "      desloc <- abs(min(y)) + 1",
        "      y <- y + desloc",
        "    }",
        "    gm <- exp(mean(log(y)))",
        "    lambdas <- seq(-2, 2, by = 0.05)",
        "    ll <- sapply(lambdas, function(lam) {",
        "      yt <- if (abs(lam) < 1e-6) gm * log(y) else (y^lam - 1) / (lam * (gm^(lam - 1)))",
        "      rss <- sum(lm.fit(X, yt)$residuals^2)",
        "      if (!is.finite(rss) || rss <= 0) return(-Inf)",
        "      -0.5 * n * log(rss / n)",
        "    })",
        "    lam_otimo <- lambdas[which.max(ll)]",
        "    refs <- c(-1, -0.5, 0, 0.5, 1, 2)",
        f'    nomes_ref <- c("{lbl_inv}", "{lbl_inv_sqrt}", "{lbl_log}", "{lbl_sqrt}", "{lbl_nenhuma}", "{lbl_quad}")',
        "    sug <- nomes_ref[which.min(abs(refs - lam_otimo))]",
        f'    txt_desloc <- if (desloc > 0) sprintf("{lbl_desloc}", desloc) else ""',
        f'    cat(sprintf("{msg_bc}", lam_otimo, sug, txt_desloc))',
        "    invisible(lam_otimo)",
        "  }, error = function(e) invisible(NULL))",
        "}",
    ]


def montar_helper_scott_knott_r() -> list[str]:
    """Algoritmo exato de Scott & Knott (1974) em R base (compativel com qualquer QM/GL externo)."""
    return [
        "sk_agrupamento_easyr <- function(y, trt, gl_err, qm_err, alfa = 0.05) {",
        "  trt <- droplevels(as.factor(trt))",
        "  medias_v <- tapply(y, trt, mean, na.rm = TRUE)",
        "  reps_v <- as.numeric(tapply(y, trt, function(z) sum(!is.na(z))))",
        "  stds_v <- as.numeric(tapply(y, trt, function(z) if (sum(!is.na(z)) > 1) sd(z, na.rm = TRUE) else 0))",
        "  nomes <- names(medias_v)",
        "  ord <- order(medias_v, decreasing = TRUE)",
        "  m_ord <- as.numeric(medias_v[ord])",
        "  n_ord <- nomes[ord]",
        "  k <- length(m_ord)",
        "  r_harm <- k / sum(1 / reps_v)",
        "  s2_media <- qm_err / r_harm",
        "  grupos_id <- rep(1L, k)",
        "  prox_id <- 1L",
        "  particionar_sk <- function(idxs) {",
        "    m <- length(idxs)",
        "    if (m < 2) return(invisible(NULL))",
        "    vals <- m_ord[idxs]",
        "    total <- sum(vals)",
        "    melhor_b0 <- -1",
        "    melhor_c <- 1L",
        "    for (c_i in seq_len(m - 1L)) {",
        "      s1 <- sum(vals[seq_len(c_i)])",
        "      s2 <- total - s1",
        "      b0 <- (s1^2) / c_i + (s2^2) / (m - c_i) - (total^2) / m",
        "      if (b0 > melhor_b0) { melhor_b0 <- b0; melhor_c <- c_i }",
        "    }",
        "    sq_g <- sum((vals - mean(vals))^2)",
        "    sig0 <- (sq_g + gl_err * s2_media) / (m + gl_err)",
        "    if (!is.finite(sig0) || sig0 <= 1e-12) return(invisible(NULL))",
        "    lambda <- (pi / (2 * (pi - 2))) * (melhor_b0 / sig0)",
        "    crit <- qchisq(1 - alfa, df = m / (pi - 2))",
        "    if (is.finite(lambda) && lambda > crit) {",
        "      esq <- idxs[seq_len(melhor_c)]",
        "      dir <- idxs[(melhor_c + 1L):m]",
        "      prox_id <<- prox_id + 1L",
        "      grupos_id[dir] <<- prox_id",
        "      particionar_sk(esq)",
        "      particionar_sk(dir)",
        "    }",
        "  }",
        "  particionar_sk(seq_len(k))",
        "  uniq_g <- unique(grupos_id)",
        "  g_seq <- match(grupos_id, uniq_g)",
        '  letras <- ifelse(g_seq <= 26, letters[g_seq], paste0("g", g_seq))',
        "  df_groups <- data.frame(Media = m_ord, groups = letras, row.names = n_ord, stringsAsFactors = FALSE)",
        "  df_means <- data.frame(r = reps_v, std = stds_v, row.names = nomes, stringsAsFactors = FALSE)",
        "  list(groups = df_groups, means = df_means)",
        "}",
    ]


def montar_bloco_exportar_tabelas(
    config: dict,
    prefixo: str,
    tabelas_r: list[tuple[str, str]],
) -> list[str]:
    cfg = obter_config_grafico(config)
    modo = cfg.get("exportar_tabelas", "none")
    if modo == "none" or not tabelas_r:
        return []

    pasta = cfg["pasta_graficos"].replace("\\", "/")
    caminho_arq = str(config.get("caminho_arquivo", "")).replace("\\", "/").strip()
    eh_absoluto = os.path.isabs(pasta) or (len(pasta) >= 2 and pasta[1] == ":")
    if eh_absoluto:
        linha_dir = f'pasta_saida_tabelas <- "{escapar_texto_r(pasta)}"'
    elif caminho_arq:
        linha_dir = f'pasta_saida_tabelas <- file.path(dirname("{escapar_texto_r(caminho_arq)}"), "{escapar_texto_r(pasta)}")'
    else:
        linha_dir = f'pasta_saida_tabelas <- file.path(getwd(), "{escapar_texto_r(pasta)}")'

    cab = txt_idioma(
        config,
        "# [TAB] EXPORTACAO AUTOMATICA DAS TABELAS ESTATISTICAS ------------------------",
        "# [TAB] AUTOMATIC EXPORT OF STATISTICAL TABLES --------------------------------",
        "# [TAB] EXPORTACION AUTOMATICA DE TABLAS ESTADISTICAS -------------------------",
        "# [TAB] AUTOMATISCHER EXPORT DER STATISTIKTABELLEN ----------------------------",
    )
    msg_ok = txt_idioma(
        config,
        "Tabelas exportadas em:",
        "Tables exported to:",
        "Tablas exportadas en:",
        "Tabellen exportiert unter:",
    )

    linhas = [
        "",
        cab,
        linha_dir,
        "dir.create(pasta_saida_tabelas, recursive = TRUE, showWarnings = FALSE)",
        "coletar_tabela_easyr <- function(obj) {",
        "  if (is.null(obj)) return(NULL)",
        "  if (is.data.frame(obj)) {",
        "    df <- obj",
        "    if (!is.null(rownames(df)) && !identical(rownames(df), as.character(seq_len(nrow(df))))) {",
        "      df <- cbind(Item = rownames(df), df)",
        "    }",
        "    rownames(df) <- NULL",
        "    return(df)",
        "  }",
        "  if (is.list(obj) && length(obj) > 0) {",
        "    partes <- lapply(names(obj), function(nm) {",
        "      sub_df <- obj[[nm]]",
        "      if (!is.data.frame(sub_df) || nrow(sub_df) == 0) return(NULL)",
        "      if (!is.null(rownames(sub_df)) && !identical(rownames(sub_df), as.character(seq_len(nrow(sub_df))))) {",
        "        sub_df <- cbind(Item = rownames(sub_df), sub_df)",
        "      }",
        '      if (!("Variavel" %in% names(sub_df)) && nzchar(nm)) sub_df <- cbind(Variavel = nm, sub_df)',
        "      rownames(sub_df) <- NULL",
        "      sub_df",
        "    })",
        "    partes <- Filter(Negate(is.null), partes)",
        "    if (length(partes) == 0) return(NULL)",
        "    cols_todas <- unique(unlist(lapply(partes, names)))",
        "    partes_alinhadas <- lapply(partes, function(d) {",
        "      falt <- setdiff(cols_todas, names(d))",
        "      for (fc in falt) d[[fc]] <- NA",
        "      d[, cols_todas, drop = FALSE]",
        "    })",
        "    return(do.call(rbind, partes_alinhadas))",
        "  }",
        "  NULL",
        "}",
        "abas_export_easyr <- list()",
    ]

    for nome_aba, expr_r in tabelas_r:
        aba_limpa = escapar_texto_r(nome_aba[:31])
        linhas.extend([
            f'if (exists("{expr_r}")) {{',
            f'  df_exp_tmp <- coletar_tabela_easyr(get("{expr_r}"))',
            f'  if (!is.null(df_exp_tmp) && nrow(df_exp_tmp) > 0) abas_export_easyr[["{aba_limpa}"]] <- df_exp_tmp',
            "}",
        ])

    linhas.extend([
        "if (length(abas_export_easyr) > 0) {",
        '  data_hora_tab <- format(Sys.time(), "%Y-%m-%d_%H-%M-%S")',
    ])

    if modo == "xlsx":
        linhas.extend([
            f'  base_tab <- paste0("Tabelas_{escapar_texto_r(prefixo)}_", data_hora_tab)',
            '  arq_tab <- file.path(pasta_saida_tabelas, paste0(base_tab, ".xlsx"))',
            "  if (file.exists(arq_tab)) {",
            "    idx_t <- 2L",
            "    repeat {",
            '      cand_t <- file.path(pasta_saida_tabelas, paste0(base_tab, "_", idx_t, ".xlsx"))',
            "      if (!file.exists(cand_t)) { arq_tab <- cand_t; break }",
            "      idx_t <- idx_t + 1L",
            "    }",
            "  }",
            "  tryCatch({",
            "    writexl::write_xlsx(abas_export_easyr, path = arq_tab)",
            f'    cat("{msg_ok}", arq_tab, "\\n")',
            "  }, error = function(e) warning(conditionMessage(e)))",
        ])
    else:
        linhas.extend([
            "  for (nm_aba in names(abas_export_easyr)) {",
            '    aba_seg <- gsub("[^A-Za-z0-9_-]+", "_", nm_aba)',
            f'    base_csv <- paste0("Tabela_{escapar_texto_r(prefixo)}_", aba_seg, "_", data_hora_tab)',
            '    arq_csv <- file.path(pasta_saida_tabelas, paste0(base_csv, ".csv"))',
            "    if (file.exists(arq_csv)) {",
            "      idx_t <- 2L",
            "      repeat {",
            '        cand_t <- file.path(pasta_saida_tabelas, paste0(base_csv, "_", idx_t, ".csv"))',
            "        if (!file.exists(cand_t)) { arq_csv <- cand_t; break }",
            "        idx_t <- idx_t + 1L",
            "      }",
            "    }",
            "    tryCatch({",
            '      write.csv2(abas_export_easyr[[nm_aba]], file = arq_csv, row.names = FALSE, fileEncoding = "UTF-8")',
            f'      cat("{msg_ok}", arq_csv, "\\n")',
            "    }, error = function(e) warning(conditionMessage(e)))",
            "  }",
        ])

    linhas.append("}")
    return linhas


def montar_bloco_citacoes(pacotes: list[str], config: dict | None = None) -> list[str]:
    pkgs_unicos = list(dict.fromkeys(p for p in (pacotes or []) if p))
    itens = ", ".join(f'"{p}"' for p in pkgs_unicos)
    cab = txt_idioma(
        config,
        "# [REF] REFERENCIAS DOS PACOTES R UTILIZADOS ----------------------------------",
        "# [REF] REFERENCES FOR R PACKAGES USED ----------------------------------------",
        "# [REF] REFERENCIAS DE LOS PAQUETES R UTILIZADOS ------------------------------",
        "# [REF] REFERENZEN DER VERWENDETEN R-PAKETE -----------------------------------",
    )
    titulo = txt_idioma(
        config,
        "Referencias sugeridas (R e pacotes utilizados):",
        "Suggested references (R and packages used):",
        "Referencias sugeridas (R y paquetes utilizados):",
        "Empfohlene Referenzen (R und verwendete Pakete):",
    )
    return [
        "",
        cab,
        f'cat("\\n==============================================\\n{titulo}\\n==============================================\\n")',
        'cat(" - R:", format(citation(), style = "text")[1], "\\n")',
        *(
            [
                f"for (pkg_ref in c({itens})) {{",
                '  ref_txt <- tryCatch(format(citation(pkg_ref), style = "text")[1], error = function(e) NULL)',
                '  if (!is.null(ref_txt)) cat(paste0(" - ", pkg_ref, ": ", ref_txt, "\\n"))',
                "}",
            ]
            if pkgs_unicos
            else []
        ),
    ]