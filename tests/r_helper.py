import glob
import os
import shutil
import subprocess

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DADOS_EXEMPLO_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dados_exemplo")


def encontrar_rscript() -> str | None:
    no_path = shutil.which("Rscript")
    if no_path:
        return no_path
    candidatos = sorted(
        glob.glob(r"C:\Program Files\R\R-*\bin\Rscript.exe")
        + glob.glob(r"C:\Program Files\R\R-*\bin\x64\Rscript.exe"),
        reverse=True,
    )
    return candidatos[0] if candidatos else None


def pacotes_r_disponiveis(rscript: str, nomes: list[str]) -> set[str]:
    vetor = ", ".join(f'"{n}"' for n in nomes)
    cmd = [
        rscript,
        "-e",
        f'ip <- rownames(installed.packages()); req <- c({vetor}); cat(paste(req[req %in% ip], collapse=","))',
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 or not res.stdout.strip():
        return set()
    return {p.strip() for p in res.stdout.strip().split(",") if p.strip()}
