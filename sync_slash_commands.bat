@echo off
setlocal

cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [ERRO] Ambiente virtual nao encontrado.
    echo Execute install.bat primeiro.
    pause
    exit /b 1
)

if not exist ".env" (
    echo [ERRO] Arquivo .env nao encontrado.
    echo Execute install.bat e preencha o .env antes de sincronizar slash commands.
    pause
    exit /b 1
)

".venv\Scripts\python.exe" sync_slash_commands.py
if errorlevel 1 (
    echo.
    echo [ERRO] A sincronizacao de slash commands falhou.
    pause
    exit /b 1
)

echo.
echo Sincronizacao de slash commands concluida.
pause
