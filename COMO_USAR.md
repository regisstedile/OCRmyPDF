# 📖 Como Usar - OCR Automático

## ⚠️ IMPORTANTE: O Watchdog DEVE estar rodando!

O sistema **NÃO funciona** se o watchdog não estiver rodando.

## 🚀 Iniciar o Sistema (Sempre faça isso primeiro!)

### Opção 1: Duplo Clique (Mais Fácil)
**Duplo clique em:** `INICIAR_WATCHDOG.bat`

**IMPORTANTE:** Mantenha a janela aberta! Não feche!

### Opção 2: PowerShell
```powershell
.\iniciar_watchdog.ps1
```

### Opção 3: Linha de Comando
```bash
python ocr_watcher.py
```

## ✅ Verificar se está Rodando

Execute:
```powershell
.\status_watchdog.ps1
```

Ou:
```powershell
Get-Process python
```

**Se aparecer processos Python = Está rodando ✅**

## 📁 Como Processar Arquivos

1. **Certifique-se que o watchdog está rodando** (veja acima)
2. **Coloque PDFs na pasta `input/`**
3. **Aguarde 10-15 segundos**
4. **Resultado aparecerá em `output/`**

## 👀 Monitorar em Tempo Real

Para ver o que está acontecendo:
```powershell
.\monitorar_tempo_real.ps1
```

Este script mostra:
- 🔔 Quando arquivo é detectado
- ✅ Quando está pronto
- ✓ Quando foi processado

## 🧪 Testar se Está Funcionando

Execute:
```powershell
.\testar_deteccao.ps1
```

Este script testa automaticamente se a detecção está funcionando.

## 📊 Ver Logs

```powershell
Get-Content logs\ocr_processor.log -Tail 20
```

## ❌ Se Não Funcionar

1. **Verifique se watchdog está rodando:**
   ```powershell
   .\status_watchdog.ps1
   ```

2. **Se não estiver, inicie:**
   ```powershell
   .\INICIAR_WATCHDOG.bat
   ```

3. **Teste:**
   ```powershell
   .\testar_deteccao.ps1
   ```

4. **Veja os logs:**
   ```powershell
   Get-Content logs\ocr_processor.log -Tail 20
   ```

## 💡 Dicas Importantes

- ✅ **Sempre verifique se o watchdog está rodando** antes de colocar arquivos
- ✅ **Mantenha a janela do watchdog aberta** (ou minimize, mas não feche)
- ✅ **Aguarde 10-15 segundos** após colocar o arquivo
- ✅ **Use `.\monitorar_tempo_real.ps1`** para ver o que está acontecendo

## 🔄 Fluxo Completo

```
1. Iniciar Watchdog
   ↓
2. Verificar se está rodando
   ↓
3. Colocar PDF em input/
   ↓
4. Aguardar 10-15 segundos
   ↓
5. Verificar output/
```

## 📝 Resumo Rápido

**Para usar:**
1. `INICIAR_WATCHDOG.bat` (duplo clique)
2. Colocar PDFs em `input/`
3. Aguardar
4. Ver resultado em `output/`

**Para verificar:**
- `.\status_watchdog.ps1` - Ver se está rodando
- `.\monitorar_tempo_real.ps1` - Ver em tempo real
- `.\testar_deteccao.ps1` - Testar funcionamento

