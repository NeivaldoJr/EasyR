//========= INICIALIZAÇÃO PRINCIPAL DO EASYR ==============
let preferenciasCarregadasDaApi = false;

async function iniciarEasyR() {
  if (document.readyState === "loading") return;

  if (!appInicializado) {
    appInicializado = true;
    await carregarPreferenciasPadrao();

    carregarPresetsSalvos();
    renderizarBotoesPresets();
    inicializarTooltips();
    inicializarSonsInterface();
    sincronizarFormularioGrafico();
    inicializarSeletorCores();
    sincronizarHsvComHex(estado.paletaGraficos[0]);
    aplicarIdiomaNaInterface();
  }
  await carregarCatalogoApi();
}

document.addEventListener("DOMContentLoaded", iniciarEasyR);
window.addEventListener("pywebviewready", async () => {
  await iniciarEasyR();
  if (!preferenciasCarregadasDaApi) {
    preferenciasCarregadasDaApi = true;
    await carregarPreferenciasPadrao();
    sincronizarFormularioGrafico();
    sincronizarHsvComHex(estado.paletaGraficos[0]);
    aplicarIdiomaNaInterface();
  }
  if (!catalogoCarregadoDaApi) await carregarCatalogoApi();
});

document.addEventListener("click", e => {
  const wrap = $el("wrap-idioma");
  if (wrap && !wrap.contains(e.target)) {
    fecharMenuIdioma();
  }
});

document.addEventListener("keydown", e => {
  if (e.key === "Escape") {
    fecharModalInfo();
    fecharModalAparencia();
    fecharMenuIdioma();
    fecharTodasNotificacoes();
  }
});

if (document.readyState !== "loading") {
  iniciarEasyR();
}
