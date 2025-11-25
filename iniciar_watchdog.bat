@echo off
title OCR Watchdog - Monitoramento Automatico
color 0A

REM Mudar para o diretorio do script PRIMEIRO
cd /d "%~dp0"

echo ========================================
echo    OCR WATCHDOG - Monitoramento Automatico
echo ========================================
echo.
echo Diretorio atual: %CD%
echo.

REM Verificar se Python 3.11 esta instalado (necessario para PaddleOCR)
echo Verificando Python 3.11...
py -3.11 --version >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
    echo [AVISO] Python 3.11 nao encontrado, tentando Python padrao...
    python --version >NUL 2>&1
    if %ERRORLEVEL% NEQ 0 (
        echo [ERRO] Python nao encontrado!
        echo.
        echo Por favor, instale o Python 3.11 e tente novamente.
        echo Python 3.11 e necessario para usar PaddleOCR.
        echo.
        echo Pressione qualquer tecla para sair...
        pause >nul
        exit /b 1
    )
    set "PYTHON_CMD=python"
) else (
    set "PYTHON_CMD=py -3.11"
    echo Python 3.11 encontrado! (PaddleOCR disponivel)
)
%PYTHON_CMD% --version
echo.

REM Adicionar Tesseract ao PATH
set "PATH=%PATH%;C:\Program Files\Tesseract-OCR"

REM Verificar se ja esta rodando (verificacao simplificada e rapida)
echo Verificando se o watchdog ja esta rodando...
set "WATCHDOG_RUNNING=0"

REM Parar processos Python existentes automaticamente (sem perguntar)
tasklist /FI "IMAGENAME eq python.exe" /FO LIST 2>nul | find /I "PID" >nul
if %ERRORLEVEL% == 0 (
    echo [INFO] Parando processos Python existentes...
    taskkill /F /IM python.exe >nul 2>&1
    ping 127.0.0.1 -n 3 >nul
    echo Processos parados.
    echo.
)

REM Parar pythonw.exe tambem se houver (apenas se nao foi parado acima)
tasklist /FI "IMAGENAME eq pythonw.exe" /FO LIST 2>nul | find /I "PID" >nul
if %ERRORLEVEL% == 0 (
    taskkill /F /IM pythonw.exe >nul 2>&1
    ping 127.0.0.1 -n 2 >nul
)

REM Verificar se o arquivo ocr_watcher.py existe
echo Verificando arquivo ocr_watcher.py...
if not exist "ocr_watcher.py" (
    echo [ERRO] Arquivo ocr_watcher.py nao encontrado!
    echo.
    echo Certifique-se de estar no diretorio correto do projeto.
    echo Diretorio atual: %CD%
    echo.
    echo Pressione qualquer tecla para sair...
    pause >nul
    exit /b 1
)
echo Arquivo encontrado!
echo.

echo.
echo Iniciando watchdog...
echo.
echo ========================================
echo IMPORTANTE: Mantenha esta janela aberta!
echo ========================================
echo.
echo O sistema vai monitorar a pasta input/ automaticamente.
echo Coloque PDFs na pasta e eles serao processados.
echo.
echo Para verificar se esta funcionando:
echo   - Veja os logs: logs\ocr_processor.log
echo.
echo Pressione Ctrl+C para parar o watchdog.
echo.
echo ========================================
echo.

REM Adicionar Tesseract ao PATH novamente (para garantir)
set "PATH=%PATH%;C:\Program Files\Tesseract-OCR"

REM Limpar cache do Python antes de executar
echo Limpando cache do Python...
if exist "__pycache__" (
    rmdir /s /q "__pycache__" 2>nul
)
for /d /r . %%d in (__pycache__) do @if exist "%%d" rmdir /s /q "%%d" 2>nul
del /q /s *.pyc 2>nul
echo Cache limpo.
echo.

REM Executar o script Python e capturar erros
%PYTHON_CMD% ocr_watcher.py
set "EXIT_CODE=%ERRORLEVEL%"

if %EXIT_CODE% NEQ 0 (
    echo.
    echo ========================================
    echo [ERRO] O script terminou com erro!
    echo Codigo de erro: %EXIT_CODE%
    echo ========================================
    echo.
    echo Verifique:
    echo   1. Se todas as dependencias estao instaladas
    echo   2. Se a pasta input/ existe
    echo   3. Os logs em: logs\ocr_processor.log
    echo.
    echo Pressione qualquer tecla para sair...
    pause >nul
) else (
    echo.
    echo Watchdog encerrado normalmente.
    echo Pressione qualquer tecla para sair...
    pause >nul
)

exit /b %EXIT_CODE%
