FROM apache/hadoop:3.3.6 AS hadoop
FROM apache/spark:3.5.3-java17-python3 AS spark
FROM eclipse-temurin:11-jdk-jammy
RUN apt-get update && apt-get install -y --no-install-recommends python3 curl procps && useradd -m -s /bin/bash hadoopuser
ENV HADOOP_HOME=/opt/hadoop SPARK_HOME=/opt/spark HADOOP_CONF_DIR=/opt/hadoop/etc/hadoop PYSPARK_PYTHON=python3
ENV PATH="/opt/hadoop/bin:/opt/spark/bin:${PATH}"
COPY --from=hadoop /opt/hadoop/ /opt/hadoop/
COPY --from=spark /opt/spark/ /opt/spark/
RUN mkdir -p /storage /opt/hadoop/logs /opt/spark/logs /opt/spark/work && chown hadoopuser /storage /opt/hadoop/logs /opt/spark/logs /opt/spark/work
COPY *.xml /opt/hadoop/etc/hadoop/
USER hadoopuser
WORKDIR /home/hadoopuser/lab
CMD ["bash","node.sh"]
