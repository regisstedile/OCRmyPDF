"""
Script de teste para verificar se todas as dependências estão instaladas corretamente.
"""
import sys
from pathlib import Path

def test_imports():
    """Testa se todas as dependências podem ser importadas."""
    print("Verificando dependencias...\n")
    
    errors = []
    warnings = []
    
    # Teste PaddleOCR
    try:
        from paddleocr import PaddleOCR
        print("[OK] PaddleOCR importado com sucesso")
    except ImportError:
        warnings.append("PaddleOCR nao encontrado (opcional - requer compilacao C++)")
        print("[AVISO] PaddleOCR nao encontrado (opcional)")
    
    # Teste PyMuPDF
    try:
        import fitz
        print("[OK] PyMuPDF importado com sucesso")
    except ImportError:
        errors.append("PyMuPDF nao encontrado. Instale com: python -m pip install PyMuPDF")
        print("[ERRO] PyMuPDF nao encontrado")
    
    # Teste Pillow
    try:
        from PIL import Image
        print("[OK] Pillow importado com sucesso")
    except ImportError:
        errors.append("Pillow nao encontrado. Instale com: python -m pip install Pillow")
        print("[ERRO] Pillow nao encontrado")
    
    # Teste Watchdog
    try:
        from watchdog.observers import Observer
        print("[OK] Watchdog importado com sucesso")
    except ImportError:
        errors.append("Watchdog nao encontrado. Instale com: python -m pip install watchdog")
        print("[ERRO] Watchdog nao encontrado")
    
    # Teste OCRmyPDF (motor principal se PaddleOCR nao disponivel)
    try:
        import ocrmypdf
        print("[OK] OCRmyPDF importado com sucesso")
        # Tentar verificar versao via comando (opcional)
        try:
            import subprocess
            result = subprocess.run(['ocrmypdf', '--version'], 
                                  capture_output=True, 
                                  text=True,
                                  timeout=5)
            if result.returncode == 0:
                print(f"     Versao: {result.stdout.strip()}")
        except:
            pass  # Comando nao disponivel, mas modulo esta instalado
    except ImportError:
        errors.append("OCRmyPDF nao encontrado. Instale com: python -m pip install ocrmypdf")
        print("[ERRO] OCRmyPDF nao encontrado")
    except Exception as e:
        warnings.append(f"Erro ao verificar OCRmyPDF: {e}")
        print(f"[AVISO] Erro ao verificar OCRmyPDF: {e}")
    
    # Teste inicialização PaddleOCR (opcional)
    if 'paddleocr' in str([x for x in dir() if 'paddle' in x.lower()]):
        print("\nTestando inicializacao do PaddleOCR...")
        try:
            from paddleocr import PaddleOCR
            ocr = PaddleOCR(use_angle_cls=True, lang='portuguese', show_log=False)
            print("[OK] PaddleOCR inicializado com sucesso")
            print("     (Na primeira vez, os modelos serao baixados)")
        except Exception as e:
            warnings.append(f"Erro ao inicializar PaddleOCR: {e}")
            print(f"[AVISO] Erro ao inicializar PaddleOCR: {e}")
    
    # Resumo
    print("\n" + "="*50)
    if errors:
        print("[ERRO] ERROS ENCONTRADOS:")
        for error in errors:
            print(f"   - {error}")
        print("\n[AVISO] Instale as dependencias faltantes antes de usar o sistema.")
        return False
    else:
        print("[OK] Todas as dependencias principais estao instaladas!")
        if warnings:
            print("\n[AVISO] AVISOS:")
            for warning in warnings:
                print(f"   - {warning}")
        return True

def test_folders():
    """Testa se as pastas necessárias existem."""
    print("\nVerificando estrutura de pastas...\n")
    
    from config import FOLDERS
    
    all_ok = True
    for name, path in FOLDERS.items():
        if path.exists():
            print(f"[OK] {name}: {path}")
        else:
            print(f"[ERRO] {name}: {path} (nao existe)")
            all_ok = False
    
    return all_ok

if __name__ == '__main__':
    print("="*50)
    print("TESTE DE INSTALAÇÃO - OCRmyPDF")
    print("="*50)
    
    imports_ok = test_imports()
    folders_ok = test_folders()
    
    print("\n" + "="*50)
    if imports_ok and folders_ok:
        print("[OK] Sistema pronto para uso!")
        print("\nPara iniciar o monitoramento, execute:")
        print("   python ocr_watcher.py")
    else:
        print("[ERRO] Corrija os erros acima antes de usar o sistema.")
        sys.exit(1)

