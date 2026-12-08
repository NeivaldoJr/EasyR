#========= 1. IMPORTAÇÕES LEVES (ABERTURA INSTANTÂNEA) ==============
import os
import struct
import sys
import threading
import tkinter as tk
from pathlib import Path

try:
    from PIL import Image, ImageTk
    TEM_PILLOW = True
except ImportError:
    TEM_PILLOW = False


#========= 2. LOCALIZADOR DE RECURSOS (DEV E PYINSTALLER) ==============
def resolver_caminho_recurso(nome_arquivo: str) -> str:
    """Procura o arquivo na raiz do projeto, na pasta GUI ou no bundle _MEIPASS."""
    bases = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        bases.append(Path(sys._MEIPASS))

    arq_atual = Path(__file__).resolve()
    bases.extend([
        arq_atual.parent.parent,          # Raiz do projeto (EasyR/)
        arq_atual.parent,                 # Pasta GUI/
        arq_atual.parent / "assets",      # Pasta GUI/assets/
        Path.cwd(),                       # Diretorio de execucao atual
    ])

    for base in bases:
        candidato = base / nome_arquivo
        if candidato.exists():
            return str(candidato)
    return ""


#========= 3. CONTROLADOR DA TELA DE CARREGAMENTO NATIVA ==============
class SplashEasyR:
    """Janela nativa sem bordas que exibe a logo icone_easyr.ico durante o boot."""

    def __init__(self, nome_icone: str = "icone_easyr.ico"):
        self.caminho_icone = resolver_caminho_recurso(nome_icone)
        self._lock = threading.Lock()
        self._estado = {
            "progresso": 10,
            "mensagem": "Iniciando EasyR...",
            "fechar": False,
        }
        self._pronta = threading.Event()
        self._thread = threading.Thread(target=self._executar_janela, daemon=True)

    def iniciar(self) -> None:
        try:
            self._thread.start()
            self._pronta.wait(timeout=1.5)
        except Exception:
            pass

    def atualizar(self, progresso: int, mensagem: str) -> None:
        with self._lock:
            self._estado["progresso"] = max(0, min(100, int(progresso)))
            self._estado["mensagem"] = mensagem

    def fechar(self) -> None:
        with self._lock:
            self._estado["progresso"] = 100
            self._estado["mensagem"] = "Interface pronta!"
            self._estado["fechar"] = True

    @staticmethod
    def _extrair_png_de_ico(caminho_ico: str) -> bytes | None:
        """Extrai a maior camada PNG embutida em um .ico usando apenas stdlib."""
        try:
            with open(caminho_ico, "rb") as f:
                dados = f.read()
            if len(dados) < 22:
                return None
            reservado, tipo, qtd = struct.unpack("<HHH", dados[:6])
            if reservado != 0 or tipo != 1 or qtd < 1:
                return None

            melhor_png = None
            melhor_area = -1
            for i in range(qtd):
                pos = 6 + i * 16
                if pos + 16 > len(dados):
                    break
                w_raw, h_raw, _, _, _, _, tamanho, offset = struct.unpack(
                    "<BBBBHHII", dados[pos : pos + 16]
                )
                largura = 256 if w_raw == 0 else w_raw
                altura = 256 if h_raw == 0 else h_raw
                fatia = dados[offset : offset + tamanho]
                if fatia.startswith(b"\x89PNG\r\n\x1a\n"):
                    area = largura * altura
                    if area > melhor_area:
                        melhor_area = area
                        melhor_png = fatia
            return melhor_png
        except Exception:
            return None

    def _carregar_imagem_logo(self, root: tk.Tk, tamanho: int = 112):
        if not self.caminho_icone or not os.path.exists(self.caminho_icone):
            return None

        # 1. Caminho preferencial com Pillow (redimensionamento suave LANCZOS)
        if TEM_PILLOW:
            try:
                img = Image.open(self.caminho_icone)
                if hasattr(img, "ico") and hasattr(img.ico, "sizes"):
                    maior = max(img.ico.sizes(), key=lambda s: s[0] * s[1])
                    img = img.ico.getimage(maior)
                img = img.convert("RGBA").resize((tamanho, tamanho), Image.Resampling.LANCZOS)
                return ImageTk.PhotoImage(img, master=root)
            except Exception:
                pass

        # 2. Fallback 100% nativo extraindo a camada PNG de dentro do .ico
        if self.caminho_icone.lower().endswith(".ico"):
            png_bytes = self._extrair_png_de_ico(self.caminho_icone)
            if png_bytes:
                try:
                    img_tk = tk.PhotoImage(data=png_bytes, master=root)
                    if img_tk.width() > 150:
                        fator = max(1, round(img_tk.width() / tamanho))
                        img_tk = img_tk.subsample(fator, fator)
                    return img_tk
                except Exception:
                    pass

        # 3. Fallback nativo caso seja um .png direto
        if self.caminho_icone.lower().endswith(".png"):
            try:
                img_tk = tk.PhotoImage(file=self.caminho_icone, master=root)
                if img_tk.width() > 150:
                    fator = max(1, round(img_tk.width() / tamanho))
                    img_tk = img_tk.subsample(fator, fator)
                return img_tk
            except Exception:
                return None
        return None

    def _executar_janela(self) -> None:
        root = None
        try:
            root = tk.Tk()
            root.overrideredirect(True)
            root.attributes("-topmost", True)

            if self.caminho_icone and self.caminho_icone.lower().endswith(".ico"):
                try:
                    root.iconbitmap(self.caminho_icone)
                except Exception:
                    pass

            cor_fundo = "#121914"
            cor_borda = "#2f7d3a"
            cor_titulo = "#f3f7f4"
            cor_sub = "#a9bdb0"
            cor_trilha = "#223026"
            cor_barra = "#4cd137"

            largura, altura = 380, 285
            tela_w = root.winfo_screenwidth()
            tela_h = root.winfo_screenheight()
            pos_x = (tela_w - largura) // 2
            pos_y = (tela_h - altura) // 2
            root.geometry(f"{largura}x{altura}+{pos_x}+{pos_y}")
            root.configure(bg=cor_borda)

            card = tk.Frame(root, bg=cor_fundo, bd=0)
            card.place(x=1, y=1, width=largura - 2, height=altura - 2)

            foto_logo = self._carregar_imagem_logo(root, tamanho=112)
            if foto_logo is not None:
                lbl_logo = tk.Label(card, image=foto_logo, bg=cor_fundo, bd=0)
                lbl_logo.image = foto_logo
                lbl_logo.pack(pady=(20, 8))
            else:
                lbl_logo = tk.Label(
                    card,
                    text="ER",
                    font=("Segoe UI", 26, "bold"),
                    bg="#2ea043",
                    fg="#ffffff",
                    width=4,
                    height=2,
                )
                lbl_logo.pack(pady=(24, 10))

            tk.Label(
                card,
                text="EasyR",
                font=("Segoe UI", 17, "bold"),
                bg=cor_fundo,
                fg=cor_titulo,
            ).pack()

            tk.Label(
                card,
                text="Análise Estatística & Gerador de Scripts R",
                font=("Segoe UI", 9),
                bg=cor_fundo,
                fg=cor_sub,
            ).pack(pady=(2, 14))

            largura_barra = 300
            canvas_barra = tk.Canvas(
                card,
                width=largura_barra,
                height=7,
                bg=cor_trilha,
                highlightthickness=0,
                bd=0,
            )
            canvas_barra.pack()
            ret_progresso = canvas_barra.create_rectangle(0, 0, 28, 7, fill=cor_barra, outline="")

            with self._lock:
                msg_inicial = self._estado["mensagem"]
            lbl_status = tk.Label(
                card,
                text=msg_inicial,
                font=("Segoe UI", 8),
                bg=cor_fundo,
                fg=cor_sub,
            )
            lbl_status.pack(pady=(7, 0))

            self._pronta.set()

            def ciclo_atualizacao() -> None:
                with self._lock:
                    pct = self._estado["progresso"]
                    msg = self._estado["mensagem"]
                    deve_fechar = self._estado["fechar"]

                largura_atual = int((pct / 100.0) * largura_barra)
                canvas_barra.coords(ret_progresso, 0, 0, largura_atual, 7)
                lbl_status.config(text=msg)

                if deve_fechar:
                    def encerrar() -> None:
                        try:
                            root.quit()
                            root.destroy()
                        except Exception:
                            pass
                    root.after(180, encerrar)
                    return
                root.after(35, ciclo_atualizacao)

            root.after(35, ciclo_atualizacao)
            root.mainloop()
        except Exception:
            if root is not None:
                try:
                    root.destroy()
                except Exception:
                    pass
        finally:
            self._pronta.set()