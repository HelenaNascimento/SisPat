@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   SisPat - Build APK (Docker/Buildozer)
echo ========================================
echo.
echo Requisitos: Docker Desktop LIGADO
echo Arquitetura: arm64-v8a (Honeywell TC21)
echo Tempo: primeira build pode levar 40-120 min
echo.

docker info >nul 2>&1
if errorlevel 1 (
    echo ERRO: Docker nao esta rodando.
    echo Abra o Docker Desktop e aguarde ficar verde.
    pause
    exit /b 1
)

if not exist bin mkdir bin
docker volume create sispat-buildozer-home >nul

echo Docker OK. Iniciando build...
echo.

docker run --rm ^
  -v "%cd%":/home/user/hostcwd ^
  -v sispat-buildozer-home:/home/user/.buildozer ^
  -w /home/user/hostcwd ^
  kivy/buildozer android debug

if errorlevel 1 (
    echo.
    echo Build falhou. Veja o log acima.
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Build concluido
echo ========================================
dir /b bin\*.apk 2>nul
if exist bin\*.apk (
    explorer "%cd%\bin"
) else (
    echo Procurando APK...
    dir /s /b *.apk 2>nul
)
pause
