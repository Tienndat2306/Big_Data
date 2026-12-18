#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/tuan4"
export PIG_HOME="$HOME/pig-0.18.0"
if [[ ! -x "$PIG_HOME/bin/pig" ]]; then
  file=pig-0.18.0.tar.gz
  if [[ ! -s "$file" ]]; then
    for mirror in https://dlcdn.apache.org https://downloads.apache.org https://archive.apache.org/dist; do
      if curl -fL --connect-timeout 15 --retry 2 "$mirror/pig/pig-0.18.0/$file" -o "$file.part" && tar tzf "$file.part" >/dev/null; then
        mv "$file.part" "$file"
        break
      fi
    done
  fi
  tar xzf "$file" -C "$HOME"
fi
mkdir -p conf
cp /opt/hadoop/etc/hadoop/*xml conf/
cp mapred-site.xml conf/
export HADOOP_CONF_DIR="$PWD/conf" YARN_CONF_DIR="$PWD/conf"
export HADOOP_MAPRED_HOME=/opt/hadoop PIG_CLASSPATH="$PWD/conf"
export PATH="$PIG_HOME/bin:$PATH"
pig -version
yarn node -list
hdfs dfs -ls /dataexpo/input
outputs=(out_month_delay out_top5_carrier out_top10_origin out_month_rate)
for name in "${outputs[@]}"; do
  if hdfs dfs -test -e "/dataexpo/$name"; then
    echo "Already exists: /dataexpo/$name. Use -Collect if complete."
    exit 1
  fi
done
stage="/dataexpo/run_$(date +%s)"
hdfs dfs -mkdir "$stage"
pig -x mapreduce -param OUT="$stage" -f tuan4.pig
for name in "${outputs[@]}"; do
  hdfs dfs -test -e "$stage/$name/_SUCCESS"
done
for name in "${outputs[@]}"; do
  hdfs dfs -mv "$stage/$name" "/dataexpo/$name"
done
hdfs dfs -rmdir "$stage"
