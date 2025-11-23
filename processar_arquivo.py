"""Script temporário para processar um arquivo PDF."""
import os
import sys
from ocr_processor import OCRProcessor
from pathlib import Path

# Adicionar Tesseract ao PATH se não estiver
tesseract_path = r"C:\Program Files\Tesseract-OCR"
if tesseract_path not in os.environ.get("PATH", ""):
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + tesseract_path

processor = OCRProcessor()
file_path = Path('input/20250520172655354.pdf')

if not file_path.exists():
    print(f'[ERRO] Arquivo nao encontrado: {file_path}')
    sys.exit(1)

print(f'Processando: {file_path.name}')
print(f'Tamanho: {file_path.stat().st_size / 1024:.2f} KB')
result = processor.process_file(file_path)

if result:
    print('[OK] Processamento concluido com sucesso!')
    print('Verifique a pasta output/ para o arquivo processado.')
else:
    print('[ERRO] Falha no processamento.')
    print('Verifique os logs em logs/ocr_processor.log')

