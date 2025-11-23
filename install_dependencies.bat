@echo off
echo ========================================
echo Instalacao de Dependencias - OCRmyPDF
echo ========================================
echo.

REM Verificar Python
python --version
if errorlevel 1 (
    echo ERRO: Python nao encontrado!
    echo Instale Python de https://www.python.org
    pause
    exit /b 1
)

echo.
echo Python encontrado!
echo.

REM Atualizar pip
echo Atualizando pip...
python -m pip install --upgrade pip

echo.
echo Instalando dependencias basicas...
python -m pip install PyMuPDF Pillow watchdog

echo.
echo Tentando instalar PaddleOCR...
python -m pip install paddleocr

echo.
echo Tentando instalar PaddlePaddle...
python -m pip install paddlepaddle 2>nul
if errorlevel 1 (
    echo.
    echo AVISO: PaddlePaddle nao foi instalado.
    echo Isso pode acontecer se voce tem Python 3.12+.
    echo PaddlePaddle suporta ate Python 3.11.
    echo.
    echo Instalando OCRmyPDF como alternativa...
    python -m pip install ocrmypdf
    echo.
    echo IMPORTANTE: O sistema usara OCRmyPDF como motor principal.
    echo Para usar PaddleOCR, voce precisa de Python 3.11 ou anterior.
) else (
    echo PaddlePaddle instalado com sucesso!
)

echo.
echo ========================================
echo Instalacao concluida!
echo ========================================
echo.
echo Execute: python test_installation.py
echo.
pause

