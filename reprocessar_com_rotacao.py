"""Script para reprocessar arquivo com detecção de rotação."""
import os
import sys
from pathlib import Path
from ocr_processor import OCRProcessor

# Adicionar Tesseract ao PATH
tesseract_path = r"C:\Program Files\Tesseract-OCR"
if tesseract_path not in os.environ.get("PATH", ""):
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + tesseract_path

# Nome do arquivo
arquivo = "rial imoveis.pdf"

# Verificar se existe em processed
arquivo_path = Path("processed") / arquivo
if not arquivo_path.exists():
    arquivo_path = Path("input") / arquivo

if not arquivo_path.exists():
    print(f"[ERRO] Arquivo nao encontrado: {arquivo}")
    sys.exit(1)

print(f"Reprocessando: {arquivo_path.name}")
print("Com opcoes de rotacao automatica e correcao de inclinacao")
print()

# Copiar para input
input_path = Path("input") / arquivo_path.name
if input_path.exists():
    input_path.unlink()  # Remover se existir
arquivo_path.copy(input_path)

# Processar
processor = OCRProcessor()
result = processor.process_file(input_path)

if result:
    print()
    print("[OK] Arquivo reprocessado com sucesso!")
    print(f"Resultado: output/{arquivo_path.stem}_ocr.pdf")
    print()
    print("O arquivo agora deve ter:")
    print("- Rotacao automatica de paginas horizontais")
    print("- Correcao de inclinacao")
    print("- OCR aplicado corretamente")
else:
    print()
    print("[ERRO] Falha no reprocessamento")
    print("Verifique os logs em logs/ocr_processor.log")

