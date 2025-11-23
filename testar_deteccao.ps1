# Script para testar detecção automática
Write-Host "========================================" -ForegroundColor Cyan
Write-Host "TESTE DE DETECCAO AUTOMATICA" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Adicionar Tesseract ao PATH
$env:Path += ";C:\Program Files\Tesseract-OCR"

# Verificar se watchdog está rodando
$processos = Get-Process python -ErrorAction SilentlyContinue
if (-not $processos) {
    Write-Host "[ERRO] Watchdog NAO esta rodando!" -ForegroundColor Red
    Write-Host "Execute: python ocr_watcher.py" -ForegroundColor Yellow
    Read-Host "Pressione Enter para sair"
    exit
}

Write-Host "[OK] Watchdog esta rodando" -ForegroundColor Green
Write-Host ""

# Limpar pasta input
Write-Host "Limpando pasta input..." -ForegroundColor Yellow
Get-ChildItem "input\*.pdf" -ErrorAction SilentlyContinue | Remove-Item -Force
Start-Sleep -Seconds 1

# Copiar arquivo de teste
$arquivoTeste = "teste_deteccao_$(Get-Date -Format 'HHmmss').pdf"
Copy-Item "processed\rial imoveis.pdf" "input\$arquivoTeste" -Force

Write-Host ""
Write-Host "Arquivo copiado: $arquivoTeste" -ForegroundColor Green
Write-Host "Aguardando deteccao e processamento..." -ForegroundColor Yellow
Write-Host ""

# Monitorar logs
$inicio = Get-Date
$timeout = 30
$processado = $false

for ($i = 0; $i -lt $timeout; $i++) {
    Start-Sleep -Seconds 1
    
    # Verificar se foi processado
    $outputFile = "output\$($arquivoTeste -replace '\.pdf$', '_ocr.pdf')"
    if (Test-Path $outputFile) {
        Write-Host "[OK] Arquivo processado com sucesso!" -ForegroundColor Green
        Write-Host "Resultado: $outputFile" -ForegroundColor Cyan
        $processado = $true
        break
    }
    
    # Mostrar progresso
    if ($i % 5 -eq 0) {
        Write-Host "Aguardando... ($i segundos)" -ForegroundColor Gray
    }
}

if (-not $processado) {
    Write-Host ""
    Write-Host "[ERRO] Arquivo nao foi processado apos $timeout segundos" -ForegroundColor Red
    Write-Host "Verifique os logs: logs\ocr_processor.log" -ForegroundColor Yellow
}

Write-Host ""
Write-Host "Ultimos logs:" -ForegroundColor Cyan
Get-Content "logs\ocr_processor.log" -Tail 5

Write-Host ""
Read-Host "Pressione Enter para sair"

