# 🔧 Solução de Problemas - Detecção Automática

## ❌ Problema: Arquivo não é detectado automaticamente

### ✅ Solução Passo a Passo

#### 1. Verificar se o Watchdog está rodando

```powershell
.\status_watchdog.ps1
```

Ou:
```powershell
Get-Process python
```

**Se não aparecer processos Python:**
- Execute: `INICIAR_WATCHDOG.bat`
- **Mantenha a janela aberta** (ou minimize, mas não feche)

#### 2. Testar a Detecção

Execute o teste:
```powershell
.\testar_deteccao.ps1
```

Este script:
- Verifica se watchdog está rodando
- Coloca um arquivo de teste
- Monitora o processamento
- Mostra o resultado

#### 3. Monitorar em Tempo Real

Para ver a detecção em tempo real:
```powershell
.\monitorar_tempo_real.ps1
```

Este script mostra:
- 🔔 Quando um arquivo é detectado
- ✅ Quando está pronto para processar
- ✓ Quando foi processado com sucesso

#### 4. Verificar os Logs

```powershell
Get-Content logs\ocr_processor.log -Tail 20
```

Procure por:
- "Evento detectado" - arquivo foi detectado
- "Novo arquivo detectado e pronto" - arquivo está pronto
- "Processado com sucesso" - processamento concluído

## 🐛 Problemas Comuns

### Watchdog não inicia
- Verifique se Python está instalado: `python --version`
- Verifique se está no diretório correto
- Execute: `python ocr_watcher.py` manualmente

### Arquivo detectado mas não processado
- Verifique se Tesseract está instalado: `tesseract --version`
- Verifique os logs para erros
- Verifique se o arquivo não está corrompido

### Múltiplas instâncias rodando
- Pare todas: `Get-Process python | Stop-Process -Force`
- Inicie apenas uma: `INICIAR_WATCHDOG.bat`

### Arquivo já processado sendo ignorado
- O sistema verifica se já existe em `output/`
- Se quiser reprocessar, delete o arquivo de `output/` primeiro
- Ou renomeie o arquivo em `input/`

## 📋 Checklist de Verificação

Antes de reportar problema, verifique:

- [ ] Watchdog está rodando? (`Get-Process python`)
- [ ] Arquivo está na pasta `input/`?
- [ ] Arquivo é um PDF válido?
- [ ] Tesseract está instalado? (`tesseract --version`)
- [ ] Não há múltiplas instâncias rodando?
- [ ] Verificou os logs? (`logs\ocr_processor.log`)

## 🎯 Teste Rápido

1. Execute: `.\status_watchdog.ps1`
2. Se não estiver rodando: `INICIAR_WATCHDOG.bat`
3. Execute: `.\testar_deteccao.ps1`
4. Se funcionar, o sistema está OK ✅

## 💡 Dicas

- **Sempre verifique se o watchdog está rodando** antes de colocar arquivos
- Use `.\monitorar_tempo_real.ps1` para ver o que está acontecendo
- Os logs mostram tudo que acontece: `logs\ocr_processor.log`
- Arquivos são processados em 10-15 segundos normalmente

