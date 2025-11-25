"""
Processador usando OCRmyPDF (Tesseract) como motor principal.
"""
import subprocess
import sys
from pathlib import Path
from typing import Optional, Tuple
from logger import setup_logger
from config import OCR_CONFIG

logger = setup_logger('ocr_fallback')


class OCRFallback:
    """Processador usando OCRmyPDF (Tesseract)."""
    
    def __init__(self):
        self.config = OCR_CONFIG
        
    def process_file(
        self, 
        input_path: Path, 
        output_path: Path
    ) -> bool:
        """
        Processa PDF com OCRmyPDF usando API Python ou subprocess.
        
        Args:
            input_path: Caminho do arquivo de entrada
            output_path: Caminho do arquivo de saída
            
        Returns:
            True se processado com sucesso
        """
        try:
            logger.info(f"Processando {input_path.name} com OCRmyPDF...")
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # Tentar usar API Python primeiro (mas pode falhar por políticas de segurança)
            try:
                import ocrmypdf
                
                # Usar API do ocrmypdf com opções para páginas horizontais
                # force_ocr: forçar OCR em todas as páginas
                # rotate_pages: detectar e rotacionar páginas automaticamente
                # deskew: corrigir inclinação de páginas
                ocr_options = {
                    'language': self.config['ocrmypdf_language'],
                    'force_ocr': True,
                }
                
                # Adicionar opções se configuradas
                if self.config.get('ocrmypdf_rotate_pages', True):
                    ocr_options['rotate_pages'] = True
                if self.config.get('ocrmypdf_deskew', True):
                    ocr_options['deskew'] = True
                
                ocrmypdf.ocr(
                    str(input_path),
                    str(output_path),
                    **ocr_options
                )
                
                logger.info(f"✓ Processado com sucesso: {output_path.name}")
                return True
                
            except (ImportError, OSError) as e:
                # ImportError ou DLL load failed (políticas de segurança)
                error_msg = str(e).lower()
                if 'dll' in error_msg or 'política' in error_msg or 'policy' in error_msg:
                    logger.info("API bloqueada por política de segurança, usando subprocess")
                else:
                    logger.debug(f"API Python não disponível ({e}), usando subprocess")
                return self._process_with_subprocess(input_path, output_path)
            except AttributeError as e:
                # API mudou ou parâmetro não suportado, usar subprocess
                logger.debug(f"API com problema ({e}), usando subprocess")
                return self._process_with_subprocess(input_path, output_path)
            except Exception as e:
                # Outro erro, tentar subprocess
                error_msg = str(e).lower()
                if 'dll' in error_msg or 'política' in error_msg or 'policy' in error_msg:
                    logger.info("Erro de DLL/política detectado, usando subprocess")
                else:
                    logger.debug(f"Erro na API ({e}), tentando subprocess")
                return self._process_with_subprocess(input_path, output_path)
                
        except Exception as e:
            logger.error(f"Erro ao processar: {e}")
            # Tentar subprocess como fallback
            try:
                return self._process_with_subprocess(input_path, output_path)
            except Exception as e2:
                logger.error(f"Erro no subprocess também: {e2}")
                return False
    
    def _process_with_subprocess(
        self,
        input_path: Path,
        output_path: Path
    ) -> bool:
        """Processa usando subprocess (fallback)."""
        # Tentar diferentes formas de chamar ocrmypdf
        # Priorizar py -3.11 se disponível (mesmo Python usado pelo watchdog)
        commands_to_try = [
            ['py', '-3.11', '-m', 'ocrmypdf'],  # Via py launcher com Python 3.11
            [sys.executable, '-m', 'ocrmypdf'],  # Via Python atual
            ['ocrmypdf'],  # Comando direto (se estiver no PATH)
        ]
        
        for cmd_base in commands_to_try:
            try:
                cmd = cmd_base + [
                    '--language', self.config['ocrmypdf_language'],
                    '--force-ocr',  # Forçar OCR em todas as páginas
                    '--rotate-pages',  # Detectar e rotacionar páginas horizontais
                    '--deskew',  # Corrigir inclinação
                    str(input_path),
                    str(output_path),
                ]
                
                result = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    timeout=self.config['timeout_seconds']
                )
                
                if result.returncode == 0:
                    logger.info(f"✓ Processado com sucesso via subprocess: {output_path.name}")
                    return True
                else:
                    error_msg = result.stderr or result.stdout or "Erro desconhecido"
                    logger.debug(f"Tentativa falhou: {error_msg[:200]}")
                    continue
                    
            except FileNotFoundError:
                continue
            except subprocess.TimeoutExpired:
                logger.error(f"Timeout após {self.config['timeout_seconds']} segundos")
                return False
            except Exception as e:
                logger.debug(f"Erro na tentativa: {e}")
                continue
        
        logger.error("OCRmyPDF não encontrado. Instale com: python -m pip install ocrmypdf")
        return False

