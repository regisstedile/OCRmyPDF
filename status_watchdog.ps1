# Script rápido para verificar status
$processos = Get-Process python -ErrorAction SilentlyContinue
if ($processos) {
    Write-Host "[OK] Watchdog RODANDO" -ForegroundColor Green
    Write-Host "Processos: $($processos.Count)" -ForegroundColor Cyan
} else {
    Write-Host "[ERRO] Watchdog NAO esta rodando!" -ForegroundColor Red
    Write-Host "Execute: INICIAR_WATCHDOG.bat" -ForegroundColor Yellow
}

$arquivos = Get-ChildItem "input\*.pdf" -ErrorAction SilentlyContinue
if ($arquivos) {
    Write-Host "Arquivos na pasta input/: $($arquivos.Count)" -ForegroundColor Cyan
} else {
    Write-Host "Pasta input/ vazia" -ForegroundColor Gray
}

