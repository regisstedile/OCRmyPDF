"""Script para testar o watchdog rapidamente."""
import time
import os
from pathlib import Path
from ocr_watcher import OCRWatcher
from logger import setup_logger

logger = setup_logger('test_watchdog')

print("=" * 60)
print("TESTE DO WATCHDOG")
print("=" * 60)
print()
print("1. O watchdog sera iniciado em modo de teste")
print("2. Coloque um arquivo PDF na pasta input/")
print("3. O sistema deve detectar e processar automaticamente")
print("4. Pressione Ctrl+C para parar")
print()
print("Aguardando 5 segundos antes de iniciar...")
time.sleep(5)

# Adicionar Tesseract ao PATH se necessario
tesseract_path = r"C:\Program Files\Tesseract-OCR"
if tesseract_path not in os.environ.get("PATH", ""):
    os.environ["PATH"] = os.environ.get("PATH", "") + os.pathsep + tesseract_path

try:
    watcher = OCRWatcher()
    print()
    print("Watchdog iniciado! Monitorando pasta input/...")
    print("Coloque um PDF na pasta input/ para testar.")
    print()
    watcher.start()
except KeyboardInterrupt:
    print()
    print("Watchdog interrompido pelo usuario.")
except Exception as e:
    print(f"Erro: {e}")

