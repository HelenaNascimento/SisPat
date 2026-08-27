@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   SisPat - onde estao os dados
echo ========================================
echo.
echo O banco NOVO do sistema e:
echo   %cd%\data\sispat.db
echo.
echo O arquivo ini.sqlite e apenas LEGADO
echo (cadastros antigos / migracao). Os novos
echo patrimonios NAO sao gravados nele.
echo.

if not exist "data\sispat.db" (
    echo [!] data\sispat.db ainda nao existe.
    echo     Rode o SisPat uma vez ^(run_windows.bat^)
    echo     ou: python main.py --demo --init-db
    echo.
    pause
    exit /b 1
)

echo Abrindo pasta data\ ...
explorer "%cd%\data"
echo.
echo Abra o arquivo sispat.db no DB Browser for SQLite
echo ou outro visualizador SQLite.
echo.
echo Tabelas principais: patrimonio, item, setor, estabelecimento
echo.
pause
