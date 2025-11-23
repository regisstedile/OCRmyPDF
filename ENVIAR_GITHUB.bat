@echo off
echo ========================================
echo Enviando Projeto para GitHub
echo ========================================
echo.

REM Verificar se Git está instalado
where git >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Git nao esta instalado!
    echo.
    echo Instale Git em: https://git-scm.com/download/win
    echo.
    echo Apos instalar, feche e reabra este terminal.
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
    echo Adicionando remote origin...
    git remote add origin https://github.com/regisstedile/ocr.git
    if %errorlevel% neq 0 (
        echo [ERRO] Falha ao adicionar remote
        pause
        exit /b 1
    )
) else (
    echo Remote ja configurado
)

echo.
echo ========================================
echo Enviando para GitHub...
echo ========================================
echo.
echo Se pedir autenticacao:
echo - Use seu usuario GitHub
echo - Use Personal Access Token como senha (NAO use senha normal)
echo - Criar token: https://github.com/settings/tokens
echo.
pause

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
    echo - Git nao configurado (user.name e user.email)
    echo - Problema de autenticacao
    echo - Repositorio nao existe no GitHub
    echo.
)

pause

