"""
Monitor de pastas usando watchdog para processar PDFs automaticamente.
"""
import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler, FileSystemEvent
from logger import setup_logger
from config import FOLDERS, WATCHER_CONFIG, INPUT_OUTPUT_PAIRS
from ocr_processor import OCRProcessor

logger = setup_logger('ocr_watcher')


class PDFHandler(FileSystemEventHandler):
    """Handler para eventos de arquivos PDF."""
    
    def __init__(self, processor: OCRProcessor, input_folder: Path, output_folder: Path):
        super().__init__()
        self.processor = processor
        self.input_folder = input_folder
        self.output_folder = output_folder
        self.processed_files = set()  # Evitar processamento duplicado
        self.config = WATCHER_CONFIG
        
    def _is_pdf_file(self, file_path: Path) -> bool:
        """Verifica se é um arquivo PDF válido."""
        if not file_path.is_file():
            return False
        
        if file_path.suffix.lower() != '.pdf':
            return False
        
        # Verificar padrões de ignorar
        for pattern in self.config['ignore_patterns']:
            if file_path.match(pattern):
                return False
        
        return True
    
    def _should_process(self, file_path: Path) -> bool:
        """Verifica se arquivo deve ser processado."""
        # Verificar se já foi processado
        file_id = str(file_path.resolve())
        if file_id in self.processed_files:
            logger.debug(f"Arquivo já processado (ignorado): {file_path.name}")
            return False
        
        # Verificar se arquivo existe e é válido
        if not self._is_pdf_file(file_path):
            return False
        
        # Aguardar um pouco para garantir que arquivo foi completamente escrito
        # No Windows, arquivos copiados podem demorar um pouco para ficar disponíveis
        file_check_delay = self.config.get('file_check_delay', 0.5)
        file_check_interval = self.config.get('file_check_interval', 0.3)
        max_attempts = self.config.get('max_check_attempts', 10)
        
        # Espera inicial
        time.sleep(file_check_delay)
        
        for attempt in range(max_attempts):
            try:
                if file_path.exists() and file_path.stat().st_size > 0:
                    # Tentar abrir o arquivo para garantir que não está em uso
                    try:
                        with open(file_path, 'rb'):
                            pass
                        # Arquivo está pronto
                        logger.debug(f"Arquivo pronto após {attempt + 1} tentativa(s): {file_path.name}")
                        return True
                    except (PermissionError, IOError):
                        if attempt < max_attempts - 1:
                            time.sleep(file_check_interval)
                            continue
                        logger.warning(f"Arquivo em uso após {max_attempts} tentativas: {file_path.name}")
                        return False
                else:
                    time.sleep(file_check_interval)
            except Exception as e:
                logger.debug(f"Erro ao verificar arquivo (tentativa {attempt+1}): {e}")
                time.sleep(file_check_interval)
        
        logger.warning(f"Arquivo não disponível após {max_attempts} tentativas: {file_path.name}")
        return False
    
    def on_created(self, event: FileSystemEvent):
        """Chamado quando arquivo é criado."""
        if event.is_directory:
            return
        
        file_path = Path(event.src_path)
        
        # Verificar se está na pasta de input que este handler monitora
        if file_path.parent != self.input_folder:
            return
        
        logger.info(f"Evento detectado: {file_path.name}")
        
        # Aguardar um pouco antes de verificar (configurável)
        file_ready_wait = self.config.get('file_ready_wait', 0.3)
        if file_ready_wait > 0:
            time.sleep(file_ready_wait)
        
        # Verificar se arquivo existe (pode ter sido deletado rapidamente)
        if not file_path.exists():
            logger.debug(f"Arquivo não existe mais: {file_path.name}")
            return
        
        # Verificar se arquivo já foi processado (comparar por nome, não por caminho completo)
        # Isso permite reprocessar se o arquivo foi substituído
        file_id = str(file_path.resolve())
        file_name = file_path.name
        
        # Verificar se já existe em output (já processado)
        output_file = self.output_folder / f"{file_path.stem}_ocr{file_path.suffix}"
        if output_file.exists():
            # Verificar data de modificação - se output é mais antigo que input, reprocessar
            try:
                if file_path.stat().st_mtime > output_file.stat().st_mtime:
                    logger.info(f"Arquivo modificado, reprocessando: {file_name}")
                    # Remover output antigo
                    output_file.unlink()
                else:
                    logger.info(f"Arquivo já processado (output existe): {file_name}")
                    # Mover para processed se ainda estiver em input
                    try:
                        processed_file = FOLDERS['processed'] / file_name
                        if not processed_file.exists():
                            file_path.rename(processed_file)
                            logger.info(f"Arquivo movido para processed: {file_name}")
                    except Exception as e:
                        logger.debug(f"Erro ao mover arquivo: {e}")
                    return
            except Exception as e:
                logger.debug(f"Erro ao verificar datas: {e}")
                # Se houver erro, processar de qualquer forma
        
        if not self._should_process(file_path):
            logger.debug(f"Arquivo não será processado: {file_name}")
            return
        
        logger.info(f"✓ Novo arquivo detectado e pronto: {file_name}")
        
        # Marcar como processado antes de iniciar
        self.processed_files.add(file_id)
        
        # Processar arquivo com output específico
        try:
            success = self.processor.process_file(file_path, self.output_folder)
            if success:
                logger.info(f"✓ Processamento concluído com sucesso: {file_name}")
            else:
                logger.warning(f"⚠ Processamento concluído com falha: {file_name}")
        except Exception as e:
            logger.error(f"✗ Erro ao processar {file_name}: {e}")
            # Remover da lista para permitir nova tentativa
            self.processed_files.discard(file_id)
    
    def on_moved(self, event: FileSystemEvent):
        """Chamado quando arquivo é movido."""
        if event.is_directory:
            return
        
        # Tratar como novo arquivo
        dest_path = Path(event.dest_path)
        if dest_path.parent == self.input_folder:
            self.on_created(event)


class OCRWatcher:
    """Monitor de pastas para processamento automático de PDFs."""
    
    def __init__(self):
        self.processor = OCRProcessor()
        self.observer = None
        self.config = WATCHER_CONFIG
        
    def start(self):
        """Inicia o monitoramento de múltiplas pastas."""
        if not INPUT_OUTPUT_PAIRS:
            logger.error("Nenhuma pasta de input/output configurada!")
            return
        
        logger.info(f"Configuradas {len(INPUT_OUTPUT_PAIRS)} pasta(s) de input/output")
        logger.info(f"Pasta de processados: {FOLDERS['processed']}")
        logger.info(f"Pasta de falhas: {FOLDERS['failed']}")
        
        self.observer = Observer()
        
        # Processar cada par de input/output
        for idx, pair in enumerate(INPUT_OUTPUT_PAIRS, 1):
            input_folder = Path(pair['input'])
            output_folder = Path(pair['output'])
            
            if not input_folder.exists():
                logger.warning(f"Pasta de entrada {idx} não existe: {input_folder}")
                continue
            
            logger.info(f"[{idx}/{len(INPUT_OUTPUT_PAIRS)}] Input: {input_folder}")
            logger.info(f"[{idx}/{len(INPUT_OUTPUT_PAIRS)}] Output: {output_folder}")
            
            # Processar arquivos que já estão na pasta
            logger.info(f"Processando arquivos existentes em: {input_folder}")
            existing_files = list(input_folder.glob('*.pdf'))
            if existing_files:
                logger.info(f"Encontrados {len(existing_files)} arquivo(s) para processar")
                for file_path in existing_files:
                    try:
                        # Verificar se arquivo não está em output (já processado)
                        output_file = output_folder / f"{file_path.stem}_ocr{file_path.suffix}"
                        if output_file.exists():
                            logger.info(f"Arquivo já processado (ignorado): {file_path.name}")
                            # Mover para processed se ainda estiver em input
                            try:
                                processed_file = FOLDERS['processed'] / file_path.name
                                if not processed_file.exists():
                                    file_path.rename(processed_file)
                                    logger.debug(f"Arquivo movido para processed: {file_path.name}")
                            except:
                                pass
                            continue
                        
                        logger.info(f"Processando arquivo existente: {file_path.name}")
                        # Processar com output específico
                        self.processor.process_file(file_path, output_folder)
                    except Exception as e:
                        logger.error(f"Erro ao processar {file_path.name}: {e}")
            else:
                logger.info("Nenhum arquivo encontrado na pasta")
            
            # Criar handler e observer para esta pasta
            event_handler = PDFHandler(self.processor, input_folder, output_folder)
            self.observer.schedule(
                event_handler,
                str(input_folder),
                recursive=self.config['watch_recursive']
            )
        
        logger.info("Aguardando novos arquivos PDF...")
        
        # Iniciar observer
        self.observer.start()
        
        try:
            # Manter processo rodando
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            logger.info("Interrompido pelo usuário")
            self.stop()
    
    def stop(self):
        """Para o monitoramento."""
        if self.observer:
            self.observer.stop()
            self.observer.join()
            logger.info("Monitoramento parado")


def main():
    """Função principal."""
    watcher = OCRWatcher()
    watcher.start()


if __name__ == '__main__':
    main()

