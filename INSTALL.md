# Guia de Instalação - OCRmyPDF

## ⚠️ Problema de Compatibilidade

**PaddlePaddle (requerido pelo PaddleOCR) suporta apenas Python até versão 3.11.**

Se você tem Python 3.12 ou superior, você tem duas opções:

### Opção 1: Usar Python 3.11 (Recomendado para PaddleOCR)

1. Instale Python 3.11 de https://www.python.org/downloads/
2. Use Python 3.11 para este projeto:
   ```bash
   py -3.11 -m pip install -r requirements.txt
   ```

### Opção 2: Usar OCRmyPDF como Motor Principal

Se você prefere manter Python 3.14, podemos refatorar para usar OCRmyPDF como motor principal.

## 🚀 Instalação Rápida (Windows)

### Método 1: Script Automático

Execute o arquivo `install_dependencies.bat`:

```bash
install_dependencies.bat
```

### Método 2: Manual

1. **Atualizar pip:**
   ```bash
   python -m pip install --upgrade pip
   ```

2. **Instalar dependências básicas:**
   ```bash
   python -m pip install PyMuPDF Pillow watchdog
   ```

3. **Tentar instalar PaddleOCR:**
   ```bash
   python -m pip install paddleocr
   python -m pip install paddlepaddle
   ```

   Se falhar (Python 3.12+), instale OCRmyPDF:
   ```bash
   python -m pip install ocrmypdf
   ```

4. **Testar instalação:**
   ```bash
   python test_installation.py
   ```

## 📋 Verificar Versão do Python

```bash
python --version
```

- **Python 3.11 ou anterior**: PaddleOCR funcionará
- **Python 3.12+**: Use OCRmyPDF ou instale Python 3.11

## 🔧 Solução de Problemas

### "pip não é reconhecido"

Use `python -m pip` em vez de `pip`:

```bash
python -m pip install nome_do_pacote
```

### "PaddlePaddle não encontrado"

Isso é normal com Python 3.12+. O sistema usará OCRmyPDF automaticamente.

### "Tesseract não encontrado" (se usar OCRmyPDF)

**Windows:**
- Baixe: https://github.com/UB-Mannheim/tesseract/wiki
- Instale e adicione ao PATH

**Linux:**
```bash
sudo apt-get install tesseract-ocr tesseract-ocr-por
```

## ✅ Verificar Instalação

Execute o script de teste:

```bash
python test_installation.py
```

Este script verifica todas as dependências e informa o que está faltando.

