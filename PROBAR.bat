@echo off
chcp 65001 >nul
title PRUEBA - Genera video sin subir a YouTube

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║     MODO PRUEBA - Sin subir a YouTube               ║
echo ╚══════════════════════════════════════════════════════╝
echo.

:: Verificar entorno virtual
if not exist venv\Scripts\activate.bat (
    echo  ❌ Entorno no configurado. Ejecuta SETUP.bat primero.
    pause
    exit /b 1
)

:: Verificar .env con las claves
if not exist .env (
    echo  ❌ Falta el archivo .env. Ejecuta SETUP.bat primero.
    pause
    exit /b 1
)

call venv\Scripts\activate.bat

:: Pedir tema al usuario
echo  ¿Sobre qué tema quieres la canción?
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

:: Mapear opción a tema
if "%OPCION%"=="1" set TEMA=adoracion
if "%OPCION%"=="2" set TEMA=alabanza
if "%OPCION%"=="3" set TEMA=fe
if "%OPCION%"=="4" set TEMA=esperanza
if "%OPCION%"=="5" set TEMA=amor de Dios
if "%OPCION%"=="6" set TEMA=gracia
if "%OPCION%"=="7" set TEMA=
if not defined TEMA set TEMA=%OPCION%

echo.
if "%TEMA%"=="" (
    echo  🎵 Generando canción con tema aleatorio...
    python main.py --skip-upload
) else (
    echo  🎵 Generando canción sobre: "%TEMA%"...
    python main.py --skip-upload --theme "%TEMA%"
)

if errorlevel 1 (
    echo.
    echo  ❌ Ocurrió un error. Revisa los mensajes arriba.
    echo     Tip: verifica que todas las API keys en .env sean correctas.
) else (
    echo.
    echo  ✅ Video generado exitosamente.
    echo  📁 Encuentra el video en la carpeta: output\
    echo.
    :: Abrir carpeta output
    explorer output
)

echo.
pause
