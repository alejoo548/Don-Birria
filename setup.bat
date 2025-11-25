@echo off
echo ========================================
echo Don Birria Restaurant - Setup Script
echo ========================================
echo.

REM Verificar si Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python no está instalado o no está en el PATH
    echo Por favor instala Python 3.8 o superior desde https://www.python.org/
    pause
    exit /b 1
)

echo [1/5] Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo ERROR: No se pudo crear el entorno virtual
    pause
    exit /b 1
)

echo [2/5] Activando entorno virtual...
call venv\Scripts\activate.bat

echo [3/5] Actualizando pip...
python -m pip install --upgrade pip

echo [4/5] Instalando dependencias...
pip install -r requirements.txt
if errorlevel 1 (
    echo ERROR: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo [5/5] Verificando archivo .env...
if not exist .env (
    echo ADVERTENCIA: No se encontró el archivo .env
    echo Copiando .env.example a .env...
    copy .env.example .env
    echo.
    echo IMPORTANTE: Edita el archivo .env con tus credenciales antes de ejecutar la aplicación
    echo.
)

echo.
echo ========================================
echo Setup completado exitosamente!
echo ========================================
echo.
echo Próximos pasos:
echo 1. Edita el archivo .env con tus credenciales
echo 2. Crea la base de datos MySQL 'donbirriadb'
echo 3. Ejecuta: python main.py
echo.
pause
