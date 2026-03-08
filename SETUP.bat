@echo off
chcp 65001 >nul
title SETUP - Música Cristiana Automática

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║       SETUP: MÚSICA CRISTIANA AUTOMÁTICA            ║
echo ║              Para YouTube - IA                       ║
echo ╚══════════════════════════════════════════════════════╝
echo.

:: ─────────────────────────────────────────────
:: PASO 1: Verificar Python
:: ─────────────────────────────────────────────
echo [1/5] Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo.
    echo  ❌ Python no encontrado.
    echo     Descárgalo desde: https://www.python.org/downloads/
    echo     Marca "Add Python to PATH" durante la instalación.
    echo.
    pause
    exit /b 1
)
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYVER=%%i
echo  ✓ Python %PYVER% encontrado

:: ─────────────────────────────────────────────
:: PASO 2: Verificar / Instalar FFmpeg
:: ─────────────────────────────────────────────
echo.
echo [2/5] Verificando FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo  ⚠  FFmpeg no encontrado. Intentando instalar con winget...
    winget install --id Gyan.FFmpeg -e --silent >nul 2>&1
    if errorlevel 1 (
        echo.
        echo  ❌ No se pudo instalar FFmpeg automáticamente.
        echo     Instálalo manualmente:
        echo     1. Ve a: https://www.gyan.dev/ffmpeg/builds/
        echo     2. Descarga "ffmpeg-release-essentials.zip"
        echo     3. Extrae a C:\ffmpeg\
        echo     4. Agrega C:\ffmpeg\bin a la variable PATH del sistema
        echo     5. Reinicia esta terminal y ejecuta setup.bat de nuevo
        echo.
        pause
        exit /b 1
    )
    echo  ✓ FFmpeg instalado via winget
) else (
    echo  ✓ FFmpeg encontrado
)

:: ─────────────────────────────────────────────
:: PASO 3: Crear entorno virtual Python
:: ─────────────────────────────────────────────
echo.
echo [3/5] Creando entorno virtual Python...
if not exist venv\ (
    python -m venv venv
    echo  ✓ Entorno virtual creado
) else (
    echo  ✓ Entorno virtual ya existe
)

:: Activar entorno virtual
call venv\Scripts\activate.bat

:: Actualizar pip e instalar dependencias
echo.
echo     Instalando dependencias (puede tardar 2-3 minutos)...
python -m pip install --upgrade pip --quiet
pip install -r requirements.txt --quiet
if errorlevel 1 (
    echo  ❌ Error instalando dependencias
    pause
    exit /b 1
)
echo  ✓ Dependencias instaladas

:: ─────────────────────────────────────────────
:: PASO 4: Configurar .env
:: ─────────────────────────────────────────────
echo.
echo [4/5] Configurando API keys...
if not exist .env (
    copy .env.example .env >nul
    echo  ✓ Archivo .env creado
) else (
    echo  ✓ Archivo .env ya existe
)

:: ─────────────────────────────────────────────
:: PASO 5: Configurar YouTube (client_secrets.json)
:: ─────────────────────────────────────────────
echo.
echo [5/5] Verificando configuración YouTube...
if not exist client_secrets.json (
    echo  ⚠  No se encontró client_secrets.json
    echo     Necesitas configurarlo para subir a YouTube:
    echo     1. Ve a: https://console.cloud.google.com/
    echo     2. Crea un proyecto nuevo (ej: "musica-cristiana")
    echo     3. Activa "YouTube Data API v3"
    echo     4. Ve a Credenciales → Crear → OAuth 2.0
    echo     5. Tipo: "Aplicación de escritorio"
    echo     6. Descarga el JSON y ponlo aquí como: client_secrets.json
) else (
    echo  ✓ client_secrets.json encontrado
)

:: ─────────────────────────────────────────────
:: Abrir .env para editar
:: ─────────────────────────────────────────────
echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║  ¡IMPORTANTE! Necesitas completar el archivo .env   ║
echo ╚══════════════════════════════════════════════════════╝
echo.
echo  Abriendo .env para que ingreses tus API keys...
echo  Necesitas estas keys:
echo    ANTHROPIC_API_KEY  → https://console.anthropic.com/
echo    REPLICATE_API_TOKEN → https://replicate.com/account/api-tokens
echo    OPENAI_API_KEY     → https://platform.openai.com/api-keys
echo.
timeout /t 3 /nobreak >nul
notepad .env

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║              ✅ SETUP COMPLETADO                     ║
echo ╠══════════════════════════════════════════════════════╣
echo ║  Próximos pasos:                                     ║
echo ║                                                      ║
echo ║  1. Ejecuta PROBAR.bat para hacer una prueba         ║
echo ║     (genera video SIN subir a YouTube)               ║
echo ║                                                      ║
echo ║  2. Ejecuta PUBLICAR.bat para publicar ahora         ║
echo ║     (la primera vez abrirá el navegador para         ║
echo ║      autorizar tu cuenta de YouTube)                 ║
echo ║                                                      ║
echo ║  3. Ejecuta PROGRAMAR_DIARIO.bat para activar        ║
echo ║     la publicación automática cada día               ║
echo ╚══════════════════════════════════════════════════════╝
echo.
pause
