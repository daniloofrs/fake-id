@echo off
chcp 65001 >nul
title Fake ID - McLovin no Multiverso 8-Bit

:: Garante que o script rode a partir da pasta onde está localizado
cd /d "%~dp0"

echo ============================================================
echo        FAKE ID: McLovin no Multiverso 8-Bit
echo ============================================================
echo.

:: 1. Detecta o executável do Python disponível na máquina
set "PYTHON_CMD="
where python >nul 2>&1
if %errorlevel% equ 0 (
    set "PYTHON_CMD=python"
) else (
    where py >nul 2>&1
    if %errorlevel% equ 0 (
        set "PYTHON_CMD=py"
    )
)

:: Se o Python não foi encontrado
if "%PYTHON_CMD%"=="" (
    echo [ERRO] O Python não foi encontrado neste notebook!
    echo.
    echo Para jogar, instale o Python (3.11 ou 3.12 recomendado):
    echo 1. Baixe em: https://www.python.org/downloads/
    echo 2. IMPORTANTE: No instalador, marque a caixa:
    echo    "[X] Add python.exe to PATH"
    echo.
    echo Pressione qualquer tecla para abrir a página de download do Python...
    pause >nul
    start https://www.python.org/downloads/
    exit /b 1
)

:: 2. Configura o ambiente virtual (.venv) na 1ª execução
set "VENV_DIR=.venv"
set "PY_EXEC=%VENV_DIR%\Scripts\python.exe"

if not exist "%PY_EXEC%" (
    echo [1/2] Primeira execução detectada!
    echo       Criando ambiente virtual isolado (.venv)...
    "%PYTHON_CMD%" -m venv "%VENV_DIR%" >nul 2>&1
    if not exist "%PY_EXEC%" (
        echo [AVISO] Não foi possível criar .venv. Usando o Python do sistema...
        set "PY_EXEC=%PYTHON_CMD%"
    )
)

:: 3. Verifica se as dependências (pygame-ce) já estão instaladas
"%PY_EXEC%" -c "import pygame" >nul 2>&1
if %errorlevel% neq 0 (
    echo [2/2] Instalando bibliotecas do jogo (apenas desta vez, aguarde)...
    "%PY_EXEC%" -m pip install -q --disable-pip-version-check -r requirements.txt
    if %errorlevel% neq 0 (
        echo [AVISO] Tentando instalar pygame-ce diretamente...
        "%PY_EXEC%" -m pip install -q pygame-ce
    )
)

:: 4. Inicia o jogo
cls
echo ============================================================
echo        FAKE ID: McLovin no Multiverso 8-Bit
echo                  Iniciando o jogo...
echo ============================================================
echo.

"%PY_EXEC%" main.py

:: 5. Se o jogo fechar com erro, não fecha a janela de imediato
if %errorlevel% neq 0 (
    echo.
    echo ============================================================
    echo [AVISO] O jogo foi encerrado.
    echo Se ocorreu algum erro acima, envie para a equipe de dev!
    echo ============================================================
    echo Pressione qualquer tecla para fechar esta janela...
    pause >nul
)
