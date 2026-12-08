#========= 1. IMPORTAÇÕES E CONFIGURAÇÕES ==============
import json
import os
import re
from typing import Any

import pandas as pd
import webview

import RSTS
from GUI.catalogo_analises import CATALOGO_ANALISES
from GUI.leitor_dados import LeitorPlanilha

def obter_pasta_dados_easyr() -> str:
    base = os.environ.get("APPDATA") if os.name == "nt" else os.path.join(os.path.expanduser("~"), ".config")
    if not base:
        base = os.path.expanduser("~")
    pasta = os.path.join(base, "EasyR")
    try:
        os.makedirs(pasta, exist_ok=True)
    except OSError:
        pass
    return pasta


CAMINHO_PREFS_LEGADO = os.path.join(os.path.expanduser("~"), ".easyr_prefs.json")
CAMINHO_PREFS_EASYR = os.path.join(obter_pasta_dados_easyr(), "prefs.json")


#========= 2. API EXPOSTA PARA A INTERFACE PYWEBVIEW ==============
class EasyRApi:
    def __init__(self) -> None:
        self._janela: webview.Window | None = None
        self._leitor = LeitorPlanilha()

    def vincular_janela(self, janela: webview.Window) -> None:
        self._janela = janela

    def _obter_janela(self) -> webview.Window:
        if self._janela is not None:
            return self._janela
        if webview.windows:
            return webview.windows[0]
        raise RuntimeError("Janela principal do EasyR não inicializada.")

    #--- 2.1 Catálogo Estatístico e Preferências Persistentes ---
    def obter_catalogo(self) -> list[dict[str, Any]]:
        return CATALOGO_ANALISES

    def carregar_preferencias(self) -> dict[str, Any]:
        try:
            origem = CAMINHO_PREFS_EASYR
            if not os.path.isfile(origem):
                if os.path.isfile(CAMINHO_PREFS_LEGADO):
                    origem = CAMINHO_PREFS_LEGADO
                else:
                    return {"ok": True, "prefs": None}
            with open(origem, "r", encoding="utf-8") as f:
                dados = json.load(f)
            if not isinstance(dados, dict):
                return {"ok": True, "prefs": None}
            if origem == CAMINHO_PREFS_LEGADO:
                self.salvar_preferencias(dados)
            return {"ok": True, "prefs": dados}
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao ler preferências: {exc}", "prefs": None}

    def salvar_preferencias(self, prefs: dict[str, Any]) -> dict[str, Any]:
        try:
            if not isinstance(prefs, dict):
                return {"ok": False, "erro": "Objeto de preferências inválido."}
            os.makedirs(os.path.dirname(CAMINHO_PREFS_EASYR), exist_ok=True)
            tmp = CAMINHO_PREFS_EASYR + ".tmp"
            with open(tmp, "w", encoding="utf-8", newline="\n") as f:
                json.dump(prefs, f, ensure_ascii=False, indent=2)
            os.replace(tmp, CAMINHO_PREFS_EASYR)
            return {"ok": True, "caminho": CAMINHO_PREFS_EASYR}
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao salvar preferências: {exc}"}

    #--- 2.2 Leitura de Planilhas via LeitorPlanilha ---
    def selecionar_planilha(self) -> dict[str, Any]:
        try:
            janela = self._obter_janela()
            tipo_dialogo = getattr(webview, "FileDialog", None)
            modo_abrir = tipo_dialogo.OPEN if tipo_dialogo else webview.OPEN_DIALOG

            filtros = (
                "Planilhas e Dados (*.xlsx;*.xls;*.ods;*.csv)",
                "Todos os arquivos (*.*)",
            )
            resultado = janela.create_file_dialog(
                modo_abrir,
                allow_multiple=False,
                file_types=filtros,
            )
            if not resultado:
                return {"cancelado": True}

            caminho = resultado[0] if isinstance(resultado, (list, tuple)) else str(resultado)
            if not caminho or not os.path.isfile(caminho):
                return {"ok": False, "erro": "Arquivo não encontrado no caminho selecionado."}

            self._leitor.carregar_arquivo(caminho)
            return self._leitor.exportar_para_interface(incluir_linhas=False)
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao abrir planilha: {exc}"}

    def carregar_aba(self, caminho_arquivo: str, aba: str = "") -> dict[str, Any]:
        try:
            if os.path.isfile(caminho_arquivo):
                if self._leitor.caminho_arquivo != caminho_arquivo:
                    self._leitor.carregar_arquivo(caminho_arquivo)
                if aba and self._leitor.aba_selecionada != aba:
                    self._leitor.carregar_aba(aba)
            elif aba:
                self._leitor.carregar_aba(aba)
            else:
                self._leitor.carregar_aba(caminho_arquivo)
            return self._leitor.exportar_para_interface(incluir_linhas=False)
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao carregar aba '{aba}': {exc}"}

    def obter_linhas_tabela(self) -> dict[str, Any]:
        try:
            return self._leitor.exportar_linhas()
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao obter linhas da planilha: {exc}"}

    def selecionar_pasta(self) -> dict[str, Any]:
        try:
            janela = self._obter_janela()
            tipo_dialogo = getattr(webview, "FileDialog", None)
            modo_pasta = tipo_dialogo.FOLDER if tipo_dialogo else webview.FOLDER_DIALOG

            resultado = janela.create_file_dialog(modo_pasta, allow_multiple=False)
            if not resultado:
                return {"cancelado": True}

            pasta = resultado[0] if isinstance(resultado, (list, tuple)) else str(resultado)
            return {"ok": True, "pasta": pasta}
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao selecionar pasta: {exc}"}

    #--- 2.3 Geração e Salvamento do Script R ---
    def gerar_script(self, config: dict[str, Any]) -> dict[str, Any]:
        try:
            script = RSTS.gerar_script_r(config)
            if isinstance(script, dict):
                return script
            return {"ok": True, "script": str(script)}
        except Exception as exc:
            return {"ok": False, "erro": str(exc)}

    def salvar_script(
        self, texto_script: str, nome_sugerido: str = "Analise_EasyR.R"
    ) -> dict[str, Any]:
        try:
            janela = self._obter_janela()
            nome_limpo = re.sub(r'[\\/*?:"<>|]', "_", nome_sugerido or "Analise_EasyR.R")
            if not nome_limpo.lower().endswith(".r"):
                nome_limpo += ".R"

            tipo_dialogo = getattr(webview, "FileDialog", None)
            modo_salvar = tipo_dialogo.SAVE if tipo_dialogo else webview.SAVE_DIALOG

            filtros = ("Script R (*.R)", "Todos os arquivos (*.*)")
            destino = janela.create_file_dialog(
                modo_salvar,
                save_filename=nome_limpo,
                file_types=filtros,
            )
            if not destino:
                return {"cancelado": True}

            caminho_final = destino[0] if isinstance(destino, (list, tuple)) else str(destino)
            if not caminho_final.lower().endswith(".r"):
                caminho_final += ".R"

            with open(caminho_final, "w", encoding="utf-8", newline="\n") as f:
                f.write(texto_script)

            return {"ok": True, "caminho": caminho_final}
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao salvar arquivo .R: {exc}"}

    #--- 2.4 Geração de Planilha Modelo (.xlsx) por Análise ---
    def salvar_planilha_modelo(self, analise_id: str = "DIC") -> dict[str, Any]:
        try:
            janela = self._obter_janela()
            chave = str(analise_id or "DIC").strip().upper()
            nome_limpo = re.sub(r"[^A-Za-z0-9_]+", "_", chave) or "DIC"
            nome_sugerido = f"Modelo_EasyR_{nome_limpo}.xlsx"

            tipo_dialogo = getattr(webview, "FileDialog", None)
            modo_salvar = tipo_dialogo.SAVE if tipo_dialogo else webview.SAVE_DIALOG
            filtros = ("Planilha Excel (*.xlsx)", "Todos os arquivos (*.*)")

            destino = janela.create_file_dialog(
                modo_salvar,
                save_filename=nome_sugerido,
                file_types=filtros,
            )
            if not destino:
                return {"cancelado": True}

            caminho_final = destino[0] if isinstance(destino, (list, tuple)) else str(destino)
            if not caminho_final.lower().endswith(".xlsx"):
                caminho_final += ".xlsx"

            df_modelo = gerar_dataframe_modelo(chave)
            df_modelo.to_excel(caminho_final, index=False, sheet_name="Dados")
            return {"ok": True, "caminho": caminho_final}
        except Exception as exc:
            return {"ok": False, "erro": f"Falha ao salvar planilha modelo .xlsx: {exc}"}


def gerar_dataframe_modelo(analise_id: str) -> pd.DataFrame:
    chave = str(analise_id or "DIC").strip().upper()

    if chave == "DQL":
        return pd.DataFrame({
            "Linha": ["L1", "L1", "L1", "L1", "L2", "L2", "L2", "L2", "L3", "L3", "L3", "L3", "L4", "L4", "L4", "L4"],
            "Coluna": ["C1", "C2", "C3", "C4", "C1", "C2", "C3", "C4", "C1", "C2", "C3", "C4", "C1", "C2", "C3", "C4"],
            "Tratamento": ["T1", "T2", "T3", "T4", "T2", "T3", "T4", "T1", "T3", "T4", "T1", "T2", "T4", "T1", "T2", "T3"],
            "Produtividade": [42.1, 48.5, 53.2, 59.8, 47.9, 52.8, 60.4, 41.5, 54.0, 61.1, 43.0, 49.2, 58.9, 42.6, 48.1, 53.6],
            "Altura_cm": [78.4, 83.2, 88.0, 94.5, 82.5, 87.6, 95.1, 77.9, 89.2, 95.8, 79.0, 84.1, 93.7, 78.8, 83.0, 88.4],
        })

    if chave in ("DBC", "TUKEY", "SCOTT_KNOTT", "SCHEFFE"):
        return pd.DataFrame({
            "Bloco": ["B1", "B2", "B3", "B4"] * 4,
            "Tratamento": ["T1"] * 4 + ["T2"] * 4 + ["T3"] * 4 + ["T4"] * 4,
            "Produtividade": [41.2, 42.8, 40.5, 43.1, 48.6, 49.9, 47.4, 50.2, 55.1, 56.8, 54.2, 57.0, 62.4, 64.1, 61.5, 63.8],
            "Altura_cm": [75.0, 77.2, 74.5, 76.8, 82.1, 84.0, 81.3, 83.6, 89.4, 91.2, 88.5, 90.7, 96.2, 98.0, 95.4, 97.5],
        })

    if chave == "DUNNETT":
        return pd.DataFrame({
            "Bloco": ["B1", "B2", "B3", "B4"] * 4,
            "Tratamento": ["Controle"] * 4 + ["Bio_10"] * 4 + ["Bio_20"] * 4 + ["Bio_30"] * 4,
            "Produtividade": [38.5, 39.8, 37.9, 40.1, 44.2, 45.6, 43.8, 46.0, 52.4, 53.9, 51.8, 54.1, 56.0, 57.2, 55.4, 57.8],
            "Massa_Seca_g": [12.1, 12.6, 11.9, 12.8, 14.5, 15.0, 14.2, 15.3, 18.2, 18.9, 17.8, 19.1, 19.4, 20.1, 19.0, 20.3],
        })

    if chave == "FATORIAL":
        linhas = []
        for bloco in ("B1", "B2", "B3"):
            for fa, base_a in (("Irrigado", 50.0), ("Sequeiro", 38.0)):
                for fb, base_b in (("N0", 0.0), ("N60", 8.5), ("N120", 14.0)):
                    inter = 4.5 if (fa == "Irrigado" and fb == "N120") else 0.0
                    efeito_b = {"B1": -0.8, "B2": 0.2, "B3": 0.9}[bloco]
                    linhas.append({
                        "Bloco": bloco,
                        "Cultivar": fa,
                        "Adubacao": fb,
                        "Produtividade": round(base_a + base_b + inter + efeito_b, 2),
                        "Altura_cm": round(70.0 + base_b * 1.3 + inter * 0.8 + efeito_b, 2),
                    })
        return pd.DataFrame(linhas)

    if chave == "SUBDIVIDIDA":
        linhas = []
        for bloco in ("B1", "B2", "B3"):
            for parc, base_p in (("Manejo_A", 44.0), ("Manejo_B", 54.0)):
                for subp, base_s in (("30_dias", 0.0), ("60_dias", 12.5), ("90_dias", 21.0)):
                    efeito_b = {"B1": -1.0, "B2": 0.3, "B3": 0.8}[bloco]
                    linhas.append({
                        "Bloco": bloco,
                        "Parcela_Manejo": parc,
                        "Subparcela_Epoca": subp,
                        "Biomassa": round(base_p + base_s + efeito_b, 2),
                    })
        return pd.DataFrame(linhas)

    if chave == "REGRESSAO":
        linhas = []
        for dose, media in ((0, 32.0), (50, 44.5), (100, 54.2), (150, 59.8), (200, 60.4)):
            for rep, delta in ((1, -1.1), (2, -0.3), (3, 0.5), (4, 0.9)):
                linhas.append({
                    "Dose_N": dose,
                    "Bloco": f"B{rep}",
                    "Produtividade": round(media + delta, 2),
                })
        return pd.DataFrame(linhas)

    if chave in ("PCA", "CORRELACAO", "AGRUPAMENTO"):
        return pd.DataFrame({
            "Tratamento": ["G1", "G1", "G2", "G2", "G3", "G3", "G4", "G4", "G5", "G5", "G6", "G6"],
            "Altura_cm": [74.2, 76.0, 82.5, 84.1, 91.0, 93.2, 98.4, 96.8, 104.5, 106.2, 111.0, 109.4],
            "Diametro_mm": [11.2, 11.6, 12.8, 13.1, 14.5, 14.8, 15.9, 15.5, 17.1, 17.5, 18.2, 17.9],
            "Massa_Seca_g": [18.4, 19.2, 23.0, 24.1, 28.5, 29.3, 33.1, 32.2, 37.8, 38.9, 41.2, 40.5],
            "Produtividade": [41.5, 43.0, 49.2, 50.8, 56.4, 58.1, 63.0, 61.9, 68.5, 70.1, 74.2, 72.8],
        })

    if chave == "NORMALIDADE":
        return pd.DataFrame({
            "Grupo": ["Controle"] * 8 + ["Tratado"] * 8,
            "Produtividade": [41.2, 42.5, 40.8, 43.1, 41.9, 42.7, 40.4, 42.2, 51.4, 52.8, 50.9, 53.5, 52.1, 53.0, 51.2, 52.6],
            "Altura_cm": [76.1, 77.4, 75.8, 78.2, 76.9, 77.1, 75.5, 76.8, 88.2, 89.5, 87.6, 90.4, 88.9, 89.8, 87.9, 89.1],
        })

    # DIC, BOXPLOT, DESCRITIVA (e fallback)
    return pd.DataFrame({
        "Tratamento": ["T1"] * 5 + ["T2"] * 5 + ["T3"] * 5 + ["T4"] * 5,
        "Produtividade": [40.2, 41.5, 39.8, 42.1, 40.9, 48.4, 49.7, 47.9, 50.3, 49.1, 55.6, 56.9, 54.8, 57.2, 56.1, 63.0, 64.4, 62.1, 64.9, 63.7],
        "Altura_cm": [74.5, 76.1, 73.8, 76.9, 75.2, 82.0, 83.4, 81.2, 84.1, 82.7, 89.3, 90.8, 88.4, 91.5, 90.1, 96.4, 97.9, 95.6, 98.5, 97.1],
    })