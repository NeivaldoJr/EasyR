//========= 1. GUIA 1 — CATÁLOGO E NAVEGAÇÃO ENTRE GUIAS ==============
function renderizarCatalogo() {
  const grid = $el("grid-delineamentos");
  if (!grid) return;

  grid.innerHTML = catalogo.map(item => {
    const tagTexto = localizado(item, "categoria") || item.id;
    const tipCard = tipHtml(item.ajuda, item.ajuda_en, ` onclick="event.stopPropagation()"`, item.ajuda_es, item.ajuda_de);

    return `
      <div class="design-card" onclick="escolherAnalise('${escaparHtml(item.id)}')">
        <div>
          <div class="design-card-top">
            <span class="tag">${escaparHtml(tagTexto)}</span>
            ${tipCard}
          </div>
          <h3>${escaparHtml(localizado(item, "nome"))}</h3>
        </div>
        <span>${escaparHtml(localizado(item, "descricao"))}</span>
      </div>
    `;
  }).join("");
}

function escolherAnalise(id) {
  estado.analiseAtual = catalogo.find(c => c.id === id) || null;
  if (!estado.analiseAtual) return;

  estado.opcoesModelo = {};
  estado.fatoresSelecionados = {};
  estado.varsSelecionadas.clear();

  (estado.analiseAtual.opcoes_modelo || []).forEach(op => {
    estado.opcoesModelo[op.chave] = op.padrao || (op.opcoes[0] ? op.opcoes[0].valor : "");
  });

  if (!Array.isArray(estado.graficoConfig.ponto_formas) || estado.graficoConfig.ponto_formas.length === 0) {
    estado.graficoConfig.ponto_formas = [estado.graficoConfig.ponto_forma || 16];
  }

  definirTituloGuia(2);
  abrirGuia(2);
}

function abrirGuia(numero) {
  GUIAS.forEach(n => {
    const el = $el(`guia-${n}`);
    if (el) el.classList.toggle("ativa", n === numero);
  });

  const cardPrincipal = $el("glass-card-principal");
  if (cardPrincipal) {
    const expandir = numero === 4 && estado.analiseAtual && estado.analiseAtual.usa_grafico;
    cardPrincipal.classList.toggle("studio-expandido", Boolean(expandir));
  }

  definirTexto("subtitulo-topo", tr("topos")[numero] || "");
  definirDisplay("btn-nova-analise", numero === 1 ? "none" : "inline-flex");
}

function alternarTema() {
  document.body.classList.toggle("theme-amber");
  definirTexto("btn-tema", textoBotaoTema());
}


//========= 2. GUIA 2 — IMPORTAÇÃO, TABELA SOB DEMANDA E ALERTAS ==============
async function abrirPlanilha() {
  const res = await chamarMetodoApi(["selecionar_planilha", "selecionar_arquivo"]);
  if (!res || res.cancelado) return;
  if (res.ok) {
    aplicarDados(res);
  } else if (res.erro) {
    mostrarNotificacao(res.erro, "erro");
  }
}

async function baixarPlanilhaModelo() {
  const idAnalise = (estado.analiseAtual && estado.analiseAtual.id) || "DIC";
  const res = await chamarMetodoApi(["salvar_planilha_modelo"], [idAnalise]);
  if (!res || res.cancelado) return;
  if (res.ok) {
    mostrarNotificacao(`${tr("alerta_modelo_salvo")} ${res.caminho}`, "sucesso");
  } else if (res.erro) {
    mostrarNotificacao(res.erro, "erro");
  }
}

async function mudarAba(nomeAba) {
  const caminho = (estado.dados && (estado.dados.caminho_arquivo || estado.dados.caminho)) || "";
  const res = await chamarMetodoApi(["carregar_aba"], [caminho, nomeAba]);
  if (!res || res.cancelado) return;
  if (res.ok) {
    aplicarDados(res);
  } else if (res.erro) {
    mostrarNotificacao(res.erro, "erro");
  }
}

function aplicarDados(resBruto) {
  const res = normalizarDadosPlanilha(resBruto);
  estado.dados = res;
  estado.fatoresSelecionados = {};
  estado.varsSelecionadas.clear();
  estado.paginaTabela = 1;
  estado.mostrarTodasLinhasTabela = false;

  renderizarInfoArquivo();

  const selAba = $el("select-aba");
  if (selAba) {
    const temAbas = Array.isArray(res.abas) && res.abas.length > 0;
    selAba.disabled = !temAbas;
    selAba.innerHTML = temAbas
      ? res.abas.map(a => `<option value="${escaparHtml(a)}" ${a === res.aba_atual ? "selected" : ""}>${escaparHtml(a)}</option>`).join("")
      : `<option>${res.extensao === ".csv" ? "CSV" : "-"}</option>`;
  }

  if (estado.mostrarTabela && !estado.dados.linhas_carregadas) {
    carregarLinhasTabelaSobDemanda();
  } else {
    renderizarAreaTabela();
  }
  renderizarAlertas();
}

function renderizarInfoArquivo() {
  const infoArq = $el("info-arquivo");
  if (!infoArq) return;
  const d = estado.dados;
  if (!d) {
    infoArq.innerHTML = `${escaparHtml(tr("arq_nenhum"))}<small>${escaparHtml(tr("arq_aguardando"))}</small>`;
    return;
  }
  const resumoLinhas = porIdioma(
    `${d.total_linhas} linhas × ${d.total_colunas} colunas identificadas`,
    `${d.total_linhas} rows × ${d.total_colunas} columns identified`,
    `${d.total_linhas} filas × ${d.total_colunas} columnas identificadas`,
    `${d.total_linhas} Zeilen × ${d.total_colunas} Spalten erkannt`
  );
  infoArq.innerHTML = `
    ${escaparHtml(d.nome_arquivo)} ${d.aba_atual ? `— ${porIdioma("Aba", "Sheet", "Hoja", "Blatt")} [${escaparHtml(d.aba_atual)}]` : ""}
    <small>${resumoLinhas}</small>
  `;
}

async function carregarLinhasTabelaSobDemanda() {
  if (!estado.dados) return;
  const container = $el("container-tabela");
  if (container) {
    container.innerHTML = `
      <div class="placeholder-box">
        <strong>${escaparHtml(porIdioma("Carregando linhas da planilha...", "Loading spreadsheet rows...", "Cargando filas de la hoja...", "Tabellenzeilen werden geladen..."))}</strong>
        <span>${escaparHtml(porIdioma("Aguarde um instante.", "Please wait a moment.", "Espere un momento.", "Bitte einen Moment warten."))}</span>
      </div>
    `;
  }

  const res = await chamarMetodoApi(["obter_linhas_tabela"]);
  if (res && res.ok && Array.isArray(res.linhas)) {
    estado.dados.linhas = res.linhas;
    estado.dados.linhas_carregadas = true;
    estado.paginaTabela = 1;
    renderizarAreaTabela();
  } else {
    if (res && res.erro) {
      mostrarNotificacao(res.erro, "erro");
    }
    estado.mostrarTabela = false;
    const chk = $el("chk-visualizar");
    if (chk) chk.checked = false;
    renderizarAreaTabela();
  }
}

async function alternarVisualizacaoTabela() {
  const chk = $el("chk-visualizar");
  estado.mostrarTabela = chk ? chk.checked : false;
  if (estado.mostrarTabela && estado.dados && !estado.dados.linhas_carregadas) {
    await carregarLinhasTabelaSobDemanda();
    return;
  }
  renderizarAreaTabela();
}

function mudarPaginaTabela(delta) {
  if (!estado.dados) return;
  const totalLinhas = Array.isArray(estado.dados.linhas) ? estado.dados.linhas.length : 0;
  const totalPaginas = Math.max(1, Math.ceil(totalLinhas / TAMANHO_PAGINA_TABELA));
  estado.paginaTabela = Math.max(1, Math.min(totalPaginas, estado.paginaTabela + delta));
  renderizarAreaTabela();
}

function alternarMostrarTodasLinhas() {
  estado.mostrarTodasLinhasTabela = !estado.mostrarTodasLinhasTabela;
  estado.paginaTabela = 1;
  renderizarAreaTabela();
}

function renderizarAreaTabela() {
  const container = $el("container-tabela");
  if (!container) return;

  const d = estado.dados;
  if (!d) {
    container.innerHTML = `
      <div class="placeholder-box">
        <strong>${escaparHtml(tr("ph_vazio_t"))}</strong>
        <span>${escaparHtml(tr("ph_vazio_p"))}</span>
      </div>
    `;
    return;
  }

  if (!estado.mostrarTabela) {
    const nome = escaparHtml(d.nome_arquivo);
    const msg = porIdioma(
      `Arquivo "${nome}" ativo (${d.total_linhas} linhas × ${d.total_colunas} colunas). Marque "Visualizar dados" acima para exibir a tabela.`,
      `File "${nome}" active (${d.total_linhas} rows × ${d.total_colunas} columns). Check "Preview data" above to display the table.`,
      `Archivo "${nome}" activo (${d.total_linhas} filas × ${d.total_colunas} columnas). Marque "Ver datos" arriba para mostrar la tabla.`,
      `Datei "${nome}" aktiv (${d.total_linhas} Zeilen × ${d.total_colunas} Spalten). Aktivieren Sie oben "Daten anzeigen", um die Tabelle anzuzeigen.`
    );
    container.innerHTML = `
      <div class="placeholder-box">
        <strong>${escaparHtml(tr("ph_desligada_t"))}</strong>
        <span>${msg}</span>
      </div>
    `;
    return;
  }

  const cabecalhos = d.cabecalhos || d.colunas.map(c => c.nome);
  const todasLinhas = Array.isArray(d.linhas) ? d.linhas : [];
  const total = todasLinhas.length;
  const precisaPaginar = total > TAMANHO_PAGINA_TABELA;

  let linhasVisiveis = todasLinhas;
  let barraPaginacao = "";

  if (precisaPaginar && !estado.mostrarTodasLinhasTabela) {
    const totalPaginas = Math.max(1, Math.ceil(total / TAMANHO_PAGINA_TABELA));
    if (estado.paginaTabela > totalPaginas) estado.paginaTabela = totalPaginas;
    const ini = (estado.paginaTabela - 1) * TAMANHO_PAGINA_TABELA;
    const fim = Math.min(total, ini + TAMANHO_PAGINA_TABELA);
    linhasVisiveis = todasLinhas.slice(ini, fim);

    barraPaginacao = `
      <div class="table-pagination-bar">
        <span>${escaparHtml(porIdioma(
          `Exibindo linhas ${ini + 1}–${fim} de ${total} (Página ${estado.paginaTabela}/${totalPaginas})`,
          `Showing rows ${ini + 1}–${fim} of ${total} (Page ${estado.paginaTabela}/${totalPaginas})`,
          `Mostrando filas ${ini + 1}–${fim} de ${total} (Página ${estado.paginaTabela}/${totalPaginas})`,
          `Zeilen ${ini + 1}–${fim} von ${total} (Seite ${estado.paginaTabela}/${totalPaginas})`
        ))}</span>
        <div class="acoes-inline">
          <button type="button" class="btn-ghost btn-mini" onclick="mudarPaginaTabela(-1)" ${estado.paginaTabela <= 1 ? "disabled" : ""}>←</button>
          <button type="button" class="btn-ghost btn-mini" onclick="mudarPaginaTabela(1)" ${estado.paginaTabela >= totalPaginas ? "disabled" : ""}>→</button>
          <button type="button" class="btn-ghost btn-mini" onclick="alternarMostrarTodasLinhas()">${escaparHtml(porIdioma("Mostrar todas", "Show all", "Mostrar todas", "Alle anzeigen"))}</button>
        </div>
      </div>
    `;
  } else if (precisaPaginar && estado.mostrarTodasLinhasTabela) {
    barraPaginacao = `
      <div class="table-pagination-bar">
        <span>${escaparHtml(porIdioma(`Exibindo todas as ${total} linhas`, `Showing all ${total} rows`, `Mostrando las ${total} filas`, `Alle ${total} Zeilen angezeigt`))}</span>
        <button type="button" class="btn-ghost btn-mini" onclick="alternarMostrarTodasLinhas()">${escaparHtml(porIdioma("Paginar (250/pág)", "Paginate (250/page)", "Paginar (250/pág)", "Seitenweise (250/Seite)"))}</button>
      </div>
    `;
  }

  const ths = cabecalhos.map(c => `<th>${escaparHtml(c)}</th>`).join("");
  const trs = linhasVisiveis.map(linha => `<tr>${linha.map(v => `<td>${escaparHtml(v)}</td>`).join("")}</tr>`).join("");
  container.innerHTML = `${barraPaginacao}<div class="table-scroll-inner"><table><thead><tr>${ths}</tr></thead><tbody>${trs}</tbody></table></div>`;
}

function renderizarAlertas() {
  const strip = $el("strip-alertas");
  if (!strip) return;
  if (!estado.dados) {
    strip.innerHTML = "";
    return;
  }

  const avisos = [];
  estado.dados.colunas.forEach(c => {
    const nome = escaparHtml(c.nome);
    if (c.alerta_texto) {
      avisos.push(`<span class="badge-warn">${porIdioma(
        `Coluna "${nome}" contém números em formato de texto`,
        `Column "${nome}" contains numbers stored as text`,
        `La columna "${nome}" contiene números guardados como texto`,
        `Spalte "${nome}" enthält als Text gespeicherte Zahlen`
      )}</span>`);
    }
    if (c.nulos > 0) {
      avisos.push(`<span class="badge-warn">${porIdioma(
        `Coluna "${nome}" possui ${c.nulos} célula(s) vazia(s)`,
        `Column "${nome}" has ${c.nulos} empty cell(s)`,
        `La columna "${nome}" tiene ${c.nulos} celda(s) vacía(s)`,
        `Spalte "${nome}" hat ${c.nulos} leere Zelle(n)`
      )}</span>`);
    }
  });
  strip.innerHTML = avisos.join("");
}


//========= 3. GUIA 3 — MAPEAMENTO DE FATORES E VARIÁVEIS ==============
function campoVisivel(campo) {
  if (!campo.depende_de) return true;
  return Object.entries(campo.depende_de).every(
    ([chaveOp, valEsperado]) => estado.opcoesModelo[chaveOp] === valEsperado
  );
}

function normalizarTextoBusca(str) {
  return String(str || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toLowerCase()
    .trim();
}

function niveisDaColuna(nome) {
  if (!estado.dados) return [];
  const col = (estado.dados.colunas || []).find(c => c.nome === nome);
  return col && Array.isArray(col.valores_unicos) ? col.valores_unicos : [];
}

const COLUNAS_ESTRUTURAIS_IGNORAR = new Set([
  "rep", "repeticao", "repeticoes", "repetition", "id", "parcela", "plot", "amostra", "sample"
]);

function colunaEhVariavel(c, usados) {
  if (usados.has(c.nome)) return false;
  if (COLUNAS_ESTRUTURAIS_IGNORAR.has(normalizarTextoBusca(c.nome))) return false;
  return Boolean(c.numerica || c.alerta_texto);
}

const PADROES_MAPEAMENTO = {
  tratamento: ["tratamento", "trat", "treatment"],
  linha: ["linha", "linhas", "row", "rows", "fila", "zeile"],
  coluna: ["coluna", "colunas", "col", "column", "columns", "spalte"],
  fator_a: ["fator_a", "fatora", "tratamento", "trat"],
  parcela: ["parcela", "tratamento", "trat"],
  dose: ["dose", "doses", "concentracao", "conc", "nivel", "lamina"],
  bloco: ["bloco", "blocos", "bloc", "block", "rep", "repeticao"],
  fator_b: ["fator_b", "fatorb"],
  subparcela: ["subparcela", "epoca", "tempo", "dias"]
};

function sugerirMapeamentoInicial() {
  if (!estado.dados || !estado.analiseAtual) return;
  if (Object.keys(estado.fatoresSelecionados).length > 0 || estado.varsSelecionadas.size > 0) return;

  const cols = estado.dados.colunas || [];
  const jaUsadas = new Set();

  (estado.analiseAtual.campos || []).forEach(campo => {
    if (!campoVisivel(campo) || !campo.obrigatorio || campo.tipo === "valor_controle") return;
    const padroes = PADROES_MAPEAMENTO[campo.chave] || [];
    const exigirNum = campo.chave === "dose";

    for (const padrao of padroes) {
      const achada = cols.find(c => {
        if (jaUsadas.has(c.nome)) return false;
        if (exigirNum && !c.numerica) return false;
        const n = normalizarTextoBusca(c.nome);
        return n === padrao || n.startsWith(`${padrao}_`) || n.startsWith(`${padrao} `);
      });
      if (achada) {
        estado.fatoresSelecionados[campo.chave] = achada.nome;
        jaUsadas.add(achada.nome);
        break;
      }
    }
  });

  if (estado.analiseAtual.id === "DUNNETT" && estado.fatoresSelecionados.tratamento) {
    const ctrlSugerido = niveisDaColuna(estado.fatoresSelecionados.tratamento).find(nv =>
      ["controle", "control", "testemunha", "test", "t0", "0"].includes(normalizarTextoBusca(nv))
    );
    if (ctrlSugerido) estado.fatoresSelecionados.controle = ctrlSugerido;
  }

  cols.forEach(c => {
    if (colunaEhVariavel(c, jaUsadas)) estado.varsSelecionadas.add(c.nome);
  });
}

function irParaVariaveis() {
  if (!estado.dados) {
    mostrarNotificacao(tr("alerta_sem_planilha"), "aviso");
    return;
  }
  definirTituloGuia(3);
  sugerirMapeamentoInicial();
  renderizarControlesFatores();
  atualizarCheckboxes();
  abrirGuia(3);
}

function opcaoHtml(valor, texto, selecionada = false, desabilitada = false) {
  return `<option value="${escaparHtml(valor)}" ${selecionada ? "selected" : ""} ${desabilitada ? "disabled" : ""}>${escaparHtml(texto)}</option>`;
}

function renderizarControlesFatores() {
  const boxFatores = $el("container-fatores");
  if (!boxFatores || !estado.dados || !estado.analiseAtual) return;

  const txtNiveis = porIdioma("níveis", "levels", "niveles", "Stufen");
  const txtEmUso = porIdioma(" [já usado]", " [in use]", " [en uso]", " [belegt]");
  const cols = estado.dados.colunas || [];
  let html = "";

  (estado.analiseAtual.opcoes_modelo || []).forEach(op => {
    const opcoesHtml = op.opcoes.map(item =>
      opcaoHtml(item.valor, localizado(item, "texto"), estado.opcoesModelo[op.chave] === item.valor)
    ).join("");

    html += `
      <div class="campo-fator">
        <label>${escaparHtml(localizado(op, "rotulo"))}</label>
        <select class="dune-select dune-select-full" onchange="alterarOpcaoModelo('${op.chave}', this.value)">${opcoesHtml}</select>
      </div>
    `;
  });

  (estado.analiseAtual.campos || []).forEach(campo => {
    if (!campoVisivel(campo)) return;

    if (campo.tipo === "valor_controle") {
      const colTrat = estado.fatoresSelecionados.tratamento || "";
      const ctrlAtual = estado.fatoresSelecionados.controle || "";
      const opcoesCtrl = colTrat
        ? opcaoHtml("", tr("sel_ctrl")) + niveisDaColuna(colTrat).map(nv => opcaoHtml(nv, nv, ctrlAtual === nv)).join("")
        : opcaoHtml("", tr("sel_ctrl_antes"));

      html += `
        <div class="campo-fator">
          <label>${escaparHtml(localizado(campo, "rotulo"))} *</label>
          <select class="dune-select dune-select-full" id="fator-controle" ${colTrat ? "" : "disabled"} onchange="alterarFator('controle', this.value)">
            ${opcoesCtrl}
          </select>
        </div>
      `;
      return;
    }

    const valorAtual = estado.fatoresSelecionados[campo.chave] || "";
    const rotuloCampo = `${localizado(campo, "rotulo")}${campo.obrigatorio ? " *" : ""}`;

    const opcoesCols = cols.map(c => {
      const usadoEmOutro = Object.entries(estado.fatoresSelecionados).some(
        ([k, v]) => k !== campo.chave && k !== "controle" && v === c.nome
      );
      const infoNiveis = typeof c.n_unicos === "number" ? ` (${c.n_unicos} ${txtNiveis})` : "";
      const tagUsado = usadoEmOutro ? txtEmUso : "";
      return opcaoHtml(c.nome, `${c.nome}${infoNiveis}${tagUsado}`, valorAtual === c.nome, usadoEmOutro);
    }).join("");

    html += `
      <div class="campo-fator">
        <label>${escaparHtml(rotuloCampo)}</label>
        <select class="dune-select dune-select-full" id="fator-${campo.chave}" onchange="alterarFator('${campo.chave}', this.value)">
          ${opcaoHtml("", campo.obrigatorio ? tr("sel_coluna") : tr("sel_nenhuma"))}
          ${opcoesCols}
        </select>
      </div>
    `;
  });

  boxFatores.innerHTML = html || `<p class="texto-auxiliar">${escaparHtml(tr("sem_fatores"))}</p>`;
}

function alterarOpcaoModelo(chave, valor) {
  estado.opcoesModelo[chave] = valor;
  (estado.analiseAtual.campos || []).forEach(c => {
    if (!campoVisivel(c)) delete estado.fatoresSelecionados[c.chave];
  });
  renderizarControlesFatores();
  atualizarCheckboxes();
}

function alterarFator(chave, valor) {
  if (valor) {
    estado.fatoresSelecionados[chave] = valor;
    if (chave !== "controle") estado.varsSelecionadas.delete(valor);
  } else {
    delete estado.fatoresSelecionados[chave];
  }
  if (chave === "tratamento") {
    delete estado.fatoresSelecionados.controle;
  }
  renderizarControlesFatores();
  atualizarCheckboxes();
}

function fatoresEmUso() {
  return new Set(
    Object.entries(estado.fatoresSelecionados)
      .filter(([chave, val]) => chave !== "controle" && val)
      .map(([, val]) => val)
  );
}

function marcarTodasNumericas() {
  const usados = fatoresEmUso();
  estado.varsSelecionadas.clear();
  estado.dados.colunas.forEach(c => {
    if (colunaEhVariavel(c, usados)) estado.varsSelecionadas.add(c.nome);
  });
  atualizarCheckboxes();
}

function limparSelecaoVars() {
  estado.varsSelecionadas.clear();
  atualizarCheckboxes();
}

function atualizarCheckboxes() {
  const box = $el("lista-variaveis");
  if (!box || !estado.dados) return;
  const usados = fatoresEmUso();
  const txtFator = porIdioma("fator", "factor", "factor", "Faktor");

  box.innerHTML = estado.dados.colunas.map(c => {
    const ehFator = usados.has(c.nome);
    if (ehFator) estado.varsSelecionadas.delete(c.nome);

    const tipo = ehFator
      ? txtFator
      : (c.numerica ? "num" : (c.alerta_texto ? "txt/num" : "txt"));
    return `
      <label class="var-chip" style="${ehFator ? "opacity:0.45; cursor:not-allowed;" : ""}">
        <input type="checkbox" data-col="${escaparHtml(c.nome)}" ${estado.varsSelecionadas.has(c.nome) ? "checked" : ""} ${ehFator ? "disabled" : ""} onchange="alternarVar(this.dataset.col, this.checked)" />
        <span>${escaparHtml(c.nome)} <small class="var-tipo">(${tipo})</small></span>
      </label>
    `;
  }).join("");
}

function alternarVar(nome, ativo) {
  if (ativo) estado.varsSelecionadas.add(nome);
  else estado.varsSelecionadas.delete(nome);
}


//========= 4. GUIA 4 — ESTÚDIO GRÁFICO E MARCADORES ==============
const TITULOS_GUIA_4 = {
  ambos: { pt: "Significância e Estúdio Gráfico", en: "Significance & Graphic Studio", es: "Significancia y Estudio Gráfico", de: "Signifikanz & Grafikstudio", desc: "g4_desc_ambos" },
  alfa: { pt: "Parâmetros Estatísticos", en: "Statistical Parameters", es: "Parámetros Estadísticos", de: "Statistische Parameter", desc: "g4_desc_alfa" },
  graf: { pt: "Estúdio Gráfico Científico", en: "Scientific Graphic Studio", es: "Estudio Gráfico Científico", de: "Wissenschaftliches Grafikstudio", desc: "g4_desc_graf" },
  tab: { pt: "Configuração", en: "Settings", es: "Configuración", de: "Einstellungen", desc: "g4_desc_tab" }
};

function irParaParametros() {
  for (const campo of (estado.analiseAtual.campos || [])) {
    if (!campoVisivel(campo) || !campo.obrigatorio) continue;
    if (campo.tipo === "valor_controle") {
      if (!estado.fatoresSelecionados.controle) {
        mostrarNotificacao(tr("alerta_dunnett_ctrl"), "aviso");
        return;
      }
    } else if (!estado.fatoresSelecionados[campo.chave]) {
      mostrarNotificacao(`${tr("alerta_fator_obrig")} ${localizado(campo, "rotulo")}`, "aviso");
      return;
    }
  }

  const minResp = estado.analiseAtual.min_respostas || 1;
  if (estado.varsSelecionadas.size < minResp) {
    mostrarNotificacao(tr("alerta_min_resp").replace("{n}", String(minResp)), "aviso");
    return;
  }

  const usaAlfa = Boolean(estado.analiseAtual.usa_pvalor);
  const usaGrafico = Boolean(estado.analiseAtual.usa_grafico);

  atualizarCabecalhoGuia4();

  definirDisplay("bloco-pvalor", usaAlfa ? "block" : "none");
  definirDisplay("bloco-paleta", usaGrafico ? "block" : "none");
  definirDisplay("bloco-estilo-grafico", usaGrafico ? "flex" : "none");
  definirDisplay("bloco-preview-grafico", usaGrafico ? "flex" : "none");
  definirDisplay("aviso-sem-grafico", (!usaAlfa && !usaGrafico) ? "block" : "none");
  definirDisplay("bloco-export-tabelas-desc", !usaGrafico ? "flex" : "none");
  definirValor("cfg-exportar-tabelas-desc", estado.graficoConfig.exportar_tabelas || "none");

  const gridParam = $el("grid-parametros");
  if (gridParam) {
    gridParam.classList.toggle("sem-grafico-ativo", !usaGrafico);
  }

  if (usaGrafico) {
    adaptarCamadasEstatisticas(estado.analiseAtual.id);
    renderizarBotoesPresets();
    sincronizarFormularioGrafico();
    renderizarSeletorMarcadores();
    renderizarPaleta();
    desenharEspectro(estado.matizAtual);
    renderizarPreviewGrafico();
  }

  abrirGuia(4);
}

function adaptarCamadasEstatisticas(idAnalise) {
  const ehMedias = ["DIC", "DBC", "DQL", "FATORIAL", "SUBDIVIDIDA", "TUKEY", "SCOTT_KNOTT", "DUNNETT", "SCHEFFE"].includes(idAnalise);
  const ehRegressao = idAnalise === "REGRESSAO";
  const ehBoxplot = idAnalise === "BOXPLOT";
  const ehMultivariada = ["PCA", "CORRELACAO", "AGRUPAMENTO"].includes(idAnalise);
  const usaMarcadores = ehMedias || ehBoxplot || ehRegressao || idAnalise === "PCA" || idAnalise === "AGRUPAMENTO";

  [
    ["grp-barras-erro", ehMedias || ehRegressao],
    ["grp-letras", ehMedias],
    ["grp-dunnett-ctrl", idAnalise === "DUNNETT"],
    ["grp-pontos", ehMedias || ehBoxplot || ehRegressao],
    ["grp-ponto-cor", ehMedias || ehBoxplot || ehRegressao],
    ["grp-ponto-forma", usaMarcadores],
    ["grp-reg-eq", ehRegressao],
    ["grp-reg-ic", ehRegressao],
    ["grp-reg-linetype", ehRegressao],
    ["grp-multi-rotulos", ehMultivariada],
    ["grp-pca-elipse", idAnalise === "PCA"],
    ["grp-dendro-orientacao", idAnalise === "AGRUPAMENTO"],
    ["grp-dendro-corte", idAnalise === "AGRUPAMENTO"]
  ].forEach(([id, visivel]) => definirDisplay(id, visivel ? "flex" : "none"));
}

function renderizarSeletorMarcadores() {
  const container = $el("seletor-marcadores-pch");
  if (!container) return;

  const formasAtivas = Array.isArray(estado.graficoConfig.ponto_formas) && estado.graficoConfig.ponto_formas.length > 0
    ? estado.graficoConfig.ponto_formas
    : [estado.graficoConfig.ponto_forma || 16];

  definirTexto(
    "lbl-titulo-marcadores",
    porIdioma("Formato dos Marcadores (pch)", "Marker Shapes (pch)", "Forma de los Marcadores (pch)", "Markerformen (pch)")
  );

  definirTexto(
    "lbl-dica-marcadores",
    porIdioma(
      "Clique em um ou mais símbolos para diferenciar tratamentos/séries na ordem numérica (1, 2, 3...).",
      "Click one or more shapes to distinguish treatments/series in numeric order (1, 2, 3...).",
      "Haga clic en uno o más símbolos para diferenciar tratamientos o series en orden numérico (1, 2, 3...).",
      "Klicken Sie auf ein oder mehrere Symbole, um Behandlungen/Serien in numerischer Reihenfolge (1, 2, 3...) zu unterscheiden."
    )
  );

  container.innerHTML = MARCADORES_PCH.map(m => {
    const idxOrdem = formasAtivas.indexOf(m.pch);
    const ativo = idxOrdem !== -1;
    const badgeOrdem = (ativo && formasAtivas.length > 1) ? `<span class="marcador-ordem">${idxOrdem + 1}</span>` : "";
    const nome = localizado(m, "nome") || m.nome;

    return `
      <button type="button" class="marcador-btn ${ativo ? "ativo" : ""}" onclick="alternarMarcadorPch(${m.pch})" title="${escaparHtml(nome)} (pch = ${m.pch})">
        <span class="marcador-simbolo">${m.simbolo}</span>
        <span>${escaparHtml(nome)}</span>
        ${badgeOrdem}
      </button>
    `;
  }).join("");
}

function alternarMarcadorPch(pch) {
  const lista = [...(estado.graficoConfig.ponto_formas || [16])];
  const pos = lista.indexOf(pch);

  if (pos !== -1) {
    if (lista.length > 1) lista.splice(pos, 1);
  } else {
    lista.push(pch);
  }

  estado.graficoConfig.ponto_formas = lista;
  estado.graficoConfig.ponto_forma = lista[0];
  definirValor("cfg-ponto-forma", lista[0]);

  renderizarSeletorMarcadores();
  renderizarPreviewGrafico();
}

function atualizarConfigGrafico(chave, valor) {
  if (valor === "true") valor = true;
  else if (valor === "false") valor = false;
  estado.graficoConfig[chave] = valor;

  if (chave === "titulo_grafico" && String(valor).trim()) {
    estado.graficoConfig.sem_titulo = false;
    const btnSem = $el("btn-sem-titulo");
    if (btnSem) btnSem.classList.remove("ativo");
  }

  if (chave === "salvar_graficos") {
    sincronizarEstadoExportacao();
  }
  if (chave === "exportar_tabelas") {
    definirValor("cfg-exportar-tabelas", valor);
    definirValor("cfg-exportar-tabelas-desc", valor);
  }
  renderizarPreviewGrafico();
}

function alternarSemTitulo() {
  estado.graficoConfig.sem_titulo = !estado.graficoConfig.sem_titulo;
  const inp = $el("cfg-titulo-grafico");
  const btnSem = $el("btn-sem-titulo");
  if (btnSem) btnSem.classList.toggle("ativo", Boolean(estado.graficoConfig.sem_titulo));

  if (estado.graficoConfig.sem_titulo) {
    estado.graficoConfig.titulo_grafico = "";
    if (inp) {
      inp.value = "";
      inp.disabled = true;
      inp.placeholder = tr("ph_titulo_oculto");
    }
  } else if (inp) {
    inp.disabled = false;
    inp.placeholder = tr("ph_titulo_auto");
  }
  renderizarPreviewGrafico();
}

function sincronizarEstadoExportacao() {
  const desativar = !estado.graficoConfig.salvar_graficos;
  ["cfg-exportacao", "cfg-pasta-graficos", "btn-procurar-pasta"].forEach(id => {
    const el = $el(id);
    if (el) el.disabled = desativar;
  });
}

async function escolherPastaSaida() {
  const res = await chamarMetodoApi(["selecionar_pasta"]);
  if (!res || res.cancelado) return;
  if (res.ok && res.pasta) {
    estado.graficoConfig.pasta_graficos = res.pasta;
    definirValor("cfg-pasta-graficos", res.pasta);
  } else if (res.erro) {
    mostrarNotificacao(res.erro, "erro");
  }
}

function resetarConfigGrafico() {
  estado.graficoConfig = criarConfigGraficoPadrao();
  if (estado.analiseAtual && estado.analiseAtual.permite_multi_marcadores) {
    estado.graficoConfig.ponto_formas = [16, 17, 15];
  }
  presetAtivo = null;
  renderizarBotoesPresets();
  sincronizarFormularioGrafico();
  renderizarSeletorMarcadores();
  renderizarPreviewGrafico();
}

function sincronizarFormularioGrafico() {
  Object.entries(CAMPOS_FORMULARIO_GRAFICO).forEach(([id, chave]) => definirValor(id, estado.graficoConfig[chave]));
  const inpTitulo = $el("cfg-titulo-grafico");
  if (inpTitulo) {
    inpTitulo.disabled = Boolean(estado.graficoConfig.sem_titulo);
    inpTitulo.placeholder = estado.graficoConfig.sem_titulo ? tr("ph_titulo_oculto") : tr("ph_titulo_auto");
  }
  const btnSem = $el("btn-sem-titulo");
  if (btnSem) btnSem.classList.toggle("ativo", Boolean(estado.graficoConfig.sem_titulo));
  sincronizarEstadoExportacao();
}

function limparLimitesEixo(eixo) {
  const e = eixo === "x" ? "x" : "y";
  estado.graficoConfig[`${e}_min`] = "";
  estado.graficoConfig[`${e}_max`] = "";
  definirValor(`cfg-${e}-min`, "");
  definirValor(`cfg-${e}-max`, "");
  renderizarPreviewGrafico();
}

function resetarPassoEixo(eixo) {
  const e = eixo === "x" ? "x" : "y";
  estado.graficoConfig[`passo_${e}`] = 0;
  definirValor(`cfg-passo-${e}`, "0");
  renderizarPreviewGrafico();
}

function parseLimitePreview(val) {
  if (val === "" || val === null || val === undefined) return null;
  const n = parseFloat(String(val).replace(",", "."));
  return Number.isFinite(n) ? n : null;
}


//========= 5. GUIA 5 — GERAÇÃO, RESUMO E EXPORTAÇÃO DO SCRIPT R ==============
function linhaResumo(rotulo, valorHtml) {
  return `<div><strong>${rotulo}:</strong> ${valorHtml}</div>`;
}

async function concluirConfiguracao() {
  const usaGrafico = Boolean(estado.analiseAtual.usa_grafico);
  const respostas = Array.from(estado.varsSelecionadas);
  const fatores = { ...estado.fatoresSelecionados };
  const formasAtivas = Array.isArray(estado.graficoConfig.ponto_formas) && estado.graficoConfig.ponto_formas.length > 0
    ? [...estado.graficoConfig.ponto_formas]
    : [estado.graficoConfig.ponto_forma || 16];

  const passoXNum = parseFloat(String(estado.graficoConfig.passo_x ?? "0").replace(",", "."));
  const passoYNum = parseFloat(String(estado.graficoConfig.passo_y ?? "0").replace(",", "."));

  const cfgGraf = {
    ...estado.graficoConfig,
    passo_x: Number.isFinite(passoXNum) && passoXNum > 0 ? passoXNum : 0,
    passo_y: Number.isFinite(passoYNum) && passoYNum > 0 ? passoYNum : 0,
    ponto_forma: formasAtivas[0],
    ponto_formas: formasAtivas,
    idioma: estado.idioma,
    cores: [...estado.paletaGraficos]
  };
  if (!String(cfgGraf.pasta_graficos || "").trim()) {
    cfgGraf.pasta_graficos = "Graficos_EasyR";
  }

  const payload = {
    analise_id: estado.analiseAtual.id,
    tipo_analise: estado.analiseAtual.id,
    analise_nome: nomeAnaliseLocalizado(estado.analiseAtual),
    idioma: estado.idioma,
    arquivo: estado.dados.nome_arquivo,
    caminho_arquivo: estado.dados.caminho_arquivo,
    aba: estado.dados.aba_atual,
    ...estado.opcoesModelo,
    fatores,
    respostas,
    alfa: estado.analiseAtual.usa_pvalor ? estado.alfa : 0.05,
    cores_graficos: [...estado.paletaGraficos],
    grafico_config: cfgGraf
  };

  const res = await chamarMetodoApi(["gerar_script"], [payload]);
  if (!res || !res.ok) {
    mostrarNotificacao((res && res.erro) || tr("alerta_erro_gerar"), "erro");
    return;
  }

  estado.idiomaScriptGerado = payload.idioma;
  atualizarBadgeIdiomaResumo();

  const chipsCores = payload.cores_graficos.map(c =>
    `<span class="chip-resumo-cor"><span class="bolinha-resumo-cor" style="background:${c};"></span>${c}</span>`
  ).join("");

  const fatoresTexto = Object.entries(fatores)
    .filter(([, v]) => v)
    .map(([k, v]) => {
      const campoDef = (estado.analiseAtual.campos || []).find(c => c.chave === k);
      const nomeCampo = campoDef ? localizado(campoDef, "rotulo").replace(/\s*\(.*$/, "").trim() : k;
      return `${escaparHtml(nomeCampo)} = ${escaparHtml(v)}`;
    })
    .join(" | ");

  const opcoesTexto = (estado.analiseAtual.opcoes_modelo || [])
    .map(op => {
      const achado = op.opcoes.find(o => o.valor === estado.opcoesModelo[op.chave]);
      return achado ? linhaResumo(escaparHtml(localizado(op, "rotulo")), escaparHtml(localizado(achado, "texto"))) : "";
    })
    .join("");

  const R = LABELS_RESUMO_GRAFICO[estado.idioma] || LABELS_RESUMO_GRAFICO.pt;
  const tabExpTxt = (R.exportar_tabelas && R.exportar_tabelas[cfgGraf.exportar_tabelas]) || cfgGraf.exportar_tabelas || "none";
  let resumoGraficoHtml = "";
  if (usaGrafico) {
    const rotulo = (grupo, valor) => escaparHtml(R[grupo][valor] || valor);
    const expTxt = cfgGraf.salvar_graficos
      ? `${R.exportacao[cfgGraf.exportacao] || cfgGraf.exportacao} (${porIdioma("Pasta", "Folder", "Carpeta", "Ordner")}: ${cfgGraf.pasta_graficos})`
      : porIdioma(
          "Não salvar em pasta (apenas R ou RStudio)",
          "Do not save to folder (R or RStudio only)",
          "No guardar en carpeta (solo R o RStudio)",
          "Nicht im Ordner speichern (nur R oder RStudio)"
        );
    const fonteTxt = cfgGraf.fonte_familia === "serif" ? "Times New Roman" : "Arial/Helvetica";
    const simbolosTxt = formasAtivas
      .map(pch => (MARCADORES_PCH.find(m => m.pch === pch) || { simbolo: "●" }).simbolo)
      .join(" ");

    const fmtLim = (a, b) => (a !== "" || b !== "") ? `[${a !== "" ? a : "Auto"} .. ${b !== "" ? b : "Auto"}]` : "Auto";
    const passoTxt = (cfgGraf.passo_x > 0 || cfgGraf.passo_y > 0)
      ? ` · ${porIdioma("Passo", "Step", "Paso", "Schritt")}: X=${cfgGraf.passo_x || "Auto"}, Y=${cfgGraf.passo_y || "Auto"}`
      : "";
    const limTxt = `X: ${fmtLim(cfgGraf.x_min, cfgGraf.x_max)} · Y: ${fmtLim(cfgGraf.y_min, cfgGraf.y_max)}${passoTxt}`;

    resumoGraficoHtml = [
      linhaResumo(porIdioma("Paleta", "Palette", "Paleta", "Palette"), chipsCores),
      linhaResumo(porIdioma("Marcadores (pch)", "Markers (pch)", "Marcadores (pch)", "Marker (pch)"), `${escaparHtml(simbolosTxt)} (${formasAtivas.join(", ")})`),
      linhaResumo(porIdioma("Tema / Grade", "Theme / Grid", "Tema / Cuadrícula", "Thema / Gitter"), `${rotulo("tema", cfgGraf.tema)} · ${rotulo("grid", cfgGraf.grid)}`),
      linhaResumo(porIdioma("Tipografia / Legenda", "Typography / Legend", "Tipografía / Leyenda", "Typografie / Legende"), `${escaparHtml(fonteTxt)} (${cfgGraf.fonte_tamanho} pt) · ${porIdioma("Legenda", "Legend", "Leyenda", "Legende")}: ${rotulo("legenda", cfgGraf.legenda)}`),
      linhaResumo(porIdioma("Escala dos Eixos", "Axis Limits", "Escala de Ejes", "Achsenskala"), escaparHtml(limTxt)),
      linhaResumo(porIdioma("Exportação", "Export", "Exportación", "Export"), escaparHtml(expTxt)),
      linhaResumo(porIdioma("Tabelas (Excel/CSV)", "Tables (Excel/CSV)", "Tablas (Excel/CSV)", "Tabellen (Excel/CSV)"), escaparHtml(tabExpTxt))
    ].join("");
  } else {
    resumoGraficoHtml = linhaResumo(
      porIdioma("Tabelas (Excel/CSV)", "Tables (Excel/CSV)", "Tablas (Excel/CSV)", "Tabellen (Excel/CSV)"),
      escaparHtml(tabExpTxt)
    );
  }

  const pctAlfa = estado.analiseAtual.usa_pvalor ? Number((estado.alfa * 100).toFixed(2)) : null;

  $el("box-resumo-final").innerHTML = [
    linhaResumo(porIdioma("Análise", "Analysis", "Análisis", "Analyse"), `${escaparHtml(payload.analise_nome)} (${escaparHtml(payload.analise_id)})`),
    linhaResumo(porIdioma("Planilha", "Spreadsheet", "Hoja", "Tabelle"), `${escaparHtml(payload.arquivo)} ${payload.aba ? `[${porIdioma("Aba", "Sheet", "Hoja", "Blatt")}: ${escaparHtml(payload.aba)}]` : ""}`),
    opcoesTexto,
    fatoresTexto ? linhaResumo(porIdioma("Fatores / Estrutura", "Factors / Structure", "Factores / Estructura", "Faktoren / Struktur"), fatoresTexto) : "",
    linhaResumo(`${porIdioma("Variáveis", "Variables", "Variables", "Variablen")} (${respostas.length})`, escaparHtml(respostas.join(", "))),
    pctAlfa !== null ? linhaResumo(porIdioma("Significância (α)", "Significance (α)", "Significancia (α)", "Signifikanz (α)"), `${estado.alfa} (${pctAlfa}%)`) : "",
    resumoGraficoHtml
  ].join("\n    ");

  definirTituloGuia(5);
  $el("output-script-r").value = res.script || "";
  abrirGuia(5);
}

async function copiarScriptR() {
  const editor = $el("output-script-r");
  const texto = editor.value;
  if (!texto) return;
  try {
    await navigator.clipboard.writeText(texto);
  } catch (_e) {
    editor.select();
    document.execCommand("copy");
  }
  const btn = $el("btn-copiar-r");
  if (btn) {
    btn.textContent = tr("btn_copiado");
    setTimeout(() => { btn.textContent = tr("btn_copiar"); }, 1800);
  }
}

async function salvarScriptR() {
  const texto = $el("output-script-r").value;
  if (!texto) return;
  const res = await chamarMetodoApi(["salvar_script"], [texto, `${estado.analiseAtual.id.toLowerCase()}_easyr.R`]);
  if (!res || res.cancelado) return;
  if (res.ok) {
    mostrarNotificacao(`${tr("alerta_salvo")} ${res.caminho}`, "sucesso");
  } else if (res.erro) {
    mostrarNotificacao(res.erro, "erro");
  }
}


//========= 6. TOOLTIPS E MODAIS DE SUPORTE / LICENÇA ==============
function inicializarTooltips() {
  if ($el("easyr-tooltip")) return;

  const box = document.createElement("div");
  box.id = "easyr-tooltip";
  box.className = "easyr-tooltip-box";
  document.body.appendChild(box);

  document.addEventListener("mouseover", e => {
    const alvo = e.target.closest(".help-tip");
    if (!alvo) return;

    const langAttr = estado.idioma !== "pt" ? alvo.getAttribute(`data-help-${estado.idioma}`) : null;
    const texto = langAttr || (estado.idioma !== "pt" && alvo.getAttribute("data-help-en")) || alvo.getAttribute("data-help") || "";
    if (!texto) return;

    box.textContent = texto;
    box.style.display = "block";

    const rect = alvo.getBoundingClientRect();
    const tipRect = box.getBoundingClientRect();
    let top = rect.top - tipRect.height - 8;
    if (top < 8) top = rect.bottom + 8;

    const left = Math.max(8, Math.min(window.innerWidth - tipRect.width - 8, rect.left + rect.width / 2 - tipRect.width / 2));
    box.style.top = `${Math.round(top)}px`;
    box.style.left = `${Math.round(left)}px`;
  });

  document.addEventListener("mouseout", e => {
    if (e.target.closest(".help-tip")) box.style.display = "none";
  });
}

function atualizarLinkPlaylistVideo() {
  const linkYt = $el("link-playlist-yt");
  if (!linkYt) return;
  const url = tr("link_playlist_yt");
  linkYt.href = url;
  linkYt.textContent = url;
}

function abrirModalInfo(tipo) {
  definirTexto("txt-modal-video", tr("modal_video_txt"));
  atualizarLinkPlaylistVideo();
  definirTexto("txt-modal-contato", tr("modal_contato_txt"));
  definirTexto("txt-modal-licenca", tr("modal_licenca_txt"));

  ["video", "contato", "licenca"].forEach(chave => {
    definirDisplay(`modal-sec-${chave}`, chave === tipo ? "block" : "none");
  });

  if (tipo === "licenca") trocarAbaLicenca(1);

  const overlay = $el("modal-info-overlay");
  if (overlay) overlay.classList.add("aberto");
}

function fecharModalInfo() {
  const overlay = $el("modal-info-overlay");
  if (overlay) overlay.classList.remove("aberto");
}

function fecharModalInfoPorFora(evento) {
  if (evento.target && evento.target.id === "modal-info-overlay") fecharModalInfo();
}

function trocarAbaLicenca(numero) {
  [1, 2].forEach(n => {
    definirDisplay(`painel-lic-${n}`, numero === n ? "flex" : "none");
    const aba = $el(`tab-lic-${n}`);
    if (aba) aba.classList.toggle("ativo", numero === n);
  });
}
