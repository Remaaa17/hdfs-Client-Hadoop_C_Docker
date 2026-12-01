# Fix Docker HDFS hostname resolution
# Run as Administrator

Write-Host "Fixing Docker HDFS hostname resolution..." -ForegroundColor Green

# Add hosts entries
$hostsFile = "C:\Windows\System32\drivers\etc\hosts"
$entries = @"

# Docker HDFS
127.0.0.1 namenode
127.0.0.1 datanode
"@

# Check if entries already exist
$hostsContent = Get-Content $hostsFile -Raw
if ($hostsContent -notmatch "datanode") {
    Write-Host "Adding namenode and datanode to hosts file..." -ForegroundColor Yellow
    Add-Content -Path $hostsFile -Value $entries
    Write-Host "[OK] Hosts file updated" -ForegroundColor Green
} else {
    Write-Host "[OK] Hosts entries already exist" -ForegroundColor Green
}

# Restart Docker containers
Write-Host "`nRestarting HDFS containers..." -ForegroundColor Yellow
docker-compose -f "C:\Users\Cairo Lap\OneDrive\Desktop\big_data\docker-compose.yml" restart namenode datanode

Write-Host "`nWaiting for HDFS to start (30 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

# Test connection
Write-Host "`nTesting HDFS connection..." -ForegroundColor Yellow
try {
    $response = Invoke-WebRequest -Uri "http://localhost:9870/webhdfs/v1/?op=LISTSTATUS" -UseBasicParsing
    if ($response.StatusCode -eq 200) {
        Write-Host "[OK] HDFS is accessible!" -ForegroundColor Green
    }
} catch {
    Write-Host "[ERROR] Cannot connect to HDFS" -ForegroundColor Red
}

Write-Host "`nDone! Now run: python hdfs_gui_client.py" -ForegroundColor Green
Write-Host "`nPress any key to exit..."
$null = $Host.UI.RawUI.ReadKey("NoEcho,IncludeKeyDown")
