"""
Processador usando Tesseract diretamente (sem DLLs Python problemáticas).
Converte PDF → Imagens → OCR com Tesseract → Reconstrói PDF.
"""
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path
from typing import List, Optional
from logger import setup_logger
from config import OCR_CONFIG

logger = setup_logger('ocr_tesseract_direct')


class TesseractDirectProcessor:
    """Processador usando Tesseract diretamente via subprocess."""
    
    def __init__(self):
        self.config = OCR_CONFIG
        self.tesseract_path = self._find_tesseract()
        
    def _find_tesseract(self) -> Optional[Path]:
        """Encontra o executável do Tesseract."""
        # Caminhos comuns no Windows
        common_paths = [
            Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
            Path(r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe"),
        ]
        
        for path in common_paths:
            if path.exists():
                logger.info(f"Tesseract encontrado: {path}")
                return path
        
        # Tentar encontrar no PATH
        try:
            result = subprocess.run(
                ['where', 'tesseract'],
                capture_output=True,
                text=True,
                timeout=5
            )
            if result.returncode == 0 and result.stdout.strip():
                tesseract_path = Path(result.stdout.strip().split('\n')[0])
                if tesseract_path.exists():
                    logger.info(f"Tesseract encontrado no PATH: {tesseract_path}")
                    return tesseract_path
        except Exception:
            pass
        
        logger.warning("Tesseract não encontrado")
        return None
    
    def _pdf_to_images(self, pdf_path: Path, output_dir: Path) -> List[Path]:
        """Converte PDF em imagens usando PyMuPDF."""
        try:
            import fitz  # PyMuPDF
            from PIL import Image
            
            doc = fitz.open(str(pdf_path))
            images = []
            dpi = self.config.get('pdf_dpi', 300)
            
            for page_num in range(len(doc)):
                page = doc[page_num]
                # Renderizar página como imagem
                mat = fitz.Matrix(dpi / 72, dpi / 72)  # 72 DPI é o padrão
                pix = page.get_pixmap(matrix=mat)
                
                # Salvar como PNG
                img_path = output_dir / f"page_{page_num:04d}.png"
                pix.save(str(img_path))
                images.append(img_path)
            
            doc.close()
            logger.info(f"PDF convertido em {len(images)} imagem(ns)")
            return images
            
        except ImportError:
            logger.error("PyMuPDF não encontrado. Instale com: pip install PyMuPDF")
            return []
        except Exception as e:
            logger.error(f"Erro ao converter PDF em imagens: {e}")
            return []
    
    def _ocr_image_with_tesseract(self, image_path: Path, output_hocr: Path) -> bool:
        """Executa OCR em uma imagem usando Tesseract diretamente."""
        if not self.tesseract_path:
            return False
        
        try:
            lang = self.config.get('ocrmypdf_language', 'eng')
            
            # Tesseract gera arquivo HOCR (HTML com coordenadas)
            cmd = [
                str(self.tesseract_path),
                str(image_path),
                str(output_hocr.with_suffix('')),  # Tesseract adiciona .hocr automaticamente
                '-l', lang,
                'hocr'  # Formato HOCR
            ]
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5 minutos por imagem
            )
            
            if result.returncode == 0:
                # Tesseract cria arquivo com extensão .hocr
                hocr_file = output_hocr.with_suffix('.hocr')
                if not hocr_file.exists():
                    # Tentar sem extensão (Tesseract pode criar sem extensão)
                    hocr_file = output_hocr.parent / output_hocr.stem
                
                if hocr_file.exists():
                    # Copiar para o arquivo esperado (.html)
                    import shutil
                    shutil.copy2(hocr_file, output_hocr)
                    logger.debug(f"HOCR criado: {hocr_file} → {output_hocr}")
                    return True
                else:
                    logger.warning(f"Arquivo HOCR não encontrado após processamento: {hocr_file}")
                    # Listar arquivos no diretório para debug
                    try:
                        files = list(output_hocr.parent.glob(f"{output_hocr.stem}*"))
                        logger.debug(f"Arquivos encontrados: {files}")
                    except:
                        pass
                    return False
            else:
                error_msg = result.stderr[:500] if result.stderr else result.stdout[:500] if result.stdout else "Erro desconhecido"
                logger.warning(f"Tesseract retornou código {result.returncode}: {error_msg}")
                return False
                
        except subprocess.TimeoutExpired:
            logger.error(f"Timeout ao processar {image_path.name}")
            return False
        except Exception as e:
            logger.error(f"Erro ao executar Tesseract: {e}")
            return False
    
    def _hocr_to_text_and_bbox(self, hocr_path: Path) -> List[dict]:
        """Extrai texto e coordenadas do arquivo HOCR."""
        try:
            from bs4 import BeautifulSoup
            
            with open(hocr_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            if not content or len(content.strip()) == 0:
                logger.warning(f"Arquivo HOCR vazio: {hocr_path}")
                return []
            
            soup = BeautifulSoup(content, 'html.parser')
            ocr_results = []
            
            # Encontrar todos os elementos de texto - tentar múltiplas classes
            word_spans = soup.find_all('span', class_=lambda x: x and ('ocrx_word' in x or 'ocr_word' in x))
            
            if not word_spans:
                # Tentar encontrar qualquer span com title contendo bbox
                word_spans = soup.find_all('span', title=lambda x: x and 'bbox' in str(x))
            
            for word in word_spans:
                title = word.get('title', '')
                text = word.get_text().strip()
                
                # Formato: "bbox x0 y0 x1 y1" ou "bbox x0 y0 x1 y1; ..."
                if 'bbox' in title:
                    # Extrair coordenadas do title
                    bbox_match = None
                    if ';' in title:
                        # Formato: "bbox x0 y0 x1 y1; ..."
                        bbox_part = title.split(';')[0]
                        parts = bbox_part.split()
                    else:
                        parts = title.split()
                    
                    if len(parts) >= 5:
                        try:
                            x0, y0, x1, y1 = map(int, parts[1:5])
                            
                            # Validar coordenadas
                            if x1 > x0 and y1 > y0 and text:
                                ocr_results.append({
                                    'bbox': [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
                                    'text': text,
                                    'score': 1.0
                                })
                        except (ValueError, IndexError) as e:
                            logger.debug(f"Erro ao parsear bbox: {title}, erro: {e}")
                            continue
                elif text:
                    # Se não tem bbox mas tem texto, tentar encontrar bbox no elemento pai
                    parent = word.find_parent('span', class_=lambda x: x and ('ocr_line' in str(x) or 'ocr_par' in str(x)))
                    if parent:
                        parent_title = parent.get('title', '')
                        if 'bbox' in parent_title:
                            parts = parent_title.split()
                            if len(parts) >= 5:
                                try:
                                    x0, y0, x1, y1 = map(int, parts[1:5])
                                    # Usar coordenadas da linha, mas ajustar para palavra
                                    ocr_results.append({
                                        'bbox': [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
                                        'text': text,
                                        'score': 0.8
                                    })
                                except:
                                    pass
            
            if ocr_results:
                logger.info(f"BeautifulSoup detectou {len(ocr_results)} textos com coordenadas")
            else:
                logger.warning("BeautifulSoup não encontrou textos, tentando parse manual...")
            
            return ocr_results if ocr_results else self._hocr_to_text_manual(hocr_path)
            
        except ImportError:
            logger.warning("BeautifulSoup não encontrado. Tentando parse manual do HOCR...")
            return self._hocr_to_text_manual(hocr_path)
        except Exception as e:
            logger.warning(f"Erro ao processar HOCR com BeautifulSoup: {e}. Tentando parse manual...")
            import traceback
            logger.debug(traceback.format_exc())
            return self._hocr_to_text_manual(hocr_path)
    
    def _hocr_to_text_manual(self, hocr_path: Path) -> List[dict]:
        """Parse manual do HOCR (fallback sem BeautifulSoup)."""
        import re
        
        ocr_results = []
        
        try:
            with open(hocr_path, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            if not content or len(content.strip()) < 100:
                logger.warning(f"Arquivo HOCR muito pequeno ou vazio: {len(content)} bytes")
                logger.debug(f"Primeiros 500 chars: {content[:500]}")
                return []
            
            # Regex mais flexível para encontrar palavras com bbox
            # Aceita diferentes formatos de atributos
            patterns = [
                # Formato padrão: title="bbox x0 y0 x1 y1"
                r'<span[^>]*class=["\']ocrx_word["\'][^>]*title=["\']bbox\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)["\'][^>]*>([^<]+)</span>',
                # Formato sem aspas no title
                r'<span[^>]*class=["\']ocrx_word["\'][^>]*title=bbox\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)[^>]*>([^<]+)</span>',
                # Formato com espaços diferentes
                r'<span[^>]*class=["\']ocrx_word["\'][^>]*title=["\']bbox\s*(\d+)\s*(\d+)\s*(\d+)\s*(\d+)["\'][^>]*>([^<]+)</span>',
            ]
            
            found_texts = set()  # Para evitar duplicatas
            
            for pattern in patterns:
                for match in re.finditer(pattern, content, re.IGNORECASE | re.MULTILINE):
                    try:
                        x0, y0, x1, y1 = map(int, match.groups()[:4])
                        text = match.group(5).strip()
                        
                        # Validar coordenadas
                        if x1 <= x0 or y1 <= y0:
                            continue
                        
                        if text and text not in found_texts:
                            found_texts.add(text)
                            ocr_results.append({
                                'bbox': [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
                                'text': text,
                                'score': 1.0
                            })
                    except (ValueError, IndexError) as e:
                        logger.debug(f"Erro ao parsear match: {e}")
                        continue
            
            if ocr_results:
                logger.info(f"Parse manual detectou {len(ocr_results)} textos com coordenadas")
            else:
                # Tentar método mais simples: buscar qualquer texto dentro de spans
                logger.debug("Tentando método alternativo de parse (sem bbox)...")
                simple_pattern = r'<span[^>]*class=["\']ocrx_word["\'][^>]*>([^<]+)</span>'
                
                # Tentar encontrar linhas ou parágrafos para posicionar melhor
                # Buscar por linhas (ocr_line) para ter referência de posição
                line_pattern = r'<span[^>]*class=["\']ocr_line["\'][^>]*title=["\']bbox\s+(\d+)\s+(\d+)\s+(\d+)\s+(\d+)["\'][^>]*>'
                lines = []
                for match in re.finditer(line_pattern, content, re.IGNORECASE):
                    try:
                        lx0, ly0, lx1, ly1 = map(int, match.groups())
                        lines.append({'x0': lx0, 'y0': ly0, 'x1': lx1, 'y1': ly1})
                    except:
                        pass
                
                word_idx = 0
                current_line_idx = 0
                x_offset = 0
                y_offset = 0
                
                for match in re.finditer(simple_pattern, content, re.IGNORECASE):
                    text = match.group(1).strip()
                    if text and len(text) > 0 and text not in found_texts:
                        found_texts.add(text)
                        
                        # Tentar usar coordenadas de linha se disponíveis
                        if current_line_idx < len(lines):
                            line = lines[current_line_idx]
                            x0 = line['x0'] + x_offset
                            y0 = line['y0']
                            x1 = x0 + len(text) * 8  # Aproximação de largura
                            y1 = y0 + 20  # Altura aproximada
                            x_offset = x1 - line['x0']  # Atualizar offset para próxima palavra
                            
                            # Se passou do limite da linha, ir para próxima
                            if x1 > line['x1']:
                                current_line_idx += 1
                                x_offset = 0
                                if current_line_idx < len(lines):
                                    line = lines[current_line_idx]
                                    x0 = line['x0']
                                    y0 = line['y0']
                                    x1 = x0 + len(text) * 8
                                    y1 = y0 + 20
                        else:
                            # Sem linhas, usar posição baseada no índice
                            x0 = (word_idx % 30) * 50
                            y0 = (word_idx // 30) * 25
                            x1 = x0 + len(text) * 8
                            y1 = y0 + 20
                        
                        ocr_results.append({
                            'bbox': [[x0, y0], [x1, y0], [x1, y1], [x0, y1]],
                            'text': text,
                            'score': 0.5
                        })
                        word_idx += 1
                
                if ocr_results:
                    logger.info(f"Parse alternativo detectou {len(ocr_results)} textos (coordenadas aproximadas)")
                else:
                    # Debug: mostrar amostra do conteúdo
                    logger.warning(f"Nenhum texto detectado no HOCR. Amostra do arquivo:")
                    logger.debug(f"Primeiros 1000 chars: {content[:1000]}")
                    # Tentar encontrar qualquer span com texto
                    any_span = re.findall(r'<span[^>]*>([^<]{2,})</span>', content, re.IGNORECASE)
                    if any_span:
                        logger.debug(f"Encontrados {len(any_span)} spans com texto (mas sem classe ocrx_word)")
            
            return ocr_results
            
        except Exception as e:
            logger.error(f"Erro no parse manual do HOCR: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return []
    
    def _images_to_pdf_with_ocr(
        self, 
        images: List[Path], 
        ocr_results: List[List[dict]], 
        output_path: Path
    ) -> bool:
        """Reconstrói PDF com texto pesquisável."""
        try:
            import fitz  # PyMuPDF
            from PIL import Image
            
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
                
                # Adicionar texto pesquisável baseado no OCR
                texts_inserted = 0
                
                # Coletar todas as palavras com suas coordenadas
                words_data = []
                for idx, ocr_item in enumerate(page_ocr):
                    try:
                        bbox = ocr_item['bbox']
                        text = ocr_item.get('text', '').strip()
                        
                        if not text:
                            continue
                        
                        # Converter bbox para retângulo do PyMuPDF
                        x_coords = [point[0] for point in bbox]
                        y_coords = [point[1] for point in bbox]
                        x0, y0 = min(x_coords), min(y_coords)
                        x1, y1 = max(x_coords), max(y_coords)
                        
                        # Validar dimensões
                        if x1 <= x0 or y1 <= y0:
                            continue
                        
                        words_data.append({
                            'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1,
                            'text': text, 'bbox': bbox
                        })
                    except Exception as e:
                        logger.debug(f"Erro ao processar item OCR {idx}: {e}")
                        continue
                
                # Ordenar todas as palavras: primeiro por Y (de cima para baixo), depois por X (da esquerda para direita)
                # Usar uma tolerância de 5px para considerar palavras na mesma linha
                words_data.sort(key=lambda w: (round(w['y0'] / 5) * 5, w['x0']))
                
                # Inserir palavras na ordem correta
                for word in words_data:
                    try:
                        x0, y0 = word['x0'], word['y0']
                        x1, y1 = word['x1'], word['y1']
                        text = word['text']
                        
                        # Garantir que está dentro dos limites da página
                        x0 = max(0, min(x0, width))
                        y0 = max(0, min(y0, height))
                        x1 = max(0, min(x1, width))
                        y1 = max(0, min(y1, height))
                        
                        if x1 <= x0 or y1 <= y0:
                            continue
                        
                        text_rect = fitz.Rect(x0, y0, x1, y1)
                        
                        # Calcular tamanho de fonte baseado na altura do retângulo
                        fontsize = max(8, min(12, (y1 - y0) * 0.8))
                        
                        # Inserir texto invisível mas pesquisável (render_mode=3 é mais confiável)
                        text_success = False
                        try:
                            # Usar insert_text com render_mode=3 (invisível mas pesquisável)
                            # Este método é mais confiável para garantir que o texto seja pesquisável
                            page.insert_text(
                                text_rect.tl,  # Top-left point
                                text,
                                fontsize=fontsize,
                                color=(1, 1, 1),  # Branco (invisível)
                                render_mode=3  # Invisível mas pesquisável
                            )
                            text_success = True
                        except Exception as e:
                            # Fallback: tentar com render_mode=0 (visível)
                            try:
                                page.insert_text(
                                    text_rect.tl,
                                    text,
                                    fontsize=fontsize,
                                    color=(0, 0, 0),  # Preto
                                    render_mode=0  # Visível e pesquisável
                                )
                                text_success = True
                            except Exception as e2:
                                logger.debug(f"Erro ao inserir texto '{text[:20]}...': {e2}")
                                continue
                        
                        if text_success:
                            texts_inserted += 1
                    except Exception as e:
                        logger.debug(f"Erro ao inserir palavra: {e}")
                        continue
                
                if texts_inserted > 0:
                    logger.info(f"Página {len(doc)}: {texts_inserted} textos inseridos com sucesso")
                else:
                    logger.warning(f"Página {len(doc)}: Nenhum texto foi inserido (mas {len(page_ocr)} textos foram detectados)")
            
            # Salvar PDF
            output_path.parent.mkdir(parents=True, exist_ok=True)
            doc.save(str(output_path))
            
            # Verificar se o PDF realmente tem texto pesquisável
            total_text_chars = 0
            for page in doc:
                page_text = page.get_text().strip()
                total_text_chars += len(page_text)
            
            doc.close()
            
            if total_text_chars == 0:
                logger.warning(f"PDF criado mas sem texto pesquisável detectado ({texts_inserted} textos inseridos)")
                # Tentar método alternativo: inserir todo o texto em uma camada invisível
                logger.info("Tentando método alternativo de inserção de texto...")
                return self._add_text_layer_alternative(images, ocr_results, output_path)
            
            logger.info(f"PDF criado com sucesso: {total_text_chars} caracteres pesquisáveis detectados")
            return True
            
        except ImportError:
            logger.error("PyMuPDF não encontrado. Instale com: pip install PyMuPDF")
            return False
        except Exception as e:
            logger.error(f"Erro ao criar PDF: {e}")
            return False
    
    def _add_text_layer_alternative(
        self, 
        images: List[Path], 
        ocr_results: List[List[dict]], 
        output_path: Path
    ) -> bool:
        """Método alternativo: adiciona todo o texto em uma camada invisível."""
        try:
            import fitz  # PyMuPDF
            from PIL import Image
            
            doc = fitz.open()
            
            for img_path, page_ocr in zip(images, ocr_results):
                img = Image.open(img_path)
                width, height = img.size
                page = doc.new_page(width=width, height=height)
                
                # Inserir imagem
                rect = fitz.Rect(0, 0, width, height)
                page.insert_image(rect, filename=str(img_path))
                
                # Coletar todo o texto da página
                all_text = []
                for ocr_item in page_ocr:
                    text = ocr_item.get('text', '').strip()
                    if text:
                        all_text.append(text)
                
                if all_text:
                    # Inserir todo o texto em uma camada invisível no topo da página
                    full_text = ' '.join(all_text)
                    try:
                        # Tentar inserir em múltiplas posições para garantir que seja pesquisável
                        page.insert_text(
                            (10, 10),
                            full_text,
                            fontsize=1,
                            color=(1, 1, 1),  # Branco (invisível)
                            render_mode=3  # Invisível mas pesquisável
                        )
                        logger.info(f"Texto alternativo inserido: {len(full_text)} caracteres")
                    except Exception as e:
                        logger.warning(f"Erro ao inserir texto alternativo: {e}")
            
            output_path.parent.mkdir(parents=True, exist_ok=True)
            doc.save(str(output_path))
            doc.close()
            
            return True
        except Exception as e:
            logger.error(f"Erro no método alternativo: {e}")
            return False
    
    def process_file(
        self, 
        input_path: Path, 
        output_path: Path
    ) -> bool:
        """
        Processa PDF completo usando Tesseract diretamente.
        
        Args:
            input_path: Caminho do arquivo de entrada
            output_path: Caminho do arquivo de saída
            
        Returns:
            True se processado com sucesso
        """
        if not self.tesseract_path:
            logger.error("Tesseract não encontrado. Instale o Tesseract OCR.")
            return False
        
        temp_dir = None
        
        try:
            logger.info(f"Processando {input_path.name} com Tesseract direto...")
            
            # Criar diretório temporário
            temp_dir = Path(tempfile.mkdtemp(prefix='ocr_'))
            
            # 1. Converter PDF em imagens
            images = self._pdf_to_images(input_path, temp_dir)
            if not images:
                return False
            
            # 2. Processar cada imagem com Tesseract
            ocr_results = []
            for i, img_path in enumerate(images):
                logger.debug(f"Processando página {i+1}/{len(images)}")
                hocr_path = temp_dir / f"page_{i:04d}.html"
                
                if self._ocr_image_with_tesseract(img_path, hocr_path):
                    # Verificar se arquivo existe antes de processar
                    if not hocr_path.exists():
                        # Tentar encontrar arquivo com extensão .hocr
                        hocr_alt = hocr_path.with_suffix('.hocr')
                        if hocr_alt.exists():
                            hocr_path = hocr_alt
                        else:
                            logger.warning(f"Arquivo HOCR não encontrado para página {i+1}")
                            ocr_results.append([])
                            continue
                    
                    page_ocr = self._hocr_to_text_and_bbox(hocr_path)
                    ocr_results.append(page_ocr)
                    logger.info(f"Página {i+1}: {len(page_ocr)} textos detectados")
                else:
                    logger.warning(f"Falha ao processar página {i+1}")
                    ocr_results.append([])
            
            # 3. Reconstruir PDF com texto pesquisável
            success = self._images_to_pdf_with_ocr(images, ocr_results, output_path)
            
            if success:
                logger.info(f"✓ Processado com sucesso: {output_path.name}")
                return True
            else:
                return False
                
        except Exception as e:
            logger.error(f"Erro inesperado: {e}")
            import traceback
            logger.debug(traceback.format_exc())
            return False
            
        finally:
            # Limpar diretório temporário
            if temp_dir and temp_dir.exists():
                try:
                    shutil.rmtree(temp_dir)
                except Exception as e:
                    logger.debug(f"Erro ao limpar temp: {e}")


