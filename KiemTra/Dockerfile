FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    JAVA_HOME=/usr/lib/jvm/default-java \
    PYSPARK_PYTHON=python3 \
    PYSPARK_DRIVER_PYTHON=python3

# Cài Java (JRE) cho Spark và procps (cung cấp lệnh ps/jps cơ bản)
RUN apt-get update && apt-get install -y --no-install-recommends \
        default-jre-headless \
        procps \
    && rm -rf /var/lib/apt/lists/*

# Cố định phiên bản các thư viện xử lý dữ liệu, trực quan hóa và Jupyter
RUN pip install --no-cache-dir \
        pyspark==3.5.3 \
        pandas==2.2.3 \
        matplotlib==3.9.2 \
        seaborn==0.13.2 \
        jupyterlab==4.2.5 \
        notebook==7.2.2

WORKDIR /workspace

EXPOSE 8888 4040

CMD ["jupyter", "lab", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root", "--ServerApp.token=", "--ServerApp.password="]
