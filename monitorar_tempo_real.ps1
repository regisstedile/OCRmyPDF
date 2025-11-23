# Monitor em tempo real do OCR Watchdog
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "MONITOR OCR WATCHDOG - Tempo Real" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Adicionar Tesseract ao PATH
$env:Path += ";C:\Program Files\Tesseract-OCR"

# Verificar se watchdog está rodando
$processos = Get-Process python -ErrorAction SilentlyContinue
if (-not $processos) {
    Write-Host "[ERRO] Watchdog NAO esta rodando!" -ForegroundColor Red
    Write-Host "Iniciando watchdog..." -ForegroundColor Yellow
    Start-Process python -ArgumentList "ocr_watcher.py" -WindowStyle Minimized
    Start-Sleep -Seconds 3
    Write-Host "[OK] Watchdog iniciado" -ForegroundColor Green
} else {
    Write-Host "[OK] Watchdog esta rodando" -ForegroundColor Green
}

Write-Host ""
Write-Host "Monitorando pasta input/ em tempo real..." -ForegroundColor Yellow
Write-Host "Coloque um PDF na pasta input/ para testar" -ForegroundColor Cyan
Write-Host "Pressione Ctrl+C para parar" -ForegroundColor Gray
Write-Host ""

$logFile = "logs\ocr_processor.log"
$ultimaLinha = 0

while ($true) {
    if (Test-Path $logFile) {
        $linhas = Get-Content $logFile -ErrorAction SilentlyContinue
        $novasLinhas = $linhas | Select-Object -Skip $ultimaLinha
        
        foreach ($linha in $novasLinhas) {
            if ($linha -match "Evento detectado|Novo arquivo|Processamento concluido|Processado com sucesso") {
                $timestamp = if ($linha -match "(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})") { $matches[1] } else { "" }
                $mensagem = $linha -replace ".*INFO - ", "" -replace ".*ERROR - ", "" -replace ".*WARNING - ", ""
                
                if ($linha -match "Evento detectado") {
                    Write-Host "[$timestamp] 🔔 $mensagem" -ForegroundColor Yellow
                } elseif ($linha -match "Novo arquivo detectado") {
                    Write-Host "[$timestamp] ✅ $mensagem" -ForegroundColor Green
                } elseif ($linha -match "Processado com sucesso") {
                    Write-Host "[$timestamp] ✓ $mensagem" -ForegroundColor Green
                } elseif ($linha -match "Processamento concluido") {
                    Write-Host "[$timestamp] 🎉 $mensagem" -ForegroundColor Cyan
                }
            }
        }
        
        $ultimaLinha = $linhas.Count
    }
    
    Start-Sleep -Seconds 1
}

