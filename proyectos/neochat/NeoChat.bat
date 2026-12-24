@echo off
REM Copyright (c) 2026 NEOWORLD-maker. MIT License (ver LICENSE).
title NeoChat
REM Lanzador de NeoChat: doble clic y listo.
REM La primera vez instala lo necesario y la web te pide tus API keys.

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

REM Las librerias van en la carpeta .venv de este proyecto: no tocan el resto de tu ordenador.
set "PY=.venv\Scripts\python.exe"
if not exist "%PY%" (
    echo   Preparando NeoChat, solo la primera vez. Puede tardar un par de minutos...
    python -m venv .venv
    if errorlevel 1 goto fallo
)
fc /b requirements.txt .venv\instalado.txt >nul 2>nul
if errorlevel 1 (
    echo   Instalando librerias...
    "%PY%" -m pip install --quiet --disable-pip-version-check -r requirements.txt
    if errorlevel 1 goto fallo
    copy /y requirements.txt .venv\instalado.txt >nul
)

REM "NeoChat.bat comprobar" mide los aciertos del buscador con tus keys.
if /i "%~1"=="comprobar" (
    "%PY%" comprobar_buscador.py
    exit /b
)
if /i "%~1"=="preparar" exit /b 0

REM "NeoChat.bat demo" abre la app con respuestas de ejemplo: sin keys y sin gasto.
set "PROGRAMA=server.py"
set "WEB=http://127.0.0.1:5050"
if /i "%~1"=="demo" (
    set "PROGRAMA=demo.py"
    set "WEB=http://127.0.0.1:5051"
)

echo ==================================================
echo   NeoChat
echo   Abriendo %WEB% en el navegador
echo ==================================================
echo.
echo   NO CIERRES ESTA VENTANA mientras uses la web.
echo   Para parar el servidor: Ctrl+C
echo.

REM Abre el navegador 3 segundos despues, cuando el servidor ya escucha.
start "" /b cmd /c "timeout /t 3 >nul & start "" %WEB%"

"%PY%" %PROGRAMA%

echo.
echo El servidor se ha detenido.
pause
exit /b

:fallo
echo.
echo   No se pudieron instalar las librerias. Revisa tu conexion a internet y vuelve a abrir NeoChat.
pause
exit /b 1
