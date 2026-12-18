#!/usr/bin/env bash
set -eu
export SPARK_MASTER_HOST=hadoop-master SPARK_WORKER_CORES=1 SPARK_WORKER_MEMORY=1g
if [[ $(hostname) == hadoop-master ]]; then
    if [[ ! -e /storage/name ]]; then
        hdfs namenode -format -nonInteractive
    fi
    hdfs --daemon start namenode
    hdfs --daemon start secondarynamenode
    yarn --daemon start resourcemanager
    exec spark-class org.apache.spark.deploy.master.Master --host hadoop-master --port 7077 --webui-port 8080
else
    until curl -fsS http://hadoop-master:9870/ >/dev/null 2>&1; do sleep 2; done
    hdfs --daemon start datanode
    yarn --daemon start nodemanager
    until curl -fsS http://hadoop-master:8080/json/ >/dev/null 2>&1; do sleep 2; done
    exec spark-class org.apache.spark.deploy.worker.Worker --cores 1 --memory 1g spark://hadoop-master:7077
fi
