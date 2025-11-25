"""
Configurações do sistema de OCR automático para PDFs.
"""
import os
from pathlib import Path

# Diretório base do projeto
BASE_DIR = Path(__file__).parent.resolve()

# Configuração de pastas
# Suporte para múltiplas pastas de input/output
# Formato: lista de dicionários com 'input' e 'output'
INPUT_OUTPUT_PAIRS = [
    {
        'input': BASE_DIR / 'input',
        'output': BASE_DIR / 'output',
    },
    {
        'input': BASE_DIR / 'input2',
        'output': BASE_DIR / 'output2',
    },
    # Adicione mais pastas aqui:
    # {
    #     'input': Path('C:/Outra/Pasta/Input'),
    #     'output': Path('C:/Outra/Pasta/Output'),
    # },
]

# Pastas compartilhadas (para todos os inputs)
FOLDERS = {
    'processed': BASE_DIR / 'processed',
    'failed': BASE_DIR / 'failed',
    'logs': BASE_DIR / 'logs',
}

# Criar pastas se não existirem
for folder_path in FOLDERS.values():
    folder_path.mkdir(parents=True, exist_ok=True)

# Criar pastas de input/output
for pair in INPUT_OUTPUT_PAIRS:
    pair['input'].mkdir(parents=True, exist_ok=True)
    pair['output'].mkdir(parents=True, exist_ok=True)

# Configurações de OCR
OCR_CONFIG = {
    'use_paddleocr': False,  # Alterado para False para priorizar OCRmyPDF
    'paddleocr_lang': 'en',  # Idioma para PaddleOCR (en=english, ch=chinese, etc)
    # Nota: 'portuguese' pode não estar disponível, use 'en' para inglês
    'paddleocr_use_angle_cls': True,  # Usar detecção de ângulo
    
    # Conversão PDF → Imagens
    'pdf_dpi': 300,  # DPI para renderização das páginas (maior = melhor qualidade, mais lento)
    
    # Fallback: OCRmyPDF (opcional, usa Tesseract)
    'use_fallback': True,
    'fallback_on_error': True,  # Usar fallback se PaddleOCR falhar
    'ocrmypdf_language': 'eng',  # Inglês (ajuste conforme idiomas instalados no Tesseract)
    'ocrmypdf_rotate_pages': True,  # Detectar e rotacionar páginas horizontais automaticamente
    'ocrmypdf_deskew': True,  # Corrigir inclinação de páginas
    
    # Processamento
    'max_workers': 1,  # Número de processos paralelos (1 = sequencial)
    'timeout_seconds': 600,  # Timeout por arquivo (10 minutos - PaddleOCR pode ser mais lento)
}

# Configurações de monitoramento
WATCHER_CONFIG = {
    'watch_recursive': False,  # Monitorar subpastas
    'check_interval': 1.0,  # Intervalo de verificação (segundos)
    'file_patterns': ['*.pdf'],  # Padrões de arquivo para monitorar
    'ignore_patterns': ['.*', '~*', '*.tmp'],  # Padrões para ignorar
    
    # Tempos de espera para detecção de arquivos (ajustados para detecção mais rápida)
    'file_check_delay': 0.2,  # Tempo inicial de espera antes de verificar arquivo (segundos)
    'file_check_interval': 0.2,  # Intervalo entre tentativas de verificação (segundos)
    'max_check_attempts': 5,  # Número máximo de tentativas para verificar se arquivo está pronto
    'file_ready_wait': 0.3,  # Tempo de espera adicional após arquivo ser detectado (segundos) - REDUZIDO para detecção mais rápida
}

# Configurações de logs
LOG_CONFIG = {
    'level': 'INFO',  # DEBUG, INFO, WARNING, ERROR, CRITICAL
    'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    'file': FOLDERS['logs'] / 'ocr_processor.log',
    'max_bytes': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5,  # Número de arquivos de backup
}

# Configurações de arquivo
FILE_CONFIG = {
    'min_file_size': 1024,  # Tamanho mínimo em bytes (1KB)
    'max_file_size': 100 * 1024 * 1024,  # Tamanho máximo em bytes (100MB)
    'output_suffix': '_ocr',  # Sufixo para arquivos processados
    'preserve_original': True,  # Manter original em processed/
}

