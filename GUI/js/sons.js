//========= 1. MOTOR DE SONS DISCRETOS (WEB AUDIO API — ZERO ARQUIVOS EXTERNOS) ==============
let _easyrAudioCtx = null;

function _obterAudioCtx() {
  if (!estado.somAtivo) return null;
  try {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!_easyrAudioCtx) {
      _easyrAudioCtx = new AudioCtx();
    }
    if (_easyrAudioCtx.state === "suspended") {
      _easyrAudioCtx.resume().catch(() => {});
    }
    return _easyrAudioCtx;
  } catch (_e) {
    return null;
  }
}

function tocarSomClique(tipo = "clique") {
  const ctx = _obterAudioCtx();
  if (!ctx) return;

  const vol = Math.max(0, Math.min(1, Number(estado.somVolume ?? 20) / 100));
  if (vol <= 0.001) return;

  try {
    const agora = ctx.currentTime;
    const osc = ctx.createOscillator();
    const ganho = ctx.createGain();
    const filtro = ctx.createBiquadFilter();

    filtro.type = "lowpass";
    osc.connect(filtro);
    filtro.connect(ganho);
    ganho.connect(ctx.destination);

    if (tipo === "sucesso") {
      osc.type = "sine";
      filtro.frequency.setValueAtTime(1800, agora);
      osc.frequency.setValueAtTime(580, agora);
      osc.frequency.exponentialRampToValueAtTime(840, agora + 0.085);
      ganho.gain.setValueAtTime(0.0001, agora);
      ganho.gain.linearRampToValueAtTime(0.16 * vol, agora + 0.01);
      ganho.gain.exponentialRampToValueAtTime(0.0001, agora + 0.11);
      osc.start(agora);
      osc.stop(agora + 0.12);
    } else if (tipo === "aviso" || tipo === "erro") {
      osc.type = "triangle";
      filtro.frequency.setValueAtTime(950, agora);
      osc.frequency.setValueAtTime(tipo === "erro" ? 240 : 340, agora);
      osc.frequency.exponentialRampToValueAtTime(tipo === "erro" ? 170 : 280, agora + 0.09);
      ganho.gain.setValueAtTime(0.0001, agora);
      ganho.gain.linearRampToValueAtTime(0.14 * vol, agora + 0.01);
      ganho.gain.exponentialRampToValueAtTime(0.0001, agora + 0.10);
      osc.start(agora);
      osc.stop(agora + 0.11);
    } else {
      // Clique táctil discreto (~22ms), escalado pelo volume do usuário (padrão 20%)
      osc.type = "sine";
      filtro.frequency.setValueAtTime(1400, agora);
      osc.frequency.setValueAtTime(640, agora);
      osc.frequency.exponentialRampToValueAtTime(320, agora + 0.022);
      ganho.gain.setValueAtTime(0.0001, agora);
      ganho.gain.linearRampToValueAtTime(0.13 * vol, agora + 0.004);
      ganho.gain.exponentialRampToValueAtTime(0.0001, agora + 0.026);
      osc.start(agora);
      osc.stop(agora + 0.03);
    }
  } catch (_e) {
    // Ignora caso o dispositivo de áudio esteja indisponível
  }
}

function inicializarSonsInterface() {
  if (window._easyrSonsLigados) return;
  window._easyrSonsLigados = true;

  const seletorInterativo = [
    "button",
    ".design-card",
    ".alfa-pill",
    ".cor-slot",
    ".swatch-btn",
    ".preset-chip-nome",
    ".tema-card",
    ".idioma-opcao",
    ".aparencia-tab-btn"
  ].join(", ");

  document.addEventListener("pointerdown", e => {
    if (!estado.somAtivo) return;
    const alvo = e.target && e.target.closest ? e.target.closest(seletorInterativo) : null;
    if (!alvo || alvo.disabled) return;
    tocarSomClique("clique");
  }, { passive: true });
}
