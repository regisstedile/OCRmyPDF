"""
Processador principal de OCR usando PaddleOCR.
"""
import shutil
import tempfile
from pathlib import Path
from typing import Optional, Tuple, List
from logger import setup_logger
from config import OCR_CONFIG, FILE_CONFIG, FOLDERS

logger = setup_logger('ocr_processor')


class OCRProcessor:
    """Processador de OCR usando PaddleOCR."""
    
    def __init__(self):
        self.config = OCR_CONFIG
        self.file_config = FILE_CONFIG
        self.paddleocr = None
        self._init_paddleocr()
        
    def validate_file(self, file_path: Path) -> Tuple[bool, Optional[str]]:
        """
        Valida se o arquivo pode ser processado.
        
        Args:
            file_path: Caminho do arquivo PDF
            
        Returns:
            Tupla (é_válido, mensagem_erro)
        """
        if not file_path.exists():
            return False, "Arquivo não existe"
        
        if not file_path.is_file():
            return False, "Não é um arquivo"
        
        if file_path.suffix.lower() != '.pdf':
            return False, "Não é um arquivo PDF"
        
        file_size = file_path.stat().st_size
        
        if file_size < self.file_config['min_file_size']:
            return False, f"Arquivo muito pequeno ({file_size} bytes)"
        
        if file_size > self.file_config['max_file_size']:
            return False, f"Arquivo muito grande ({file_size} bytes)"
        
        # Verificar se arquivo está sendo usado
        try:
            with open(file_path, 'rb'):
                pass
        except PermissionError:
            return False, "Arquivo está em uso ou sem permissão"
        
        return True, None
    
    def _init_paddleocr(self):
        """Inicializa PaddleOCR."""
        try:
            from paddleocr import PaddleOCR
            lang = self.config['paddleocr_lang']
            self.paddleocr = PaddleOCR(
                use_angle_cls=True,
                lang=lang,
                show_log=False
            )
            logger.info("PaddleOCR inicializado com sucesso")
        except ImportError:
            logger.warning("PaddleOCR não encontrado. Usando OCRmyPDF como motor principal.")
            self.paddleocr = None
        except Exception as e:
            logger.warning(f"Erro ao inicializar PaddleOCR: {e}. Usando OCRmyPDF como motor principal.")
            self.paddleocr = None
    
    def _pdf_to_images(self, pdf_path: Path) -> List[Path]:
        """
        Converte PDF em imagens.
        
        Args:
            pdf_path: Caminho do PDF
            
        Returns:
            Lista de caminhos das imagens
        """
        try:
            import fitz  # PyMuPDF
            
            doc = fitz.open(str(pdf_path))
            images = []
            temp_dir = tempfile.mkdtemp()
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                # Renderizar página como imagem (DPI configurável)
                dpi = self.config.get('pdf_dpi', 300)
                mat = fitz.Matrix(dpi/72, dpi/72)
                pix = page.get_pixmap(matrix=mat)
                
                # Salvar imagem temporária
                img_path = Path(temp_dir) / f"page_{page_num:04d}.png"
                pix.save(str(img_path))
                images.append(img_path)
            
            doc.close()
            logger.debug(f"PDF convertido em {len(images)} imagens")
            return images
            
        except ImportError:
            logger.error("PyMuPDF não encontrado. Instale com: pip install PyMuPDF")
            return []
        except Exception as e:
            logger.error(f"Erro ao converter PDF em imagens: {e}")
            return []
    
    def _process_image_with_paddleocr(self, image_path: Path) -> List[dict]:
        """
        Processa imagem com PaddleOCR.
        
        Args:
            image_path: Caminho da imagem
            
        Returns:
            Lista de resultados OCR (cada item: {'bbox': [...], 'text': '...', 'score': ...})
        """
        if not self.paddleocr:
            return []
        
        try:
            result = self.paddleocr.ocr(str(image_path), cls=True)
            
            if not result or not result[0]:
                return []
            
            ocr_results = []
            for line in result[0]:
                if line:
                    bbox, (text, score) = line
                    ocr_results.append({
                        'bbox': bbox,
                        'text': text,
                        'score': score
                    })
            
            return ocr_results
            
        except Exception as e:
            logger.error(f"Erro ao processar imagem {image_path.name}: {e}")
            return []
    
    def _images_to_pdf_with_ocr(
        self, 
        images: List[Path], 
        ocr_results: List[List[dict]], 
        output_path: Path
    ) -> bool:
        """
        Reconstrói PDF com texto pesquisável a partir das imagens e resultados OCR.
        
        Args:
            images: Lista de caminhos das imagens
            ocr_results: Lista de resultados OCR por página
            output_path: Caminho do PDF de saída
            
        Returns:
            True se criado com sucesso
        """
        try:
            import fitz  # PyMuPDF
            from PIL import Image
            
            # Criar novo PDF
            doc = fitz.open()
            
            for img_path, page_ocr in zip(images, ocr_results):
                # Abrir imagem
                img = Image.open(img_path)
                width, height = img.size
                
                # Criar página com dimensões da imagem
                page = doc.new_page(width=width, height=height)
                
                # Inserir imagem na página
                rect = fitz.Rect(0, 0, width, height)
                page.insert_image(rect, filename=str(img_path))
                
                # Adicionar texto invisível (pesquisável) baseado no OCR
                for ocr_item in page_ocr:
                    bbox = ocr_item['bbox']
                    text = ocr_item['text']
                    
                    # Converter bbox do PaddleOCR para retângulo do PyMuPDF
                    # PaddleOCR retorna: [[x1,y1], [x2,y2], [x3,y3], [x4,y4]]
                    x_coords = [point[0] for point in bbox]
                    y_coords = [point[1] for point in bbox]
                    x0, y0 = min(x_coords), min(y_coords)
                    x1, y1 = max(x_coords), max(y_coords)
                    
                    text_rect = fitz.Rect(x0, y0, x1, y1)
                    
                    # Inserir texto invisível (cor branca ou transparente)
                    page.insert_text(
                        text_rect.tl,  # Top-left point
                        text,
                        fontsize=1,  # Tamanho mínimo
                        color=(1, 1, 1),  # Branco (invisível)
                        render_mode=3  # Invisível mas pesquisável
                    )
            
            # Salvar PDF
            output_path.parent.mkdir(parents=True, exist_ok=True)
            doc.save(str(output_path))
            doc.close()
            
            return True
            
        except ImportError as e:
            logger.error(f"Biblioteca necessária não encontrada: {e}")
            return False
        except Exception as e:
            logger.error(f"Erro ao criar PDF: {e}")
            return False
    
    def process_with_paddleocr(
        self, 
        input_path: Path, 
        output_path: Path
    ) -> Tuple[bool, Optional[str]]:
        """
        Processa PDF com PaddleOCR.
        
        Args:
            input_path: Caminho do arquivo de entrada
            output_path: Caminho do arquivo de saída
            
        Returns:
            Tupla (sucesso, mensagem_erro)
        """
        if not self.paddleocr:
            return False, "PaddleOCR não inicializado"
        
        images = []
        temp_dir = None
        
        try:
            logger.info(f"Processando {input_path.name} com PaddleOCR...")
            
            # 1. Converter PDF em imagens
            images = self._pdf_to_images(input_path)
            if not images:
                return False, "Falha ao converter PDF em imagens"
            
            temp_dir = images[0].parent if images else None
            
            # 2. Processar cada imagem com OCR
            ocr_results = []
            for i, img_path in enumerate(images):
                logger.debug(f"Processando página {i+1}/{len(images)}")
                page_ocr = self._process_image_with_paddleocr(img_path)
                ocr_results.append(page_ocr)
            
            # 3. Reconstruir PDF com texto pesquisável
            success = self._images_to_pdf_with_ocr(images, ocr_results, output_path)
            
            if success:
                logger.info(f"✓ Processado com sucesso: {output_path.name}")
                return True, None
            else:
                return False, "Falha ao reconstruir PDF"
                
        except Exception as e:
            error_msg = f"Erro inesperado: {str(e)}"
            logger.error(f"✗ {error_msg}: {input_path.name}")
            return False, error_msg
            
        finally:
            # Limpar imagens temporárias sempre
            if temp_dir and temp_dir.exists():
                try:
                    shutil.rmtree(temp_dir)
                    logger.debug(f"Arquivos temporários removidos: {temp_dir}")
                except Exception as e:
                    logger.warning(f"Não foi possível remover arquivos temporários: {e}")
    
    def move_to_processed(self, file_path: Path) -> bool:
        """
        Move arquivo para pasta processed.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            True se moveu com sucesso
        """
        try:
            if not self.file_config['preserve_original']:
                file_path.unlink()
                return True
            
            processed_path = FOLDERS['processed'] / file_path.name
            
            # Se arquivo já existe, adicionar sufixo numérico
            counter = 1
            while processed_path.exists():
                stem = file_path.stem
                suffix = file_path.suffix
                processed_path = FOLDERS['processed'] / f"{stem}_{counter}{suffix}"
                counter += 1
            
            shutil.move(str(file_path), str(processed_path))
            logger.debug(f"Arquivo movido para processed: {processed_path.name}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao mover arquivo para processed: {e}")
            return False
    
    def move_to_failed(self, file_path: Path) -> bool:
        """
        Move arquivo para pasta failed.
        
        Args:
            file_path: Caminho do arquivo
            
        Returns:
            True se moveu com sucesso
        """
        try:
            failed_path = FOLDERS['failed'] / file_path.name
            
            # Se arquivo já existe, adicionar sufixo numérico
            counter = 1
            while failed_path.exists():
                stem = file_path.stem
                suffix = file_path.suffix
                failed_path = FOLDERS['failed'] / f"{stem}_{counter}{suffix}"
                counter += 1
            
            shutil.move(str(file_path), str(failed_path))
            logger.debug(f"Arquivo movido para failed: {failed_path.name}")
            return True
            
        except Exception as e:
            logger.error(f"Erro ao mover arquivo para failed: {e}")
            return False
    
    def generate_output_path(self, input_path: Path) -> Path:
        """
        Gera caminho de saída baseado no arquivo de entrada.
        
        Args:
            input_path: Caminho do arquivo de entrada
            
        Returns:
            Caminho do arquivo de saída
        """
        stem = input_path.stem
        suffix = input_path.suffix
        output_name = f"{stem}{self.file_config['output_suffix']}{suffix}"
        return FOLDERS['output'] / output_name
    
    def process_file(self, file_path: Path) -> bool:
        """
        Processa um arquivo PDF completo (validação + OCR + movimentação).
        
        Args:
            file_path: Caminho do arquivo PDF
            
        Returns:
            True se processado com sucesso
        """
        logger.info(f"Iniciando processamento: {file_path.name}")
        
        # Validar arquivo
        is_valid, error_msg = self.validate_file(file_path)
        if not is_valid:
            logger.warning(f"Arquivo inválido: {file_path.name} - {error_msg}")
            self.move_to_failed(file_path)
            return False
        
        # Gerar caminho de saída
        output_path = self.generate_output_path(file_path)
        
        # Tentar processar com PaddleOCR primeiro (se disponível)
        if self.paddleocr:
            success, error_msg = self.process_with_paddleocr(file_path, output_path)
            if success:
                self.move_to_processed(file_path)
                logger.info(f"Processamento concluído: {file_path.name} → {output_path.name}")
                return True
        
        # Se PaddleOCR não disponível ou falhou, usar OCRmyPDF
        logger.info(f"Usando OCRmyPDF para processar {file_path.name}...")
        from ocr_fallback import OCRFallback
        fallback = OCRFallback()
        fallback_success = fallback.process_file(file_path, output_path)
        
        if fallback_success:
            self.move_to_processed(file_path)
            logger.info(f"Processamento concluído: {file_path.name} → {output_path.name}")
            return True
        else:
            # Se tudo falhou, mover para failed
            logger.error(f"Falha no processamento: {file_path.name}")
            self.move_to_failed(file_path)
            return False

