@echo off
title OCR Watchdog - Monitoramento Automatico
color 0A

echo ========================================
echo    OCR WATCHDOG - Monitoramento Automatico
echo ========================================
echo.

REM Adicionar Tesseract ao PATH
set "PATH=%PATH%;C:\Program Files\Tesseract-OCR"

REM Verificar se ja esta rodando
tasklist /FI "IMAGENAME eq python.exe" 2>NUL | find /I "python.exe" >NUL
if %ERRORLEVEL% == 0 (
    echo [AVISO] Processos Python encontrados!
    echo.
    echo Deseja parar os processos existentes? (S/N)
    set /p resposta=
    if /I "%resposta%"=="S" (
        taskkill /F /IM python.exe >NUL 2>&1
        timeout /t 2 /nobreak >NUL
        echo Processos parados.
    ) else (
        echo Mantendo processos existentes.
        echo.
        echo Para verificar se o watchdog esta rodando, execute:
        echo   verificar_watchdog.ps1
        pause
        exit /b 0
    )
)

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
echo   - Execute: verificar_watchdog.ps1
echo   - Ou veja os logs: logs\ocr_processor.log
echo.
echo Pressione Ctrl+C para parar o watchdog.
echo.

REM Mudar para o diretorio do script
cd /d "%~dp0"

REM Adicionar Tesseract ao PATH
set "PATH=%PATH%;C:\Program Files\Tesseract-OCR"

python ocr_watcher.py

pause
