@echo off
title Configurar Pastas de Input/Output
color 0B

REM Mudar para o diretorio do script
cd /d "%~dp0"

echo ========================================
echo    CONFIGURAR PASTAS INPUT/OUTPUT
echo ========================================
echo.

REM Verificar Python
py -3.11 --version >NUL 2>&1
if %ERRORLEVEL% NEQ 0 (
    set "PYTHON_CMD=python"
) else (
    set "PYTHON_CMD=py -3.11"
)

REM Executar script Python interativo
%PYTHON_CMD% configurar_pastas.py

if %ERRORLEVEL% NEQ 0 (
    echo.
    echo [ERRO] O script terminou com erro!
    echo.
    pause
)

exit /b 0

:listar
echo.
echo ========================================
echo    PASTAS CONFIGURADAS
echo ========================================
echo.
%PYTHON_CMD% -c "from config import INPUT_OUTPUT_PAIRS; import sys; [print(f'[{i+1}] Input: {p[\"input\"]}\n    Output: {p[\"output\"]}\n') for i, p in enumerate(INPUT_OUTPUT_PAIRS)]"
echo.
pause
goto menu

:adicionar
echo.
echo ========================================
echo    ADICIONAR NOVA PASTA
echo ========================================
echo.
echo Opcoes:
echo [1] Pasta relativa ao projeto (ex: input2, output2)
echo [2] Pasta absoluta (ex: C:\MinhasPastas\Input)
echo.
set /p "tipo=Escolha o tipo [1 ou 2]: "

if "%tipo%"=="1" goto relativa
if "%tipo%"=="2" goto absoluta
goto adicionar

:relativa
echo.
set /p "input_folder=Nome da pasta INPUT (ex: input2): "
set /p "output_folder=Nome da pasta OUTPUT (ex: output2): "

if "%input_folder%"=="" goto erro_vazio
if "%output_folder%"=="" goto erro_vazio

REM Criar script Python temporário para adicionar pasta
echo import sys > temp_add_folder.py
echo from pathlib import Path >> temp_add_folder.py
echo import re >> temp_add_folder.py
echo. >> temp_add_folder.py
echo config_file = Path('config.py') >> temp_add_folder.py
echo content = config_file.read_text(encoding='utf-8') >> temp_add_folder.py
echo. >> temp_add_folder.py
echo # Encontrar onde adicionar a nova pasta >> temp_add_folder.py
echo pattern = r"(\s+)(# Adicione mais pastas aqui:)" >> temp_add_folder.py
echo match = re.search(pattern, content) >> temp_add_folder.py
echo. >> temp_add_folder.py
echo if match: >> temp_add_folder.py
echo     indent = match.group(1) >> temp_add_folder.py
echo     new_entry = f"{indent}{{\n{indent}    'input': BASE_DIR / '{input_folder}',\n{indent}    'output': BASE_DIR / '{output_folder}',\n{indent}}},\n{indent}# Adicione mais pastas aqui:" >> temp_add_folder.py
echo     content = content.replace(match.group(0), new_entry) >> temp_add_folder.py
echo     config_file.write_text(content, encoding='utf-8') >> temp_add_folder.py
echo     print(f"Pasta adicionada: {input_folder} -^> {output_folder}") >> temp_add_folder.py
echo else: >> temp_add_folder.py
echo     print("Erro: Nao foi possivel encontrar o local para adicionar a pasta") >> temp_add_folder.py
echo     sys.exit(1) >> temp_add_folder.py

%PYTHON_CMD% temp_add_folder.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERRO] Falha ao adicionar pasta!
    del temp_add_folder.py 2>nul
    pause
    goto menu
)

del temp_add_folder.py 2>nul

REM Criar as pastas
if not exist "%input_folder%" mkdir "%input_folder%"
if not exist "%output_folder%" mkdir "%output_folder%"

echo.
echo [OK] Pasta adicionada e criada com sucesso!
echo.
pause
goto menu

:absoluta
echo.
set /p "input_path=Caminho completo da pasta INPUT: "
set /p "output_path=Caminho completo da pasta OUTPUT: "

if "%input_path%"=="" goto erro_vazio
if "%output_path%"=="" goto erro_vazio

REM Criar script Python temporário para adicionar pasta absoluta
echo import sys > temp_add_folder.py
echo from pathlib import Path >> temp_add_folder.py
echo import re >> temp_add_folder.py
echo. >> temp_add_folder.py
echo config_file = Path('config.py') >> temp_add_folder.py
echo content = config_file.read_text(encoding='utf-8') >> temp_add_folder.py
echo. >> temp_add_folder.py
echo # Encontrar onde adicionar a nova pasta >> temp_add_folder.py
echo pattern = r"(\s+)(# Adicione mais pastas aqui:)" >> temp_add_folder.py
echo match = re.search(pattern, content) >> temp_add_folder.py
echo. >> temp_add_folder.py
echo if match: >> temp_add_folder.py
echo     indent = match.group(1) >> temp_add_folder.py
echo     input_escaped = r'%input_path%'.replace('\', '/') >> temp_add_folder.py
echo     output_escaped = r'%output_path%'.replace('\', '/') >> temp_add_folder.py
echo     new_entry = f"{indent}{{\n{indent}    'input': Path(r'{input_escaped}'),\n{indent}    'output': Path(r'{output_escaped}'),\n{indent}}},\n{indent}# Adicione mais pastas aqui:" >> temp_add_folder.py
echo     content = content.replace(match.group(0), new_entry) >> temp_add_folder.py
echo     config_file.write_text(content, encoding='utf-8') >> temp_add_folder.py
echo     print(f"Pasta adicionada: {input_escaped} -^> {output_escaped}") >> temp_add_folder.py
echo else: >> temp_add_folder.py
echo     print("Erro: Nao foi possivel encontrar o local para adicionar a pasta") >> temp_add_folder.py
echo     sys.exit(1) >> temp_add_folder.py

%PYTHON_CMD% temp_add_folder.py
if %ERRORLEVEL% NEQ 0 (
    echo [ERRO] Falha ao adicionar pasta!
    del temp_add_folder.py 2>nul
    pause
    goto menu
)

del temp_add_folder.py 2>nul

REM Criar as pastas
if not exist "%input_path%" mkdir "%input_path%"
if not exist "%output_path%" mkdir "%output_path%"

echo.
echo [OK] Pasta adicionada e criada com sucesso!
echo.
pause
goto menu

:remover
echo.
echo ========================================
echo    REMOVER PASTA
echo ========================================
echo.
%PYTHON_CMD% -c "from config import INPUT_OUTPUT_PAIRS; import sys; [print(f'[{i+1}] Input: {p[\"input\"]}') for i, p in enumerate(INPUT_OUTPUT_PAIRS)]"
echo.
set /p "numero=Numero da pasta para remover (ou 0 para cancelar): "

if "%numero%"=="0" goto menu
if "%numero%"=="" goto remover

REM Criar script Python para remover pasta
echo import sys > temp_remove_folder.py
echo from pathlib import Path >> temp_remove_folder.py
echo import re >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo from config import INPUT_OUTPUT_PAIRS >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo try: >> temp_remove_folder.py
echo     idx = int(sys.argv[1]) - 1 >> temp_remove_folder.py
echo     if idx ^< 0 or idx ^>= len(INPUT_OUTPUT_PAIRS): >> temp_remove_folder.py
echo         print(f"Erro: Numero invalido. Use 1 a {len(INPUT_OUTPUT_PAIRS)}") >> temp_remove_folder.py
echo         sys.exit(1) >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo     config_file = Path('config.py') >> temp_remove_folder.py
echo     content = config_file.read_text(encoding='utf-8') >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo     # Encontrar e remover a entrada >> temp_remove_folder.py
echo     pair = INPUT_OUTPUT_PAIRS[idx] >> temp_remove_folder.py
echo     input_str = str(pair['input']) >> temp_remove_folder.py
echo     output_str = str(pair['output']) >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo     # Procurar pelo padrão da entrada >> temp_remove_folder.py
echo     pattern = rf"(\s+)\{{\s*'input':\s*(BASE_DIR\s*/\s*'[^']+'|Path\([^)]+\)),\s*'output':\s*(BASE_DIR\s*/\s*'[^']+'|Path\([^)]+\)),\s*\}}," >> temp_remove_folder.py
echo     matches = list(re.finditer(pattern, content, re.MULTILINE)) >> temp_remove_folder.py
echo. >> temp_remove_folder.py
echo     if idx ^< len(matches): >> temp_remove_folder.py
echo         match = matches[idx] >> temp_remove_folder.py
echo         content = content[:match.start()] + content[match.end():] >> temp_remove_folder.py
echo         config_file.write_text(content, encoding='utf-8') >> temp_remove_folder.py
echo         print(f"Pasta removida: {input_str}") >> temp_remove_folder.py
echo     else: >> temp_remove_folder.py
echo         print("Erro: Nao foi possivel encontrar a pasta no arquivo") >> temp_remove_folder.py
echo         sys.exit(1) >> temp_remove_folder.py
echo except Exception as e: >> temp_remove_folder.py
echo     print(f"Erro: {e}") >> temp_remove_folder.py
echo     sys.exit(1) >> temp_remove_folder.py

%PYTHON_CMD% temp_remove_folder.py %numero%
if %ERRORLEVEL% NEQ 0 (
    echo [ERRO] Falha ao remover pasta!
    del temp_remove_folder.py 2>nul
    pause
    goto menu
)

del temp_remove_folder.py 2>nul
echo.
echo [OK] Pasta removida com sucesso!
echo.
pause
goto menu

:editar
echo.
echo Abrindo config.py no editor...
echo.
notepad config.py
echo.
echo [INFO] Se voce editou o arquivo, reinicie o watchdog para aplicar as mudancas.
echo.
pause
goto menu

:testar
echo.
echo ========================================
echo    TESTAR CONFIGURACAO
echo ========================================
echo.
%PYTHON_CMD% -c "from config import INPUT_OUTPUT_PAIRS; from pathlib import Path; print('Testando configuração...\n'); errors = []; [errors.append(f'[ERRO] Pasta input não existe: {p[\"input\"]}') if not Path(p['input']).exists() else None for p in INPUT_OUTPUT_PAIRS]; [errors.append(f'[ERRO] Pasta output não existe: {p[\"output\"]}') if not Path(p['output']).exists() else None for p in INPUT_OUTPUT_PAIRS]; print('\n'.join(errors) if errors else '[OK] Todas as pastas estão configuradas corretamente!'); [print(f'[OK] {p[\"input\"]} -> {p[\"output\"]}') for p in INPUT_OUTPUT_PAIRS]"
echo.
pause
goto menu

:erro_vazio
echo.
echo [ERRO] Campos nao podem estar vazios!
echo.
pause
goto menu

:menu
cls
goto :eof

:fim
echo.
echo Ate logo!
timeout /t 2 >nul
exit /b 0
