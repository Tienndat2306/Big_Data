#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ~/ketqua
upload() {
    if hdfs dfs -test -e "$2"; then
        if [[ $(stat -c %s "$1") != $(hdfs dfs -stat %b "$2") ]]; then
            echo "Khác kích thước, kiểm tra tệp đã có trên HDFS: $2" >&2
            exit 1
        fi
    else
        hdfs dfs -put "$1" "$2"
    fi
}
case "$1" in
1)
    {
        hostname
        jps
        hdfs dfsadmin -report
        yarn node -list
        curl -fsS http://hadoop-master:8080/json/ | python3 -m json.tool
    } 2>&1 | tee ~/ketqua/bai1.txt
    ;;
2)
    python3 download.py
    hdfs dfs -mkdir -p /dataexpo/input
    for y in {1987..1996}; do
        upload "$HOME/dataexpo/$y.csv" "/dataexpo/input/$y.csv"
    done
    {
        hdfs dfs -ls -h /dataexpo/input
        hdfs dfs -stat '1987.csv %b bytes, block size %o, replication %r' /dataexpo/input/1987.csv
        hdfs fsck /dataexpo/input/1987.csv -files -blocks -locations
    } 2>&1 | tee ~/ketqua/bai2.txt
    ;;
3)
    hdfs dfs -mkdir -p /dataexpo
    upload wordcount_in.txt /dataexpo/wordcount_in.txt
    hdfs dfs -cat /dataexpo/wordcount_in.txt | cmp - wordcount_in.txt
    spark-submit --master spark://hadoop-master:7077 --conf spark.driver.host=hadoop-master \
        --executor-cores 1 --total-executor-cores 2 --executor-memory 512m \
        wordCount.py 120 2>&1 | tee ~/ketqua/bai3.txt
    ;;
*) exit 2 ;;
esac
