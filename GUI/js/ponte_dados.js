//========= 1. UTILITÁRIOS DE DOM E PONTE PYWEBVIEW ==============
function $el(id) {
  return document.getElementById(id);
}

function porIdioma(pt, en, es = null, de = null) {
  if (estado.idioma === "en") return en;
  if (estado.idioma === "es") return es !== null ? es : en;
  if (estado.idioma === "de") return de !== null ? de : en;
  return pt;
}

function localizado(obj, chave) {
  if (!obj) return "";
  const lang = estado.idioma;
  if (lang !== "pt" && obj[`${chave}_${lang}`]) return obj[`${chave}_${lang}`];
  if (lang !== "pt" && obj[`${chave}_en`]) return obj[`${chave}_en`];
  return obj[chave] || "";
}

function definirTexto(id, txt) {
  const el = $el(id);
  if (el) el.textContent = txt;
}

function definirValor(id, val) {
  const el = $el(id);
  if (el) el.value = String(val ?? "");
}

function definirDisplay(id, disp) {
  const el = $el(id);
  if (el) el.style.display = disp;
}

function escaparHtml(valor) {
  return String(valor ?? "")
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function tipHtml(ajudaPt, ajudaEn = "", extraAttrs = "", ajudaEs = "", ajudaDe = "") {
  if (!ajudaPt) return "";
  const attrEn = ajudaEn ? ` data-help-en="${escaparHtml(ajudaEn)}"` : "";
  const attrEs = ajudaEs ? ` data-help-es="${escaparHtml(ajudaEs)}"` : "";
  const attrDe = ajudaDe ? ` data-help-de="${escaparHtml(ajudaDe)}"` : "";
  return `<span class="help-tip"${extraAttrs}${attrEn}${attrEs}${attrDe} data-help="${escaparHtml(ajudaPt)}">?</span>`;
}

function obterApiPython() {
  return (window.pywebview && window.pywebview.api) ? window.pywebview.api : null;
}

async function chamarMetodoApi(candidatos, args = []) {
  const api = obterApiPython();
  if (!api) {
    return {
      ok: false,
      erro: porIdioma(
        "A ponte com o Python (pywebview) ainda não está conectada.",
        "Desktop Python bridge (pywebview) is not connected.",
        "El puente con Python (pywebview) aún no está conectado.",
        "Die Python-Brücke (pywebview) ist noch nicht verbunden."
      )
    };
  }

  const nomeMetodo = candidatos.find(n => typeof api[n] === "function");
  if (!nomeMetodo) {
    return {
      ok: false,
      erro: porIdioma(
        `Método não encontrado na API Python: ${candidatos.join(", ")}`,
        `Method not found in Python API: ${candidatos.join(", ")}`,
        `Método no encontrado en la API de Python: ${candidatos.join(", ")}`,
        `Methode in der Python-API nicht gefunden: ${candidatos.join(", ")}`
      )
    };
  }

  try {
    return await api[nomeMetodo](...args);
  } catch (err) {
    return { ok: false, erro: String(err) };
  }
}


//========= 2. NORMALIZAÇÃO DO CATÁLOGO E DOS DADOS DA PLANILHA ==============
function normalizarItemCatalogo(item) {
  const id = String(item.id || "").toUpperCase();
  const ajudaManual = AJUDA_CARDS[id] || {};

  let campos = [];
  if (Array.isArray(item.campos) && item.campos.length > 0) {
    campos = item.campos.map(c => ({
      chave: c.chave,
      rotulo: c.rotulo || c.chave,
      rotulo_en: c.rotulo_en || c.rotulo || c.chave,
      rotulo_es: c.rotulo_es || c.rotulo_en || c.rotulo || c.chave,
      rotulo_de: c.rotulo_de || c.rotulo_en || c.rotulo || c.chave,
      obrigatorio: c.obrigatorio !== false,
      tipo: c.tipo || "coluna",
      depende_de: c.depende_de || null
    }));
  } else {
    if (item.fator_principal && item.fator_principal.chave) {
      campos.push({
        chave: item.fator_principal.chave,
        rotulo: item.fator_principal.rotulo,
        rotulo_en: item.fator_principal.rotulo_en || item.fator_principal.rotulo,
        rotulo_es: item.fator_principal.rotulo_es || item.fator_principal.rotulo_en || item.fator_principal.rotulo,
        rotulo_de: item.fator_principal.rotulo_de || item.fator_principal.rotulo_en || item.fator_principal.rotulo,
        obrigatorio: item.fator_principal.obrigatorio !== false,
        tipo: item.fator_principal.tipo || "coluna",
        depende_de: null
      });
    }

    if (Array.isArray(item.fatores_extras)) {
      item.fatores_extras.forEach(ext => {
        if (!ext || !ext.chave) return;
        const ehBlocoCondicional = ext.chave === "bloco" && Boolean(item.permite_delineamento_base) && id !== "SUBDIVIDIDA";
        campos.push({
          chave: ext.chave,
          rotulo: ext.rotulo,
          rotulo_en: ext.rotulo_en || ext.rotulo,
          rotulo_es: ext.rotulo_es || ext.rotulo_en || ext.rotulo,
          rotulo_de: ext.rotulo_de || ext.rotulo_en || ext.rotulo,
          obrigatorio: ehBlocoCondicional ? true : Boolean(ext.obrigatorio),
          tipo: ext.tipo || "coluna",
          depende_de: ehBlocoCondicional ? { delineamento_base: "DBC" } : null
        });
      });
    }
  }

  if (id === "DUNNETT" && !campos.some(c => c.chave === "controle" || c.tipo === "valor_controle")) {
    campos.push({
      chave: "controle",
      rotulo: TEXTOS_UI.pt.lbl_ctrl_dunnett,
      rotulo_en: TEXTOS_UI.en.lbl_ctrl_dunnett,
      rotulo_es: TEXTOS_UI.es.lbl_ctrl_dunnett,
      rotulo_de: TEXTOS_UI.de.lbl_ctrl_dunnett,
      obrigatorio: true,
      tipo: "valor_controle",
      depende_de: null
    });
  }

  let opcoesModelo = [];
  if (Array.isArray(item.opcoes_modelo) && item.opcoes_modelo.length > 0) {
    opcoesModelo = item.opcoes_modelo;
  } else {
    if (item.permite_delineamento_base) {
      opcoesModelo.push({
        chave: "delineamento_base",
        rotulo: "Delineamento Base",
        rotulo_en: "Base Design",
        rotulo_es: "Diseño Base",
        rotulo_de: "Grundversuchsplan",
        padrao: id === "SUBDIVIDIDA" ? "DBC" : "DIC",
        opcoes: [
          { valor: "DIC", texto: "DIC (Inteiramente Casualizado)", texto_en: "CRD (Completely Randomized)", texto_es: "DCA (Completamente al Azar)", texto_de: "CRD (Vollständig randomisiert)" },
          { valor: "DBC", texto: "DBC (Blocos Casualizados)", texto_en: "RBD (Randomized Blocks)", texto_es: "DBCA (Bloques al Azar)", texto_de: "RBD (Randomisierte Blöcke)" }
        ]
      });
    }
    if (item.permite_teste_medias) {
      opcoesModelo.push({
        chave: "teste_medias",
        rotulo: "Teste de Comparação de Médias",
        rotulo_en: "Mean Comparison Test",
        rotulo_es: "Prueba de Comparación de Medias",
        rotulo_de: "Mittelwertvergleichstest",
        padrao: "tukey",
        opcoes: [
          { valor: "tukey", texto: "Tukey HSD (Padrão par-a-par)", texto_en: "Tukey HSD (Pairwise standard)", texto_es: "Tukey HSD (Estándar por pares)", texto_de: "Tukey HSD (Paarweiser Standard)" },
          { valor: "scott_knott", texto: "Scott-Knott (Agrupamento sem ambiguidade)", texto_en: "Scott-Knott (Non-overlapping clusters)", texto_es: "Scott-Knott (Grupos sin ambigüedad)", texto_de: "Scott-Knott (Überlappungsfreie Gruppen)" }
        ]
      });
    }
    if (item.permite_grau_regressao) {
      opcoesModelo.push({
        chave: "grau_regressao",
        rotulo: "Modelo de Regressão",
        rotulo_en: "Regression Model",
        rotulo_es: "Modelo de Regresión",
        rotulo_de: "Regressionsmodell",
        padrao: "auto",
        opcoes: [
          { valor: "auto", texto: "Polinomial Automático (Melhor ajuste significativo)", texto_en: "Automatic Polynomial (Best significant fit)", texto_es: "Polinómico Automático (Mejor ajuste significativo)", texto_de: "Automatisches Polynom (Beste signifikante Anpassung)" },
          { valor: "1", texto: "1º Grau — Linear (Y = a + bx)", texto_en: "1st Degree — Linear (Y = a + bx)", texto_es: "1.er Grado — Lineal (Y = a + bx)", texto_de: "1. Grad — Linear (Y = a + bx)" },
          { valor: "2", texto: "2º Grau — Quadrático (Y = a + bx + cx²)", texto_en: "2nd Degree — Quadratic (Y = a + bx + cx²)", texto_es: "2.º Grado — Cuadrático (Y = a + bx + cx²)", texto_de: "2. Grad — Quadratisch (Y = a + bx + cx²)" },
          { valor: "3", texto: "3º Grau — Cúbico (Y = a + bx + cx² + dx³)", texto_en: "3rd Degree — Cubic (Y = a + bx + cx² + dx³)", texto_es: "3.er Grado — Cúbico (Y = a + bx + cx² + dx³)", texto_de: "3. Grad — Kubisch (Y = a + bx + cx² + dx³)" },
          { valor: "plato", texto: "Linear-Platô (Resposta com limite / estabilização)", texto_en: "Linear-Plateau (Response with plateau threshold)", texto_es: "Lineal-Meseta (Respuesta con estabilización)", texto_de: "Linear-Plateau (Sättigungsgrenze)" },
          { valor: "logistico", texto: "Logístico / Sigmoidal (Curva S de crescimento)", texto_en: "Logistic / Sigmoidal (S-shaped growth curve)", texto_es: "Logístico / Sigmoidal (Curva S de crecimiento)", texto_de: "Logistisch / Sigmoidal (S-Wachstumskurve)" }
        ]
      });
    }
    if (item.permite_metodo_correlacao) {
      opcoesModelo.push({
        chave: "metodo_correlacao",
        rotulo: "Coeficiente de Correlação",
        rotulo_en: "Correlation Coefficient",
        rotulo_es: "Coeficiente de Correlación",
        rotulo_de: "Korrelationskoeffizient",
        padrao: "pearson",
        opcoes: [
          { valor: "pearson", texto: "Pearson (Linear paramétrico)", texto_en: "Pearson (Parametric linear)", texto_es: "Pearson (Lineal paramétrico)", texto_de: "Pearson (Linear parametrisch)" },
          { valor: "spearman", texto: "Spearman (Postos não-paramétrico)", texto_en: "Spearman (Non-parametric rank)", texto_es: "Spearman (Rangos no paramétrico)", texto_de: "Spearman (Nichtparametrischer Rang)" }
        ]
      });
    }
    if (item.permite_metodo_agrupamento) {
      opcoesModelo.push({
        chave: "modo_entidade",
        rotulo: "O que Agrupar (Modo de Análise)",
        rotulo_en: "Clustering Target (Analysis Mode)",
        rotulo_es: "Qué Agrupar (Modo de Análisis)",
        rotulo_de: "Clustering-Ziel (Analysemodus)",
        padrao: "amostras",
        opcoes: [
          { valor: "amostras", texto: "Amostras / Tratamentos (Modo-Q — Linhas)", texto_en: "Samples / Treatments (Q-Mode — Rows)", texto_es: "Muestras / Tratamientos (Modo-Q — Filas)", texto_de: "Proben / Behandlungen (Q-Modus — Zeilen)" },
          { valor: "variaveis", texto: "Elementos / Variáveis (Modo-R — Colunas)", texto_en: "Elements / Variables (R-Mode — Columns)", texto_es: "Elementos / Variables (Modo-R — Columnas)", texto_de: "Elemente / Variablen (R-Modus — Spalten)" },
          { valor: "ambos", texto: "Ambas as Dimensões (Modo-Q + Modo-R — 2 Gráficos)", texto_en: "Both Dimensions (Q-Mode + R-Mode — 2 Plots)", texto_es: "Ambas Dimensiones (Modo-Q + Modo-R — 2 Gráficos)", texto_de: "Beide Dimensionen (Q- + R-Modus — 2 Plots)" }
        ]
      });
      opcoesModelo.push({
        chave: "metodo_agrupamento",
        rotulo: "Método de Ligação (Linkage)",
        rotulo_en: "Linkage Method",
        rotulo_es: "Método de Enlace (Linkage)",
        rotulo_de: "Kopplungsmethode (Linkage)",
        padrao: "ward.D2",
        opcoes: [
          { valor: "ward.D2", texto: "Ward R Padrão (ward.D2 — Dist. Quadradas)", texto_en: "Ward Standard R (ward.D2 — Squared Dist.)", texto_es: "Ward R Estándar (ward.D2 — Dist. Cuadradas)", texto_de: "Ward Standard R (ward.D2 — Quadr. Dist.)" },
          { valor: "ward.D", texto: "Ward Statistica / SPSS (ward.D)", texto_en: "Ward Statistica / SPSS (ward.D)", texto_es: "Ward Statistica / SPSS (ward.D)", texto_de: "Ward Statistica / SPSS (ward.D)" },
          { valor: "average", texto: "UPGMA (average — Média das distâncias)", texto_en: "UPGMA (average — Average linkage)", texto_es: "UPGMA (average — Enlace promedio)", texto_de: "UPGMA (average — Durchschnittskopplung)" },
          { valor: "complete", texto: "Ligação Completa (complete)", texto_en: "Complete Linkage (complete)", texto_es: "Enlace Completo (complete)", texto_de: "Vollständige Kopplung (complete)" },
          { valor: "single", texto: "Ligação Simples (single)", texto_en: "Single Linkage (single)", texto_es: "Enlace Simple (single)", texto_de: "Einfache Kopplung (single)" },
          { valor: "mcquitty", texto: "WPGMA (mcquitty)", texto_en: "WPGMA (mcquitty)", texto_es: "WPGMA (mcquitty)", texto_de: "WPGMA (mcquitty)" }
        ]
      });
      opcoesModelo.push({
        chave: "metrica_distancia",
        rotulo: "Métrica de Distância / Dissimilaridade",
        rotulo_en: "Distance / Dissimilarity Metric",
        rotulo_es: "Métrica de Distancia / Disimilitud",
        rotulo_de: "Distanz- / Unähnlichkeitsmetrik",
        padrao: "euclidean",
        opcoes: [
          { valor: "euclidean", texto: "Euclidiana (Padrão geométrico)", texto_en: "Euclidean (Geometric standard)", texto_es: "Euclidiana (Estándar geométrico)", texto_de: "Euklidisch (Geometrischer Standard)" },
          { valor: "cor_pearson", texto: "Correlação de Pearson (1 - r)", texto_en: "Pearson Correlation (1 - r)", texto_es: "Correlación de Pearson (1 - r)", texto_de: "Pearson-Korrelation (1 - r)" },
          { valor: "cor_spearman", texto: "Correlação de Spearman (1 - ρ)", texto_en: "Spearman Correlation (1 - ρ)", texto_es: "Correlación de Spearman (1 - ρ)", texto_de: "Spearman-Korrelation (1 - ρ)" },
          { valor: "manhattan", texto: "Manhattan (City-Block)", texto_en: "Manhattan (City-Block)", texto_es: "Manhattan (City-Block)", texto_de: "Manhattan (City-Block)" },
          { valor: "canberra", texto: "Canberra (Sensível a valores próximos de zero)", texto_en: "Canberra (Sensitive near zero)", texto_es: "Canberra (Sensible cerca de cero)", texto_de: "Canberra (Sensibel nahe Null)" }
        ]
      });
      opcoesModelo.push({
        chave: "padronizar_cluster",
        rotulo: "Padronização das Variáveis",
        rotulo_en: "Variable Standardization",
        rotulo_es: "Estandarización de Variables",
        rotulo_de: "Variablenstandardisierung",
        padrao: "zscore",
        opcoes: [
          { valor: "zscore", texto: "Z-score (Média 0, DP 1 — Recomendado)", texto_en: "Z-score (Mean 0, SD 1 — Recommended)", texto_es: "Z-score (Media 0, DE 1 — Recomendado)", texto_de: "Z-Score (Mittel 0, SD 1 — Empfohlen)" },
          { valor: "nenhuma", texto: "Dados Brutos (Mesma unidade de medida)", texto_en: "Raw Data (Same measurement unit)", texto_es: "Datos Brutos (Misma unidad de medida)", texto_de: "Rohdaten (Gleiche Maßeinheit)" }
        ]
      });
      opcoesModelo.push({
        chave: "k_clusters",
        rotulo: "Número de Grupos para Corte (k)",
        rotulo_en: "Number of Clusters to Cut (k)",
        rotulo_es: "Número de Grupos para Corte (k)",
        rotulo_de: "Anzahl der Cluster-Schnitte (k)",
        padrao: "auto",
        opcoes: [
          { valor: "auto", texto: "Automático (Otimizado por Silhueta)", texto_en: "Automatic (Silhouette-optimized)", texto_es: "Automático (Optimizado por Silueta)", texto_de: "Automatisch (Silhouetten-optimiert)" },
          { valor: "2", texto: "2 Grupos (k = 2)", texto_en: "2 Clusters (k = 2)", texto_es: "2 Grupos (k = 2)", texto_de: "2 Cluster (k = 2)" },
          { valor: "3", texto: "3 Grupos (k = 3)", texto_en: "3 Clusters (k = 3)", texto_es: "3 Grupos (k = 3)", texto_de: "3 Cluster (k = 3)" },
          { valor: "4", texto: "4 Grupos (k = 4)", texto_en: "4 Clusters (k = 4)", texto_es: "4 Grupos (k = 4)", texto_de: "4 Cluster (k = 4)" },
          { valor: "5", texto: "5 Grupos (k = 5)", texto_en: "5 Clusters (k = 5)", texto_es: "5 Grupos (k = 5)", texto_de: "5 Cluster (k = 5)" },
          { valor: "6", texto: "6 Grupos (k = 6)", texto_en: "6 Clusters (k = 6)", texto_es: "6 Grupos (k = 6)", texto_de: "6 Cluster (k = 6)" }
        ]
      });
    }
    if (item.permite_modo_teste_t) {
      opcoesModelo.push({
        chave: "modo_teste_t",
        rotulo: "Modalidade do Teste t (para 2 grupos)",
        rotulo_en: "t-Test Mode (for 2 groups)",
        rotulo_es: "Modalidad de la Prueba t (para 2 grupos)",
        rotulo_de: "t-Test-Modus (für 2 Gruppen)",
        padrao: "independente",
        opcoes: [
          { valor: "independente", texto: "Amostras Independentes (Student / Welch)", texto_en: "Independent Samples (Student / Welch)", texto_es: "Muestras Independientes (Student / Welch)", texto_de: "Unabhängige Stichproben (Student / Welch)" },
          { valor: "pareado", texto: "Amostras Pareadas (Antes vs. Depois)", texto_en: "Paired Samples (Before vs. After)", texto_es: "Muestras Pareadas (Antes vs. Después)", texto_de: "Gepaarte Stichproben (Vorher vs. Nachher)" }
        ]
      });
    }
  }

  const usaPvalor = item.usa_pvalor !== undefined ? Boolean(item.usa_pvalor) : !ANALISES_SEM_PVALOR.has(id);
  const usaGrafico = item.usa_grafico !== undefined ? Boolean(item.usa_grafico) : !ANALISES_SEM_GRAFICO.has(id);
  const multiMarcador = item.permite_multi_marcadores !== undefined
    ? Boolean(item.permite_multi_marcadores)
    : ANALISES_MULTI_MARCADOR.has(id);

  return {
    ...item,
    id,
    categoria: item.categoria || id,
    categoria_en: item.categoria_en || item.categoria || id,
    categoria_es: item.categoria_es || item.categoria_en || item.categoria || id,
    categoria_de: item.categoria_de || item.categoria_en || item.categoria || id,
    nome: item.nome || id,
    nome_en: item.nome_en || item.nome || id,
    nome_es: item.nome_es || item.nome_en || item.nome || id,
    nome_de: item.nome_de || item.nome_en || item.nome || id,
    descricao: item.descricao || "",
    descricao_en: item.descricao_en || item.descricao || "",
    descricao_es: item.descricao_es || item.descricao_en || item.descricao || "",
    descricao_de: item.descricao_de || item.descricao_en || item.descricao || "",
    ajuda: item.ajuda || ajudaManual.pt || "",
    ajuda_en: item.ajuda_en || ajudaManual.en || ajudaManual.pt || "",
    ajuda_es: item.ajuda_es || ajudaManual.es || ajudaManual.en || ajudaManual.pt || "",
    ajuda_de: item.ajuda_de || ajudaManual.de || ajudaManual.en || ajudaManual.pt || "",
    usa_pvalor: usaPvalor,
    usa_grafico: usaGrafico,
    permite_multi_marcadores: multiMarcador,
    min_respostas: Number(item.min_respostas ?? 1),
    opcoes_modelo: opcoesModelo,
    campos
  };
}

function normalizarDadosPlanilha(res) {
  const caminho = res.caminho_arquivo || res.caminho || "";
  const diagLista = Array.isArray(res.diagnostico) ? res.diagnostico : [];
  const diagMapa = new Map();
  diagLista.forEach(d => {
    if (d && typeof d === "object" && d.nome) {
      diagMapa.set(String(d.nome), d);
    }
  });

  const colunasBrutas = Array.isArray(res.colunas) && res.colunas.length > 0
    ? res.colunas
    : diagLista.map(d => d.nome);

  const colunasNorm = colunasBrutas.map(c => {
    if (c && typeof c === "object" && c.nome) {
      return {
        nome: String(c.nome),
        numerica: Boolean(c.numerica),
        alerta_texto: Boolean(c.alerta_texto),
        nulos: Number(c.nulos ?? c.vazios ?? 0),
        n_unicos: Number(c.n_unicos ?? c.unicos ?? (Array.isArray(c.valores_unicos) ? c.valores_unicos.length : 0)),
        valores_unicos: Array.isArray(c.valores_unicos) ? c.valores_unicos : []
      };
    }

    const nome = String(c);
    const diag = diagMapa.get(nome) || {};
    const tipo = String(diag.tipo || "texto").toLowerCase();
    const unicos = Array.isArray(diag.valores_unicos) ? diag.valores_unicos : [];

    return {
      nome,
      numerica: tipo === "numerica",
      alerta_texto: tipo === "mista",
      nulos: Number(diag.vazios ?? 0),
      n_unicos: Number(diag.unicos ?? unicos.length),
      valores_unicos: unicos
    };
  });

  const cabecalhos = Array.isArray(res.cabecalhos) && res.cabecalhos.length > 0
    ? res.cabecalhos
    : colunasNorm.map(c => c.nome);

  let linhas = [];
  if (Array.isArray(res.linhas)) {
    linhas = res.linhas;
  } else if (Array.isArray(res.preview)) {
    linhas = res.preview.map(reg => {
      if (Array.isArray(reg)) return reg;
      if (reg && typeof reg === "object") {
        return cabecalhos.map(cab => reg[cab] ?? "");
      }
      return [];
    });
  }

  const amostraPreview = Array.isArray(res.amostra_preview) ? res.amostra_preview : linhas.slice(0, 200);
  const linhasCarregadas = res.linhas_carregadas !== undefined
    ? Boolean(res.linhas_carregadas)
    : (linhas.length > 0 || Number(res.total_linhas ?? 0) === 0);

  return {
    ...res,
    caminho,
    caminho_arquivo: caminho,
    nome_arquivo: res.nome_arquivo || (caminho ? caminho.split(/[\\/]/).pop() : "planilha"),
    abas: Array.isArray(res.abas) ? res.abas : [],
    aba_atual: res.aba_atual || "",
    total_linhas: Number(res.total_linhas ?? linhas.length),
    total_colunas: Number(res.total_colunas ?? colunasNorm.length),
    colunas: colunasNorm,
    cabecalhos,
    linhas,
    amostra_preview: amostraPreview,
    linhas_carregadas: linhasCarregadas
  };
}

async function carregarCatalogoApi() {
  const api = obterApiPython();
  if (api && typeof api.obter_catalogo === "function") {
    try {
      const lista = await api.obter_catalogo();
      if (Array.isArray(lista) && lista.length > 0) {
        catalogo = lista.map(normalizarItemCatalogo);
        catalogoCarregadoDaApi = true;
        renderizarCatalogo();
        return;
      }
    } catch (_err) {
      // Fallback abaixo se rodar fora do pywebview
    }
  }

  if (catalogo.length === 0) {
    catalogo = Object.keys(AJUDA_CARDS).map(id => normalizarItemCatalogo({
      id,
      nome: id,
      descricao: AJUDA_CARDS[id].pt,
      descricao_en: AJUDA_CARDS[id].en,
      descricao_es: AJUDA_CARDS[id].es,
      descricao_de: AJUDA_CARDS[id].de
    }));
    renderizarCatalogo();
  }
}
