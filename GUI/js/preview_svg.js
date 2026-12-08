//========= 1. PRÉ-VISUALIZAÇÃO VETORIAL AO VIVO (<SVG>) ==============
function svgEl(tag, attrs = {}, texto = null) {
  const ns = "http://www.w3.org/2000/svg";
  const el = document.createElementNS(ns, tag);
  Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, String(v)));
  if (texto !== null) el.textContent = texto;
  return el;
}

function desenharMarcadorSvg(svg, pch, cx, cy, r, cor) {
  switch (Number(pch)) {
    case 17:
      svg.appendChild(svgEl("polygon", {
        points: `${cx},${cy - r * 1.15} ${cx - r * 1.05},${cy + r * 0.9} ${cx + r * 1.05},${cy + r * 0.9}`,
        fill: cor
      }));
      break;
    case 2:
      svg.appendChild(svgEl("polygon", {
        points: `${cx},${cy - r * 1.15} ${cx - r * 1.05},${cy + r * 0.9} ${cx + r * 1.05},${cy + r * 0.9}`,
        fill: "none",
        stroke: cor,
        "stroke-width": 1.6
      }));
      break;
    case 15:
      svg.appendChild(svgEl("rect", {
        x: cx - r * 0.9, y: cy - r * 0.9, width: r * 1.8, height: r * 1.8, fill: cor
      }));
      break;
    case 0:
      svg.appendChild(svgEl("rect", {
        x: cx - r * 0.9, y: cy - r * 0.9, width: r * 1.8, height: r * 1.8,
        fill: "none", stroke: cor, "stroke-width": 1.6
      }));
      break;
    case 18:
      svg.appendChild(svgEl("polygon", {
        points: `${cx},${cy - r * 1.15} ${cx + r * 1.15},${cy} ${cx},${cy + r * 1.15} ${cx - r * 1.15},${cy}`,
        fill: cor
      }));
      break;
    case 1:
      svg.appendChild(svgEl("circle", {
        cx, cy, r, fill: "none", stroke: cor, "stroke-width": 1.6
      }));
      break;
    case 4:
      svg.appendChild(svgEl("line", {
        x1: cx - r * 0.85, y1: cy - r * 0.85, x2: cx + r * 0.85, y2: cy + r * 0.85,
        stroke: cor, "stroke-width": 1.7
      }));
      svg.appendChild(svgEl("line", {
        x1: cx - r * 0.85, y1: cy + r * 0.85, x2: cx + r * 0.85, y2: cy - r * 0.85,
        stroke: cor, "stroke-width": 1.7
      }));
      break;
    default:
      svg.appendChild(svgEl("circle", { cx, cy, r, fill: cor }));
  }
}

function extrairDadosReaisPreview(colTrat, varResp) {
  if (!estado.dados || !colTrat || !varResp) return null;
  const fonteLinhas = (Array.isArray(estado.dados.linhas) && estado.dados.linhas.length > 0)
    ? estado.dados.linhas
    : (Array.isArray(estado.dados.amostra_preview) ? estado.dados.amostra_preview : []);
  if (fonteLinhas.length === 0) return null;

  const cabs = estado.dados.cabecalhos || (estado.dados.colunas || []).map(c => c.nome);
  const idxTrat = cabs.indexOf(colTrat);
  const idxResp = cabs.indexOf(varResp);
  if (idxTrat === -1 || idxResp === -1) return null;

  const grupos = new Map();
  fonteLinhas.forEach(linha => {
    const trat = String(linha[idxTrat] ?? "").trim();
    const num = parseFloat(String(linha[idxResp] ?? "").replace(",", "."));
    if (!trat || isNaN(num)) return;
    if (!grupos.has(trat)) grupos.set(trat, []);
    grupos.get(trat).push(num);
  });

  if (grupos.size === 0) return null;
  return Array.from(grupos.entries()).slice(0, 8).map(([nome, vals]) => {
    const n = vals.length;
    const media = vals.reduce((a, b) => a + b, 0) / n;
    const variancia = n > 1 ? vals.reduce((s, v) => s + Math.pow(v - media, 2), 0) / (n - 1) : 0;
    const dp = Math.sqrt(variancia);
    const epm = n > 0 ? dp / Math.sqrt(n) : 0;
    const ord = [...vals].sort((a, b) => a - b);
    return {
      nome,
      vals: ord,
      media,
      dp,
      epm,
      ic: 1.96 * epm,
      min: ord[0],
      q1: ord[Math.floor((n - 1) * 0.25)],
      mediana: ord[Math.floor((n - 1) * 0.5)],
      q3: ord[Math.floor((n - 1) * 0.75)],
      max: ord[n - 1]
    };
  });
}

function modoPreviewAtual() {
  const sel = $el("preview-modo-tipo");
  const escolhido = sel ? sel.value : "auto";
  if (escolhido !== "auto") return escolhido;

  const id = (estado.analiseAtual && estado.analiseAtual.id) || "DIC";
  if (id === "DUNNETT") return "dunnett";
  if (id === "REGRESSAO") return "regressao";
  if (id === "BOXPLOT") return "boxplot";
  if (id === "NORMALIDADE") return "distribuicao";
  if (id === "PCA") return "pca";
  if (id === "CORRELACAO") return "correlacao";
  if (id === "AGRUPAMENTO") return "dendrograma";
  return "barras";
}

function corDoPontoPreview(cfg, corSerie, corTexto) {
  if (cfg.ponto_cor_modo === "destaque") return "#D9381E";
  if (cfg.ponto_cor_modo === "paleta") return corSerie;
  return corTexto;
}

function renderizarPreviewGrafico() {
  const svg = $el("svg-preview-grafico");
  if (!svg) return;

  const wrap = $el("preview-canvas-wrap");
  const cfg = estado.graficoConfig;
  if (wrap) {
    wrap.classList.toggle("checkerboard", cfg.fundo === "transparent");
  }

  svg.innerHTML = "";
  const W = 560;
  const H = 430;
  const paleta = estado.paletaGraficos.length > 0 ? estado.paletaGraficos : ["#F2A33A", "#503C2C", "#2E7D6B"];
  const formas = (Array.isArray(cfg.ponto_formas) && cfg.ponto_formas.length > 0) ? cfg.ponto_formas : [16];
  const corTexto = cfg.cor_texto || "#000000";
  const fontFam = cfg.fonte_familia === "serif" ? "Georgia, 'Times New Roman', serif" : "Arial, Helvetica, sans-serif";
  const escalaFonte = (Number(cfg.fonte_tamanho) || 12) / 12;
  const modo = modoPreviewAtual();

  if (cfg.fundo !== "transparent") {
    svg.appendChild(svgEl("rect", { x: 0, y: 0, width: W, height: H, fill: "#FFFFFF" }));
  }

  const varResp = Array.from(estado.varsSelecionadas)[0] || porIdioma("Variável Resposta", "Response Variable", "Variable Respuesta", "Zielvariable");
  const nomeAna = nomeAnaliseLocalizado(estado.analiseAtual) || "EasyR";
  const tituloTexto = cfg.sem_titulo ? "" : (String(cfg.titulo_grafico || "").trim() || `${nomeAna} — ${varResp}`);

  const padL = cfg.legenda === "left" ? 132 : 70;
  const padR = cfg.legenda === "right" ? 115 : 28;
  const padT = (tituloTexto ? 44 : 24) + (cfg.legenda === "top" ? 28 : 0);
  const padB = (cfg.angulo_x > 0 ? 78 : 56) + (cfg.legenda === "bottom" ? 28 : 0);
  const plotW = W - padL - padR;
  const plotH = H - padT - padB;

  if (tituloTexto) {
    svg.appendChild(svgEl("text", {
      x: padL + plotW / 2,
      y: 25,
      "text-anchor": "middle",
      fill: corTexto,
      "font-family": fontFam,
      "font-size": Math.round(14 * escalaFonte),
      "font-weight": "700"
    }, tituloTexto.slice(0, 46)));
  }

  const colTrat = estado.fatoresSelecionados.tratamento || estado.fatoresSelecionados.fator_a || estado.fatoresSelecionados.parcela || estado.fatoresSelecionados.dose;
  const seriesReais = extrairDadosReaisPreview(colTrat, varResp) || [
    { nome: "T1", vals: [42, 46, 49], media: 45.7, dp: 3.5, epm: 2.0, ic: 3.9, min: 42, q1: 44, mediana: 46, q3: 47.5, max: 49 },
    { nome: "T2", vals: [60, 64, 68], media: 64.0, dp: 4.0, epm: 2.3, ic: 4.5, min: 60, q1: 62, mediana: 64, q3: 66, max: 68 },
    { nome: "T3", vals: [51, 55, 58], media: 54.7, dp: 3.5, epm: 2.0, ic: 3.9, min: 51, q1: 53, mediana: 55, q3: 56.5, max: 58 },
    { nome: "T4", vals: [72, 77, 81], media: 76.7, dp: 4.5, epm: 2.6, ic: 5.1, min: 72, q1: 74.5, mediana: 77, q3: 79, max: 81 }
  ];
  const labels = seriesReais.map(s => s.nome);

  // Grade auxiliar (não se aplica à matriz de correlação nem dendrograma)
  if (cfg.grid !== "none" && modo !== "correlacao" && modo !== "dendrograma") {
    const passos = cfg.grid === "both" ? [0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9] : [0.2, 0.4, 0.6, 0.8];
    passos.forEach((f, idx) => {
      const principal = cfg.grid !== "both" || idx % 2 === 1;
      const corLinha = principal ? "#DCDCDC" : "#EFEFEF";
      const y = padT + plotH * f;
      svg.appendChild(svgEl("line", { x1: padL, y1: y, x2: padL + plotW, y2: y, stroke: corLinha, "stroke-width": 1 }));
      if (cfg.grid === "major" || cfg.grid === "both") {
        const x = padL + plotW * f;
        svg.appendChild(svgEl("line", { x1: x, y1: padT, x2: x, y2: padT + plotH, stroke: corLinha, "stroke-width": 1 }));
      }
    });
  }

  // Moldura / Eixos conforme tema
  if (modo !== "correlacao" && modo !== "dendrograma") {
    if (cfg.tema === "bw") {
      svg.appendChild(svgEl("rect", { x: padL, y: padT, width: plotW, height: plotH, fill: "none", stroke: corTexto, "stroke-width": 1.3 }));
    } else if (cfg.tema === "light") {
      svg.appendChild(svgEl("rect", { x: padL, y: padT, width: plotW, height: plotH, fill: "rgba(0,0,0,0.015)", stroke: "#9E9E9E", "stroke-width": 1.1 }));
    } else if (cfg.tema === "classic") {
      svg.appendChild(svgEl("polyline", {
        points: `${padL},${padT} ${padL},${padT + plotH} ${padL + plotW},${padT + plotH}`,
        fill: "none", stroke: corTexto, "stroke-width": 1.4
      }));
    }
  }

  // Escala real do eixo Y (respeita limites manuais y_min / y_max e alerta se houver corte)
  const todosValores = seriesReais.flatMap(s => [...s.vals, s.media + s.dp, s.media - s.dp]);
  const rawMax = Math.max(...todosValores, 1);
  const rawMin = Math.min(...todosValores, 0);
  const temNegativo = rawMin < 0;
  const yMinAuto = temNegativo ? rawMin * 1.12 : (cfg.ancorar_zero ? 0 : rawMin * 0.9);
  const yMaxAuto = rawMax > 0 ? rawMax * 1.16 : 1;

  const yMinUsr = parseLimitePreview(cfg.y_min);
  const yMaxUsr = parseLimitePreview(cfg.y_max);
  const xMinUsr = parseLimitePreview(cfg.x_min);
  const xMaxUsr = parseLimitePreview(cfg.x_max);

  let yMin = yMinUsr !== null ? yMinUsr : yMinAuto;
  let yMax = yMaxUsr !== null ? yMaxUsr : yMaxAuto;
  let alertaCortePreview = "";

  if (yMin >= yMax) {
    yMin = yMinAuto;
    yMax = yMaxAuto;
    alertaCortePreview = porIdioma("⚠ Limite Y inválido (Mín ≥ Máx)", "⚠ Invalid Y limit (Min ≥ Max)", "⚠ Límite Y inválido (Mín ≥ Máx)", "⚠ Ungültiges Y-Limit (Min ≥ Max)");
  } else if ((yMaxUsr !== null && yMaxUsr < rawMax) || (yMinUsr !== null && yMinUsr > rawMin)) {
    alertaCortePreview = porIdioma("⚠ Limite Y corta parte dos dados (sugerido: Auto)", "⚠ Y limit clips data (recommended: Auto)", "⚠ El límite Y recorta datos (sugerido: Auto)", "⚠ Y-Limit schneidet Daten ab (empfohlen: Auto)");
  } else if (xMinUsr !== null && xMaxUsr !== null && xMinUsr >= xMaxUsr) {
    alertaCortePreview = porIdioma("⚠ Limite X inválido (Mín ≥ Máx)", "⚠ Invalid X limit (Min ≥ Max)", "⚠ Límite X inválido (Mín ≥ Máx)", "⚠ Ungültiges X-Limit (Min ≥ Max)");
  }

  const yParaPx = val => padT + plotH * (1 - Math.max(0, Math.min(1, (val - yMin) / Math.max(1e-9, yMax - yMin))));
  const passoYUsr = parseLimitePreview(cfg.passo_y);

  if (modo !== "correlacao" && modo !== "dendrograma" && modo !== "pca") {
    let ticksY = [];
    if (passoYUsr !== null && passoYUsr > 0) {
      const nTicksEst = Math.floor((yMax - yMin) / passoYUsr) + 1;
      if (nTicksEst > 30) {
        alertaCortePreview = porIdioma("⚠ Intervalo Y muito pequeno para esta escala", "⚠ Y step too small for this scale", "⚠ Intervalo Y muy pequeño para esta escala", "⚠ Y-Schritt zu klein für diese Skala");
        ticksY = [0, 0.25, 0.5, 0.75, 1].map(f => yMin + f * (yMax - yMin));
      } else {
        const inicio = Math.ceil(yMin / passoYUsr) * passoYUsr;
        for (let v = inicio; v <= yMax + 1e-9; v += passoYUsr) {
          ticksY.push(Number(v.toFixed(6)));
        }
        if (ticksY.length === 0) ticksY = [yMin, yMax];
      }
    } else {
      ticksY = [0, 0.25, 0.5, 0.75, 1].map(f => yMin + f * (yMax - yMin));
    }

    const casasDec = (passoYUsr && passoYUsr < 1) ? 2 : (Math.abs(yMax - yMin) >= 10 ? 0 : 2);
    ticksY.forEach(valTick => {
      const f = (valTick - yMin) / Math.max(1e-9, yMax - yMin);
      const y = padT + plotH * (1 - f);
      svg.appendChild(svgEl("text", {
        x: padL - 8, y: y + 4, "text-anchor": "end",
        fill: corTexto, "font-family": fontFam, "font-size": Math.round(10.5 * escalaFonte)
      }, valTick.toFixed(casasDec)));
    });
  }

  // Desenho específico por modo
  if (modo === "regressao") {
    const nSeries = Math.min(3, Math.max(1, formas.length));
    const dashPatterns = ["none", "6,4", "2,3"];

    for (let s = 0; s < nSeries; s++) {
      const corSerie = paleta[s % paleta.length];
      const pchSerie = formas[s % formas.length];
      const dash = cfg.reg_linetype ? dashPatterns[s % dashPatterns.length] : "none";
      const pts = [];

      for (let i = 0; i <= 20; i++) {
        const t = i / 20;
        const x = padL + t * plotW;
        const curva = 0.25 + (0.62 - s * 0.12) * Math.sin(t * Math.PI * 0.85) + s * 0.08;
        const y = padT + plotH * (1 - Math.min(0.92, Math.max(0.12, curva)));
        pts.push([x, y]);
      }

      if (cfg.reg_ic) {
        const sup = pts.map(([x, y]) => `${x},${Math.max(padT + 4, y - 12)}`).join(" ");
        const inf = [...pts].reverse().map(([x, y]) => `${x},${Math.min(padT + plotH - 4, y + 12)}`).join(" ");
        svg.appendChild(svgEl("polygon", { points: `${sup} ${inf}`, fill: corSerie, "fill-opacity": 0.16 }));
      }

      svg.appendChild(svgEl("polyline", {
        points: pts.map(([x, y]) => `${x},${y}`).join(" "),
        fill: "none", stroke: corSerie, "stroke-width": 2.3, "stroke-dasharray": dash
      }));

      [0, 5, 10, 15, 20].forEach(idx => {
        const [px, py] = pts[idx];
        const corPt = corDoPontoPreview(cfg, corSerie, corTexto);
        desenharMarcadorSvg(svg, pchSerie, px, py, 4.4, corPt);
      });
    }

    if (cfg.reg_equacao) {
      svg.appendChild(svgEl("text", {
        x: padL + 14, y: padT + 22,
        fill: corTexto, "font-family": fontFam, "font-size": Math.round(11 * escalaFonte), "font-weight": "700"
      }, "y = 18.4 + 2.65x − 0.04x²   (R² = 0.94*)"));
    }

    labels.forEach((lbl, i) => {
      const cx = padL + (plotW / Math.max(1, labels.length - 1)) * i;
      desenharRotuloEixoX(svg, lbl, cx, padT + plotH + 16, cfg.angulo_x, corTexto, fontFam, escalaFonte);
    });
  } else if (modo === "boxplot") {
    const slotW = plotW / seriesReais.length;
    const boxW = Math.min(44, slotW * 0.5);
    seriesReais.forEach((serie, i) => {
      const cx = padL + slotW * (i + 0.5);
      const cor = paleta[i % paleta.length];
      const pchSerie = formas[i % formas.length];
      const yMinPx = yParaPx(serie.min);
      const yQ1Px = yParaPx(serie.q1);
      const yMedPx = yParaPx(serie.mediana);
      const yQ3Px = yParaPx(serie.q3);
      const yMaxPx = yParaPx(serie.max);

      svg.appendChild(svgEl("line", { x1: cx, y1: yMaxPx, x2: cx, y2: yMinPx, stroke: corTexto, "stroke-width": 1.3 }));
      svg.appendChild(svgEl("rect", {
        x: cx - boxW / 2, y: yQ3Px, width: boxW, height: Math.max(4, yQ1Px - yQ3Px),
        fill: cor, "fill-opacity": 0.85, stroke: corTexto, "stroke-width": 1.3
      }));
      svg.appendChild(svgEl("line", { x1: cx - boxW / 2, y1: yMedPx, x2: cx + boxW / 2, y2: yMedPx, stroke: corTexto, "stroke-width": 2.2 }));

      if (cfg.mostrar_pontos) {
        const corPt = cfg.ponto_cor_modo === "paleta" ? "#FFFFFF" : corDoPontoPreview(cfg, cor, corTexto);
        serie.vals.slice(0, 6).forEach((vReal, k, arr) => {
          const offset = arr.length > 1 ? ((k / (arr.length - 1)) - 0.5) * (boxW * 0.45) : 0;
          desenharMarcadorSvg(svg, pchSerie, cx + offset, yParaPx(vReal), 3.6, corPt);
        });
      }

      desenharRotuloEixoX(svg, serie.nome, cx, padT + plotH + 16, cfg.angulo_x, corTexto, fontFam, escalaFonte);
    });
  } else if (modo === "distribuicao") {
    const corBar = paleta[0] || "#F2A33A";
    const alturas = [0.22, 0.52, 0.84, 0.92, 0.64, 0.30];
    const barW = plotW / alturas.length;
    alturas.forEach((h, i) => {
      const bx = padL + i * barW;
      const bh = h * plotH * 0.85;
      const by = padT + plotH - bh;
      svg.appendChild(svgEl("rect", {
        x: bx + 1, y: by, width: Math.max(4, barW - 2), height: bh,
        fill: corBar, "fill-opacity": 0.72, stroke: corTexto, "stroke-width": 0.9
      }));
    });
    const ptsNorm = [];
    for (let i = 0; i <= 30; i++) {
      const t = (i / 30) * 4 - 2;
      const gauss = Math.exp(-0.5 * t * t);
      ptsNorm.push(`${padL + (i / 30) * plotW},${padT + plotH - gauss * plotH * 0.86}`);
    }
    svg.appendChild(svgEl("polyline", {
      points: ptsNorm.join(" "),
      fill: "none", stroke: "#B71C1C", "stroke-width": 2.2, "stroke-dasharray": "6,4"
    }));
  } else if (modo === "pca") {
    const cx0 = padL + plotW * 0.52;
    const cy0 = padT + plotH * 0.5;
    svg.appendChild(svgEl("line", { x1: padL, y1: cy0, x2: padL + plotW, y2: cy0, stroke: "#CCCCCC", "stroke-dasharray": "4,4" }));
    svg.appendChild(svgEl("line", { x1: cx0, y1: padT, x2: cx0, y2: padT + plotH, stroke: "#CCCCCC", "stroke-dasharray": "4,4" }));

    const grupos = [{ dx: -75, dy: -42 }, { dx: 70, dy: -30 }, { dx: 12, dy: 65 }];
    grupos.forEach((g, idx) => {
      const cor = paleta[idx % paleta.length];
      const pch = formas[idx % formas.length];
      if (cfg.pca_elipse) {
        svg.appendChild(svgEl("ellipse", {
          cx: cx0 + g.dx, cy: cy0 + g.dy, rx: 46, ry: 28,
          fill: cor, "fill-opacity": 0.14, stroke: cor, "stroke-width": 1.3
        }));
      }
      [[-12, -8], [10, 6], [2, -14], [-6, 11]].forEach(([ox, oy]) => {
        desenharMarcadorSvg(svg, pch, cx0 + g.dx + ox, cy0 + g.dy + oy, 4.3, cor);
      });
    });

    const varsPca = Array.from(estado.varsSelecionadas).slice(0, 3);
    const vNomes = [varsPca[0] || "V1", varsPca[1] || "V2", varsPca[2] || "V3"];
    [[85, -75, vNomes[0]], [-95, 50, vNomes[1]], [60, 75, vNomes[2]]].forEach(([vx, vy, nomeV]) => {
      svg.appendChild(svgEl("line", { x1: cx0, y1: cy0, x2: cx0 + vx, y2: cy0 + vy, stroke: corTexto, "stroke-width": 1.5 }));
      if (cfg.multi_rotulos) {
        svg.appendChild(svgEl("text", {
          x: cx0 + vx + (vx > 0 ? 8 : -8), y: cy0 + vy,
          "text-anchor": vx > 0 ? "start" : "end",
          fill: corTexto, "font-family": fontFam, "font-size": Math.round(10.5 * escalaFonte), "font-weight": "700"
        }, String(nomeV).slice(0, 12)));
      }
    });
  } else if (modo === "correlacao") {
    const varsCorr = Array.from(estado.varsSelecionadas).slice(0, 4);
    while (varsCorr.length < 3) varsCorr.push(`Var${varsCorr.length + 1}`);
    const n = varsCorr.length;
    const size = Math.min(plotW, plotH) * 0.78;
    const cell = size / n;
    const x0 = padL + (plotW - size) / 2;
    const y0 = padT + (plotH - size) / 2 + 12;
    const corPos = paleta[0] || "#F2A33A";
    const corNeg = paleta[1] || "#3B6998";

    for (let r = 0; r < n; r++) {
      svg.appendChild(svgEl("text", {
        x: x0 - 8, y: y0 + r * cell + cell / 2 + 4, "text-anchor": "end",
        fill: corTexto, "font-family": fontFam, "font-size": Math.round(10 * escalaFonte), "font-weight": "700"
      }, String(varsCorr[r]).slice(0, 10)));
      svg.appendChild(svgEl("text", {
        x: x0 + r * cell + cell / 2, y: y0 - 8, "text-anchor": "middle",
        fill: corTexto, "font-family": fontFam, "font-size": Math.round(10 * escalaFonte), "font-weight": "700"
      }, String(varsCorr[r]).slice(0, 10)));

      for (let c = 0; c < n; c++) {
        const val = r === c ? 1.0 : Number((((r + c) % 2 === 0 ? 0.78 : -0.62)).toFixed(2));
        svg.appendChild(svgEl("rect", {
          x: x0 + c * cell, y: y0 + r * cell, width: cell - 2, height: cell - 2,
          fill: val >= 0 ? corPos : corNeg, "fill-opacity": Math.abs(val) * 0.75 + 0.15,
          stroke: corTexto, "stroke-width": 0.8
        }));
        if (cfg.multi_rotulos) {
          svg.appendChild(svgEl("text", {
            x: x0 + c * cell + cell / 2, y: y0 + r * cell + cell / 2 + 4, "text-anchor": "middle",
            fill: corTexto, "font-family": fontFam, "font-size": Math.round(10.5 * escalaFonte), "font-weight": "700"
          }, val.toFixed(2)));
        }
      }
    }
  } else if (modo === "dendrograma") {
    const folhas = labels.slice(0, 4);
    while (folhas.length < 4) folhas.push(`G${folhas.length + 1}`);
    const xs = folhas.map((_, i) => padL + (plotW / 5) * (i + 1));
    const yBase = padT + plotH - 28;
    const yN1 = yBase - plotH * 0.35;
    const yN2 = yBase - plotH * 0.52;
    const yTopo = yBase - plotH * 0.78;
    const c1 = paleta[0] || "#F2A33A";
    const c2 = paleta[1] || "#2E7D6B";

    svg.appendChild(svgEl("polyline", { points: `${xs[0]},${yBase} ${xs[0]},${yN1} ${xs[1]},${yN1} ${xs[1]},${yBase}`, fill: "none", stroke: c1, "stroke-width": 2.2 }));
    svg.appendChild(svgEl("polyline", { points: `${xs[2]},${yBase} ${xs[2]},${yN2} ${xs[3]},${yN2} ${xs[3]},${yBase}`, fill: "none", stroke: c2, "stroke-width": 2.2 }));
    const m1 = (xs[0] + xs[1]) / 2;
    const m2 = (xs[2] + xs[3]) / 2;
    svg.appendChild(svgEl("polyline", { points: `${m1},${yN1} ${m1},${yTopo} ${m2},${yTopo} ${m2},${yN2}`, fill: "none", stroke: corTexto, "stroke-width": 2 }));

    folhas.forEach((lbl, i) => {
      desenharMarcadorSvg(svg, formas[i % formas.length], xs[i], yBase, 4, i < 2 ? c1 : c2);
      if (cfg.multi_rotulos) {
        desenharRotuloEixoX(svg, lbl, xs[i], yBase + 18, cfg.angulo_x, corTexto, fontFam, escalaFonte);
      }
    });
  } else {
    const letras = ["a", "ab", "b", "c", "bc", "d"];
    const slotW = plotW / seriesReais.length;
    const barW = Math.min(48, slotW * 0.56);

    seriesReais.forEach((serie, i) => {
      const lbl = serie.nome;
      const cx = padL + slotW * (i + 0.5);
      const by = yParaPx(serie.media);
      const bh = Math.max(2, (padT + plotH) - by);
      const cor = paleta[i % paleta.length];
      const pchSerie = formas[i % formas.length];

      svg.appendChild(svgEl("rect", {
        x: cx - barW / 2, y: by, width: barW, height: bh,
        fill: cor, stroke: corTexto, "stroke-width": 0.8
      }));

      let topoErro = by;
      if (cfg.barra_erro !== "none") {
        const deltaVal = cfg.barra_erro === "sd" ? serie.dp : (cfg.barra_erro === "ci" ? serie.ic : serie.epm);
        const ySup = Math.max(padT + 4, yParaPx(serie.media + deltaVal));
        const yInf = Math.min(padT + plotH - 2, yParaPx(serie.media - deltaVal));
        topoErro = ySup;
        svg.appendChild(svgEl("line", { x1: cx, y1: ySup, x2: cx, y2: yInf, stroke: corTexto, "stroke-width": 1.3 }));
        svg.appendChild(svgEl("line", { x1: cx - 6, y1: ySup, x2: cx + 6, y2: ySup, stroke: corTexto, "stroke-width": 1.3 }));
        svg.appendChild(svgEl("line", { x1: cx - 6, y1: yInf, x2: cx + 6, y2: yInf, stroke: corTexto, "stroke-width": 1.3 }));
      }

      if (cfg.mostrar_pontos) {
        const corPt = cfg.ponto_cor_modo === "paleta" ? "#FFFFFF" : corDoPontoPreview(cfg, cor, corTexto);
        serie.vals.slice(0, 6).forEach((vReal, k, arr) => {
          const offset = arr.length > 1 ? ((k / (arr.length - 1)) - 0.5) * (barW * 0.48) : 0;
          desenharMarcadorSvg(svg, pchSerie, cx + offset, yParaPx(vReal), 3.6, corPt);
        });
      }

      if (cfg.mostrar_letras) {
        let marca = letras[i % letras.length];
        if (modo === "dunnett") {
          const ctrlEscolhido = String(estado.fatoresSelecionados.controle || "");
          const idxCtrl = ctrlEscolhido ? seriesReais.findIndex(s => s.nome === ctrlEscolhido) : 0;
          const ehControle = i === (idxCtrl >= 0 ? idxCtrl : 0);
          if (ehControle) {
            marca = cfg.rotulo_dunnett_controle === "vazio"
              ? ""
              : (cfg.rotulo_dunnett_controle === "controle" ? porIdioma("Controle", "Control", "Control", "Kontrolle") : String(lbl));
          } else {
            marca = i % 2 === 1 ? "*" : "ns";
          }
        }
        if (marca) {
          svg.appendChild(svgEl("text", {
            x: cx, y: topoErro - 7, "text-anchor": "middle",
            fill: corTexto, "font-family": fontFam, "font-size": Math.round(11.5 * escalaFonte), "font-weight": "700"
          }, marca));
        }
      }

      desenharRotuloEixoX(svg, lbl, cx, padT + plotH + 16, cfg.angulo_x, corTexto, fontFam, escalaFonte);
    });
  }

  // Legenda em qualquer um dos 4 lados
  if (cfg.legenda !== "none") {
    const itensLeg = labels.slice(0, 3);
    itensLeg.forEach((nomeItem, idx) => {
      const cor = paleta[idx % paleta.length];
      const lateral = cfg.legenda === "right" || cfg.legenda === "left";
      const lx = cfg.legenda === "right"
        ? padL + plotW + 14
        : (cfg.legenda === "left" ? 12 : padL + idx * 95);
      const ly = lateral
        ? padT + 20 + idx * 22
        : (cfg.legenda === "bottom" ? H - 12 : (tituloTexto ? 50 : 20));

      svg.appendChild(svgEl("rect", { x: lx, y: ly - 9, width: 11, height: 11, rx: 2, fill: cor }));
      if (formas.length > 1 || (estado.analiseAtual && estado.analiseAtual.permite_multi_marcadores)) {
        desenharMarcadorSvg(svg, formas[idx % formas.length], lx + 5.5, ly - 3.5, 3.6, "#FFFFFF");
      }
      svg.appendChild(svgEl("text", {
        x: lx + 16, y: ly,
        fill: corTexto, "font-family": fontFam, "font-size": Math.round(10.5 * escalaFonte)
      }, String(nomeItem).slice(0, 10)));
    });
  }

  // Títulos dos Eixos X e Y
  if (modo !== "correlacao" && modo !== "dendrograma") {
    const rotY = String(cfg.rotulo_y || varResp).slice(0, 30);
    const rotX = String(cfg.rotulo_x || colTrat || porIdioma("Tratamentos", "Treatments", "Tratamientos", "Behandlungen")).slice(0, 34);
    const xEixoY = cfg.legenda === "left" ? padL - 44 : 18;

    svg.appendChild(svgEl("text", {
      x: xEixoY, y: padT + plotH / 2,
      "text-anchor": "middle",
      fill: corTexto,
      "font-family": fontFam,
      "font-size": Math.round(12 * escalaFonte),
      "font-weight": "700",
      transform: `rotate(-90, ${xEixoY}, ${padT + plotH / 2})`
    }, rotY));

    if (modo !== "pca") {
      svg.appendChild(svgEl("text", {
        x: padL + plotW / 2,
        y: cfg.legenda === "bottom" ? H - 30 : H - 10,
        "text-anchor": "middle",
        fill: corTexto,
        "font-family": fontFam,
        "font-size": Math.round(12 * escalaFonte),
        "font-weight": "700"
      }, rotX));
    }
  }

  if (alertaCortePreview) {
    const badgeW = 290;
    const badgeX = padL + (plotW - badgeW) / 2;
    const badgeY = padT + 6;
    svg.appendChild(svgEl("rect", {
      x: badgeX, y: badgeY, width: badgeW, height: 20, rx: 6,
      fill: "#C84B31", "fill-opacity": 0.92
    }));
    svg.appendChild(svgEl("text", {
      x: badgeX + badgeW / 2, y: badgeY + 13.5,
      "text-anchor": "middle", fill: "#FFFFFF",
      "font-family": fontFam, "font-size": 10.5, "font-weight": "700"
    }, alertaCortePreview));
  }
}

function desenharRotuloEixoX(svg, texto, cx, cy, angulo, corTexto, fontFam, escalaFonte) {
  const limpo = String(texto).slice(0, 12);
  const attrs = {
    x: cx,
    y: cy,
    "text-anchor": angulo > 0 ? "end" : "middle",
    fill: corTexto,
    "font-family": fontFam,
    "font-size": Math.round(10.5 * escalaFonte)
  };
  if (angulo > 0) {
    attrs.transform = `rotate(-${angulo}, ${cx}, ${cy})`;
  }
  svg.appendChild(svgEl("text", attrs, limpo));
}
