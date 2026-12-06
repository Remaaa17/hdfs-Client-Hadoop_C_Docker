Write-Host "================================" -ForegroundColor Cyan
Write-Host "Starting All Big Data Services" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Services to start:" -ForegroundColor Yellow
Write-Host "  - HDFS (NameNode + DataNode)" -ForegroundColor White
Write-Host "  - YARN (ResourceManager + NodeManager + HistoryServer)" -ForegroundColor White
Write-Host "  - HBase (Master + RegionServer + ZooKeeper)" -ForegroundColor White
Write-Host ""

Write-Host "Starting containers..." -ForegroundColor Yellow
docker-compose up -d namenode datanode resourcemanager nodemanager historyserver hbase-master hbase-regionserver

Write-Host ""
Write-Host "Waiting for services to initialize (30 seconds)..." -ForegroundColor Yellow
Start-Sleep -Seconds 30

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Service Status" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"

Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "JPS Processes" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "NameNode:" -ForegroundColor Yellow
docker exec namenode jps 2>$null
Write-Host ""

Write-Host "DataNode:" -ForegroundColor Yellow
docker exec datanode jps 2>$null
Write-Host ""

Write-Host "ResourceManager:" -ForegroundColor Yellow
docker exec resourcemanager jps 2>$null
Write-Host ""

Write-Host "NodeManager:" -ForegroundColor Yellow
docker exec nodemanager jps 2>$null
Write-Host ""

Write-Host "HistoryServer:" -ForegroundColor Yellow
docker exec historyserver jps 2>$null
Write-Host ""

Write-Host "HBase Master (includes ZooKeeper):" -ForegroundColor Yellow
docker exec hbase-master jps 2>$null
Write-Host ""

Write-Host "HBase RegionServer:" -ForegroundColor Yellow
docker exec hbase-regionserver jps 2>$null
Write-Host ""

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Web Interfaces" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "HDFS NameNode:        http://localhost:9870" -ForegroundColor Green
Write-Host "YARN ResourceManager: http://localhost:8088" -ForegroundColor Green
Write-Host "MapReduce History:    http://localhost:8188" -ForegroundColor Green
Write-Host "HBase Master:         http://localhost:16010" -ForegroundColor Green
Write-Host ""
Write-Host "================================" -ForegroundColor Cyan
Write-Host "Command Line Access" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "HDFS:  docker exec -it namenode bash" -ForegroundColor Cyan
Write-Host "YARN:  docker exec -it resourcemanager bash" -ForegroundColor Cyan
Write-Host "HBase: docker exec -it hbase-master bash" -ForegroundColor Cyan
Write-Host "       hbase shell" -ForegroundColor Gray
Write-Host ""
Write-Host "All services started successfully!" -ForegroundColor Green
