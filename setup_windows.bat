@echo off
chcp 65001 >nul
setlocal EnableExtensions EnableDelayedExpansion

cd /d "%~dp0"
echo.
echo ========================================
echo   SisPat - Instalacao Windows
echo ========================================
echo.

REM --- Escolhe Python 3.10, 3.11 ou 3.12 (Kivy NAO funciona em 3.13/3.14) ---
set "PY="
where py >nul 2>&1
if not errorlevel 1 (
    for %%V in (3.12 3.11 3.10) do (
        if not defined PY (
            py -%%V scripts\check_python_windows.py >nul 2>&1
            if not errorlevel 1 (
                set "PY=py -%%V"
            )
        )
    )
)

if not defined PY (
    python scripts\check_python_windows.py >nul 2>&1
    if not errorlevel 1 set "PY=python"
)

if not defined PY (
    echo.
    echo ERRO: Nenhum Python compativel encontrado.
    echo.
    echo O Kivy NAO suporta Python 3.13 ou 3.14 no Windows.
    echo Voce precisa instalar Python 3.12 ^(64 bits^):
    echo   https://www.python.org/downloads/release/python-3120/
    echo.
    echo Depois execute este script novamente.
    echo.
    if exist scripts\check_python_windows.py (
        echo Versao atual do comando "python":
        python scripts\check_python_windows.py
    )
    pause
    exit /b 1
)

echo Usando: %PY%
%PY% scripts\check_python_windows.py
if errorlevel 1 (
    pause
    exit /b 1
)
echo.

REM --- Remove venv antigo se foi criado com Python incompativel ---
if exist .venv\Scripts\python.exe (
    .venv\Scripts\python.exe scripts\check_python_windows.py >nul 2>&1
    if errorlevel 1 (
        echo Removendo .venv antigo ^(Python incompativel, ex: 3.14^)...
        rmdir /s /q .venv
    )
)

if not exist .venv (
    echo Criando ambiente virtual .venv ...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo ERRO ao criar venv. Tente: %PY% -m pip install virtualenv
        pause
        exit /b 1
    )
)

call .venv\Scripts\activate.bat

echo Verificando Python do venv...
python scripts\check_python_windows.py
if errorlevel 1 (
    echo.
    echo Apague a pasta .venv e execute setup_windows.bat novamente.
    pause
    exit /b 1
)

echo.
echo Instalando dependencias ^(pode demorar alguns minutos^)...
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements-windows.txt
if errorlevel 1 (
    echo.
    echo ERRO na instalacao.
    echo Confirme que esta usando Python 3.12 dentro do venv:
    echo   python --version
    echo.
    echo NAO instale no Python global 3.14. Use sempre o .venv deste projeto.
    pause
    exit /b 1
)

echo.
echo Inicializando banco de dados...
python main.py --demo --init-db
echo.
echo ========================================
echo   Instalacao concluida!
echo   Para abrir: run_windows.bat
echo ========================================
pause
