# Script PowerShell para iniciar o OCR Watchdog
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "Iniciando OCR Watchdog" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Adicionar Tesseract ao PATH
$env:Path += ";C:\Program Files\Tesseract-OCR"

# Verificar se já está rodando
$processos = Get-Process python -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowTitle -like "*ocr_watcher*" -or 
    (Get-WmiObject Win32_Process -Filter "ProcessId = $($_.Id)").CommandLine -like "*ocr_watcher*"
}

if ($processos) {
    Write-Host "[AVISO] Watchdog ja esta rodando!" -ForegroundColor Yellow
    Write-Host "Processos encontrados:" -ForegroundColor Yellow
    $processos | Select-Object Id, ProcessName, StartTime | Format-Table
    Read-Host "Pressione Enter para sair"
    exit
}

Write-Host "Iniciando watchdog..." -ForegroundColor Green

# Iniciar em nova janela minimizada
$scriptPath = Join-Path $PSScriptRoot "ocr_watcher.py"
Start-Process python -ArgumentList "`"$scriptPath`"" -WindowStyle Minimized

Start-Sleep -Seconds 3

# Verificar se iniciou
$novoProcesso = Get-Process python -ErrorAction SilentlyContinue | Where-Object {
    $_.StartTime -gt (Get-Date).AddSeconds(-5)
}

if ($novoProcesso) {
    Write-Host ""
    Write-Host "[OK] Watchdog iniciado com sucesso!" -ForegroundColor Green
    Write-Host ""
    Write-Host "O sistema esta monitorando a pasta input/" -ForegroundColor Cyan
    Write-Host "Coloque PDFs na pasta e eles serao processados automaticamente." -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Para verificar o status, execute:" -ForegroundColor Yellow
    Write-Host "  Get-Process python" -ForegroundColor White
    Write-Host ""
    Write-Host "Para parar o watchdog:" -ForegroundColor Yellow
    Write-Host "  Stop-Process -Name python" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "[ERRO] Falha ao iniciar o watchdog." -ForegroundColor Red
    Write-Host "Verifique se Python esta instalado." -ForegroundColor Red
}

Write-Host ""
Read-Host "Pressione Enter para sair"

