@echo off
chcp 65001 >nul
cd /d "%~dp0"

echo ========================================
echo   SisPat - Build APK (Docker/Buildozer)
echo ========================================
echo.
echo Requisitos: Docker Desktop LIGADO
echo Arquitetura: arm64-v8a (Honeywell TC21)
echo.
echo IMPORTANTE (Windows):
echo   Use SOMENTE este build_apk.bat
echo   NAO rode "docker ai" / Gordon / nem:
echo     docker run -v %%cd%%:/home/user/hostcwd ...
echo   Isso monta NTFS e o Gradle falha (versao antiga 1.0.1 no log).
echo   O build correto usa volume Linux sispat-workspace.
echo.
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
if not exist docker_build_apk.sh (
    echo ERRO: docker_build_apk.sh nao encontrado.
    pause
    exit /b 1
)

docker volume create sispat-buildozer-home >nul
docker volume create sispat-workspace >nul

echo Docker OK. Sincronizando codigo e iniciando build...
echo Log completo: build_apk_log.txt
echo.

docker run --rm ^
  --entrypoint /bin/bash ^
  -e JAVA_HOME=/usr/lib/jvm/java-17-openjdk-amd64 ^
  -e ANDROIDAPI=31 ^
  -e ANDROIDMINAPI=24 ^
  -e HOME=/home/user ^
  -v "%cd%":/mnt/src ^
  -v sispat-workspace:/home/user/hostcwd ^
  -v sispat-buildozer-home:/home/user/.buildozer ^
  -w /home/user/hostcwd ^
  kivy/buildozer ^
  -lc "sed 's/\r$//' /mnt/src/docker_build_apk.sh > /tmp/sispat_build.sh && bash /tmp/sispat_build.sh"

if errorlevel 1 (
    echo.
    echo Build falhou. Trecho do log:
    if exist build_apk_log.txt (
        findstr /i /c:"FAILURE:" /c:"What went wrong" /c:"Execution failed" /c:"ERROR:" build_apk_log.txt 2>nul
        echo.
        echo Veja o final de build_apk_log.txt para o erro completo.
    )
    echo.
    echo Se o dist estiver corrompido, limpe e tente de novo:
    echo   docker volume rm sispat-workspace
    echo   build_apk.bat
    echo.
    echo Tentando recuperar APK de um build anterior no volume...
    docker run --rm -v sispat-workspace:/work -v "%cd%":/out alpine sh -c "mkdir -p /out/bin; find /work -name 'sispat*.apk' -exec cp -f {} /out/bin/ \; ; ls -la /out/bin" 2>nul
    pause
    exit /b 1
)

echo.
echo ========================================
echo   Build concluido
echo ========================================
dir /b bin\*.apk 2>nul
if exist bin\*.apk (
    echo.
    echo Instale no TC21:
    echo   adb install -r bin\sispat-1.0.2-arm64-v8a-debug.apk
    explorer "%cd%\bin"
) else (
    echo Procurando APK no volume Docker...
    docker run --rm -v sispat-workspace:/work -v "%cd%":/out alpine sh -c "mkdir -p /out/bin; find /work -name '*.apk' -exec cp -f {} /out/bin/ \; ; ls -la /out/bin"
    dir /b bin\*.apk 2>nul
)
pause
