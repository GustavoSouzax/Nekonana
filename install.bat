@echo off
setlocal

cd /d "%~dp0"

where uv >nul 2>nul
if errorlevel 1 (
    echo [ERRO] uv nao foi encontrado no PATH.
    echo Instale o uv antes de continuar: https://docs.astral.sh/uv/
    pause
    exit /b 1
)

echo Criando ambiente virtual...
uv venv --python 3.12
if errorlevel 1 (
    echo [ERRO] Nao foi possivel criar o ambiente virtual.
    pause
    exit /b 1
)

echo Instalando dependencias...
uv pip install -r requirements.txt
if errorlevel 1 (
    echo [ERRO] Nao foi possivel instalar as dependencias.
    pause
    exit /b 1
)

if not exist ".env" (
    copy "example.env" ".env" >nul
    echo Arquivo .env criado a partir de example.env.
    echo Preencha DISCORD_TOKEN e demais variaveis antes de executar o bot.
) else (
    echo Arquivo .env ja existe. Mantendo configuracao atual.
)

echo.
echo Instalacao concluida.
pause
