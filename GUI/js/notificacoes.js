//========= 1. SISTEMA DE NOTIFICAÇÕES ESTILIZADAS (TOAST & AVISOS) ==============
function garantirContainerNotificacoes() {
  let container = document.getElementById("easyr-toast-container");
  if (!container) {
    container = document.createElement("div");
    container.id = "easyr-toast-container";
    container.className = "easyr-toast-container";
    container.setAttribute("aria-live", "polite");
    document.body.appendChild(container);
  }
  return container;
}

function mostrarNotificacao(mensagem, tipo = "aviso", tituloCustom = null, duracaoMs = 4600) {
  const container = garantirContainerNotificacoes();
  const icones = {
    aviso: "!",
    erro: "×",
    sucesso: "✓",
    info: "i"
  };
  const titulosPadrao = {
    aviso: porIdioma("Atenção", "Notice", "Atención", "Hinweis"),
    erro: porIdioma("Algo deu errado", "Something went wrong", "Algo salió mal", "Etwas ist schiefgelaufen"),
    sucesso: porIdioma("Concluído", "Done", "Listo", "Fertig"),
    info: porIdioma("Informação", "Information", "Información", "Information")
  };

  const tipoNorm = icones[tipo] ? tipo : "aviso";
  const tituloFinal = tituloCustom || titulosPadrao[tipoNorm];

  if (typeof tocarSomClique === "function") {
    tocarSomClique(tipoNorm === "sucesso" ? "sucesso" : (tipoNorm === "erro" || tipoNorm === "aviso" ? tipoNorm : "clique"));
  }

  const toast = document.createElement("div");
  toast.className = `easyr-toast easyr-toast-${tipoNorm}`;
  toast.setAttribute("role", "alert");

  toast.innerHTML = `
    <div class="easyr-toast-icone">${icones[tipoNorm]}</div>
    <div class="easyr-toast-corpo">
      <div class="easyr-toast-titulo">${escaparHtml(tituloFinal)}</div>
      <div class="easyr-toast-msg">${escaparHtml(mensagem)}</div>
    </div>
    <button type="button" class="easyr-toast-fechar" aria-label="${escaparHtml(porIdioma("Fechar", "Close", "Cerrar", "Schließen"))}">×</button>
  `;

  const fechar = () => {
    if (!toast.parentElement) return;
    toast.classList.add("saindo");
    setTimeout(() => toast.remove(), 220);
  };

  const btnFechar = toast.querySelector(".easyr-toast-fechar");
  if (btnFechar) btnFechar.addEventListener("click", fechar);

  container.appendChild(toast);

  if (duracaoMs > 0) {
    let timer = setTimeout(fechar, duracaoMs);
    toast.addEventListener("mouseenter", () => clearTimeout(timer));
    toast.addEventListener("mouseleave", () => {
      timer = setTimeout(fechar, 2200);
    });
  }
}

function fecharTodasNotificacoes() {
  const container = document.getElementById("easyr-toast-container");
  if (!container) return;
  Array.from(container.children).forEach(el => el.remove());
}
