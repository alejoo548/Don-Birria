@echo off
echo ========================================
echo Don Birria Restaurant - Iniciando...
echo ========================================
echo.

REM Activar entorno virtual
if exist venv\Scripts\activate.bat (
    call venv\Scripts\activate.bat
) else (
    echo ERROR: No se encontró el entorno virtual
    echo Ejecuta setup.bat primero
    pause
    exit /b 1
)

REM Verificar que existe .env
if not exist .env (
    echo ERROR: No se encontró el archivo .env
    echo Copia .env.example a .env y configura tus credenciales
    pause
    exit /b 1
)

echo Iniciando servidor Flask...
echo La aplicación estará disponible en: http://localhost:5000
echo Presiona Ctrl+C para detener el servidor
echo.

python main.py
