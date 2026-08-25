@echo off
chcp 65001 >nul
setlocal EnableExtensions

cd /d "%~dp0"
echo === SisPat - instalacao Windows ===
echo.

where py >nul 2>&1
if %errorlevel%==0 (
    set PY=py -3
) else (
    set PY=python
)

%PY% --version
if errorlevel 1 (
    echo ERRO: Python nao encontrado. Instale Python 3.10+ em https://www.python.org/downloads/
    echo Marque "Add python.exe to PATH" na instalacao.
    pause
    exit /b 1
)

if not exist .venv (
    echo Criando ambiente virtual...
    %PY% -m venv .venv
    if errorlevel 1 (
        echo ERRO: nao foi possivel criar o venv. Rode: %PY% -m pip install virtualenv
        pause
        exit /b 1
    )
)

call .venv\Scripts\activate.bat
python -m pip install --upgrade pip setuptools wheel
pip install -r requirements-windows.txt
if errorlevel 1 (
    echo.
    echo ERRO na instalacao. Tente:
    echo   pip install "kivy[base,sdl2]" kivymd==1.2.0 pillow
    pause
    exit /b 1
)

echo.
echo Inicializando banco de dados...
python main.py --demo --init-db
echo.
echo Instalacao concluida. Para abrir o SisPat: run_windows.bat
pause
