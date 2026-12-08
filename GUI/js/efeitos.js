//========= 1. DECORAÇÕES ESTÁTICAS DE ESTILO ==============
function renderizarDecoracaoEstilo(_idEstilo) {
  const camada = document.getElementById("camada-estilo-decor");
  if (camada) camada.innerHTML = "";
}

//========= 2. MOTOR DE EFEITOS VISUAIS AMBIENTAIS (COM INTENSIDADE) ==============
let _fxRafId = null;
let _fxAtual = "nenhum";
let _fxParticulas = [];
let _fxTempo = 0;

function _obterFatorIntensidade() {
  const raw = Number(typeof estado !== "undefined" ? estado.efeitoIntensidade : 50);
  const pct = Number.isFinite(raw) ? Math.max(10, Math.min(100, raw)) : 50;
  return pct / 100; // 0.10 .. 1.00
}

function _obterCorAccentAtual() {
  const cor = getComputedStyle(document.body).getPropertyValue("--accent").trim();
  return cor || "#39FF14";
}

function _redimensionarCanvasEfeitos() {
  const canvas = document.getElementById("canvas-efeitos");
  if (!canvas) return null;
  const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
  const w = window.innerWidth;
  const h = window.innerHeight;
  if (canvas.width !== Math.floor(w * dpr) || canvas.height !== Math.floor(h * dpr)) {
    canvas.width = Math.floor(w * dpr);
    canvas.height = Math.floor(h * dpr);
  }
  const ctx = canvas.getContext("2d");
  ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  return { ctx, w, h };
}

function _criarParticulasEfeito(tipo, w, h) {
  const lista = [];
  const f = _obterFatorIntensidade();
  const escalaQtd = 0.35 + f * 1.45; // 10% -> ~0.5x | 50% -> ~1.07x | 100% -> ~1.8x

  if (tipo === "selva" || tipo === "ipe_rosa") {
    const baseQtd = tipo === "selva" ? 26 : 32;
    const qtd = Math.max(6, Math.round(baseQtd * escalaQtd));
    const cores = tipo === "selva"
      ? ["#39B54A", "#5ED178", "#2B8A44", "#7BE082", "#1F6E35"]
      : ["#FF7BC0", "#FFA8D6", "#F052A2", "#FFD1EA", "#E63E92"];
    for (let i = 0; i < qtd; i++) {
      lista.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.35) * 0.65,
        vy: 0.45 + Math.random() * 0.95,
        size: tipo === "selva" ? (7 + Math.random() * 8) : (5 + Math.random() * 6),
        rot: Math.random() * Math.PI * 2,
        vrot: (Math.random() - 0.5) * 0.032,
        fase: Math.random() * Math.PI * 2,
        alpha: 0.25 + Math.random() * 0.45,
        cor: cores[i % cores.length]
      });
    }
  } else if (tipo === "neon") {
    const qtd = Math.max(6, Math.round(24 * escalaQtd));
    for (let i = 0; i < qtd; i++) {
      lista.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.35,
        vy: (Math.random() - 0.5) * 0.35,
        r: 2 + Math.random() * 4.5,
        fase: Math.random() * Math.PI * 2
      });
    }
  } else if (tipo === "cyberz") {
    const qtd = Math.max(8, Math.round(34 * escalaQtd));
    for (let i = 0; i < qtd; i++) {
      lista.push({
        x: Math.random() * w,
        y: Math.random() * h,
        w: 18 + Math.random() * 85,
        h: 1.2 + Math.random() * 2.4,
        vy: 0.4 + Math.random() * 1.4,
        vida: Math.random(),
        passo: 0.012 + Math.random() * 0.025,
        vertical: i % 3 === 0
      });
    }
  } else if (tipo === "dishonored") {
    const qtd = Math.max(6, Math.round(20 * escalaQtd));
    for (let i = 0; i < qtd; i++) {
      lista.push({
        x: Math.random() * w,
        y: Math.random() * h,
        vx: (Math.random() - 0.5) * 0.42,
        vy: -0.18 - Math.random() * 0.35,
        r: 75 + Math.random() * 130,
        fase: Math.random() * Math.PI * 2,
        alpha: 0.12 + Math.random() * 0.18
      });
    }
  }
  return lista;
}

function _desenharQuadroEfeito() {
  if (_fxAtual === "nenhum") {
    _fxRafId = null;
    return;
  }
  if (document.hidden) {
    _fxRafId = requestAnimationFrame(_desenharQuadroEfeito);
    return;
  }

  const info = _redimensionarCanvasEfeitos();
  if (!info) return;
  const { ctx, w, h } = info;
  ctx.clearRect(0, 0, w, h);
  _fxTempo += 0.016;

  const f = _obterFatorIntensidade();
  const multAlpha = 0.35 + f * 0.95;

  if (_fxAtual === "selva" || _fxAtual === "ipe_rosa") {
    const ehFolha = _fxAtual === "selva";
    for (const p of _fxParticulas) {
      p.x += p.vx + Math.sin(_fxTempo * 1.4 + p.fase) * 0.45;
      p.y += p.vy;
      p.rot += p.vrot;
      if (p.y > h + 20) {
        p.y = -20;
        p.x = Math.random() * w;
      }
      if (p.x > w + 20) p.x = -20;
      if (p.x < -20) p.x = w + 20;

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = Math.min(0.92, p.alpha * multAlpha);
      ctx.fillStyle = p.cor;
      ctx.beginPath();
      if (ehFolha) {
        ctx.moveTo(0, -p.size);
        ctx.quadraticCurveTo(p.size * 0.72, 0, 0, p.size);
        ctx.quadraticCurveTo(-p.size * 0.72, 0, 0, -p.size);
      } else {
        ctx.ellipse(0, 0, p.size, p.size * 0.56, 0, 0, Math.PI * 2);
      }
      ctx.fill();
      ctx.restore();
    }
  } else if (_fxAtual === "neon") {
    const accent = _obterCorAccentAtual();
    for (const p of _fxParticulas) {
      p.x += p.vx;
      p.y += p.vy;
      if (p.x < -20) p.x = w + 20;
      if (p.x > w + 20) p.x = -20;
      if (p.y < -20) p.y = h + 20;
      if (p.y > h + 20) p.y = -20;

      const pulso = (0.24 + 0.36 * (0.5 + 0.5 * Math.sin(_fxTempo * 2.1 + p.fase))) * multAlpha;
      ctx.save();
      ctx.globalAlpha = Math.min(0.95, pulso);
      ctx.shadowColor = accent;
      ctx.shadowBlur = 10 + f * 18;
      ctx.fillStyle = accent;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r * (0.8 + f * 0.4), 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  } else if (_fxAtual === "cyberz") {
    for (const p of _fxParticulas) {
      p.vida += p.passo;
      p.y += p.vy;
      if (p.vida > 1 || p.y > h + 30) {
        p.vida = 0;
        p.x = Math.random() * w;
        p.y = Math.random() * h;
        p.w = 14 + Math.random() * 90;
      }
      const alpha = Math.min(0.88, Math.sin(p.vida * Math.PI) * 0.42 * multAlpha);
      ctx.save();
      ctx.globalAlpha = alpha;
      ctx.fillStyle = p.vertical ? "#FF1744" : "#FF3B5C";
      ctx.shadowColor = "#FF1744";
      ctx.shadowBlur = 6 + f * 12;
      if (p.vertical) {
        ctx.fillRect(p.x, p.y, p.h, p.w * 0.65);
      } else {
        ctx.fillRect(p.x, p.y, p.w, p.h);
      }
      ctx.restore();
    }
  } else if (_fxAtual === "dishonored") {
    for (const p of _fxParticulas) {
      p.x += p.vx + Math.sin(_fxTempo * 0.55 + p.fase) * 0.25;
      p.y += p.vy;
      if (p.y < -p.r) {
        p.y = h + p.r;
        p.x = Math.random() * w;
      }
      if (p.x < -p.r) p.x = w + p.r;
      if (p.x > w + p.r) p.x = -p.r;

      const a = Math.min(0.62, p.alpha * multAlpha);
      const grad = ctx.createRadialGradient(p.x, p.y, p.r * 0.08, p.x, p.y, p.r);
      grad.addColorStop(0, `rgba(6, 7, 11, ${Math.min(0.75, a * 1.35)})`);
      grad.addColorStop(0.55, `rgba(18, 22, 30, ${a * 0.72})`);
      grad.addColorStop(1, "rgba(0, 0, 0, 0)");

      ctx.save();
      ctx.fillStyle = grad;
      ctx.beginPath();
      ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }

  _fxRafId = requestAnimationFrame(_desenharQuadroEfeito);
}

function iniciarMotorEfeito(idEfeito) {
  _fxAtual = idEfeito || "nenhum";
  if (_fxRafId !== null) {
    cancelAnimationFrame(_fxRafId);
    _fxRafId = null;
  }

  const info = _redimensionarCanvasEfeitos();
  if (!info) return;
  info.ctx.clearRect(0, 0, info.w, info.h);

  if (_fxAtual === "nenhum") {
    _fxParticulas = [];
    return;
  }

  _fxParticulas = _criarParticulasEfeito(_fxAtual, info.w, info.h);
  _fxRafId = requestAnimationFrame(_desenharQuadroEfeito);
}

function atualizarParticulasIntensidade() {
  if (_fxAtual === "nenhum") return;
  const info = _redimensionarCanvasEfeitos();
  if (info) {
    _fxParticulas = _criarParticulasEfeito(_fxAtual, info.w, info.h);
  }
}

window.addEventListener("resize", () => {
  if (_fxAtual !== "nenhum") {
    const info = _redimensionarCanvasEfeitos();
    if (info) _fxParticulas = _criarParticulasEfeito(_fxAtual, info.w, info.h);
  }
});
