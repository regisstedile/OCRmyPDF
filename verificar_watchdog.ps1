# Script para verificar e iniciar o watchdog
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Verificando Status do OCR Watchdog" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Adicionar Tesseract ao PATH
$env:Path += ";C:\Program Files\Tesseract-OCR"

# Verificar se está rodando
$processos = Get-Process python -ErrorAction SilentlyContinue
if ($processos) {
    Write-Host "[OK] Watchdog esta rodando!" -ForegroundColor Green
    Write-Host "Processos encontrados:" -ForegroundColor Yellow
    $processos | Select-Object Id, ProcessName, StartTime | Format-Table
    Write-Host ""
    Write-Host "Para parar: Get-Process python | Stop-Process -Force" -ForegroundColor Yellow
} else {
    Write-Host "[AVISO] Watchdog NAO esta rodando!" -ForegroundColor Red
    Write-Host ""
    Write-Host "Iniciando watchdog..." -ForegroundColor Yellow
    Start-Process python -ArgumentList "ocr_watcher.py" -WindowStyle Minimized
    Start-Sleep -Seconds 3
    
    $novoProcesso = Get-Process python -ErrorAction SilentlyContinue
    if ($novoProcesso) {
        Write-Host "[OK] Watchdog iniciado com sucesso!" -ForegroundColor Green
    } else {
        Write-Host "[ERRO] Falha ao iniciar watchdog" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Arquivos na pasta input/:" -ForegroundColor Cyan
Get-ChildItem "input" -Filter "*.pdf" -ErrorAction SilentlyContinue | Select-Object Name, Length, LastWriteTime | Format-Table

Write-Host ""
Write-Host "Ultimos logs:" -ForegroundColor Cyan
Get-Content "logs\ocr_processor.log" -Tail 5 -ErrorAction SilentlyContinue

Write-Host ""
Read-Host "Pressione Enter para sair"

