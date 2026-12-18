$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Invoke-SparkLab {
    docker compose -f ../Tuan3/compose.yaml @args
    if ($LASTEXITCODE -ne 0) { throw "Docker failed: $args" }
}
Invoke-SparkLab up -d --no-build
Invoke-SparkLab cp app.py hadoop-master:/tmp/tuan5.py
Invoke-SparkLab exec -T -w /tmp hadoop-master spark-submit --master spark://hadoop-master:7077 --driver-memory 2g --executor-memory 768m --executor-cores 1 --total-executor-cores 2 --conf spark.driver.host=hadoop-master /tmp/tuan5.py docker file:///home/hadoopuser/lab/amazon_metadata.csv
Invoke-SparkLab cp hadoop-master:/tmp/docker.json ./docker.json
Get-Content docker.json
