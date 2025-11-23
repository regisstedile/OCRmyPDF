# 🚀 Guia Rápido - OCR Automático

## ✅ Verificar se está funcionando

Execute este comando para testar:
```powershell
.\testar_deteccao.ps1
```

## 🔧 Iniciar o Watchdog

### Opção 1: Script Automático (Recomendado)
Duplo clique em: **`INICIAR_WATCHDOG.bat`**

### Opção 2: PowerShell
```powershell
.\iniciar_watchdog.ps1
```

### Opção 3: Linha de Comando
```bash
python ocr_watcher.py
```

## ⚠️ IMPORTANTE

**O watchdog DEVE estar rodando para detectar arquivos automaticamente!**

### Como saber se está rodando:
```powershell
Get-Process python
```

Se aparecer processos Python, está rodando ✅

### Se não estiver rodando:
1. Execute `INICIAR_WATCHDOG.bat`
2. Deixe a janela aberta (ou minimize)
3. Coloque PDFs na pasta `input/`

## 📁 Como usar

1. **Certifique-se que o watchdog está rodando**
2. **Coloque PDFs na pasta `input/`**
3. **Aguarde alguns segundos** (geralmente 10-15 segundos)
4. **Resultado aparecerá em `output/`**

## 🔍 Verificar Status

```powershell
.\verificar_watchdog.ps1
```

Este script mostra:
- Se o watchdog está rodando
- Arquivos na pasta input/
- Últimos logs

## 🐛 Problemas Comuns

### Arquivo não é processado
1. Verifique se o watchdog está rodando: `Get-Process python`
2. Se não estiver, execute: `INICIAR_WATCHDOG.bat`
3. Verifique os logs: `logs\ocr_processor.log`

### Watchdog para de funcionar
- Reinicie: Pare todos os processos Python e inicie novamente
- Verifique se há erros nos logs

### Arquivo detectado mas não processado
- Verifique se Tesseract está instalado: `tesseract --version`
- Verifique se Ghostscript está instalado (opcional mas recomendado)

## 📊 Monitorar em Tempo Real

Para ver os logs em tempo real:
```powershell
Get-Content logs\ocr_processor.log -Tail 20 -Wait
```

## 🎯 Teste Rápido

Execute sempre que quiser testar:
```powershell
.\testar_deteccao.ps1
```

Este script:
- Verifica se watchdog está rodando
- Coloca um arquivo de teste na pasta
- Monitora o processamento
- Mostra o resultado

