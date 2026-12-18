param([ValidateSet('1','2','3','all')][string]$Bai='all')
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
New-Item -ItemType Directory -Force -Path dataexpo,ketqua | Out-Null
function Invoke-LabCompose {
    docker compose @args
    if ($LASTEXITCODE -ne 0) { throw "Docker Compose failed: $args" }
}
Invoke-LabCompose build hadoop-master
Invoke-LabCompose up -d --no-build
$ready = $false
for ($i=0; $i -lt 90; $i++) {
    try {
        $spark = Invoke-RestMethod 'http://localhost:8080/json/' -TimeoutSec 3
        $yarn = Invoke-RestMethod 'http://localhost:8088/ws/v1/cluster/metrics' -Headers @{Accept='application/json'} -TimeoutSec 3
        $dfs = Invoke-RestMethod 'http://localhost:9870/jmx?qry=Hadoop:service=NameNode,name=FSNamesystemState' -TimeoutSec 3
        if ($spark.aliveworkers -eq 2 -and $yarn.clusterMetrics.activeNodes -eq 2 -and $dfs.beans[0].NumLiveDataNodes -eq 2) {
            $ready = $true
            break
        }
    } catch { Write-Verbose $_ }
    Start-Sleep -Seconds 3
}
if (!$ready) { throw 'Cluster not ready. Run docker compose logs' }
Invoke-LabCompose exec -T hadoop-master hdfs dfsadmin -safemode wait
if ($Bai -in '1','all') {
    foreach ($worker in 'hadoop-slave1','hadoop-slave2') {
        Write-Output $worker
        Invoke-LabCompose exec -T $worker jps | Tee-Object -FilePath "ketqua/$worker.txt"
    }
    Invoke-LabCompose exec -T hadoop-master bash bai.sh 1
}
if ($Bai -in '2','all') { Invoke-LabCompose exec -T hadoop-master bash bai.sh 2 }
if ($Bai -in '3','all') { Invoke-LabCompose exec -T hadoop-master bash bai.sh 3 }
