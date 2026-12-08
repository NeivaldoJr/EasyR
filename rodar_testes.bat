@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================================
echo   EasyR - Suite de Testes Automatizados (Python + R)
echo ========================================================
echo.

python -m unittest discover -s tests -p "test_*.py" -v
set EXIT_CODE=%ERRORLEVEL%

echo.
if %EXIT_CODE% EQU 0 (
    echo [OK] Todos os testes executados passaram com sucesso!
) else (
    echo [ATENCAO] Alguns testes falharam. Revise o log acima antes de gerar nova release.
)
echo.
pause
exit /b %EXIT_CODE%
