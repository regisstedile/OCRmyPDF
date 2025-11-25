"""
Script interativo para configurar pastas de input/output.
"""
import sys
from pathlib import Path
import re

# Carregar config atual
try:
    from config import INPUT_OUTPUT_PAIRS, BASE_DIR
except ImportError:
    print("[ERRO] Não foi possível importar config.py")
    sys.exit(1)


def listar_pastas():
    """Lista todas as pastas configuradas."""
    print("\n" + "="*50)
    print("    PASTAS CONFIGURADAS")
    print("="*50 + "\n")
    
    if not INPUT_OUTPUT_PAIRS:
        print("Nenhuma pasta configurada.\n")
        return
    
    for i, pair in enumerate(INPUT_OUTPUT_PAIRS, 1):
        input_path = Path(pair['input'])
        output_path = Path(pair['output'])
        input_exists = "✓" if input_path.exists() else "✗"
        output_exists = "✓" if output_path.exists() else "✗"
        
        print(f"[{i}] {input_exists} Input:  {input_path}")
        print(f"    {output_exists} Output: {output_path}\n")


def adicionar_pasta():
    """Adiciona uma nova pasta."""
    print("\n" + "="*50)
    print("    ADICIONAR NOVA PASTA")
    print("="*50 + "\n")
    
    print("Opções:")
    print("[1] Pasta relativa ao projeto (ex: input2, output2)")
    print("[2] Pasta absoluta (ex: C:\\MinhasPastas\\Input)")
    print()
    
    tipo = input("Escolha o tipo [1 ou 2]: ").strip()
    
    if tipo == "1":
        input_folder = input("Nome da pasta INPUT (ex: input2): ").strip()
        output_folder = input("Nome da pasta OUTPUT (ex: output2): ").strip()
        
        if not input_folder or not output_folder:
            print("\n[ERRO] Campos não podem estar vazios!")
            return
        
        input_path = BASE_DIR / input_folder
        output_path = BASE_DIR / output_folder
        
        # Adicionar ao config.py
        config_file = Path('config.py')
        content = config_file.read_text(encoding='utf-8')
        
        # Encontrar onde adicionar
        pattern = r"(\s+)(# Adicione mais pastas aqui:)"
        match = re.search(pattern, content)
        
        if match:
            indent = match.group(1)
            new_entry = f"""{indent}{{
{indent}    'input': BASE_DIR / '{input_folder}',
{indent}    'output': BASE_DIR / '{output_folder}',
{indent}}},
{indent}# Adicione mais pastas aqui:"""
            content = content.replace(match.group(0), new_entry)
            config_file.write_text(content, encoding='utf-8')
            
            # Criar as pastas
            input_path.mkdir(parents=True, exist_ok=True)
            output_path.mkdir(parents=True, exist_ok=True)
            
            print(f"\n[OK] Pasta adicionada: {input_path} -> {output_path}")
            print("[INFO] Reinicie o watchdog para aplicar as mudanças.\n")
        else:
            print("\n[ERRO] Não foi possível encontrar o local para adicionar a pasta")
    
    elif tipo == "2":
        input_path_str = input("Caminho completo da pasta INPUT: ").strip()
        output_path_str = input("Caminho completo da pasta OUTPUT: ").strip()
        
        if not input_path_str or not output_path_str:
            print("\n[ERRO] Campos não podem estar vazios!")
            return
        
        input_path = Path(input_path_str)
        output_path = Path(output_path_str)
        
        # Adicionar ao config.py
        config_file = Path('config.py')
        content = config_file.read_text(encoding='utf-8')
        
        # Encontrar onde adicionar
        pattern = r"(\s+)(# Adicione mais pastas aqui:)"
        match = re.search(pattern, content)
        
        if match:
            indent = match.group(1)
            # Escapar barras invertidas para Python
            input_escaped = str(input_path).replace('\\', '\\\\')
            output_escaped = str(output_path).replace('\\', '\\\\')
            
            new_entry = f"""{indent}{{
{indent}    'input': Path(r'{input_escaped}'),
{indent}    'output': Path(r'{output_escaped}'),
{indent}}},
{indent}# Adicione mais pastas aqui:"""
            content = content.replace(match.group(0), new_entry)
            config_file.write_text(content, encoding='utf-8')
            
            # Criar as pastas
            input_path.mkdir(parents=True, exist_ok=True)
            output_path.mkdir(parents=True, exist_ok=True)
            
            print(f"\n[OK] Pasta adicionada: {input_path} -> {output_path}")
            print("[INFO] Reinicie o watchdog para aplicar as mudanças.\n")
        else:
            print("\n[ERRO] Não foi possível encontrar o local para adicionar a pasta")
    else:
        print("\n[ERRO] Opção inválida!")


def remover_pasta():
    """Remove uma pasta da configuração."""
    print("\n" + "="*50)
    print("    REMOVER PASTA")
    print("="*50 + "\n")
    
    if not INPUT_OUTPUT_PAIRS:
        print("Nenhuma pasta configurada para remover.\n")
        return
    
    listar_pastas()
    
    try:
        numero = int(input("Número da pasta para remover (ou 0 para cancelar): ").strip())
        
        if numero == 0:
            return
        
        if numero < 1 or numero > len(INPUT_OUTPUT_PAIRS):
            print(f"\n[ERRO] Número inválido. Use 1 a {len(INPUT_OUTPUT_PAIRS)}")
            return
        
        # Carregar config.py
        config_file = Path('config.py')
        content = config_file.read_text(encoding='utf-8')
        
        # Encontrar a entrada correspondente
        pair = INPUT_OUTPUT_PAIRS[numero - 1]
        input_str = str(pair['input'])
        output_str = str(pair['output'])
        
        # Procurar pelo padrão da entrada (pode ser BASE_DIR / 'nome' ou Path('caminho'))
        # Primeiro tentar com BASE_DIR
        pattern1 = rf"(\s+)\{{\s*'input':\s*BASE_DIR\s*/\s*'[^']+',\s*'output':\s*BASE_DIR\s*/\s*'[^']+',\s*\}},"
        matches1 = list(re.finditer(pattern1, content, re.MULTILINE))
        
        # Tentar com Path
        pattern2 = rf"(\s+)\{{\s*'input':\s*Path\([^)]+\),\s*'output':\s*Path\([^)]+\),\s*\}},"
        matches2 = list(re.finditer(pattern2, content, re.MULTILINE))
        
        # Combinar matches
        all_matches = sorted(matches1 + matches2, key=lambda m: m.start())
        
        if numero - 1 < len(all_matches):
            match = all_matches[numero - 1]
            # Remover a entrada (incluindo quebra de linha antes se houver)
            start = match.start()
            # Procurar quebra de linha antes
            while start > 0 and content[start-1] in ' \t':
                start -= 1
            if start > 0 and content[start-1] == '\n':
                start -= 1
            
            content = content[:start] + content[match.end():]
            config_file.write_text(content, encoding='utf-8')
            
            print(f"\n[OK] Pasta removida: {input_str}")
            print("[INFO] Reinicie o watchdog para aplicar as mudanças.\n")
        else:
            print("\n[ERRO] Não foi possível encontrar a pasta no arquivo")
    
    except ValueError:
        print("\n[ERRO] Número inválido!")
    except Exception as e:
        print(f"\n[ERRO] {e}")


def testar_configuracao():
    """Testa se todas as pastas estão configuradas corretamente."""
    print("\n" + "="*50)
    print("    TESTAR CONFIGURAÇÃO")
    print("="*50 + "\n")
    
    errors = []
    
    for i, pair in enumerate(INPUT_OUTPUT_PAIRS, 1):
        input_path = Path(pair['input'])
        output_path = Path(pair['output'])
        
        if not input_path.exists():
            errors.append(f"[{i}] Input não existe: {input_path}")
        else:
            print(f"[{i}] ✓ Input: {input_path}")
        
        if not output_path.exists():
            errors.append(f"[{i}] Output não existe: {output_path}")
        else:
            print(f"    ✓ Output: {output_path}")
    
    if errors:
        print("\n" + "\n".join(errors))
    else:
        print("\n[OK] Todas as pastas estão configuradas corretamente!")
    
    print()


def main():
    """Menu principal."""
    while True:
        print("\n" + "="*50)
        print("    CONFIGURAR PASTAS INPUT/OUTPUT")
        print("="*50)
        print()
        print("[1] Listar pastas configuradas")
        print("[2] Adicionar nova pasta")
        print("[3] Remover pasta")
        print("[4] Editar config.py manualmente")
        print("[5] Testar configuração")
        print("[0] Sair")
        print()
        
        opcao = input("Escolha uma opção: ").strip()
        
        if opcao == "1":
            listar_pastas()
            input("\nPressione Enter para continuar...")
        elif opcao == "2":
            adicionar_pasta()
            input("\nPressione Enter para continuar...")
        elif opcao == "3":
            remover_pasta()
            input("\nPressione Enter para continuar...")
        elif opcao == "4":
            import os
            config_file = Path('config.py')
            if sys.platform == 'win32':
                os.system(f'notepad {config_file}')
            else:
                os.system(f'nano {config_file}')
            print("\n[INFO] Se você editou o arquivo, reinicie o watchdog para aplicar as mudanças.")
            input("\nPressione Enter para continuar...")
        elif opcao == "5":
            testar_configuracao()
            input("\nPressione Enter para continuar...")
        elif opcao == "0":
            print("\nAté logo!")
            break
        else:
            print("\n[ERRO] Opção inválida!")
            input("\nPressione Enter para continuar...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nAté logo!")
        sys.exit(0)
