@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion
cd /d "%~dp0"

echo ========================================================
echo   EasyR — Build Seguro + Instalador Windows + SHA-256
echo ========================================================
echo.

echo [1/4] Executando suite de testes automatizados...
python -m unittest discover -s tests -p "test_*.py"
if errorlevel 1 (
    echo.
    echo [ERRO] Os testes falharam. Build cancelado por seguranca.
    pause
    exit /b 1
)
echo.

echo [2/4] Gerando aplicativo desktop (--onedir, sem UPX, com metadados)...
python -m PyInstaller --clean --noconfirm build_easyr.spec
if errorlevel 1 (
    echo.
    echo [ERRO] Falha no PyInstaller.
    pause
    exit /b 1
)
echo.

echo [3/4] Procurando Inno Setup 6 (ISCC.exe) para gerar o instalador...
set "ISCC="
if exist "%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if exist "%ProgramFiles%\Inno Setup 6\ISCC.exe" set "ISCC=%ProgramFiles%\Inno Setup 6\ISCC.exe"
if exist "%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe" set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"

if not defined ISCC (
    echo [AVISO] Inno Setup 6 nao encontrado neste computador.
    echo         A pasta portatil ja esta pronta em: dist\EasyR\EasyR.exe
    echo         Para gerar o instalador .exe, instale o Inno Setup 6 gratuito em:
    echo         https://jrsoftware.org/isdl.php
    echo         e execute este arquivo novamente.
    goto :gerar_hashes
)

"%ISCC%" "installer\EasyR_Setup.iss"
if errorlevel 1 (
    echo.
    echo [ERRO] Falha ao compilar o instalador no Inno Setup.
    pause
    exit /b 1
)
echo [OK] Instalador gerado em: dist_installer\

:gerar_hashes
echo.
echo [4/4] Gerando assinaturas de integridade (SHA-256)...
if not exist "dist_installer" mkdir "dist_installer"
powershell -NoProfile -Command ^
  "$itens = @(); " ^
  "if (Test-Path 'dist\EasyR\EasyR.exe') { $itens += Get-Item 'dist\EasyR\EasyR.exe' }; " ^
  "if (Test-Path 'dist_installer\EasyR_Setup_*.exe') { $itens += Get-Item 'dist_installer\EasyR_Setup_*.exe' }; " ^
  "$linhas = foreach ($f in $itens) { $h = (Get-FileHash $f.FullName -Algorithm SHA256).Hash; '{0}  {1}' -f $h, $f.Name }; " ^
  "$linhas | Set-Content -Encoding UTF8 'dist_installer\SHA256SUMS.txt'; " ^
  "$linhas"

echo.
echo ========================================================
echo   Concluido! Confira:
echo    - App compilado:  dist\EasyR\EasyR.exe
echo    - Instalador:     dist_installer\EasyR_Setup_*.exe
echo    - Hashes SHA-256: dist_installer\SHA256SUMS.txt
echo    - Proximos passos de reputacao: installer\SEGURANCA_WINDOWS.md
echo ========================================================
pause
