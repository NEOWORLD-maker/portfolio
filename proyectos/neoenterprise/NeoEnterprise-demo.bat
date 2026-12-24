@echo off
title NeoEnterprise - Modo demo
REM Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
REM https://github.com/NEOWORLD-maker/portfolio
REM Modo demo: empresa ficticia, sin claves, sin IA y sin gasto.
REM La primera vez instala lo necesario.

cd /d "%~dp0"

where python >nul 2>nul
if errorlevel 1 (
    echo.
    echo   No se encontro Python. Instalalo desde https://www.python.org/downloads/
    echo   y marca la casilla "Add Python to PATH" durante la instalacion.
    echo.
    pause
    exit /b 1
)

python -c "import flask, anthropic" >nul 2>nul
if errorlevel 1 (
    echo   Instalando dependencias, solo la primera vez...
    python -m pip install --quiet -r requirements.txt
    if errorlevel 1 (
        echo   No se pudieron instalar las dependencias.
        pause
        exit /b 1
    )
)

echo ==================================================
echo   NeoEnterprise - MODO DEMO
echo   Abriendo http://127.0.0.1:5001 en el navegador
echo ==================================================
echo.
echo   NO CIERRES ESTA VENTANA mientras uses la web.
echo   Para parar el servidor: Ctrl+C
echo.

REM Abre el navegador 3 segundos despues, cuando el servidor ya escucha.
start "" /b cmd /c "timeout /t 3 >nul & start "" http://127.0.0.1:5001"

python demo.py

echo.
echo El servidor se ha detenido.
pause
