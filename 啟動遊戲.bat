@echo off
chcp 65001 >nul
cd /d "%~dp0"

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY where python >nul 2>nul && set "PY=python"
if not defined PY (
    echo [!] This computer has no Python. Please install Python first.
    pause
    exit /b
)

%PY% -c "import pandas" >nul 2>nul
if errorlevel 1 (
    echo [*] pandas not found, installing... please wait
    %PY% -m pip install --user pandas
)

%PY% main.py
echo.
pause
