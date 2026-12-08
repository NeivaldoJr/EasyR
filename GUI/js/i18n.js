//========= 1. DICIONÁRIO PRINCIPAL DA INTERFACE (PT / EN / ES / DE) ==============
const TEXTOS_UI = {
  pt: {
    btn_aparencia: "Aparência",
    btn_nova_analise: "+ Nova Análise",
    topos: { 1: "Seleção de Análise", 2: "Conexão e Leitura de Dados", 3: "Mapeamento de Variáveis", 4: "Parâmetros e Estúdio Gráfico", 5: "Script R Gerado" },
    g1_titulo: "Escolha a Análise Estatística",
    g1_sub: "Selecione o delineamento experimental, teste de comparação de médias ou análise exploratória.",
    g2_sub: "Selecione a planilha (.xlsx, .xls, .ods ou .csv) e escolha a aba correspondente ao conjunto de dados.",
    btn_abrir_planilha: "Selecionar Planilha (.xlsx / .xls / .ods / .csv)",
    btn_planilha_modelo: "Baixar Planilha Modelo (.xlsx)",
    alerta_modelo_salvo: "Planilha modelo salva em:",
    arq_nenhum: "Nenhum arquivo selecionado",
    arq_aguardando: "Aguardando conexão com planilha",
    lbl_vis_dados: "Visualizar dados",
    lbl_aba: "Aba:",
    ph_vazio_t: "Nenhuma planilha carregada",
    ph_vazio_p: 'A visualização inicia desligada por padrão. Marque "Visualizar dados" acima caso queira inspecionar a tabela.',
    ph_desligada_t: "Pré-visualização desligada",
    btn_trocar_analise: "← Trocar Análise",
    btn_ir_vars: "Continuar para Variáveis →",
    g3_sub: "Defina as colunas estruturais e marque todas as variáveis resposta da análise.",
    h4_fatores: "Fatores e Estrutura",
    h4_respostas: "Variáveis Resposta",
    btn_limpar: "Limpar",
    btn_marcar_num: "Marcar Numéricas",
    btn_voltar_planilha: "← Voltar para Planilha",
    btn_ir_param: "Parâmetros da Análise →",
    g4_desc_ambos: "Defina o nível de significância (α), a paleta de cores e os detalhes científicos das figuras.",
    g4_desc_alfa: "Defina o nível de significância (α) para o teste de hipóteses e comparação de médias.",
    g4_desc_graf: "Análise exploratória sem teste de hipóteses (sem α). Personalize as cores, eixos, fonte e resolução das figuras.",
    g4_desc_tab: "Esta análise gera tabelas estatísticas completas sem figuras.",
    h4_alfa: "Nível de Significância (α)",
    lbl_alfa_custom: "Valor personalizado:",
    h4_paleta: "Paleta de Cores",
    h4_acabamento: "Acabamento Científico do Gráfico",
    btn_padrao_artigo: "Padrão Artigo",
    btn_salvar_padrao: "Salvar Padrão",
    btn_padrao_salvo: "Padrão Salvo ✓",
    btn_sem_titulo: "Sem título",
    btn_procurar_pasta: "Escolher...",
    h4_preview_vivo: "Pré-visualização ao Vivo",
    preview_rodape_nota: "Os modelos acima servem apenas para visualização estética. Para executar outra análise estatística, clique em \"+ Nova Análise\".",
    btn_voltar_vars: "← Voltar para Variáveis",
    btn_gerar_r: "Gerar Código R →",
    g5_sub: "O código abaixo pode ser editado diretamente aqui antes de copiar para o R ou RStudio ou salvar em arquivo.",
    h4_resumo: "Resumo da Configuração",
    h4_codigo_r: "Código R",
    btn_copiar: "Copiar Código",
    btn_copiado: "Copiado!",
    btn_salvar_r: "Salvar (.R)",
    btn_ajustar_param: "← Ajustar Parâmetros",
    sel_coluna: "— Selecione uma coluna —",
    sel_nenhuma: "(Nenhuma)",
    sel_ctrl: "— Escolha qual nível é o Controle —",
    sel_ctrl_antes: "— Selecione primeiro a Coluna de Tratamento —",
    lbl_ctrl_dunnett: "Tratamento Controle / Testemunha",
    sem_fatores: "Esta análise não exige colunas de fatores; marque apenas as variáveis resposta ao lado.",
    alerta_sem_planilha: "Selecione uma planilha antes de continuar.",
    alerta_fator_obrig: "Selecione a coluna correspondente a:",
    alerta_dunnett_ctrl: "Selecione qual nível é o Tratamento Controle / Testemunha para o teste de Dunnett.",
    alerta_min_resp: "Selecione pelo menos {n} variável(is) resposta antes de prosseguir.",
    alerta_salvo: "Script salvo em:",
    alerta_erro_gerar: "Não foi possível gerar o código R.",
    aviso_sem_grafico_html: "Esta análise gera apenas tabelas estatísticas descritivas (sem figuras). Ajuste o nível de significância se aplicável e clique em <strong>Gerar Código R</strong>.",
    aviso_passo_html: "<strong>Aviso sobre o intervalo dos eixos (0 = Automático):</strong> O valor do intervalo segue exatamente a <strong>unidade dos seus dados</strong> (ex.: use <strong>0.5</strong> ou <strong>1</strong> para escalas de 0 a 6; use <strong>100</strong> para escalas de 0 a 1000). Evite intervalos muito pequenos em escalas grandes para não sobrepor números no eixo.",
    aviso_escala_html: "<strong>Aviso sobre limites manuais de X e Y:</strong> O recomendado é deixar os campos em branco (<strong>Automático</strong>) para que o EasyR calcule as margens ideais. Caso você defina um valor <strong>máximo muito baixo</strong> (ou mínimo muito alto), barras, pontos, curvas ou letras poderão ser cortados na área visível do gráfico.",
    aviso_visual_html: "<strong>Aviso sobre acabamento visual:</strong> Dependendo da quantidade de tratamentos ou do comprimento dos textos, podem ocorrer pequenos defeitos de alinhamento ou cortes nas bordas da imagem gerada no R. Sugere-se manter os <strong>nomes dos tratamentos, fatores e rótulos pequenos</strong> para evitar cortes nos eixos e legendas.",
    ph_titulo_auto: "Automático (ex.: Tukey - Altura)",
    ph_titulo_oculto: "Título oculto na figura",
    ph_eixo_x: "Automático (coluna da planilha)",
    ph_eixo_y: "Automático (variável resposta)",
    ph_lim_min: "Mín (Auto)",
    ph_lim_max: "Máx (Auto)",
    ap_titulo: "Aparência do EasyR",
    ap_tab_cores: "Cores",
    ap_tab_estilos: "Estilos",
    ap_tab_efeitos: "Efeitos",
    ap_estilos_titulo: "Estilos estáticos (Fundo e botões)",
    ap_som_titulo: "Sons discretos de clique",
    ap_som_desc: "Reproduz um feedback sonoro suave ao clicar em botões e cartões.",
    ap_som_vol: "Volume",
    ap_som_on: "Ativado",
    ap_som_off: "Desativado",
    ap_efeitos_titulo: "Efeitos visuais de fundo",
    ap_efeito_int: "Intensidade",
    modal_video_txt: "Assista a tutoriais passo a passo para aprender a importar suas planilhas e gerar seus scripts no EasyR com segurança.",
    link_playlist_yt: "https://youtube.com/playlist?list=PLPdS_qTH3Atk&si=unF8RU2L60dwgAFw",
    modal_contato_txt: "Dúvidas, sugestões de novas análises estatísticas ou parcerias acadêmicas? Entre em contato pelo e-mail abaixo! Caso queira saber mais sobre minha persona acesse meu Currículo Lattes.",
    modal_licenca_txt: "EasyR (Versão Beta) — Copyright © 2026 Neivaldo Messias M. Ribeiro Júnior. Este software é livre e de código aberto, distribuído sem fins lucrativos à comunidade acadêmica sob a licença GNU GPL-3.0 (sem garantias)."
  },
  en: {
    btn_aparencia: "Appearance",
    btn_nova_analise: "+ New Analysis",
    topos: { 1: "Analysis Selection", 2: "Data Connection & Import", 3: "Variable Mapping", 4: "Parameters & Graphic Studio", 5: "Generated R Script" },
    g1_titulo: "Choose Statistical Analysis",
    g1_sub: "Select the experimental design, mean comparison test, polynomial regression, or exploratory analysis.",
    g2_sub: "Select a spreadsheet (.xlsx, .xls, .ods or .csv) and choose the worksheet containing your dataset.",
    btn_abrir_planilha: "Select Spreadsheet (.xlsx / .xls / .ods / .csv)",
    btn_planilha_modelo: "Download Sample Sheet (.xlsx)",
    alerta_modelo_salvo: "Sample spreadsheet saved to:",
    arq_nenhum: "No file selected",
    arq_aguardando: "Waiting for spreadsheet connection",
    lbl_vis_dados: "Preview data",
    lbl_aba: "Sheet:",
    ph_vazio_t: "No spreadsheet loaded",
    ph_vazio_p: 'Preview starts disabled by default. Check "Preview data" above if you want to inspect the table.',
    ph_desligada_t: "Data preview disabled",
    btn_trocar_analise: "← Change Analysis",
    btn_ir_vars: "Continue to Variables →",
    g3_sub: "Assign structural factor columns and check all response variables for the analysis.",
    h4_fatores: "Factors & Structure",
    h4_respostas: "Response Variables",
    btn_limpar: "Clear",
    btn_marcar_num: "Select Numeric",
    btn_voltar_planilha: "← Back to Spreadsheet",
    btn_ir_param: "Analysis Parameters →",
    g4_desc_ambos: "Set the significance level (α), color palette, and scientific figure details.",
    g4_desc_alfa: "Set the significance level (α) for hypothesis testing and mean comparisons.",
    g4_desc_graf: "Exploratory analysis without hypothesis testing (no α). Customize colors, axes, fonts, and export resolution.",
    g4_desc_tab: "This analysis outputs complete statistical tables without figures.",
    h4_alfa: "Significance Level (α)",
    lbl_alfa_custom: "Custom value:",
    h4_paleta: "Color Palette",
    h4_acabamento: "Scientific Chart Styling",
    btn_padrao_artigo: "Journal Default",
    btn_salvar_padrao: "Save Default",
    btn_padrao_salvo: "Default Saved ✓",
    btn_sem_titulo: "No title",
    btn_procurar_pasta: "Browse...",
    h4_preview_vivo: "Live Preview",
    preview_rodape_nota: "The models above are for visual preview only. To run a different statistical analysis, click \"+ New Analysis\".",
    btn_voltar_vars: "← Back to Variables",
    btn_gerar_r: "Generate R Code →",
    g5_sub: "You can edit the generated code directly below before copying to R or RStudio or saving as a file.",
    h4_resumo: "Configuration Summary",
    h4_codigo_r: "R Code",
    btn_copiar: "Copy Code",
    btn_copiado: "Copied!",
    btn_salvar_r: "Save (.R)",
    btn_ajustar_param: "← Adjust Parameters",
    sel_coluna: "— Select a column —",
    sel_nenhuma: "(None)",
    sel_ctrl: "— Choose which level is the Control —",
    sel_ctrl_antes: "— Select the Treatment column first —",
    lbl_ctrl_dunnett: "Control / Check Treatment",
    sem_fatores: "This analysis requires no factor columns; simply check the response variables on the right.",
    alerta_sem_planilha: "Please select a spreadsheet before continuing.",
    alerta_fator_obrig: "Please select the column corresponding to:",
    alerta_dunnett_ctrl: "Select which level is the Control / Check Treatment for Dunnett's test.",
    alerta_min_resp: "Select at least {n} response variable(s) before proceeding.",
    alerta_salvo: "Script saved to:",
    alerta_erro_gerar: "Could not generate the R script.",
    aviso_sem_grafico_html: "This analysis generates descriptive statistical tables only (no figures). Adjust the significance level if applicable and click <strong>Generate R Code</strong>.",
    aviso_passo_html: "<strong>Axis interval notice (0 = Automatic):</strong> The step value follows the exact <strong>unit of your dataset</strong> (e.g., use <strong>0.5</strong> or <strong>1</strong> for 0–6 scales; use <strong>100</strong> for 0–1000 scales). Avoid tiny steps on large scales to prevent overlapping axis labels.",
    aviso_escala_html: "<strong>Manual X & Y axis limits notice:</strong> Leaving these fields blank (<strong>Automatic</strong>) is recommended so EasyR computes optimal margins. Setting a <strong>maximum too low</strong> (or minimum too high) may clip bars, points, curves, or letters from the visible plot area.",
    aviso_visual_html: "<strong>Visual layout notice:</strong> Depending on the number of treatments or label length, minor alignment overlaps or border clipping may occur in R. Keep <strong>treatment, factor, and axis labels short</strong> to avoid clipping.",
    ph_titulo_auto: "Automatic (e.g., Tukey - Height)",
    ph_titulo_oculto: "Title hidden on figure",
    ph_eixo_x: "Automatic (spreadsheet column)",
    ph_eixo_y: "Automatic (response variable)",
    ph_lim_min: "Min (Auto)",
    ph_lim_max: "Max (Auto)",
    ap_titulo: "EasyR Appearance",
    ap_tab_cores: "Colors",
    ap_tab_estilos: "Styles",
    ap_tab_efeitos: "Effects",
    ap_estilos_titulo: "Static styles (Background & buttons)",
    ap_som_titulo: "Subtle click sounds",
    ap_som_desc: "Plays a soft tactile sound when clicking buttons and cards.",
    ap_som_vol: "Volume",
    ap_som_on: "Enabled",
    ap_som_off: "Disabled",
    ap_efeitos_titulo: "Ambient background effects",
    ap_efeito_int: "Intensity",
    modal_video_txt: "Watch step-by-step video tutorials to learn how to import your spreadsheets and generate R scripts in EasyR safely.",
    link_playlist_yt: "https://youtube.com/playlist?list=PLPdS_qTH3Atk&si=unF8RU2L60dwgAFw",
    modal_contato_txt: "Questions, suggestions for new statistical analyses, or academic partnerships? Contact me at the e-mail below! To learn more about my background, visit my Lattes CV.",
    modal_licenca_txt: "EasyR (Beta Version) — Copyright © 2026 Neivaldo Messias M. Ribeiro Júnior. Free and open-source software distributed without warranty under the GNU GPL-3.0 license."
  },
  es: {
    btn_aparencia: "Apariencia",
    btn_nova_analise: "+ Nuevo Análisis",
    topos: { 1: "Selección de Análisis", 2: "Conexión y Lectura de Datos", 3: "Mapeo de Variables", 4: "Parámetros y Estudio Gráfico", 5: "Script R Generado" },
    g1_titulo: "Elija el Análisis Estadístico",
    g1_sub: "Seleccione el diseño experimental, prueba de comparación de medias, regresión o análisis exploratorio.",
    g2_sub: "Seleccione una hoja de cálculo (.xlsx, .xls, .ods o .csv) y elija la pestaña de sus datos.",
    btn_abrir_planilha: "Seleccionar Hoja (.xlsx / .xls / .ods / .csv)",
    btn_planilha_modelo: "Descargar Hoja Modelo (.xlsx)",
    alerta_modelo_salvo: "Hoja modelo guardada en:",
    arq_nenhum: "Ningún archivo seleccionado",
    arq_aguardando: "Esperando conexión con hoja de cálculo",
    lbl_vis_dados: "Ver datos",
    lbl_aba: "Hoja:",
    ph_vazio_t: "Ninguna hoja cargada",
    ph_vazio_p: 'La vista previa inicia desactivada por defecto. Marque "Ver datos" arriba si desea inspeccionar la tabla.',
    ph_desligada_t: "Vista previa desactivada",
    btn_trocar_analise: "← Cambiar Análisis",
    btn_ir_vars: "Continuar a Variables →",
    g3_sub: "Defina las columnas de factores y marque todas las variables respuesta del análisis.",
    h4_fatores: "Factores y Estructura",
    h4_respostas: "Variables Respuesta",
    btn_limpar: "Limpiar",
    btn_marcar_num: "Marcar Numéricas",
    btn_voltar_planilha: "← Volver a la Hoja",
    btn_ir_param: "Parámetros del Análisis →",
    g4_desc_ambos: "Defina el nivel de significancia (α), la paleta de colores y el acabado científico de las figuras.",
    g4_desc_alfa: "Defina el nivel de significancia (α) para las pruebas de hipótesis y comparación de medias.",
    g4_desc_graf: "Análisis exploratorio sin prueba de hipótesis (sin α). Personalice colores, ejes, fuente y resolución.",
    g4_desc_tab: "Este análisis genera tablas estadísticas completas sin figuras.",
    h4_alfa: "Nivel de Significancia (α)",
    lbl_alfa_custom: "Valor personalizado:",
    h4_paleta: "Paleta de Colores",
    h4_acabamento: "Acabado Científico del Gráfico",
    btn_padrao_artigo: "Estándar Artículo",
    btn_salvar_padrao: "Guardar Predet.",
    btn_padrao_salvo: "Guardado ✓",
    btn_sem_titulo: "Sin título",
    btn_procurar_pasta: "Elegir...",
    h4_preview_vivo: "Vista Previa en Vivo",
    preview_rodape_nota: "Los modelos arriba son solo para vista previa estética. Para ejecutar otro análisis, haga clic en \"+ Nuevo Análisis\".",
    btn_voltar_vars: "← Volver a Variables",
    btn_gerar_r: "Generar Código R →",
    g5_sub: "Puede editar el código directamente abajo antes de copiarlo a R/RStudio o guardarlo en archivo.",
    h4_resumo: "Resumen de Configuración",
    h4_codigo_r: "Código R",
    btn_copiar: "Copiar Código",
    btn_copiado: "¡Copiado!",
    btn_salvar_r: "Guardar (.R)",
    btn_ajustar_param: "← Ajustar Parámetros",
    sel_coluna: "— Seleccione una columna —",
    sel_nenhuma: "(Ninguna)",
    sel_ctrl: "— Elija qué nivel es el Control —",
    sel_ctrl_antes: "— Seleccione primero la Columna de Tratamiento —",
    lbl_ctrl_dunnett: "Tratamiento Control / Testigo",
    sem_fatores: "Este análisis no requiere columnas de factores; marque solo las variables respuesta al lado.",
    alerta_sem_planilha: "Seleccione una hoja de cálculo antes de continuar.",
    alerta_fator_obrig: "Seleccione la columna correspondiente a:",
    alerta_dunnett_ctrl: "Seleccione qué nivel es el Tratamiento Control / Testigo para la prueba de Dunnett.",
    alerta_min_resp: "Seleccione al menos {n} variable(s) respuesta antes de continuar.",
    alerta_salvo: "Script guardado en:",
    alerta_erro_gerar: "No se pudo generar el script R.",
    aviso_sem_grafico_html: "Este análisis genera solo tablas estadísticas descriptivas (sin figuras). Ajuste α si corresponde y haga clic en <strong>Generar Código R</strong>.",
    aviso_passo_html: "<strong>Aviso sobre el intervalo de ejes (0 = Automático):</strong> El paso sigue exactamente la <strong>unidad de sus datos</strong> (p. ej., <strong>0.5</strong> o <strong>1</strong> para escalas 0–6; <strong>100</strong> para 0–1000).",
    aviso_escala_html: "<strong>Aviso sobre límites manuales X e Y:</strong> Se recomienda dejar los campos en blanco (<strong>Automático</strong>) para que EasyR calcule los márgenes ideales sin recortar barras ni letras.",
    aviso_visual_html: "<strong>Aviso sobre acabado visual:</strong> Se recomienda mantener <strong>nombres cortos de tratamientos y etiquetas</strong> para evitar recortes en ejes y leyendas en R.",
    ph_titulo_auto: "Automático (p. ej.: Tukey - Altura)",
    ph_titulo_oculto: "Título oculto en la figura",
    ph_eixo_x: "Automático (columna de la hoja)",
    ph_eixo_y: "Automático (variable respuesta)",
    ph_lim_min: "Mín (Auto)",
    ph_lim_max: "Máx (Auto)",
    ap_titulo: "Apariencia de EasyR",
    ap_tab_cores: "Colores",
    ap_tab_estilos: "Estilos",
    ap_tab_efeitos: "Efectos",
    ap_estilos_titulo: "Estilos estáticos (Fondo y botones)",
    ap_som_titulo: "Sonidos discretos de clic",
    ap_som_desc: "Reproduce un sonido suave al hacer clic en botones y tarjetas.",
    ap_som_vol: "Volumen",
    ap_som_on: "Activado",
    ap_som_off: "Desactivado",
    ap_efeitos_titulo: "Efectos visuales de fondo",
    ap_efeito_int: "Intensidad",
    modal_video_txt: "Vea tutoriales paso a paso para importar sus hojas de cálculo y generar scripts en EasyR con seguridad.",
    link_playlist_yt: "https://youtube.com/playlist?list=PLPdS_qTH3Atk&si=unF8RU2L60dwgAFw",
    modal_contato_txt: "¿Dudas, sugerencias de nuevos análisis o colaboraciones académicas? ¡Escriba al correo de abajo o consulte el Currículo Lattes!",
    modal_licenca_txt: "EasyR (Versión Beta) — Copyright © 2026 Neivaldo Messias M. Ribeiro Júnior. Software libre y de código abierto distribuido sin garantías bajo licencia GNU GPL-3.0."
  },
  de: {
    btn_aparencia: "Darstellung",
    btn_nova_analise: "+ Neue Analyse",
    topos: { 1: "Analyseauswahl", 2: "Datenverbindung & Import", 3: "Variablenzuordnung", 4: "Parameter & Grafikstudio", 5: "Erzeugtes R-Skript" },
    g1_titulo: "Statistische Analyse wählen",
    g1_sub: "Wählen Sie das Versuchsdesign, den Mittelwertvergleich, die Regression oder die explorative Analyse.",
    g2_sub: "Wählen Sie eine Tabelle (.xlsx, .xls, .ods oder .csv) und das gewünschte Arbeitsblatt.",
    btn_abrir_planilha: "Tabelle wählen (.xlsx / .xls / .ods / .csv)",
    btn_planilha_modelo: "Beispieltabelle laden (.xlsx)",
    alerta_modelo_salvo: "Beispieltabelle gespeichert unter:",
    arq_nenhum: "Keine Datei ausgewählt",
    arq_aguardando: "Warte auf Tabellenverbindung",
    lbl_vis_dados: "Daten anzeigen",
    lbl_aba: "Blatt:",
    ph_vazio_t: "Keine Tabelle geladen",
    ph_vazio_p: 'Die Vorschau ist standardmäßig aus. Aktivieren Sie oben "Daten anzeigen", um die Tabelle zu prüfen.',
    ph_desligada_t: "Datenvorschau deaktiviert",
    btn_trocar_analise: "← Analyse wechseln",
    btn_ir_vars: "Weiter zu Variablen →",
    g3_sub: "Weisen Sie die Faktorspalten zu und markieren Sie alle Zielvariablen der Analyse.",
    h4_fatores: "Faktoren & Struktur",
    h4_respostas: "Zielvariablen",
    btn_limpar: "Leeren",
    btn_marcar_num: "Numerische wählen",
    btn_voltar_planilha: "← Zurück zur Tabelle",
    btn_ir_param: "Analyseparameter →",
    g4_desc_ambos: "Legen Sie das Signifikanzniveau (α), die Farbpalette und wissenschaftliche Grafikdetails fest.",
    g4_desc_alfa: "Legen Sie das Signifikanzniveau (α) für Hypothesentests und Mittelwertvergleiche fest.",
    g4_desc_graf: "Explorative Analyse ohne Hypothesentest (ohne α). Passen Sie Farben, Achsen, Schrift und Auflösung an.",
    g4_desc_tab: "Diese Analyse erzeugt vollständige statistische Tabellen ohne Grafiken.",
    h4_alfa: "Signifikanzniveau (α)",
    lbl_alfa_custom: "Eigener Wert:",
    h4_paleta: "Farbpalette",
    h4_acabamento: "Wissenschaftliches Grafik-Design",
    btn_padrao_artigo: "Journal-Standard",
    btn_salvar_padrao: "Standard speichern",
    btn_padrao_salvo: "Gespeichert ✓",
    btn_sem_titulo: "Ohne Titel",
    btn_procurar_pasta: "Wählen...",
    h4_preview_vivo: "Live-Vorschau",
    preview_rodape_nota: "Die Modelle oben dienen nur der visuellen Vorschau. Für eine andere Analyse klicken Sie auf \"+ Neue Analyse\".",
    btn_voltar_vars: "← Zurück zu Variablen",
    btn_gerar_r: "R-Code erzeugen →",
    g5_sub: "Sie können das Skript unten direkt bearbeiten, bevor Sie es nach R/RStudio kopieren oder speichern.",
    h4_resumo: "Konfigurationsübersicht",
    h4_codigo_r: "R-Code",
    btn_copiar: "Code kopieren",
    btn_copiado: "Kopiert!",
    btn_salvar_r: "Speichern (.R)",
    btn_ajustar_param: "← Parameter anpassen",
    sel_coluna: "— Spalte wählen —",
    sel_nenhuma: "(Keine)",
    sel_ctrl: "— Kontrollstufe wählen —",
    sel_ctrl_antes: "— Zuerst Behandlungsspalte wählen —",
    lbl_ctrl_dunnett: "Kontrollbehandlung / Referenz",
    sem_fatores: "Diese Analyse benötigt keine Faktorspalten; markieren Sie einfach die Zielvariablen rechts.",
    alerta_sem_planilha: "Bitte wählen Sie zuerst eine Tabelle aus.",
    alerta_fator_obrig: "Bitte wählen Sie die Spalte für:",
    alerta_dunnett_ctrl: "Wählen Sie die Kontrollstufe für den Dunnett-Test aus.",
    alerta_min_resp: "Wählen Sie mindestens {n} Zielvariable(n), bevor Sie fortfahren.",
    alerta_salvo: "Skript gespeichert unter:",
    alerta_erro_gerar: "R-Skript konnte nicht erzeugt werden.",
    aviso_sem_grafico_html: "Diese Analyse erzeugt nur deskriptive Tabellen (keine Grafiken). Klicken Sie auf <strong>R-Code erzeugen</strong>.",
    aviso_passo_html: "<strong>Hinweis zum Achsenintervall (0 = Automatisch):</strong> Die Schrittweite richtet sich nach der <strong>Einheit Ihrer Daten</strong> (z. B. <strong>0.5</strong> oder <strong>1</strong> für 0–6; <strong>100</strong> für 0–1000).",
    aviso_escala_html: "<strong>Hinweis zu manuellen X/Y-Grenzen:</strong> Am besten leer lassen (<strong>Automatisch</strong>), damit EasyR optimale Ränder ohne Abschneiden berechnet.",
    aviso_visual_html: "<strong>Layout-Hinweis:</strong> Halten Sie <strong>Behandlungs- und Achsenbeschriftungen kurz</strong>, um Überlappungen oder Abschneiden in R zu vermeiden.",
    ph_titulo_auto: "Automatisch (z. B.: Tukey - Höhe)",
    ph_titulo_oculto: "Titel ausgeblendet",
    ph_eixo_x: "Automatisch (Tabellenspalte)",
    ph_eixo_y: "Automatisch (Zielvariable)",
    ph_lim_min: "Min (Auto)",
    ph_lim_max: "Max (Auto)",
    ap_titulo: "EasyR Darstellung",
    ap_tab_cores: "Farben",
    ap_tab_estilos: "Stile",
    ap_tab_efeitos: "Effekte",
    ap_estilos_titulo: "Statische Stile (Hintergrund & Buttons)",
    ap_som_titulo: "Dezente Klickgeräusche",
    ap_som_desc: "Spielt einen sanften Klickton bei Schaltflächen und Karten ab.",
    ap_som_vol: "Lautstärke",
    ap_som_on: "Aktiv",
    ap_som_off: "Aus",
    ap_efeitos_titulo: "Hintergrund-Effekte",
    ap_efeito_int: "Intensität",
    modal_video_txt: "Schauen Sie Schritt-für-Schritt-Tutorials an, um Tabellen sicher zu importieren und R-Skripte zu erzeugen.",
    link_playlist_yt: "https://youtube.com/playlist?list=PLPdS_qTH3Atk&si=unF8RU2L60dwgAFw",
    modal_contato_txt: "Fragen, Vorschläge für neue Analysen oder akademische Kooperationen? Schreiben Sie an die E-Mail unten!",
    modal_licenca_txt: "EasyR (Beta-Version) — Copyright © 2026 Neivaldo Messias M. Ribeiro Júnior. Freie Open-Source-Software ohne Gewährleistung unter der GNU GPL-3.0 Lizenz."
  }
};

function tr(chave) {
  const dict = TEXTOS_UI[estado.idioma] || TEXTOS_UI.pt;
  return dict[chave] !== undefined ? dict[chave] : (TEXTOS_UI.pt[chave] || chave);
}


//========= 2. DICIONÁRIO DOS ELEMENTOS ESTÁTICOS DO HTML (EN / ES / DE) ==============
const DICIONARIO_HTML_ESTATICO = {
  "1. Estrutura, Moldura e Fundo": { en: "1. Structure, Frame & Background", es: "1. Estructura, Marco y Fondo", de: "1. Struktur, Rahmen & Hintergrund" },
  "2. Tipografia e Eixos": { en: "2. Typography & Axes", es: "2. Tipografía y Ejes", de: "2. Typografie & Achsen" },
  "3. Elementos Estatísticos e Marcadores": { en: "3. Statistical Elements & Markers", es: "3. Elementos Estadísticos y Marcadores", de: "3. Statistische Elemente & Marker" },
  "4. Títulos, Legenda e Exportação (ggsave)": { en: "4. Titles, Legend & Export (ggsave)", es: "4. Títulos, Leyenda y Exportación (ggsave)", de: "4. Titel, Legende & Export (ggsave)" },
  "Estilo da Moldura": { en: "Frame Style", es: "Estilo del Marco", de: "Rahmenstil" },
  "Clássico (Eixos X e Y em L)": { en: "Classic (L-shaped X & Y axes)", es: "Clásico (Ejes X e Y en L)", de: "Klassisch (L-förmige Achsen)" },
  "Caixa Fechada (Borda 4 lados)": { en: "Boxed (4-sided border)", es: "Caja Cerrada (4 lados)", de: "Geschlossener Rahmen (4 Seiten)" },
  "Minimalista (Sem bordas)": { en: "Minimal (Borderless)", es: "Minimalista (Sin bordes)", de: "Minimalistisch (Ohne Rahmen)" },
  "Claro Suave (Grade leve)": { en: "Light (Subtle grid)", es: "Claro Suave (Cuadrícula leve)", de: "Hell Sanft (Leichtes Gitter)" },
  "Linhas de Grade (Grid)": { en: "Grid Lines", es: "Líneas de Cuadrícula", de: "Gitterlinien" },
  "Sem grade (Fundo limpo)": { en: "No grid (Clean background)", es: "Sin cuadrícula (Fondo limpio)", de: "Kein Gitter (Sauberer Hintergrund)" },
  "Apenas horizontais principais": { en: "Major horizontal only", es: "Solo horizontales principales", de: "Nur Haupt-Horizontallinien" },
  "Principais (X e Y)": { en: "Major (X & Y)", es: "Principales (X e Y)", de: "Hauptlinien (X & Y)" },
  "Completa (Principais + Secundárias)": { en: "Full (Major + Minor)", es: "Completa (Principales + Secundarias)", de: "Vollständig (Haupt + Neben)" },
  "Fundo da Imagem": { en: "Image Background", es: "Fondo de la Imagen", de: "Bildhintergrund" },
  "Branco sólido (#FFFFFF)": { en: "Solid white (#FFFFFF)", es: "Blanco sólido (#FFFFFF)", de: "Reinweiß (#FFFFFF)" },
  "Transparente (Slides / Pôster)": { en: "Transparent (Slides / Poster)", es: "Transparente (Diapositivas / Póster)", de: "Transparent (Folien / Poster)" },
  "Ancorar Eixo Y no Zero": { en: "Anchor Y-Axis at Zero", es: "Anclar Eje Y en Cero", de: "Y-Achse bei Null verankern" },
  "Sim (Base em 0 + folga topo)": { en: "Yes (Base at 0 + top headroom)", es: "Sí (Base en 0 + margen superior)", de: "Ja (Basis bei 0 + Kopfraum)" },
  "Automático (Escala livre)": { en: "Automatic (Free scale)", es: "Automático (Escala libre)", de: "Automatisch (Freie Skala)" },
  "Família da Fonte": { en: "Font Family", es: "Familia de Fuente", de: "Schriftart" },
  "Sem Serifa (Arial / Helvetica)": { en: "Sans-serif (Arial / Helvetica)", es: "Sin Serifa (Arial / Helvetica)", de: "Serifenlos (Arial / Helvetica)" },
  "Com Serifa (Times New Roman)": { en: "Serif (Times New Roman)", es: "Con Serifa (Times New Roman)", de: "Serifen (Times New Roman)" },
  "Tamanho Base da Fonte": { en: "Base Font Size", es: "Tamaño Base de Fuente", de: "Basisschriftgröße" },
  "10 pt (Compacto)": { en: "10 pt (Compact)", es: "10 pt (Compacto)", de: "10 pt (Kompakt)" },
  "12 pt (Padrão Artigo)": { en: "12 pt (Journal Default)", es: "12 pt (Estándar Artículo)", de: "12 pt (Journal-Standard)" },
  "14 pt (Alta Legibilidade)": { en: "14 pt (High Readability)", es: "14 pt (Alta Legibilidad)", de: "14 pt (Hohe Lesbarkeit)" },
  "16 pt (Pôster / Apresentação)": { en: "16 pt (Poster / Slides)", es: "16 pt (Póster / Presentación)", de: "16 pt (Poster / Folien)" },
  "Cor das Letras e Eixos": { en: "Text & Axis Color", es: "Color de Texto y Ejes", de: "Text- & Achsenfarbe" },
  "Preto Puro (#000000)": { en: "Pure Black (#000000)", es: "Negro Puro (#000000)", de: "Reinschwarz (#000000)" },
  "Grafite Escuro (#222222)": { en: "Dark Graphite (#222222)", es: "Grafito Oscuro (#222222)", de: "Dunkelgrafit (#222222)" },
  "Marrom Sépia (#503C2C)": { en: "Sepia Brown (#503C2C)", es: "Marrón Sepia (#503C2C)", de: "Sepiabraun (#503C2C)" },
  "Azul Marinho (#1B365D)": { en: "Navy Blue (#1B365D)", es: "Azul Marino (#1B365D)", de: "Marineblau (#1B365D)" },
  "Ângulo dos Nomes no Eixo X": { en: "X-Axis Label Angle", es: "Ángulo de Etiquetas Eje X", de: "Winkel der X-Beschriftung" },
  "0° (Horizontal)": { en: "0° (Horizontal)", es: "0° (Horizontal)", de: "0° (Horizontal)" },
  "45° (Inclinado)": { en: "45° (Angled)", es: "45° (Inclinado)", de: "45° (Schräg)" },
  "90° (Vertical)": { en: "90° (Vertical)", es: "90° (Vertical)", de: "90° (Vertikal)" },
  "Barras de Erro": { en: "Error Bars", es: "Barras de Error", de: "Fehlerbalken" },
  "Erro Padrão da Média (EPM)": { en: "Standard Error of Mean (SEM)", es: "Error Estándar de la Media (EE)", de: "Standardfehler (SEM)" },
  "Desvio Padrão (DP)": { en: "Standard Deviation (SD)", es: "Desviación Estándar (DE)", de: "Standardabweichung (SD)" },
  "Intervalo de Confiança (IC 95%)": { en: "95% Confidence Interval (95% CI)", es: "Intervalo de Confianza (IC 95%)", de: "95%-Konfidenzintervall (95%-KI)" },
  "Ocultar barras de erro": { en: "Hide error bars", es: "Ocultar barras de error", de: "Fehlerbalken ausblenden" },
  "Letras / Marcadores de Média": { en: "Mean Letters / Markers", es: "Letras / Marcadores de Media", de: "Mittelwert-Buchstaben" },
  "Exibir letras/marcadores": { en: "Show letters/markers", es: "Mostrar letras/marcadores", de: "Buchstaben/Marker anzeigen" },
  "Ocultar letras": { en: "Hide letters", es: "Ocultar letras", de: "Buchstaben ausblenden" },
  "Rótulo da Testemunha (Dunnett)": { en: "Control Label (Dunnett)", es: "Etiqueta del Testigo (Dunnett)", de: "Kontroll-Label (Dunnett)" },
  "Nome exato do Excel (Recomendado)": { en: "Exact Excel name (Recommended)", es: "Nombre exacto del Excel (Recomendado)", de: "Exakter Tabellenname (Empfohlen)" },
  'Texto padrão ("Controle")': { en: 'Standard text ("Control")', es: 'Texto estándar ("Control")', de: 'Standardtext ("Kontrolle")' },
  "Ocultar rótulo sobre a barra": { en: "Hide label above bar", es: "Ocultar etiqueta sobre la barra", de: "Label über Balken ausblenden" },
  "Pontos Individuais (Jitter)": { en: "Individual Data Points (Jitter)", es: "Puntos Individuales (Jitter)", de: "Einzelpunkte (Jitter)" },
  "Ocultar pontos brutos": { en: "Hide raw points", es: "Ocultar puntos brutos", de: "Rohpunkte ausblenden" },
  "Mostrar pontos das repetições": { en: "Show replicate points", es: "Mostrar puntos de repeticiones", de: "Wiederholungspunkte anzeigen" },
  "Cor dos Pontos": { en: "Point Color", es: "Color de los Puntos", de: "Punktfarbe" },
  "Cor do Texto / Contraste": { en: "Text / Contrast Color", es: "Color de Texto / Contraste", de: "Text- / Kontrastfarbe" },
  "Cores por Tratamento (Paleta)": { en: "Color by Treatment (Palette)", es: "Colores por Tratamiento (Paleta)", de: "Farbe nach Behandlung (Palette)" },
  "Cor de Destaque Única": { en: "Single Accent Color", es: "Color de Destaque Único", de: "Einzelne Akzentfarbe" },
  "Equação e R² no Gráfico": { en: "Equation & R² on Chart", es: "Ecuación y R² en el Gráfico", de: "Gleichung & R² im Diagramm" },
  "Exibir Equação + R²": { en: "Show Equation + R²", es: "Mostrar Ecuación + R²", de: "Gleichung + R² anzeigen" },
  "Ocultar Equação": { en: "Hide Equation", es: "Ocultar Ecuación", de: "Gleichung ausblenden" },
  "Faixa de Confiança (95%)": { en: "95% Confidence Band", es: "Banda de Confianza (95%)", de: "95%-Konfidenzband" },
  "Mostrar faixa sombreada": { en: "Show shaded band", es: "Mostrar banda sombreada", de: "Schattiertes Band anzeigen" },
  "Apenas a linha da curva": { en: "Curve line only", es: "Solo la línea de la curva", de: "Nur die Kurvenlinie" },
  "Diferenciar Curvas (P&B)": { en: "Distinguish Curves (B&W)", es: "Diferenciar Curvas (B&N)", de: "Kurven unterscheiden (S/W)" },
  "Sim (Cor + Tipo de Linha)": { en: "Yes (Color + Line Type)", es: "Sí (Color + Tipo de Línea)", de: "Ja (Farbe + Linientyp)" },
  "Não (Todas contínuas)": { en: "No (All solid)", es: "No (Todas continuas)", de: "Nein (Alle durchgezogen)" },
  "Rótulos / Valores na Figura": { en: "Labels / Values on Figure", es: "Etiquetas / Valores en Figura", de: "Beschriftungen / Werte" },
  "Exibir rótulos/valores": { en: "Show labels/values", es: "Mostrar etiquetas/valores", de: "Werte/Labels anzeigen" },
  "Ocultar rótulos": { en: "Hide labels", es: "Ocultar etiquetas", de: "Labels ausblenden" },
  "Elipses de Confiança (PCA)": { en: "Confidence Ellipses (PCA)", es: "Elipses de Confianza (PCA)", de: "Konfidenzellipsen (PCA)" },
  "Exibir elipses (quando houver grupo)": { en: "Show ellipses (when grouped)", es: "Mostrar elipses (si hay grupo)", de: "Ellipsen anzeigen (bei Gruppen)" },
  "Ocultar elipses": { en: "Hide ellipses", es: "Ocultar elipses", de: "Ellipsen ausblenden" },
  "Orientação / Espelhamento (Dendrograma)": { en: "Orientation / Mirroring (Dendrogram)", es: "Orientación / Espejo (Dendrograma)", de: "Ausrichtung / Spiegelung (Dendrogramm)" },
  "Vertical (Padrão)": { en: "Vertical (Default)", es: "Vertical (Predeterminado)", de: "Vertikal (Standard)" },
  "Vertical Espelhado (Inverter Esq/Dir)": { en: "Vertical Mirrored (Flip Left/Right)", es: "Vertical Espejado (Invertir Izq/Der)", de: "Vertikal gespiegelt (Links/Rechts)" },
  "Horizontal (Raiz à Esquerda)": { en: "Horizontal (Root on Left)", es: "Horizontal (Raíz a la Izquierda)", de: "Horizontal (Wurzel links)" },
  "Horizontal Espelhado": { en: "Horizontal Mirrored", es: "Horizontal Espejado", de: "Horizontal gespiegelt" },
  "Linha de Corte e Ramos Coloridos": { en: "Cut Line & Colored Branches", es: "Línea de Corte y Ramas Coloreadas", de: "Schnittlinie & Farbige Zweige" },
  "Exibir linha de corte + ramos coloridos": { en: "Show cut line + colored branches", es: "Mostrar corte + ramas coloreadas", de: "Schnittlinie + farbige Zweige" },
  "Apenas ramos neutros (sem corte)": { en: "Neutral branches only (no cut)", es: "Solo ramas neutras (sin corte)", de: "Nur neutrale Zweige (kein Schnitt)" },
  "Título do Gráfico (Opcional)": { en: "Chart Title (Optional)", es: "Título del Gráfico (Opcional)", de: "Diagrammtitel (Optional)" },
  "Posição da Legenda": { en: "Legend Position", es: "Posición de la Leyenda", de: "Legendenposition" },
  "Topo (Acima do gráfico)": { en: "Top (Above chart)", es: "Arriba (Sobre el gráfico)", de: "Oben (Über Diagramm)" },
  "Base (Abaixo do gráfico)": { en: "Bottom (Below chart)", es: "Abajo (Debajo del gráfico)", de: "Unten (Unter Diagramm)" },
  "Esquerda (Lateral)": { en: "Left (Side)", es: "Izquierda (Lateral)", de: "Links (Seitlich)" },
  "Direita (Lateral)": { en: "Right (Side)", es: "Derecha (Lateral)", de: "Rechts (Seitlich)" },
  "Ocultar legenda": { en: "Hide legend", es: "Ocultar leyenda", de: "Legende ausblenden" },
  "Salvar Gráficos em Pasta": { en: "Save Charts to Folder", es: "Guardar Gráficos en Carpeta", de: "Grafiken im Ordner speichern" },
  "Sim (Salvar arquivos na pasta)": { en: "Yes (Save files to folder)", es: "Sí (Guardar archivos en carpeta)", de: "Ja (Dateien im Ordner speichern)" },
  "Não (Exibir apenas no R ou RStudio)": { en: "No (Display in R or RStudio only)", es: "No (Solo mostrar en R o RStudio)", de: "Nein (Nur in R/RStudio anzeigen)" },
  "Formato e Resolução": { en: "Format & Resolution", es: "Formato y Resolución", de: "Format & Auflösung" },
  "PNG — 300 DPI (Padrão Publicação)": { en: "PNG — 300 DPI (Publication Standard)", es: "PNG — 300 DPI (Estándar Publicación)", de: "PNG — 300 DPI (Publikationsstandard)" },
  "PNG — 600 DPI (Alta Definição)": { en: "PNG — 600 DPI (High Definition)", es: "PNG — 600 DPI (Alta Definición)", de: "PNG — 600 DPI (Hohe Auflösung)" },
  "TIFF — 600 DPI (Periódicos)": { en: "TIFF — 600 DPI (Journals)", es: "TIFF — 600 DPI (Revistas)", de: "TIFF — 600 DPI (Fachzeitschriften)" },
  "PDF Vetorial (Editável)": { en: "Vector PDF (Editable)", es: "PDF Vectorial (Editable)", de: "Vektor-PDF (Bearbeitbar)" },
  "Nome da Pasta de Saída": { en: "Output Folder Name", es: "Carpeta de Salida", de: "Ausgabeordner" },
  "Título do Eixo X (Opcional)": { en: "X-Axis Title (Optional)", es: "Título del Eje X (Opcional)", de: "X-Achsentitel (Optional)" },
  "Título do Eixo Y (Opcional)": { en: "Y-Axis Title (Optional)", es: "Título del Eje Y (Opcional)", de: "Y-Achsentitel (Optional)" },
  "Limites do Eixo X (Mín / Máx)": { en: "X-Axis Limits (Min / Max)", es: "Límites Eje X (Mín / Máx)", de: "X-Achsengrenzen (Min / Max)" },
  "Limites do Eixo Y (Mín / Máx)": { en: "Y-Axis Limits (Min / Max)", es: "Límites Eje Y (Mín / Máx)", de: "Y-Achsengrenzen (Min / Max)" },
  "Intervalo do Eixo X (Passo)": { en: "X-Axis Interval (Step)", es: "Intervalo Eje X (Paso)", de: "X-Achsenintervall (Schritt)" },
  "Intervalo do Eixo Y (Passo)": { en: "Y-Axis Interval (Step)", es: "Intervalo Eje Y (Paso)", de: "Y-Achsenintervall (Schritt)" },
  "Modelo Atual": { en: "Current Model", es: "Modelo Actual", de: "Aktuelles Modell" },
  "Colunas + Letras": { en: "Bars + Letters", es: "Barras + Letras", de: "Balken + Buchstaben" },
  "Dunnett (Controle)": { en: "Dunnett (Control)", es: "Dunnett (Control)", de: "Dunnett (Kontrolle)" },
  "Regressão Polinomial": { en: "Polynomial Regression", es: "Regresión Polinomial", de: "Polynomregression" },
  "Boxplot + Pontos": { en: "Boxplot + Points", es: "Boxplot + Puntos", de: "Boxplot + Punkte" },
  "Histograma + Curva Normal": { en: "Histogram + Normal Curve", es: "Histograma + Curva Normal", de: "Histogramm + Normalkurve" },
  "PCA Biplot": { en: "PCA Biplot", es: "Biplot PCA", de: "PCA-Biplot" },
  "Matriz Correlação": { en: "Correlation Matrix", es: "Matriz Correlación", de: "Korrelationsmatrix" },
  "Dendrograma": { en: "Dendrogram", es: "Dendrograma", de: "Dendrogramm" },
  "HEX (#000000 a #FFFFFF)": { en: "HEX (#000000 to #FFFFFF)", es: "HEX (#000000 a #FFFFFF)", de: "HEX (#000000 bis #FFFFFF)" },
  "+ Cor": { en: "+ Color", es: "+ Color", de: "+ Farbe" },
  "Suporte em vídeo": { en: "Video Support", es: "Soporte en Video", de: "Video-Support" },
  "Link da Playlist de Tutoriais:": { en: "Tutorial Playlist Link:", es: "Enlace a Tutoriales:", de: "Link zur Tutorial-Playlist:" },
  "Entre em contato": { en: "Get in Touch", es: "Contacto", de: "Kontakt" },
  "Currículo Lattes:": { en: "Lattes CV:", es: "Currículo Lattes:", de: "Lattes-Lebenslauf:" },
  "E-mail (Gmail):": { en: "E-mail (Gmail):", es: "Correo (Gmail):", de: "E-Mail (Gmail):" },
  "Direitos e Licenças": { en: "Rights & Licenses", es: "Derechos y Licencias", de: "Rechte & Lizenzen" },
  "Aba 1 — Licença": { en: "Tab 1 — License", es: "Pestaña 1 — Licencia", de: "Tab 1 — Lizenz" },
  "Aba 2 — Documentação": { en: "Tab 2 — Documentation", es: "Pestaña 2 — Documentación", de: "Tab 2 — Dokumentation" },
  "Link 1 (Termos da Licença):": { en: "Link 1 (License Terms):", es: "Enlace 1 (Términos de Licencia):", de: "Link 1 (Lizenzbedingungen):" },
  "Link 2 (Repositório / Registro):": { en: "Link 2 (Repository / Registry):", es: "Enlace 2 (Repositorio / Registro):", de: "Link 2 (Repository / Register):" },
  "Exportar Tabelas (Excel / CSV)": { en: "Export Tables (Excel / CSV)", es: "Exportar Tablas (Excel / CSV)", de: "Tabellen exportieren (Excel / CSV)" },
  "Não exportar tabelas (apenas console)": { en: "Do not export tables (console only)", es: "No exportar tablas (solo consola)", de: "Tabellen nicht exportieren (nur Konsole)" },
  "Excel (.xlsx — abas organizadas)": { en: "Excel (.xlsx — organized sheets)", es: "Excel (.xlsx — hojas organizadas)", de: "Excel (.xlsx — strukturierte Blätter)" },
  "CSV (.csv — nativo, sem pacotes extras)": { en: "CSV (.csv — native, no extra packages)", es: "CSV (.csv — nativo, sin paquetes extra)", de: "CSV (.csv — nativ, ohne Zusatzpakete)" }
};

const DICIONARIO_ATRIBUTOS_ESTATICOS = {
  "Baixar planilha Excel de exemplo já formatada para esta análise": {
    en: "Download a ready-to-use Excel sample spreadsheet formatted for this analysis",
    es: "Descargar una hoja de cálculo Excel de ejemplo ya formateada para este análisis",
    de: "Eine fertig formatierte Excel-Beispieltabelle für diese Analyse herunterladen"
  },
  "Restaurar configurações padrão de artigo científico": {
    en: "Restore scientific journal default settings",
    es: "Restaurar configuración estándar de artículo científico",
    de: "Standardeinstellungen für wissenschaftliche Artikel wiederherstellen"
  },
  "Salvar idioma, tema, α, paleta e estilo gráfico como padrão ao abrir o EasyR": {
    en: "Save language, theme, α, palette, and chart style as default on EasyR startup",
    es: "Guardar idioma, tema, α, paleta y estilo gráfico como predeterminados al abrir EasyR",
    de: "Sprache, Thema, α, Palette und Grafikstil als Standard beim Start von EasyR speichern"
  },
  "Escolher pasta no computador": {
    en: "Choose folder on computer",
    es: "Elegir carpeta en el equipo",
    de: "Ordner auf dem Computer auswählen"
  },
  "Voltar eixo X para automático": {
    en: "Reset X-axis to automatic",
    es: "Restablecer eje X a automático",
    de: "X-Achse auf automatisch zurücksetzen"
  },
  "Voltar eixo Y para automático": {
    en: "Reset Y-axis to automatic",
    es: "Restablecer eje Y a automático",
    de: "Y-Achse auf automatisch zurücksetzen"
  },
  "Voltar intervalo do eixo X para automático (0)": {
    en: "Reset X-axis step interval to automatic (0)",
    es: "Restablecer intervalo del eje X a automático (0)",
    de: "X-Achsenintervall auf automatisch (0) zurücksetzen"
  },
  "Voltar intervalo do eixo Y para automático (0)": {
    en: "Reset Y-axis step interval to automatic (0)",
    es: "Restablecer intervalo del eje Y a automático (0)",
    de: "Y-Achsenintervall auf automatisch (0) zurücksetzen"
  },
  "Apenas para visualização estética — para outra análise, inicie uma nova análise": {
    en: "For visual preview only — to run another analysis, start a new analysis",
    es: "Solo para vista previa estética — para otro análisis, inicie un nuevo análisis",
    de: "Nur zur visuellen Vorschau — für eine andere Analyse starten Sie eine neue Analyse"
  },
  "Ver Direitos e Licenças": {
    en: "View Rights & Licenses",
    es: "Ver Derechos y Licencias",
    de: "Rechte & Lizenzen anzeigen"
  },
  "Entre em contato": {
    en: "Get in Touch",
    es: "Contacto",
    de: "Kontakt"
  },
  "Suporte em vídeo": {
    en: "Video Support",
    es: "Soporte en Video",
    de: "Video-Support"
  },
  "Fechar janela": {
    en: "Close window",
    es: "Cerrar ventana",
    de: "Fenster schließen"
  },
  "QR Code Currículo Lattes": {
    en: "Lattes CV QR Code",
    es: "Código QR Currículo Lattes",
    de: "QR-Code Lattes-Lebenslauf"
  }
};

function traduzirInterfaceEstatica() {
  const lang = estado.idioma;
  const seletores = ".graf-secao-titulo, .graf-campo label, #bloco-estilo-grafico option, #bloco-export-tabelas-desc option, #preview-modo-tipo option, .texto-hex-dica, #bloco-paleta .acoes-inline button, .modal-secao h3, .modal-link-box label, .licenca-tab-btn";

  document.querySelectorAll(seletores).forEach(el => {
    const temFilhos = el.children.length > 0;
    const alvo = temFilhos
      ? Array.from(el.childNodes).find(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim())
      : el;
    if (!alvo) return;

    if (!el.dataset.ptOrig) {
      el.dataset.ptOrig = alvo.textContent.trim();
    }
    const pt = el.dataset.ptOrig;
    const mapa = DICIONARIO_HTML_ESTATICO[pt];
    if (mapa) {
      const traduzido = lang === "pt" ? pt : (mapa[lang] || mapa.en || pt);
      alvo.textContent = temFilhos ? `${traduzido} ` : traduzido;
    }
  });

  document.querySelectorAll("[title], [aria-label], img[alt]").forEach(el => {
    [["title", "titlePtOrig"], ["aria-label", "ariaPtOrig"], ["alt", "altPtOrig"]].forEach(([attr, dataKey]) => {
      const valAtual = el.getAttribute(attr);
      if (!valAtual && !el.dataset[dataKey]) return;
      if (!el.dataset[dataKey]) {
        if (!DICIONARIO_ATRIBUTOS_ESTATICOS[valAtual]) return;
        el.dataset[dataKey] = valAtual;
      }
      const pt = el.dataset[dataKey];
      const mapa = DICIONARIO_ATRIBUTOS_ESTATICOS[pt];
      if (mapa) {
        el.setAttribute(attr, lang === "pt" ? pt : (mapa[lang] || mapa.en || pt));
      }
    });
  });

  document.querySelectorAll(".alfa-pill[data-val]").forEach(pill => {
    const v = pill.getAttribute("data-val");
    const pct = Math.round(parseFloat(v) * 100);
    const vFmt = lang === "en" ? v : v.replace(".", ",");
    pill.textContent = `α = ${vFmt} (${pct}%)`;
  });
}


//========= 3. SELETOR DE IDIOMAS COM BANDEIRAS E ATUALIZAÇÃO ==============
const SUFIXOS_TITULO_GUIA = {
  2: { pt: "Planilha", en: "Spreadsheet", es: "Hoja", de: "Tabelle" },
  3: { pt: "Variáveis", en: "Variables", es: "Variables", de: "Variablen" },
  5: { pt: "Script R", en: "R Script", es: "Script R", de: "R-Skript" }
};

function getGuiaAtivaNumero() {
  return GUIAS.find(n => {
    const el = $el(`guia-${n}`);
    return el && el.classList.contains("ativa");
  }) || 1;
}

function nomeAnaliseLocalizado(ana) {
  return ana ? localizado(ana, "nome") : "";
}

function textoBotaoTema() {
  const temaObj = TEMAS_EASYR.find(t => t.id === estado.tema) || TEMAS_EASYR[0];
  const nomeTema = localizado(temaObj, "nome") || temaObj.nome;
  return `${tr("btn_aparencia")}: ${nomeTema}`;
}

function renderizarMenuIdiomas() {
  const atual = IDIOMAS_EASYR.find(i => i.codigo === estado.idioma) || IDIOMAS_EASYR[0];
  const flagEl = $el("flag-idioma-atual");
  const txtEl = $el("txt-idioma-atual");
  if (flagEl) flagEl.innerHTML = atual.bandeiraSvg;
  if (txtEl) txtEl.textContent = atual.curto;

  const menu = $el("menu-idiomas");
  if (!menu) return;
  menu.innerHTML = IDIOMAS_EASYR.map(i => `
    <button type="button" class="idioma-opcao ${i.codigo === estado.idioma ? "ativo" : ""}" onclick="selecionarIdioma('${i.codigo}')">
      ${i.bandeiraSvg}
      <span>${escaparHtml(i.nome)}</span>
    </button>
  `).join("");
}

function alternarMenuIdioma(evento) {
  if (evento) evento.stopPropagation();
  const menu = $el("menu-idiomas");
  if (!menu) return;
  renderizarMenuIdiomas();
  menu.classList.toggle("aberto");
}

function fecharMenuIdioma() {
  const menu = $el("menu-idiomas");
  if (menu) menu.classList.remove("aberto");
}

function selecionarIdioma(codigo) {
  if (!["pt", "en", "es", "de"].includes(codigo)) return;
  estado.idioma = codigo;
  fecharMenuIdioma();
  aplicarIdiomaNaInterface();
  if (typeof persistirPreferenciasAutomatico === "function") {
    persistirPreferenciasAutomatico();
  }
}

function definirTituloGuia(n) {
  const mapa = SUFIXOS_TITULO_GUIA[n];
  const suf = mapa[estado.idioma] || mapa.pt;
  definirTexto(`titulo-guia-${n}`, `${nomeAnaliseLocalizado(estado.analiseAtual)} — ${suf}`);
}

function atualizarCabecalhoGuia4() {
  if (!estado.analiseAtual) return;
  const usaAlfa = Boolean(estado.analiseAtual.usa_pvalor);
  const usaGrafico = Boolean(estado.analiseAtual.usa_grafico);
  const chave = usaAlfa ? (usaGrafico ? "ambos" : "alfa") : (usaGrafico ? "graf" : "tab");
  const item = TITULOS_GUIA_4[chave];
  const titulo = item[estado.idioma] || item.pt;
  definirTexto("titulo-guia-4", `${nomeAnaliseLocalizado(estado.analiseAtual)} — ${titulo}`);
  definirTexto("desc-guia-4", tr(item.desc));
}

function atualizarBadgeIdiomaResumo() {
  const badge = $el("badge-idioma-resumo");
  if (!badge) return;

  const langScript = ["pt", "en", "es", "de"].includes(estado.idiomaScriptGerado) ? estado.idiomaScriptGerado : "pt";
  badge.textContent = langScript.toUpperCase();
  badge.title = porIdioma(
    `O código R e este resumo foram gerados no idioma ${langScript.toUpperCase()}.`,
    `The R script and this summary were generated in ${langScript.toUpperCase()}.`,
    `El código R y este resumen se generaron en ${langScript.toUpperCase()}.`,
    `Das R-Skript und diese Übersicht wurden auf ${langScript.toUpperCase()} erzeugt.`
  );
}

function aplicarIdiomaNaInterface() {
  const mapaLangHtml = { pt: "pt-BR", en: "en-GB", es: "es-ES", de: "de-DE" };
  document.documentElement.lang = mapaLangHtml[estado.idioma] || "pt-BR";

  renderizarMenuIdiomas();
  definirTexto("btn-salvar-padrao-g4", tr("btn_salvar_padrao"));
  definirTexto("btn-salvar-padrao-g5", tr("btn_salvar_padrao"));
  atualizarBadgeIdiomaResumo();
  definirTexto("btn-tema", textoBotaoTema());
  definirTexto("btn-nova-analise", tr("btn_nova_analise"));
  definirTexto("subtitulo-topo", tr("topos")[getGuiaAtivaNumero()] || "");

  definirTexto("h2-guia-1", tr("g1_titulo"));
  definirTexto("p-guia-1", tr("g1_sub"));
  definirTexto("p-guia-2", tr("g2_sub"));
  definirTexto("btn-selecionar-planilha", tr("btn_abrir_planilha"));
  definirTexto("btn-planilha-modelo", tr("btn_planilha_modelo"));
  definirTexto("lbl-visualizar-dados", tr("lbl_vis_dados"));
  definirTexto("lbl-aba", tr("lbl_aba"));
  definirTexto("btn-voltar-g1", tr("btn_trocar_analise"));
  definirTexto("btn-ir-vars", tr("btn_ir_vars"));
  definirTexto("p-guia-3", tr("g3_sub"));
  definirTexto("h4-fatores", tr("h4_fatores"));
  definirTexto("h4-respostas", tr("h4_respostas"));
  definirTexto("btn-limpar-vars", tr("btn_limpar"));
  definirTexto("btn-marcar-num", tr("btn_marcar_num"));
  definirTexto("btn-voltar-g2", tr("btn_voltar_planilha"));
  definirTexto("btn-ir-params", tr("btn_ir_param"));
  definirTexto("h4-alfa", tr("h4_alfa"));
  definirTexto("lbl-alfa-custom", tr("lbl_alfa_custom"));
  definirTexto("h4-paleta", tr("h4_paleta"));
  definirTexto("h4-acabamento", tr("h4_acabamento"));
  definirTexto("btn-padrao-artigo", tr("btn_padrao_artigo"));
  definirTexto("btn-sem-titulo", tr("btn_sem_titulo"));
  definirTexto("btn-procurar-pasta", tr("btn_procurar_pasta"));
  definirTexto("h4-preview-vivo", tr("h4_preview_vivo"));
  definirTexto("preview-rodape-nota", tr("preview_rodape_nota"));
  definirTexto("btn-voltar-g3", tr("btn_voltar_vars"));
  definirTexto("btn-gerar-r", tr("btn_gerar_r"));
  definirTexto("p-guia-5", tr("g5_sub"));
  definirTexto("h4-resumo", tr("h4_resumo"));
  definirTexto("h4-codigo-r", tr("h4_codigo_r"));
  definirTexto("btn-copiar-r", tr("btn_copiar"));
  definirTexto("btn-salvar-r", tr("btn_salvar_r"));
  definirTexto("btn-voltar-g4", tr("btn_ajustar_param"));

  definirTexto("titulo-modal-aparencia", tr("ap_titulo"));
  definirTexto("tab-ap-cores", tr("ap_tab_cores"));
  definirTexto("tab-ap-estilos", tr("ap_tab_estilos"));
  definirTexto("tab-ap-efeitos", tr("ap_tab_efeitos"));
  definirTexto("ap-estilos-titulo", tr("ap_estilos_titulo"));
  definirTexto("ap-som-titulo", tr("ap_som_titulo"));
  definirTexto("ap-som-desc", tr("ap_som_desc"));
  definirTexto("ap-som-vol-lbl", tr("ap_som_vol"));
  definirTexto("ap-som-estado", estado.somAtivo ? tr("ap_som_on") : tr("ap_som_off"));
  definirTexto("ap-efeitos-titulo", tr("ap_efeitos_titulo"));
  definirTexto("ap-efeito-int-lbl", tr("ap_efeito_int"));

  atualizarLinkPlaylistVideo();
  const avisoSemGraf = $el("aviso-sem-grafico");
  if (avisoSemGraf) avisoSemGraf.innerHTML = tr("aviso_sem_grafico_html");

  const avisoPasso = $el("box-aviso-passo");
  if (avisoPasso) avisoPasso.innerHTML = tr("aviso_passo_html");

  const avisoEscala = $el("box-aviso-escala");
  if (avisoEscala) avisoEscala.innerHTML = tr("aviso_escala_html");

  const avisoVisual = $el("box-aviso-visual");
  if (avisoVisual) avisoVisual.innerHTML = tr("aviso_visual_html");

  const inpTitulo = $el("cfg-titulo-grafico");
  if (inpTitulo) {
    inpTitulo.placeholder = estado.graficoConfig.sem_titulo ? tr("ph_titulo_oculto") : tr("ph_titulo_auto");
  }
  const inpEixoX = $el("cfg-rotulo-x");
  if (inpEixoX) inpEixoX.placeholder = tr("ph_eixo_x");
  const inpEixoY = $el("cfg-rotulo-y");
  if (inpEixoY) inpEixoY.placeholder = tr("ph_eixo_y");
  ["cfg-x-min", "cfg-y-min"].forEach(id => {
    const el = $el(id);
    if (el) el.placeholder = tr("ph_lim_min");
  });
  ["cfg-x-max", "cfg-y-max"].forEach(id => {
    const el = $el(id);
    if (el) el.placeholder = tr("ph_lim_max");
  });

  traduzirInterfaceEstatica();
  renderizarInfoArquivo();
  if (typeof renderizarGradeTemas === "function") renderizarGradeTemas();
  if (typeof renderizarGradeEstilos === "function") renderizarGradeEstilos();
  if (typeof renderizarGradeEfeitos === "function") renderizarGradeEfeitos();

  if (estado.analiseAtual) {
    [2, 3, 5].forEach(definirTituloGuia);
    atualizarCabecalhoGuia4();
  }

  renderizarBotoesPresets();
  renderizarCatalogo();
  renderizarAreaTabela();
  renderizarAlertas();
  if (estado.dados && estado.analiseAtual) {
    renderizarControlesFatores();
    atualizarCheckboxes();
  }
  renderizarPaleta();
  renderizarSeletorMarcadores();
  renderizarPreviewGrafico();
}
