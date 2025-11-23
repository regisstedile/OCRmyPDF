@echo off
echo ========================================
echo Enviando Projeto para GitHub (SSH)
echo ========================================
echo.

REM Verificar se Git está instalado
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Git nao esta instalado!
    echo.
    echo Instale Git em: https://git-scm.com/download/win
    echo.
    pause
    exit /b 1
)

echo [OK] Git encontrado!
echo.

REM Verificar se já é um repositório Git
if not exist .git (
    echo Inicializando repositorio Git...
    git init
    if %errorlevel% neq 0 (
        echo [ERRO] Falha ao inicializar repositorio
        pause
        exit /b 1
    )
)

echo Adicionando arquivos...
git add .
if %errorlevel% neq 0 (
    echo [ERRO] Falha ao adicionar arquivos
    pause
    exit /b 1
)

echo Fazendo commit...
git commit -m "Projeto OCRmyPDF - Sistema automatico de OCR para PDFs"
if %errorlevel% neq 0 (
    echo [AVISO] Nenhuma mudanca para commitar (ou ja foi commitado)
)

echo Configurando branch main...
git branch -M main
if %errorlevel% neq 0 (
    echo [AVISO] Branch ja configurado
)

echo Verificando remote...
git remote get-url origin >nul 2>&1
if %errorlevel% neq 0 (
    echo Adicionando remote origin (SSH)...
    git remote add origin git@github.com:regisstedile/ocr.git
    if %errorlevel% neq 0 (
        echo [ERRO] Falha ao adicionar remote
        pause
        exit /b 1
    )
) else (
    echo Atualizando remote para SSH...
    git remote set-url origin git@github.com:regisstedile/ocr.git
    if %errorlevel% neq 0 (
        echo [ERRO] Falha ao atualizar remote
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo Testando conexao SSH com GitHub...
echo ========================================
echo.
ssh -T git@github.com
if %errorlevel% neq 0 (
    echo.
    echo [AVISO] Conexao SSH pode nao estar configurada
    echo.
    echo Certifique-se de que:
    echo 1. Adicionou a chave SSH no GitHub
    echo 2. URL: https://github.com/settings/keys
    echo.
    pause
)

echo.
echo ========================================
echo Enviando para GitHub...
echo ========================================
echo.

git push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo ========================================
    echo [SUCESSO] Projeto enviado para GitHub!
    echo ========================================
    echo.
    echo Repositorio: https://github.com/regisstedile/ocr
    echo.
) else (
    echo.
    echo [ERRO] Falha ao enviar para GitHub
    echo.
    echo Possiveis causas:
    echo - Chave SSH nao adicionada no GitHub
    echo - Repositorio nao existe no GitHub
    echo - Problema de autenticacao SSH
    echo.
    echo Adicione a chave SSH em: https://github.com/settings/keys
    echo.
)

pause

