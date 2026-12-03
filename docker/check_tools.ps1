Write-Host "================================" -ForegroundColor Cyan
Write-Host "Big Data Ecosystem Status Check" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

Write-Host "Running Containers:" -ForegroundColor Yellow
Write-Host "-------------------" -ForegroundColor Yellow
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.Ports}}"
Write-Host ""

$containers = @{
    "namenode" = "HDFS Namenode (port 9870)"
    "datanode" = "HDFS Datanode (port 9864)"
    "resourcemanager" = "YARN ResourceManager (port 8088)"
    "nodemanager" = "YARN NodeManager (port 8042)"
    "historyserver" = "MapReduce History Server (port 8188)"
    "hive-metastore" = "Hive Metastore (port 9083)"
    "hive-server" = "Hive Server (port 10000)"
    "hbase-master" = "HBase Master (port 16010)"
    "hbase-regionserver" = "HBase RegionServer (port 16030)"
    "spark-master" = "Spark Master (port 8080)"
    "spark-worker" = "Spark Worker (port 8081)"
    "zeppelin" = "Zeppelin Notebook (port 8082)"
    "jupyter" = "Jupyter Lab (port 8888)"
    "kafka" = "Kafka Broker (port 9092)"
    "kafka-ui" = "Kafka UI (port 8090)"
    "airflow-webserver" = "Airflow UI (port 8083)"
}

Write-Host "Available Tools:" -ForegroundColor Yellow
Write-Host "----------------" -ForegroundColor Yellow

foreach ($container in $containers.Keys) {
    $status = docker ps --filter "name=$container" --format "{{.Status}}" 2>$null
    if ($status) {
        Write-Host "✓ $($containers[$container])" -ForegroundColor Green
    } else {
        Write-Host "✗ $($containers[$container])" -ForegroundColor Red
    }
}

Write-Host ""
Write-Host "Quick Access:" -ForegroundColor Yellow
Write-Host "-------------" -ForegroundColor Yellow

$running_containers = docker ps --format "{{.Names}}" 2>$null

if ($running_containers -contains "namenode") {
    Write-Host "HDFS:      docker exec -it namenode bash" -ForegroundColor Cyan
}
if ($running_containers -contains "hive-server") {
    Write-Host "Hive:      docker exec -it hive-server bash" -ForegroundColor Cyan
}
if ($running_containers -contains "hbase-master") {
    Write-Host "HBase:     docker exec -it hbase-master bash" -ForegroundColor Cyan
}
if ($running_containers -contains "spark-master") {
    Write-Host "Spark:     docker exec -it spark-master bash" -ForegroundColor Cyan
}
if ($running_containers -contains "kafka") {
    Write-Host "Kafka:     docker exec -it kafka bash" -ForegroundColor Cyan
}

Write-Host ""
Write-Host "Web Interfaces:" -ForegroundColor Yellow
Write-Host "---------------" -ForegroundColor Yellow

$web_services = @(
    @{Name="HDFS Namenode"; Port="9870"; Container="namenode"},
    @{Name="YARN ResourceManager"; Port="8088"; Container="resourcemanager"},
    @{Name="MapReduce History"; Port="8188"; Container="historyserver"},
    @{Name="Spark Master"; Port="8080"; Container="spark-master"},
    @{Name="Spark Worker"; Port="8081"; Container="spark-worker"},
    @{Name="Zeppelin"; Port="8082"; Container="zeppelin"},
    @{Name="Jupyter Lab"; Port="8888"; Container="jupyter"},
    @{Name="Kafka UI"; Port="8090"; Container="kafka-ui"},
    @{Name="Airflow"; Port="8083"; Container="airflow-webserver"},
    @{Name="Hive Server"; Port="10002"; Container="hive-server"},
    @{Name="HBase Master"; Port="16010"; Container="hbase-master"}
)

foreach ($service in $web_services) {
    if ($running_containers -contains $service.Container) {
        Write-Host "✓ $($service.Name): http://localhost:$($service.Port)" -ForegroundColor Green
    }
}

Write-Host ""
Write-Host "To start full stack:" -ForegroundColor Yellow
Write-Host "  docker-compose -f docker-compose-full.yml up -d" -ForegroundColor Cyan
Write-Host ""
Write-Host "To start minimal HDFS only:" -ForegroundColor Yellow
Write-Host "  docker-compose up -d" -ForegroundColor Cyan
Write-Host ""
