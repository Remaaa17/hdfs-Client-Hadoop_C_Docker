Write-Host "================================" -ForegroundColor Cyan
Write-Host "Pulling All Hadoop Ecosystem Images" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""

$images = @(
    @{Name="Hadoop Namenode"; Image="bde2020/hadoop-namenode:2.0.0-hadoop3.2.1-java8"},
    @{Name="Hadoop Datanode"; Image="bde2020/hadoop-datanode:2.0.0-hadoop3.2.1-java8"},
    @{Name="Hadoop ResourceManager"; Image="bde2020/hadoop-resourcemanager:2.0.0-hadoop3.2.1-java8"},
    @{Name="Hadoop NodeManager"; Image="bde2020/hadoop-nodemanager:2.0.0-hadoop3.2.1-java8"},
    @{Name="Hadoop HistoryServer"; Image="bde2020/hadoop-historyserver:2.0.0-hadoop3.2.1-java8"},
    @{Name="Hive Metastore DB"; Image="bde2020/hive-metastore-postgresql:2.3.0"},
    @{Name="Hive Server"; Image="bde2020/hive:2.3.2-postgresql-metastore"},
    @{Name="HBase Master"; Image="bde2020/hbase-master:1.0.0-hbase1.2.6"},
    @{Name="HBase RegionServer"; Image="bde2020/hbase-regionserver:1.0.0-hbase1.2.6"},
    @{Name="Spark Master"; Image="bde2020/spark-master:3.3.0-hadoop3.3"},
    @{Name="Spark Worker"; Image="bde2020/spark-worker:3.3.0-hadoop3.3"},
    @{Name="Zeppelin Notebook"; Image="bde2020/zeppelin:0.0.1"},
    @{Name="Kafka"; Image="apache/kafka:latest"},
    @{Name="Kafka UI"; Image="provectuslabs/kafka-ui:latest"},
    @{Name="PostgreSQL"; Image="postgres:13"},
    @{Name="Airflow"; Image="apache/airflow:2.8.0-python3.11"}
)

$total = $images.Count
$current = 0

foreach ($img in $images) {
    $current++
    Write-Host "[$current/$total] Pulling $($img.Name)..." -ForegroundColor Yellow
    
    docker pull $img.Image 2>&1 | Out-Null
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "  ✓ $($img.Name) pulled successfully" -ForegroundColor Green
    } else {
        Write-Host "  ✗ $($img.Name) failed" -ForegroundColor Red
    }
    Write-Host ""
}

Write-Host "================================" -ForegroundColor Cyan
Write-Host "Pull Complete" -ForegroundColor Cyan
Write-Host "================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "Checking downloaded images..." -ForegroundColor Yellow
docker images --format "table {{.Repository}}\t{{.Tag}}\t{{.Size}}"
