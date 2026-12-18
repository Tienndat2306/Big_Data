"""Bài 3. Chạy bằng spark-submit trên Spark Standalone."""
import sys
import time
from operator import add
from pyspark import SparkContext

with SparkContext(appName="WordCount-2001230161") as sc:
    path = "hdfs://hadoop-master:9000/dataexpo/wordcount_in.txt"
    print("Master", sc.master, "Application ID", sc.applicationId, flush=True)
    counts = (sc.textFile(path, minPartitions=2)
              .flatMap(lambda line: line.lower().split())
              .map(lambda word: (word, 1))
              .reduceByKey(add))
    for word, count in sorted(counts.collect()):
        print(word, count, sep="\t", flush=True)
    if len(sys.argv) > 1:
        print("Chụp màn hình Executors khi ứng dụng đang chạy.", flush=True)
        time.sleep(int(sys.argv[1]))
