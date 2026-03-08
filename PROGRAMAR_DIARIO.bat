@echo off
chcp 65001 >nul
title PROGRAMAR - Publicación diaria automática

echo.
echo ╔══════════════════════════════════════════════════════╗
echo ║     PROGRAMAR PUBLICACIÓN DIARIA AUTOMÁTICA         ║
echo ╚══════════════════════════════════════════════════════╝
echo.

:: Verificar entorno virtual
if not exist venv\Scripts\activate.bat (
    echo  ❌ Entorno no configurado. Ejecuta SETUP.bat primero.
    pause
    exit /b 1
)

:: Pedir hora de publicación
echo  ¿A qué hora quieres publicar cada día?
echo  (Formato 24h, ej: 08:00 para las 8 de la mañana)
echo.
set /p HORA="  Hora (por defecto 08:00): "
if "%HORA%"=="" set HORA=08:00

:: Separar hora y minutos
for /f "tokens=1,2 delims=:" %%a in ("%HORA%") do (
    set HORA_H=%%a
    set HORA_M=%%b
)

echo.
echo  ¿Qué método prefieres para la automatización?
echo.
echo   1. Ejecutar en esta ventana (se cierra = se detiene)
echo   2. Crear tarea en el Programador de Windows (recomendado)
echo      → Funciona aunque cierres la ventana / reinicies el PC
echo.
set /p METODO="  Elige (1 o 2): "

if "%METODO%"=="2" goto TASK_SCHEDULER
goto RUN_DIRECT

:: ─────────────────────────────────────────────
:TASK_SCHEDULER
:: Crear tarea programada con Task Scheduler de Windows
:: ─────────────────────────────────────────────
echo.
echo  Creando tarea en el Programador de Windows...

set TASK_NAME=MusicaCristianaYouTube
set SCRIPT_PATH=%~dp0PUBLICAR_SILENCIOSO.bat

:: Crear el bat silencioso que usará la tarea
call :CREATE_SILENT_BAT

:: Crear la tarea programada (requiere permisos admin)
schtasks /Create /TN "%TASK_NAME%" /TR "\"%SCRIPT_PATH%\"" /SC DAILY /ST %HORA% /F >nul 2>&1

if errorlevel 1 (
    echo.
    echo  ⚠  No se pudo crear la tarea automáticamente.
    echo     Inténtalo como Administrador (click derecho → Ejecutar como admin)
    echo.
    echo  O créala manualmente:
    echo  1. Busca "Programador de tareas" en Windows
    echo  2. Acción → Crear tarea básica
    echo  3. Nombre: Música Cristiana YouTube
    echo  4. Déclencheur: Diario a las %HORA%
    echo  5. Acción: Iniciar programa
    echo  6. Programa: %SCRIPT_PATH%
) else (
    echo  ✓ Tarea creada exitosamente
    echo.
    echo ╔══════════════════════════════════════════════════════╗
    echo ║  ✅ CONFIGURADO. Publicará automáticamente:          ║
    echo ║     Todos los días a las %HORA%                     ║
    echo ║                                                      ║
    echo ║  Para verificar: abre "Programador de tareas"        ║
    echo ║  y busca "%TASK_NAME%"                ║
    echo ║                                                      ║
    echo ║  Para detener: ejecuta DETENER_DIARIO.bat           ║
    echo ╚══════════════════════════════════════════════════════╝
    call :CREATE_STOP_BAT
)
echo.
pause
exit /b 0

:: ─────────────────────────────────────────────
:RUN_DIRECT
:: Ejecutar el scheduler en esta misma ventana
:: ─────────────────────────────────────────────
call venv\Scripts\activate.bat
echo.
echo  ✅ Iniciando scheduler...
echo  ⏰ Publicará todos los días a las %HORA%
echo  🛑 Cierra esta ventana o presiona Ctrl+C para detener
echo.
python scheduler.py --time %HORA%
pause
exit /b 0

:: ─────────────────────────────────────────────
:CREATE_SILENT_BAT
:: Crea PUBLICAR_SILENCIOSO.bat para usar con Task Scheduler
:: ─────────────────────────────────────────────
set SILENT_PATH=%~dp0PUBLICAR_SILENCIOSO.bat
(
    echo @echo off
    echo chcp 65001 ^>nul
    echo cd /d "%~dp0"
    echo call venv\Scripts\activate.bat
    echo python main.py ^>^> output\log_diario.txt 2^>^&1
) > "%SILENT_PATH%"
exit /b 0

:: ─────────────────────────────────────────────
:CREATE_STOP_BAT
:: Crea DETENER_DIARIO.bat para eliminar la tarea
:: ─────────────────────────────────────────────
(
    echo @echo off
    echo chcp 65001 ^>nul
    echo schtasks /Delete /TN "MusicaCristianaYouTube" /F
    echo echo Tarea eliminada. Ya no se publicará automáticamente.
    echo pause
) > "%~dp0DETENER_DIARIO.bat"
exit /b 0
