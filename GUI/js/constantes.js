//========= 1. TEXTOS DE AJUDA DOS CARTÕES (GUIA 1) ==============
const AJUDA_CARDS = {
  DIC: {
    pt: "Use quando todas as parcelas experimentais forem homogêneas (casa de vegetação ou laboratório) com 1 fator qualitativo.",
    en: "Use when all experimental plots are homogeneous (greenhouse or lab) with 1 qualitative factor.",
    es: "Úselo cuando todas las parcelas experimentales sean homogéneas (invernadero o laboratorio) con 1 factor cualitativo.",
    de: "Verwenden Sie dies bei homogenen Versuchseinheiten (Gewächshaus oder Labor) mit 1 qualitativen Faktor."
  },
  DBC: {
    pt: "Use quando houver variação ambiental conhecida (declividade, luminosidade, bancadas) controlada por blocos locais.",
    en: "Use when there is known environmental variation controlled by local blocks.",
    es: "Úselo cuando exista variación ambiental conocida (pendiente, luz, mesas) controlada mediante bloques locales.",
    de: "Verwenden Sie dies bei bekannter Umweltvariation (Hang, Licht, Bänke), die durch lokale Blöcke kontrolliert wird."
  },
  DQL: {
    pt: "Use quando houver dois gradientes ambientais perpendiculares (Linhas e Colunas) e o número de repetições igual ao de tratamentos.",
    en: "Use when there are two perpendicular environmental gradients (Rows and Columns) with equal rows, columns, and treatments.",
    es: "Úselo cuando existan dos gradientes ambientales perpendiculares (Filas y Columnas) con igual número de tratamientos.",
    de: "Verwenden Sie dies bei zwei senkrechten Umweltgradienten (Zeilen und Spalten) mit gleicher Anzahl Behandlungen."
  },
  FATORIAL: {
    pt: "Use para avaliar o efeito simultâneo e a interação entre 2 ou 3 fatores em DIC ou DBC.",
    en: "Use to evaluate main effects and interactions across 2 or 3 factors in CRD or RBD.",
    es: "Úselo para evaluar efectos principales e interacciones entre 2 o 3 factores en DCA o DBCA.",
    de: "Verwenden Sie dies zur Bewertung von Haupteffekten und Wechselwirkungen zwischen 2 oder 3 Faktoren."
  },
  SUBDIVIDIDA: {
    pt: "Use quando um fator (subparcela, como épocas de coleta) for avaliado dentro de parcelas maiores (fator principal).",
    en: "Use when one factor (sub-plot, such as evaluation times) is nested inside larger main plots.",
    es: "Úselo cuando un factor (subparcela, como épocas de evaluación) esté anidado dentro de parcelas principales.",
    de: "Verwenden Sie dies, wenn ein Faktor (Kleinparzelle, z. B. Zeitpunkte) in Großparzellen geschachtelt ist."
  },
  REGRESSAO: {
    pt: "Use quando os tratamentos forem níveis quantitativos (doses, concentrações, lâminas, tempos) e você quiser ajustar curvas.",
    en: "Use when treatments are quantitative levels (doses, concentrations, rates, time) and you want to fit response curves.",
    es: "Úselo cuando los tratamientos sean niveles cuantitativos (dosis, concentraciones, tiempos) y desee ajustar curvas.",
    de: "Verwenden Sie dies bei quantitativen Faktorstufen (Dosen, Konzentrationen, Zeiten) zur Kurvenanpassung."
  },
  TUKEY: {
    pt: "Ideal para comparar todos os pares de médias entre si com controle rigoroso do erro por experimento.",
    en: "Ideal for comparing all pairs of means against each other with family-wise error control.",
    es: "Ideal para comparar todos los pares de medias entre sí con control estricto del error experimental.",
    de: "Ideal zum paarweisen Vergleich aller Mittelwerte mit strenger Kontrolle des Gesamtfehlers."
  },
  SCOTT_KNOTT: {
    pt: "Ideal quando há muitos tratamentos (ex.: genótipos ou progênies) e você precisa separá-los em grupos sem ambiguidade de letras.",
    en: "Ideal when comparing many treatments (e.g., genotypes) to partition means into distinct groups without overlapping letters.",
    es: "Ideal con muchos tratamientos (p. ej., genotipos) para separarlos en grupos distintos sin ambigüedad de letras.",
    de: "Ideal bei vielen Behandlungen (z. B. Genotypen), um Mittelwerte eindeutig ohne überlappende Buchstaben zu gruppieren."
  },
  DUNNETT: {
    pt: "Ideal quando o objetivo é comparar cada tratamento exclusivamente contra uma testemunha/controle de referência.",
    en: "Ideal when the goal is to compare each treatment exclusively against a reference control.",
    es: "Ideal cuando el objetivo es comparar cada tratamiento exclusivamente frente a un testigo o control de referencia.",
    de: "Ideal, wenn jede Behandlung ausschließlich mit einer Referenzkontrolle verglichen werden soll."
  },
  SCHEFFE: {
    pt: "Indicado para contrastes complexos entre grupos de médias com proteção conservadora contra falsos positivos.",
    en: "Suited for complex contrasts among groups of means with conservative protection against Type I errors.",
    es: "Indicado para contrastes complejos entre grupos de medias con protección conservadora frente a falsos positivos.",
    de: "Geeignet für komplexe Kontraste zwischen Mittelwertgruppen mit konservativem Schutz vor Fehlern 1. Art."
  },
  PCA: {
    pt: "Use para reduzir várias variáveis correlacionadas em componentes principais e visualizar padrões multivariados.",
    en: "Use to reduce multiple correlated variables into principal components and visualize multivariate patterns.",
    es: "Úselo para reducir múltiples variables correlacionadas en componentes principales y visualizar patrones multivariados.",
    de: "Reduziert korrelierte Variablen auf Hauptkomponenten zur Visualisierung multivariater Muster."
  },
  CORRELACAO: {
    pt: "Use para medir a força e a direção da associação linear (Pearson) ou monotônica (Spearman) entre variáveis.",
    en: "Use to measure the strength and direction of linear (Pearson) or monotonic (Spearman) associations among variables.",
    es: "Úselo para medir la fuerza y dirección de la asociación lineal (Pearson) o monótona (Spearman) entre variables.",
    de: "Misst Stärke und Richtung linearer (Pearson) oder monotoner (Spearman) Zusammenhänge zwischen Variablen."
  },
  AGRUPAMENTO: {
    pt: "Use para agrupar tratamentos ou amostras por similaridade multivariada em um dendrograma hierárquico.",
    en: "Use to group treatments or samples by multivariate similarity in a hierarchical dendrogram.",
    es: "Úselo para agrupar tratamientos o muestras por similitud multivariada en un dendrograma jerárquico.",
    de: "Gruppiert Behandlungen oder Proben nach multivariater Ähnlichkeit in einem hierarchischen Dendrogramm."
  },
  BOXPLOT: {
    pt: "Use para inspecionar quartis, mediana, média, amplitude interquartil (IQR) e possíveis outliers por grupo ou no conjunto geral.",
    en: "Use to inspect quartiles, median, mean, interquartile range (IQR), and potential outliers by group or overall.",
    es: "Úselo para inspeccionar cuartiles, mediana, media, rango intercuartílico (IQR) y posibles valores atípicos.",
    de: "Zur Inspektion von Quartilen, Median, Mittelwert, Interquartilsabstand (IQR) und Ausreißern."
  },
  NORMALIDADE: {
    pt: "Use para testar normalidade (Shapiro-Wilk), homogeneidade de variâncias (Teste F, Bartlett, Levene, Fligner-Killeen) e comparar dois grupos ou uma amostra via Teste t.",
    en: "Use to test normality (Shapiro-Wilk), variance homogeneity (F-test, Bartlett, Levene, Fligner-Killeen), and compare two groups or one sample via t-test.",
    es: "Úselo para probar normalidad (Shapiro-Wilk), homogeneidad de varianzas (F, Bartlett, Levene, Fligner-Killeen) y prueba t.",
    de: "Prüft Normalverteilung (Shapiro-Wilk), Varianzhomogenität (F, Bartlett, Levene, Fligner-Killeen) und führt t-Tests durch."
  },
  DESCRITIVA: {
    pt: "Use para obter média, erro padrão, desvio padrão, CV%, quartis, intervalo de confiança e normalidade.",
    en: "Use to compute mean, standard error, standard deviation, CV%, quartiles, confidence interval, and normality.",
    es: "Úselo para obtener media, error estándar, desviación estándar, CV%, cuartiles, intervalo de confianza y normalidad.",
    de: "Berechnet Mittelwert, Standardfehler, Standardabweichung, VK%, Quartile, Konfidenzintervall und Normalität."
  }
};


//========= 2. TEMAS DE CORES E IDIOMAS COM BANDEIRAS SVG ==============
const TEMAS_EASYR = [
  {
    id: "student",
    classe: "theme-student",
    nome: "Student",
    sub: { pt: "Padrão · Preto, Verde Neon e Branco", en: "Default · Black, Neon Green & White", es: "Predeterminado · Negro, Verde Neón y Blanco", de: "Standard · Schwarz, Neongrün & Weiß" },
    swatches: ["#0B0F0D", "#39FF14", "#F4FAF6"]
  },
  {
    id: "amber",
    classe: "theme-amber",
    nome: "Horizonte Âmbar",
    nome_en: "Amber Horizon",
    nome_es: "Horizonte Ámbar",
    nome_de: "Bernstein-Horizont",
    sub: { pt: "Escuro quente · Dunas e Ouro", en: "Warm dark · Dunes & Gold", es: "Oscuro cálido · Dunas y Oro", de: "Warm dunkel · Dünen & Gold" },
    swatches: ["#2B1F16", "#F2A33A", "#F3CF8F"]
  },
  {
    id: "light",
    classe: "",
    nome: "Claro Smooth",
    nome_en: "Light Smooth",
    nome_es: "Claro Suave",
    nome_de: "Hell Sanft",
    sub: { pt: "Claro suave · Areia e Marrom", en: "Soft light · Sand & Umber", es: "Claro suave · Arena y Marrón", de: "Sanft hell · Sand & Braun" },
    swatches: ["#FCF7EC", "#F2A33A", "#503C2C"]
  },
  {
    id: "future-vision",
    classe: "theme-future-vision",
    nome: "Future Vision",
    sub: { pt: "Carmesim, Rosa e Creme", en: "Crimson, Rose & Cream", es: "Carmesí, Rosa y Crema", de: "Karmesin, Rosa & Creme" },
    swatches: ["#CB0023", "#FF8FA6", "#FDF6EC"]
  },
  {
    id: "kinetic",
    classe: "theme-kinetic",
    nome: "Kinetic",
    sub: { pt: "Roxo Profundo, Violeta e Lavanda", en: "Deep Purple, Violet & Lavender", es: "Púrpura Profundo, Violeta y Lavanda", de: "Tiefviolett, Purpur & Lavendel" },
    swatches: ["#430B57", "#8D31B0", "#EEC5FD"]
  },
  {
    id: "swimmer",
    classe: "theme-swimmer",
    nome: "Swimmer",
    sub: { pt: "Terracota, Brasa e Água-marinha", en: "Terracotta, Ember & Aqua", es: "Terracota, Brasa y Aguamarina", de: "Terrakotta, Glut & Aqua" },
    swatches: ["#CE3D10", "#511102", "#93E7E7"]
  },
  {
    id: "solsticio",
    classe: "theme-solsticio",
    nome: "Solstício",
    nome_en: "Solstice",
    nome_es: "Solsticio",
    nome_de: "Sonnenwende",
    sub: { pt: "Vinho, Laranja Solar e Ouro Velho", en: "Wine, Solar Orange & Antique Gold", es: "Vino, Naranja Solar y Oro Viejo", de: "Weinrot, Solarorange & Altgold" },
    swatches: ["#30011B", "#ED4610", "#B07D11"]
  },
  {
    id: "tokyo-ghoul",
    classe: "theme-tokyo-ghoul",
    nome: "CyberTokyo",
    sub: { pt: "Preto, Vermelho Carmesim e Branco", en: "Black, Crimson Red & Crisp White", es: "Negro, Rojo Carmesí y Blanco", de: "Schwarz, Karmesinrot & Weiß" },
    swatches: ["#090708", "#E01E37", "#F7F4F5"]
  },
  {
    id: "cyberpunk",
    classe: "theme-cyberpunk",
    nome: "CyberFuture",
    sub: { pt: "Preto Profundo, Vermelho Neon e Branco", en: "Deep Black, Neon Red & Soft White", es: "Negro Profundo, Rojo Neón y Blanco", de: "Tiefschwarz, Neonrot & Sanftweiß" },
    swatches: ["#050508", "#FF1744", "#F2EFF5"]
  },
  {
    id: "cherry",
    classe: "theme-cherry",
    nome: "Ipê",
    nome_en: "Pink Ipê",
    nome_es: "Ipê Rosa",
    nome_de: "Rosa Ipê",
    sub: { pt: "Ipê Rosa, Pétala Clara e Casca Escura", en: "Pink Ipê, Soft Petal & Dark Bark", es: "Ipê Rosa, Pétalo Claro y Corteza Oscura", de: "Rosa Ipê, Blütenblatt & Dunkle Rinde" },
    swatches: ["#2B1321", "#FF7BC0", "#FFF1F8"]
  }
];

const ESTILOS_EASYR = [
  {
    id: "simples",
    classe: "style-simples",
    icone: "◻️",
    nome: { pt: "Simples (Padrão)", en: "Simple (Default)", es: "Simple (Predeterminado)", de: "Schlicht (Standard)" },
    sub: { pt: "Reto, limpo e sem ornamentos extras", en: "Clean, straight and minimal", es: "Recto, limpio y sin adornos", de: "Geradlinig, klar und schlicht" }
  },
  {
    id: "neon",
    classe: "style-neon",
    icone: "✨",
    nome: { pt: "Neon", en: "Neon", es: "Neón", de: "Neon" },
    sub: { pt: "Brilho neon sutil nas bordas e botões", en: "Subtle neon edge glow on cards & buttons", es: "Brillo neón sutil en bordes y botones", de: "Dezenter Neon-Glanz an Rändern & Buttons" }
  }
];

const EFEITOS_EASYR = [
  {
    id: "nenhum",
    classe: "",
    icone: "○",
    nome: { pt: "Nenhum (Desativado)", en: "None (Off)", es: "Ninguno (Desactivado)", de: "Keiner (Aus)" },
    sub: { pt: "Fundo estático sem partículas animadas", en: "Static background with zero animation", es: "Fondo estático sin partículas", de: "Statischer Hintergrund ohne Animation" }
  },
  {
    id: "selva",
    classe: "fx-selva",
    icone: "🍃",
    nome: { pt: "Selva", en: "Jungle", es: "Selva", de: "Dschungel" },
    sub: { pt: "Chuva suave de folhas verdes pelo fundo", en: "Gentle falling green leaves", es: "Lluvia suave de hojas verdes", de: "Sanfter grüner Blätterregen" }
  },
  {
    id: "ipe_rosa",
    classe: "fx-ipe-rosa",
    icone: "🌸",
    nome: { pt: "Ipê Rosa", en: "Pink Ipê", es: "Ipê Rosa", de: "Rosa Ipê" },
    sub: { pt: "Chuva suave de pétalas de ipê rosa", en: "Gentle falling pink blossom petals", es: "Lluvia suave de pétalos de ipê rosa", de: "Sanfter rosa Blütenblätterregen" }
  },
  {
    id: "neon",
    classe: "fx-neon",
    icone: "💠",
    nome: { pt: "Neon", en: "Neon", es: "Neón", de: "Neon" },
    sub: { pt: "Pulso luminoso discreto e partículas neon", en: "Subtle neon pulse and floating light motes", es: "Pulso luminoso sutil y partículas neón", de: "Sanftes Neon-Pulsieren & Lichtpunkte" }
  },
  {
    id: "cyberz",
    classe: "fx-cyberz",
    icone: "⚡",
    nome: { pt: "CyberZ", en: "CyberZ", es: "CyberZ", de: "CyberZ" },
    sub: { pt: "Glitch digital vermelho", en: "Red digital glitch", es: "Glitch digital rojo", de: "Roter Digital-Glitch" }
  },
  {
    id: "dishonored",
    classe: "fx-dishonored",
    icone: "🌫️",
    nome: { pt: "Void", en: "Void", es: "Void", de: "Void" },
    sub: { pt: "Nuvens sombrias e névoa negra flutuante", en: "Drifting dark Void smoke clouds", es: "Nubes oscuras y niebla negra flotante", de: "Schwebende dunkle Void-Rauchwolken" }
  }
];

const IDIOMAS_EASYR = [
  {
    codigo: "pt",
    nome: "Português (BR)",
    curto: "PT",
    bandeiraSvg: `<svg class="bandeira-svg" viewBox="0 0 28 20"><rect width="28" height="20" fill="#009B3A"/><polygon points="14,2 25,10 14,18 3,10" fill="#FFDF00"/><circle cx="14" cy="10" r="4.3" fill="#002776"/><path d="M10.1,9.3 Q14,7.8 17.9,10.6" fill="none" stroke="#FFFFFF" stroke-width="0.9"/></svg>`
  },
  {
    codigo: "en",
    nome: "English (UK)",
    curto: "EN",
    bandeiraSvg: `<svg class="bandeira-svg" viewBox="0 0 28 20"><rect width="28" height="20" fill="#012169"/><path d="M0,0 L28,20 M28,0 L0,20" stroke="#FFFFFF" stroke-width="3.4"/><path d="M0,0 L28,20 M28,0 L0,20" stroke="#C8102E" stroke-width="1.6"/><path d="M14,0 V20 M0,10 H28" stroke="#FFFFFF" stroke-width="5.2"/><path d="M14,0 V20 M0,10 H28" stroke="#C8102E" stroke-width="3"/></svg>`
  },
  {
    codigo: "es",
    nome: "Español (ES)",
    curto: "ES",
    bandeiraSvg: `<svg class="bandeira-svg" viewBox="0 0 28 20"><rect width="28" height="20" fill="#AA151B"/><rect y="5" width="28" height="10" fill="#F1BF00"/><rect x="6.5" y="7.2" width="3.2" height="5.4" rx="0.6" fill="#AA151B"/></svg>`
  },
  {
    codigo: "de",
    nome: "Deutsch (DE)",
    curto: "DE",
    bandeiraSvg: `<svg class="bandeira-svg" viewBox="0 0 28 20"><rect width="28" height="6.67" y="0" fill="#000000"/><rect width="28" height="6.67" y="6.67" fill="#DD0000"/><rect width="28" height="6.67" y="13.33" fill="#FFCE00"/></svg>`
  }
];


//========= 3. CONSTANTES E CONFIGURAÇÕES GLOBAIS ==============
const STORAGE_PRESETS_KEY = "easyr_presets_grafico_v2";
const STORAGE_PREFS_PADRAO_KEY = "easyr_preferencias_padrao_v2";
const GUIAS = [1, 2, 3, 4, 5];
const TAMANHO_PAGINA_TABELA = 250;

const ANALISES_SEM_PVALOR = new Set(["PCA", "AGRUPAMENTO", "BOXPLOT", "DESCRITIVA"]);
const ANALISES_SEM_GRAFICO = new Set(["DESCRITIVA"]);
const ANALISES_MULTI_MARCADOR = new Set(["FATORIAL", "SUBDIVIDIDA", "REGRESSAO", "PCA", "AGRUPAMENTO"]);

const MARCADORES_PCH = [
  { pch: 16, simbolo: "●", nome: "Bolinha", nome_en: "Circle", nome_es: "Círculo", nome_de: "Kreis" },
  { pch: 17, simbolo: "▲", nome: "Triângulo", nome_en: "Triangle", nome_es: "Triángulo", nome_de: "Dreieck" },
  { pch: 15, simbolo: "■", nome: "Quadrado", nome_en: "Square", nome_es: "Cuadrado", nome_de: "Quadrat" },
  { pch: 18, simbolo: "◆", nome: "Losango", nome_en: "Diamond", nome_es: "Rombo", nome_de: "Raute" },
  { pch: 1,  simbolo: "○", nome: "Bolinha V.", nome_en: "Open Circle", nome_es: "Círculo Ab.", nome_de: "Kreis offen" },
  { pch: 2,  simbolo: "△", nome: "Triâng. V.", nome_en: "Open Tri.", nome_es: "Triáng. Ab.", nome_de: "Dreieck off." },
  { pch: 0,  simbolo: "□", nome: "Quadr. V.", nome_en: "Open Sq.", nome_es: "Cuadr. Ab.", nome_de: "Quadrat off." },
  { pch: 4,  simbolo: "✕", nome: "Xis", nome_en: "Cross", nome_es: "Cruz", nome_de: "Kreuz" }
];

function criarConfigGraficoPadrao() {
  return {
    tema: "classic",
    grid: "none",
    fundo: "white",
    ancorar_zero: true,
    fonte_familia: "sans",
    fonte_tamanho: 12,
    cor_texto: "#000000",
    angulo_x: 0,
    barra_erro: "se",
    mostrar_letras: true,
    rotulo_dunnett_controle: "excel",
    mostrar_pontos: false,
    ponto_forma: 16,
    ponto_formas: [16],
    ponto_cor_modo: "texto",
    reg_equacao: true,
    reg_ic: true,
    reg_linetype: true,
    multi_rotulos: true,
    pca_elipse: true,
    titulo_grafico: "",
    sem_titulo: false,
    legenda: "top",
    salvar_graficos: true,
    pasta_graficos: "Graficos_EasyR",
    exportacao: "300_png",
    exportar_tabelas: "none",
    rotulo_x: "",
    rotulo_y: "",
    x_min: "",
    x_max: "",
    y_min: "",
    y_max: "",
    passo_x: 0,
    passo_y: 0
  };
}

const CAMPOS_FORMULARIO_GRAFICO = {
  "cfg-tema": "tema",
  "cfg-grid": "grid",
  "cfg-fundo": "fundo",
  "cfg-ancorar-zero": "ancorar_zero",
  "cfg-fonte-familia": "fonte_familia",
  "cfg-fonte-tamanho": "fonte_tamanho",
  "cfg-cor-texto": "cor_texto",
  "cfg-angulo-x": "angulo_x",
  "cfg-barra-erro": "barra_erro",
  "cfg-mostrar-letras": "mostrar_letras",
  "cfg-dunnett-ctrl": "rotulo_dunnett_controle",
  "cfg-mostrar-pontos": "mostrar_pontos",
  "cfg-ponto-cor": "ponto_cor_modo",
  "cfg-reg-equacao": "reg_equacao",
  "cfg-reg-ic": "reg_ic",
  "cfg-reg-linetype": "reg_linetype",
  "cfg-multi-rotulos": "multi_rotulos",
  "cfg-pca-elipse": "pca_elipse",
  "cfg-titulo-grafico": "titulo_grafico",
  "cfg-legenda": "legenda",
  "cfg-salvar-graficos": "salvar_graficos",
  "cfg-pasta-graficos": "pasta_graficos",
  "cfg-exportacao": "exportacao",
  "cfg-exportar-tabelas": "exportar_tabelas",
  "cfg-rotulo-x": "rotulo_x",
  "cfg-rotulo-y": "rotulo_y",
  "cfg-x-min": "x_min",
  "cfg-x-max": "x_max",
  "cfg-y-min": "y_min",
  "cfg-y-max": "y_max",
  "cfg-passo-x": "passo_x",
  "cfg-passo-y": "passo_y"
};

const SWATCHES_BASE = [
  "#000000", "#1C1C1C", "#383838", "#555555", "#717171", "#8E8E8E",
  "#AAAAAA", "#C6C6C6", "#DCDCDC", "#EBEBEB", "#F5F5F5", "#FFFFFF",
  "#503C2C", "#8C5832", "#C86D1F", "#F2A33A", "#F3CF8F", "#2E7D32",
  "#1B5E20", "#00838F", "#1565C0", "#283593", "#6A1B9A", "#AD1457"
];

const LABELS_RESUMO_GRAFICO = {
  pt: {
    tema: { classic: "Clássico (theme_classic)", bw: "Caixa Fechada (theme_bw)", minimal: "Minimalista (theme_minimal)", light: "Claro Suave (theme_light)" },
    grid: { none: "Sem grade", major_y: "Horizontais principais", major: "Principais (X e Y)", both: "Grade completa" },
    barra_erro: { se: "Erro Padrão (EPM)", sd: "Desvio Padrão (DP)", ci: "IC 95%", none: "Oculta" },
    legenda: { top: "Topo", bottom: "Base", left: "Esquerda", right: "Direita", none: "Oculta" },
    exportacao: { "300_png": "PNG 300 DPI", "600_png": "PNG 600 DPI", "600_tiff": "TIFF 600 DPI", "pdf": "PDF Vetorial" },
    exportar_tabelas: { none: "Não exportar", xlsx: "Excel (.xlsx)", csv: "CSV (.csv)" }
  },
  en: {
    tema: { classic: "Classic (theme_classic)", bw: "Boxed (theme_bw)", minimal: "Minimal (theme_minimal)", light: "Light (theme_light)" },
    grid: { none: "No grid", major_y: "Major horizontal", major: "Major (X & Y)", both: "Full grid" },
    barra_erro: { se: "Standard Error (SEM)", sd: "Standard Deviation (SD)", ci: "95% CI", none: "Hidden" },
    legenda: { top: "Top", bottom: "Bottom", left: "Left", right: "Right", none: "Hidden" },
    exportacao: { "300_png": "PNG 300 DPI", "600_png": "PNG 600 DPI", "600_tiff": "TIFF 600 DPI", "pdf": "Vector PDF" },
    exportar_tabelas: { none: "Do not export", xlsx: "Excel (.xlsx)", csv: "CSV (.csv)" }
  },
  es: {
    tema: { classic: "Clásico (theme_classic)", bw: "Caja Cerrada (theme_bw)", minimal: "Minimalista (theme_minimal)", light: "Claro Suave (theme_light)" },
    grid: { none: "Sin cuadrícula", major_y: "Horizontales principales", major: "Principales (X e Y)", both: "Cuadrícula completa" },
    barra_erro: { se: "Error Estándar (EE)", sd: "Desviación Estándar (DE)", ci: "IC 95%", none: "Oculta" },
    legenda: { top: "Arriba", bottom: "Abajo", left: "Izquierda", right: "Derecha", none: "Oculta" },
    exportacao: { "300_png": "PNG 300 DPI", "600_png": "PNG 600 DPI", "600_tiff": "TIFF 600 DPI", "pdf": "PDF Vectorial" },
    exportar_tabelas: { none: "No exportar", xlsx: "Excel (.xlsx)", csv: "CSV (.csv)" }
  },
  de: {
    tema: { classic: "Klassisch (theme_classic)", bw: "Rahmen (theme_bw)", minimal: "Minimal (theme_minimal)", light: "Hell (theme_light)" },
    grid: { none: "Kein Gitter", major_y: "Haupt-Horizontal", major: "Haupt (X & Y)", both: "Vollständiges Gitter" },
    barra_erro: { se: "Standardfehler (SE)", sd: "Standardabweichung (SD)", ci: "95%-KI", none: "Ausgeblendet" },
    legenda: { top: "Oben", bottom: "Unten", left: "Links", right: "Rechts", none: "Ausgeblendet" },
    exportacao: { "300_png": "PNG 300 DPI", "600_png": "PNG 600 DPI", "600_tiff": "TIFF 600 DPI", "pdf": "Vektor-PDF" },
    exportar_tabelas: { none: "Nicht exportieren", xlsx: "Excel (.xlsx)", csv: "CSV (.csv)" }
  }
};


//========= 4. ESTADO GLOBAL DA APLICAÇÃO ==============
let catalogo = [];
let presetsGraficos = [1, 2, 3].map(n => ({ nome: `Personalizado ${n}`, config: null, paleta: null }));
let presetAtivo = null;
let presetEditando = null;
let seletorCoresInicializado = false;
let appInicializado = false;
let catalogoCarregadoDaApi = false;

let estado = {
  idioma: "pt",
  idiomaScriptGerado: "pt",
  tema: "student",
  estilo: "simples",
  efeito: "nenhum",
  efeitoIntensidade: 50,
  somAtivo: true,
  somVolume: 20,
  analiseAtual: null,
  dados: null,
  mostrarTabela: false,
  paginaTabela: 1,
  mostrarTodasLinhasTabela: false,
  opcoesModelo: {},
  fatoresSelecionados: {},
  varsSelecionadas: new Set(),
  alfa: 0.05,
  paletaGraficos: ["#F2A33A", "#503C2C", "#2E7D6B", "#3B6998", "#C84B31"],
  indiceCorAtiva: 0,
  matizAtual: 34,
  satAtual: 0.76,
  valAtual: 0.95,
  graficoConfig: criarConfigGraficoPadrao()
};
