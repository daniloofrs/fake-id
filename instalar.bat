@echo off
chcp 65001 > nul
title Instalação Rápida - Fake ID

echo =====================================================================
echo                FAKE ID - INSTALAÇÃO DE DEPENDÊNCIAS
echo =====================================================================
echo.

where python >nul 2>nul
if %ERRORLEVEL% neq 0 (
    echo [ERRO] Python não foi localizado no PATH do sistema.
    echo Por favor, instale o Python 3.10+ em https://www.python.org
    echo e marque a opção 'Add Python to PATH'.
    pause
    exit /b 1
)

echo [1/3] Verificando versão do Python...
python --version

echo.
echo [2/3] Instalando / Atualizando dependências (pygame-ce)...
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

echo.
echo [3/3] Configurando arquivo de ambiente (.env)...
if not exist .env (
    copy .env.example .env > nul
    echo Arquivo .env criado a partir de .env.example!
) else (
    echo Arquivo .env existente preservado!
)

echo.
echo =====================================================================
echo    Instalação concluída com sucesso!
echo    Para iniciar o jogo, execute: python main.py
echo =====================================================================
echo.
pause
