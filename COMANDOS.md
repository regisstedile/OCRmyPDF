# 📋 Comandos para Rodar o Projeto

## 🚀 Iniciar o Watchdog (Monitoramento Automático)

### Windows - Forma Mais Fácil
**Duplo clique em:**
```
INICIAR_WATCHDOG.bat
```

### PowerShell
```powershell
.\iniciar_watchdog.ps1
```

### Linha de Comando
```bash
python ocr_watcher.py
```

**OU com Tesseract no PATH:**
```bash
python -m ocr_watcher
```

## ✅ Verificar se Está Rodando

### PowerShell
```powershell
.\status_watchdog.ps1
```

### Comando Direto
```powershell
Get-Process python
```

**Se aparecer processos Python = Está rodando ✅**

## 👀 Monitorar em Tempo Real

```powershell
.\monitorar_tempo_real.ps1
```

## 🧪 Testar Detecção Automática

```powershell
.\testar_deteccao.ps1
```

## 📄 Processar Arquivo Manualmente

### Script Python
```bash
python processar_arquivo.py
```

### Código Python
```python
from ocr_processor import OCRProcessor
from pathlib import Path

processor = OCRProcessor()
file_path = Path('input/meu_arquivo.pdf')
processor.process_file(file_path)
```

## 📊 Ver Logs

### Últimas 20 linhas
```powershell
Get-Content logs\ocr_processor.log -Tail 20
```

### Monitorar em tempo real
```powershell
Get-Content logs\ocr_processor.log -Tail 20 -Wait
```

### Ver tudo
```powershell
Get-Content logs\ocr_processor.log
```

## 🔧 Parar o Watchdog

```powershell
Get-Process python | Stop-Process -Force
```

## 🧹 Limpar Pastas

### Limpar input
```powershell
Remove-Item input\*.pdf -Force
```

### Limpar output
```powershell
Remove-Item output\*.pdf -Force
```

### Limpar processed
```powershell
Remove-Item processed\*.pdf -Force
```

## 📦 Instalar Dependências

```bash
python -m pip install -r requirements.txt
```

## ✅ Testar Instalação

```bash
python test_installation.py
```

## 🔄 Fluxo Completo de Uso

### 1. Iniciar Watchdog
```powershell
.\INICIAR_WATCHDOG.bat
```
*(Ou duplo clique no arquivo)*

### 2. Verificar Status
```powershell
.\status_watchdog.ps1
```

### 3. Colocar PDFs
- Coloque PDFs na pasta `input/`
- Aguarde 10-15 segundos
- Resultado aparecerá em `output/`

### 4. Monitorar (Opcional)
```powershell
.\monitorar_tempo_real.ps1
```

## 📝 Resumo dos Comandos Principais

| Ação | Comando |
|------|---------|
| **Iniciar Watchdog** | `INICIAR_WATCHDOG.bat` (duplo clique) ou `python ocr_watcher.py` |
| **Verificar Status** | `.\status_watchdog.ps1` |
| **Testar Detecção** | `.\testar_deteccao.ps1` |
| **Monitorar Tempo Real** | `.\monitorar_tempo_real.ps1` |
| **Ver Logs** | `Get-Content logs\ocr_processor.log -Tail 20` |
| **Parar Watchdog** | `Get-Process python \| Stop-Process -Force` |
| **Processar Manual** | `python processar_arquivo.py` |

## 🎯 Comando Mais Importante

**Para usar o sistema, você só precisa de UM comando:**

```powershell
.\INICIAR_WATCHDOG.bat
```

*(Ou duplo clique no arquivo)*

Depois disso, apenas coloque PDFs na pasta `input/` e eles serão processados automaticamente!

