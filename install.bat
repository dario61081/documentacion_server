@echo off
echo Instalador del Sistema de Gestion de Proyectos
echo ===============================================

echo Verificando Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python no esta instalado o no esta en el PATH
    echo Por favor instale Python 3.8+ desde https://python.org
    pause
    exit /b 1
)

echo Creando entorno virtual...
python -m venv venv
if errorlevel 1 (
    echo Error: No se pudo crear el entorno virtual
    pause
    exit /b 1
)

echo Activando entorno virtual...
call venv\Scripts\activate.bat

echo Instalando dependencias...
pip install flask flask-sqlalchemy flask-migrate flask-wtf wtforms python-dotenv
if errorlevel 1 (
    echo Error: No se pudieron instalar las dependencias
    pause
    exit /b 1
)

echo Inicializando base de datos...
python init_db.py
if errorlevel 1 (
    echo Error: No se pudo inicializar la base de datos
    pause
    exit /b 1
)

echo.
echo ¡Instalacion completada exitosamente!
echo.
echo Para ejecutar la aplicacion:
echo 1. Activar entorno virtual: venv\Scripts\activate
echo 2. Ejecutar aplicacion: python run.py
echo 3. Abrir navegador en: http://localhost:5000
echo.
pause