#========= 1. IMPORTAÇÕES LEVES E TELA DE CARREGAMENTO ==============
import inspect
import os
import sys
import threading

from GUI.splash import SplashEasyR


def resolver_caminho_recurso(caminho_relativo: str) -> str:
    base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base_dir, caminho_relativo)


#========= 2. INICIALIZAÇÃO DA JANELA DESKTOP EASYR ==============
def iniciar_easyr() -> None:
    splash = SplashEasyR("icone_easyr.ico")
    splash.iniciar()

    # Garantia de seguranca para a splash nunca ficar presa na tela em caso de erro
    timer_seguranca = threading.Timer(12.0, splash.fechar)
    timer_seguranca.daemon = True
    timer_seguranca.start()

    try:
        splash.atualizar(25, "Carregando motor gráfico desktop...")
        import webview

        splash.atualizar(55, "Carregando geradores estatísticos R...")
        from GUI.api import EasyRApi, obter_pasta_dados_easyr

        splash.atualizar(78, "Verificando arquivos da interface...")
        pasta_gui = resolver_caminho_recurso("GUI")
        caminho_html = os.path.join(pasta_gui, "interface.html")
        caminho_css = os.path.join(pasta_gui, "estilo.css")
        caminho_js = os.path.join(pasta_gui, "app.js")
        modulos_js = [
            os.path.join(pasta_gui, "js", nome)
            for nome in (
                "constantes.js",
                "sons.js",
                "efeitos.js",
                "notificacoes.js",
                "ponte_dados.js",
                "i18n.js",
                "paleta_perfis.js",
                "preview_svg.js",
                "wizard.js",
            )
        ]

        for arq in (caminho_html, caminho_css, caminho_js, *modulos_js):
            if not os.path.isfile(arq):
                raise FileNotFoundError(f"Arquivo obrigatório não encontrado: {arq}")

        splash.atualizar(90, "Abrindo ambiente EasyR...")
        api = EasyRApi()
        janela = webview.create_window(
            title="EasyR — Gerador de Scripts Estatísticos em R",
            url=caminho_html,
            js_api=api,
            width=1360,
            height=860,
            min_size=(980, 680),
            maximized=True,
            background_color="#0B0F0D",
        )
        api.vincular_janela(janela)

        def ao_carregar_interface() -> None:
            timer_seguranca.cancel()
            threading.Timer(0.25, splash.fechar).start()

        janela.events.loaded += ao_carregar_interface

        pasta_cache = os.path.join(obter_pasta_dados_easyr(), "webview_cache")
        kwargs_start = {
            "debug": False,
            "http_server": True,
            "private_mode": False,
            "storage_path": pasta_cache,
        }
        if (
            splash.caminho_icone
            and os.path.isfile(splash.caminho_icone)
            and "icon" in inspect.signature(webview.start).parameters
        ):
            kwargs_start["icon"] = splash.caminho_icone

        webview.start(**kwargs_start)
    finally:
        timer_seguranca.cancel()
        splash.fechar()


if __name__ == "__main__":
    iniciar_easyr()