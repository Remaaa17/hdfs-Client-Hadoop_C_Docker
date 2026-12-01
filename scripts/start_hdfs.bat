@echo off
title HDFS Startup Script

echo ========================================
echo Starting HDFS Cluster
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/4] Starting Docker containers...
docker-compose up -d namenode datanode

echo.
echo [2/4] Waiting for HDFS initialization (60 seconds)...
timeout /t 60 /nobreak >nul

echo.
echo [3/4] Verifying cluster health...
docker exec namenode hdfs dfsadmin -report

echo.
echo [4/4] Testing basic operations...
docker exec namenode hdfs dfs -mkdir -p /user
docker exec namenode hdfs dfs -ls /

echo.
echo ========================================
echo HDFS is ready!
echo ========================================
echo.
echo You can now run: python src\main.py
echo.
pause
