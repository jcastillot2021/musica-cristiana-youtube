@echo off
chcp 65001 >nul
title PUBLICAR - Genera y sube a YouTube

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║        PUBLICAR en YouTube                          ║
echo ╚══════════════════════════════════════════════════════╝
echo.

:: Verificar entorno virtual
if not exist venv\Scripts\activate.bat (
    echo  ❌ Entorno no configurado. Ejecuta SETUP.bat primero.
    pause
    exit /b 1
)

:: Verificar client_secrets.json
if not exist client_secrets.json (
    echo  ❌ Falta client_secrets.json para YouTube.
    echo.
    echo  Pasos para obtenerlo:
    echo  1. Ve a: https://console.cloud.google.com/
    echo  2. Crea proyecto → Activa "YouTube Data API v3"
    echo  3. Credenciales → OAuth 2.0 → Aplicación de escritorio
    echo  4. Descarga el JSON → guárdalo aquí como client_secrets.json
    echo.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

:: Pedir tema al usuario
echo  ¿Sobre qué tema quieres la canción de hoy?
echo.
echo   1. Adoración
echo   2. Alabanza
echo   3. Fe
echo   4. Esperanza
echo   5. Amor de Dios
echo   6. Gracia
echo   7. Aleatorio
echo.
set /p OPCION="  Elige (1-7) o escribe tu propio tema: "

if "%OPCION%"=="1" set TEMA=adoracion
if "%OPCION%"=="2" set TEMA=alabanza
if "%OPCION%"=="3" set TEMA=fe
if "%OPCION%"=="4" set TEMA=esperanza
if "%OPCION%"=="5" set TEMA=amor de Dios
if "%OPCION%"=="6" set TEMA=gracia
if "%OPCION%"=="7" set TEMA=
if not defined TEMA set TEMA=%OPCION%

echo.
echo  ⚠  NOTA: La primera vez se abrirá el navegador para
echo     autorizar tu cuenta de YouTube. Es normal.
echo.
timeout /t 3 /nobreak >nul

if "%TEMA%"=="" (
    echo  🎵 Generando y publicando con tema aleatorio...
    python main.py
) else (
    echo  🎵 Generando y publicando: "%TEMA%"...
    python main.py --theme "%TEMA%"
)

if errorlevel 1 (
    echo.
    echo  ❌ Ocurrió un error. Revisa los mensajes arriba.
) else (
    echo.
    echo  ✅ ¡Video publicado en YouTube exitosamente!
    echo  📺 Revisa tu canal de YouTube para verlo.
    echo  📁 El video también está guardado en: output\
)

echo.
pause
