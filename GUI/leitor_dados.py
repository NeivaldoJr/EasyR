#========= 1. IMPORTAÇÕES (FERRAMENTAS) ==============
import os
import re
from dataclasses import dataclass, field
import pandas as pd


#========= 2. UTILITÁRIOS DE ORDENAÇÃO E DETECÇÃO ==============
def _chave_ordenacao_natural(texto: str) -> list[tuple]:
    partes = re.split(r"(\d+(?:[.,]\d+)?)", str(texto).strip())
    chave: list[tuple] = []
    for parte in partes:
        if not parte:
            continue
        try:
            num = float(parte.replace(",", "."))
            chave.append((0, num, parte.lower()))
        except ValueError:
            chave.append((1, 0.0, parte.lower()))
    return chave


def _ler_csv_seguro(caminho: str) -> pd.DataFrame:
    encodings = ("utf-8-sig", "utf-8", "cp1252", "latin1")
    amostra_texto = ""
    encoding_escolhido = "utf-8-sig"

    for enc in encodings:
        try:
            with open(caminho, "r", encoding=enc) as f:
                amostra_texto = "".join(f.readline() for _ in range(5))
            encoding_escolhido = enc
            break
        except UnicodeDecodeError:
            continue

    linhas_validas = [ln.strip() for ln in amostra_texto.splitlines() if ln.strip()]
    primeira_linha = linhas_validas[0] if linhas_validas else ""
    skiprows = 0

    if primeira_linha.lower().startswith("sep=") and len(primeira_linha) >= 5:
        sep = primeira_linha[4]
        skiprows = 1
    else:
        contagens = {
            ";": primeira_linha.count(";"),
            "\t": primeira_linha.count("\t"),
            ",": primeira_linha.count(","),
        }
        sep = max(contagens, key=lambda k: contagens[k]) if any(contagens.values()) else ";"

    return pd.read_csv(
        caminho,
        sep=sep,
        skiprows=skiprows,
        encoding=encoding_escolhido,
        dtype=str,
        keep_default_na=False,
    )


#========= 3. ESTRUTURA DE DADOS DA CLASSE (ATRIBUTOS) ==============
@dataclass
class LeitorPlanilha:
    caminho_arquivo: str = ""
    nome_arquivo: str = ""
    extensao: str = ""
    abas_disponiveis: list[str] = field(default_factory=list)
    aba_selecionada: str = ""
    df: pd.DataFrame | None = None

    #========= 4. ABERTURA E HIGIENIZAÇÃO DA PLANILHA ==============
    #--- 4.1 Carregamento Inicial ---
    @staticmethod
    def _engine_para_extensao(ext: str) -> str | None:
        if ext == ".xlsx":
            return "openpyxl"
        if ext == ".xls":
            return "xlrd"
        if ext == ".ods":
            return "odf"
        return None

    def carregar_arquivo(self, caminho: str) -> None:
        self.caminho_arquivo = caminho
        self.nome_arquivo = os.path.basename(caminho)
        self.extensao = os.path.splitext(caminho)[1].lower()
        self.abas_disponiveis = []
        self.aba_selecionada = ""
        self.df = None

        if self.extensao in (".xlsx", ".xls", ".ods"):
            engine = self._engine_para_extensao(self.extensao)
            try:
                with pd.ExcelFile(caminho, engine=engine) as excel:
                    self.abas_disponiveis = [str(s) for s in excel.sheet_names]
            except ImportError as exc:
                pkg = "xlrd" if self.extensao == ".xls" else ("odfpy" if self.extensao == ".ods" else "openpyxl")
                raise ImportError(
                    f"Para abrir arquivos {self.extensao}, instale o pacote '{pkg}' (pip install {pkg})."
                ) from exc
            if self.abas_disponiveis:
                self.carregar_aba(self.abas_disponiveis[0])
        elif self.extensao == ".csv":
            self.df = _ler_csv_seguro(caminho)
            self._higienizar_dataframe()
        else:
            raise ValueError(f"Formato não suportado: {self.extensao}")

    #--- 4.2 Troca de Aba ---
    def carregar_aba(self, nome_aba: str) -> None:
        if not self.caminho_arquivo:
            raise ValueError("Nenhuma planilha foi carregada.")
        if self.extensao == ".csv":
            self.df = _ler_csv_seguro(self.caminho_arquivo)
            self._higienizar_dataframe()
            return

        self.aba_selecionada = nome_aba
        engine = self._engine_para_extensao(self.extensao)
        self.df = pd.read_excel(
            self.caminho_arquivo,
            sheet_name=nome_aba,
            engine=engine,
            dtype=str,
            keep_default_na=False,
        )
        self._higienizar_dataframe()

    #--- 4.3 Limpeza Interna ---
    def _higienizar_dataframe(self) -> None:
        if self.df is None:
            return

        novas_colunas: list[str] = []
        vistos: dict[str, int] = {}
        for idx, col in enumerate(self.df.columns):
            nome_base = str(col).replace("\ufeff", "").strip()
            if not nome_base or nome_base.lower().startswith("unnamed:"):
                nome_base = f"Coluna_{idx + 1}"

            if nome_base in vistos:
                vistos[nome_base] += 1
                nome = f"{nome_base}_{vistos[nome_base]}"
            else:
                vistos[nome_base] = 1
                nome = nome_base
            novas_colunas.append(nome)
        self.df.columns = novas_colunas

        for col in self.df.columns:
            self.df[col] = self.df[col].astype(str).str.strip()

        if not self.df.empty:
            mascara_nao_vazia = self.df.apply(lambda row: any(val != "" for val in row), axis=1)
            self.df = self.df[mascara_nao_vazia].reset_index(drop=True)

    #========= 5. DIAGNÓSTICO E EXPORTAÇÃO PARA A INTERFACE ==============
    def exportar_para_interface(self, incluir_linhas: bool = False) -> dict:
        if self.df is None:
            return {"ok": False}

        colunas_info = []

        for col in self.df.columns:
            serie = self.df[col].astype(str).str.strip()
            vazios = int((serie == "").sum())
            nao_vazios = serie[serie != ""]
            total_nao_vazios = len(nao_vazios)

            is_num = False
            alerta_texto = False

            if total_nao_vazios > 0:
                conv = pd.to_numeric(
                    nao_vazios.str.replace(",", ".", regex=False),
                    errors="coerce",
                )
                validos_num = int(conv.notna().sum())
                if validos_num == total_nao_vazios:
                    is_num = True
                elif validos_num > 0 and validos_num >= total_nao_vazios * 0.5:
                    alerta_texto = True

            valores_unicos_brutos = list(dict.fromkeys(nao_vazios.tolist()))
            unicos_ordenados = sorted(valores_unicos_brutos, key=_chave_ordenacao_natural)

            colunas_info.append({
                "nome": col,
                "numerica": is_num,
                "nulos": vazios,
                "alerta_texto": alerta_texto,
                "n_unicos": len(unicos_ordenados),
                "valores_unicos": unicos_ordenados,
            })

        total_linhas = int(self.df.shape[0])
        amostra_preview = self.df.head(200).values.tolist()
        todas_linhas = self.df.values.tolist() if incluir_linhas else []

        return {
            "ok": True,
            "nome_arquivo": self.nome_arquivo,
            "caminho_arquivo": self.caminho_arquivo,
            "extensao": self.extensao,
            "abas": self.abas_disponiveis,
            "aba_atual": self.aba_selecionada,
            "total_linhas": total_linhas,
            "total_colunas": int(self.df.shape[1]),
            "colunas": colunas_info,
            "cabecalhos": list(self.df.columns),
            "amostra_preview": amostra_preview,
            "linhas": todas_linhas,
            "linhas_carregadas": bool(incluir_linhas or total_linhas == 0),
        }

    def exportar_linhas(self) -> dict:
        if self.df is None:
            return {"ok": False, "erro": "Nenhuma planilha carregada."}
        return {
            "ok": True,
            "linhas": self.df.values.tolist(),
        }