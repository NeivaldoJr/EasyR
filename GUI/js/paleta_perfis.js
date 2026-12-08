//========= 1. PREFERÊNCIAS PADRÃO (JSON PERSISTENTE), APARÊNCIA E PERFIS ==============
function obterPreferenciasPadraoSistema() {
  return {
    idioma: "pt",
    tema: "student",
    estilo: "simples",
    efeito: "nenhum",
    efeito_intensidade: 50,
    som_ativo: true,
    som_volume: 20,
    alfa: 0.05,
    paleta: ["#F2A33A", "#503C2C", "#2E7D6B", "#3B6998", "#C84B31"],
    grafico_config: criarConfigGraficoPadrao()
  };
}

function aplicarTemaVisual(idTema) {
  const temaObj = TEMAS_EASYR.find(t => t.id === idTema) || TEMAS_EASYR[0];
  estado.tema = temaObj.id;

  TEMAS_EASYR.forEach(t => {
    if (t.classe) document.body.classList.remove(t.classe);
  });
  if (temaObj.classe) {
    document.body.classList.add(temaObj.classe);
  }
  definirTexto("btn-tema", textoBotaoTema());
  renderizarGradeTemas();
}

function selecionarTema(idTema) {
  aplicarTemaVisual(idTema);
  persistirPreferenciasAutomatico();
}

function renderizarGradeTemas() {
  const grid = $el("grid-temas-cores");
  if (!grid) return;

  grid.innerHTML = TEMAS_EASYR.map(t => {
    const nome = localizado(t, "nome") || t.nome;
    const sub = (t.sub && (t.sub[estado.idioma] || t.sub.en || t.sub.pt)) || "";
    const dots = t.swatches.map(hex => `<span class="tema-swatch-dot" style="background:${hex};"></span>`).join("");
    return `
      <button type="button" class="tema-card ${estado.tema === t.id ? "ativo" : ""}" onclick="selecionarTema('${t.id}')">
        <div class="tema-card-info">
          <span class="tema-card-nome">${escaparHtml(nome)}</span>
          <span class="tema-card-sub">${escaparHtml(sub)}</span>
        </div>
        <div class="tema-swatches">${dots}</div>
      </button>
    `;
  }).join("");
}

function aplicarEstiloVisual(idEstilo) {
  const obj = ESTILOS_EASYR.find(s => s.id === idEstilo) || ESTILOS_EASYR[0];
  estado.estilo = obj.id;
  ESTILOS_EASYR.forEach(s => {
    if (s.classe) document.body.classList.remove(s.classe);
  });
  if (obj.classe) document.body.classList.add(obj.classe);
  if (typeof renderizarDecoracaoEstilo === "function") {
    renderizarDecoracaoEstilo(obj.id);
  }
  renderizarGradeEstilos();
}

function selecionarEstilo(idEstilo) {
  aplicarEstiloVisual(idEstilo);
  persistirPreferenciasAutomatico();
}

function renderizarGradeEstilos() {
  const grid = $el("grid-estilos-visuais");
  if (!grid) return;

  grid.innerHTML = ESTILOS_EASYR.map(s => {
    const nome = (s.nome && (s.nome[estado.idioma] || s.nome.en || s.nome.pt)) || s.id;
    const sub = (s.sub && (s.sub[estado.idioma] || s.sub.en || s.sub.pt)) || "";
    return `
      <button type="button" class="tema-card ${estado.estilo === s.id ? "ativo" : ""}" onclick="selecionarEstilo('${s.id}')">
        <div class="tema-card-info">
          <span class="tema-card-nome">${escaparHtml(nome)}</span>
          <span class="tema-card-sub">${escaparHtml(sub)}</span>
        </div>
        <span class="efeito-card-badge">${s.icone}</span>
      </button>
    `;
  }).join("");
}

function aplicarEfeitoVisual(idEfeito) {
  const obj = EFEITOS_EASYR.find(e => e.id === idEfeito) || EFEITOS_EASYR[0];
  estado.efeito = obj.id;
  EFEITOS_EASYR.forEach(e => {
    if (e.classe) document.body.classList.remove(e.classe);
  });
  if (obj.classe) document.body.classList.add(obj.classe);
  if (typeof iniciarMotorEfeito === "function") {
    iniciarMotorEfeito(obj.id);
  }
  const rngInt = $el("rng-efeito-intensidade");
  if (rngInt) rngInt.disabled = obj.id === "nenhum";
  renderizarGradeEfeitos();
}

function selecionarEfeito(idEfeito) {
  aplicarEfeitoVisual(idEfeito);
  persistirPreferenciasAutomatico();
}

function atualizarIntensidadeEfeito(valor, salvar = true) {
  const num = Math.max(10, Math.min(100, Math.round(Number(valor) || 50)));
  estado.efeitoIntensidade = num;
  const rng = $el("rng-efeito-intensidade");
  if (rng && Number(rng.value) !== num) rng.value = num;
  definirTexto("ap-efeito-int-val", `${num}%`);
  if (typeof atualizarParticulasIntensidade === "function") {
    atualizarParticulasIntensidade();
  }
  if (salvar) {
    persistirPreferenciasAutomatico();
  }
}

function renderizarGradeEfeitos() {
  const grid = $el("grid-efeitos-visuais");
  if (!grid) return;

  grid.innerHTML = EFEITOS_EASYR.map(e => {
    const nome = (e.nome && (e.nome[estado.idioma] || e.nome.en || e.nome.pt)) || e.id;
    const sub = (e.sub && (e.sub[estado.idioma] || e.sub.en || e.sub.pt)) || "";
    return `
      <button type="button" class="tema-card ${estado.efeito === e.id ? "ativo" : ""}" onclick="selecionarEfeito('${e.id}')">
        <div class="tema-card-info">
          <span class="tema-card-nome">${escaparHtml(nome)}</span>
          <span class="tema-card-sub">${escaparHtml(sub)}</span>
        </div>
        <span class="efeito-card-badge">${e.icone}</span>
      </button>
    `;
  }).join("");
}

function atualizarVolumeSomInterface(valor, salvar = true) {
  const num = Math.max(0, Math.min(100, Math.round(Number(valor) || 0)));
  estado.somVolume = num;
  const rng = $el("rng-som-volume");
  if (rng && Number(rng.value) !== num) rng.value = num;
  definirTexto("ap-som-vol-val", `${num}%`);
  if (salvar) {
    if (estado.somAtivo && num > 0 && typeof tocarSomClique === "function") {
      tocarSomClique("clique");
    }
    persistirPreferenciasAutomatico();
  }
}

function abrirModalAparencia() {
  fecharMenuIdioma();
  renderizarGradeTemas();
  renderizarGradeEstilos();
  renderizarGradeEfeitos();
  const chkSom = $el("chk-som-interface");
  if (chkSom) chkSom.checked = Boolean(estado.somAtivo);
  const rngVol = $el("rng-som-volume");
  if (rngVol) rngVol.value = estado.somVolume;
  definirTexto("ap-som-vol-val", `${estado.somVolume}%`);
  const rngInt = $el("rng-efeito-intensidade");
  if (rngInt) {
    rngInt.value = estado.efeitoIntensidade;
    rngInt.disabled = estado.efeito === "nenhum";
  }
  definirTexto("ap-efeito-int-val", `${estado.efeitoIntensidade}%`);
  definirTexto("ap-som-estado", estado.somAtivo ? tr("ap_som_on") : tr("ap_som_off"));
  const overlay = $el("modal-aparencia-overlay");
  if (overlay) overlay.classList.add("aberto");
}

function fecharModalAparencia() {
  const overlay = $el("modal-aparencia-overlay");
  if (overlay) overlay.classList.remove("aberto");
}

function fecharModalAparenciaPorFora(evento) {
  if (evento.target && evento.target.id === "modal-aparencia-overlay") fecharModalAparencia();
}

function trocarAbaAparencia(aba) {
  ["cores", "estilos", "efeitos"].forEach(chave => {
    definirDisplay(`painel-ap-${chave}`, chave === aba ? "block" : "none");
    const btn = $el(`tab-ap-${chave}`);
    if (btn) btn.classList.toggle("ativo", chave === aba);
  });
}

function alternarSomInterface(ativo) {
  estado.somAtivo = Boolean(ativo);
  definirTexto("ap-som-estado", estado.somAtivo ? tr("ap_som_on") : tr("ap_som_off"));
  if (estado.somAtivo && typeof tocarSomClique === "function") {
    tocarSomClique("sucesso");
  }
  persistirPreferenciasAutomatico();
}

function montarObjetoPreferenciasAtual() {
  return {
    idioma: estado.idioma,
    tema: estado.tema,
    estilo: estado.estilo,
    efeito: estado.efeito,
    efeito_intensidade: Number(estado.efeitoIntensidade ?? 50),
    som_ativo: Boolean(estado.somAtivo),
    som_volume: Number(estado.somVolume ?? 20),
    alfa: estado.alfa,
    paleta: [...estado.paletaGraficos],
    grafico_config: {
      ...estado.graficoConfig,
      ponto_formas: [...(estado.graficoConfig.ponto_formas || [16])]
    }
  };
}

function aplicarObjetoPreferencias(prefs) {
  const base = obterPreferenciasPadraoSistema();
  const cfg = (prefs && typeof prefs === "object") ? prefs : base;

  estado.idioma = ["pt", "en", "es", "de"].includes(cfg.idioma) ? cfg.idioma : base.idioma;
  estado.idiomaScriptGerado = estado.idioma;

  let temaAlvo = base.tema;
  if (typeof cfg.tema === "string" && TEMAS_EASYR.some(t => t.id === cfg.tema)) {
    temaAlvo = cfg.tema;
  } else if (cfg.tema_escuro !== undefined) {
    temaAlvo = cfg.tema_escuro ? "amber" : "light";
  }
  aplicarTemaVisual(temaAlvo);

  const estiloAlvo = (typeof cfg.estilo === "string" && ESTILOS_EASYR.some(s => s.id === cfg.estilo))
    ? cfg.estilo
    : base.estilo;
  aplicarEstiloVisual(estiloAlvo);

  const intNum = Number(cfg.efeito_intensidade);
  estado.efeitoIntensidade = Number.isFinite(intNum) ? Math.max(10, Math.min(100, Math.round(intNum))) : base.efeito_intensidade;
  const rngInt = $el("rng-efeito-intensidade");
  if (rngInt) rngInt.value = estado.efeitoIntensidade;
  definirTexto("ap-efeito-int-val", `${estado.efeitoIntensidade}%`);

  const efeitoAlvo = (typeof cfg.efeito === "string" && EFEITOS_EASYR.some(e => e.id === cfg.efeito))
    ? cfg.efeito
    : base.efeito;
  aplicarEfeitoVisual(efeitoAlvo);

  estado.somAtivo = cfg.som_ativo !== undefined ? Boolean(cfg.som_ativo) : base.som_ativo;
  const volNum = Number(cfg.som_volume);
  estado.somVolume = Number.isFinite(volNum) ? Math.max(0, Math.min(100, Math.round(volNum))) : base.som_volume;
  const chkSom = $el("chk-som-interface");
  if (chkSom) chkSom.checked = estado.somAtivo;
  const rngVol = $el("rng-som-volume");
  if (rngVol) rngVol.value = estado.somVolume;
  definirTexto("ap-som-vol-val", `${estado.somVolume}%`);

  const alfaNum = parseFloat(cfg.alfa);
  selecionarAlfa((!isNaN(alfaNum) && alfaNum > 0 && alfaNum < 1) ? alfaNum : base.alfa);

  if (Array.isArray(cfg.paleta) && cfg.paleta.length > 0) {
    estado.paletaGraficos = [...cfg.paleta];
    estado.indiceCorAtiva = 0;
  }

  if (cfg.grafico_config && typeof cfg.grafico_config === "object") {
    estado.graficoConfig = { ...criarConfigGraficoPadrao(), ...cfg.grafico_config };
  }
}

async function carregarPreferenciasPadrao() {
  let prefsLidas = null;
  const api = obterApiPython();
  if (api && typeof api.carregar_preferencias === "function") {
    try {
      const res = await api.carregar_preferencias();
      if (res && res.ok && res.prefs && typeof res.prefs === "object") {
        prefsLidas = res.prefs;
      }
    } catch (_e) {
      // Fallback para localStorage
    }
  }

  if (!prefsLidas) {
    try {
      const bruto = localStorage.getItem(STORAGE_PREFS_PADRAO_KEY);
      if (bruto) prefsLidas = JSON.parse(bruto);
    } catch (_e) {
      prefsLidas = null;
    }
  }

  aplicarObjetoPreferencias(prefsLidas || obterPreferenciasPadraoSistema());
}

async function persistirPreferenciasAutomatico() {
  const payloadPrefs = montarObjetoPreferenciasAtual();
  try {
    localStorage.setItem(STORAGE_PREFS_PADRAO_KEY, JSON.stringify(payloadPrefs));
  } catch (_e) {
    // Ignora
  }
  const api = obterApiPython();
  if (api && typeof api.salvar_preferencias === "function") {
    try {
      await api.salvar_preferencias(payloadPrefs);
    } catch (_e) {
      // Ignora
    }
  }
}

async function salvarPreferenciasPadrao(btnOrigem = null) {
  const payloadPrefs = montarObjetoPreferenciasAtual();
  let salvou = false;

  try {
    localStorage.setItem(STORAGE_PREFS_PADRAO_KEY, JSON.stringify(payloadPrefs));
    salvou = true;
  } catch (_e) {
    // Continua tentando via Python
  }

  const api = obterApiPython();
  if (api && typeof api.salvar_preferencias === "function") {
    try {
      const res = await api.salvar_preferencias(payloadPrefs);
      if (res && res.ok) salvou = true;
    } catch (_e) {
      // Ignora se já salvou no localStorage
    }
  }

  if (salvou) {
    if (btnOrigem) {
      btnOrigem.textContent = tr("btn_padrao_salvo");
      setTimeout(() => {
        btnOrigem.textContent = tr("btn_salvar_padrao");
      }, 1400);
    }
    mostrarNotificacao(
      porIdioma(
        "Preferências padrão salvas para as próximas sessões.",
        "Default preferences saved for future sessions.",
        "Preferencias predeterminadas guardadas para próximas sesiones.",
        "Standard-Einstellungen für zukünftige Sitzungen gespeichert."
      ),
      "sucesso"
    );
  } else {
    mostrarNotificacao(
      porIdioma(
        "Não foi possível salvar as preferências padrão localmente.",
        "Could not save default preferences locally.",
        "No se pudieron guardar las preferencias localmente.",
        "Standard-Einstellungen konnten lokal nicht gespeichert werden."
      ),
      "erro"
    );
  }
}

function carregarPresetsSalvos() {
  try {
    const bruto = localStorage.getItem(STORAGE_PRESETS_KEY);
    if (!bruto) return;
    const lido = JSON.parse(bruto);
    if (Array.isArray(lido) && lido.length === 3) {
      presetsGraficos = lido.map((item, idx) => ({
        nome: (item && typeof item.nome === "string" && item.nome.trim()) ? item.nome.trim() : `Personalizado ${idx + 1}`,
        config: (item && item.config && typeof item.config === "object") ? item.config : null,
        paleta: (item && Array.isArray(item.paleta) && item.paleta.length > 0) ? item.paleta : null
      }));
    }
  } catch (_e) {
    // Mantém padrão
  }
}

function persistirPresets() {
  try {
    localStorage.setItem(STORAGE_PRESETS_KEY, JSON.stringify(presetsGraficos));
  } catch (_e) {
    // Ignora
  }
}

function nomePresetLocalizado(nome, idx) {
  return /^Personalizado \d+$/.test(nome)
    ? porIdioma(`Personalizado ${idx + 1}`, `Custom ${idx + 1}`, `Personalizado ${idx + 1}`, `Profil ${idx + 1}`)
    : nome;
}

function renderizarBotoesPresets() {
  const barra = $el("bar-presets-grafico");
  if (!barra) return;

  barra.innerHTML = presetsGraficos.map((preset, idx) => {
    const nomeVisivel = nomePresetLocalizado(preset.nome, idx);
    const nomeEsc = escaparHtml(nomeVisivel);
    const ativoCls = presetAtivo === idx ? "ativo" : "";

    if (presetEditando === idx) {
      return `
        <div class="preset-chip ${ativoCls}">
          <input
            type="text"
            class="preset-rename-input"
            id="input-rename-preset-${idx}"
            maxlength="24"
            value="${nomeEsc}"
            onkeydown="tratarTeclaRenamePreset(event, ${idx})"
            onblur="confirmarRenamePreset(${idx}, this.value)"
          />
        </div>
      `;
    }

    const temDados = Boolean(preset.config);
    const statusTip = temDados
      ? porIdioma(
          `Clique para carregar "${nomeVisivel}"`,
          `Click to load "${nomeVisivel}"`,
          `Haga clic para cargar "${nomeVisivel}"`,
          `Klicken, um "${nomeVisivel}" zu laden`
        )
      : porIdioma(
          `"${nomeVisivel}" ainda vazio — clique no disquete ao lado para salvar sua configuração atual`,
          `"${nomeVisivel}" is empty — click the save icon next to it to store your current settings`,
          `"${nomeVisivel}" está vacío — haga clic en el disquete al lado para guardar su configuración actual`,
          `"${nomeVisivel}" ist leer — klicken Sie auf das Speichersymbol daneben, um die aktuelle Einstellung zu sichern`
        );
    const tipSalvar = porIdioma("Salvar configurações atuais", "Save current settings", "Guardar configuración actual", "Aktuelle Einstellungen speichern");
    const tipRenomear = porIdioma("Renomear", "Rename", "Renombrar", "Umbenennen");

    return `
      <div class="preset-chip ${ativoCls}">
        <span
          class="preset-chip-nome ${temDados ? "" : "vazio"}"
          title="${escaparHtml(statusTip)}"
          onclick="aplicarPresetPersonalizado(${idx})"
          ondblclick="iniciarRenamePreset(${idx}, event)"
        >${nomeEsc}</span>
        <button type="button" class="preset-chip-btn" id="btn-save-preset-${idx}" title="${escaparHtml(tipSalvar)}" onclick="salvarPresetPersonalizado(${idx}, event)">💾</button>
        <button type="button" class="preset-chip-btn" title="${escaparHtml(tipRenomear)}" onclick="iniciarRenamePreset(${idx}, event)">✎</button>
      </div>
    `;
  }).join("");

  if (presetEditando !== null) {
    const inp = $el(`input-rename-preset-${presetEditando}`);
    if (inp) {
      inp.focus();
      inp.select();
    }
  }
}

function salvarPresetPersonalizado(idx, evento) {
  if (evento) evento.stopPropagation();
  presetsGraficos[idx] = {
    nome: presetsGraficos[idx].nome,
    config: { ...estado.graficoConfig, ponto_formas: [...estado.graficoConfig.ponto_formas] },
    paleta: [...estado.paletaGraficos]
  };
  presetAtivo = idx;
  persistirPresets();
  renderizarBotoesPresets();

  definirTexto(`btn-save-preset-${idx}`, "✓");
  setTimeout(() => definirTexto(`btn-save-preset-${idx}`, "💾"), 1100);
}

function aplicarPresetPersonalizado(idx) {
  const preset = presetsGraficos[idx];
  if (!preset || !preset.config) {
    const nomePerfil = preset ? nomePresetLocalizado(preset.nome, idx) : nomePresetLocalizado("", idx);
    mostrarNotificacao(
      porIdioma(
        `O perfil "${nomePerfil}" ainda não possui configuração salva.`,
        `Profile "${nomePerfil}" has no saved configuration yet.`,
        `El perfil "${nomePerfil}" aún no tiene configuración guardada.`,
        `Das Profil "${nomePerfil}" hat noch keine gespeicherte Konfiguration.`
      ),
      "info"
    );
    return;
  }

  estado.graficoConfig = { ...criarConfigGraficoPadrao(), ...preset.config };
  if (Array.isArray(preset.paleta) && preset.paleta.length > 0) {
    estado.paletaGraficos = [...preset.paleta];
    estado.indiceCorAtiva = 0;
    renderizarPaleta();
    sincronizarHsvComHex(estado.paletaGraficos[0]);
  }

  presetAtivo = idx;
  sincronizarFormularioGrafico();
  renderizarBotoesPresets();
  renderizarSeletorMarcadores();
  renderizarPreviewGrafico();
}

function iniciarRenamePreset(idx, evento) {
  if (evento) evento.stopPropagation();
  presetEditando = idx;
  renderizarBotoesPresets();
}

function tratarTeclaRenamePreset(evento, idx) {
  if (evento.key === "Enter") {
    evento.preventDefault();
    confirmarRenamePreset(idx, evento.target.value);
  } else if (evento.key === "Escape") {
    presetEditando = null;
    renderizarBotoesPresets();
  }
}

function confirmarRenamePreset(idx, novoNome) {
  if (presetEditando !== idx) return;
  const limpo = String(novoNome || "").trim();
  if (limpo) {
    presetsGraficos[idx].nome = limpo;
    persistirPresets();
  }
  presetEditando = null;
  renderizarBotoesPresets();
}


//========= 2. CONTROLE DE SIGNIFICÂNCIA (ALFA) ==============
function selecionarAlfa(valor) {
  estado.alfa = valor;
  definirValor("input-alfa", valor);
  document.querySelectorAll(".alfa-pill").forEach(pill => {
    pill.classList.toggle("ativo", parseFloat(pill.dataset.val) === valor);
  });
}

function atualizarAlfaManual(valorStr) {
  const num = parseFloat(valorStr);
  if (!isNaN(num) && num > 0 && num < 1) {
    estado.alfa = num;
    document.querySelectorAll(".alfa-pill").forEach(pill => {
      pill.classList.toggle("ativo", Math.abs(parseFloat(pill.dataset.val) - num) < 0.0001);
    });
  }
}


//========= 3. SELETOR DE CORES HSV, SWATCHES E PALETA ==============
function inicializarSeletorCores() {
  const grid = $el("grid-swatches");
  if (grid) {
    grid.innerHTML = SWATCHES_BASE.map(hex => `
      <div class="swatch-btn" style="background:${hex};" title="${hex}" onclick="selecionarSwatchRapido('${hex}')"></div>
    `).join("");
  }

  const canvas = $el("canvas-espectro");
  if (canvas && !seletorCoresInicializado) {
    seletorCoresInicializado = true;

    const clicarCanvas = (evento) => {
      const rect = canvas.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const limitar = v => Math.max(0, Math.min(1, v));
      estado.satAtual = limitar((evento.clientX - rect.left) / rect.width);
      estado.valAtual = 1 - limitar((evento.clientY - rect.top) / rect.height);
      aplicarCorSelecionada(hsvParaHex(estado.matizAtual, estado.satAtual, estado.valAtual));
      desenharEspectro(estado.matizAtual);
    };

    let arrastando = false;
    canvas.addEventListener("mousedown", e => { arrastando = true; clicarCanvas(e); });
    window.addEventListener("mousemove", e => { if (arrastando) clicarCanvas(e); });
    window.addEventListener("mouseup", () => { arrastando = false; });
  }

  desenharEspectro(estado.matizAtual);
  renderizarPaleta();
}

function desenharEspectro(matiz) {
  const canvas = $el("canvas-espectro");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const w = canvas.width;
  const h = canvas.height;

  ctx.clearRect(0, 0, w, h);
  ctx.fillStyle = `hsl(${matiz}, 100%, 50%)`;
  ctx.fillRect(0, 0, w, h);

  const gradBranco = ctx.createLinearGradient(0, 0, w, 0);
  gradBranco.addColorStop(0, "#FFFFFF");
  gradBranco.addColorStop(1, "rgba(255, 255, 255, 0)");
  ctx.fillStyle = gradBranco;
  ctx.fillRect(0, 0, w, h);

  const gradPreto = ctx.createLinearGradient(0, 0, 0, h);
  gradPreto.addColorStop(0, "rgba(0, 0, 0, 0)");
  gradPreto.addColorStop(1, "#000000");
  ctx.fillStyle = gradPreto;
  ctx.fillRect(0, 0, w, h);

  const cx = Math.max(5, Math.min(w - 5, Math.round(estado.satAtual * w)));
  const cy = Math.max(5, Math.min(h - 5, Math.round((1 - estado.valAtual) * h)));
  [[5.5, "#000000", 2.5], [4.5, "#FFFFFF", 1.6]].forEach(([raio, cor, largura]) => {
    ctx.beginPath();
    ctx.arc(cx, cy, raio, 0, Math.PI * 2);
    ctx.strokeStyle = cor;
    ctx.lineWidth = largura;
    ctx.stroke();
  });
}

function mudarMatiz(valor) {
  estado.matizAtual = Number(valor);
  aplicarCorSelecionada(hsvParaHex(estado.matizAtual, estado.satAtual, estado.valAtual));
  desenharEspectro(estado.matizAtual);
}

function selecionarSwatchRapido(hex) {
  aplicarCorSelecionada(hex);
  sincronizarHsvComHex(hex);
}

function sincronizarHsvComHex(hex) {
  const m = /^#?([0-9A-Fa-f]{6})$/.exec(String(hex || "").trim());
  if (!m) return;
  const [r, g, b] = [0, 2, 4].map(i => parseInt(m[1].slice(i, i + 2), 16) / 255);

  const max = Math.max(r, g, b);
  const min = Math.min(r, g, b);
  const d = max - min;

  let h = estado.matizAtual;
  if (d !== 0) {
    if (max === r) h = ((g - b) / d + (g < b ? 6 : 0)) * 60;
    else if (max === g) h = ((b - r) / d + 2) * 60;
    else h = ((r - g) / d + 4) * 60;
  }

  estado.matizAtual = Math.round(h);
  estado.satAtual = max === 0 ? 0 : d / max;
  estado.valAtual = max;

  definirValor("slider-matiz", estado.matizAtual);
  desenharEspectro(estado.matizAtual);
}

function hsvParaHex(h, s, v) {
  const c = v * s;
  const x = c * (1 - Math.abs(((h / 60) % 2) - 1));
  const m = v - c;
  const [r1, g1, b1] = [[c, x, 0], [x, c, 0], [0, c, x], [0, x, c], [x, 0, c], [c, 0, x]][Math.min(5, Math.floor(h / 60))];
  return "#" + [r1, g1, b1]
    .map(ch => Math.max(0, Math.min(255, Math.round((ch + m) * 255))).toString(16).padStart(2, "0"))
    .join("")
    .toUpperCase();
}

function aplicarCorSelecionada(hex) {
  estado.paletaGraficos[estado.indiceCorAtiva] = hex.toUpperCase();
  renderizarPaleta();
  renderizarPreviewGrafico();
}

function digitarHex(texto) {
  let limpo = texto.trim().toUpperCase();
  if (!limpo.startsWith("#")) limpo = "#" + limpo;
  if (/^#[0-9A-F]{6}$/.test(limpo)) {
    estado.paletaGraficos[estado.indiceCorAtiva] = limpo;
    renderizarPaleta();
    sincronizarHsvComHex(limpo);
    renderizarPreviewGrafico();
  }
}

function selecionarSlotCor(indice) {
  estado.indiceCorAtiva = indice;
  renderizarPaleta();
  sincronizarHsvComHex(estado.paletaGraficos[indice]);
  renderizarPreviewGrafico();
}

function adicionarSlotCor() {
  if (estado.paletaGraficos.length >= 10) return;
  estado.paletaGraficos.push("#8C5832");
  selecionarSlotCor(estado.paletaGraficos.length - 1);
}

function removerSlotCor(evento, indice) {
  evento.stopPropagation();
  if (estado.paletaGraficos.length <= 1) return;
  estado.paletaGraficos.splice(indice, 1);
  if (estado.indiceCorAtiva >= estado.paletaGraficos.length) {
    estado.indiceCorAtiva = estado.paletaGraficos.length - 1;
  }
  selecionarSlotCor(estado.indiceCorAtiva);
}

function renderizarPaleta() {
  const corAtual = estado.paletaGraficos[estado.indiceCorAtiva] || "#F2A33A";
  const prev = $el("preview-cor");

  if (prev) prev.style.background = corAtual;
  definirValor("input-hex", corAtual);
  definirTexto("lbl-slot-ativo", `${porIdioma("Cor", "Color", "Color", "Farbe")} ${estado.indiceCorAtiva + 1}`);

  const box = $el("container-paleta");
  if (!box) return;
  box.innerHTML = estado.paletaGraficos.map((cor, idx) => `
    <div class="cor-slot ${idx === estado.indiceCorAtiva ? "selecionado" : ""}" onclick="selecionarSlotCor(${idx})">
      <span class="cor-bolinha" style="background:${cor};"></span>
      <span>${cor}</span>
      ${estado.paletaGraficos.length > 1 ? `<span class="cor-remover" onclick="removerSlotCor(event, ${idx})">×</span>` : ""}
    </div>
  `).join("");
}
