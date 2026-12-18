param([switch]$Collect)
$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
function Invoke-Cluster {
    docker compose -f ../Tuan3/compose.yaml @args
    if ($LASTEXITCODE -ne 0) { throw "Docker failed: $args" }
}
Invoke-Cluster up -d --no-build
$master='hadoop-master'
Invoke-Cluster exec -T $master mkdir -p /home/hadoopuser/tuan4
if (!$Collect) {
    foreach ($file in 'pig.sh','mapred-site.xml','tuan4.pig','pig-0.18.0.tar.gz') {
        if (Test-Path $file) {
            Invoke-Cluster cp $file "hadoop-master:/home/hadoopuser/tuan4/$file"
        }
    }
    Invoke-Cluster exec -T $master bash -c 'cd ~/tuan4 && set -o pipefail && bash pig.sh 2>&1 | tee pig.log' | Tee-Object -FilePath pig.log
}
$run=Get-Date -Format yyyyMMdd_HHmmss
$dest="pig_results/$run"
New-Item -Type Directory -Force $dest | Out-Null
Invoke-Cluster exec -T $master mkdir -p "/home/hadoopuser/pig_results/$run"
foreach ($name in 'out_month_delay','out_top5_carrier','out_top10_origin','out_month_rate') {
    Invoke-Cluster exec -T $master hdfs dfs -cat "/dataexpo/$name/part-*" | Tee-Object -FilePath "$dest/$name.txt"
    Invoke-Cluster exec -T $master hdfs dfs -get "/dataexpo/$name" "/home/hadoopuser/pig_results/$run/"
    Invoke-Cluster cp "hadoop-master:/home/hadoopuser/pig_results/$run/$name" "$dest/"
}
python -X utf8 bieu_do.py $dest
if ($LASTEXITCODE) { throw 'Chart failed' }
python -X utf8 bao_cao.py $dest
if ($LASTEXITCODE) { throw 'Report failed' }
