Write-Host "================================" -ForegroundColor Cyan
Write-Host "Stopping All Big Data Services" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Stopping containers..." -ForegroundColor Yellow
docker-compose down

Write-Host ""
Write-Host "All services stopped!" -ForegroundColor Green
Write-Host ""
Write-Host "To start again, run:" -ForegroundColor Yellow
Write-Host "  .\start-all-services.ps1" -ForegroundColor Cyan
