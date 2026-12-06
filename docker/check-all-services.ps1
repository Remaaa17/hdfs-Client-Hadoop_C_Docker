Write-Host "================================" -ForegroundColor Cyan
Write-Host "Big Data Services Status" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Running Containers:" -ForegroundColor Yellow
docker ps --format "table {{.Names}}\t{{.Image}}\t{{.Status}}"
Write-Host ""

Write-Host "JPS Processes:" -ForegroundColor Yellow
Write-Host "---------------" -ForegroundColor Yellow
Write-Host ""

$containers = @("namenode", "datanode", "resourcemanager", "nodemanager", "historyserver", "hbase-master", "hbase-regionserver")

foreach ($container in $containers) {
    $running = docker ps --filter "name=$container" --format "{{.Names}}" 2>$null
    if ($running) {
        Write-Host "$container" -ForegroundColor Green -NoNewline
        Write-Host ":" -ForegroundColor White
        docker exec $container jps 2>$null | Select-Object -First 5
        Write-Host ""
    } else {
        Write-Host "$container" -ForegroundColor Red -NoNewline
        Write-Host ": Not Running" -ForegroundColor Red
        Write-Host ""
    }
}

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Expected JPS Processes" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "namenode:        NameNode" -ForegroundColor White
Write-Host "datanode:        DataNode" -ForegroundColor White
Write-Host "resourcemanager: ResourceManager" -ForegroundColor White
Write-Host "nodemanager:     NodeManager" -ForegroundColor White
Write-Host "historyserver:   ApplicationHistoryServer" -ForegroundColor White
Write-Host "hbase-master:    HMaster + Main (ZooKeeper)" -ForegroundColor White
Write-Host "hbase-regionserver: HRegionServer" -ForegroundColor White
Write-Host ""
